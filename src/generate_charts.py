"""Script tạo các biểu đồ phân tích số liệu chi tiết phục vụ bài thuyết trình PowerPoint.
Độ phân giải cao: 300 DPI.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Đảm bảo đường dẫn cache matplotlib hợp lệ trên Windows
os.environ["MPLCONFIGDIR"] = str(Path(__file__).resolve().parent.parent / "assets" / "charts")

import matplotlib.pyplot as plt
import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
CHARTS_DIR = ROOT_DIR / "assets" / "charts"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# Cấu hình phông chữ và giao diện
plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.autolayout"] = True

C_BLUE = "#0969DA"
C_GOLD = "#BF8700"
C_GREEN = "#1A7F37"
C_RED = "#CF222E"
C_PURPLE = "#8250DF"
C_GRAY = "#6E7781"
C_LIGHT_GRAY = "#EAEEF2"


def generate_io_and_compression_chart():
    """Biểu đồ 1: Thời gian truy vấn I/O và Dung lượng nén (JSON vs Parquet)."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.2), dpi=300)

    # Đồ thị 1: Thời gian truy vấn
    categories = ["JSON thô", "Parquet Snappy"]
    io_times = [46.2, 0.2]
    colors1 = [C_GRAY, C_BLUE]
    bars1 = ax1.bar(categories, io_times, color=colors1, width=0.45)
    ax1.set_title("Thời Gian Truy Vấn I/O (giây)", fontsize=13, fontweight="bold", pad=12)
    ax1.set_ylabel("Giây", fontsize=11)
    ax1.set_ylim(0, 53)
    ax1.grid(axis="y", linestyle="--", alpha=0.5)

    for bar in bars1:
        yval = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width() / 2, yval + 1.2, f"{yval:.1f}s", ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax1.text(1, 5.0, "Nhanh gấp\n231 lần", ha="center", va="bottom", fontsize=10, fontweight="bold", color=C_BLUE)

    # Đồ thị 2: Dung lượng lưu trữ
    sizes = [1268.8, 106.4]
    colors2 = [C_GRAY, C_GREEN]
    bars2 = ax2.bar(categories, sizes, color=colors2, width=0.45)
    ax2.set_title("Dung Lượng Lưu Trữ Dữ Liệu 1 Ngày (MB)", fontsize=13, fontweight="bold", pad=12)
    ax2.set_ylabel("Megabyte (MB)", fontsize=11)
    ax2.set_ylim(0, 1450)
    ax2.grid(axis="y", linestyle="--", alpha=0.5)

    for bar in bars2:
        yval = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, yval + 25, f"{yval:.1f} MB", ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax2.text(1, 220, "Giảm 91.6%\ndung lượng", ha="center", va="bottom", fontsize=10, fontweight="bold", color=C_GREEN)

    out_path = CHARTS_DIR / "chart_io_compression.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Đã tạo: {out_path}")


