"""Regression tests verifying that graders accept valid alternative Python solutions."""

from __future__ import annotations

from backend.app.curriculum import load_all_lessons
from backend.app.drills import load_drills
from backend.app.executor import execute_python


def _run_lesson(lesson_id: str, code: str) -> None:
    lesson = load_all_lessons()[lesson_id]
    res = execute_python(code, mode="test", test_code=lesson.test_code)
    assert res.all_passed is True, f"{lesson_id} rejected valid solution: {res.tests} stderr={res.stderr}"


def _run_drill(drill_id: str, code: str) -> None:
    drill = next(d for d in load_drills() if d.id == drill_id)
    assert drill.test_code
    res = execute_python(code, mode="test", test_code=drill.test_code)
    assert res.all_passed is True, f"{drill_id} rejected valid solution: {res.tests} stderr={res.stderr}"


def test_py0_05_accepts_generator_expression_and_eager_validation() -> None:
    code = """
def batch_stream(items, batch_size):
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    return (items[i : i + batch_size] for i in range(0, len(items), batch_size))

def running_mean(values):
    def _gen():
        total = 0.0
        for i, v in enumerate(values, 1):
            total += v
            yield total / i
    return _gen()
"""
    _run_lesson("py0-05-iterators-generators", code)


def test_py0_08_accepts_iterator_without_demo_globals() -> None:
    code = """
import csv
from collections import defaultdict

def _is_float(s):
    try:
        float(s)
        return True
    except ValueError:
        return False

def stream_clean_penguins(csv_path):
    rows = csv.DictReader(csv_path.read_text(encoding="utf-8").splitlines())
    return (
        (r["species"].strip(), float(r["body_mass_g"]))
        for r in rows
        if (r.get("species") or "").strip() and _is_float(r.get("body_mass_g", ""))
    )

def mean_mass_by_species(csv_path):
    grouped = defaultdict(list)
    for sp, mass in stream_clean_penguins(csv_path):
        grouped[sp].append(mass)
    return {sp: round(sum(vals) / len(vals), 2) for sp, vals in grouped.items()}
"""
    _run_lesson("py0-08-python-to-ml-bridge", code)


def test_np_03_accepts_sample_ddof_1_zscore() -> None:
    code = """
import numpy as np

def normalize_rows(matrix):
    return matrix - matrix.mean(axis=1, keepdims=True)

def standardize_columns(matrix):
    return (matrix - matrix.mean(axis=0, keepdims=True)) / matrix.std(axis=0, ddof=1, keepdims=True)

def pairwise_differences(a, b):
    return a[:, None] - b[None, :]
"""
    _run_lesson("np-03-broadcasting-rules", code)


def test_np_05_accepts_math_dist_loop_and_rejects_loop_in_vectorized() -> None:
    valid_code = """
import math
import numpy as np

def distances_loop(points, query):
    q = query.tolist()
    return np.array([math.dist(row, q) for row in points.tolist()], dtype=np.float64)

def distances_vectorized(points, query):
    return np.linalg.norm(points - query, axis=1)
"""
    _run_lesson("np-05-vectorization-benchmarks", valid_code)

    cheating_code = """
import math
import numpy as np

def distances_loop(points, query):
    q = query.tolist()
    return np.array([math.dist(row, q) for row in points.tolist()], dtype=np.float64)

def distances_vectorized(points, query):
    return np.array([np.linalg.norm(r - query) for r in points])
"""
    lesson = load_all_lessons()["np-05-vectorization-benchmarks"]
    res = execute_python(cheating_code, mode="test", test_code=lesson.test_code)
    assert res.all_passed is False


def test_np_10_accepts_float32_scalar() -> None:
    code = """
import numpy as np

def moving_average_convolve(signal, window):
    return np.convolve(signal, np.ones(window) / window, mode="valid")

def dominant_frequency_hz(signal, sample_rate_hz):
    c = (signal - np.mean(signal)).astype(np.float32)
    mag = np.abs(np.fft.rfft(c))
    freqs = np.fft.rfftfreq(len(c), d=1.0 / sample_rate_hz).astype(np.float32)
    return freqs[np.argmax(mag)]
"""
    _run_lesson("np-10-signals-convolution-fft", code)


