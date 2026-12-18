import ast
import ctypes
import json
import os
import subprocess
import sys

if sys.platform == "win32":
    import ctypes.wintypes as wt
import tempfile
import threading
import time
from pathlib import Path
from typing import Any, Optional

from .config import (
    DATASETS_DIR,
    SANDBOX_MAX_CONCURRENT,
    SANDBOX_MAX_OUTPUT_CHARS,
    SANDBOX_MEMORY_LIMIT_MB,
    SANDBOX_TIMEOUT_SECONDS,
)

_SANDBOX_SEMAPHORE = threading.Semaphore(SANDBOX_MAX_CONCURRENT)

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
    """Layer 1: Static AST security guard for user-submitted Python ML code."""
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
import os
import sys
import time
import traceback
from pathlib import Path

import numpy as np

NEEDS_MPL = __NEEDS_MPL_JSON__
NEEDS_PD = __NEEDS_PD_JSON__

plt = None
if NEEDS_MPL:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

pd = None
if NEEDS_PD:
    import pandas as pd

DATASETS_DIR = Path(__DATASETS_DIR_JSON__)
DEFAULT_DATASET_SLUG = __DEFAULT_DATASET_JSON__
DATASET_MAP = __DATASET_MAP_JSON__
HAS_TESTS = __HAS_TESTS_JSON__
MAX_OUTPUT_CHARS = __MAX_OUTPUT_CHARS__

_metrics = {}
_plots = []
MAX_PLOTS = 6

# Pre-read and unlink user_code & test_cases BEFORE enabling audit hook
_user_code_path = Path("user_code.py")
_user_code = _user_code_path.read_text(encoding="utf-8")
try:
    _user_code_path.unlink(missing_ok=True)
except Exception:
    pass

_tests = []
if HAS_TESTS and Path("test_cases.json").exists():
    _tc_path = Path("test_cases.json")
    _tests = json.loads(_tc_path.read_text(encoding="utf-8"))
    try:
        _tc_path.unlink(missing_ok=True)
    except Exception:
        pass

_allowed_read_roots = [
    str(Path(sys.prefix).resolve()).lower(),
    str(Path(sys.base_prefix).resolve()).lower(),
]
if NEEDS_MPL:
    import matplotlib
    _allowed_read_roots.append(str(Path(matplotlib.get_cachedir()).resolve()).lower())
_win_dir = os.environ.get("WINDIR") or os.environ.get("SystemRoot")
if _win_dir:
    _allowed_read_roots.append(str((Path(_win_dir) / "Fonts").resolve()).lower())
if sys.platform != "win32":
    for _linux_dir in ("/usr/share/fonts", "/etc/fonts", "/usr/local/lib", "/usr/lib", "/usr/share/zoneinfo"):
        if Path(_linux_dir).exists():
            _allowed_read_roots.append(_linux_dir)

_user_phase = False
_in_load_dataset = False
_datasets_root_str = str(DATASETS_DIR.resolve()).lower()


class LimitedStringIO:
    def __init__(self, limit: int):
        self.limit = limit
        self._chunks = []
        self._len = 0
        self._truncated = False

    def write(self, s: str) -> int:
        if not isinstance(s, str):
            s = str(s)
        if self._truncated:
            return len(s)
        rem = self.limit - self._len
        if len(s) <= rem:
            self._chunks.append(s)
            self._len += len(s)
        else:
            if rem > 0:
                self._chunks.append(s[:rem])
                self._len += rem
            self._chunks.append("\n...[Đầu ra vượt quá 20.000 ký tự đã được cắt bớt]...")
            self._truncated = True
        return len(s)

    def flush(self):
        pass

    def getvalue(self) -> str:
        return "".join(self._chunks)


def _audit_hook(event, args):
    if not _user_phase:
        return
    if event in (
        "socket.connect",
        "socket.getaddrinfo",
        "socket.bind",
        "urllib.Request",
        "http.client.connect",
        "ftplib.connect",
    ):
        raise PermissionError("Bảo mật Sandbox: Truy cập mạng bị vô hiệu hóa.")
    if event in (
        "subprocess.Popen",
        "os.system",
        "os.popen",
        "os.posix_spawn",
        "os.spawn",
        "os.fork",
        "os.exec",
    ):
        raise PermissionError("Bảo mật Sandbox: Không được phép tạo tiến trình mới.")
    if event == "open":
        path = args[0] if len(args) > 0 else None
        mode = str(args[1]) if len(args) > 1 else "r"
        if isinstance(path, int):
            return
        if any(flag in mode for flag in ("w", "a", "x", "+")):
            raise PermissionError("Bảo mật Sandbox: Không được phép ghi tệp ra hệ thống.")
        resolved = str(Path(str(path)).resolve()).lower()
        if _in_load_dataset and resolved.startswith(_datasets_root_str):
            return
        for root in _allowed_read_roots:
            if resolved.startswith(root):
                return
        if sys.platform != "win32" and (
            resolved in ("/proc/self/maps", "/proc/cpuinfo")
            or resolved.startswith("/sys/devices/system/cpu")
            or resolved.startswith("/sys/fs/cgroup")
        ):
            return
        raise PermissionError(f"Bảo mật Sandbox: Không được phép đọc tệp '{path}'.")


