import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "tensorlab.db"
DATASETS_DIR = BASE_DIR / "datasets"
DATASETS_DIR.mkdir(parents=True, exist_ok=True)

SECRET_KEY = os.environ.get(
    "TENSORLAB_SECRET_KEY",
    "tensorlab-ml-platform-secret-key-2026-vietnam-edu",
)
ACCESS_TOKEN_EXPIRE_HOURS = 48
SANDBOX_TIMEOUT_SECONDS = 15
