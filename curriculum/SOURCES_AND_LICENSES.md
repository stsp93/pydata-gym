# Open-Source Educational Sources & Licenses

**Python for ML** is distributed under the [MIT License](../LICENSE). All curriculum explanations, exercises, starter templates, test suites, cheat sheets, and bundled datasets respect strict MIT-compatible attribution and license boundaries.

## Incorporated / Adapted Open-Source Material

| Project / Source | License | How It Is Used in This App |
| --- | --- | --- |
| [INRIA `scikit-learn-mooc`](https://inria.github.io/scikit-learn-mooc/) (Inria / scikit-learn core team) | **CC-BY 4.0** | Inspired Track 5 (`core-ml`) module structure, bias–variance validation/learning curves, tabular boosting, and permutation importance pitfalls; linked directly in lesson `resources`. |
| [Scikit-learn Official User Guide & *Common Pitfalls*](https://scikit-learn.org/stable/user_guide.html) | **BSD 3-Clause** | Reference patterns for `ColumnTransformer`, `set_output(transform="pandas")`, `TunedThresholdClassifierCV`, `TimeSeriesSplit`, `GroupKFold`, `HistGradientBoosting`, and Practice Gym `sklearn` drills. |
| [NumPy 100 Exercises (`rougier/numpy-100`)](https://github.com/rougier/numpy-100) by Nicolas P. Rougier | **MIT** | Base 100 NumPy Practice Gym exercises (`curriculum/numpy-100/drills.json`), modernized for NumPy 2.x with deterministic unit tests added to 40 exercises. |
| [Official NumPy Tutorials (`numpy/numpy-tutorials`)](https://numpy.org/numpy-tutorials/) & NumPy Docs | **BSD 3-Clause** | Inspired modern `default_rng` Monte Carlo/Bootstrap, 2D `sliding_window_view` image kernels & masked arrays, and pure-NumPy logistic regression lessons. |
| [`ajcr/100-pandas-puzzles`](https://github.com/ajcr/100-pandas-puzzles) by Andy R. | **MIT** | Inspired MultiIndex, reshaping, cleaning, and DataFrame transformation drills in `curriculum/drills/pandas_drills.json`. |
| [`guipsamora/pandas_exercises`](https://github.com/guipsamora/pandas_exercises) by Guilherme Samora | **BSD 3-Clause** | Inspired topical Pandas filtering, grouping, apply, and time-series practice patterns. |
| [Official Pandas User Guide & Cheat Sheet](https://pandas.pydata.org/docs/user_guide/index.html) | **BSD 3-Clause** | Copy-on-Write (CoW), method chaining (`.assign`, `.pipe`), `merge_asof`, and Reference Hub cheat-sheet recipes. |
| [Official Matplotlib Cheat Sheets (`matplotlib/cheatsheets`)](https://github.com/matplotlib/cheatsheets) by Nicolas P. Rougier & Matplotlib team | **BSD 2-Clause** | Inspired Figure/Axes/Transform cheat-sheet cards, distribution/uncertainty lessons, and Matplotlib Practice Gym drills. |
| [Python Official Documentation](https://docs.python.org/3/) | **PSF License** | Authoritative reference for `re`, `collections`, `itertools`, `dataclasses`, `functools`, and `typing.Protocol`. |
| [`satwikkansal/wtfpython`](https://github.com/satwikkansal/wtfpython) by Satwik Kansal | **WTFPL** | Inspired CPython gotcha lessons (late-binding closures, mutable-in-tuple augmented assignment, identity vs equality). |

## External Free Online Books Linked Only (No Prose Copied)

Lessons link externally via `resources` to freely readable online chapters without copying non-commercial text:
- Jake VanderPlas, [*Python Data Science Handbook*](https://jakevdp.github.io/PythonDataScienceHandbook/) (code MIT; text CC-BY-NC-ND — linked externally only).
- Nicolas P. Rougier, [*From Python to NumPy*](https://www.labri.fr/perso/nrougier/from-python-to-numpy/) and [*Scientific Visualization: Python + Matplotlib*](https://github.com/rougier/scientific-visualization-book) (code BSD; text CC-BY-NC-SA — linked externally only).

## Bundled Datasets (`datasets/`)

See [datasets/README.md](../datasets/README.md) for per-file provenance, row counts, and citations (`Palmer Penguins` CC0, `UCI Wisconsin Breast Cancer` BSD-3, `Box & Jenkins Flights` Public Domain, `1990 US Census California Housing` Public Domain/BSD-3, `UCI Wine` BSD-3, `Efron et al. Diabetes` BSD-3, `StatLib/UCI Auto MPG` Public Domain, and synthetic `retail_events.csv` MIT).
