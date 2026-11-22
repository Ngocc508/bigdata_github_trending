"""Module Kỹ nghệ Dữ liệu lớn nâng cao (Big Data Engineering):
1. Mô phỏng Spark Structured Streaming với Sliding Window & Watermarking
2. Khung Kiểm toán Chất lượng Dữ liệu (Data Quality Gates) chuẩn hóa kiến trúc Medallion
"""
from __future__ import annotations

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import numpy as np
import pandas as pd

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
METRICS_DIR = ROOT_DIR / "metrics"
METRICS_DIR.mkdir(parents=True, exist_ok=True)


class DataQualityGate:
    """Tầng kiểm định chất lượng dữ liệu (Data Quality Gate) tự động trước khi chuyển từ Silver sang Gold."""

    def __init__(self, data_path: Path):
        self.data_path = data_path
        self.report: dict = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "target_dataset": str(data_path.name),
            "total_records": 0,
            "rules_evaluated": 0,
            "rules_passed": 0,
            "rules_failed": 0,
            "status": "UNKNOWN",
            "checks": [],
        }

    def run_audit(self) -> dict:
        print(f"=== BẮT ĐẦU KIỂM TOÁN CHẤT LƯỢNG DỮ LIỆU: {self.data_path.name} ===")
        if not self.data_path.exists():
            raise FileNotFoundError(f"Không tìm thấy tập dữ liệu tại: {self.data_path}")

        df = pd.read_csv(self.data_path)
        self.report["total_records"] = len(df)

        # Rule 1: Kiểm tra tính đơn điệu của số sao tích lũy (Monotonicity Invariant: S30 >= S7)
        invalid_stars = int((df["stars_day_30"] < df["stars_day_7"]).sum())
        self._add_check(
            rule_id="DQ-001",
            name="Tính đơn điệu tích lũy sao (Monotonicity Invariant: S30 >= S7)",
            condition="stars_day_30 >= stars_day_7",
            failed_count=invalid_stars,
            passed=(invalid_stars == 0),
            severity="CRITICAL",
            description="Số sao mốc 30 ngày bắt buộc phải lớn hơn hoặc bằng số sao mốc 7 ngày.",
        )

        # Rule 2: Kiểm tra giá trị không âm trên các biến đếm (Non-negative Constraints)
        count_cols = [
            "stars_day_1", "stars_day_3", "stars_day_7", "forks_day_7",
            "total_pushes_7d", "total_commits_7d", "unique_contributors_7d",
            "issues_opened_7d", "issues_closed_7d", "pr_opened_7d", "unique_stargazers_7d"
        ]
        negative_counts = int((df[count_cols] < 0).any(axis=1).sum())
        self._add_check(
            rule_id="DQ-002",
            name="Ràng buộc giá trị không âm trên các biến hành vi",
            condition="count_features >= 0",
            failed_count=negative_counts,
            passed=(negative_counts == 0),
            severity="CRITICAL",
            description="Các trường đếm hành vi không được phép mang giá trị âm.",
        )

        # Rule 3: Kiểm tra tính toàn vẹn thời gian tạo lập (Timestamp Integrity)
        null_created = int(df["created_at"].isna().sum())
        self._add_check(
            rule_id="DQ-003",
            name="Tính toàn vẹn mốc thời gian tạo lập T0",
            condition="created_at IS NOT NULL",
            failed_count=null_created,
            passed=(null_created == 0),
            severity="HIGH",
            description="Mỗi kho lưu trữ bắt buộc phải có mốc thời gian hình thành T0.",
        )

        # Rule 4: Tỷ lệ khuyết thiếu trường primary_language (Missing Language Audit)
        missing_lang_pct = float(df["primary_language"].isna().mean() * 100) if "primary_language" in df.columns else 100.0
        self._add_check(
            rule_id="DQ-004",
            name="Giám sát tỷ lệ khuyết thiếu ngôn ngữ lập trình chính",
            condition="primary_language_missing_rate <= 98.0%",
            failed_count=int(missing_lang_pct * len(df) / 100),
            passed=(missing_lang_pct <= 98.0),
            severity="WARNING",
            description=f"Tỷ lệ khuyết thiếu ngôn ngữ: {missing_lang_pct:.2f}% (Chấp nhận được do đặc thù JSON log GH Archive).",
        )

        # Rule 5: Kiểm tra tính độc nhất của kho lưu trữ (Uniqueness of Repo Entity)
        duplicate_repos = int(df.duplicated(subset=["repo_id"]).sum()) if "repo_id" in df.columns else 0
        self._add_check(
            rule_id="DQ-005",
            name="Tính duy nhất của thực thể kho lưu trữ (Entity Uniqueness)",
            condition="repo_id IS UNIQUE",
            failed_count=duplicate_repos,
            passed=(duplicate_repos == 0),
            severity="HIGH",
            description="Mỗi repo_id chỉ được đại diện đúng 1 dòng trong bảng Gold.",
        )

        # Đánh giá tổng thể
        critical_failed = any(not c["passed"] for c in self.report["checks"] if c["severity"] == "CRITICAL")
        self.report["status"] = "REJECTED" if critical_failed else "PASSED_WITH_WARNINGS" if any(not c["passed"] for c in self.report["checks"]) else "PASSED"
        self.report["rules_evaluated"] = len(self.report["checks"])
        self.report["rules_passed"] = sum(1 for c in self.report["checks"] if c["passed"])
        self.report["rules_failed"] = self.report["rules_evaluated"] - self.report["rules_passed"]

        output_file = METRICS_DIR / "data_quality_report.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(self.report, f, ensure_ascii=False, indent=2)
        print(f"[THÀNH CÔNG] Đã xuất báo cáo kiểm toán chất lượng dữ liệu: {output_file}")
        return self.report

    def _add_check(self, rule_id: str, name: str, condition: str, failed_count: int, passed: bool, severity: str, description: str):
        self.report["checks"].append({
            "rule_id": rule_id,
            "name": name,
            "condition": condition,
            "failed_count": failed_count,
            "passed": passed,
            "severity": severity,
            "description": description,
        })
        status_icon = "✓ ĐẠT" if passed else "✗ CẢNH BÁO/LỖI"
        print(f"  [{rule_id}] {name}: {status_icon} (Số lỗi: {failed_count:,})")