def test_pd_01_works_without_penguins_csv_global() -> None:
    code = """
import pandas as pd

def audit_dataframe(df):
    missing = {c: int(n) for c, n in df.isna().sum().items() if n > 0}
    return {
        "n_rows": len(df),
        "n_cols": df.shape[1],
        "numeric_cols": sorted(df.select_dtypes(include="number").columns.tolist()),
        "missing_counts": missing,
    }

def align_and_sum(s1, s2):
    return s1.add(s2, fill_value=0.0)
"""
    _run_lesson("pd-01-series-dataframe-anatomy", code)


def test_pd_04_accepts_sorted_dataframe_without_reset_index() -> None:
    code = """
import pandas as pd

def summarize_experiments(df):
    clean = df.dropna(subset=["val_loss"]).copy()
    clean["gap"] = clean["val_loss"] - clean["train_loss"]
    return (
        clean.groupby("run", as_index=False)
        .agg(min_val_loss=("val_loss", "min"), mean_gap=("gap", "mean"))
        .sort_values("min_val_loss")
    )

def add_run_best_gap(df):
    out = df.dropna(subset=["val_loss"]).copy()
    out["best_val_loss"] = out.groupby("run")["val_loss"].transform("min")
    out["delta_from_best"] = out["val_loss"] - out["best_val_loss"]
    return out
"""
    _run_lesson("pd-04-groupby-merging-viz", code)


def test_mpl_02_accepts_stepfilled_density_histograms() -> None:
    code = """
import numpy as np
import matplotlib.pyplot as plt

def plot_penguin_bars_and_hist(df):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 4))
    g = df.groupby("species")[["bill_length_mm", "bill_depth_mm"]].mean()
    x = np.arange(len(g))
    w = 0.35
    b1 = ax1.bar(x - w / 2, g["bill_length_mm"], w, label="Len")
    b2 = ax1.bar(x + w / 2, g["bill_depth_mm"], w, label="Dep")
    ax1.bar_label(b1)
    ax1.bar_label(b2)
    ax1.set_xticks(x, g.index)
    ax1.legend()
    for sp, grp in df.groupby("species"):
        ax2.hist(grp["body_mass_g"].dropna(), bins=16, density=True, histtype="stepfilled", alpha=0.5, label=sp)
    ax2.set_xlabel("Body Mass (g)")
    ax2.legend()
    return fig
"""
    _run_lesson("mpl-02-bars-histograms", code)


def test_mpl_03_accepts_pcolormesh_and_interleaved_colorbar_order() -> None:
    code = """
import matplotlib.pyplot as plt

def plot_scatter_and_corr_heatmap(df):
    cols = ["bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"]
    clean = df[cols].dropna()
    fig = plt.figure(figsize=(9, 4))
    ax1 = fig.add_subplot(1, 2, 1)
    sc = ax1.scatter(clean["bill_length_mm"], clean["flipper_length_mm"], c=clean["body_mass_g"], s=clean["bill_depth_mm"] * 3, cmap="viridis")
    fig.colorbar(sc, ax=ax1)
    ax2 = fig.add_subplot(1, 2, 2)
    corr = clean.corr().values
    qm = ax2.pcolormesh(corr, cmap="coolwarm", vmin=-1.0, vmax=1.0)
    fig.colorbar(qm, ax=ax2)
    for i in range(4):
        for j in range(4):
            ax2.text(j + 0.5, i + 0.5, f"{corr[i, j]:.2f}")
    return fig
"""
    _run_lesson("mpl-03-scatter-colormaps-images", code)


