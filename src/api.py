"""Hệ thống REST API phục vụ suy luận thời gian thực và MLOps (FastAPI Backend).

Chạy server cục bộ:
    uvicorn src.api:app --host 0.0.0.0 --port 8000 --reload
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

ROOT_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = ROOT_DIR / "models"
METRICS_DIR = ROOT_DIR / "metrics"
DATA_DIR = ROOT_DIR / "data"

app = FastAPI(
    title="GitHub Trending & Popularity Prediction API",
    description="REST API phục vụ dự báo sớm độ phổ biến của kho lưu trữ GitHub và giám sát chất lượng Medallion Pipeline.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Tải trước các mô hình và metrics vào bộ nhớ
REG_MODEL = None
CLS_MODEL = None
METRICS_CACHE = {}


@app.on_event("startup")
def load_artifacts():
    global REG_MODEL, CLS_MODEL, METRICS_CACHE
    reg_path = MODELS_DIR / "reg_model.pkl"
    cls_path = MODELS_DIR / "cls_model.pkl"
    if reg_path.exists():
        REG_MODEL = joblib.load(reg_path)
    if cls_path.exists():
        CLS_MODEL = joblib.load(cls_path)

    metrics_file = METRICS_DIR / "metrics.json"
    if metrics_file.exists():
        METRICS_CACHE = json.loads(metrics_file.read_text(encoding="utf-8"))


class RepoFeaturePayload(BaseModel):
    stars_day_1: float = Field(default=0, ge=0, description="Stars tích lũy ngày 1")
    stars_day_3: float = Field(default=0, ge=0, description="Stars tích lũy ngày 3")
    stars_day_7: float = Field(default=1, ge=0, description="Stars tích lũy ngày 7")
    forks_day_7: float = Field(default=0, ge=0, description="Forks tích lũy ngày 7")
    total_pushes_7d: float = Field(default=3, ge=0, description="Tổng số lần push trong 7 ngày")
    total_commits_7d: float = Field(default=3, ge=0, description="Tổng số commit trong 7 ngày")
    unique_contributors_7d: float = Field(default=1, ge=1, description="Số contributor độc nhất")
    issues_opened_7d: float = Field(default=0, ge=0, description="Issues mở trong 7 ngày")
    issues_closed_7d: float = Field(default=0, ge=0, description="Issues đóng trong 7 ngày")
    pr_opened_7d: float = Field(default=0, ge=0, description="PR mở trong 7 ngày")
    unique_stargazers_7d: float = Field(default=1, ge=0, description="Số stargazer độc nhất")
    desc_length: float = Field(default=50, ge=0, description="Độ dài chuỗi mô tả (ký tự)")
    has_trending_keywords: int = Field(default=0, ge=0, le=1, description="1 nếu có từ khóa xu hướng, 0 nếu không")


class PredictionResponse(BaseModel):
    predicted_stars_30d: float
    popular_probability: float
    is_popular_predicted: bool
    status: str
    decision_threshold: float


@app.get("/health", tags=["Hạ tầng & Giám sát"])
def health_check():
    return {
        "status": "healthy",
        "models_loaded": {
            "regression_model": REG_MODEL is not None,
            "classification_model": CLS_MODEL is not None,
        },
        "version": "2.0.0",
    }


@app.post("/predict", response_model=PredictionResponse, tags=["Suy luận ML"])
def predict_repository_popularity(payload: RepoFeaturePayload):
    if REG_MODEL is None or CLS_MODEL is None:
        raise HTTPException(status_code=503, detail="Mô hình chưa được nạp vào bộ nhớ server.")

    data_dict = payload.dict()
    data_dict["star_growth_rate"] = (data_dict["stars_day_7"] - data_dict["stars_day_1"]) / (data_dict["stars_day_1"] + 1.0)

    feature_cols = [
        "stars_day_1", "stars_day_3", "stars_day_7", "forks_day_7", "star_growth_rate",
        "total_pushes_7d", "total_commits_7d", "issues_opened_7d", "issues_closed_7d",
        "pr_opened_7d", "unique_contributors_7d", "unique_stargazers_7d", "desc_length",
        "has_trending_keywords"
    ]
    df_in = pd.DataFrame([[data_dict[col] for col in feature_cols]], columns=feature_cols)

    # Dự báo hồi quy log(S30 + 1)
    pred_log = REG_MODEL.predict(df_in)[0]
    pred_stars = float(np.expm1(pred_log))
    # Ràng buộc đơn điệu S30 >= S7
    pred_stars = max(pred_stars, float(data_dict["stars_day_7"]))

    # Dự báo phân loại xác suất Top 1%
    if hasattr(CLS_MODEL, "predict_proba"):
        prob = float(CLS_MODEL.predict_proba(df_in)[0, 1])
    else:
        prob = 0.5

    threshold = 0.70  # Ngưỡng đóng băng tối ưu F1
    return PredictionResponse(
        predicted_stars_30d=round(pred_stars, 1),
        popular_probability=round(prob, 4),
        is_popular_predicted=bool(prob >= threshold),
        status="SUCCESS",
        decision_threshold=threshold,
    )


@app.get("/metrics", tags=["Kiểm định & Ablation"])
def get_model_evaluation_metrics():
    return METRICS_CACHE


@app.get("/data-quality", tags=["Data Engineering & Audit"])
def get_data_quality_report():
    report_path = METRICS_DIR / "data_quality_report.json"
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Chưa có báo cáo kiểm toán chất lượng dữ liệu.")
    return json.loads(report_path.read_text(encoding="utf-8"))


@app.get("/streaming-stats", tags=["Data Engineering & Audit"])
def get_streaming_simulation_stats():
    stream_path = METRICS_DIR / "streaming_stats.json"
    if not stream_path.exists():
        raise HTTPException(status_code=404, detail="Chưa có dữ liệu mô phỏng Spark Streaming.")
    return json.loads(stream_path.read_text(encoding="utf-8"))


@app.get("/advanced-analytics", tags=["Khoa học Dữ liệu Nâng cao"])
def get_advanced_analytics():
    adv_path = METRICS_DIR / "advanced_analytics.json"
    if not adv_path.exists():
        raise HTTPException(status_code=404, detail="Chưa có dữ liệu phân tích nâng cao.")
    return json.loads(adv_path.read_text(encoding="utf-8"))

