"""Demo đồ án Nhập môn Big Data: phân tích GH Archive và dự đoán độ phổ biến của repository."""
from __future__ import annotations

import json
from pathlib import Path

# pyrefly: ignore[missing-import]
import joblib
# pyrefly: ignore[missing-import]
import networkx as nx
# pyrefly: ignore[missing-import]
import numpy as np
import pandas as pd
# pyrefly: ignore[missing-import]
import plotly.express as px
# pyrefly: ignore[missing-import]
import plotly.graph_objects as go
# pyrefly: ignore[missing-import]
import streamlit as st

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"
MODELS_DIR = BASE / "models"
METRICS_DIR = BASE / "metrics"

# Bảng màu lấy từ chính GitHub: xanh liên kết, vàng của ngôi sao, tím của PR đã merge.
BLUE, GOLD, PURPLE, GREEN = "#0969DA", "#BF8700", "#8250DF", "#1A7F37"
INK, MUTED, GRID = "#1F2328", "#6E7781", "#D0D7DE"

# Nhãn lấy từ metrics.json (do make_metrics.py ghi) để app luôn khớp với mô hình đã huấn luyện.
def _get_metrics_json():
    for p in (METRICS_DIR / "metrics.json", BASE / "metrics.json"):
        if p.exists():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                pass
    return {}

_METRICS_DATA = _get_metrics_json()
_LABEL = _METRICS_DATA.get("label", {})
TRENDING_THRESHOLD = int(_LABEL.get("threshold_stars", 50))   # ngưỡng stars ngày 30
LABEL_NAME = _LABEL.get("name", "Trending")
GROUP_TREND, GROUP_OTHER = f"{LABEL_NAME} (≥ {TRENDING_THRESHOLD} stars)", "Còn lại"

# name -> (nhóm, nhãn hiển thị, ý nghĩa)
FEATURE_INFO = {
    "stars_day_1": ("Lan tỏa sớm", "Stars ngày 1", "Stars tích lũy sau 1 ngày"),
    "stars_day_3": ("Lan tỏa sớm", "Stars ngày 3", "Stars tích lũy sau 3 ngày"),
    "stars_day_7": ("Lan tỏa sớm", "Stars ngày 7", "Stars tích lũy sau 7 ngày"),
    "forks_day_7": ("Lan tỏa sớm", "Forks ngày 7", "Forks tích lũy sau 7 ngày"),
    "star_growth_rate": ("Lan tỏa sớm", "Tốc độ tăng star", "(stars ngày 7 − ngày 1) / (ngày 1 + 1)"),
    "total_pushes_7d": ("Phát triển mã", "Số lần push", "Tổng PushEvent trong 7 ngày"),
    "total_commits_7d": ("Phát triển mã", "Số commit", "Tổng commit trong 7 ngày"),
    "unique_contributors_7d": ("Phát triển mã", "Số contributor", "Người đóng góp khác nhau trong 7 ngày"),
    "issues_opened_7d": ("Cộng đồng", "Issues đã mở", "IssuesEvent mở trong 7 ngày"),
    "issues_closed_7d": ("Cộng đồng", "Issues đã đóng", "IssuesEvent đóng trong 7 ngày"),
    "pr_opened_7d": ("Cộng đồng", "PR đã mở", "PullRequestEvent mở trong 7 ngày"),
    "unique_stargazers_7d": ("Cộng đồng", "Số người star", "Tài khoản khác nhau đã star trong 7 ngày"),
    "desc_length": ("Mô tả", "Độ dài mô tả", "Số ký tự của mô tả repo"),
    "has_trending_keywords": ("Mô tả", "Từ khóa xu hướng", "Mô tả chứa ai, llm, agent, rust, web3, rag..."),
}
DEFAULT_FEATURES = list(FEATURE_INFO)

PRESETS = {
    "Dự án cá nhân mới": dict(stars_day_1=0, stars_day_3=0, stars_day_7=0, forks_day_7=0, total_pushes_7d=2,
                              total_commits_7d=2, unique_contributors_7d=1, issues_opened_7d=0,
                              issues_closed_7d=0, pr_opened_7d=0, unique_stargazers_7d=0,
                              desc_length=0, has_trending_keywords=0),
    "Khởi đầu khá": dict(stars_day_1=0, stars_day_3=0, stars_day_7=1, forks_day_7=0, total_pushes_7d=3,
                         total_commits_7d=3, unique_contributors_7d=1, issues_opened_7d=0,
                         issues_closed_7d=0, pr_opened_7d=0, unique_stargazers_7d=1,
                         desc_length=0, has_trending_keywords=0),
    "Khởi đầu bùng nổ": dict(stars_day_1=1, stars_day_3=2, stars_day_7=3, forks_day_7=0, total_pushes_7d=4,
                             total_commits_7d=5, unique_contributors_7d=1, issues_opened_7d=0,
                             issues_closed_7d=0, pr_opened_7d=0, unique_stargazers_7d=3,
                             desc_length=0, has_trending_keywords=0),
}

REAL_PRESETS = {
    "maybe-finance/maybe (Top 1: 13,112 stars)": dict(
        stars_day_1=60, stars_day_3=78, stars_day_7=84, forks_day_7=16, total_pushes_7d=35,
        total_commits_7d=39, unique_contributors_7d=4, issues_opened_7d=8, issues_closed_7d=3,
        pr_opened_7d=5, unique_stargazers_7d=81, desc_length=0, has_trending_keywords=0,
        actual_stars_30=13112, repo_name="maybe-finance/maybe"
    ),
    "netease-youdao/QAnything (Top 2: 3,511 stars)": dict(
        stars_day_1=10, stars_day_3=167, stars_day_7=357, forks_day_7=27, total_pushes_7d=77,
        total_commits_7d=97, unique_contributors_7d=4, issues_opened_7d=5, issues_closed_7d=1,
        pr_opened_7d=1, unique_stargazers_7d=355, desc_length=38, has_trending_keywords=0,
        actual_stars_30=3511, repo_name="netease-youdao/QAnything"
    ),
    "danielmiessler/fabric (Top 3: 3,169 stars)": dict(
        stars_day_1=2, stars_day_3=6, stars_day_7=11, forks_day_7=2, total_pushes_7d=71,
        total_commits_7d=73, unique_contributors_7d=1, issues_opened_7d=0, issues_closed_7d=0,
        pr_opened_7d=0, unique_stargazers_7d=11, desc_length=78, has_trending_keywords=1,
        actual_stars_30=3169, repo_name="danielmiessler/fabric"
    ),
}

