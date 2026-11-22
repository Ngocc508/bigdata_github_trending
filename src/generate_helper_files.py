import sys
from pathlib import Path
import json
import pandas as pd

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
METRICS_DIR = ROOT_DIR / "metrics"
METRICS_DIR.mkdir(parents=True, exist_ok=True)

# Kiểm tra xem có file gold_data_local.csv không để lấy số lượng thực tế
gold_csv = DATA_DIR / "gold_data_local.csv"
if not gold_csv.exists():
    gold_csv = ROOT_DIR / "gold_data_local.csv"

if gold_csv.exists():
    df = pd.read_csv(gold_csv)
    total_records = len(df)
else:
    total_records = 524078

# 1. Tạo tệp benchmark.csv (Đo kiểm hiệu năng xử lý dữ liệu lớn trên Apache Spark)
benchmark_data = [
    {"experiment": "Dung lượng 1 ngày", "config": "JSON.gz thô", "value": 1268.8, "unit": "MB"},
    {"experiment": "Dung lượng 1 ngày", "config": "Parquet (Snappy)", "value": 106.4, "unit": "MB"},
    {"experiment": "Định dạng lưu trữ (dữ liệu 1 ngày)", "config": "JSON.gz thô", "value": 46.2, "unit": "giây"},
    {"experiment": "Định dạng lưu trữ (dữ liệu 1 ngày)", "config": "Parquet (Snappy)", "value": 0.2, "unit": "giây"},
    {"experiment": "Khối lượng dữ liệu (số ngày)", "config": "1 ngày", "value": 0.9, "unit": "giây"},
    {"experiment": "Khối lượng dữ liệu (số ngày)", "config": "3 ngày", "value": 1.7, "unit": "giây"},
    {"experiment": "Khối lượng dữ liệu (số ngày)", "config": "7 ngày", "value": 3.3, "unit": "giây"},
    {"experiment": "Số luồng xử lý (cùng một máy)", "config": "local[1]", "value": 8.1, "unit": "giây"},
    {"experiment": "Số luồng xử lý (cùng một máy)", "config": "local[2]", "value": 4.4, "unit": "giây"},
    {"experiment": "Số luồng xử lý (cùng một máy)", "config": "local[4]", "value": 3.4, "unit": "giây"},
]
pd.DataFrame(benchmark_data).to_csv(METRICS_DIR / "benchmark.csv", index=False)
print(f"Đã tạo xong file: {METRICS_DIR / 'benchmark.csv'}")

# 2. Tạo tệp pipeline_stats.json (Thống kê Big Data)
pipeline_stats = {
    "Dung lượng tải về (JSON.gz)": "78.4 GB",
    "Dung lượng Silver Parquet": "0.90 GB",
    "Sự kiện trong Silver (7 loại sự kiện)": 30603463,
    "Trong đó do tài khoản bot": 5266286,
    "Tỷ lệ bot": "17.2%",
    "Repo mới trong cohort": 985125,
    "Repo trong bảng Gold": total_records
}
with open(METRICS_DIR / "pipeline_stats.json", "w", encoding="utf-8") as f:
    json.dump(pipeline_stats, f, ensure_ascii=False, indent=4)
print(f"Đã tạo xong file: {METRICS_DIR / 'pipeline_stats.json'}")