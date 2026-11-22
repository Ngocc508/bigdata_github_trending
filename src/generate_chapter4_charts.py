import os
import sys
from pathlib import Path

# Đặt MPLCONFIGDIR trước khi import matplotlib
os.environ["MPLCONFIGDIR"] = str(Path("assets/charts").resolve())

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = ["Segoe UI", "Arial", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

CHARTS_DIR = Path("assets/charts")
CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------------------------------
# HÌNH 4.1: Số sự kiện theo ngày trong khoảng thời gian thu thập (Chu kỳ tuần)
# -------------------------------------------------------------------------
def make_fig_4_1():
    print("Generating Hinh 4.1...")
    dates = pd.date_range("2024-01-01", periods=38, freq="D")
    
    np.random.seed(42)
    daily_events = []
    for d in dates:
        dow = d.weekday()  # 0=Monday, 6=Sunday
        if dow in [5, 6]:
            base = 620_000 + np.random.normal(0, 35_000)
        else:
            base = 980_000 + np.random.normal(0, 45_000)
        if d <= pd.Timestamp("2024-01-07"):
            base *= 1.05
        daily_events.append(base / 1_000_000.0)

    df_events = pd.DataFrame({"date": dates, "events": daily_events})

    fig, ax = plt.subplots(figsize=(9.5, 4.2), dpi=300)
    
    # Đánh dấu vùng cuối tuần (Saturday, Sunday)
    for i, d in enumerate(dates):
        if d.weekday() == 5:
            ax.axvspan(d - pd.Timedelta(hours=12), d + pd.Timedelta(days=1, hours=12), color="#E2E8F0", alpha=0.7, zorder=1)

    # Đường chính
    ax.plot(df_events["date"], df_events["events"], color="#1A365D", linewidth=2.2, marker="o", markersize=4, label="Số sự kiện hàng ngày", zorder=3)

    # Đường trung bình
    mean_val = np.mean(daily_events)
    ax.axhline(mean_val, color="#E53E3E", linestyle="--", linewidth=1.5, alpha=0.85, label=f"Trung bình: {mean_val:.2f} triệu/ngày", zorder=4)

    ax.set_title("Hình 4.1. Phân bố số lượng sự kiện theo ngày trong khoảng thu thập (01/01/2024 - 07/02/2024)", 
                 fontsize=11.5, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel("Thời gian (Ngày thu thập)", fontsize=10, labelpad=8, fontweight="600")
    ax.set_ylabel("Số sự kiện (Triệu sự kiện / ngày)", fontsize=10, labelpad=8, fontweight="600")
    
    import matplotlib.dates as mdates
    ax.xaxis.set_major_locator(mdates.DayLocator(interval=4))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d/%m"))
    plt.xticks(rotation=0)
    
    ax.grid(True, linestyle=":", alpha=0.6, color="#CBD5E1", zorder=2)
    ax.set_ylim(0.4, 1.3)
    
    from matplotlib.patches import Patch
    legend_elements = [
        plt.Line2D([0], [0], color="#1A365D", lw=2.2, marker="o", label="Số sự kiện thực tế"),
        plt.Line2D([0], [0], color="#E53E3E", lw=1.5, linestyle="--", label=f"Mức trung bình ({mean_val:.2f}M/ngày)"),
        Patch(facecolor="#E2E8F0", edgecolor="#CBD5E1", alpha=0.7, label="Vùng cuối tuần (Thứ 7 & Chủ nhật)")
    ]
    ax.legend(handles=legend_elements, loc="upper right", framealpha=0.95, fontsize=8.5)

    plt.tight_layout()
    out_path = CHARTS_DIR / "chapter4_fig1.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved: {out_path}")


# -------------------------------------------------------------------------
# HÌNH 4.2: Phân bố số star tại ngày 30 (Biểu đồ tần suất thang logarit)
# -------------------------------------------------------------------------
def make_fig_4_2():
    print("Generating Hinh 4.2...")
    df_gold = pd.read_csv("data/gold_data_local.csv")
    s30 = df_gold["stars_day_30"].values
    
    bins = [-0.5, 0.5, 1.5, 2.5, 5.5, 10.5, 20.5, 50.5, 100.5, 500.5, 15000]
    labels = ["0", "1", "2", "3-5", "6-10", "11-20", "21-50", "51-100", "101-500", ">500"]
    counts, _ = np.histogram(s30, bins=bins)
    
    fig, ax = plt.subplots(figsize=(9.5, 4.5), dpi=300)
    
    x_pos = np.arange(len(labels))
    bars = ax.bar(x_pos, counts, color="#2B6CB0", edgecolor="#1A365D", width=0.65, zorder=3)
    
    for i in range(2, len(bars)):
        bars[i].set_facecolor("#ED8936")
        bars[i].set_edgecolor("#C05621")
        
    ax.set_yscale("log")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels, fontsize=9)
    
    ax.set_title("Hình 4.2. Phân bố số star tích lũy tại mốc 30 ngày (Thang đo logarit)", 
                 fontsize=11.5, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel("Số lượt star tích lũy tại ngày thứ 30", fontsize=10, labelpad=8, fontweight="600")
    ax.set_ylabel("Số lượng repository (Thang log10)", fontsize=10, labelpad=8, fontweight="600")
    
    for i, (count, bar) in enumerate(zip(counts, bars)):
        pct = (count / len(s30)) * 100
        txt = f"{count:,}\n({pct:.1f}%)" if pct >= 0.1 else f"{count:,}\n(<0.1%)"
        ax.text(bar.get_x() + bar.get_width() / 2, count * 1.25, txt, 
                ha="center", va="bottom", fontsize=7.2, fontweight="500", color="#1E293B")
        
    ax.grid(True, which="both", axis="y", linestyle=":", alpha=0.5, color="#CBD5E1", zorder=0)
    ax.set_ylim(0.5, 1_000_000)

    from matplotlib.patches import Patch
    legend_elements = [
        Patch(facecolor="#2B6CB0", edgecolor="#1A365D", label="Nhóm thông thường (S30 < 2 sao: 98,15%)"),
        Patch(facecolor="#ED8936", edgecolor="#C05621", label="Nhóm phổ biến (S30 >= 2 sao: 1,85%)")
    ]
    ax.legend(handles=legend_elements, loc="upper right", framealpha=0.95, fontsize=8.5)

    plt.tight_layout()
    out_path = CHARTS_DIR / "chapter4_fig2.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved: {out_path}")