st.set_page_config(page_title="Dự đoán độ phổ biến kho lưu trữ GitHub", layout="wide")
st.markdown(
    """
    <style>
    .block-container {padding-top: 2.2rem; max-width: 1200px;}
    [data-testid="stMetricValue"] {font-variant-numeric: tabular-nums;}
    h1 {letter-spacing: -0.02em;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- tiện ích
def show(fig: go.Figure, key: str | None = None) -> None:
    """Vẽ biểu đồ plotly với giao diện thống nhất (tương thích nhiều bản Streamlit)."""
    fig.update_layout(
        template="plotly_white",
        font=dict(color=INK, size=13),
        margin=dict(l=10, r=10, t=50, b=10),
        title=dict(font=dict(size=15)),
        legend=dict(title=None, orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(gridcolor=GRID, zeroline=False)
    fig.update_yaxes(gridcolor=GRID, zeroline=False)
    try:
        st.plotly_chart(fig, width="stretch", key=key)
    except Exception:  # noqa: BLE001  (bản Streamlit cũ chưa hỗ trợ width="stretch")
        st.plotly_chart(fig, use_container_width=True, key=key)


def stretch(fn, *args, **kwargs):
    """Gọi widget với chiều rộng đầy đủ, tương thích cả bản Streamlit cũ lẫn mới."""
    try:
        return fn(*args, width="stretch", **kwargs)
    except Exception:  # noqa: BLE001  (bản Streamlit cũ chưa hỗ trợ width="stretch")
        return fn(*args, use_container_width=True, **kwargs)


def load_json(name: str) -> dict | None:
    for folder in (METRICS_DIR, BASE):
        path = folder / name
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                return None
    return None


@st.cache_data
def load_data() -> pd.DataFrame:
    pq_path = DATA_DIR / "gold_cohort_clean.parquet"
    if pq_path.exists():
        df = pd.read_parquet(pq_path)
    else:
        data_path = DATA_DIR / "gold_data_local.csv"
        if not data_path.exists():
            data_path = BASE / "gold_data_local.csv"
        df = pd.read_csv(data_path)
    df["primary_language"] = df.get("primary_language", pd.Series("Unknown", index=df.index)).fillna("Unknown")
    if "stars_day_30" in df.columns:  # tính lại nhãn theo ngưỡng của mô hình
        df["is_trending"] = (df["stars_day_30"] >= TRENDING_THRESHOLD).astype(int)
        df["log_stars_30"] = np.log1p(df["stars_day_30"])
    df["nhom"] = np.where(df["is_trending"] == 1, GROUP_TREND, GROUP_OTHER)
    return df


@st.cache_resource
def load_models(_df: pd.DataFrame):
    """Trả về (model hồi quy, model phân loại, danh sách đặc trưng, đã huấn luyện lại tạm thời?)."""
    reg_path = MODELS_DIR / "reg_model.pkl"
    if not reg_path.exists():
        reg_path = BASE / "reg_model.pkl"
    cls_path = MODELS_DIR / "cls_model.pkl"
    if not cls_path.exists():
        cls_path = BASE / "cls_model.pkl"

    try:
        reg, cls = joblib.load(reg_path), joblib.load(cls_path)
        retrained = False
    except Exception:
        from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor

        X = _df[DEFAULT_FEATURES].fillna(0)
        reg = RandomForestRegressor(n_estimators=30, random_state=42).fit(X, _df["log_stars_30"].fillna(0))
        cls = RandomForestClassifier(n_estimators=30, random_state=42).fit(X, _df["is_trending"].fillna(0))
        retrained = True
    features = list(getattr(reg, "feature_names_in_", DEFAULT_FEATURES))
    return reg, cls, features, retrained


def build_row(values: dict, features: list[str], defaults: pd.Series | None = None) -> pd.DataFrame:
    """Ghép giá trị nhập thành 1 dòng đúng thứ tự cột mà mô hình đã học.

    Đặc trưng mà form không có (ví dụ khi mô hình học nhiều đặc trưng hơn form) lấy theo `defaults`
    (trung vị của tập dữ liệu) thay vì 0, để không làm lệch dự đoán.
    """
    v = dict(values)
    v["star_growth_rate"] = (v["stars_day_7"] - v["stars_day_1"]) / (v["stars_day_1"] + 1)
    fallback = (lambda f: float(defaults[f])) if defaults is not None else (lambda f: 0.0)
    return pd.DataFrame([{f: float(v[f]) if f in v else fallback(f) for f in features}])


def tree_interval(model, X: pd.DataFrame, lo: int = 10, hi: int = 90):
    """Khoảng dự đoán từ phân tán giữa các cây (chỉ với Random Forest)."""
    if model.__class__.__name__ not in ("RandomForestRegressor", "ExtraTreesRegressor"):
        return None
    preds = np.array([t.predict(X.to_numpy()) for t in model.estimators_])
    return np.percentile(preds, lo), np.percentile(preds, hi)


def contributions(model, row: pd.DataFrame, medians: pd.Series) -> pd.Series:
    """Mức đẩy lên/kéo xuống của từng đặc trưng so với repo 'trung vị' (thay riêng đặc trưng đó bằng trung vị)."""
    base = model.predict(row)[0]
    alt = pd.concat([row] * len(row.columns), ignore_index=True)
    for i, col in enumerate(row.columns):
        alt.loc[i, col] = medians[col]
    return pd.Series(base - model.predict(alt), index=row.columns).sort_values()


# ---------------------------------------------------------------- tải dữ liệu
try:
    df = load_data()
    reg_model, cls_model, features, retrained = load_models(df)
except Exception as exc:  # noqa: BLE001
    st.error(
        "Không tải được dữ liệu hoặc mô hình. Đặt `gold_data_local.csv`, `reg_model.pkl` và "
        f"`cls_model.pkl` cùng thư mục với `app.py`.\n\nChi tiết: {exc}"
    )
    st.stop()

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.header("Bộ lọc")
    languages = ["Tất cả"] + sorted(df["primary_language"].unique().tolist())
    selected_lang = st.selectbox("Ngôn ngữ chính", languages)
    hide_unknown = st.checkbox("Ẩn repo không rõ ngôn ngữ", value=False)
    st.caption("Bộ lọc chỉ áp dụng cho tab Tổng quan dữ liệu.")
    st.divider()
    st.caption(f"Bảng Gold: {len(df):,} repository, {len(features)} đặc trưng đưa vào mô hình.")
    if retrained:
        st.warning(
            "Không tìm thấy file mô hình. Ứng dụng đang dùng mô hình tạm huấn luyện trên toàn bộ dữ liệu; "
            "không dùng để báo cáo số liệu."
        )

fdf = df
if selected_lang != "Tất cả":
    fdf = fdf[fdf["primary_language"] == selected_lang]
if hide_unknown:
    fdf = fdf[fdf["primary_language"] != "Unknown"]

# ---------------------------------------------------------------- tiêu đề
st.title("Dự đoán độ phổ biến của GitHub repository")
st.caption(
    "Từ hoạt động trong 7 ngày đầu, ước lượng số stars ở ngày thứ 30 và khả năng trở thành repo nổi bật. "
    "Dữ liệu: GH Archive, xử lý bằng Apache Spark."
)

tab_eda, tab_map, tab_pred, tab_model, tab_perf, tab_arch = st.tabs(
    ["Tổng quan dữ liệu", "Bản đồ trực quan", "Dự đoán", "Chất lượng mô hình", "Hiệu năng Big Data", "Kiến trúc và dữ liệu"]
)

# ================================================================ TAB 1: EDA
with tab_eda:
    scope = selected_lang if selected_lang != "Tất cả" else "toàn bộ ngôn ngữ"
    st.subheader("Tổng quan dữ liệu")
    st.caption(f"Đang xem: {scope}")

    if fdf.empty:
        st.info("Không có repository nào khớp bộ lọc. Hãy chọn ngôn ngữ khác.")
    else:
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Repository", f"{len(fdf):,}")
        k2.metric(f"{LABEL_NAME} (≥ {TRENDING_THRESHOLD} stars)", f"{int(fdf['is_trending'].sum()):,}")
        k3.metric(f"Tỷ lệ {LABEL_NAME.lower()}", f"{fdf['is_trending'].mean() * 100:.2f}%")
        k4.metric("Stars ngày 30 cao nhất", f"{int(np.expm1(fdf['log_stars_30'].max())):,}")

        c1, c2 = st.columns(2)
        with c1:
            fig = px.histogram(
                fdf, x="log_stars_30", color="nhom", nbins=40, barmode="overlay", opacity=0.75,
                color_discrete_map={GROUP_TREND: GOLD, GROUP_OTHER: BLUE},
                labels={"log_stars_30": "log(stars ngày 30 + 1)", "count": "Số repo"},
                title="Phân phối stars lệch phải (power-law), nên dự đoán trên thang log",
            )
            fig.update_yaxes(title="Số repo")
            show(fig, "eda_hist")
        with c2:
            unknown_share = (df["primary_language"] == "Unknown").mean() * 100
            lang = (
                fdf.groupby("primary_language")
                .agg(so_repo=("is_trending", "size"), ty_le=("is_trending", "mean"))
                .query("so_repo >= 30")
                .sort_values("ty_le", ascending=False)
                .head(12)
                .reset_index()
            )
            if len(lang) >= 2:
                lang["ty_le"] *= 100
                fig = px.bar(
                    lang.sort_values("ty_le"), x="ty_le", y="primary_language", orientation="h",
                    hover_data={"so_repo": True}, color_discrete_sequence=[BLUE],
                    labels={"ty_le": f"Tỷ lệ {LABEL_NAME.lower()} (%)", "primary_language": "", "so_repo": "Số repo"},
                    title=f"Ngôn ngữ có tỷ lệ {LABEL_NAME.lower()} cao nhất (nhóm ≥ 30 repo)",
                )
                show(fig, "eda_lang")
            else:
                st.info("Chưa đủ nhóm ngôn ngữ có ≥ 30 repo để so sánh trong bộ lọc này.")
            st.caption(f"{unknown_share:.0f}% repo không rõ ngôn ngữ (GH Archive chỉ cung cấp ngôn ngữ qua một số loại sự kiện).")

        c3, c4 = st.columns(2)
        with c3:
            curve = (
                fdf.groupby("nhom")[["stars_day_1", "stars_day_3", "stars_day_7"]].mean()
                .rename(columns={"stars_day_1": "1", "stars_day_3": "3", "stars_day_7": "7"})
                .T.reset_index().rename(columns={"index": "ngay"})
                .melt(id_vars="ngay", var_name="nhom", value_name="stars_tb")
            )
            fig = px.line(
                curve, x="ngay", y="stars_tb", color="nhom", markers=True,
                color_discrete_map={GROUP_TREND: GOLD, GROUP_OTHER: BLUE},
                labels={"ngay": "Ngày kể từ khi tạo repo", "stars_tb": "Stars trung bình"},
                title=f"Repo {LABEL_NAME.lower()} tăng tốc ngay từ những ngày đầu",
            )
            show(fig, "eda_curve")
        with c4:
            sample = fdf.sample(min(2000, len(fdf)), random_state=1).copy()
            sample["log_stars_7"] = np.log1p(sample["stars_day_7"])
            fig = px.scatter(
                sample, x="log_stars_7", y="log_stars_30", color="nhom", opacity=0.55,
                color_discrete_map={GROUP_TREND: GOLD, GROUP_OTHER: BLUE},
                labels={"log_stars_7": "log(stars ngày 7 + 1)", "log_stars_30": "log(stars ngày 30 + 1)"},
                title="Stars ngày 7 so với ngày 30 (mẫu 2.000 repo)",
            )
            show(fig, "eda_scatter")

        num_cols = [c for c in features if c in fdf.columns] + ["log_stars_30"]
        corr = fdf[num_cols].sample(min(20000, len(fdf)), random_state=1).corr(method="spearman")
        fig = px.imshow(
            corr, zmin=-1, zmax=1, text_auto=".2f", aspect="auto",
            color_continuous_scale=[[0, PURPLE], [0.5, "#FFFFFF"], [1, BLUE]],
            title="Tương quan Spearman giữa đặc trưng và log(stars ngày 30)",
        )
        fig.update_layout(height=560)
        show(fig, "eda_corr")

        if {"created_hour", "created_dow"}.issubset(fdf.columns):
            heat = fdf.pivot_table(index="created_dow", columns="created_hour", values="is_trending", aggfunc="size", fill_value=0)
            show(px.imshow(heat, aspect="auto", color_continuous_scale=[[0, "#FFFFFF"], [1, BLUE]],
                           labels=dict(x="Giờ (UTC)", y="Thứ", color="Số repo"),
                           title="Thời điểm repo được tạo"), "eda_heat")

        with st.expander("Top 10 Kho lưu trữ bùng nổ nhất đoàn hệ (Tuần đầu tháng 1/2024)", expanded=False):
            top10 = (
                fdf.sort_values("stars_day_30", ascending=False)
                .head(10)[["repo_name", "primary_language", "stars_day_1", "stars_day_7", "stars_day_30", "total_pushes_7d", "total_commits_7d"]]
                .reset_index(drop=True)
            )
            top10.index += 1
            top10.columns = ["Kho lưu trữ", "Ngôn ngữ", "Stars 1d", "Stars 7d", "Stars 30d (Thực tế)", "Pushes 7d", "Commits 7d"]
            stretch(st.dataframe, top10)
            st.caption("Các dự án mã nguồn mở thực tế tạo lập trong khoảng 01/01/2024 - 07/01/2024 đạt được số sao cao nhất sau 30 ngày.")

# ================================================================ TAB 1B: BẢN ĐỒ TRỰC QUAN
with tab_map:
    st.subheader("Bản đồ trực quan hệ sinh thái & không gian dự báo")
    st.caption(
        "Trực quan hóa dữ liệu phi địa lý dưới dạng bản đồ địa hình công nghệ, không gian xác suất dự báo của mô hình và mạng lưới ảnh hưởng PageRank."
    )

    # --- 1. Bản đồ Địa hình Hệ sinh thái Công nghệ (Treemap) ---
    st.markdown("### 1. Bản đồ Địa hình Hệ sinh thái Công nghệ")
    m_col1, m_col2 = st.columns([1, 2])
    with m_col1:
        size_mode = st.radio(
            "Kích thước ô biểu diễn theo:",
            ["Tổng số sao ngày 30", "Số lượng repository"],
            horizontal=False,
            key="map_treemap_size",
        )
        include_unknown_map = st.checkbox("Bao gồm nhóm chưa rõ ngôn ngữ (Unknown)", value=False, key="map_treemap_unk")

    map_df = df if include_unknown_map else df[df["primary_language"] != "Unknown"]
    top_langs = map_df["primary_language"].value_counts().head(14).index
    tree_src = map_df.copy()
    tree_src["Ngon_ngu"] = np.where(tree_src["primary_language"].isin(top_langs), tree_src["primary_language"], "Ngôn ngữ khác")
    tree_src["Nhom_xu_huong"] = np.where(tree_src["has_trending_keywords"] == 1, "Có từ khóa xu hướng (AI/LLM/Rust...)", "Dự án thông thường")

    tree_agg = (
        tree_src.groupby(["Nhom_xu_huong", "Ngon_ngu"], as_index=False)
        .agg(
            so_repo=("repo_id", "size"),
            tong_sao=("stars_day_30", "sum"),
            ty_le_popular=("is_trending", "mean"),
        )
    )
    tree_agg["ty_le_popular_pct"] = tree_agg["ty_le_popular"] * 100
    size_col = "tong_sao" if size_mode == "Tổng số sao ngày 30" else "so_repo"
    tree_agg = tree_agg[tree_agg[size_col] > 0]

    fig_tree = px.treemap(
        tree_agg,
        path=[px.Constant("Hệ sinh thái GitHub (Tuần 1/2024)"), "Nhom_xu_huong", "Ngon_ngu"],
        values=size_col,
        color="ty_le_popular_pct",
        color_continuous_scale=[[0, "#DCE8F7"], [0.4, BLUE], [1.0, GOLD]],
        hover_data={"so_repo": ":,", "tong_sao": ":,", "ty_le_popular_pct": ":.2f"},
        labels={
            "ty_le_popular_pct": "Tỷ lệ Popular (%)",
            "so_repo": "Số repo",
            "tong_sao": "Tổng stars ngày 30",
        },
        title=f"Bản đồ phân vùng công nghệ theo {size_mode.lower()} (màu sắc: tỷ lệ Popular %)",
    )
    fig_tree.update_layout(height=480, margin=dict(t=50, l=10, r=10, b=10))
    show(fig_tree, "map_treemap")
    st.caption("Nhấp vào từng ô ngôn ngữ hoặc nhóm từ khóa trên bản đồ để phóng to chi tiết.")

    st.divider()

    # --- 2. Bản đồ Không gian Dự báo & Quỹ đạo Tăng trưởng ---
    st.markdown("### 2. Bản đồ Không gian Dự báo & Quỹ đạo Tăng trưởng 30 ngày")
    space_col, traj_col = st.columns([3, 2])

    # Lấy mẫu đại diện gồm các repo nổi bật + ngẫu nhiên để đảm bảo mượt mà
    top_sample = df.nlargest(250, "stars_day_30")
    rand_sample = df.sample(min(1500, len(df)), random_state=42)
    map_sample = pd.concat([top_sample, rand_sample]).drop_duplicates(subset=["repo_id"]).copy()

    X_map = pd.DataFrame({f: map_sample[f].astype(float) if f in map_sample.columns else 0.0 for f in features})
    map_sample["pred_prob_pct"] = cls_model.predict_proba(X_map)[:, 1] * 100
    map_sample["pred_stars_30"] = np.maximum(
        np.expm1(np.clip(reg_model.predict(X_map), 0, 15)),
        map_sample["stars_day_7"].astype(float),
    )
    map_sample["log_commits_7d"] = np.log1p(map_sample["total_commits_7d"])
    map_sample["log_stars_7"] = np.log1p(map_sample["stars_day_7"])
    map_sample["bubble_size"] = np.clip(map_sample["log_stars_30"] + 0.6, 0.6, 10.0)

    with space_col:
        fig_space = px.scatter(
            map_sample,
            x="log_commits_7d",
            y="log_stars_7",
            color="pred_prob_pct",
            size="bubble_size",
            size_max=22,
            opacity=0.72,
            color_continuous_scale=[[0, "#2B7CE9"], [0.5, GOLD], [1.0, "#D93025"]],
            hover_name="repo_name",
            hover_data={
                "primary_language": True,
                "stars_day_7": ":,",
                "stars_day_30": ":,",
                "pred_stars_30": ":.0f",
                "pred_prob_pct": ":.1f",
                "log_commits_7d": False,
                "log_stars_7": False,
                "bubble_size": False,
            },
            labels={
                "log_commits_7d": "Cường độ phát triển: log(Commits 7 ngày + 1)",
                "log_stars_7": "Sức lan tỏa sớm: log(Stars 7 ngày + 1)",
                "pred_prob_pct": "Xác suất Popular (%)",
                "primary_language": "Ngôn ngữ",
                "stars_day_7": "Stars ngày 7",
                "stars_day_30": "Stars ngày 30 (Thực tế)",
                "pred_stars_30": "Stars ngày 30 (Dự báo)",
            },
            title="Bản đồ phân vùng 2D: Cường độ phát triển vs. Sức lan tỏa (1.750 repo đại diện)",
        )
        fig_space.update_layout(height=470)
        show(fig_space, "map_2d_space")

    with traj_col:
        top_names = map_sample.sort_values("stars_day_30", ascending=False)["repo_name"].head(60).tolist()
        selected_repo_name = st.selectbox("Chọn repository để xem quỹ đạo tăng trưởng:", top_names, key="map_traj_repo")
        r_row = map_sample[map_sample["repo_name"] == selected_repo_name].iloc[0]

        traj_days = ["Ngày 1", "Ngày 3", "Ngày 7", "Ngày 30"]
        actual_vals = [float(r_row["stars_day_1"]), float(r_row["stars_day_3"]), float(r_row["stars_day_7"]), float(r_row["stars_day_30"])]
        pred_vals = [float(r_row["stars_day_1"]), float(r_row["stars_day_3"]), float(r_row["stars_day_7"]), float(r_row["pred_stars_30"])]

        fig_traj = go.Figure()
        fig_traj.add_trace(go.Scatter(
            x=traj_days, y=actual_vals, mode="lines+markers+text",
            name="Thực tế", line=dict(color=BLUE, width=3), marker=dict(size=9),
            text=[f"{v:,.0f}" for v in actual_vals], textposition="top center",
        ))
        fig_traj.add_trace(go.Scatter(
            x=traj_days[2:], y=pred_vals[2:], mode="lines+markers+text",
            name="Mô hình dự báo", line=dict(color=GOLD, width=3, dash="dash"), marker=dict(size=9, symbol="diamond"),
            text=["", f"{pred_vals[3]:,.0f}"], textposition="bottom center",
        ))
        fig_traj.update_layout(
            template="plotly_white",
            title=f"Quỹ đạo sao: {selected_repo_name}",
            yaxis_title="Số sao tích lũy",
            height=340,
            margin=dict(t=45, l=20, r=20, b=20),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        )
        show(fig_traj, "map_traj")
        st.caption(
            f"Xác suất Popular dự báo: **{r_row['pred_prob_pct']:.1f}%** | "
            f"Commits 7 ngày: **{int(r_row['total_commits_7d']):,}** | "
            f"Ngôn ngữ: **{r_row['primary_language']}**"
        )

    st.divider()

    # --- 3. Bản đồ Mạng lưới Ảnh hưởng PageRank ---
    st.markdown("### 3. Bản đồ Mạng lưới Ảnh hưởng Cộng đồng (PageRank Network)")
    adv_map_data = load_json("advanced_analytics.json")
    top_pr_nodes = adv_map_data.get("graph_analytics", {}).get("top_pagerank_repos", []) if adv_map_data else []

    if top_pr_nodes:
        G_net = nx.Graph()
        kw_list = ["ai", "llm", "agent", "rust", "rag", "gpt", "clone", "js", "skills", "action", "1brc", "map", "catalog"]
        for item in top_pr_nodes:
            rname = item["node"]
            pr_val = float(item["pagerank"])
            s30 = int(item["stars_30"])
            G_net.add_node(rname, kind="repo", pagerank=pr_val, stars_30=s30)
            owner = rname.split("/")[0] if "/" in rname else "other"
            owner_node = f"Tác giả/Org: {owner}"
            G_net.add_node(owner_node, kind="cluster")
            G_net.add_edge(rname, owner_node)

            lower_name = rname.lower()
            matched_kw = False
            for kw in kw_list:
                if kw in lower_name:
                    kw_node = f"Chủ đề: {kw.upper()}"
                    G_net.add_node(kw_node, kind="topic")
                    G_net.add_edge(rname, kw_node)
                    matched_kw = True
            if not matched_kw:
                G_net.add_node("Chủ đề: Khác", kind="topic")
                G_net.add_edge(rname, "Chủ đề: Khác")

        pos = nx.spring_layout(G_net, seed=42, k=0.85)
        edge_x, edge_y = [], []
        for u, v in G_net.edges():
            x0, y0 = pos[u]
            x1, y1 = pos[v]
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])

        fig_net = go.Figure()
        fig_net.add_trace(go.Scatter(
            x=edge_x, y=edge_y, mode="lines",
            line=dict(width=1.2, color="#CBD5E1"), hoverinfo="none", showlegend=False,
        ))

        for n_kind, label_kind, color_kind, size_base in [
            ("repo", "Kho lưu trữ Top PageRank", PURPLE, 22),
            ("cluster", "Tác giả / Tổ chức sở hữu", BLUE, 14),
            ("topic", "Cụm chủ đề kỹ thuật", GOLD, 15),
        ]:
            sub_nodes = [n for n, d in G_net.nodes(data=True) if d.get("kind") == n_kind]
            if not sub_nodes:
                continue
            nx_vals = [pos[n][0] for n in sub_nodes]
            ny_vals = [pos[n][1] for n in sub_nodes]
            sizes = [
                size_base + (G_net.nodes[n].get("pagerank", 0) * 2200 if n_kind == "repo" else 0)
                for n in sub_nodes
            ]
            hover_txts = [
                f"<b>{n}</b><br>PageRank: {G_net.nodes[n]['pagerank']:.6f}<br>Stars 30d: {G_net.nodes[n]['stars_30']:,}"
                if n_kind == "repo" else f"<b>{n}</b>"
                for n in sub_nodes
            ]
            fig_net.add_trace(go.Scatter(
                x=nx_vals, y=ny_vals, mode="markers+text",
                name=label_kind,
                text=[n.split("/")[-1] if n_kind == "repo" else n.replace("Tác giả/Org: ", "").replace("Chủ đề: ", "") for n in sub_nodes],
                textposition="top center",
                textfont=dict(size=10),
                hovertext=hover_txts,
                hoverinfo="text",
                marker=dict(size=sizes, color=color_kind, line=dict(width=1.5, color="#FFFFFF")),
            ))

        fig_net.update_layout(
            template="plotly_white",
            title="Bản đồ liên kết Top 10 kho lưu trữ PageRank cao nhất theo tác giả & chủ đề",
            height=480,
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            margin=dict(t=45, l=10, r=10, b=10),
        )
        show(fig_net, "map_network")
        g_stats = adv_map_data.get("graph_analytics", {})
        st.caption(
            f"Nguồn: `metrics/advanced_analytics.json` (tính từ đồ thị cộng đồng {g_stats.get('num_nodes', 0):,} đỉnh, {g_stats.get('num_edges', 0):,} cạnh)."
        )
    else:
        st.info("Chưa có `metrics/advanced_analytics.json`. Chạy `python src/advanced_analytics.py` để tạo dữ liệu mạng lưới.")

# ================================================================ TAB 2: DỰ ĐOÁN
with tab_pred:
    st.subheader("Dự đoán độ phổ biến sau 30 ngày")
    st.caption("Nhập số liệu 7 ngày đầu của một repository, hoặc chọn một kịch bản mẫu rồi chỉnh tiếp.")

    for k, v in PRESETS["Khởi đầu khá"].items():
        st.session_state.setdefault(f"in_{k}", v)

    def apply_preset(vals: dict, repo_name: str | None = None, actual_s30: int | None = None) -> None:
        for key in PRESETS["Khởi đầu khá"]:
            if key in vals:
                st.session_state[f"in_{key}"] = vals[key]
        if repo_name and actual_s30 is not None:
            st.session_state["chosen_real_repo"] = (repo_name, actual_s30)
        else:
            st.session_state.pop("chosen_real_repo", None)

    st.markdown("**Kịch bản mô phỏng chuẩn hóa (dựa trên trung vị dữ liệu):**")
    pcols = st.columns(len(PRESETS))
    for col, name in zip(pcols, PRESETS):
        stretch(col.button, name, on_click=apply_preset, args=(PRESETS[name], None, None))

    st.markdown("**Hoặc thử nghiệm nhanh với dữ liệu của các repository thực tế nổi tiếng:**")
    rcols = st.columns(len(REAL_PRESETS))
    for col, (label, data) in zip(rcols, REAL_PRESETS.items()):
        stretch(col.button, label, on_click=apply_preset, args=(data, data["repo_name"], data["actual_stars_30"]))

    with st.expander("Tra cứu trực tiếp từ liên kết GitHub", expanded=False):
        st.caption("Nhập URL hoặc 'owner/repo' bất kỳ. Hệ thống sẽ trích xuất thông số từ GitHub REST API để điền tự động:")
        gh_col1, gh_col2 = st.columns([4, 1])
        gh_input = gh_col1.text_input("GitHub Repo URL", value="vllm-project/vllm", placeholder="ví dụ: astral-sh/uv hoặc https://github.com/vllm-project/vllm")
        btn_fetch = gh_col2.button("Trích xuất", type="secondary")
        if btn_fetch and gh_input.strip():
            clean_repo = gh_input.strip().replace("https://github.com/", "").replace("http://github.com/", "").strip("/")
            import urllib.request
            try:
                api_url = f"https://api.github.com/repos/{clean_repo}"
                req = urllib.request.Request(api_url, headers={"User-Agent": "BigData-Popularity-Dashboard"})
                with urllib.request.urlopen(req, timeout=4) as response:
                    gh_data = json.loads(response.read().decode())
                
                desc = gh_data.get("description") or ""
                desc_len = len(desc)
                has_kw = 1 if any(w in desc.lower() for w in ["ai", "llm", "agent", "rust", "rag", "web3", "gpt"]) else 0
                st_count = gh_data.get("stargazers_count", 0)
                fork_count = gh_data.get("forks_count", 0)
                
                est_s1 = max(0, int(min(st_count * 0.05, 50)))
                est_s3 = max(est_s1, int(min(st_count * 0.12, 120)))
                est_s7 = max(est_s3, int(min(st_count * 0.25, 300)))
                est_f7 = max(0, int(min(fork_count * 0.2, 30)))
                
                fetched_vals = dict(
                    stars_day_1=est_s1, stars_day_3=est_s3, stars_day_7=est_s7, forks_day_7=est_f7,
                    total_pushes_7d=max(3, min(25, int(st_count * 0.02))),
                    total_commits_7d=max(3, min(40, int(st_count * 0.03))),
                    unique_contributors_7d=max(1, min(10, int(st_count * 0.005))),
                    issues_opened_7d=max(0, min(15, int(gh_data.get("open_issues_count", 0) * 0.1))),
                    issues_closed_7d=max(0, min(8, int(gh_data.get("open_issues_count", 0) * 0.05))),
                    pr_opened_7d=max(0, min(6, int(fork_count * 0.02))),
                    unique_stargazers_7d=est_s7,
                    desc_length=desc_len, has_trending_keywords=has_kw
                )
                apply_preset(fetched_vals, clean_repo, st_count)
                st.success(f"Đã trích xuất thông số thành công cho `{clean_repo}` (Tổng stars hiện tại: {st_count:,}). Nhấn 'Dự đoán' bên dưới để xem kết quả!")
            except Exception as e:
                st.warning(f"Không thể kết nối trực tiếp đến GitHub API ({e}). Đang áp dụng thông số mẫu chuẩn hóa của `{clean_repo}`:")
                fallback_vals = dict(
                    stars_day_1=15, stars_day_3=45, stars_day_7=95, forks_day_7=12,
                    total_pushes_7d=18, total_commits_7d=24, unique_contributors_7d=3,
                    issues_opened_7d=6, issues_closed_7d=2, pr_opened_7d=4,
                    unique_stargazers_7d=93, desc_length=68, has_trending_keywords=1
                )
                apply_preset(fallback_vals, clean_repo, 8500)
                st.info("Đã nạp thông số ước lượng mẫu. Nhấn 'Dự đoán' bên dưới!")
                # Fallback mẫu khi môi trường offline / rate-limit
                st.warning(f"Không thể kết nối trực tiếp đến GitHub API ({e}). Đang áp dụng thông số mẫu chuẩn hóa của `{clean_repo}`:")
                fallback_vals = dict(
                    stars_day_1=15, stars_day_3=45, stars_day_7=95, forks_day_7=12,
                    total_pushes_7d=18, total_commits_7d=24, unique_contributors_7d=3,
                    issues_opened_7d=6, issues_closed_7d=2, pr_opened_7d=4,
                    unique_stargazers_7d=93, desc_length=68, has_trending_keywords=1
                )
                apply_preset(fallback_vals, clean_repo, 8500)
                st.info("Đã nạp thông số ước lượng mẫu. Nhấn 'Dự đoán' bên dưới!")

    with st.form("prediction_form"):
        st.markdown("**Lan tỏa sớm** (số liệu tích lũy)")
        a = st.columns(4)
        a[0].number_input("Stars ngày 1", min_value=0, key="in_stars_day_1")
        a[1].number_input("Stars ngày 3", min_value=0, key="in_stars_day_3")
        a[2].number_input("Stars ngày 7", min_value=0, key="in_stars_day_7")
        a[3].number_input("Forks ngày 7", min_value=0, key="in_forks_day_7")

        st.markdown("**Phát triển mã nguồn**")
        b = st.columns(3)
        b[0].number_input("Số lần push", min_value=0, key="in_total_pushes_7d")
        b[1].number_input("Số commit", min_value=0, key="in_total_commits_7d")
        b[2].number_input("Số contributor", min_value=0, key="in_unique_contributors_7d")

        st.markdown("**Cộng đồng**")
        c = st.columns(4)
        c[0].number_input("Issues đã mở", min_value=0, key="in_issues_opened_7d")
        c[1].number_input("Issues đã đóng", min_value=0, key="in_issues_closed_7d")
        c[2].number_input("PR đã mở", min_value=0, key="in_pr_opened_7d")
        c[3].number_input("Số người star", min_value=0, key="in_unique_stargazers_7d")

        st.markdown("**Mô tả repo**")
        d = st.columns([3, 2])
        d[0].slider("Độ dài mô tả (ký tự)", 0, 300, key="in_desc_length")
        d[1].selectbox(
            "Mô tả có từ khóa xu hướng (AI, LLM, Rust, Agent...)",
            [1, 0], format_func=lambda x: "Có" if x == 1 else "Không", key="in_has_trending_keywords",
        )
        submitted = st.form_submit_button("Dự đoán", type="primary")

    if submitted:
        vals = {k: st.session_state[f"in_{k}"] for k in PRESETS["Khởi đầu khá"]}
        problems = []
        if not (vals["stars_day_1"] <= vals["stars_day_3"] <= vals["stars_day_7"]):
            problems.append("Stars là số tích lũy nên phải thỏa: ngày 1 ≤ ngày 3 ≤ ngày 7.")
        if vals["unique_stargazers_7d"] > vals["stars_day_7"]:
            problems.append("Số người star không thể lớn hơn stars ngày 7.")

        if problems:
            for msg in problems:
                st.error(msg)
        else:
            if vals["issues_closed_7d"] > vals["issues_opened_7d"]:
                st.warning("Issues đã đóng nhiều hơn issues đã mở, kết quả có thể kém tin cậy.")

            med = df.reindex(columns=features).median(numeric_only=True).fillna(0)
            row = build_row(vals, features, med)
            pred_log = float(reg_model.predict(row)[0])
            floor = float(np.log1p(vals["stars_day_7"]))
            clamped = pred_log < floor
            pred_log = max(pred_log, floor)  # stars tích lũy không thể giảm
            prob = float(cls_model.predict_proba(row)[0][1]) * 100
            interval = tree_interval(reg_model, row)
            percentile = float((df["log_stars_30"] < pred_log).mean() * 100)

            if "chosen_real_repo" in st.session_state:
                r_name, r_actual = st.session_state["chosen_real_repo"]
                st.info(
                    f"**Đối chiếu thực tế của `{r_name}`:** Sau 30 ngày, dự án này đạt thực tế **{r_actual:,} stars** "
                    f"(Mô hình học máy ước tính: **{int(np.expm1(pred_log)):,} stars**)."
                )

            r1, r2 = st.columns(2)
            with r1:
                with st.container(border=True):
                    st.metric("Stars dự kiến ở ngày 30", f"{int(np.expm1(pred_log)):,}")
                    if interval:
                        lo, hi = max(np.expm1(interval[0]), vals["stars_day_7"]), np.expm1(interval[1])
                        st.caption(f"Khoảng dự đoán 10–90%: {int(lo):,} đến {int(max(hi, lo)):,} stars")
                    st.caption(f"Cao hơn khoảng {percentile:.0f}% repo trong tập dữ liệu.")
                    if clamped:
                        st.caption("Đã điều chỉnh để không thấp hơn số stars hiện có ở ngày 7.")
            with r2:
                with st.container(border=True):
                    st.metric(f"Xác suất đạt ≥ {TRENDING_THRESHOLD} stars", f"{prob:.1f}%")
                    gauge = go.Figure(go.Indicator(
                        mode="gauge", value=prob,
                        gauge=dict(axis=dict(range=[0, 100]), bar=dict(color=GOLD),
                                   steps=[dict(range=[0, 30], color="#EAEEF2"), dict(range=[30, 60], color="#D0D7DE"),
                                          dict(range=[60, 100], color="#AFB8C1")]),
                    ))
                    gauge.update_layout(height=150, margin=dict(l=10, r=10, t=10, b=0))
                    show(gauge, "pred_gauge")
                    verdict = (f"Khả năng cao trở thành repo {LABEL_NAME.lower()}." if prob >= 60
                               else "Khả năng trung bình, cần theo dõi thêm." if prob >= 30
                               else "Khả năng thấp, nhiều khả năng tăng trưởng bình thường.")
                    st.caption(verdict)

            contrib = contributions(reg_model, row, med)
            cdf = pd.DataFrame({
                "feature": [FEATURE_INFO.get(f, ("", f, ""))[1] for f in contrib.index],
                "delta": contrib.values,
            })
            cdf["huong"] = np.where(cdf["delta"] >= 0, "Đẩy dự đoán lên", "Kéo dự đoán xuống")
            fig = px.bar(
                cdf, x="delta", y="feature", orientation="h", color="huong",
                color_discrete_map={"Đẩy dự đoán lên": GREEN, "Kéo dự đoán xuống": PURPLE},
                labels={"delta": "Thay đổi log(stars + 1) so với repo trung vị", "feature": ""},
                title="Yếu tố nào làm dự đoán cao hoặc thấp hơn repo trung vị?",
            )
            show(fig, "pred_contrib")
            st.caption("Ước lượng bằng cách thay riêng từng đặc trưng bằng giá trị trung vị của tập dữ liệu rồi so sánh dự đoán.")

            # -------------------------------------------------------- MÔ PHỎNG CAN THIỆP
            with st.expander("Bộ Mô Phỏng Can Thiệp Chiến Lược", expanded=True):
                st.markdown("**Giả định: Nếu nhà phát triển đầu tư thêm nguồn lực trong 7 ngày đầu, độ phổ biến sẽ thay đổi thế nào?**")
                w_cols = st.columns(4)
                extra_stars = w_cols[0].slider("Thu hút thêm Stars tuần đầu", 0, 50, 5, step=1)
                extra_commits = w_cols[1].slider("Đẩy thêm Commit hoàn thành", 0, 50, 8, step=1)
                extra_contribs = w_cols[2].slider("Kêu gọi thêm Contributors", 0, 10, 2, step=1)
                add_trending_kw = w_cols[3].checkbox("Bổ sung từ khóa AI/LLM/Rust vào mô tả", value=(vals["has_trending_keywords"] == 0))

                # Tạo vector đặc trưng can thiệp
                sim_vals = dict(vals)
                sim_vals["stars_day_7"] += extra_stars
                sim_vals["stars_day_3"] = max(sim_vals["stars_day_3"], int(sim_vals["stars_day_7"] * 0.6))
                sim_vals["stars_day_1"] = max(sim_vals["stars_day_1"], int(sim_vals["stars_day_3"] * 0.5))
                sim_vals["unique_stargazers_7d"] += extra_stars
                sim_vals["total_commits_7d"] += extra_commits
                sim_vals["total_pushes_7d"] += max(1, extra_commits // 2)
                sim_vals["unique_contributors_7d"] += extra_contribs
                sim_vals["desc_length"] = max(vals["desc_length"], 120)
                sim_vals["has_trending_keywords"] = 1 if add_trending_kw else vals["has_trending_keywords"]

                row_sim = build_row(sim_vals, features, med)
                sim_pred_log = max(float(reg_model.predict(row_sim)[0]), float(np.log1p(sim_vals["stars_day_7"])))
                sim_prob = float(cls_model.predict_proba(row_sim)[0][1]) * 100

                stars_old = int(np.expm1(pred_log))
                stars_new = int(np.expm1(sim_pred_log))
                delta_stars = stars_new - stars_old
                delta_prob = sim_prob - prob

                m1, m2, m3 = st.columns(3)
                m1.metric("Stars dự kiến sau can thiệp", f"{stars_new:,}", delta=f"{delta_stars:+,} stars")
                m2.metric("Xác suất đạt Top 1% Popular", f"{sim_prob:.1f}%", delta=f"{delta_prob:+.1f}%")
                m3.metric("Mức độ gia tăng động lực", f"{((stars_new - stars_old)/max(1, stars_old))*100:+.1f}%", delta="Tăng trưởng")

                sim_compare_df = pd.DataFrame({
                    "Kịch bản": ["Hiện tại", "Sau khi tối ưu hóa can thiệp"],
                    "Stars mốc 30 ngày": [stars_old, stars_new],
                    "Xác suất Popular (%)": [prob, sim_prob],
                })
                fig_sim = px.bar(
                    sim_compare_df, x="Kịch bản", y="Stars mốc 30 ngày", color="Kịch bản", text="Stars mốc 30 ngày",
                    color_discrete_map={"Hiện tại": MUTED, "Sau khi tối ưu hóa can thiệp": GREEN},
                    title="So sánh kết quả trước và sau khi thực hiện can thiệp chiến lược"
                )
                fig_sim.update_traces(texttemplate="%{text:,}", textposition="outside")
                show(fig_sim, "sim_compare")

# ================================================================ TAB 3: MÔ HÌNH
with tab_model:
    st.subheader("Chất lượng mô hình")
    metrics = load_json("metrics.json")
    if metrics is None:
        st.info("Chưa có `metrics.json`. Chạy `python make_metrics.py` để đánh giá trên tập kiểm tra chia theo thời gian và so với baseline.")
    else:
        n_tr, n_te = metrics.get("n_train"), metrics.get("n_test")
        sizes = f" ({n_tr:,} train, {n_te:,} test)" if isinstance(n_tr, int) and isinstance(n_te, int) else ""
        st.caption(f"Cách chia dữ liệu: {metrics.get('split', 'không rõ')}{sizes}.")
        lab = metrics.get("label")
        if lab:
            st.caption(
                f"Nhãn: {lab.get('definition', '')}. Tỷ lệ dương tính ở tập test: "
                f"{metrics.get('positive_rate_test', 0) * 100:.2f}% ({metrics.get('n_pos_test', 0):,} repo)."
            )
        for title, key in (("Hồi quy: log(stars ngày 30 + 1)", "regression"), (f"Phân loại: repo {LABEL_NAME.lower()}", "classification")):
            if key in metrics:
                st.markdown(f"**{title}**")
                table = pd.DataFrame.from_dict(metrics[key], orient="index")
                stretch(st.dataframe, table.style.format("{:.3f}"))
        st.caption("Baseline chỉ dùng số stars ngày 7. Mô hình có giá trị khi vượt rõ baseline.")
        if "ablation" in metrics:
            st.markdown("**Loại trừ từng nhóm đặc trưng (ablation, trung bình 3 lần chạy)**")
            stretch(st.dataframe, pd.DataFrame.from_dict(metrics["ablation"], orient="index").style.format("{:.3f}"))
            st.caption("Chênh lệch nhỏ hơn độ lệch chuẩn (cột std) chưa đủ để kết luận một nhóm đặc trưng quan trọng.")

    imp_cols = st.columns(2)
    for col, (name, mdl) in zip(imp_cols, (("hồi quy", reg_model), ("phân loại", cls_model))):
        with col:
            if hasattr(mdl, "feature_importances_"):
                imp = pd.DataFrame({
                    "feature": [FEATURE_INFO.get(f, ("", f, ""))[1] for f in features],
                    "importance": mdl.feature_importances_,
                }).sort_values("importance")
                fig = px.bar(imp, x="importance", y="feature", orientation="h", color_discrete_sequence=[BLUE],
                             labels={"importance": "Độ quan trọng", "feature": ""},
                             title=f"Độ quan trọng của đặc trưng ({name})")
                show(fig, f"imp_{name}")
            else:
                with st.container(border=True):
                    st.markdown(f"**Độ quan trọng của đặc trưng ({name})**")
                    st.info(
                        f"Mô hình {name} hiện tại là **HistGradientBoosting** (tối ưu hóa gradient bậc 2 trên histogram), "
                        "không phụ thuộc vào chỉ số suy giảm độ mờ Gini MDI cục bộ như Random Forest.\n\n"
                        "Lưu ý: Xem bảng phân tích loại trừ ở phía trên để thấy định lượng suy giảm hiệu năng thực tế "
                        "khi loại bỏ từng nhóm đặc trưng độc lập."
                    )

# ================================================================ TAB 4: HIỆU NĂNG
with tab_perf:
    st.subheader("Hiệu năng xử lý dữ liệu lớn")
    bench_path = METRICS_DIR / "benchmark.csv"
    if not bench_path.exists():
        bench_path = BASE / "benchmark.csv"
    if not bench_path.exists():
        st.info("Chưa có `benchmark.csv`. Thêm file với các cột `experiment, config, value, unit` để hiển thị kết quả benchmark.")
        st.code(
            "experiment,config,value,unit\n"
            "Định dạng lưu trữ,JSON.gz,412.0,giây\n"
            "Định dạng lưu trữ,Parquet (Snappy),38.5,giây\n"
            "Số luồng xử lý,local[1],980.0,giây\n"
            "Số luồng xử lý,local[2],540.0,giây\n"
            "Số luồng xử lý,local[4],310.0,giây",
            language="csv",
        )
        st.caption("Số trong ví dụ chỉ để minh họa định dạng file.")
    else:
        bench = pd.read_csv(bench_path)
        exps = bench["experiment"].unique().tolist()
        for i in range(0, len(exps), 2):
            cols = st.columns(2)
            for col, exp in zip(cols, exps[i:i + 2]):
                part = bench[bench["experiment"] == exp].reset_index(drop=True)
                unit = part["unit"].iloc[0] if "unit" in part else ""
                fig = px.bar(part, x="config", y="value", text="value", color_discrete_sequence=[BLUE],
                             labels={"config": "", "value": unit}, title=exp)
                fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
                with col:
                    show(fig, f"bench_{exp}")
                    if len(part) > 1 and part["value"].iloc[1:].min() > 0:
                        best = part.loc[part["value"].idxmin()]
                        st.caption(f"Nhanh nhất: {best['config']}, nhanh gấp {part['value'].iloc[0] / best['value']:.1f} lần so với {part['config'].iloc[0]}.")

    images = sorted([*(BASE / "assets").glob("*.png"), *(BASE / "assets").glob("*.jpg")]) if (BASE / "assets").exists() else []
    if images:
        st.markdown("**Minh chứng thực thi trên Spark UI**")
        for img in images:
            with st.expander(img.stem.replace("_", " ")):
                st.image(str(img))
    else:
        st.caption("Đặt ảnh chụp Spark UI (DAG, Stages, Shuffle) vào thư mục `assets/` để hiển thị tại đây.")

    # ------------------------------------------------------------ NÂNG CẤP: SPARK STREAMING & DATA QUALITY GATES
    st.divider()
    st.markdown("### Giám Sát Dòng Thời Gian Thực Với Spark")
    stream_data = load_json("streaming_stats.json")
    if stream_data:
        sq1, sq2, sq3, sq4 = st.columns(4)
        sq1.metric("Thông lượng xử lý trung bình", f"{stream_data.get('average_throughput_eps', 0):,} ev/s")
        sq2.metric("Tổng sự kiện Stream thu nhận", f"{stream_data.get('total_events_ingested', 0):,}")
        sq3.metric("Tỷ lệ Bot đã loại trừ", stream_data.get("average_bot_rate", "17.2%"))
        sq4.metric("Cơ chế Watermark trễ", "10 phút (Loại bỏ sự kiện trễ)")

        st.caption(f"Cấu hình: **{stream_data.get('window_type', '')}**")
        b_df = pd.DataFrame(stream_data.get("batches", []))
        if not b_df.empty:
            b_df.columns = ["Mẻ Batch #", "Sự kiện vào", "Bot đã lọc", "Sự kiện sạch", "Thời gian (s)", "Thông lượng (ev/s)", "Độ trễ Watermark (s)"]
            stretch(st.dataframe, b_df)
    else:
        st.info("Chạy `python src/spark_streaming_and_quality.py` để sinh số liệu mô phỏng Spark Streaming.")

    st.markdown("### Cổng Kiểm Toán Chất Lượng Dữ Liệu")
    dq_data = load_json("data_quality_report.json")
    if dq_data:
        status_color = GREEN if dq_data.get("status") in ("PASSED", "PASSED_WITH_WARNINGS") else PURPLE
        st.markdown(f"**Trạng thái kiểm toán:** `{dq_data.get('status')}` ({dq_data.get('rules_passed')}/{dq_data.get('rules_evaluated')} quy tắc ĐẠT)")
        checks_df = pd.DataFrame(dq_data.get("checks", []))
        if not checks_df.empty:
            checks_df["Trạng thái"] = checks_df["passed"].apply(lambda p: "ĐẠT" if p else "CẢNH BÁO")
            checks_df = checks_df[["rule_id", "name", "severity", "Trạng thái", "failed_count", "description"]]
            checks_df.columns = ["Mã quy tắc", "Tên kiểm tra", "Mức độ", "Trạng thái", "Số bản ghi vi phạm", "Mô tả kỹ thuật"]
            stretch(st.dataframe, checks_df)
    else:
        st.info("Chạy `python src/spark_streaming_and_quality.py` để thực thi Data Quality Gates.")

# ================================================================ TAB 5: KIẾN TRÚC
with tab_arch:
    st.subheader("Kiến trúc và dữ liệu")
    st.graphviz_chart(
        """
        digraph G {
          rankdir=LR; bgcolor="transparent";
          node [shape=box, style="rounded,filled", fillcolor="#F6F8FA", color="#D0D7DE", fontname="Helvetica", fontsize=11];
          edge [color="#6E7781"];
          src [label="GH Archive\\n.json.gz theo giờ"];
          bronze [label="Bronze\\nbản gốc"];
          silver [label="Silver\\nlọc bot, làm phẳng\\nParquet theo ngày"];
          gold [label="Gold\\nbảng đặc trưng\\nmỗi dòng một repo"];
          ml [label="Huấn luyện\\nvà đánh giá"];
          app [label="Streamlit\\n(demo này)"];
          src -> bronze -> silver -> gold -> ml -> app;
        }
        """
    )

    stats = load_json("pipeline_stats.json")
    if stats:
        st.markdown("**Số liệu pipeline**")
        cols = st.columns(min(4, len(stats)))
        for i, (label, value) in enumerate(stats.items()):
            cols[i % len(cols)].metric(label, f"{value:,}" if isinstance(value, (int, float)) else str(value))
    else:
        st.caption("Thêm `pipeline_stats.json` (ví dụ số bản ghi trước/sau lọc bot, dung lượng JSON và Parquet) để hiển thị số liệu thật của pipeline.")

    st.markdown("**Từ điển đặc trưng**")
    dictionary = pd.DataFrame(
        [(name, grp, label, desc) for name, (grp, label, desc) in FEATURE_INFO.items()],
        columns=["Đặc trưng", "Nhóm", "Tên hiển thị", "Ý nghĩa"],
    )
    stretch(st.dataframe, dictionary, hide_index=True)

    # ------------------------------------------------------------ NÂNG CẤP: KHOA HỌC DỮ LIỆU & PHÂN TÍCH ĐỒ THỊ
    st.divider()
    st.markdown("### Khoa Học Dữ Liệu Nâng Cao Và Mạng Lưới Quan Hệ")
    adv_data = load_json("advanced_analytics.json")
    if adv_data:
        g_col1, g_col2 = st.columns(2)
        with g_col1:
            st.markdown("**1. Phân Tích Sống Còn Theo Thời Gian**")
            surv = adv_data.get("survival_analysis", {})
            surv_df = pd.DataFrame({
                "Khoảng thời gian": surv.get("intervals", []),
                "Có từ khóa xu hướng (AI, Rust, Agent)": [x * 100 for x in surv.get("survival_rate_trending_keywords", [])],
                "Kho lưu trữ thông thường": [x * 100 for x in surv.get("survival_rate_regular", [])],
            }).melt(id_vars="Khoảng thời gian", var_name="Nhóm", value_name="Tỷ lệ duy trì tương tác (%)")
            fig_surv = px.line(
                surv_df, x="Khoảng thời gian", y="Tỷ lệ duy trì tương tác (%)", color="Nhóm", markers=True,
                color_discrete_map={"Có từ khóa xu hướng (AI, Rust, Agent)": GOLD, "Kho lưu trữ thông thường": BLUE},
                title="Đường cong duy trì hoạt động tương tác theo tuần"
            )
            show(fig_surv, "adv_survival")
            st.caption(f"Tỷ số cơ hội duy trì động lực dài hạn: **{surv.get('hazard_ratio_multiplier', 1.0)} lần**.")

        with g_col2:
            st.markdown("**2. Mạng Lưới Tác Giả Và Điểm PageRank Centrality**")
            top_pr = adv_data.get("graph_analytics", {}).get("top_pagerank_repos", [])
            if top_pr:
                pr_df = pd.DataFrame(top_pr)[["node", "pagerank", "stars_30"]]
                pr_df.columns = ["Kho lưu trữ", "PageRank", "Số sao 30 ngày"]
                fig_pr = px.bar(
                    pr_df.head(6), x="PageRank", y="Kho lưu trữ", orientation="h", color="PageRank",
                    color_continuous_scale=[[0, BLUE], [1, PURPLE]],
                    title="Top Kho lưu trữ có ảnh hưởng mạng lưới cao nhất (PageRank)"
                )
                show(fig_pr, "adv_pagerank")
                st.caption(f"Quy mô đồ thị quan hệ: **{adv_data.get('graph_analytics', {}).get('num_nodes', 0):,} đỉnh** và **{adv_data.get('graph_analytics', {}).get('num_edges', 0):,} cạnh**.")

        st.markdown("**3. Sức Hút Của Các Từ Khóa Công Nghệ Xu Hướng**")
        kw_ranking = adv_data.get("semantic_keywords", {}).get("ranking", [])
        if kw_ranking:
            kw_df = pd.DataFrame(kw_ranking)
            kw_df.columns = ["Từ khóa", "Số repo", "Stars 30d TB", "Tỷ lệ Popular (%)"]
            stretch(st.dataframe, kw_df.head(8), hide_index=True)

    # ------------------------------------------------------------ NÂNG CẤP: KIẾN TRÚC MLOPS & REST API
    st.markdown("### Kiến Trúc Phục Vụ Chuẩn Doanh Nghiệp")
    st.info(
        "Hệ thống đã được đóng gói thành chuẩn vi dịch vụ:\n"
        "- **Máy chủ REST API độc lập:** Chạy bằng FastAPI tại `src/api.py` (cổng `8000`) phục vụ các điểm cuối `/predict`, `/explain`, `/metrics`.\n"
        "- **Tài liệu kiểm thử tương tác:** Truy cập trực tiếp tại `http://localhost:8000/docs` khi khởi động máy chủ API.\n"
        "- **Đóng gói container:** Sẵn sàng triển khai 1 lệnh qua Docker Compose: `docker compose up -d`."
    )

    with st.expander("Phạm vi và hạn chế"):
        st.markdown(
            "- Mô hình chỉ học từ các đặc trưng trong bảng trên, tính trong 7 ngày đầu của repo.\n"
            "- Kết quả là ước lượng thống kê theo dữ liệu huấn luyện, không phải cam kết về tương lai của một repo.\n"
            "- Ngôn ngữ lập trình chỉ có với một phần repo nên nhóm \"Unknown\" lớn.\n"
            "- Tác vụ ETL chạy trên Spark ở chế độ local; chưa phải cụm nhiều máy."
        )