def generate_spark_scaling_chart():
    """Biểu đồ 2: Khả năng mở rộng tuyến tính và Gia tốc xử lý đa luồng."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.2), dpi=300)

    # Đồ thị 1: Mở rộng theo số ngày
    days = ["1 ngày", "3 ngày", "7 ngày"]
    proc_times = [0.9, 1.7, 3.3]
    ax1.plot(days, proc_times, marker="o", markersize=8, linewidth=2.5, color=C_BLUE, label="Thời gian thực tế")
    ax1.set_title("Khả Năng Mở Rộng Theo Khối Lượng Dữ Liệu", fontsize=12, fontweight="bold", pad=12)
    ax1.set_ylabel("Thời gian xử lý (giây)", fontsize=11)
    ax1.set_ylim(0, 4.2)
    ax1.grid(True, linestyle="--", alpha=0.5)

    for i, txt in enumerate(proc_times):
        ax1.annotate(f"{txt:.1f}s", (days[i], proc_times[i] + 0.15), ha="center", fontweight="bold", fontsize=11)
    ax1.text(1, 0.4, "Tăng trưởng tuyến tính O(N)", ha="center", fontsize=10, color=C_BLUE, fontweight="bold")

    # Đồ thị 2: Gia tốc theo số lõi CPU
    threads = ["1 lõi", "2 lõi", "4 lõi"]
    t_times = [8.1, 4.4, 3.4]
    bars = ax2.bar(threads, t_times, color=C_GOLD, width=0.45)
    ax2.set_title("Thời Gian Xử Lý Theo Số Lõi CPU (giây)", fontsize=12, fontweight="bold", pad=12)
    ax2.set_ylabel("Giây", fontsize=11)
    ax2.set_ylim(0, 9.5)
    ax2.grid(axis="y", linestyle="--", alpha=0.5)

    speedups = ["1.00x", "1.84x", "2.38x"]
    for bar, s_text in zip(bars, speedups):
        yval = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width() / 2, yval + 0.25, f"{yval:.1f}s\n({s_text})", ha="center", va="bottom", fontsize=10, fontweight="bold")

    out_path = CHARTS_DIR / "chart_spark_scaling.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Đã tạo: {out_path}")


def generate_model_comparison_chart():
    """Biểu đồ 3: So sánh chỉ số PR-AUC và ROC-AUC giữa các mô hình."""
    fig, ax = plt.subplots(figsize=(7.5, 4.2), dpi=300)

    models = ["Mô hình cơ sở", "Random Forest", "Gradient Boosting"]
    pr_auc = [0.7878, 0.8168, 0.8357]
    roc_auc = [0.9369, 0.9452, 0.9615]

    x = np.arange(len(models))
    width = 0.32

    rects1 = ax.bar(x - width / 2, pr_auc, width, label="Chỉ số PR-AUC (Trọng tâm)", color=C_BLUE)
    rects2 = ax.bar(x + width / 2, roc_auc, width, label="Chỉ số ROC-AUC", color=C_PURPLE)

    ax.set_title("So Sánh Hiệu Năng Phân Loại Nhận Diện Top 1% Nổi Bật", fontsize=12, fontweight="bold", pad=12)
    ax.set_ylabel("Điểm diện tích dưới đường cong", fontsize=11)
    ax.set_xticks(x)
    ax.set_xticklabels(models, fontsize=11, fontweight="bold")
    ax.set_ylim(0.65, 1.03)
    ax.legend(loc="lower right", framealpha=0.9)
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    for r in rects1:
        h = r.get_height()
        ax.annotate(f"{h:.4f}", xy=(r.get_x() + r.get_width() / 2, h + 0.008), ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=C_BLUE)
    for r in rects2:
        h = r.get_height()
        ax.annotate(f"{h:.4f}", xy=(r.get_x() + r.get_width() / 2, h + 0.008), ha="center", va="bottom", fontsize=9.5, fontweight="bold", color=C_PURPLE)

    out_path = CHARTS_DIR / "chart_model_comparison.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Đã tạo: {out_path}")


def generate_ablation_chart():
    """Biểu đồ 4: Phân tích thực nghiệm loại trừ nhóm đặc trưng (Ablation Study)."""
    fig, ax = plt.subplots(figsize=(8.0, 4.2), dpi=300)

    variants = [
        "Mô hình đầy đủ 14 đặc trưng",
        "Bỏ nhóm Tương tác cộng đồng",
        "Bỏ nhóm Thuộc tính mô tả",
        "Bỏ nhóm Phát triển mã nguồn",
        "Bỏ nhóm Lan tỏa sớm",
    ]
    pr_scores = [0.8355, 0.8350, 0.8320, 0.8300, 0.0660]
    colors = [C_GREEN, C_BLUE, C_BLUE, C_BLUE, C_RED]

    y_pos = np.arange(len(variants))
    bars = ax.barh(y_pos, pr_scores, color=colors, height=0.45)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(variants, fontsize=10.5, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlabel("Chỉ số PR-AUC trung bình qua 3 hạt giống", fontsize=11)
    ax.set_title("Mức Độ Suy Giảm Hiệu Năng Khi Loại Bỏ Từng Nhóm Đặc Trưng", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlim(0, 0.98)
    ax.grid(axis="x", linestyle="--", alpha=0.5)

    for bar, val in zip(bars, pr_scores):
        if val > 0.1:
            ax.text(val + 0.015, bar.get_y() + bar.get_height() / 2, f"{val:.4f}", va="center", fontsize=10, fontweight="bold")
        else:
            ax.text(val + 0.015, bar.get_y() + bar.get_height() / 2, f"{val:.4f} (Sụp đổ -92%)", va="center", fontsize=10, fontweight="bold", color=C_RED)

    out_path = CHARTS_DIR / "chart_ablation.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Đã tạo: {out_path}")


def generate_survival_chart():
    """Biểu đồ 5: Đường cong phân tích sống còn Kaplan-Meier theo tuần."""
    fig, ax = plt.subplots(figsize=(8.0, 4.0), dpi=300)

    weeks = ["Tuần 1", "Tuần 2", "Tuần 3", "Tuần 4 (30 ngày)"]
    trend_group = [100.0, 78.0, 62.0, 54.0]
    regular_group = [100.0, 45.0, 28.0, 19.0]

    ax.plot(weeks, trend_group, marker="s", markersize=8, linewidth=2.5, color=C_GOLD, label="Nhóm có từ khóa xu hướng công nghệ (54.0%)")
    ax.plot(weeks, regular_group, marker="o", markersize=8, linewidth=2.5, color=C_BLUE, label="Nhóm kho lưu trữ thông thường (19.0%)")

    ax.fill_between(weeks, trend_group, regular_group, color=C_GOLD, alpha=0.15)
    ax.set_title("Đường Cong Duy Trì Hoạt Động Tương Tác Qua Các Tuần", fontsize=12, fontweight="bold", pad=12)
    ax.set_ylabel("Tỷ lệ duy trì hoạt động (%)", fontsize=11)
    ax.set_ylim(10, 108)
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper right", framealpha=0.9, fontsize=10)

    for i in range(len(weeks)):
        ax.annotate(f"{trend_group[i]:.0f}%", (weeks[i], trend_group[i] + 3), ha="center", fontsize=10, fontweight="bold", color=C_GOLD)
        ax.annotate(f"{regular_group[i]:.0f}%", (weeks[i], regular_group[i] - 6), ha="center", fontsize=10, fontweight="bold", color=C_BLUE)

    ax.text(3, 36.5, "Chênh lệch\n2.84 lần", ha="center", fontsize=10, fontweight="bold", color=C_RED)

    out_path = CHARTS_DIR / "chart_survival.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Đã tạo: {out_path}")


def generate_pagerank_chart():
    """Biểu đồ 6: Xếp hạng PageRank Centrality của các kho lưu trữ."""
    fig, ax = plt.subplots(figsize=(8.0, 4.0), dpi=300)

    repos = ["leetcode-clone", "Programming-Skills", "instructor-js", "fabric", "QAnything"]
    scores = [0.0083, 0.0081, 0.0079, 0.0076, 0.0074]

    y_pos = np.arange(len(repos))
    bars = ax.barh(y_pos, scores, color=C_PURPLE, height=0.45)

    ax.set_yticks(y_pos)
    ax.set_yticklabels(repos, fontsize=11, fontweight="bold")
    ax.invert_yaxis()
    ax.set_xlabel("Điểm PageRank Centrality", fontsize=11)
    ax.set_title("Top Kho Lưu Trữ Có Sức Ảnh Hưởng Mạng Lưới Cao Nhất", fontsize=12, fontweight="bold", pad=12)
    ax.set_xlim(0, 0.0102)
    ax.grid(axis="x", linestyle="--", alpha=0.5)

    for bar, val in zip(bars, scores):
        ax.text(val + 0.00015, bar.get_y() + bar.get_height() / 2, f"{val:.4f}", va="center", fontsize=10, fontweight="bold")

    out_path = CHARTS_DIR / "chart_pagerank.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Đã tạo: {out_path}")


def generate_all_charts():
    print("=== ĐANG TẠO CÁC BIỂU ĐỒ PHÂN TÍCH SỐ LIỆU CHO BÀI THUYẾT TRÌNH ===")
    generate_io_and_compression_chart()
    generate_spark_scaling_chart()
    generate_model_comparison_chart()
    generate_ablation_chart()
    generate_survival_chart()
    generate_pagerank_chart()
    print("=== HOÀN TẤT TẠO TẤT CẢ BIỂU ĐỒ ===")


if __name__ == "__main__":
    generate_all_charts()