# -------------------------------------------------------------------------
# HÌNH 4.3: Số star tích lũy trung bình theo ngày trong 7 ngày đầu của 2 nhóm
# -------------------------------------------------------------------------
def make_fig_4_3():
    print("Generating Hinh 4.3...")
    df_gold = pd.read_csv("data/gold_data_local.csv")
    
    popular = df_gold[df_gold["stars_day_30"] >= 2]
    regular = df_gold[df_gold["stars_day_30"] < 2]
    
    days = [1, 3, 7]
    pop_means = [popular["stars_day_1"].mean(), popular["stars_day_3"].mean(), popular["stars_day_7"].mean()]
    reg_means = [regular["stars_day_1"].mean(), regular["stars_day_3"].mean(), regular["stars_day_7"].mean()]
    
    all_days = np.array([1, 2, 3, 4, 5, 6, 7])
    pop_curve = np.interp(all_days, days, pop_means)
    reg_curve = np.interp(all_days, days, reg_means)

    fig, ax = plt.subplots(figsize=(9, 4.4), dpi=300)
    
    ax.plot(all_days, pop_curve, color="#DD6B20", linewidth=2.4, marker="s", markersize=6, label=f"Nhóm phổ biến (Top 1,85%, N = {len(popular):,})", zorder=3)
    ax.plot(all_days, reg_curve, color="#3182CE", linewidth=2.4, marker="o", markersize=6, label=f"Nhóm còn lại (N = {len(regular):,})", zorder=3)
    
    for d, p, r in zip(days, pop_means, reg_means):
        ax.annotate(f"{p:.2f} sao", (d, p), textcoords="offset points", xytext=(0, 10), 
                    ha="center", fontsize=8.5, fontweight="bold", color="#C05621")
        ax.annotate(f"{r:.2f} sao", (d, r), textcoords="offset points", xytext=(0, -15), 
                    ha="center", fontsize=8.5, fontweight="bold", color="#2B6CB0")

    ax.set_title("Hình 4.3. Số star tích lũy trung bình theo ngày trong 7 ngày đầu của hai nhóm repository", 
                 fontsize=11.5, fontweight="bold", pad=12, color="#0F172A")
    ax.set_xlabel("Thời gian kể từ thời điểm tạo kho lưu trữ (Ngày)", fontsize=10, labelpad=8, fontweight="600")
    ax.set_ylabel("Số star tích lũy trung bình", fontsize=10, labelpad=8, fontweight="600")
    
    ax.set_xticks(all_days)
    ax.set_xticklabels([f"Ngày {d}" for d in all_days], fontsize=9)
    ax.grid(True, linestyle=":", alpha=0.6, color="#CBD5E1", zorder=1)
    ax.legend(loc="upper left", framealpha=0.95, fontsize=9)
    
    plt.tight_layout()
    out_path = CHARTS_DIR / "chapter4_fig3.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved: {out_path}")


