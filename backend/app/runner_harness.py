"""Isolated subprocess runner for Python for ML.

Executed inside a clean temporary working directory using the project's `.venv/bin/python`.
Captures Matplotlib plots (both via `plt.show()`, open figures, and saved `.png` files)
and runs either plain user scripts (`mode="run"`) or test suites (`mode="test"`, supporting
both flat `assert` scripts and `def test_*` pytest suites).
"""

from __future__ import annotations

import ast
import base64
import json
import os
import sys
import traceback
import types
from pathlib import Path
from typing import Any


MAX_FIGURES = 6
CAPTURED_PREFIX = "__ml_lab_fig_"


def _setup_matplotlib_capture(workdir: Path, code_blob: str) -> list[Path]:
    """Configure Agg backend and patch plt.show() if matplotlib is likely used."""
    os.environ["MPLBACKEND"] = "Agg"
    captured_paths: list[Path] = []
    keywords = ("matplotlib", "pyplot", ".plot(", ".hist(", ".scatter(", ".bar(", "seaborn")
    if not any(k in code_blob for k in keywords):
        return captured_paths

    try:
        import matplotlib

        matplotlib.use("Agg", force=True)
        import matplotlib.pyplot as plt

        counter = {"n": 0}

        def _capture_show(*args: Any, **kwargs: Any) -> None:
            for fignum in list(plt.get_fignums()):
                if len(captured_paths) >= MAX_FIGURES:
                    break
                fig = plt.figure(fignum)
                counter["n"] += 1
                out_path = workdir / f"{CAPTURED_PREFIX}{counter['n']}.png"
                fig.savefig(out_path, format="png", dpi=140, bbox_inches="tight")
                captured_paths.append(out_path)
            plt.close("all")

        plt.show = _capture_show  # type: ignore[assignment]
    except Exception:
        pass

    return captured_paths


def _sweep_figures(workdir: Path, captured_paths: list[Path]) -> list[dict[str, str]]:
    """Collect any remaining open Matplotlib figures plus saved .png files in workdir."""
    if "matplotlib.pyplot" in sys.modules:
        try:
            import matplotlib.pyplot as plt

            idx = len(captured_paths)
            for fignum in list(plt.get_fignums()):
                if len(captured_paths) >= MAX_FIGURES:
                    break
                fig = plt.figure(fignum)
                idx += 1
                out_path = workdir / f"{CAPTURED_PREFIX}{idx}.png"
                fig.savefig(out_path, format="png", dpi=140, bbox_inches="tight")
                captured_paths.append(out_path)
            plt.close("all")
        except Exception:
            pass

    seen: set[Path] = set()
    ordered: list[Path] = []
    for p in captured_paths:
        if p.exists() and p not in seen:
            seen.add(p)
            ordered.append(p)

    for png in sorted(workdir.glob("*.png"), key=lambda p: p.stat().st_mtime):
        if len(ordered) >= MAX_FIGURES:
            break
        if png not in seen:
            seen.add(png)
            ordered.append(png)

    figures: list[dict[str, str]] = []
    for i, path in enumerate(ordered[:MAX_FIGURES], start=1):
        try:
            raw = path.read_bytes()
            b64 = base64.b64encode(raw).decode("ascii")
            display_name = (
                f"Figure {i}" if path.name.startswith(CAPTURED_PREFIX) else path.name
            )
            figures.append(
                {
                    "name": display_name,
                    "data_url": f"data:image/png;base64,{b64}",
                }
            )
        except Exception:
            continue
    return figures


def _format_user_traceback(exc: BaseException, target_filename: str) -> str:
    tb = exc.__traceback__
    frames = traceback.extract_tb(tb)
    relevant = [f for f in frames if Path(f.filename).name == target_filename or not f.filename.endswith("runner_harness.py")]
    if not relevant:
        return "".join(traceback.format_exception(type(exc), exc, tb))
    lines = ["Traceback (most recent call last):"]
    lines.extend(traceback.format_list(relevant))
    lines.extend(traceback.format_exception_only(type(exc), exc))
    return "".join(lines)


