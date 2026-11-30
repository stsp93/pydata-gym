from __future__ import annotations

import json
import os
import signal
import subprocess
import tempfile
import time
from pathlib import Path

from .config import DATA_DIR, DATASETS_DIR, EXECUTION_TIMEOUT_SECONDS, MAX_OUTPUT_CHARS, get_venv_python
from .models import ExecuteResponse, FigureResult, TestCaseResult

RUNNER_HARNESS_PATH = Path(__file__).resolve().parent / "runner_harness.py"


def _truncate(text: str, limit: int = MAX_OUTPUT_CHARS) -> str:
    if len(text) <= limit:
        return text
    return text[:limit] + f"\n... [output truncated at {limit} characters]"


def _build_clean_env(mpl_cache_dir: Path) -> dict[str, str]:
    """Minimal environment for isolated subprocess execution."""
    safe_keys = ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR")
    env = {k: os.environ[k] for k in safe_keys if k in os.environ}
    env["MPLBACKEND"] = "Agg"
    env["MPLCONFIGDIR"] = str(mpl_cache_dir)
    env["LAB_DATA_DIR"] = str(DATASETS_DIR)
    env["OPENBLAS_NUM_THREADS"] = "1"
    env["OMP_NUM_THREADS"] = "1"
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def execute_python(
    code: str,
    mode: str = "run",
    test_code: str = "",
    timeout_seconds: float | None = None,
) -> ExecuteResponse:
    timeout = timeout_seconds if timeout_seconds is not None else EXECUTION_TIMEOUT_SECONDS
    python_exe = get_venv_python()
    started = time.perf_counter()

    mpl_cache_dir = DATA_DIR / ".mplconfig"
    mpl_cache_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="ml_lab_exec_") as tmp_str:
        workdir = Path(tmp_str)
        (workdir / "user_code.py").write_text(code, encoding="utf-8")
        if mode == "test":
            (workdir / "test_code.py").write_text(test_code, encoding="utf-8")

        result_path = workdir / "result.json"
        meta_path = workdir / "meta.json"
        meta_path.write_text(
            json.dumps(
                {
                    "workdir": str(workdir),
                    "result_path": str(result_path),
                    "mode": mode,
                }
            ),
            encoding="utf-8",
        )

        cmd = [str(python_exe), "-I", "-u", str(RUNNER_HARNESS_PATH), str(meta_path)]
        popen_kwargs: dict = {
            "cwd": str(workdir),
            "env": _build_clean_env(mpl_cache_dir),
            "stdout": subprocess.PIPE,
            "stderr": subprocess.PIPE,
            "text": True,
        }
        if os.name != "nt":
            popen_kwargs["start_new_session"] = True
        proc = subprocess.Popen(cmd, **popen_kwargs)

        try:
            stdout, stderr = proc.communicate(timeout=timeout)
            duration_ms = int((time.perf_counter() - started) * 1000)
        except subprocess.TimeoutExpired:
            if os.name != "nt":
                try:
                    os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
                except ProcessLookupError:
                    pass
            else:
                try:
                    proc.kill()
                except ProcessLookupError:
                    pass
            stdout, stderr = proc.communicate()
            duration_ms = int((time.perf_counter() - started) * 1000)
            timeout_msg = (
                f"Execution timed out after {timeout:.1f}s and was terminated. "
                "Check for infinite loops or very large unvectorized workloads."
            )
            combined_err = (_truncate(stderr).strip() + "\n" + timeout_msg).strip()
            return ExecuteResponse(
                mode="test" if mode == "test" else "run",
                success=False,
                all_passed=False,
                timed_out=True,
                exit_code=-9,
                duration_ms=duration_ms,
                stdout=_truncate(stdout),
                stderr=combined_err,
                tests=(
                    [
                        TestCaseResult(
                            name="Execution time limit",
                            passed=False,
                            message=timeout_msg,
                        )
                    ]
                    if mode == "test"
                    else []
                ),
                figures=[],
            )

        payload: dict = {}
        if result_path.exists():
            try:
                payload = json.loads(result_path.read_text(encoding="utf-8"))
            except json.JSONDecodeError:
                payload = {}

        tests = [TestCaseResult.model_validate(t) for t in payload.get("tests", [])]
        figures = [FigureResult.model_validate(f) for f in payload.get("figures", [])]
        success = bool(payload.get("success", proc.returncode == 0))
        all_passed = bool(payload.get("all_passed", False))

        return ExecuteResponse(
            mode="test" if mode == "test" else "run",
            success=success,
            all_passed=all_passed,
            timed_out=False,
            exit_code=proc.returncode or 0,
            duration_ms=duration_ms,
            stdout=_truncate(stdout),
            stderr=_truncate(stderr),
            tests=tests,
            figures=figures,
        )
