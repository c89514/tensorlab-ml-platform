import ast
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any, Optional

from .config import DATASETS_DIR, SANDBOX_TIMEOUT_SECONDS

FORBIDDEN_MODULES = {
    "os",
    "sys",
    "subprocess",
    "shutil",
    "socket",
    "http",
    "urllib",
    "requests",
    "pathlib",
    "importlib",
    "ctypes",
    "multiprocessing",
    "threading",
    "signal",
    "webbrowser",
    "pickle",
    "marshal",
    "shelve",
    "builtins",
    "inspect",
    "gc",
    "runpy",
    "glob",
    "tempfile",
    "pty",
    "fcntl",
}

FORBIDDEN_CALLS = {
    "eval",
    "exec",
    "compile",
    "__import__",
    "open",
    "input",
    "breakpoint",
    "globals",
    "locals",
    "vars",
    "getattr",
    "setattr",
    "delattr",
}

FORBIDDEN_ATTRS = {
    "__subclasses__",
    "__globals__",
    "__builtins__",
    "__import__",
    "__loader__",
    "__spec__",
    "__code__",
    "__closure__",
    "__mro__",
    "__bases__",
    "__class__",
}


def validate_user_code(code: str) -> Optional[str]:
    """Static AST security guard for user-submitted Python ML code."""
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        line_info = f"dòng {exc.lineno}" if exc.lineno else "không xác định"
        return f"Lỗi cú pháp (SyntaxError) tại {line_info}: {exc.msg}"

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_pkg = alias.name.split(".")[0]
                if root_pkg in FORBIDDEN_MODULES:
                    return f"Bảo mật Sandbox: Không được phép import module '{root_pkg}'."
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root_pkg = node.module.split(".")[0]
                if root_pkg in FORBIDDEN_MODULES:
                    return f"Bảo mật Sandbox: Không được phép import từ module '{root_pkg}'."
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
                return f"Bảo mật Sandbox: Hàm hệ thống '{node.func.id}()' bị vô hiệu hóa."
        elif isinstance(node, ast.Attribute):
            if node.attr in FORBIDDEN_ATTRS:
                return f"Bảo mật Sandbox: Truy cập thuộc tính '{node.attr}' bị từ chối."
    return None