def _apply_compare_op(op: ast.cmpop, left: Any, right: Any) -> Any:
    if isinstance(op, ast.Eq):
        return left == right
    if isinstance(op, ast.NotEq):
        return left != right
    if isinstance(op, ast.Lt):
        return left < right
    if isinstance(op, ast.LtE):
        return left <= right
    if isinstance(op, ast.Gt):
        return left > right
    if isinstance(op, ast.GtE):
        return left >= right
    if isinstance(op, ast.Is):
        return left is right
    if isinstance(op, ast.IsNot):
        return left is not right
    if isinstance(op, ast.In):
        return left in right
    if isinstance(op, ast.NotIn):
        return left not in right
    raise ValueError(f"Unsupported comparison operator: {type(op).__name__}")


def _eval_expr_once(expr: ast.expr, ns: dict[str, Any], test_code: str) -> tuple[bool, str]:
    """Evaluate an assertion expression ONCE (never re-invoking stateful calls on failure)."""
    if isinstance(expr, ast.Compare) and len(expr.ops) == 1 and len(expr.comparators) == 1:
        left_val = eval(compile(ast.Expression(expr.left), "tests.py", "eval"), ns)
        right_val = eval(compile(ast.Expression(expr.comparators[0]), "tests.py", "eval"), ns)
        ok = bool(_apply_compare_op(expr.ops[0], left_val, right_val))
        if ok:
            return True, ""
        return False, f"Expected comparison to pass, got left={left_val!r} vs right={right_val!r}"

    if isinstance(expr, ast.BoolOp) and isinstance(expr.op, ast.And):
        for clause in expr.values:
            ok, detail = _eval_expr_once(clause, ns, test_code)
            if not ok:
                clause_src = ast.get_source_segment(test_code, clause)
                if clause_src:
                    return False, f"Failed clause `{clause_src.strip()}`: {detail}"
                return False, detail
        return True, ""

    val = eval(compile(ast.Expression(expr), "tests.py", "eval"), ns)
    if bool(val):
        return True, ""
    return False, f"Assertion evaluated to falsy value: {val!r}"


def _exec_assert_once(stmt: ast.Assert, ns: dict[str, Any], test_code: str) -> tuple[bool, str]:
    """Run a single ast.Assert without ever re-evaluating side-effectful expressions."""
    if stmt.msg is not None:
        mod = ast.Module(body=[stmt], type_ignores=[])
        try:
            exec(compile(mod, "tests.py", "exec"), ns)
            return True, ""
        except AssertionError as exc:
            return False, f"AssertionError: {exc}" if str(exc) else "AssertionError"

    return _eval_expr_once(stmt.test, ns, test_code)


def _run_pytest_suite(workdir: Path, user_code: str, test_code: str) -> tuple[bool, list[dict[str, Any]]]:
    import pytest

    (workdir / "submission.py").write_text(user_code, encoding="utf-8")
    test_file = workdir / "test_submission.py"
    wrapped = "from submission import *  # noqa: F401,F403\n\n" + test_code + "\n"
    test_file.write_text(wrapped, encoding="utf-8")

    results: list[dict[str, Any]] = []

    class CollectorPlugin:
        def pytest_runtest_logreport(self, report: Any) -> None:
            if report.when == "call" or (report.when == "setup" and report.failed):
                name = report.nodeid.split("::")[-1]
                passed = report.outcome == "passed"
                msg = ""
                if not passed:
                    msg = str(report.longreprtext or report.longrepr or "Test failed")
                results.append(
                    {
                        "name": name,
                        "passed": passed,
                        "message": msg[:2000],
                        "line": report.location[1] + 1 if report.location else None,
                    }
                )

    exit_code = pytest.main(
        ["-q", "--tb=short", "--color=no", "-p", "no:cacheprovider", str(test_file)],
        plugins=[CollectorPlugin()],
    )
    all_passed = exit_code == 0 and len(results) > 0 and all(r["passed"] for r in results)
    return all_passed, results


