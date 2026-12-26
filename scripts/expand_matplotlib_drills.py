"""Append 20 additional auto-tested Matplotlib drills (mpl-021..mpl-040) to matplotlib_drills.json."""

from __future__ import annotations

import json
from pathlib import Path

MATPLOTLIB_JSON = Path(__file__).resolve().parents[1] / "curriculum" / "drills" / "matplotlib_drills.json"
CHEAT = "Matplotlib Cheat Sheets (BSD-2)"
DIAG = "Matplotlib Statistical & ML Diagnostics"


def _mpl_drill(
    num: int,
    title: str,
    prompt_md: str,
    difficulty: int,
    topic: str,
    source: str,
    hint: str,
    starter_body: str,
    solution_body: str,
    preview_main: str,
    test_code: str,
) -> dict:
    return {
        "id": f"mpl-{num:03d}",
        "number": num,
        "title": title,
        "prompt_md": prompt_md,
        "difficulty": difficulty,
        "category": "matplotlib",
        "topic": topic,
        "source": source,
        "hint": hint,
        "starter_code": starter_body.strip() + "\n\n\n" + preview_main.strip() + "\n",
        "solution_code": solution_body.strip() + "\n\n\n" + preview_main.strip() + "\n",
        "test_code": test_code.strip() + "\n",
    }


EXTRA_MPL_DRILLS: list[dict] = [
    _mpl_drill(
        21,
        "Colored boxplot with custom group tick labels",
        "Implement `plot_box_groups(groups, labels) -> plt.Figure` rendering `ax.boxplot(groups, patch_artist=True)` and setting x-ticks `[1..k]` to `labels`.",
        1,
        "Distributions & Uncertainty",
        CHEAT,
        "Call `ax.boxplot(groups, patch_artist=True)`, `ax.set_xticks(range(1, len(labels)+1))`, `ax.set_xticklabels(labels)`.",
        """
import matplotlib.pyplot as plt

def plot_box_groups(groups: list, labels: list[str]) -> plt.Figure:
    # write your code here
    pass
""",
        """
import matplotlib.pyplot as plt

def plot_box_groups(groups: list, labels: list[str]) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.6, 3.4))
    bp = ax.boxplot(groups, patch_artist=True)
    for box in bp["boxes"]:
        box.set_facecolor("#38bdf8")
        box.set_alpha(0.6)
    ax.set_xticks(range(1, len(labels) + 1))
    ax.set_xticklabels(labels)
    ax.set_title("Group Boxplot")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_box_groups([[1, 2, 3, 4], [2, 5, 6, 9]], ["A", "B"])\n    if fig is not None:\n        plt.show()',
        """
fig = plot_box_groups([[1, 2, 3, 4], [2, 5, 6, 9], [4, 5, 5, 7]], ["A", "B", "C"])
ax = fig.axes[0]
assert len(ax.patches) >= 3
assert [t.get_text() for t in ax.get_xticklabels()] == ["A", "B", "C"]
""",
    ),
    _mpl_drill(
        22,
        "Violin plot with visible medians",
        "Implement `plot_violins(groups, labels) -> plt.Figure` using `ax.violinplot(groups, showmedians=True)` and setting x-tick labels to `labels`.",
        1,
        "Distributions & Uncertainty",
        CHEAT,
        "Call `ax.violinplot(groups, showmedians=True)` and set xticks/xticklabels explicitly.",
        """
import matplotlib.pyplot as plt

def plot_violins(groups: list, labels: list[str]) -> plt.Figure:
    # write your code here
    pass
""",
        """
import matplotlib.pyplot as plt

def plot_violins(groups: list, labels: list[str]) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.6, 3.4))
    ax.violinplot(groups, showmedians=True)
    ax.set_xticks(range(1, len(labels) + 1))
    ax.set_xticklabels(labels)
    ax.set_title("Violin Distributions")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_violins([[1, 2, 2, 3, 5], [3, 4, 6, 7, 8]], ["G1", "G2"])\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
