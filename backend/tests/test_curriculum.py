from __future__ import annotations

import pytest

from backend.app.curriculum import load_all_lessons, load_tracks
from backend.app.drills import load_drills
from backend.app.executor import execute_python


def test_tracks_manifest_has_five_tracks() -> None:
    tracks = load_tracks()
    ids = [t.id for t in tracks]
    assert ids == [
        "python-zero",
        "numpy-mastery",
        "pandas-mastery",
        "matplotlib-viz",
        "core-ml",
    ]
    assert [t.status for t in tracks] == [
        "active",
        "active",
        "active",
        "active",
        "active",
    ]


def test_curriculum_counts_and_drills() -> None:
    lessons = load_all_lessons()
    assert len(lessons) == 65
    drills = load_drills()
    drill_ids = {d.id for d in drills}

    counts: dict[str, int] = {}
    for lesson in lessons.values():
        counts[lesson.track] = counts.get(lesson.track, 0) + 1
        assert lesson.solution_code, f"{lesson.id} missing solution_code"
        assert len(lesson.hints) >= 2, f"{lesson.id} needs >= 2 hints"
        assert len(lesson.resources) >= 2, f"{lesson.id} needs >= 2 external resources"
        assert len(lesson.related_drills) >= 2, f"{lesson.id} needs >= 2 related_drills"
        for did in lesson.related_drills:
            assert did in drill_ids, f"{lesson.id} references unknown drill {did}"

    assert counts == {
        "python-zero": 14,
        "numpy-mastery": 13,
        "pandas-mastery": 13,
        "matplotlib-viz": 11,
        "core-ml": 14,
    }

    assert len(drills) == 410
    by_cat: dict[str, int] = {}
    for d in drills:
        by_cat[d.category] = by_cat.get(d.category, 0) + 1
    assert by_cat == {
        "python": 120,
        "numpy": 100,
        "pandas": 90,
        "matplotlib": 40,
        "sklearn": 60,
    }


@pytest.mark.parametrize("lesson_id", sorted(load_all_lessons().keys()))
def test_every_lesson_starter_fails_and_solution_passes(lesson_id: str) -> None:
    lesson = load_all_lessons()[lesson_id]

    starter_res = execute_python(lesson.starter_code, mode="test", test_code=lesson.test_code)
    assert starter_res.all_passed is False, f"Starter code unexpectedly passed tests for {lesson_id}"

    assert lesson.solution_code is not None
    sol_res = execute_python(lesson.solution_code, mode="test", test_code=lesson.test_code)
    assert sol_res.timed_out is False, f"Timed out running solution for {lesson_id}"
    assert sol_res.all_passed is True, (
        f"Solution failed for {lesson_id}: stderr={sol_res.stderr!r}, tests={sol_res.tests!r}"
    )
    assert len(sol_res.tests) >= 2
    assert all(t.passed for t in sol_res.tests)


@pytest.mark.parametrize(
    "lesson_id",
    [
        "np-05-vectorization-benchmarks",
        "np-06-linear-algebra-pca",
        "np-09-ml-from-scratch-numpy",
        "np-10-signals-convolution-fft",
        "np-12-2d-kernels-image-patches",
        "np-13-logistic-regression-softmax-scratch",
        "pd-04-groupby-merging-viz",
        "pd-05-time-series-rolling",
        "pd-09-strings-binning-eda",
        "mpl-01-oo-artists-lines",
        "mpl-02-bars-histograms",
        "mpl-03-scatter-colormaps-images",
        "mpl-04-subplots-gridspec-twinx",
        "mpl-05-spines-ticks-transforms",
        "mpl-06-annotations-storytelling",
        "mpl-07-3d-surfaces-contours",
        "mpl-08-styles-rcparams-dashboard",
        "mpl-09-distributions-box-violin-ecdf",
        "mpl-10-uncertainty-errorbars-residuals",
        "mpl-11-ml-visual-diagnostics",
        "ml-02-binary-classification-metrics",
        "ml-06-ridge-lasso-elasticnet",
        "ml-08-validation-learning-curves",
        "ml-14-pca-clustering-kmeans-dbscan",
    ],
)
def test_visual_lessons_render_plots_in_run_mode(lesson_id: str) -> None:
    lesson = load_all_lessons()[lesson_id]
    res = execute_python(lesson.solution_code or "", mode="run")
    assert res.success is True, f"{lesson_id} run failed: {res.stderr}"
    assert len(res.figures) >= 1, f"{lesson_id} produced no figures"
    assert res.figures[0].data_url.startswith("data:image/png;base64,")


def test_all_auto_tested_drills_pass() -> None:
    import sys
    import types
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    auto_drills = [d for d in load_drills() if d.test_code]
    assert len(auto_drills) == 350
    for drill in auto_drills:
        sol_mod = types.ModuleType("drill_sol")
        sys.modules["drill_sol"] = sol_mod
        try:
            exec(compile(drill.solution_code, f"{drill.id}_sol.py", "exec"), sol_mod.__dict__)
            exec(compile(drill.test_code or "", f"{drill.id}_test.py", "exec"), sol_mod.__dict__)
        finally:
            plt.close("all")

        starter_mod = types.ModuleType("drill_starter")
        sys.modules["drill_starter"] = starter_mod
        failed = False
        try:
            exec(compile(drill.starter_code, f"{drill.id}_starter.py", "exec"), starter_mod.__dict__)
            exec(compile(drill.test_code or "", f"{drill.id}_starter_test.py", "exec"), starter_mod.__dict__)
        except Exception:
            failed = True
        finally:
            plt.close("all")
        assert failed is True, f"Starter unexpectedly passed for drill {drill.id}"


def test_all_sandbox_numpy_drills_are_deterministic_and_non_silent() -> None:
    import contextlib
    import io
    import types

    sandbox_drills = [d for d in load_drills() if d.category == "numpy" and not d.test_code]
    assert len(sandbox_drills) == 60

    for drill in sandbox_drills:
        outputs: list[str] = []
        for _ in range(2):
            buf = io.StringIO()
            mod = types.ModuleType(f"sandbox_{drill.id}")
            with contextlib.redirect_stdout(buf):
                exec(compile(drill.solution_code, f"{drill.id}.py", "exec"), mod.__dict__)
            outputs.append(buf.getvalue().strip())
        assert outputs[0], f"Sandbox drill {drill.id} produced empty stdout"
        assert outputs[0] == outputs[1], f"Sandbox drill {drill.id} is non-deterministic"
