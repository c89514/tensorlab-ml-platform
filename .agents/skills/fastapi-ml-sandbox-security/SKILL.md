---
name: fastapi-ml-sandbox-security
description: Security and engineering guidelines for extending TensorLab's FastAPI backend, SQLite/SQLAlchemy 2.0 models, stdlib JWT auth, CSV dataset uploads, and isolated Python ML sandbox. Use when modifying backend routers, auth, dataset handling, or code execution.
---

# FastAPI Backend & Python ML Sandbox Security

Follow these constraints whenever modifying `backend/app/` in **TensorLab**.

## 1. Python ML Sandbox (`backend/app/sandbox.py`)

- **Two-layer defense**:
  1. Static AST guard (`validate_user_code`) runs *before* spawning a subprocess and rejects forbidden imports (`os`, `sys`, `subprocess`, `pathlib`, `socket`, `http`, `urllib`, `requests`, `importlib`, `ctypes`, `pickle`, etc.), dangerous calls (`eval`, `exec`, `compile`, `__import__`, `open`, `getattr`, `setattr`, `delattr`, `globals`, `locals`, `vars`), and reflection dunders (`__subclasses__`, `__globals__`, `__builtins__`, `__code__`, `__mro__`, `__bases__`, `__class__`).
  2. Subprocess isolation runs `runner.py` inside a `tempfile.TemporaryDirectory()` with `timeout=SANDBOX_TIMEOUT_SECONDS` (15s), `MPLBACKEND="Agg"`, `PYTHONUTF8="1"`, and single-threaded BLAS (`OMP_NUM_THREADS="1"`).
- **Template interpolation pitfall**: When injecting Python values (`DATASETS_DIR`, `dataset_slug`, `DATASET_MAP`, `has_tests`) into `RUNNER_TEMPLATE`, ALWAYS use `repr(...)` rather than `json.dumps(...)` so `None`/`False`/`True` remain valid Python literals (`None`/`False`/`True`, not `null`/`false`/`true`).
- **Dataset path traversal protection**: `load_dataset(name)` inside `runner.py` must reject `..`, `/` and `\\`, resolve only against `DATASET_MAP`, and verify `csv_path.parent == DATASETS_DIR.resolve()`.
- **Hidden test masking**: For `is_hidden: True` test cases, catch `AssertionError` and generic `Exception` inside `runner.py` and return a generic Vietnamese hint instead of leaking hidden assertion expressions or expected values.

## 2. Authentication & Role Guard (`backend/app/auth.py`)

- **Stdlib-only crypto**: This Windows environment does not install `pyjwt`, `passlib`, or `bcrypt`. Keep password hashing on `hashlib.pbkdf2_hmac("sha256", ..., 100_000)` with a random 16-byte salt and constant-time comparison (`hmac.compare_digest`), and keep JWT tokens on pure-stdlib HS256 (`hmac` + `base64.urlsafe_b64encode`).
- **Instructor-only routes**: Protect all course, lesson, problem, dataset upload/delete, and class analytics endpoints with `Depends(require_instructor)` (which raises HTTP 403 for `student` accounts).
- **Secret exposure**: Never return `password_hash` in API responses, and never return `solution_code` from `GET /api/problems/{slug}` unless `include_solution=true` is explicitly requested or the authenticated user is an instructor.

## 3. Dataset Uploads (`backend/app/routers/datasets_router.py`)

- Sanitize user-provided `slug` with `re.sub(r"[^a-zA-Z0-9_-]", "_", ...)` before building the `.csv` filename.
- Validate uploaded bytes immediately with `pd.read_csv(...)` (rejecting empty/malformed CSVs and unlinking the temp file on error).
- Replace `np.nan` with `None` before serializing DataFrame preview rows to JSON (`df.head(20).replace({np.nan: None}).to_dict(orient="records")`).

## 4. Windows Environment & Verification Commands

- Windows PowerShell 5.1 does not support `&&` chaining; use `;` instead.
- Windows Application Control blocks `.exe` shims like `pytest.exe` and native `.node` Rollup bindings:
  - Run backend tests via `python -m pytest tests/test_api.py -v`
  - Run backend server via `python -m uvicorn app.main:app --host 127.0.0.1 --port 8000`
  - Keep `"rollup": "npm:@rollup/wasm-node@^4.34.0"` under `overrides` in `frontend/package.json` for `npm run build`.
