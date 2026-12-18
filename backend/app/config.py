import os
import secrets
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
_env_db_path = os.environ.get("TENSORLAB_DB_PATH", "").strip()
DB_PATH = Path(_env_db_path).resolve() if _env_db_path else (BASE_DIR / "tensorlab.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
DATASETS_DIR = BASE_DIR / "datasets"
DATASETS_DIR.mkdir(parents=True, exist_ok=True)
VIDEOS_DIR = BASE_DIR / "videos"
VIDEOS_DIR.mkdir(parents=True, exist_ok=True)


def _load_or_create_secret_key() -> str:
    env_key = os.environ.get("TENSORLAB_SECRET_KEY", "").strip()
    if env_key:
        return env_key
    key_file = BASE_DIR / ".secret_key"
    if key_file.exists():
        stored = key_file.read_text(encoding="utf-8").strip()
        if len(stored) >= 32:
            return stored
    generated = secrets.token_hex(32)
    key_file.write_text(generated, encoding="utf-8")
    return generated


SECRET_KEY = _load_or_create_secret_key()
ACCESS_TOKEN_EXPIRE_HOURS = 48

SANDBOX_TIMEOUT_SECONDS = int(os.environ.get("TENSORLAB_SANDBOX_TIMEOUT", "15"))
SANDBOX_MEMORY_LIMIT_MB = 768
SANDBOX_MAX_OUTPUT_CHARS = 20000
SANDBOX_MAX_CONCURRENT = 4
MAX_CSV_UPLOAD_BYTES = 5 * 1024 * 1024
MAX_VIDEO_UPLOAD_BYTES = 50 * 1024 * 1024
