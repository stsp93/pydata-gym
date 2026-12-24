"""Enrich all 65 lessons with sequential module orders, curated external docs (`resources`),
and verified `related_drills` cross-links.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.config import CURRICULUM_DIR  # noqa: E402
from backend.app.curriculum import load_all_lessons  # noqa: E402
from backend.app.drills import load_drills  # noqa: E402


def _res(title: str, url: str, source: str, kind: str = "docs") -> dict:
    return {"title": title, "url": url, "source": source, "kind": kind}


# Exact track-wide sequential order so sidebar numbers are 1..N cleanly across modules
ORDER_MAP: dict[str, int] = {
    # Track 1: Python for Developers (14)
    "py0-01-syntax-object-model": 1,
    "py0-09-strings-formatting-text": 2,
    "py0-10-numerics-booleans-conversion": 3,
    "py0-02-collections-mutability": 4,
    "py0-12-regex-dirty-text-parsing": 5,
    "py0-03-functions-closures": 6,
    "py0-04-comprehensions-pipelines": 7,
    "py0-05-iterators-generators": 8,
    "py0-13-collections-itertools-algorithms": 9,
    "py0-11-decorators-functools": 10,
    "py0-06-oop-dataclasses-dunders": 11,
    "py0-07-exceptions-context-io": 12,
    "py0-14-cpython-gotchas-typing-protocols": 13,
    "py0-08-python-to-ml-bridge": 14,
    # Track 2: NumPy Mastery (13)
    "np-01-arrays-dtypes-strides": 1,
    "np-02-indexing-slicing-masks": 2,
    "np-03-broadcasting-rules": 3,
    "np-04-reshaping-stacking": 4,
    "np-05-vectorization-benchmarks": 5,
    "np-07-statistics-nan-outliers": 6,
    "np-06-linear-algebra-pca": 7,
    "np-11-modern-rng-monte-carlo-bootstrap": 8,
    "np-08-multidim-tensors-axes": 9,
    "np-09-ml-from-scratch-numpy": 10,
    "np-13-logistic-regression-softmax-scratch": 11,
    "np-10-signals-convolution-fft": 12,
    "np-12-2d-kernels-image-patches": 13,
    # Track 3: Pandas Mastery (13)
    "pd-01-series-dataframe-anatomy": 1,
    "pd-02-loc-iloc-filtering": 2,
    "pd-03-missing-data-cleaning": 3,
    "pd-10-method-chaining-assign-cow": 4,
    "pd-04-groupby-merging-viz": 5,
    "pd-05-time-series-rolling": 6,
    "pd-12-merge-asof-event-windows": 7,
    "pd-06-memory-dtypes-chunking": 8,
    "pd-07-merging-joining-tables": 9,
    "pd-08-pivoting-melting-reshaping": 10,
    "pd-11-multiindex-hierarchical-analytics": 11,
    "pd-09-strings-binning-eda": 12,
    "pd-13-dirty-data-audit-capstone": 13,
    # Track 4: Matplotlib & Viz (11)
    "mpl-01-oo-artists-lines": 1,
    "mpl-02-bars-histograms": 2,
    "mpl-03-scatter-colormaps-images": 3,
    "mpl-09-distributions-box-violin-ecdf": 4,
    "mpl-04-subplots-gridspec-twinx": 5,
    "mpl-05-spines-ticks-transforms": 6,
    "mpl-10-uncertainty-errorbars-residuals": 7,
    "mpl-06-annotations-storytelling": 8,
    "mpl-07-3d-surfaces-contours": 9,
    "mpl-08-styles-rcparams-dashboard": 10,
    "mpl-11-ml-visual-diagnostics": 11,
    # Track 5: Core ML (14)
    "ml-01-sklearn-datasets-splits": 1,
    "ml-02-binary-classification-metrics": 2,
    "ml-03-pipelines-preprocessing": 3,
    "ml-04-pandas-output-feature-names": 4,
    "ml-05-linear-polynomial-regression-metrics": 5,
    "ml-06-ridge-lasso-elasticnet": 6,
    "ml-07-imbalanced-thresholds-calibration": 7,
    "ml-08-validation-learning-curves": 8,
    "ml-09-cv-leakage-timeseries-groups": 9,
    "ml-10-grid-randomized-search-nested-cv": 10,
    "ml-11-decision-trees-random-forests": 11,
    "ml-12-hist-gradient-boosting-tabular": 12,
    "ml-13-permutation-importance-inspection": 13,
    "ml-14-pca-clustering-kmeans-dbscan": 14,
}


# Curated Practice Gym drill cross-links for lessons missing them (or needing richer coverage)
DRILLS_BACKFILL: dict[str, list[str]] = {
    "py0-01-syntax-object-model": ["py-014", "py-015", "py-026"],
    "py0-02-collections-mutability": ["py-027", "py-031", "py-041"],
    "py0-03-functions-closures": ["py-071", "py-073", "py-076"],
    "py0-04-comprehensions-pipelines": ["py-081", "py-084", "py-088"],
    "py0-05-iterators-generators": ["py-056", "py-060", "py-064"],
    "py0-06-oop-dataclasses-dunders": ["py-091", "py-094", "py-098"],
    "py0-07-exceptions-context-io": ["py-101", "py-104", "py-108"],
    "py0-08-python-to-ml-bridge": ["py-111", "py-115", "py-119"],
    "pd-01-series-dataframe-anatomy": ["pd-001", "pd-002", "pd-003"],
    "pd-02-loc-iloc-filtering": ["pd-004", "pd-006", "pd-044"],
    "pd-03-missing-data-cleaning": ["pd-009", "pd-012", "pd-064"],
    "pd-04-groupby-merging-viz": ["pd-016", "pd-019", "pd-059", "pd-067"],
    "pd-05-time-series-rolling": ["pd-035", "pd-038", "pd-054", "pd-058"],
    "pd-06-memory-dtypes-chunking": ["pd-040", "pd-078"],
    "mpl-08-styles-rcparams-dashboard": ["mpl-020", "mpl-030", "mpl-031"],
    "ml-01-sklearn-datasets-splits": ["sk-001", "sk-002", "sk-011"],
    "ml-02-binary-classification-metrics": ["sk-031", "sk-032", "sk-033", "sk-034"],
    "ml-03-pipelines-preprocessing": ["sk-005", "sk-007", "sk-012", "sk-015"],
}


# Curated official documentation & open educational resources per lesson
RESOURCES_MAP: dict[str, list[dict]] = {
    # Track 1: Python
    "py0-01-syntax-object-model": [
        _res("Python Data Model (Objects, Values & Types)", "https://docs.python.org/3/reference/datamodel.html", "Python Official Docs", "docs"),
        _res("Truth Value Testing & Boolean Operations", "https://docs.python.org/3/library/stdtypes.html#truth-value-testing", "Python Official Docs", "docs"),
        _res("wtfpython — Object Identity & Binding Quirks", "https://github.com/satwikkansal/wtfpython", "wtfpython (WTFPL)", "tutorial"),
    ],
    "py0-02-collections-mutability": [
        _res("Python Data Structures Tutorial (Lists, Tuples, Sets, Dicts)", "https://docs.python.org/3/tutorial/datastructures.html", "Python Official Docs", "tutorial"),
        _res("Time Complexity of Built-in Collections", "https://wiki.python.org/moin/TimeComplexity", "Python Wiki", "cheatsheet"),
    ],
    "py0-03-functions-closures": [
        _res("Defining Functions & Default Argument Values", "https://docs.python.org/3/tutorial/controlflow.html#defining-functions", "Python Official Docs", "tutorial"),
        _res("Python FAQ — Mutable Defaults & Loop Lambdas", "https://docs.python.org/3/faq/programming.html#why-are-default-values-shared-between-objects", "Python Official Docs", "docs"),
    ],
    "py0-04-comprehensions-pipelines": [
        _res("List, Dict & Set Comprehensions", "https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions", "Python Official Docs", "tutorial"),
        _res("Built-in Functions: zip, enumerate, sorted, any, all", "https://docs.python.org/3/library/functions.html", "Python Official Docs", "docs"),
    ],
    "py0-05-iterators-generators": [
        _res("Functional Programming HOWTO — Iterators & Generators", "https://docs.python.org/3/howto/functional.html", "Python Official Docs", "tutorial"),
        _res("Generator Expressions & yield Reference", "https://docs.python.org/3/reference/expressions.html#yield-expressions", "Python Official Docs", "docs"),
    ],
    "py0-06-oop-dataclasses-dunders": [
        _res("dataclasses — Data Classes Reference", "https://docs.python.org/3/library/dataclasses.html", "Python Official Docs", "docs"),
        _res("Special Method Names (Dunder Protocols)", "https://docs.python.org/3/reference/datamodel.html#special-method-names", "Python Official Docs", "docs"),
    ],
    "py0-07-exceptions-context-io": [
        _res("Errors and Exceptions & EAFP Idioms", "https://docs.python.org/3/tutorial/errors.html", "Python Official Docs", "tutorial"),
        _res("contextlib & pathlib Standard Library Docs", "https://docs.python.org/3/library/contextlib.html", "Python Official Docs", "docs"),
    ],
    "py0-08-python-to-ml-bridge": [
        _res("csv — CSV File Reading and Writing", "https://docs.python.org/3/library/csv.html", "Python Official Docs", "docs"),
        _res("statistics — Mathematical Statistics Functions", "https://docs.python.org/3/library/statistics.html", "Python Official Docs", "docs"),
    ],
    "py0-09-strings-formatting-text": [
        _res("String Methods & Format Specification Mini-Language", "https://docs.python.org/3/library/string.html#formatspec", "Python Official Docs", "docs"),
        _res("Unicode HOWTO", "https://docs.python.org/3/howto/unicode.html", "Python Official Docs", "tutorial"),
    ],
    "py0-10-numerics-booleans-conversion": [
        _res("Floating-Point Arithmetic: Issues and Limitations", "https://docs.python.org/3/tutorial/floatingpoint.html", "Python Official Docs", "tutorial"),
        _res("decimal — Fixed-Point & Floating-Point Arithmetic", "https://docs.python.org/3/library/decimal.html", "Python Official Docs", "docs"),
    ],
    "py0-11-decorators-functools": [
        _res("functools — Higher-Order Functions (@wraps, @lru_cache, partial)", "https://docs.python.org/3/library/functools.html", "Python Official Docs", "docs"),
        _res("PEP 318 — Decorators for Functions and Methods", "https://peps.python.org/pep-0318/", "Python PEPs", "docs"),
    ],
    # Track 2: NumPy
    "np-01-arrays-dtypes-strides": [
        _res("NumPy Array Internals: Memory Layout & Strides", "https://numpy.org/doc/stable/dev/internals.html", "NumPy Official Docs", "docs"),
        _res("From Python to NumPy — Anatomy of an Array", "https://www.labri.fr/perso/nrougier/from-python-to-numpy/", "Nicolas P. Rougier (Free Online Book)", "book"),
    ],
    "np-02-indexing-slicing-masks": [
        _res("Indexing on ndarrays (Basic vs Advanced)", "https://numpy.org/doc/stable/user/basics.indexing.html", "NumPy Official Docs", "docs"),
        _res("Copies and Views in NumPy", "https://numpy.org/doc/stable/user/basics.copies.html", "NumPy Official Docs", "docs"),
    ],
    "np-03-broadcasting-rules": [
        _res("NumPy Broadcasting Rules", "https://numpy.org/doc/stable/user/basics.broadcasting.html", "NumPy Official Docs", "docs"),
        _res("Computation on Arrays: Broadcasting (PDSH Online)", "https://jakevdp.github.io/PythonDataScienceHandbook/02.05-computation-on-arrays-broadcasting.html", "Python Data Science Handbook", "book"),
    ],
    "np-04-reshaping-stacking": [
        _res("Array Manipulation Routines (reshape, stack, concatenate)", "https://numpy.org/doc/stable/reference/routines.array-manipulation.html", "NumPy Official Docs", "docs"),
        _res("NumPy: The Absolute Basics for Beginners", "https://numpy.org/doc/stable/user/absolute_beginners.html", "NumPy Official Docs", "tutorial"),
    ],
    "np-05-vectorization-benchmarks": [
        _res("Universal Functions (ufunc) & Vectorization", "https://numpy.org/doc/stable/reference/ufuncs.html", "NumPy Official Docs", "docs"),
        _res("From Python to NumPy — Code Vectorization", "https://www.labri.fr/perso/nrougier/from-python-to-numpy/#code-vectorization", "Nicolas P. Rougier (Free Online Book)", "book"),
    ],
    "np-06-linear-algebra-pca": [
        _res("NumPy Linear Algebra (numpy.linalg)", "https://numpy.org/doc/stable/reference/routines.linalg.html", "NumPy Official Docs", "docs"),
        _res("Linear Algebra on N-Dimensional Arrays Tutorial", "https://numpy.org/numpy-tutorials/content/tutorial-svd.html", "NumPy Tutorials (BSD-3)", "tutorial"),
    ],
    "np-07-statistics-nan-outliers": [
        _res("NumPy Statistics Routines (nanmean, percentile, quantile)", "https://numpy.org/doc/stable/reference/routines.statistics.html", "NumPy Official Docs", "docs"),
        _res("Scientific Python Lectures — NumPy Operations", "https://lectures.scientific-python.org/intro/numpy/operations.html", "Scientific Python Lectures", "tutorial"),
    ],
    "np-08-multidim-tensors-axes": [
        _res("numpy.einsum Official Reference", "https://numpy.org/doc/stable/reference/generated/numpy.einsum.html", "NumPy Official Docs", "docs"),
        _res("transpose, moveaxis & swapaxes Reference", "https://numpy.org/doc/stable/reference/routines.array-manipulation.html#transpose-like-operations", "NumPy Official Docs", "docs"),
    ],
    "np-09-ml-from-scratch-numpy": [
        _res("NumPy Tutorials — Fitting Models with Linear Algebra", "https://numpy.org/numpy-tutorials/content/mooreslaw-tutorial.html", "NumPy Tutorials (BSD-3)", "tutorial"),
        _res("In-Depth: Linear Regression (PDSH Online)", "https://jakevdp.github.io/PythonDataScienceHandbook/05.06-linear-regression.html", "Python Data Science Handbook", "book"),
    ],
    "np-10-signals-convolution-fft": [
        _res("Discrete Fourier Transform (numpy.fft)", "https://numpy.org/doc/stable/reference/routines.fft.html", "NumPy Official Docs", "docs"),
        _res("numpy.convolve Reference", "https://numpy.org/doc/stable/reference/generated/numpy.convolve.html", "NumPy Official Docs", "docs"),
    ],
    # Track 3: Pandas
    "pd-01-series-dataframe-anatomy": [
        _res("10 Minutes to pandas", "https://pandas.pydata.org/docs/user_guide/10min.html", "Pandas Official Docs", "tutorial"),
        _res("Intro to Data Structures (Series & DataFrame)", "https://pandas.pydata.org/docs/user_guide/dsintro.html", "Pandas Official Docs", "docs"),
    ],
    "pd-02-loc-iloc-filtering": [
        _res("Indexing and Selecting Data (.loc / .iloc)", "https://pandas.pydata.org/docs/user_guide/indexing.html", "Pandas Official Docs", "docs"),
        _res("Pandas Official Data Wrangling Cheat Sheet", "https://pandas.pydata.org/Pandas_Cheat_Sheet.pdf", "Pandas Official Docs", "cheatsheet"),
    ],
    "pd-03-missing-data-cleaning": [
        _res("Working with Missing Data (NaN, NA, fillna)", "https://pandas.pydata.org/docs/user_guide/missing_data.html", "Pandas Official Docs", "docs"),
        _res("Handling Missing Data (PDSH Online)", "https://jakevdp.github.io/PythonDataScienceHandbook/03.04-missing-values.html", "Python Data Science Handbook", "book"),
    ],
    "pd-04-groupby-merging-viz": [
        _res("Group by: Split–Apply–Combine", "https://pandas.pydata.org/docs/user_guide/groupby.html", "Pandas Official Docs", "docs"),
        _res("Aggregation and Grouping (PDSH Online)", "https://jakevdp.github.io/PythonDataScienceHandbook/03.08-aggregation-and-grouping.html", "Python Data Science Handbook", "book"),
    ],
    "pd-05-time-series-rolling": [
        _res("Time Series / Date Functionality & Resampling", "https://pandas.pydata.org/docs/user_guide/timeseries.html", "Pandas Official Docs", "docs"),
        _res("Windowing Operations (rolling, expanding, ewm)", "https://pandas.pydata.org/docs/user_guide/window.html", "Pandas Official Docs", "docs"),
    ],
    "pd-06-memory-dtypes-chunking": [
        _res("Scaling to Large Datasets & Memory Optimization", "https://pandas.pydata.org/docs/user_guide/scale.html", "Pandas Official Docs", "docs"),
        _res("Categorical Data User Guide", "https://pandas.pydata.org/docs/user_guide/categorical.html", "Pandas Official Docs", "docs"),
    ],
    "pd-07-merging-joining-tables": [
        _res("Merge, Join, Concatenate and Compare", "https://pandas.pydata.org/docs/user_guide/merging.html", "Pandas Official Docs", "docs"),
        _res("guipsamora/pandas_exercises — Merge Exercises (BSD-3)", "https://github.com/guipsamora/pandas_exercises", "pandas_exercises", "tutorial"),
    ],
    "pd-08-pivoting-melting-reshaping": [
        _res("Reshaping and Pivot Tables (pivot_table, melt, stack)", "https://pandas.pydata.org/docs/user_guide/reshaping.html", "Pandas Official Docs", "docs"),
        _res("100 Pandas Puzzles (MIT)", "https://github.com/ajcr/100-pandas-puzzles", "ajcr/100-pandas-puzzles", "tutorial"),
    ],
    "pd-09-strings-binning-eda": [
        _res("Working with Text Data (.str Accessor)", "https://pandas.pydata.org/docs/user_guide/text.html", "Pandas Official Docs", "docs"),
        _res("pandas.cut & pandas.qcut Discretization", "https://pandas.pydata.org/docs/reference/api/pandas.cut.html", "Pandas Official Docs", "docs"),
    ],
    # Track 4: Matplotlib
    "mpl-01-oo-artists-lines": [
        _res("Quick Start Guide — Explicit OO vs Implicit Pyplot", "https://matplotlib.org/stable/users/explain/quick_start.html", "Matplotlib Official Docs", "tutorial"),
        _res("Matplotlib Official Cheat Sheets & Handouts (BSD-2)", "https://matplotlib.org/cheatsheets/", "matplotlib/cheatsheets", "cheatsheet"),
    ],
    "mpl-02-bars-histograms": [
        _res("Grouped Bar Chart & bar_label Examples", "https://matplotlib.org/stable/gallery/lines_bars_and_markers/barchart.html", "Matplotlib Official Docs", "docs"),
        _res("Histograms & Density Plots Guide", "https://matplotlib.org/stable/gallery/statistics/hist.html", "Matplotlib Official Docs", "docs"),
    ],
    "mpl-03-scatter-colormaps-images": [
        _res("Choosing Colormaps in Matplotlib", "https://matplotlib.org/stable/users/explain/colors/colormaps.html", "Matplotlib Official Docs", "docs"),
        _res("Annotated Heatmaps with imshow", "https://matplotlib.org/stable/gallery/images_contours_and_fields/image_annotated_heatmap.html", "Matplotlib Official Docs", "tutorial"),
    ],
    "mpl-04-subplots-gridspec-twinx": [
        _res("Arranging Multiple Axes in a Figure (GridSpec & subplot_mosaic)", "https://matplotlib.org/stable/users/explain/axes/arranging_axes.html", "Matplotlib Official Docs", "docs"),
        _res("Constrained Layout Guide", "https://matplotlib.org/stable/users/explain/axes/constrainedlayout_guide.html", "Matplotlib Official Docs", "docs"),
    ],
    "mpl-05-spines-ticks-transforms": [
        _res("Transformations Tutorial (transData, transAxes, blended)", "https://matplotlib.org/stable/users/explain/artists/transforms_tutorial.html", "Matplotlib Official Docs", "tutorial"),
        _res("Tick Locators & Formatters (matplotlib.ticker)", "https://matplotlib.org/stable/api/ticker_api.html", "Matplotlib Official Docs", "docs"),
    ],
    "mpl-06-annotations-storytelling": [
        _res("Annotations & Arrow Callouts Guide", "https://matplotlib.org/stable/users/explain/text/annotations.html", "Matplotlib Official Docs", "docs"),
        _res("Scientific Visualization: Python + Matplotlib (Free Book)", "https://github.com/rougier/scientific-visualization-book", "Nicolas P. Rougier", "book"),
    ],
    "mpl-07-3d-surfaces-contours": [
        _res("mplot3d 3D Surface & Wireframe Toolkit", "https://matplotlib.org/stable/tutorials/toolkits/mplot3d.html", "Matplotlib Official Docs", "tutorial"),
        _res("Contour & Filled Contour (contourf) Examples", "https://matplotlib.org/stable/gallery/images_contours_and_fields/contour_demo.html", "Matplotlib Official Docs", "docs"),
    ],
    "mpl-08-styles-rcparams-dashboard": [
        _res("Customizing Matplotlib with Style Sheets and rcParams", "https://matplotlib.org/stable/users/explain/customizing.html", "Matplotlib Official Docs", "docs"),
        _res("Matplotlib Official Cheat Sheets (BSD-2)", "https://matplotlib.org/cheatsheets/", "matplotlib/cheatsheets", "cheatsheet"),
    ],
    # Track 5: Existing Core ML (1..3)
    "ml-01-sklearn-datasets-splits": [
        _res("Scikit-learn Getting Started (Estimator API)", "https://scikit-learn.org/stable/getting_started.html", "Scikit-learn Official Docs", "tutorial"),
        _res("Common Pitfalls & Recommended Practices", "https://scikit-learn.org/stable/common_pitfalls.html", "Scikit-learn Official Docs", "docs"),
        _res("INRIA MOOC — The Predictive Modeling Pipeline (CC-BY)", "https://inria.github.io/scikit-learn-mooc/", "INRIA scikit-learn MOOC", "tutorial"),
    ],
    "ml-02-binary-classification-metrics": [
        _res("Metrics and Scoring: Classification Metrics", "https://scikit-learn.org/stable/modules/model_evaluation.html#classification-metrics", "Scikit-learn Official Docs", "docs"),
        _res("INRIA MOOC — Evaluating Classification Models (CC-BY)", "https://inria.github.io/scikit-learn-mooc/evaluation/evaluation_module_intro.html", "INRIA scikit-learn MOOC", "tutorial"),
    ],
    "ml-03-pipelines-preprocessing": [
        _res("Pipelines and Composite Estimators (ColumnTransformer)", "https://scikit-learn.org/stable/modules/compose.html", "Scikit-learn Official Docs", "docs"),
        _res("INRIA MOOC — Handling Numerical & Categorical Features (CC-BY)", "https://inria.github.io/scikit-learn-mooc/predictive_modeling_pipeline/predictive_modeling_pipeline_module_intro.html", "INRIA scikit-learn MOOC", "tutorial"),
    ],
}


def main() -> None:
    drill_ids = {d.id for d in load_drills(CURRICULUM_DIR)}
    updated = 0

    for json_path in sorted(CURRICULUM_DIR.glob("*/*.json")):
        if json_path.parent.name in ("numpy-100", "drills") or json_path.name.endswith("drills.json"):
            continue
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        lid = raw["id"]

        if lid in ORDER_MAP:
            raw["order"] = ORDER_MAP[lid]

        if lid in DRILLS_BACKFILL:
            existing = list(raw.get("related_drills") or [])
            for did in DRILLS_BACKFILL[lid]:
                if did not in existing:
                    existing.append(did)
            raw["related_drills"] = existing

        if lid in RESOURCES_MAP and not raw.get("resources"):
            raw["resources"] = RESOURCES_MAP[lid]

        # Validate every lesson's drills & resources
        assert raw.get("resources") and len(raw["resources"]) >= 2, f"{lid} missing >= 2 resources"
        assert raw.get("related_drills") and len(raw["related_drills"]) >= 2, f"{lid} missing >= 2 related_drills"
        for did in raw["related_drills"]:
            assert did in drill_ids, f"Lesson {lid} references unknown drill '{did}'"

        json_path.write_text(json.dumps(raw, indent=2) + "\n", encoding="utf-8")
        updated += 1

    # Re-validate via canonical loader
    lessons = load_all_lessons(CURRICULUM_DIR)
    assert len(lessons) == 65 and updated == 65
    print(f"Enriched & validated all {updated} lessons (every lesson has >=2 resources and >=2 valid related_drills).")


if __name__ == "__main__":
    main()