RUNNER_TEMPLATE = r'''
import base64
import contextlib
import io
import json
import math
import time
import traceback
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

DATASETS_DIR = Path(__DATASETS_DIR_JSON__)
DEFAULT_DATASET_SLUG = __DEFAULT_DATASET_JSON__
DATASET_MAP = __DATASET_MAP_JSON__
HAS_TESTS = __HAS_TESTS_JSON__

_metrics = {}
_plots = []
MAX_PLOTS = 6

def _json_safe(obj):
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        val = float(obj)
        if math.isnan(val) or math.isinf(val):
            return None
        return val
    if isinstance(obj, np.ndarray):
        return [_json_safe(x) for x in obj.tolist()]
    if isinstance(obj, dict):
        return {str(k): _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_json_safe(x) for x in obj]
    if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
        return None
    return obj

def log_metrics(data: dict):
    if isinstance(data, dict):
        for k, v in data.items():
            _metrics[str(k)] = _json_safe(v)

def load_dataset(name: str = None) -> pd.DataFrame:
    target = name or DEFAULT_DATASET_SLUG
    if not target:
        raise ValueError("Không có tên dataset được chỉ định.")
    clean_name = str(target).strip()
    if ".." in clean_name or "/" in clean_name or "\\" in clean_name:
        raise ValueError("Tên dataset không hợp lệ.")
    filename = DATASET_MAP.get(clean_name)
    if not filename:
        if clean_name.endswith(".csv") and clean_name in set(DATASET_MAP.values()):
            filename = clean_name
        elif f"{clean_name}.csv" in set(DATASET_MAP.values()):
            filename = f"{clean_name}.csv"
    if not filename:
        available = ", ".join(sorted(DATASET_MAP.keys()))
        raise ValueError(f"Không tìm thấy dataset '{clean_name}'. Các dataset khả dụng: {available}")
    csv_path = (DATASETS_DIR / filename).resolve()
    if csv_path.parent != DATASETS_DIR.resolve() or not csv_path.exists():
        raise FileNotFoundError(f"Không tìm thấy tệp dữ liệu '{filename}'.")
    return pd.read_csv(csv_path)

def _capture_open_figures():
    for fig_num in list(plt.get_fignums()):
        if len(_plots) >= MAX_PLOTS:
            plt.close(fig_num)
            continue
        fig = plt.figure(fig_num)
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=110, bbox_inches="tight", facecolor="#ffffff")
        buf.seek(0)
        _plots.append(base64.b64encode(buf.read()).decode("ascii"))
        plt.close(fig)

_orig_show = plt.show
def _patched_show(*args, **kwargs):
    _capture_open_figures()

plt.show = _patched_show

def main():
    start = time.perf_counter()
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    status = "passed"
    score = 0.0
    passed_tests = 0
    total_tests = 0
    test_results = []

    user_code = Path("user_code.py").read_text(encoding="utf-8")
    ns = {
        "__name__": "__main__",
        "np": np,
        "pd": pd,
        "plt": plt,
        "load_dataset": load_dataset,
        "log_metrics": log_metrics,
    }

    user_error = False
    with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
        try:
            compiled = compile(user_code, "solution.py", "exec")
            exec(compiled, ns, ns)
            _capture_open_figures()
        except Exception:
            user_error = True
            status = "error"
            stderr_buf.write(traceback.format_exc())

    if HAS_TESTS and Path("test_cases.json").exists():
        tests = json.loads(Path("test_cases.json").read_text(encoding="utf-8"))
        total_tests = len(tests)
        total_weight = sum(float(t.get("weight", 1.0)) for t in tests) or float(max(1, total_tests))
        earned_weight = 0.0

        if user_error:
            for t in tests:
                is_hidden = bool(t.get("is_hidden", False))
                test_results.append({
                    "name": t["name"],
                    "passed": False,
                    "is_hidden": is_hidden,
                    "weight": float(t.get("weight", 1.0)),
                    "message": "Không thể chạy kiểm thử do mã nguồn phát sinh lỗi thực thi."
                })
        else:
            for t in tests:
                is_hidden = bool(t.get("is_hidden", False))
                weight = float(t.get("weight", 1.0))
                try:
                    with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
                        exec(compile(t["code"], f"test_{t['name']}.py", "exec"), ns, ns)
                    passed_tests += 1
                    earned_weight += weight
                    test_results.append({
                        "name": t["name"],
                        "passed": True,
                        "is_hidden": is_hidden,
                        "weight": weight,
                        "message": "Vượt qua kiểm thử."
                    })
                except AssertionError as exc:
                    msg = (
                        "Không vượt qua test ẩn — hãy kiểm tra các trường hợp biên hoặc hiệu năng mô hình."
                        if is_hidden
                        else (str(exc) or "Giá trị trả về chưa khớp kỳ vọng.")
                    )
                    test_results.append({
                        "name": t["name"],
                        "passed": False,
                        "is_hidden": is_hidden,
                        "weight": weight,
                        "message": msg
                    })
                except Exception as exc:
                    msg = (
                        "Không vượt qua test ẩn — lỗi thực thi trong quá trình kiểm thử."
                        if is_hidden
                        else f"{type(exc).__name__}: {exc}"
                    )
                    test_results.append({
                        "name": t["name"],
                        "passed": False,
                        "is_hidden": is_hidden,
                        "weight": weight,
                        "message": msg
                    })
            score = round((earned_weight / total_weight) * 100.0, 2)
            status = "passed" if passed_tests == total_tests and total_tests > 0 else "failed"
    else:
        if not user_error:
            status = "passed"
            score = 100.0

    runtime_ms = int((time.perf_counter() - start) * 1000)
    result = {
        "status": status,
        "score": score,
        "passed_tests": passed_tests,
        "total_tests": total_tests,
        "runtime_ms": runtime_ms,
        "stdout": stdout_buf.getvalue()[:20000],
        "stderr": stderr_buf.getvalue()[:20000],
        "test_results": test_results,
        "metrics": _json_safe(_metrics),
        "plots": _plots,
    }
    Path("result.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")

if __name__ == "__main__":
    main()
'''


