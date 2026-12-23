from __future__ import annotations

import base64

from backend.app.executor import execute_python


def test_run_captures_stdout_and_scientific_packages() -> None:
    code = (
        "import numpy as np, pandas as pd, sklearn\n"
        "a = np.array([1, 2, 3])\n"
        "print('sum=', int(a.sum()), 'pd=', pd.__name__, 'sk=', sklearn.__name__)\n"
    )
    res = execute_python(code, mode="run")
    assert res.success is True
    assert res.timed_out is False
    assert "sum= 6 pd= pandas sk= sklearn" in res.stdout
    assert res.stderr == ""


def test_timeout_kills_infinite_loop() -> None:
    res = execute_python("while True:\n    pass\n", mode="run", timeout_seconds=1.0)
    assert res.success is False
    assert res.timed_out is True
    assert "timed out" in res.stderr.lower()
    assert res.duration_ms >= 900


def test_captures_matplotlib_plot_as_valid_png() -> None:
    code = (
        "import matplotlib.pyplot as plt\n"
        "fig, ax = plt.subplots()\n"
        "ax.plot([0, 1, 2], [0, 1, 4])\n"
        "plt.show()\n"
    )
    res = execute_python(code, mode="run")
    assert res.success is True
    assert len(res.figures) == 1
    prefix = "data:image/png;base64,"
    assert res.figures[0].data_url.startswith(prefix)
    raw = base64.b64decode(res.figures[0].data_url[len(prefix) :])
    assert raw[:8] == b"\x89PNG\r\n\x1a\n"


def test_flat_assert_and_pytest_style_suites() -> None:
    user_code = "def double(x):\n    return x * 2\n"

    flat_tests = "assert double(3) == 6\nassert double(4) == 9\n"
    res_flat = execute_python(user_code, mode="test", test_code=flat_tests)
    assert res_flat.all_passed is False
    assert len(res_flat.tests) == 2
    assert res_flat.tests[0].passed is True
    assert res_flat.tests[1].passed is False
    assert "8" in res_flat.tests[1].message

    pytest_tests = (
        "def test_positive():\n    assert double(5) == 10\n\n"
        "def test_zero():\n    assert double(0) == 0\n"
    )
    res_pytest = execute_python(user_code, mode="test", test_code=pytest_tests)
    assert res_pytest.all_passed is True
    assert [t.name for t in res_pytest.tests] == ["test_positive", "test_zero"]


def test_flat_assertions_do_not_reeval_stateful_calls_and_report_all_failures() -> None:
    user_code = (
        "def make_counter():\n"
        "    n = 0\n"
        "    def inc():\n"
        "        nonlocal n\n"
        "        n += 1\n"
        "        return n\n"
        "    return inc\n"
    )
    flat_tests = (
        "c = make_counter()\n"
        "assert [c(), c(), c()] == [10, 20, 30]\n"
        "assert c() == 4 and c() == 999\n"
        "assert c() == 6\n"
    )
    res = execute_python(user_code, mode="test", test_code=flat_tests)
    assert res.all_passed is False
    # All 3 assertions must execute (no premature break on assertion #1)
    assert len(res.tests) == 3
    assert res.tests[0].passed is False
    # Stateful call must NOT be re-evaluated on failure: left must be [1, 2, 3], not [4, 5, 6]
    assert "[1, 2, 3]" in res.tests[0].message
    assert "[4, 5, 6]" not in res.tests[0].message
    # Compound `and` assertion must report the failing clause and exact value (5, not 6)
    assert res.tests[1].passed is False
    assert "c() == 999" in res.tests[1].message
    assert "left=5" in res.tests[1].message
    # Third assertion runs cleanly and sees exact next counter value 6
    assert res.tests[2].passed is True
