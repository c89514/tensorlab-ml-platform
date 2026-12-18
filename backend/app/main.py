from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import SessionLocal, init_db
from .routers import (
    analytics_router,
    auth_router,
    courses_router,
    datasets_router,
    onboarding_router,
    problems_router,
)
from .seed import seed_database


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        seed_database(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="TensorLab — Nền tảng Học trực tuyến Hỗ trợ Đào tạo Học máy",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(onboarding_router.router)
app.include_router(courses_router.router)
app.include_router(problems_router.router)
app.include_router(datasets_router.router)
app.include_router(analytics_router.router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "TensorLab ML Learning Platform"}