sys.addaudithook(_audit_hook)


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


def load_dataset(name: str = None):
    global _in_load_dataset, pd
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
    _in_load_dataset = True
    try:
        if pd is None:
            import pandas as _pd
            pd = _pd
        return pd.read_csv(csv_path)
    finally:
        _in_load_dataset = False


def _capture_open_figures():
    if plt is None:
        return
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


def _patched_show(*args, **kwargs):
    _capture_open_figures()


if plt is not None:
    plt.show = _patched_show


def _friendly_hint(exc: Exception) -> str:
    msg = str(exc)
    if isinstance(exc, MemoryError):
        return "Vượt quá giới hạn bộ nhớ RAM của Sandbox."
    if "NoneType" in msg:
        return "Hàm của bạn đang trả về None hoặc thiếu lệnh return."
    if "shape" in msg.lower() or "operands could not be broadcast" in msg.lower():
        return f"Sai kích thước (shape) tensor/mảng: {msg}"
    if isinstance(exc, NameError):
        return f"Thiếu định nghĩa hàm hoặc biến yêu cầu ({msg})."
    return f"{type(exc).__name__}: {msg}" if msg else type(exc).__name__


def main():
    global _user_phase
    start = time.perf_counter()
    stdout_buf = LimitedStringIO(MAX_OUTPUT_CHARS)
    stderr_buf = LimitedStringIO(MAX_OUTPUT_CHARS)
    status = "passed"
    score = 0.0
    passed_tests = 0
    total_tests = 0
    test_results = []

    ns = {
        "__name__": "__main__",
        "np": np,
        "load_dataset": load_dataset,
        "log_metrics": log_metrics,
    }
    if pd is not None:
        ns["pd"] = pd
    if plt is not None:
        ns["plt"] = plt

    user_error = False
    with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
        try:
            compiled = compile(_user_code, "solution.py", "exec")
            _user_phase = True
            exec(compiled, ns, ns)
            _capture_open_figures()
        except MemoryError:
            user_error = True
            status = "error"
            stderr_buf.write("MemoryError: Vượt quá giới hạn bộ nhớ RAM cho phép trong Sandbox.")
        except Exception:
            user_error = True
            status = "error"
            stderr_buf.write(traceback.format_exc())
        finally:
            _user_phase = False

    if HAS_TESTS and _tests:
        total_tests = len(_tests)
        total_weight = sum(float(t.get("weight", 1.0)) for t in _tests) or float(max(1, total_tests))
        earned_weight = 0.0

        if user_error:
            for t in _tests:
                is_hidden = bool(t.get("is_hidden", False))
                test_results.append({
                    "name": t["name"],
                    "passed": False,
                    "is_hidden": is_hidden,
                    "weight": float(t.get("weight", 1.0)),
                    "message": "Không thể chạy kiểm thử do mã nguồn phát sinh lỗi thực thi."
                })
        else:
            for t in _tests:
                is_hidden = bool(t.get("is_hidden", False))
                weight = float(t.get("weight", 1.0))
                try:
                    with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
                        _user_phase = True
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
                        else _friendly_hint(exc)
                    )
                    test_results.append({
                        "name": t["name"],
                        "passed": False,
                        "is_hidden": is_hidden,
                        "weight": weight,
                        "message": msg
                    })
                finally:
                    _user_phase = False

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
        "stdout": stdout_buf.getvalue(),
        "stderr": stderr_buf.getvalue(),
        "test_results": test_results,
        "metrics": _json_safe(_metrics),
        "plots": _plots,
    }
    Path("result.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
'''


def _create_windows_job_object(memory_mb: int, max_processes: int = 2):
    """Create a Windows Job Object enforcing process memory and process count caps."""
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    class IO_COUNTERS(ctypes.Structure):
        _fields_ = [
            (n, ctypes.c_uint64)
            for n in (
                "ReadOperationCount",
                "WriteOperationCount",
                "OtherOperationCount",
                "ReadTransferCount",
                "WriteTransferCount",
                "OtherTransferCount",
            )
        ]

    class JOBOBJECT_BASIC_LIMIT_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("PerProcessUserTimeLimit", ctypes.c_int64),
            ("PerJobUserTimeLimit", ctypes.c_int64),
            ("LimitFlags", wt.DWORD),
            ("MinimumWorkingSetSize", ctypes.c_size_t),
            ("MaximumWorkingSetSize", ctypes.c_size_t),
            ("ActiveProcessLimit", wt.DWORD),
            ("Affinity", ctypes.c_size_t),
            ("PriorityClass", wt.DWORD),
            ("SchedulingClass", wt.DWORD),
        ]

    class JOBOBJECT_EXTENDED_LIMIT_INFORMATION(ctypes.Structure):
        _fields_ = [
            ("BasicLimitInformation", JOBOBJECT_BASIC_LIMIT_INFORMATION),
            ("IoInfo", IO_COUNTERS),
            ("ProcessMemoryLimit", ctypes.c_size_t),
            ("JobMemoryLimit", ctypes.c_size_t),
            ("PeakProcessMemoryUsed", ctypes.c_size_t),
            ("PeakJobMemoryUsed", ctypes.c_size_t),
        ]

    job = kernel32.CreateJobObjectW(None, None)
    if not job:
        return None, kernel32
    info = JOBOBJECT_EXTENDED_LIMIT_INFORMATION()
    # 0x100 = JOB_OBJECT_LIMIT_PROCESS_MEMORY, 0x8 = ACTIVE_PROCESS, 0x2000 = KILL_ON_JOB_CLOSE
    info.BasicLimitInformation.LimitFlags = 0x100 | 0x8 | 0x2000
    info.BasicLimitInformation.ActiveProcessLimit = max_processes
    info.ProcessMemoryLimit = memory_mb * 1024 * 1024
    kernel32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
    return job, kernel32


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
    """Validate and execute Python ML code in a 3-layer isolated sandbox."""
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
    combined_src = code + "\n" + "\n".join(t.get("code", "") for t in (test_cases or []))
    needs_mpl = ("plt" in combined_src) or ("matplotlib" in combined_src)
    needs_pd = (
        ("pd" in combined_src)
        or ("pandas" in combined_src)
        or ("load_dataset" in combined_src)
        or bool(dataset_slug)
    )

    runner_src = (
        RUNNER_TEMPLATE.replace("__DATASETS_DIR_JSON__", repr(str(DATASETS_DIR.resolve())))
        .replace("__DEFAULT_DATASET_JSON__", repr(dataset_slug))
        .replace("__DATASET_MAP_JSON__", repr(resolved_map))
        .replace("__HAS_TESTS_JSON__", repr(has_tests))
        .replace("__MAX_OUTPUT_CHARS__", repr(SANDBOX_MAX_OUTPUT_CHARS))
        .replace("__NEEDS_MPL_JSON__", repr(needs_mpl))
        .replace("__NEEDS_PD_JSON__", repr(needs_pd))
    )

    with _SANDBOX_SEMAPHORE:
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
            env["MKL_NUM_THREADS"] = "1"
            env["NUMEXPR_NUM_THREADS"] = "1"
            env["JOBLIB_MULTIPROCESSING"] = "0"

            t0 = time.perf_counter()
            preexec = None
            if sys.platform != "win32":
                import resource

                virt_bytes = max(SANDBOX_MEMORY_LIMIT_MB, 2048) * 1024 * 1024

                def _unix_limits():
                    for res_type, limits in (
                        (resource.RLIMIT_AS, (virt_bytes, virt_bytes)),
                        (resource.RLIMIT_CPU, (timeout + 2, timeout + 2)),
                        (resource.RLIMIT_FSIZE, (16 * 1024 * 1024, 16 * 1024 * 1024)),
                    ):
                        try:
                            resource.setrlimit(res_type, limits)
                        except (ValueError, OSError):
                            pass

                preexec = _unix_limits

            job = None
            kernel32 = None
            proc = subprocess.Popen(
                [sys.executable, str(tmp_path / "runner.py")],
                cwd=str(tmp_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                env=env,
                preexec_fn=preexec,
            )

            try:
                if sys.platform == "win32":
                    job, kernel32 = _create_windows_job_object(SANDBOX_MEMORY_LIMIT_MB, max_processes=2)
                    if job:
                        kernel32.AssignProcessToJobObject(job, int(proc._handle))

                stdout_proc, stderr_proc = proc.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.communicate()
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
            finally:
                if job and kernel32:
                    kernel32.CloseHandle(job)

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
                        "stdout": stdout_proc or "",
                        "stderr": f"Không thể đọc kết quả sandbox: {exc}",
                        "test_results": [],
                        "metrics": {},
                        "plots": [],
                    }

            err_msg = stderr_proc or "Quá trình thực thi kết thúc bất thường."
            if proc.returncode and ("MemoryError" in err_msg or proc.returncode != 0):
                err_msg = f"Lỗi thực thi hoặc vượt quá giới hạn tài nguyên Sandbox (mã thoát {proc.returncode}).\n{err_msg}"

            return {
                "status": "error",
                "score": 0.0,
                "passed_tests": 0,
                "total_tests": len(test_cases) if test_cases else 0,
                "runtime_ms": int((time.perf_counter() - t0) * 1000),
                "stdout": stdout_proc or "",
                "stderr": err_msg,
                "test_results": [],
                "metrics": {},
                "plots": [],
            }