def _build_dataset_map(dataset_map: Optional[dict[str, str]] = None) -> dict[str, str]:
    mapping: dict[str, str] = {}
    if DATASETS_DIR.exists():
        for p in DATASETS_DIR.glob("*.csv"):
            mapping[p.stem] = p.name
    if dataset_map:
        mapping.update(dataset_map)
    return mapping


def execute_python_code(
    code: str,
    test_cases: Optional[list[dict[str, Any]]] = None,
    dataset_slug: Optional[str] = None,
    dataset_map: Optional[dict[str, str]] = None,
    timeout: int = SANDBOX_TIMEOUT_SECONDS,
) -> dict[str, Any]:
    """Validate and execute Python ML code in an isolated subprocess."""
    guard_error = validate_user_code(code)
    if guard_error:
        return {
            "status": "error",
            "score": 0.0,
            "passed_tests": 0,
            "total_tests": len(test_cases) if test_cases else 0,
            "runtime_ms": 0,
            "stdout": "",
            "stderr": guard_error,
            "test_results": [],
            "metrics": {},
            "plots": [],
        }

    resolved_map = _build_dataset_map(dataset_map)
    has_tests = bool(test_cases)

    runner_src = (
        RUNNER_TEMPLATE.replace("__DATASETS_DIR_JSON__", repr(str(DATASETS_DIR.resolve())))
        .replace("__DEFAULT_DATASET_JSON__", repr(dataset_slug))
        .replace("__DATASET_MAP_JSON__", repr(resolved_map))
        .replace("__HAS_TESTS_JSON__", repr(has_tests))
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp_path = Path(tmpdir)
        (tmp_path / "user_code.py").write_text(code, encoding="utf-8")
        (tmp_path / "runner.py").write_text(runner_src, encoding="utf-8")
        if has_tests:
            (tmp_path / "test_cases.json").write_text(
                json.dumps(test_cases, ensure_ascii=False), encoding="utf-8"
            )

        env = os.environ.copy()
        env["MPLBACKEND"] = "Agg"
        env["PYTHONIOENCODING"] = "utf-8"
        env["PYTHONUTF8"] = "1"
        env["OMP_NUM_THREADS"] = "1"
        env["OPENBLAS_NUM_THREADS"] = "1"

        t0 = time.perf_counter()
        try:
            proc = subprocess.run(
                [sys.executable, str(tmp_path / "runner.py")],
                cwd=str(tmp_path),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                env=env,
            )
        except subprocess.TimeoutExpired:
            return {
                "status": "timeout",
                "score": 0.0,
                "passed_tests": 0,
                "total_tests": len(test_cases) if test_cases else 0,
                "runtime_ms": timeout * 1000,
                "stdout": "",
                "stderr": f"Quá thời gian thực thi ({timeout}s). Hãy kiểm tra vòng lặp vô hạn hoặc tối ưu hóa phép tính vector với NumPy.",
                "test_results": [],
                "metrics": {},
                "plots": [],
            }

        result_file = tmp_path / "result.json"
        if result_file.exists():
            try:
                return json.loads(result_file.read_text(encoding="utf-8"))
            except Exception as exc:
                return {
                    "status": "error",
                    "score": 0.0,
                    "passed_tests": 0,
                    "total_tests": len(test_cases) if test_cases else 0,
                    "runtime_ms": int((time.perf_counter() - t0) * 1000),
                    "stdout": proc.stdout or "",
                    "stderr": f"Không thể đọc kết quả sandbox: {exc}",
                    "test_results": [],
                    "metrics": {},
                    "plots": [],
                }

        return {
            "status": "error",
            "score": 0.0,
            "passed_tests": 0,
            "total_tests": len(test_cases) if test_cases else 0,
            "runtime_ms": int((time.perf_counter() - t0) * 1000),
            "stdout": proc.stdout or "",
            "stderr": proc.stderr or "Quá trình thực thi kết thúc bất thường.",
            "test_results": [],
            "metrics": {},
            "plots": [],
        }
