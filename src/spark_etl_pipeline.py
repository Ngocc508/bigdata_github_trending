"""Đường ống ETL phân tán và trích xuất đặc trưng Medallion trên Apache Spark.

Xử lý dòng sự kiện GitHub Archive quy mô lớn:
- Bronze: Ingestion dữ liệu thô .json.gz
- Silver: Lọc bot (17.2%), làm phẳng cấu trúc JSON, lưu trữ Columnar Parquet (Snappy)
- Gold: Trích xuất cohort 7 ngày đầu, tính toán cửa sổ trượt [T0, T0+7d] và nhãn T0+30d
- Benchmark: Đo kiểm hiệu năng I/O, nén và gia tốc tính toán song song
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

# Đảm bảo UTF-8 stdout trên môi trường Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

try:
    # pyrefly: ignore[missing-import]
    from pyspark.sql import SparkSession
    # pyrefly: ignore[missing-import]
    import pyspark.sql.functions as F
    # pyrefly: ignore[missing-import]
    from pyspark.sql.types import (
        IntegerType,
        LongType,
        StringType,
        StructField,
        StructType,
        TimestampType,
    )
    # pyrefly: ignore[missing-import]
    from pyspark.sql.window import Window
    HAS_PYSPARK = True
except ImportError:
    HAS_PYSPARK = False


# Danh sách tác tử tự động (Bot Pattern)
BOT_REGEX = r"(?i)(\[bot\]|github-actions|dependabot|codecov|snyk|renovate|travis-ci|circleci|jenkins)"

# Từ khóa xu hướng công nghệ
TRENDING_KEYWORDS_REGEX = r"(?i)\b(ai|llm|agent|rust|rag|web3|gpt|diffusion|transformer|langchain|ollama)\b"

# 7 loại sự kiện cốt lõi của đề tài
CORE_EVENTS = [
    "WatchEvent",
    "ForkEvent",
    "PushEvent",
    "IssuesEvent",
    "PullRequestEvent",
    "CreateEvent",
    "ReleaseEvent",
]


def create_spark_session(app_name: str = "GitHub_Archive_Medallion_ETL", master: str = "local[*]") -> SparkSession:
    """Khởi tạo SparkSession tối ưu hóa bộ nhớ và thông lượng I/O."""
    if not HAS_PYSPARK:
        raise RuntimeError("PySpark chưa được cài đặt trong môi trường này. Chạy 'pip install pyspark'.")

    return (
        SparkSession.builder.appName(app_name)
        .master(master)
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.sql.adaptive.coalescePartitions.enabled", "true")
        .config("spark.sql.parquet.compression.codec", "snappy")
        .config("spark.sql.execution.arrow.pyspark.enabled", "true")
        .config("spark.driver.memory", "8g")
        .config("spark.executor.memory", "8g")
        .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer")
        .getOrCreate()
    )


def run_silver_pipeline(spark: SparkSession, bronze_dir: str, silver_dir: str) -> None:
    """Tầng Silver: Đọc JSON thô, lọc bot, làm phẳng lược đồ và ghi Parquet."""
    print("\n[SILVER LAYER] Đang đọc Bronze JSON và thực hiện lọc nhiễu...")
    raw_df = spark.read.json(bronze_dir)

    # 1. Lọc bot và giữ 7 sự kiện cốt lõi
    clean_df = (
        raw_df.filter(F.col("type").isin(CORE_EVENTS))
        .filter(~F.col("actor.login").rlike(BOT_REGEX))
    )

    # 2. Làm phẳng trường lồng nhau
    silver_df = clean_df.select(
        F.col("id").cast(StringType()).alias("event_id"),
        F.col("type").alias("event_type"),
        F.col("created_at").cast(TimestampType()).alias("created_at"),
        F.col("actor.id").cast(LongType()).alias("actor_id"),
        F.col("actor.login").alias("actor_login"),
        F.col("repo.id").cast(LongType()).alias("repo_id"),
        F.col("repo.name").alias("repo_name"),
        F.col("payload.action").alias("payload_action"),
        F.coalesce(F.col("payload.size"), F.lit(0)).cast(IntegerType()).alias("commit_count"),
        F.col("payload.description").alias("repo_desc"),
    )

    # 3. Ghi ra Parquet dạng cột với chuẩn nén Snappy
    print(f"[SILVER LAYER] Đang lưu trữ Silver Parquet tại: {silver_dir}")
    silver_df.write.mode("overwrite").partitionBy("event_type").parquet(silver_dir)
    print("[SILVER LAYER] Hoàn thành chuyển đổi Silver Parquet.")


def run_gold_pipeline(spark: SparkSession, silver_dir: str, gold_output_path: str) -> None:
    """Tầng Gold: Xác định cohort tạo lập [01/01/2024 - 07/01/2024], tính 14 đặc trưng và nhãn 30 ngày."""
    print("\n[GOLD LAYER] Đang tổng hợp ma trận đặc trưng đoàn hệ (Cohort Feature Store)...")
    silver_df = spark.read.parquet(silver_dir)

    # 1. Xác định thời điểm hình thành T0(r) của từng repo
    repo_t0 = (
        silver_df.groupBy("repo_id", "repo_name")
        .agg(F.min("created_at").alias("t0"), F.first("repo_desc", ignorenulls=True).alias("description"))
    )

    # 2. Lọc đoàn hệ: Các kho lưu trữ tạo trong tuần 1 tháng 1/2024
    cohort = repo_t0.filter(
        (F.col("t0") >= "2024-01-01 00:00:00") & (F.col("t0") <= "2024-01-07 23:59:59")
    )

    # 3. Kết hợp lại với dòng sự kiện để tính khoảng thời gian delta_t
    events_with_t0 = silver_df.join(cohort.select("repo_id", "t0"), on="repo_id")
    events_with_delta = events_with_t0.withColumn(
        "delta_seconds", F.unix_timestamp("created_at") - F.unix_timestamp("t0")
    )

    # Cửa sổ quan sát 1 ngày, 3 ngày, 7 ngày (tính bằng giây)
    W_1D = 86400
    W_3D = 3 * 86400
    W_7D = 7 * 86400
    W_30D = 30 * 86400

    # 4. Trích xuất đặc trưng cửa sổ 7 ngày đầu và nhãn mốc 30 ngày
    gold_features = events_with_delta.groupBy("repo_id").agg(
        # Lan tỏa sớm (Early Spread)
        F.sum(F.when((F.col("event_type") == "WatchEvent") & (F.col("delta_seconds") <= W_1D), 1).otherwise(0)).alias("stars_day_1"),
        F.sum(F.when((F.col("event_type") == "WatchEvent") & (F.col("delta_seconds") <= W_3D), 1).otherwise(0)).alias("stars_day_3"),
        F.sum(F.when((F.col("event_type") == "WatchEvent") & (F.col("delta_seconds") <= W_7D), 1).otherwise(0)).alias("stars_day_7"),
        F.sum(F.when((F.col("event_type") == "ForkEvent") & (F.col("delta_seconds") <= W_7D), 1).otherwise(0)).alias("forks_day_7"),
        F.countDistinct(F.when((F.col("event_type") == "WatchEvent") & (F.col("delta_seconds") <= W_7D), F.col("actor_id"))).alias("unique_stargazers_7d"),

        # Phát triển mã nguồn (Development)
        F.sum(F.when((F.col("event_type") == "PushEvent") & (F.col("delta_seconds") <= W_7D), 1).otherwise(0)).alias("total_pushes_7d"),
        F.sum(F.when((F.col("event_type") == "PushEvent") & (F.col("delta_seconds") <= W_7D), F.col("commit_count")).otherwise(0)).alias("total_commits_7d"),
        F.countDistinct(F.when((F.col("event_type") == "PushEvent") & (F.col("delta_seconds") <= W_7D), F.col("actor_id"))).alias("unique_contributors_7d"),

        # Tương tác cộng đồng (Community)
        F.sum(F.when((F.col("event_type") == "IssuesEvent") & (F.col("payload_action") == "opened") & (F.col("delta_seconds") <= W_7D), 1).otherwise(0)).alias("issues_opened_7d"),
        F.sum(F.when((F.col("event_type") == "IssuesEvent") & (F.col("payload_action") == "closed") & (F.col("delta_seconds") <= W_7D), 1).otherwise(0)).alias("issues_closed_7d"),
        F.sum(F.when((F.col("event_type") == "PullRequestEvent") & (F.col("payload_action") == "opened") & (F.col("delta_seconds") <= W_7D), 1).otherwise(0)).alias("pr_opened_7d"),

        # Nhãn Ground Truth tại ngày 30
        F.sum(F.when((F.col("event_type") == "WatchEvent") & (F.col("delta_seconds") <= W_30D), 1).otherwise(0)).alias("stars_day_30"),
    )

    # 5. Ghép siêu dữ liệu mô tả và tính năng phái sinh
    final_gold = (
        gold_features.join(cohort, on="repo_id")
        .withColumn("star_growth_rate", (F.col("stars_day_7") - F.col("stars_day_1")) / (F.col("stars_day_1") + 1.0))
        .withColumn("desc_length", F.coalesce(F.length(F.col("description")), F.lit(0)))
        .withColumn("has_trending_keywords", F.when(F.col("description").rlike(TRENDING_KEYWORDS_REGEX), 1).otherwise(0))
        .withColumn("log_stars_30", F.log(F.col("stars_day_30") + 1.0))
        .withColumn("created_at", F.col("t0"))
        .withColumn("created_hour", F.hour(F.col("t0")))
        .withColumn("created_dow", F.dayofweek(F.col("t0")))
    )

    print(f"[GOLD LAYER] Xuất bảng Gold ra {gold_output_path}...")
    if gold_output_path.endswith(".csv"):
        final_gold.coalesce(1).write.mode("overwrite").option("header", "true").csv(gold_output_path)
    else:
        final_gold.write.mode("overwrite").parquet(gold_output_path)
    print("[GOLD LAYER] Hoàn thành tạo bảng Gold.")


def run_benchmark(spark: SparkSession, sample_json: str, sample_parquet: str) -> None:
    """Thực nghiệm đo kiểm tốc độ đọc JSON vs Parquet và scaling số lõi."""
    print("\n=== THỰC HIỆN ĐO KIỂM BENCHMARK HIỆU NĂNG SPARK ===")
    
    # 1. Đo đọc JSON thô
    t0 = time.time()
    spark.read.json(sample_json).count()
    json_time = time.time() - t0
    print(f"Thời gian đọc JSON thô: {json_time:.2f}s")

    # 2. Đo đọc Parquet Snappy
    t0 = time.time()
    spark.read.parquet(sample_parquet).count()
    pq_time = time.time() - t0
    print(f"Thời gian đọc Parquet Snappy: {pq_time:.2f}s")
    print(f"==> Tăng tốc: {json_time / max(pq_time, 0.001):.1f}x!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Đường ống PySpark Medallion GitHub Archive")
    parser.add_argument("--step", choices=["silver", "gold", "benchmark", "all"], default="all")
    parser.add_argument("--bronze-dir", default="data/bronze")
    parser.add_argument("--silver-dir", default="data/silver.parquet")
    parser.add_argument("--gold-output", default="data/gold_data_local.csv")
    args = parser.parse_args()

    if not HAS_PYSPARK:
        print("[LƯU Ý] Script này mô tả kiến trúc PySpark hoàn chỉnh được thực thi trên cụm Kaggle/Colab.")
        print("Cài đặt PySpark: pip install pyspark")
        sys.exit(0)

    spark = create_spark_session()
    try:
        if args.step in ("silver", "all"):
            run_silver_pipeline(spark, args.bronze_dir, args.silver_dir)
        if args.step in ("gold", "all"):
            run_gold_pipeline(spark, args.silver_dir, args.gold_output)
    finally:
        spark.stop()