rng = np.random.default_rng(0)
fig = plot_violins([rng.normal(0, 1, 50), rng.normal(2, 1, 50)], ["Ctrl", "Treat"])
ax = fig.axes[0]
assert len(ax.collections) >= 2 and [t.get_text() for t in ax.get_xticklabels()] == ["Ctrl", "Treat"]
""",
    ),
    _mpl_drill(
        23,
        "Step-function Empirical CDF (ECDF) curve",
        "Implement `plot_ecdf(samples) -> plt.Figure` plotting sorted `samples` against `np.arange(1, n+1)/n` via `ax.step(..., where='post')` with `ylim(0, 1.05)`.",
        1,
        "Distributions & Uncertainty",
        DIAG,
        "Sort `xs = np.sort(samples)`, `ys = np.arange(1, len(xs) + 1) / len(xs)`, and call `ax.step(xs, ys, where='post')`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_ecdf(samples: np.ndarray) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_ecdf(samples: np.ndarray) -> plt.Figure:
    xs = np.sort(np.asarray(samples, dtype=float))
    ys = np.arange(1, len(xs) + 1) / len(xs)
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    ax.step(xs, ys, where="post", linewidth=2, color="#0284c7")
    ax.set_ylim(0.0, 1.05)
    ax.set_ylabel("ECDF")
    ax.set_title("Empirical CDF")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_ecdf(np.array([2.0, 1.0, 5.0, 3.0, 4.0]))\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
fig = plot_ecdf(np.array([4.0, 1.0, 3.0, 2.0]))
ax = fig.axes[0]
assert len(ax.lines) == 1
assert np.allclose(ax.lines[0].get_xdata(), [1.0, 2.0, 3.0, 4.0])
assert np.allclose(ax.lines[0].get_ydata(), [0.25, 0.5, 0.75, 1.0])
""",
    ),
    _mpl_drill(
        24,
        "Symmetric errorbar plot with end caps",
        "Implement `plot_errorbars(x, y, yerr) -> plt.Figure` plotting `ax.errorbar(x, y, yerr=yerr, fmt='o-', capsize=4)`.",
        1,
        "Distributions & Uncertainty",
        CHEAT,
        "Use `ax.errorbar(x, y, yerr=yerr, fmt='o-', capsize=4)`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_errorbars(x, y, yerr) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_errorbars(x, y, yerr) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    ax.errorbar(x, y, yerr=yerr, fmt="o-", capsize=4, color="#10b981")
    ax.set_title("Mean ± Error")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_errorbars([1, 2, 3], [10, 12, 15], [1.2, 0.8, 1.5])\n    if fig is not None:\n        plt.show()',
        """
fig = plot_errorbars([1, 2, 3], [10, 12, 15], [1.0, 2.0, 1.5])
assert len(fig.axes[0].containers) >= 1
""",
    ),
    _mpl_drill(
        25,
        "Asymmetric confidence interval errorbars",
        "Implement `plot_asym_ci(x, med, lo_err, hi_err) -> plt.Figure` passing `yerr=[lo_err, hi_err]` to `ax.errorbar`.",
        2,
        "Distributions & Uncertainty",
        DIAG,
        "Pass `yerr=[lo_err, hi_err]` as a 2-row sequence to `ax.errorbar`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_asym_ci(x, med, lo_err, hi_err) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_asym_ci(x, med, lo_err, hi_err) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    ax.errorbar(x, med, yerr=[lo_err, hi_err], fmt="s", capsize=5, color="#0ea5e9")
    ax.set_title("Asymmetric 95% CI")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_asym_ci([1, 2, 3], [5, 7, 6], [0.5, 1.0, 0.4], [1.5, 2.2, 1.2])\n    if fig is not None:\n        plt.show()',
        """
fig = plot_asym_ci([1, 2], [5.0, 7.0], [0.5, 1.0], [1.5, 2.0])
assert len(fig.axes[0].containers) >= 1
""",
    ),
    _mpl_drill(
        26,
        "Residuals vs fitted scatter with zero reference line",
        "Implement `plot_residuals(y_pred, residuals) -> plt.Figure` scattering `(y_pred, residuals)` with a horizontal dashed line at `y = 0`.",
        1,
        "Distributions & Uncertainty",
        DIAG,
        "Plot `ax.scatter(y_pred, residuals)` and `ax.axhline(0.0, linestyle='--')`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_residuals(y_pred: np.ndarray, residuals: np.ndarray) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_residuals(y_pred: np.ndarray, residuals: np.ndarray) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    ax.scatter(y_pred, residuals, alpha=0.7, color="#6366f1")
    ax.axhline(0.0, linestyle="--", color="#ef4444")
    ax.set_xlabel("Fitted")
    ax.set_ylabel("Residual")
    ax.set_title("Residuals vs Fitted")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_residuals(np.array([1, 2, 3, 4]), np.array([0.2, -0.4, 0.1, 0.3]))\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
fig = plot_residuals(np.array([1.0, 2.0, 3.0]), np.array([0.1, -0.2, 0.1]))
ax = fig.axes[0]
assert len(ax.collections) >= 1 and len(ax.lines) >= 1
""",
    ),
    _mpl_drill(
        27,
        "2D hexbin density plot for dense scatter data",
        "Implement `plot_hexbin(x, y, gridsize=18) -> plt.Figure` calling `hb = ax.hexbin(x, y, gridsize=gridsize, cmap='inferno')` and adding `fig.colorbar(hb, ax=ax)`.",
        2,
        "Distributions & Uncertainty",
        CHEAT,
        "Use `hb = ax.hexbin(x, y, gridsize=gridsize, cmap='inferno'); fig.colorbar(hb, ax=ax)`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_hexbin(x: np.ndarray, y: np.ndarray, gridsize: int = 18) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_hexbin(x: np.ndarray, y: np.ndarray, gridsize: int = 18) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    hb = ax.hexbin(x, y, gridsize=gridsize, cmap="inferno")
    fig.colorbar(hb, ax=ax, label="Count")
    ax.set_title("2D Hexbin Density")
    return fig
""",
        'if __name__ == "__main__":\n    rng = np.random.default_rng(0)\n    fig = plot_hexbin(rng.normal(size=500), rng.normal(size=500))\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
rng = np.random.default_rng(0)
fig = plot_hexbin(rng.normal(size=300), rng.normal(size=300), gridsize=12)
assert len(fig.axes) == 2 and len(fig.axes[0].collections) >= 1
""",
    ),
    _mpl_drill(
        28,
        "Logarithmic y-axis scale for exponential loss curves",
        "Implement `plot_log_loss(epochs, loss) -> plt.Figure` plotting `(epochs, loss)` and calling `ax.set_yscale('log')`.",
        1,
        "Scales, Spans & Layouts",
        CHEAT,
        "Call `ax.plot(epochs, loss)` and `ax.set_yscale('log')`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_log_loss(epochs, loss) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_log_loss(epochs, loss) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    ax.plot(epochs, loss, marker="o", color="#0284c7")
    ax.set_yscale("log")
    ax.set_xlabel("Epoch")
    ax.set_ylabel("Loss (log)")
    ax.set_title("Training Loss (Log Scale)")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_log_loss([1, 2, 3, 4], [1.0, 0.2, 0.04, 0.008])\n    if fig is not None:\n        plt.show()',
        """
fig = plot_log_loss([1, 2, 3], [1.0, 0.1, 0.01])
assert fig.axes[0].get_yscale() == "log" and len(fig.axes[0].lines) == 1
""",
    ),
    _mpl_drill(
        29,
        "Highlight a time regime using axvspan and axhspan",
        "Implement `plot_regime_span(x, y, x0, x1) -> plt.Figure` plotting `(x, y)` and shading vertical interval `[x0, x1]` with `ax.axvspan(x0, x1, alpha=0.2)`.",
        1,
        "Scales, Spans & Layouts",
        CHEAT,
        "Call `ax.axvspan(x0, x1, color='#f59e0b', alpha=0.2)` alongside `ax.plot(x, y)`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_regime_span(x, y, x0: float, x1: float) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_regime_span(x, y, x0: float, x1: float) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    ax.axvspan(x0, x1, color="#f59e0b", alpha=0.2, label="Regime")
    ax.plot(x, y, color="#0284c7", linewidth=2)
    ax.legend()
    ax.set_title("Highlighted Time Regime")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_regime_span(np.arange(10), np.sin(np.arange(10)), 3, 6)\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
fig = plot_regime_span(np.arange(10), np.arange(10), 2, 5)
ax = fig.axes[0]
assert len(ax.patches) >= 1 and len(ax.lines) >= 1
""",
    ),
    _mpl_drill(
        30,
        "Weighted column widths via GridSpec width_ratios",
        "Implement `plot_3to1_layout() -> plt.Figure` using `plt.subplots(1, 2, gridspec_kw={'width_ratios': [3, 1]}, layout='constrained')` with data in both axes.",
        2,
        "Scales, Spans & Layouts",
        CHEAT,
        "Pass `gridspec_kw={'width_ratios': [3, 1]}` to `plt.subplots(1, 2, ...)`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_3to1_layout() -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_3to1_layout() -> plt.Figure:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.0, 3.4), gridspec_kw={"width_ratios": [3, 1]}, layout="constrained")
    x = np.linspace(0, 10, 50)
    ax1.plot(x, np.sin(x)); ax1.set_title("Main Signal")
    ax2.hist(np.sin(x), orientation="horizontal"); ax2.set_title("Dist")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_3to1_layout()\n    if fig is not None:\n        plt.show()',
        """
fig = plot_3to1_layout()
assert len(fig.axes) == 2
w0 = fig.axes[0].get_subplotspec().get_position(fig).width
w1 = fig.axes[1].get_subplotspec().get_position(fig).width
assert w0 > w1 * 2.2
""",
    ),
    _mpl_drill(
        31,
        "Stacked time series sharing the x-axis (sharex=True)",
        "Implement `plot_shared_x(t, price, vol) -> plt.Figure` using `plt.subplots(2, 1, sharex=True)` plotting `price` on top and `vol` bars on bottom.",
        1,
        "Scales, Spans & Layouts",
        CHEAT,
        "Create `fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True)` and plot line on `ax1`, bar on `ax2`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_shared_x(t, price, vol) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_shared_x(t, price, vol) -> plt.Figure:
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(6.0, 4.2), sharex=True, layout="constrained")
    ax1.plot(t, price, color="#0284c7", linewidth=2); ax1.set_ylabel("Price")
    ax2.bar(t, vol, color="#94a3b8"); ax2.set_ylabel("Volume")
    ax1.set_title("Price & Volume")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_shared_x([1, 2, 3, 4], [100, 102, 101, 105], [20, 35, 18, 42])\n    if fig is not None:\n        plt.show()',
        """
fig = plot_shared_x([1, 2, 3], [10, 12, 11], [5, 8, 6])
assert len(fig.axes) == 2 and fig.axes[0].get_shared_x_axes().joined(fig.axes[0], fig.axes[1])
""",
    ),
    _mpl_drill(
        32,
        "Format currency ticks with StrMethodFormatter",
        "Implement `plot_dollar_bars(labels, amounts) -> plt.Figure` formatting y-axis ticks as `'$1,200'` using `mticker.StrMethodFormatter('${x:,.0f}')`.",
        2,
        "Scales, Spans & Layouts",
        CHEAT,
        "Call `ax.yaxis.set_major_formatter(mticker.StrMethodFormatter('${x:,.0f}'))`.",
        """
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

def plot_dollar_bars(labels: list[str], amounts: list[float]) -> plt.Figure:
    # write your code here
    pass
""",
        """
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

def plot_dollar_bars(labels: list[str], amounts: list[float]) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.6, 3.2))
    ax.bar(labels, amounts, color="#10b981")
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("${x:,.0f}"))
    ax.set_title("Revenue ($)")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_dollar_bars(["Q1", "Q2", "Q3"], [12500, 18200, 24000])\n    if fig is not None:\n        plt.show()',
        """
import matplotlib.ticker as mticker
fig = plot_dollar_bars(["Q1", "Q2"], [1200, 2500])
fmt = fig.axes[0].yaxis.get_major_formatter()
assert isinstance(fmt, mticker.StrMethodFormatter) and fmt(1200, 0) == "$1,200"
""",
    ),
    _mpl_drill(
        33,
        "Equal aspect ratio for geometric circles & PCA biplots",
        "Implement `plot_unit_circle() -> plt.Figure` plotting `(cos(t), sin(t))` with `ax.set_aspect('equal', adjustable='box')`.",
        1,
        "Scales, Spans & Layouts",
        CHEAT,
        "Call `ax.set_aspect('equal', adjustable='box')` so circles aren't stretched into ellipses.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_unit_circle() -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_unit_circle() -> plt.Figure:
    t = np.linspace(0, 2 * np.pi, 120)
    fig, ax = plt.subplots(figsize=(4.0, 4.0))
    ax.plot(np.cos(t), np.sin(t), linewidth=2, color="#0284c7")
    ax.set_aspect("equal", adjustable="box")
    ax.set_title("Unit Circle")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_unit_circle()\n    if fig is not None:\n        plt.show()',
        """
fig = plot_unit_circle()
ax = fig.axes[0]
assert ax.get_aspect() in (1.0, "equal") and len(ax.lines) == 1
""",
    ),
    _mpl_drill(
        34,
        "Zoomed inset detail panel via ax.inset_axes",
        "Implement `plot_with_zoom_inset(x, y) -> plt.Figure` plotting `(x, y)` on `ax`, adding `axins = ax.inset_axes([0.55, 0.52, 0.4, 0.4])`, plotting the zoomed slice `xlim(2, 4)`, and calling `ax.indicate_inset_zoom(axins)`.",
        3,
        "Scales, Spans & Layouts",
        CHEAT,
        "Use `axins = ax.inset_axes([0.55, 0.52, 0.4, 0.4])`, `axins.plot(x, y)`, `axins.set_xlim(2, 4)`, and `ax.indicate_inset_zoom(axins)`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_with_zoom_inset(x: np.ndarray, y: np.ndarray) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_with_zoom_inset(x: np.ndarray, y: np.ndarray) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(6.0, 3.8))
    ax.plot(x, y, color="#0284c7")
    axins = ax.inset_axes([0.55, 0.52, 0.4, 0.4])
    axins.plot(x, y, color="#0284c7")
    axins.set_xlim(2.0, 4.0)
    ax.indicate_inset_zoom(axins, edgecolor="#64748b")
    ax.set_title("Signal with Zoom Inset")
    return fig
""",
        'if __name__ == "__main__":\n    x = np.linspace(0, 10, 200)\n    fig = plot_with_zoom_inset(x, np.sin(x) + 0.1 * np.sin(15 * x))\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
x = np.linspace(0, 10, 100)
fig = plot_with_zoom_inset(x, np.sin(x))
assert len(fig.axes[0].child_axes) >= 1
""",
    ),
    _mpl_drill(
        35,
        "Annotated confusion matrix heatmap with cell values",
        "Implement `plot_confusion_heatmap(cm: np.ndarray, labels: list[str]) -> plt.Figure` displaying `cm` with `ax.imshow(cm, cmap='Blues')` and placing integer text labels inside every `(i, j)` cell via `ax.text`.",
        2,
        "ML & Storytelling Diagnostics",
        DIAG,
        "Loop over `i, j` and call `ax.text(j, i, str(int(cm[i, j])), ha='center', va='center')`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_confusion_heatmap(cm: np.ndarray, labels: list[str]) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_confusion_heatmap(cm: np.ndarray, labels: list[str]) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(4.4, 3.8))
    ax.imshow(cm, cmap="Blues")
    thresh = cm.max() / 2.0
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            ax.text(j, i, str(int(cm[i, j])), ha="center", va="center", color="white" if cm[i, j] > thresh else "black")
    ax.set_xticks(range(len(labels))); ax.set_xticklabels(labels)
    ax.set_yticks(range(len(labels))); ax.set_yticklabels(labels)
    ax.set_xlabel("Predicted"); ax.set_ylabel("Actual")
    ax.set_title("Confusion Matrix")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_confusion_heatmap(np.array([[45, 5], [3, 47]]), ["Neg", "Pos"])\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
fig = plot_confusion_heatmap(np.array([[40, 2], [3, 55]]), ["Neg", "Pos"])
ax = fig.axes[0]
assert len(ax.images) == 1 and len(ax.texts) == 4
assert set(t.get_text() for t in ax.texts) == {"40", "2", "3", "55"}
""",
    ),
    _mpl_drill(
        36,
        "Horizontal lollipop chart for sorted feature importances",
        "Implement `plot_feature_lollipop(names, scores) -> plt.Figure` sorting features ascending and drawing stems via `ax.hlines(y, 0, vals)` plus endpoint dots via `ax.plot(vals, y, 'o')`.",
        2,
        "ML & Storytelling Diagnostics",
        CHEAT,
        "Sort `(scores, names)` ascending, plot `ax.hlines(y_pos, 0, sorted_scores)` and `ax.plot(sorted_scores, y_pos, 'o')`, then set y-tick labels.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_feature_lollipop(names: list[str], scores: list[float]) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_feature_lollipop(names: list[str], scores: list[float]) -> plt.Figure:
    order = np.argsort(scores)
    s_names = [names[i] for i in order]
    s_vals = [scores[i] for i in order]
    y = np.arange(len(s_names))
    fig, ax = plt.subplots(figsize=(5.8, 3.4))
    ax.hlines(y, 0, s_vals, color="#38bdf8", linewidth=2.5)
    ax.plot(s_vals, y, "o", color="#0284c7", markersize=7)
    ax.set_yticks(y); ax.set_yticklabels(s_names)
    ax.set_xlabel("Importance")
    ax.set_title("Feature Importance Lollipop")
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_feature_lollipop(["f1", "f2", "f3"], [0.15, 0.62, 0.23])\n    if fig is not None:\n        plt.show()',
        """
fig = plot_feature_lollipop(["b", "a", "c"], [0.5, 0.1, 0.4])
ax = fig.axes[0]
assert len(ax.collections) >= 1 and len(ax.lines) >= 1
assert [t.get_text() for t in ax.get_yticklabels()] == ["a", "c", "b"]
""",
    ),
    _mpl_drill(
        37,
        "Cumulative PCA scree plot with 90% threshold guide",
        "Implement `plot_pca_scree(ratios) -> plt.Figure` plotting bar individual variance ratios, a cumulative line `np.cumsum(ratios)`, and a dashed horizontal line at `0.90`.",
        2,
        "ML & Storytelling Diagnostics",
        DIAG,
        "Plot `ax.bar(idx, ratios)` and `ax.plot(idx, np.cumsum(ratios), marker='o')`, plus `ax.axhline(0.90, linestyle='--')`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_pca_scree(ratios: np.ndarray) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_pca_scree(ratios: np.ndarray) -> plt.Figure:
    r = np.asarray(ratios, dtype=float)
    x = np.arange(1, len(r) + 1)
    fig, ax = plt.subplots(figsize=(5.8, 3.4))
    ax.bar(x, r, alpha=0.55, color="#38bdf8", label="Individual")
    ax.plot(x, np.cumsum(r), marker="o", color="#0f172a", linewidth=2, label="Cumulative")
    ax.axhline(0.90, linestyle="--", color="#ef4444", label="90% Threshold")
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("Principal Component"); ax.set_ylabel("Explained Variance Ratio")
    ax.set_title("PCA Scree Plot")
    ax.legend()
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_pca_scree(np.array([0.45, 0.28, 0.14, 0.08, 0.05]))\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
fig = plot_pca_scree(np.array([0.5, 0.3, 0.15, 0.05]))
ax = fig.axes[0]
assert len(ax.patches) == 4 and len(ax.lines) >= 2 and ax.get_legend() is not None
""",
    ),
    _mpl_drill(
        38,
        "Precision–Recall curve with baseline prevalence line",
        "Implement `plot_pr_curve(recall, precision, prevalence) -> plt.Figure` plotting `(recall, precision)` with `ax.step(..., where='post')` and a dashed baseline `ax.axhline(prevalence, linestyle='--')`.",
        2,
        "ML & Storytelling Diagnostics",
        DIAG,
        "Call `ax.step(recall, precision, where='post', label='Model')` and `ax.axhline(prevalence, linestyle='--', label='Baseline')`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_pr_curve(recall: np.ndarray, precision: np.ndarray, prevalence: float) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_pr_curve(recall: np.ndarray, precision: np.ndarray, prevalence: float) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.6, 3.4))
    ax.step(recall, precision, where="post", linewidth=2, color="#0284c7", label="Classifier")
    ax.axhline(prevalence, linestyle="--", color="#64748b", label=f"Baseline ({prevalence:.2f})")
    ax.set_xlim(0, 1); ax.set_ylim(0, 1.05)
    ax.set_xlabel("Recall"); ax.set_ylabel("Precision")
    ax.set_title("Precision-Recall Curve")
    ax.legend()
    return fig
""",
        'if __name__ == "__main__":\n    fig = plot_pr_curve(np.array([0.0, 0.4, 0.8, 1.0]), np.array([1.0, 0.9, 0.7, 0.2]), 0.15)\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
fig = plot_pr_curve(np.array([0.0, 0.5, 1.0]), np.array([1.0, 0.8, 0.2]), 0.1)
ax = fig.axes[0]
assert len(ax.lines) >= 2 and ax.get_legend() is not None
""",
    ),
    _mpl_drill(
        39,
        "Validation curve with shaded ±1 std uncertainty band",
        "Implement `plot_val_band(param_vals, mean_s, std_s) -> plt.Figure` plotting `mean_s` with `ax.plot` and shading `[mean_s - std_s, mean_s + std_s]` via `ax.fill_between`.",
        2,
        "ML & Storytelling Diagnostics",
        DIAG,
        "Use `ax.fill_between(param_vals, mean_s - std_s, mean_s + std_s, alpha=0.2)` and `ax.plot(param_vals, mean_s, marker='o')`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_val_band(param_vals: np.ndarray, mean_s: np.ndarray, std_s: np.ndarray) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_val_band(param_vals: np.ndarray, mean_s: np.ndarray, std_s: np.ndarray) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(5.8, 3.4))
    ax.fill_between(param_vals, mean_s - std_s, mean_s + std_s, alpha=0.22, color="#10b981")
    ax.plot(param_vals, mean_s, marker="o", color="#059669", linewidth=2, label="CV Mean ± 1 SD")
    ax.set_title("Cross-Validation Band")
    ax.legend()
    return fig
""",
        'if __name__ == "__main__":\n    p = np.array([1, 2, 4, 8]); m = np.array([0.7, 0.82, 0.88, 0.84]); s = np.array([0.03, 0.02, 0.02, 0.04])\n    fig = plot_val_band(p, m, s)\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
fig = plot_val_band(np.array([1, 2, 3]), np.array([0.7, 0.8, 0.75]), np.array([0.02, 0.03, 0.02]))
ax = fig.axes[0]
assert len(ax.lines) == 1 and len(ax.collections) >= 1
""",
    ),
    _mpl_drill(
        40,
        "2D classifier probability boundary contourf + scatter",
        "Implement `plot_linear_boundary(X, y, w, b) -> plt.Figure` evaluating `Z = 1 / (1 + np.exp(-(w[0]*xx + w[1]*yy + b)))` on a 30x30 meshgrid, rendering `contourf` + `contour(levels=[0.5])` + `scatter(X[:,0], X[:,1], c=y)`.",
        3,
        "ML & Storytelling Diagnostics",
        DIAG,
        "Build `xx, yy = np.meshgrid(...)`, compute sigmoid `Z`, draw `ax.contourf`, `ax.contour(..., levels=[0.5])`, and `ax.scatter`.",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_linear_boundary(X: np.ndarray, y: np.ndarray, w: np.ndarray, b: float) -> plt.Figure:
    # write your code here
    pass
""",
        """
import numpy as np
import matplotlib.pyplot as plt

def plot_linear_boundary(X: np.ndarray, y: np.ndarray, w: np.ndarray, b: float) -> plt.Figure:
    xx, yy = np.meshgrid(
        np.linspace(X[:, 0].min() - 1, X[:, 0].max() + 1, 30),
        np.linspace(X[:, 1].min() - 1, X[:, 1].max() + 1, 30),
    )
    Z = 1.0 / (1.0 + np.exp(-(w[0] * xx + w[1] * yy + b)))
    fig, ax = plt.subplots(figsize=(5.6, 3.8))
    ax.contourf(xx, yy, Z, levels=15, cmap="RdBu", alpha=0.5)
    ax.contour(xx, yy, Z, levels=[0.5], colors="black", linewidths=1.5)
    ax.scatter(X[:, 0], X[:, 1], c=y, cmap="RdBu", edgecolors="black")
    ax.set_title("2D Decision Boundary")
    return fig
""",
        'if __name__ == "__main__":\n    X = np.array([[-2, -1], [-1, -2], [2, 1], [1, 2]], dtype=float); y = np.array([0, 0, 1, 1])\n    fig = plot_linear_boundary(X, y, np.array([1.0, 1.0]), 0.0)\n    if fig is not None:\n        plt.show()',
        """
import numpy as np
X = np.array([[-2, -1], [-1, -2], [2, 1], [1, 2]], dtype=float)
fig = plot_linear_boundary(X, np.array([0, 0, 1, 1]), np.array([1.0, 1.0]), 0.0)
assert len(fig.axes[0].collections) >= 2
""",
    ),
]


def main() -> None:
    data = json.loads(MATPLOTLIB_JSON.read_text(encoding="utf-8"))
    base = [d for d in data["drills"] if d["number"] <= 20]
    assert len(base) == 20, f"Expected 20 base matplotlib drills, got {len(base)}"
    combined = base + EXTRA_MPL_DRILLS
    assert len(combined) == 40
    MATPLOTLIB_JSON.write_text(json.dumps({"drills": combined}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(combined)} Matplotlib drills to {MATPLOTLIB_JSON}")


if __name__ == "__main__":
    main()
