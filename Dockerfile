# Multi-stage single-container build for Google Cloud Run / Cloud Run console deploy
FROM node:22-slim AS frontend-builder

WORKDIR /frontend
COPY frontend/package.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

FROM python:3.13-slim AS runtime

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONUTF8=1 \
    PORT=8080 \
    TENSORLAB_STATIC_DIR=/app/static

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt && \
    python -c "import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt"

COPY backend/app ./app
COPY backend/datasets ./datasets
COPY backend/videos ./videos
COPY --from=frontend-builder /frontend/dist ./static

EXPOSE 8080

CMD ["sh", "-c", "python -m uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8080} --workers 1"]
