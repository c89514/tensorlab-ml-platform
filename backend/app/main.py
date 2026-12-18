import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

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


def _resolve_static_dir() -> Path | None:
    candidates = []
    env_dir = os.environ.get("TENSORLAB_STATIC_DIR", "").strip()
    if env_dir:
        candidates.append(Path(env_dir).resolve())
    backend_root = Path(__file__).resolve().parent.parent
    candidates.append(backend_root / "static")
    candidates.append(backend_root.parent / "frontend" / "dist")
    for cand in candidates:
        if (cand / "index.html").is_file():
            return cand
    return None


STATIC_DIR = _resolve_static_dir()

if STATIC_DIR is not None:
    assets_dir = STATIC_DIR / "assets"
    if assets_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")


@app.get("/{full_path:path}")
def serve_frontend_spa(full_path: str):
    if full_path == "api" or full_path.startswith("api/"):
        raise HTTPException(status_code=404, detail="Not Found")
    if STATIC_DIR is None:
        raise HTTPException(status_code=404, detail="Frontend bundle not found")
    static_root = STATIC_DIR.resolve()
    if full_path:
        candidate = (static_root / full_path).resolve()
        try:
            candidate.relative_to(static_root)
            if candidate.is_file():
                return FileResponse(candidate)
        except ValueError:
            pass
    return FileResponse(static_root / "index.html")