def test_mpl_06_accepts_plot_peak_marker_line() -> None:
    code = """
import numpy as np
import matplotlib.pyplot as plt

def plot_model_story(epochs, series_dict, focus_name):
    fig, ax = plt.subplots()
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    for name, vals in series_dict.items():
        is_focus = name == focus_name
        ax.plot(epochs, vals, linewidth=3.0 if is_focus else 1.2)
        ax.text(epochs[-1] + 0.2, vals[-1], name)
    fv = series_dict[focus_name]
    i = int(np.argmax(fv))
    ax.plot([epochs[i]], [fv[i]], marker="o")
    ax.annotate("Peak", xy=(epochs[i], fv[i]), xytext=(epochs[i] - 1, fv[i] - 0.05), arrowprops={"arrowstyle": "->"})
    return fig
"""
    _run_lesson("mpl-06-annotations-storytelling", code)


def test_mpl_08_accepts_single_vectorized_scatter_without_globals() -> None:
    code = """
import matplotlib.pyplot as plt

def build_penguins_eda_dashboard(df):
    theme = {"axes.spines.top": False, "axes.spines.right": False, "axes.grid": True}
    with plt.rc_context(theme):
        fig, axes = plt.subplot_mosaic([["scatter", "box"], ["counts", "counts"]], layout="constrained")
        cat = df["species"].astype("category")
        sc = axes["scatter"].scatter(df["flipper_length_mm"], df["body_mass_g"], c=cat.cat.codes)
        axes["scatter"].legend(sc.legend_elements()[0], list(cat.cat.categories))
        names = sorted(df["species"].dropna().unique())
        axes["box"].boxplot([df.loc[df["species"] == s, "bill_length_mm"].dropna() for s in names], tick_labels=names)
        cnt = df["island"].value_counts()
        bars = axes["counts"].barh(cnt.index, cnt.values)
        axes["counts"].bar_label(bars)
        fig.suptitle("Penguins EDA")
    return fig
"""
    _run_lesson("mpl-08-styles-rcparams-dashboard", code)


def test_drill_robustness_alternatives() -> None:
    # py-035 lerp using prompt's exact (1-t)*a + t*b formula
    _run_drill("py-035", "def lerp(a, b, t):\n    return (1.0 - t) * a + t * b\n")

    # py-088 using itertools.batched as suggested in hint
    _run_drill(
        "py-088",
        "from itertools import batched\ndef iter_batches(iterable, batch_size):\n    return (list(b) for b in batched(iterable, batch_size))\n",
    )

    # mpl-005 looping per category
    _run_drill(
        "mpl-005",
        """
import matplotlib.pyplot as plt
def plot_stacked_bars(cats, part_a, part_b):
    fig, ax = plt.subplots()
    for i, c in enumerate(cats):
        ax.bar(c, part_a[i], color="C0", label="A" if i == 0 else "_nolegend_")
        ax.bar(c, part_b[i], bottom=part_a[i], color="C1", label="B" if i == 0 else "_nolegend_")
    ax.legend()
    return fig
""",
    )

    # mpl-006 stepfilled histogram
    _run_drill(
        "mpl-006",
        """
import matplotlib.pyplot as plt
def plot_density_hist(samples, bins=20):
    fig, ax = plt.subplots()
    ax.hist(samples, bins=bins, density=True, histtype="stepfilled")
    return fig
""",
    )

    # mpl-011 GridSpec bottom panels created before top panel
    _run_drill(
        "mpl-011",
        """
import matplotlib.pyplot as plt
def plot_mosaic_layout():
    fig = plt.figure(layout="constrained")
    gs = fig.add_gridspec(2, 2)
    fig.add_subplot(gs[1, 0]).plot([1, 2])
    fig.add_subplot(gs[1, 1]).plot([1, 2])
    fig.add_subplot(gs[0, :]).plot([1, 2])
    return fig
""",
    )

    # mpl-016 direct labels with value suffix (as taught in mpl-06)
    _run_drill(
        "mpl-016",
        """
import matplotlib.pyplot as plt
def plot_direct_labels(x, series):
    fig, ax = plt.subplots()
    for name, y in series.items():
        ax.plot(x, y)
        ax.text(x[-1] + 0.2, y[-1], f"{name} ({y[-1]:.1f})")
    return fig
""",
    )