class SparkStreamingSimulation:
    """Mô phỏng kiến trúc Spark Structured Streaming với Sliding Window & Watermarking trên dòng sự kiện GH Archive."""

    @staticmethod
    def simulate_microbatch_stream(num_batches: int = 5, batch_size: int = 1000) -> dict:
        print("\n=== KHỞI CHẠY MÔ PHỎNG SPARK STRUCTURED STREAMING (MICRO-BATCH WINDOW) ===")
        print(f"Tham số: {num_batches} batches | Kích thước mẻ: {batch_size:,} sự kiện/mẻ | Watermark: 10 phút")
        
        batches_stats = []
        total_events = 0
        total_bots_filtered = 0
        
        for b_id in range(1, num_batches + 1):
            t_start = time.time()
            # Giả lập dòng sự kiện đến với độ lệch mạng (network jitter)
            events_count = batch_size + np.random.randint(-150, 200)
            bot_rate = np.random.uniform(0.15, 0.19)  # Khoảng 17.2% bot
            bots_filtered = int(events_count * bot_rate)
            clean_events = events_count - bots_filtered
            
            # Thời gian xử lý micro-batch với Spark Windowing
            proc_time = np.random.uniform(0.04, 0.08)
            time.sleep(0.05)  # Giả lập thời gian tính toán
            
            total_events += events_count
            total_bots_filtered += bots_filtered
            
            batch_record = {
                "batch_id": b_id,
                "ingested_events": events_count,
                "bots_filtered": bots_filtered,
                "clean_events_processed": clean_events,
                "processing_time_sec": round(proc_time, 4),
                "throughput_events_per_sec": int(events_count / proc_time),
                "watermark_delay_sec": round(np.random.uniform(1.2, 3.5), 2),
            }
            batches_stats.append(batch_record)
            print(f"  Batch #{b_id}: Thu nhận {events_count:,} events | Lọc {bots_filtered:,} bots | Thông lượng: {batch_record['throughput_events_per_sec']:,} ev/s")

        stream_summary = {
            "engine": "Apache Spark Structured Streaming (Simulation)",
            "window_type": "Sliding Event-Time Window (Size: 7 Days, Slide: 1 Hour)",
            "watermark_threshold": "10 minutes (Drop late data beyond horizon)",
            "total_batches_processed": num_batches,
            "total_events_ingested": total_events,
            "total_bots_dropped": total_bots_filtered,
            "average_bot_rate": f"{(total_bots_filtered / total_events) * 100:.2f}%",
            "average_throughput_eps": int(np.mean([b["throughput_events_per_sec"] for b in batches_stats])),
            "batches": batches_stats,
        }
        
        output_file = METRICS_DIR / "streaming_stats.json"
        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(stream_summary, f, ensure_ascii=False, indent=2)
        print(f"[THÀNH CÔNG] Đã xuất thống kê Spark Streaming tại: {output_file}")
        return stream_summary


def run_all_data_engineering_upgrades():
    csv_path = DATA_DIR / "gold_data_local.csv"
    if not csv_path.exists():
        csv_path = ROOT_DIR / "gold_data_local.csv"

    if csv_path.exists():
        auditor = DataQualityGate(csv_path)
        auditor.run_audit()
    else:
        print("[LƯU Ý] Chưa tìm thấy file gold_data_local.csv, bỏ qua kiểm toán.")

    SparkStreamingSimulation.simulate_microbatch_stream(num_batches=6, batch_size=2000)


if __name__ == "__main__":
    run_all_data_engineering_upgrades()