def _run_flat_assertions(workdir: Path, user_code: str, test_code: str) -> tuple[bool, list[dict[str, Any]]]:
    user_file = workdir / "solution.py"
    user_file.write_text(user_code, encoding="utf-8")

    user_mod = types.ModuleType("solution")
    user_mod.__file__ = str(user_file)
    sys.modules["solution"] = user_mod
    ns: dict[str, Any] = user_mod.__dict__
    try:
        exec(compile(user_code, str(user_file), "exec"), ns)
    except BaseException as exc:
        err = _format_user_traceback(exc, "solution.py")
        sys.stderr.write(err)
        return False, [
            {
                "name": "Load & execute your code",
                "passed": False,
                "message": f"{type(exc).__name__}: {exc}",
                "line": getattr(exc, "lineno", None),
            }
        ]

    tree = ast.parse(test_code, filename="tests.py")
    results: list[dict[str, Any]] = []
    any_failed = False

    for stmt in tree.body:
        if isinstance(stmt, ast.Assert):
            segment = ast.get_source_segment(test_code, stmt.test) or f"Assertion on line {stmt.lineno}"
            label = " ".join(segment.strip().splitlines())
            if len(label) > 96:
                label = label[:93] + "..."
            try:
                passed, detail = _exec_assert_once(stmt, ns, test_code)
                if passed:
                    results.append(
                        {
                            "name": label,
                            "passed": True,
                            "message": "",
                            "line": stmt.lineno,
                        }
                    )
                else:
                    any_failed = True
                    results.append(
                        {
                            "name": label,
                            "passed": False,
                            "message": detail,
                            "line": stmt.lineno,
                        }
                    )
            except BaseException as exc:
                any_failed = True
                detail = f"{type(exc).__name__}: {exc}" if str(exc) else type(exc).__name__
                results.append(
                    {
                        "name": label,
                        "passed": False,
                        "message": detail,
                        "line": stmt.lineno,
                    }
                )
        else:
            try:
                mod = ast.Module(body=[stmt], type_ignores=[])
                exec(compile(mod, "tests.py", "exec"), ns)
            except BaseException as exc:
                any_failed = True
                err = _format_user_traceback(exc, "tests.py")
                sys.stderr.write(err)
                results.append(
                    {
                        "name": f"Test step (line {stmt.lineno})",
                        "passed": False,
                        "message": f"{type(exc).__name__}: {exc}",
                        "line": stmt.lineno,
                    }
                )
                break

    if not results and not any_failed:
        results.append({"name": "Test script executed", "passed": True, "message": "", "line": 1})

    all_passed = not any_failed and all(r["passed"] for r in results)
    return all_passed, results


def main() -> int:
    meta_path = Path(sys.argv[1])
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    workdir = Path(meta["workdir"])
    result_path = Path(meta["result_path"])
    mode = meta["mode"]

    os.chdir(workdir)
    sys.path.insert(0, str(workdir))

    user_code = (workdir / "user_code.py").read_text(encoding="utf-8")
    test_code = (workdir / "test_code.py").read_text(encoding="utf-8") if mode == "test" else ""

    captured_paths = _setup_matplotlib_capture(workdir, user_code + "\n" + test_code)

    success = True
    all_passed = False
    tests: list[dict[str, Any]] = []

    if mode == "run":
        user_file = workdir / "main.py"
        user_file.write_text(user_code, encoding="utf-8")
        ns: dict[str, Any] = {"__name__": "__main__", "__file__": str(user_file)}
        try:
            exec(compile(user_code, str(user_file), "exec"), ns)
        except BaseException as exc:
            success = False
            sys.stderr.write(_format_user_traceback(exc, "main.py"))
    else:
        try:
            parsed = ast.parse(test_code)
            has_pytest_funcs = any(
                isinstance(node, ast.FunctionDef) and node.name.startswith("test_")
                for node in parsed.body
            )
            if has_pytest_funcs:
                all_passed, tests = _run_pytest_suite(workdir, user_code, test_code)
            else:
                all_passed, tests = _run_flat_assertions(workdir, user_code, test_code)
            success = all_passed
        except BaseException as exc:
            success = False
            all_passed = False
            sys.stderr.write(_format_user_traceback(exc, "tests.py"))
            tests.append(
                {
                    "name": "Test runner error",
                    "passed": False,
                    "message": f"{type(exc).__name__}: {exc}",
                    "line": getattr(exc, "lineno", None),
                }
            )

    figures = _sweep_figures(workdir, captured_paths)
    payload = {
        "success": success,
        "all_passed": all_passed,
        "tests": tests,
        "figures": figures,
    }
    result_path.write_text(json.dumps(payload), encoding="utf-8")
    return 0 if success else 1


if __name__ == "__main__":
    raise SystemExit(main())