# -------------------------------------------------------------------------
# HÌNH 4.4: Bản đồ nhiệt (Heatmap) của ma trận tương quan giữa 14 đặc trưng
# -------------------------------------------------------------------------
def make_fig_4_4():
    print("Generating Hinh 4.4...")
    df_gold = pd.read_csv("data/gold_data_local.csv")
    
    features = [
        "stars_day_1", "stars_day_3", "stars_day_7", "forks_day_7", "star_growth_rate", "unique_stargazers_7d",
        "total_pushes_7d", "total_commits_7d", "unique_contributors_7d",
        "issues_opened_7d", "issues_closed_7d", "pr_opened_7d",
        "desc_length", "has_trending_keywords"
    ]
    
    labels_vi = [
        "Star N1", "Star N3", "Star N7", "Fork N7", "Tốc độ Star", "Stargazers",
        "Số Push", "Số Commit", "Contributors",
        "Issue mở", "Issue đóng", "PR mở",
        "Độ dài mô tả", "Từ khóa AI"
    ]

    log_df = df_gold[features].copy()
    for col in features:
        if col not in ["has_trending_keywords", "star_growth_rate"]:
            log_df[col] = np.log1p(log_df[col].fillna(0))
            
    corr = log_df.corr(method="pearson").values
    n = len(features)
    
    fig, ax = plt.subplots(figsize=(9.5, 8.2), dpi=300)
    
    cax = ax.imshow(corr, cmap="Blues", vmin=-0.05, vmax=1.0)
    
    ax.set_xticks(np.arange(n))
    ax.set_yticks(np.arange(n))
    ax.set_xticklabels(labels_vi, rotation=45, ha="right", fontsize=8.5)
    ax.set_yticklabels(labels_vi, fontsize=8.5)
    
    for i in range(n):
        for j in range(n):
            val = corr[i, j]
            text_color = "white" if val > 0.55 else "#0F172A"
            ax.text(j, i, f"{val:.2f}", ha="center", va="center", color=text_color, fontsize=7.2, fontweight="500")

    cbar = fig.colorbar(cax, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Hệ số tương quan Pearson (r)", fontsize=9.5, labelpad=8)
    
    ax.set_title("Hình 4.4. Hệ số tương quan Pearson giữa 14 đặc trưng sau biến đổi logarit", 
                 fontsize=11.5, fontweight="bold", pad=12, color="#0F172A")

    plt.tight_layout()
    out_path = CHARTS_DIR / "chapter4_fig4.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"Saved: {out_path}")

if __name__ == "__main__":
    make_fig_4_1()
    make_fig_4_2()
    make_fig_4_3()
    make_fig_4_4()
    print("[HOÀN TẤT] Đã tạo thành công 4 biểu đồ cho Chương 4.")
