# Dockerfile chuẩn hóa đa dịch vụ cho Hệ thống Dự báo GitHub Popularity
FROM python:3.13-slim

WORKDIR /app

# Cài đặt các công cụ hệ thống tối thiểu
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Sao chép đặc tả gói phụ thuộc
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && pip install --no-cache-dir fastapi uvicorn networkx python-pptx

# Sao chép toàn bộ mã nguồn và cấu vật
COPY . /app

EXPOSE 8501 8000

# Mặc định khởi chạy Streamlit Dashboard
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]

