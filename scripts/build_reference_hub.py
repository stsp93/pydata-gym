"""Generate curriculum/reference_hub.json (30 cheat sheets, 5 decision tables, 8 dataset specs)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.config import CURRICULUM_DIR, DATASETS_DIR  # noqa: E402
from backend.app.curriculum import load_all_lessons  # noqa: E402
from backend.app.reference import build_reference_hub  # noqa: E402

OUT_PATH = CURRICULUM_DIR / "reference_hub.json"


CHEATSHEETS: list[dict] = [
    # --- PYTHON (6) ---
    {
        "id": "ref-py-mutability-binding",
        "category": "python",
        "title": "Object References, None Identity & Truthiness Traps",
        "subtitle": "Avoid silent aliasing and falsy-zero bugs in data pipelines",
        "symptom_tags": ["mutability", "None", "is vs ==", "truthiness", "0.0", "deepcopy"],
        "summary_md": "Assignment binds a name to a heap `PyObject` rather than copying memory. Always test `x is None` (never `if not x:` when `0.0` is valid), and use `copy.deepcopy()` when cloning nested dicts/lists.",
        "snippet": (
            "import copy\n\n"
            "# Safe missing check (preserves 0 and 0.0!)\n"
            "clean = [float(v) for v in [0.0, None, -2.5] if v is not None]\n\n"
            "# Deep-copy nested experiment configs without aliasing\n"
            "base = {'layers': [32, 64], 'lr': 1e-3}\n"
            "exp = copy.deepcopy(base)\n"
            "exp['layers'].append(128)  # base['layers'] stays [32, 64]"
        ),
        "related_lessons": ["py0-01-syntax-object-model", "py0-02-collections-mutability", "py0-14-cpython-gotchas-typing-protocols"],
        "doc_url": "https://docs.python.org/3/reference/datamodel.html",
        "doc_label": "Python Data Model",
    },
    {
        "id": "ref-py-closures-defaults",
        "category": "python",
        "title": "Mutable Default Arguments & Late-Binding Loop Closures",
        "subtitle": "Two classic CPython function traps and their canonical fixes",
        "symptom_tags": ["default arg", "closure", "lambda", "late binding", "wtfpython"],
        "summary_md": "Default argument values are evaluated **once** at `def` time—never use `target=[]`. Inside loops, lambdas capture the loop variable by reference; bind eagerly with `f=f` or `functools.partial`.",
        "snippet": (
            "def append_item(item, target=None):\n"
            "    if target is None:\n"
            "        target = []\n"
            "    target.append(item)\n"
            "    return target\n\n"
            "# Early binding inside a comprehension\n"
            "multipliers = [lambda x, factor=f: x * factor for f in (1, 10, 100)]\n"
            "[fn(2) for fn in multipliers]  # [2, 20, 200]"
        ),
        "related_lessons": ["py0-03-functions-closures", "py0-14-cpython-gotchas-typing-protocols"],
        "doc_url": "https://docs.python.org/3/faq/programming.html#why-do-lambdas-defined-in-a-loop-with-different-values-all-return-the-same-result",
        "doc_label": "Python Programming FAQ",
    },
    {
        "id": "ref-py-collections-itertools",
        "category": "python",
        "title": "C-Accelerated Pipelines: Counter, deque & itertools",
        "subtitle": "O(1) sliding windows, frequency counts, and lazy streaming",
        "symptom_tags": ["Counter", "deque", "defaultdict", "itertools", "pairwise", "groupby"],
        "summary_md": "Replace $O(n)$ `list.pop(0)` with `deque(maxlen=w)`, count tokens in C with `Counter`, and remember `itertools.groupby` only groups **consecutive** identical keys.",
        "snippet": (
            "from collections import Counter, deque\n"
            "from itertools import pairwise, islice\n\n"
            "window = deque(maxlen=3)           # auto-evicts oldest in O(1)\n"
            "bigrams = Counter(pairwise(['ml', 'is', 'fast', 'ml', 'is']))\n"
            "top = bigrams.most_common(1)       # [(('ml', 'is'), 2)]\n"
            "first_5 = list(islice(range(10**9), 5))"
        ),
        "related_lessons": ["py0-05-iterators-generators", "py0-13-collections-itertools-algorithms"],
        "doc_url": "https://docs.python.org/3/library/itertools.html",
        "doc_label": "Python itertools Docs",
    },
    {
        "id": "ref-py-regex-named-groups",
        "category": "python",
        "title": "Compiled Regex Patterns & Named Capture Groups",
        "subtitle": "Structured parsing from messy logs and currency strings",
        "symptom_tags": ["regex", "re", "groupdict", "raw string", "non-greedy", "parsing"],
        "summary_md": "Always use raw strings `r\"...\"`, prefer `search()`/`fullmatch()` over `match()`, use non-greedy `.*?` inside delimiters, and convert named groups `(?P<name>...)` straight into dicts via `.groupdict()`.",
        "snippet": (
            "import re\n\n"
            "PAT = re.compile(r\"^\\[(?P<lvl>[A-Z]+)\\]\\s+loss=(?P<loss>\\d+\\.\\d+)$\")\n"
            "m = PAT.fullmatch(\"[INFO] loss=0.184\")\n"
            "record = m.groupdict() if m else None  # {'lvl': 'INFO', 'loss': '0.184'}"
        ),
        "related_lessons": ["py0-09-strings-formatting-text", "py0-12-regex-dirty-text-parsing"],
        "doc_url": "https://docs.python.org/3/howto/regex.html",
        "doc_label": "Python Regex HOWTO",
    },
    {
        "id": "ref-py-dataclasses-protocols",
        "category": "python",
        "title": "Dataclasses, Dunder Protocols & Structural Typing",
        "subtitle": "Clean value objects and duck-typed ML interfaces",
        "symptom_tags": ["dataclass", "slots", "Protocol", "dunder", "__getitem__", "typing"],
        "summary_md": "Use `@dataclass(frozen=True, slots=True)` for immutable config objects, `field(default_factory=list)` for mutable defaults, and `@runtime_checkable class MyProto(Protocol)` for Go/TS-style structural contracts.",
        "snippet": (
            "from dataclasses import dataclass, field\n"
            "from typing import Protocol, runtime_checkable\n\n"
            "@dataclass(frozen=True, slots=True)\n"
            "class TrainConfig:\n"
            "    lr: float = 1e-3\n"
            "    tags: list[str] = field(default_factory=list)\n\n"
            "@runtime_checkable\n"
            "class Predictor(Protocol):\n"
            "    def predict(self, X): ..."
        ),
        "related_lessons": ["py0-06-oop-dataclasses-dunders", "py0-14-cpython-gotchas-typing-protocols"],
        "doc_url": "https://docs.python.org/3/library/dataclasses.html",
        "doc_label": "Python dataclasses Docs",
    },
    {
        "id": "ref-py-decorators-context",
        "category": "python",
        "title": "Decorators (@wraps), Context Managers & EAFP I/O",
        "subtitle": "Composable wrappers and leak-free resource scopes",
        "symptom_tags": ["decorator", "wraps", "lru_cache", "contextmanager", "with", "EAFP"],
        "summary_md": "Always annotate decorator wrappers with `@functools.wraps(fn)` to preserve `__name__` and `__doc__`. Use `contextlib.contextmanager` for lightweight setup/teardown blocks.",
        "snippet": (
            "from functools import wraps, lru_cache\n"
            "from contextlib import contextmanager\n"
            "import time\n\n"
            "def timed(fn):\n"
            "    @wraps(fn)\n"
            "    def wrapper(*args, **kwargs):\n"
            "        t0 = time.perf_counter()\n"
            "        res = fn(*args, **kwargs)\n"
            "        return res, time.perf_counter() - t0\n"
            "    return wrapper"
        ),
        "related_lessons": ["py0-07-exceptions-context-io", "py0-11-decorators-functools"],
        "doc_url": "https://docs.python.org/3/library/functools.html",
        "doc_label": "Python functools Docs",
    },
    # --- NUMPY (6) ---
    {
        "id": "ref-np-views-vs-copies",
        "category": "numpy",
        "title": "Views vs. Copies, Strides & Memory Ownership",
        "subtitle": "Predict when indexing shares memory vs allocates a new buffer",
        "symptom_tags": ["view", "copy", "strides", "base", "fancy indexing", "boolean mask"],
        "summary_md": "**Basic slicing** (`a[1:4, ::2]`) returns a zero-copy **view** (`v.base is a`). **Boolean masks** (`a[a > 0]`) and **fancy integer indexing** (`a[[0, 2]]`) ALWAYS allocate a **copy**.",
        "snippet": (
            "import numpy as np\n\n"
            "a = np.arange(12).reshape(3, 4)\n"
            "view = a[:, 1:3]            # shares memory: view.base is a -> True\n"
            "copy = a[a % 2 == 0]        # boolean mask -> new contiguous buffer\n"
            "np.shares_memory(a, view)   # True\n"
            "np.shares_memory(a, copy)   # False"
        ),
        "related_lessons": ["np-01-arrays-dtypes-strides", "np-02-indexing-slicing-masks"],
        "doc_url": "https://numpy.org/doc/stable/user/basics.copies.html",
        "doc_label": "NumPy Copies & Views",
    },
    {
        "id": "ref-np-broadcasting-keepdims",
        "category": "numpy",
        "title": "Broadcasting Rules & keepdims=True Reductions",
        "subtitle": "Align shapes from the trailing axis without copying rows/columns",
        "symptom_tags": ["broadcasting", "keepdims", "newaxis", "shape mismatch", "standardize"],
        "summary_md": "NumPy aligns shapes from **right to left**: dimensions are compatible when equal or one is `1`. Pass `keepdims=True` to `.mean()` / `.std()` / `.sum()` so the reduced axis stays `1` and broadcasts cleanly.",
        "snippet": (
            "import numpy as np\n\n"
            "X = np.array([[1., 10.], [3., 20.], [5., 30.]])  # (3, 2)\n"
            "mu = X.mean(axis=0, keepdims=True)                # (1, 2)\n"
            "sd = X.std(axis=0, keepdims=True)                 # (1, 2)\n"
            "Z = (X - mu) / sd                                 # row/col safe\n"
            "# Pairwise differences via None / np.newaxis:\n"
            "diff = X[:, None, :] - X[None, :, :]              # (3, 3, 2)"
        ),
        "related_lessons": ["np-03-broadcasting-rules", "np-04-reshaping-stacking"],
        "doc_url": "https://numpy.org/doc/stable/user/basics.broadcasting.html",
        "doc_label": "NumPy Broadcasting Docs",
    },
    {
        "id": "ref-np-linalg-svd-einsum",
        "category": "numpy",
        "title": "Linear Algebra (@, solve, SVD) & Einstein Summation (einsum)",
        "subtitle": "Never invert matrices directly; express tensor contractions cleanly",
        "symptom_tags": ["matmul", "solve", "SVD", "PCA", "einsum", "transpose"],
        "summary_md": "Prefer `np.linalg.solve(A, b)` over `np.linalg.inv(A) @ b` (faster & numerically stable). Use `np.einsum` for batched matrix products, traces, and pairwise inner products.",
        "snippet": (
            "import numpy as np\n\n"
            "# Stable linear solve & Ridge normal equation\n"
            "w = np.linalg.solve(X.T @ X + 1e-2 * np.eye(X.shape[1]), X.T @ y)\n\n"
            "# Centered SVD (numerically superior to eig(X.T @ X))\n"
            "U, S, Vt = np.linalg.svd(X - X.mean(axis=0), full_matrices=False)\n\n"
            "# Batched matmul (B, N, K) @ (B, K, M) -> (B, N, M)\n"
            "out = np.einsum('bnk,bkm->bnm', A, B)"
        ),
        "related_lessons": ["np-06-linear-algebra-pca", "np-08-multidim-tensors-axes"],
        "doc_url": "https://numpy.org/doc/stable/reference/routines.linalg.html",
        "doc_label": "NumPy Linear Algebra",
    },
    {
        "id": "ref-np-default-rng-bootstrap",
        "category": "numpy",
        "title": "Modern RNG (default_rng) & Vectorized Bootstrap",
        "subtitle": "Thread-safe PCG64 sampling without global seed pollution",
        "symptom_tags": ["random", "default_rng", "seed", "bootstrap", "permutation", "Monte Carlo"],
        "summary_md": "Replace legacy `np.random.seed()` with explicit `rng = np.random.default_rng(42)`. Resample in 2D `(n_boot, n)` and reduce along `axis=1` to compute confidence intervals in milliseconds.",
        "snippet": (
            "import numpy as np\n\n"
            "rng = np.random.default_rng(42)\n"
            "samples = rng.choice(data, size=(2000, len(data)), replace=True)\n"
            "lo, hi = np.percentile(samples.mean(axis=1), [2.5, 97.5])"
        ),
        "related_lessons": ["np-11-modern-rng-monte-carlo-bootstrap", "np-07-statistics-nan-outliers"],
        "doc_url": "https://numpy.org/doc/stable/reference/random/generator.html",
        "doc_label": "NumPy Random Generator",
    },
    {
        "id": "ref-np-sliding-windows-ma",
        "category": "numpy",
        "title": "Zero-Copy Sliding Windows & Masked Arrays",
        "subtitle": "2D image/signal kernels and missing-pixel reductions",
        "symptom_tags": ["sliding_window_view", "convolution", "kernel", "masked array", "np.ma"],
        "summary_md": "`sliding_window_view(img, kernel.shape)` creates a 4D strided view with zero data copy. Wrap sentinel pixels (`-999`) with `np.ma.masked_equal` so stats ignore corrupt sensors.",
        "snippet": (
            "import numpy as np\n"
            "from numpy.lib.stride_tricks import sliding_window_view\n\n"
            "windows = sliding_window_view(img, kernel.shape)\n"
            "conv = np.einsum('ijkl,kl->ij', windows, kernel[::-1, ::-1])\n"
            "clean = np.ma.masked_equal(sensor_frame, -999.0).filled(0.0)"
        ),
        "related_lessons": ["np-12-2d-kernels-image-patches", "np-10-signals-convolution-fft"],
        "doc_url": "https://numpy.org/doc/stable/reference/generated/numpy.lib.stride_tricks.sliding_window_view.html",
        "doc_label": "sliding_window_view Docs",
    },
    {
        "id": "ref-np-stable-softmax-sigmoid",
        "category": "numpy",
        "title": "Numerically Stable Sigmoid & Log-Sum-Exp Softmax",
        "subtitle": "Prevent float64 overflow/NaN on large logits (±1000)",
        "symptom_tags": ["overflow", "NaN", "sigmoid", "softmax", "log-sum-exp", "cross-entropy"],
        "summary_md": "Shift logits by their row max (`z - z.max(axis=-1, keepdims=True)`) before `np.exp` in softmax, and branch `z >= 0` vs `z < 0` in sigmoid so `np.exp` never sees a large positive exponent.",
        "snippet": (
            "import numpy as np\n\n"
            "def stable_softmax(logits):\n"
            "    shifted = logits - np.max(logits, axis=-1, keepdims=True)\n"
            "    exps = np.exp(shifted)\n"
            "    return exps / np.sum(exps, axis=-1, keepdims=True)"
        ),
        "related_lessons": ["np-13-logistic-regression-softmax-scratch", "np-09-ml-from-scratch-numpy"],
        "doc_url": "https://numpy.org/numpy-tutorials/",
        "doc_label": "Official NumPy Tutorials",
    },
    # --- PANDAS (6) ---
    {
        "id": "ref-pd-cow-assign-pipe",
        "category": "pandas",
        "title": "Copy-on-Write (CoW), .assign() & .pipe() Method Chaining",
        "subtitle": "Eliminate SettingWithCopyWarning across Pandas 2.x & 3.x",
        "symptom_tags": ["SettingWithCopyWarning", "Copy-on-Write", "assign", "pipe", "method chaining"],
        "summary_md": "Never mutate via chained indexing `df[mask]['col'] = x` (silently fails under CoW!). Use single-step `df.loc[mask, 'col'] = x` or immutable `.assign()` + `.pipe()` chains.",
        "snippet": (
            "clean = (\n"
            "    raw.drop_duplicates(subset=['order_id'])\n"
            "       .dropna(subset=['amount'])\n"
            "       .assign(\n"
            "           net=lambda d: d['amount'] * (1 - d['discount_pct'].fillna(0) / 100),\n"
            "           unit_price=lambda d: d['net'] / d['units'],\n"
            "       )\n"
            "       .reset_index(drop=True)\n"
            ")"
        ),
        "related_lessons": ["pd-10-method-chaining-assign-cow", "pd-02-loc-iloc-filtering"],
        "doc_url": "https://pandas.pydata.org/docs/user_guide/copy_on_write.html",
        "doc_label": "Pandas CoW Guide",
    },
    {
        "id": "ref-pd-loc-iloc-filtering",
        "category": "pandas",
        "title": ".loc vs .iloc & Compound Boolean Masks",
        "subtitle": "Label-inclusive slicing vs integer-exclusive slicing",
        "symptom_tags": ["loc", "iloc", "slice", "filtering", "isin", "between", "query"],
        "summary_md": "`.loc[a:b]` uses **labels** and is **inclusive** of `b`; `.iloc[0:5]` uses integer positions and is **exclusive** of `5`. Always wrap compound mask conditions in parentheses with `&`, `|`, `~`.",
        "snippet": (
            "mask = (\n"
            "    df['species'].isin(['Adelie', 'Gentoo'])\n"
            "    & df['body_mass_g'].between(3500, 5500)\n"
            "    & df['sex'].notna()\n"
            ")\n"
            "subset = df.loc[mask, ['species', 'island', 'body_mass_g']]"
        ),
        "related_lessons": ["pd-01-series-dataframe-anatomy", "pd-02-loc-iloc-filtering"],
        "doc_url": "https://pandas.pydata.org/docs/user_guide/indexing.html",
        "doc_label": "Pandas Indexing Guide",
    },
    {
        "id": "ref-pd-groupby-transform-agg",
        "category": "pandas",
        "title": "GroupBy Named Aggregations vs. Group-Aligned .transform()",
        "subtitle": "Collapse rows with .agg(); preserve row shape with .transform()",
        "symptom_tags": ["groupby", "agg", "transform", "imputation", "z-score", "filter"],
        "summary_md": "Use `.agg(out_col=('in_col', 'func'))` to produce a flat summary table. Use `.transform('median')` when imputing missing values or computing group-wise shares/z-scores aligned to every original row.",
        "snippet": (
            "# 1. Summary table (one row per group)\n"
            "summary = df.groupby('species').agg(\n"
            "    n=('body_mass_g', 'count'),\n"
            "    med_mass=('body_mass_g', 'median'),\n"
            ")\n\n"
            "# 2. Group-aware NaN imputation (same length as df)\n"
            "grp_med = df.groupby('species')['body_mass_g'].transform('median')\n"
            "df = df.assign(body_mass_g=df['body_mass_g'].fillna(grp_med))"
        ),
        "related_lessons": ["pd-03-missing-data-cleaning", "pd-04-groupby-merging-viz"],
        "doc_url": "https://pandas.pydata.org/docs/user_guide/groupby.html",
        "doc_label": "Pandas GroupBy Guide",
    },
    {
        "id": "ref-pd-merge-asof-timeseries",
        "category": "pandas",
        "title": "Point-in-Time Joins (merge_asof), Resampling & Rolling/EWM",
        "subtitle": "Leak-free temporal alignment across asynchronous event streams",
        "symptom_tags": ["merge_asof", "resample", "rolling", "ewm", "shift", "time series", "look-ahead"],
        "summary_md": "Sort both tables ascending by timestamp before `pd.merge_asof`, and pass `direction='backward'` to guarantee zero future look-ahead leakage. Use `'ME'` (month-end) and `'h'` for Pandas 2.2/3.x frequency compatibility.",
        "snippet": (
            "joined = pd.merge_asof(\n"
            "    trades.sort_values('time'),\n"
            "    quotes.sort_values('time'),\n"
            "    on='time', by='ticker',\n"
            "    direction='backward',\n"
            "    tolerance=pd.Timedelta('5min'),\n"
            ")\n"
            "ema = s.ewm(span=7, adjust=False).mean()"
        ),
        "related_lessons": ["pd-05-time-series-rolling", "pd-12-merge-asof-event-windows"],
        "doc_url": "https://pandas.pydata.org/docs/reference/api/pandas.merge_asof.html",
        "doc_label": "pd.merge_asof Reference",
    },
    {
        "id": "ref-pd-multiindex-reshape",
        "category": "pandas",
        "title": "MultiIndex (.xs, IndexSlice), pivot_table & melt",
        "subtitle": "Move effortlessly between hierarchical, wide, and tidy long formats",
        "symptom_tags": ["MultiIndex", "xs", "unstack", "stack", "pivot_table", "melt"],
        "summary_md": "Always `.sort_index()` a MultiIndex before range slicing. Use `.xs(key, level=...)` to extract any inner level cleanly, `.unstack()` to pivot an index level to columns, and `pd.melt()` for wide → long.",
        "snippet": (
            "mi = df.groupby(['region', 'category'])['net_amount'].sum().sort_index()\n"
            "compute_by_region = mi.xs('Compute', level='category')\n"
            "wide = mi.unstack(level='category', fill_value=0.0)\n"
            "long = wide.reset_index().melt(id_vars='region', var_name='category', value_name='rev')"
        ),
        "related_lessons": ["pd-08-pivoting-melting-reshaping", "pd-11-multiindex-hierarchical-analytics"],
        "doc_url": "https://pandas.pydata.org/docs/user_guide/reshaping.html",
        "doc_label": "Pandas Reshaping Guide",
    },
    {
        "id": "ref-pd-merge-validate-memory",
        "category": "pandas",
        "title": "Join Cardinality Guards (validate=) & Memory Optimization",
        "subtitle": "Catch silent row-explosion joins and cut DataFrame RAM by 5–10x",
        "symptom_tags": ["merge", "validate", "many_to_one", "category", "downcast", "chunksize"],
        "summary_md": "Always pass `validate='many_to_one'` (or `'one_to_one'`) to `pd.merge()` so unexpected duplicate lookup keys crash loudly instead of silently multiplying rows. Convert low-cardinality strings to `'category'`.",
        "snippet": (
            "enriched = pd.merge(\n"
            "    orders, customers, on='customer_id',\n"
            "    how='left', validate='many_to_one'\n"
            ")\n"
            "df['region'] = df['region'].astype('category')\n"
            "df['units'] = pd.to_numeric(df['units'], downcast='integer')"
        ),
        "related_lessons": ["pd-06-memory-dtypes-chunking", "pd-07-merging-joining-tables"],
        "doc_url": "https://pandas.pydata.org/docs/user_guide/merging.html",
        "doc_label": "Pandas Merge & Join Guide",
    },
    # --- MATPLOTLIB (6) ---
    {
        "id": "ref-mpl-oo-anatomy",
        "category": "matplotlib",
        "title": "Explicit Object-Oriented API (Figure, Axes, Artist)",
        "subtitle": "Prefer fig, ax = plt.subplots() over implicit plt.plot() state",
        "symptom_tags": ["OO API", "Figure", "Axes", "zorder", "despine", "constrained_layout"],
        "summary_md": "Always create explicit `fig, ax = plt.subplots(..., layout='constrained')`. Control layering explicitly with `zorder=` (bands at `1`, guidelines at `2`, primary curve at `3`), and hide `top`/`right` spines for clean typography.",
        "snippet": (
            "fig, ax = plt.subplots(figsize=(6.4, 3.6), layout='constrained')\n"
            "ax.fill_between(x, y - err, y + err, alpha=0.22, zorder=1)\n"
            "ax.axhline(0, linestyle='--', color='#64748b', zorder=2)\n"
            "ax.plot(x, y, linewidth=2.2, zorder=3, label='Signal')\n"
            "ax.spines[['top', 'right']].set_visible(False)\n"
            "ax.legend(frameon=False)"
        ),
        "related_lessons": ["mpl-01-oo-artists-lines", "mpl-05-spines-ticks-transforms"],
        "doc_url": "https://matplotlib.org/cheatsheets/",
        "doc_label": "Matplotlib Official Cheat Sheets",
    },
    {
        "id": "ref-mpl-mosaic-gridspec",
        "category": "matplotlib",
        "title": "Multi-Panel Dashboards: subplot_mosaic, GridSpec & twinx()",
        "subtitle": "Asymmetric publication grids without overlapping labels",
        "symptom_tags": ["subplot_mosaic", "GridSpec", "twinx", "width_ratios", "sharex", "legend"],
        "summary_md": "`plt.subplot_mosaic` builds complex multi-span grids using readable ASCII/list blueprints. When using `ax2 = ax1.twinx()`, merge handles & labels from both axes into one combined legend.",
        "snippet": (
            "fig, axes = plt.subplot_mosaic(\n"
            "    [['main', 'main'], ['left', 'right']],\n"
            "    figsize=(8, 5), layout='constrained'\n"
            ")\n"
            "# Unified legend for twinx():\n"
            "h1, l1 = ax1.get_legend_handles_labels()\n"
            "h2, l2 = ax2.get_legend_handles_labels()\n"
            "ax1.legend(h1 + h2, l1 + l2, frameon=False)"
        ),
        "related_lessons": ["mpl-04-subplots-gridspec-twinx", "mpl-08-styles-rcparams-dashboard"],
        "doc_url": "https://matplotlib.org/stable/users/explain/axes/mosaic.html",
        "doc_label": "Matplotlib subplot_mosaic Guide",
    },
    {
        "id": "ref-mpl-transforms-ticks",
        "category": "matplotlib",
        "title": "Coordinate Transforms (transData vs transAxes) & Tick Formatters",
        "subtitle": "Pin corner badges & format percentages/currencies cleanly",
        "symptom_tags": ["transAxes", "transData", "PercentFormatter", "StrMethodFormatter", "dates"],
        "summary_md": "Use `transform=ax.transAxes` to anchor text in `(0..1, 0..1)` box coordinates regardless of data range. Format axes cleanly with `matplotlib.ticker.PercentFormatter` or `StrMethodFormatter`.",
        "snippet": (
            "import matplotlib.ticker as mticker\n\n"
            "ax.yaxis.set_major_formatter(mticker.PercentFormatter(xmax=1.0, decimals=0))\n"
            "ax.text(0.03, 0.94, 'R² = 0.91', transform=ax.transAxes,\n"
            "        va='top', bbox={'boxstyle': 'round', 'facecolor': '#e0f2fe'})"
        ),
        "related_lessons": ["mpl-05-spines-ticks-transforms", "mpl-06-annotations-storytelling"],
        "doc_url": "https://matplotlib.org/stable/users/explain/artists/transforms_tutorial.html",
        "doc_label": "Matplotlib Transforms Tutorial",
    },
    {
        "id": "ref-mpl-distributions-uncertainty",
        "category": "matplotlib",
        "title": "Distribution & Uncertainty Plots (Boxplot, Violin, ECDF, Errorbar)",
        "subtitle": "Expose bimodality, skew, and sampling error instead of bare bar means",
        "symptom_tags": ["boxplot", "violinplot", "ECDF", "errorbar", "residuals", "distribution"],
        "summary_md": "Plot an **ECDF** (`ax.step(np.sort(x), np.arange(1, n+1)/n, where='post')`) for bin-free quantile comparison. Pair `ax.boxplot` / `ax.violinplot` with explicit `set_xticks` + `set_xticklabels` for full Matplotlib 3.8–3.11 compatibility.",
        "snippet": (
            "xs = np.sort(values)\n"
            "ax.step(xs, np.arange(1, len(xs) + 1) / len(xs), where='post')\n"
            "ax.axhline(0.5, linestyle='--', color='gray')  # exact median\n"
            "ax.errorbar(x, means, yerr=stds, fmt='o-', capsize=4)"
        ),
        "related_lessons": ["mpl-09-distributions-box-violin-ecdf", "mpl-10-uncertainty-errorbars-residuals"],
        "doc_url": "https://matplotlib.org/stable/gallery/statistics/index.html",
        "doc_label": "Matplotlib Statistics Gallery",
    },
    {
        "id": "ref-mpl-colormaps-heatmaps",
        "category": "matplotlib",
        "title": "Perceptual Colormaps, Diverging Heatmaps & Colorbars",
        "subtitle": "Choose sequential vs diverging palettes with symmetric clims",
        "symptom_tags": ["colormap", "viridis", "coolwarm", "imshow", "colorbar", "vmin", "vmax"],
        "summary_md": "Use perceptually uniform **sequential** maps (`viridis`, `cividis`, `magma`) for ordered magnitudes, and **diverging** maps (`coolwarm`, `RdBu`) centered at zero (`vmin=-1, vmax=1`) for signed correlations/residuals—never `jet`!",
        "snippet": (
            "im = ax.imshow(corr_matrix, cmap='coolwarm', vmin=-1.0, vmax=1.0)\n"
            "fig.colorbar(im, ax=ax, shrink=0.85, label='Pearson r')"
        ),
        "related_lessons": ["mpl-03-scatter-colormaps-images", "mpl-07-3d-surfaces-contours"],
        "doc_url": "https://matplotlib.org/stable/users/explain/colors/colormaps.html",
        "doc_label": "Choosing Colormaps in Matplotlib",
    },
    {
        "id": "ref-mpl-scoped-styles-diagnostics",
        "category": "matplotlib",
        "title": "Scoped Styles (rc_context) & 2D Decision Boundaries",
        "subtitle": "Theme figures cleanly without mutating global rcParams",
        "symptom_tags": ["rc_context", "rcParams", "contourf", "decision boundary", "calibration"],
        "summary_md": "Wrap custom styles in `with plt.rc_context({...}):` so you never pollute downstream charts. Render classifier probability fields with `np.meshgrid` + `ax.contourf` + `ax.contour(..., levels=[0.5])`.",
        "snippet": (
            "with plt.rc_context({'axes.spines.top': False, 'axes.spines.right': False}):\n"
            "    fig, ax = plt.subplots(figsize=(6, 4))\n"
            "    ax.contourf(xx, yy, Z, levels=20, cmap='RdBu', alpha=0.55)\n"
            "    ax.contour(xx, yy, Z, levels=[0.5], colors='black')"
        ),
        "related_lessons": ["mpl-08-styles-rcparams-dashboard", "mpl-11-ml-visual-diagnostics"],
        "doc_url": "https://matplotlib.org/stable/users/explain/customizing.html",
        "doc_label": "Matplotlib Style & rcParams",
    },
    # --- SCIKIT-LEARN (6) ---
    {
        "id": "ref-sk-leak-free-pipeline",
        "category": "sklearn",
        "title": "Production ColumnTransformer + Pipeline (with Pandas Output)",
        "subtitle": "Zero data leakage & named DataFrame columns end-to-end",
        "symptom_tags": ["ColumnTransformer", "Pipeline", "data leakage", "set_output", "OneHotEncoder", "SimpleImputer"],
        "summary_md": "Encapsulate EVERY imputer, scaler, and encoder inside a `ColumnTransformer` + `Pipeline`. Use `make_column_selector(dtype_include/exclude=np.number)` and `OneHotEncoder(handle_unknown='ignore', sparse_output=False)` with `.set_output(transform='pandas')`.",
        "snippet": (
            "import numpy as np\n"
            "from sklearn.compose import ColumnTransformer, make_column_selector\n"
            "from sklearn.impute import SimpleImputer\n"
            "from sklearn.pipeline import Pipeline\n"
            "from sklearn.preprocessing import OneHotEncoder, StandardScaler\n\n"
            "prep = ColumnTransformer([\n"
            "    ('num', Pipeline([('imp', SimpleImputer(strategy='median')), ('s', StandardScaler())]),\n"
            "            make_column_selector(dtype_include=np.number)),\n"
            "    ('cat', Pipeline([('imp', SimpleImputer(strategy='most_frequent')),\n"
            "                      ('ohe', OneHotEncoder(handle_unknown='ignore', sparse_output=False))]),\n"
            "            make_column_selector(dtype_exclude=np.number)),\n"
            "]).set_output(transform='pandas')"
        ),
        "related_lessons": ["ml-03-pipelines-preprocessing", "ml-04-pandas-output-feature-names"],
        "doc_url": "https://scikit-learn.org/stable/common_pitfalls.html",
        "doc_label": "Scikit-learn Common Pitfalls",
    },
    {
        "id": "ref-sk-regularization-targets",
        "category": "sklearn",
        "title": "Scaled Ridge/Lasso/ElasticNet & TransformedTargetRegressor",
        "subtitle": "Properly regularized regression and log-target inverse transforms",
        "symptom_tags": ["Ridge", "Lasso", "ElasticNet", "PolynomialFeatures", "TransformedTargetRegressor", "RMSE"],
        "summary_md": "Always scale features before `Ridge`/`Lasso` so penalty $\\alpha$ acts uniformly across units. Wrap skewed positive targets in `TransformedTargetRegressor(func=np.log1p, inverse_func=np.expm1)` so metrics evaluate in raw target units.",
        "snippet": (
            "from sklearn.compose import TransformedTargetRegressor\n"
            "from sklearn.linear_model import RidgeCV\n"
            "from sklearn.pipeline import make_pipeline\n"
            "from sklearn.preprocessing import StandardScaler\n\n"
            "reg = TransformedTargetRegressor(\n"
            "    regressor=make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 3, 30))),\n"
            "    func=np.log1p, inverse_func=np.expm1,\n"
            ")"
        ),
        "related_lessons": ["ml-05-linear-polynomial-regression-metrics", "ml-06-ridge-lasso-elasticnet"],
        "doc_url": "https://scikit-learn.org/stable/modules/linear_model.html",
        "doc_label": "Scikit-learn Linear Models",
    },
    {
        "id": "ref-sk-thresholds-imbalanced",
        "category": "sklearn",
        "title": "Imbalanced Classification: PR-AUC & TunedThresholdClassifierCV",
        "subtitle": "Separate probability estimation from the business decision cutoff",
        "symptom_tags": ["imbalanced", "threshold", "TunedThresholdClassifierCV", "PR-AUC", "F1", "class_weight"],
        "summary_md": "Never trust accuracy (or default `0.5` cutoff) on rare-event tasks. Measure `average_precision_score` (PR-AUC) and optimize the decision threshold inside CV via `TunedThresholdClassifierCV(estimator, scoring='f1', cv=5)`.",
        "snippet": (
            "from sklearn.model_selection import TunedThresholdClassifierCV\n"
            "from sklearn.metrics import average_precision_score\n\n"
            "tuned = TunedThresholdClassifierCV(\n"
            "    estimator=pipe, scoring='f1', cv=5, random_state=42\n"
            ").fit(X_train, y_train)\n"
            "print('Optimal cutoff:', tuned.best_threshold_)\n"
            "pr_auc = average_precision_score(y_test, tuned.predict_proba(X_test)[:, 1])"
        ),
        "related_lessons": ["ml-02-binary-classification-metrics", "ml-07-imbalanced-thresholds-calibration"],
        "doc_url": "https://scikit-learn.org/stable/modules/classification_threshold.html",
        "doc_label": "Scikit-learn Threshold Tuning",
    },
    {
        "id": "ref-sk-cv-tuning-nested",
        "category": "sklearn",
        "title": "Non-i.i.d. CV Splitters, GridSearchCV & Nested CV",
        "subtitle": "Prevent entity leakage, look-ahead bias, and hyperparameter overfitting",
        "symptom_tags": ["GroupKFold", "TimeSeriesSplit", "GridSearchCV", "RandomizedSearchCV", "nested CV", "leakage"],
        "summary_md": "Use `GroupKFold` whenever entities repeat across rows, and `TimeSeriesSplit` on chronological data. Wrap `GridSearchCV` inside an outer `cross_val_score` (Nested CV) for unbiased generalization estimates.",
        "snippet": (
            "from sklearn.model_selection import GridSearchCV, GroupKFold, cross_val_score\n\n"
            "grid = GridSearchCV(pipe, {'clf__C': [0.1, 1.0, 10.0]}, cv=4)\n"
            "# Unbiased nested CV with entity isolation:\n"
            "outer_scores = cross_val_score(\n"
            "    grid, X, y, cv=GroupKFold(n_splits=5), groups=customer_ids\n"
            ")"
        ),
        "related_lessons": ["ml-08-validation-learning-curves", "ml-09-cv-leakage-timeseries-groups", "ml-10-grid-randomized-search-nested-cv"],
        "doc_url": "https://scikit-learn.org/stable/modules/cross_validation.html",
        "doc_label": "Scikit-learn Cross-Validation",
    },
    {
        "id": "ref-sk-histgbdt-inspection",
        "category": "sklearn",
        "title": "HistGradientBoosting (Native NaNs/Categoricals) & Permutation Importance",
        "subtitle": "Fast LightGBM-style tabular boosting + honest held-out explanations",
        "symptom_tags": ["HistGradientBoosting", "RandomForest", "early_stopping", "permutation_importance", "feature_importances_"],
        "summary_md": "`HistGradientBoosting` handles raw `NaN`s and Pandas `category` columns (`categorical_features='from_dtype'`) natively with `early_stopping=True`. Always prefer held-out `permutation_importance` over biased training `feature_importances_`.",
        "snippet": (
            "from sklearn.ensemble import HistGradientBoostingRegressor\n"
            "from sklearn.inspection import permutation_importance\n\n"
            "model = HistGradientBoostingRegressor(\n"
            "    categorical_features='from_dtype', early_stopping=True, random_state=42\n"
            ").fit(X_train, y_train)\n"
            "perm = permutation_importance(model, X_test, y_test, n_repeats=15, random_state=42)"
        ),
        "related_lessons": ["ml-11-decision-trees-random-forests", "ml-12-hist-gradient-boosting-tabular", "ml-13-permutation-importance-inspection"],
        "doc_url": "https://scikit-learn.org/stable/modules/ensemble.html#histogram-based-gradient-boosting",
        "doc_label": "HistGradientBoosting Guide",
    },
    {
        "id": "ref-sk-pca-clustering",
        "category": "sklearn",
        "title": "Unsupervised Pipelines: StandardScaler + PCA, KMeans & DBSCAN",
        "subtitle": "Always scale before distance/variance algorithms",
        "symptom_tags": ["PCA", "KMeans", "DBSCAN", "silhouette_score", "unsupervised", "clustering"],
        "summary_md": "Without `StandardScaler()`, the largest-unit column dominates PCA variance and K-Means distances. Pick `PCA(n_components=0.95)` by variance ratio, select `KMeans` $k$ by `silhouette_score`, and switch to `DBSCAN` for non-convex clusters or outlier noise (`-1`).",
        "snippet": (
            "from sklearn.cluster import DBSCAN, KMeans\n"
            "from sklearn.decomposition import PCA\n"
            "from sklearn.metrics import silhouette_score\n"
            "from sklearn.preprocessing import StandardScaler\n\n"
            "Xs = StandardScaler().fit_transform(X)\n"
            "Z = PCA(n_components=0.95).fit_transform(Xs)\n"
            "labels = KMeans(n_clusters=3, n_init=10, random_state=42).fit_predict(Xs)\n"
            "sil = silhouette_score(Xs, labels)"
        ),
        "related_lessons": ["ml-14-pca-clustering-kmeans-dbscan", "np-06-linear-algebra-pca"],
        "doc_url": "https://scikit-learn.org/stable/modules/clustering.html",
        "doc_label": "Scikit-learn Clustering Guide",
    },
]


DECISION_TABLES: list[dict] = [
    {
        "id": "dt-sklearn-estimators",
        "category": "sklearn",
        "title": "Scikit-learn Estimator Selection Matrix",
        "description": "Fast tabular baseline & model selection guide distilled from official Scikit-learn and INRIA MOOC practices.",
        "headers": ["Scenario / Data Shape", "Recommended First Choice", "Preprocessing Required", "Watch-Out / Pitfall"],
        "rows": [
            ["Small/medium linear or high-dim sparse tabular", "`RidgeCV` / `LogisticRegression`", "`SimpleImputer` + `StandardScaler` + `OneHotEncoder`", "Always scale before $L_1$/$L_2$ penalties"],
            ["Feature selection on correlated predictors", "`Lasso` / `ElasticNet`", "`StandardScaler` mandatory", "Pure `Lasso` picks 1 arbitrary feature in a correlated pair"],
            ["Medium/large messy tabular (mixed types, NaNs, non-linear)", "`HistGradientBoostingClassifier` / `Regressor`", "Cast text categories to `category` dtype; no scaling/imputation needed", "Use `early_stopping=True` & tune `max_leaf_nodes`"],
            ["Small non-linear tabular (<5k rows) needing low variance", "`RandomForestClassifier` / `Regressor`", "Impute NaNs + `OrdinalEncoder`/`OneHotEncoder`", "Inspect held-out `permutation_importance`, not raw MDI"],
            ["Regression with severe y-outliers", "`HuberRegressor` or `HistGradientBoosting(loss='absolute_error')`", "`StandardScaler` for Huber", "Compare MAE vs RMSE to quantify outlier leverage"],
            ["Unsupervised spherical clusters vs non-convex shapes", "`KMeans` (+ `silhouette_score`) vs `DBSCAN`", "`StandardScaler` mandatory!", "DBSCAN marks noise as `-1`; tune `eps` via k-distance"],
        ],
    },
    {
        "id": "dt-sklearn-cv-splitters",
        "category": "sklearn",
        "title": "Cross-Validation Splitter Chooser (Preventing Data Leakage)",
        "description": "Match your CV splitter to the real-world sampling structure so validation scores reflect production performance.",
        "headers": ["Data Structure", "Correct CV Splitter", "Why Random KFold Fails"],
        "rows": [
            ["i.i.d. Regression", "`KFold(n_splits=5, shuffle=True)`", "Safe when rows are independent and unordered"],
            ["i.i.d. Imbalanced Classification", "`StratifiedKFold(n_splits=5, shuffle=True)`", "Plain `KFold` can leave folds with zero minority-class examples"],
            ["Repeated entities (patients, customers, users)", "`GroupKFold` / `StratifiedGroupKFold` (`groups=...`)", "Random split leaks entity traits across train & val, inflating metrics"],
            ["Chronological / forecasting events", "`TimeSeriesSplit(n_splits=5)` (sorted by time)", "Random shuffle trains on future events to predict the past (look-ahead bias)"],
            ["Hyperparameter search + unbiased score", "Nested CV: `cross_val_score(GridSearchCV(...), ...)`", "`grid.best_score_` alone overfits hyperparameters to validation folds"],
        ],
    },
    {
        "id": "dt-sklearn-metrics",
        "category": "sklearn",
        "title": "ML Evaluation Metric Chooser",
        "description": "Select evaluation metrics aligned to class balance, probability calibration, and error costs.",
        "headers": ["Problem Type", "Primary Metric(s)", "Scikit-learn Function", "When NOT to Use"],
        "rows": [
            ["Balanced binary classification", "Accuracy, ROC-AUC, F1", "`roc_auc_score`, `f1_score`", "Accuracy collapses on imbalanced data (<10% positives)"],
            ["Rare-event / fraud / anomaly detection", "PR-AUC (Average Precision), Recall@Precision, F1 (tuned threshold)", "`average_precision_score`, `TunedThresholdClassifierCV`", "ROC-AUC looks deceptively high when TN >> FP"],
            ["Risk scoring / well-calibrated probabilities", "Log-Loss, Brier Score + Reliability Diagram", "`log_loss`, `brier_score_loss`, `calibration_curve`", "Hard labels (`predict`) hide probability calibration"],
            ["Regression (penalize large misses)", "RMSE, $R^2$", "`root_mean_squared_error`, `r2_score`", "Single extreme outlier can dominate RMSE"],
            ["Regression (robust / skewed / dollar median)", "MAE, MAPE, MedAE", "`mean_absolute_error`, `mean_absolute_percentage_error`", "MAPE blows up if any `y_true == 0`"],
        ],
    },
    {
        "id": "dt-pandas-combine-reshape",
        "category": "pandas",
        "title": "Pandas Combine, Join & Reshape Chooser",
        "description": "Pick the exact Pandas operation for stacking, relational joins, temporal matching, and wide/long reshaping.",
        "headers": ["Goal", "Idiomatic Pandas Call", "Key Safety Parameter"],
        "rows": [
            ["Stack tables with same schema vertically/horizontally", "`pd.concat([df1, df2], axis=0, ignore_index=True)`", "`ignore_index=True` avoids duplicate index labels"],
            ["SQL-style exact-key lookup join", "`pd.merge(left, right, on='id', how='left', validate='many_to_one')`", "`validate=` catches silent row-duplication bugs"],
            ["Find unmatched rows in left table (anti-join)", "`pd.merge(..., how='left', indicator=True)` → `_merge == 'left_only'`", "Deduplicate right join key first"],
            ["Join asynchronous timestamps (trades ↔ quotes)", "`pd.merge_asof(l, r, on='ts', by='key', direction='backward')`", "Sort both by `'ts'`; `direction='backward'` prevents future leakage"],
            ["Wide → Tidy Long (unpivot measurement columns)", "`df.melt(id_vars=[...], var_name=..., value_name=...)`", "Use `pd.wide_to_long` for paired stubs like `rev_2024`, `cost_2024`"],
            ["Long → Wide summary matrix (with aggregation)", "`df.pivot_table(index=..., columns=..., values=..., aggfunc='mean')`", "Use `df.pivot()` only when `(index, columns)` pairs are unique"],
        ],
    },
    {
        "id": "dt-matplotlib-charts",
        "category": "matplotlib",
        "title": "Matplotlib Chart & Diagnostic Chooser",
        "description": "Map analytical questions to explicit OO `Axes` plotting primitives (inspired by official `matplotlib/cheatsheets`).",
        "headers": ["Analytical Question", "Recommended OO Method", "Essential Polish"],
        "rows": [
            ["Trend over ordered time / steps", "`ax.plot` + `ax.fill_between`", "Explicit `zorder`, direct end labels, despine top/right"],
            ["Compare distributions across groups", "`ax.boxplot`, `ax.violinplot`, or ECDF (`ax.step`)", "Avoid bar charts of raw means; ECDF needs zero bin tuning"],
            ["Relationship between 2–4 continuous variables", "`ax.scatter(x, y, c=z, s=w, cmap='viridis')`", "Use `ax.hexbin` when $n > 5,000$ to cure overplotting"],
            ["Matrix / correlation / confusion heatmap", "`ax.imshow(M, cmap='coolwarm', vmin=-1, vmax=1)`", "Attach `fig.colorbar(im, ax=ax)` and cell `ax.text` annotations"],
            ["Regression & classifier diagnostics", "Residuals `ax.scatter` + `ax.axhline(0)`; Decision boundary `ax.contourf`", "Check U-curves (non-linearity) & reliability diagonal (`y = x`)"],
            ["Multi-panel asymmetric layout", "`plt.subplot_mosaic(...)` with `layout='constrained'`", "Use `gridspec_kw={'width_ratios': [...]}` for marginal panels"],
        ],
    },
]


DATASET_METADATA: list[dict] = [
    {
        "filename": "penguins_data.csv",
        "title": "Palmer Penguins Biometrics",
        "task_type": "Multi-class Classification & EDA",
        "license_source": "Palmer Penguins (Gorman, Williams & Fraser; CC0)",
        "description": "344 Antarctic penguin measurements across 3 species (`Adelie`, `Chinstrap`, `Gentoo`) and 3 islands with natural `NaN`s and mixed numeric/categorical columns.",
        "related_lessons": [
            "py0-08-python-to-ml-bridge",
            "pd-01-series-dataframe-anatomy",
            "pd-03-missing-data-cleaning",
            "mpl-09-distributions-box-violin-ecdf",
            "ml-03-pipelines-preprocessing",
            "ml-13-permutation-importance-inspection",
        ],
    },
    {
        "filename": "breast_cancer_data.csv",
        "title": "Wisconsin Diagnostic Breast Cancer",
        "task_type": "Binary Classification & ROC/PR",
        "license_source": "UCI ML Repository / scikit-learn (BSD-3)",
        "description": "569 biopsy cell-nuclei feature profiles (30 continuous measurements) predicting malignant vs. benign `Diagnosis`.",
        "related_lessons": [
            "ml-01-sklearn-datasets-splits",
            "ml-02-binary-classification-metrics",
        ],
    },
    {
        "filename": "flights_prepared.csv",
        "title": "Monthly Airline Passengers (1949–1960)",
        "task_type": "Time Series & Rolling Windows",
        "license_source": "Box & Jenkins Classic Series (Public Domain)",
        "description": "144 monthly passenger counts exhibiting clear upward trend and multiplicative 12-month seasonality.",
        "related_lessons": [
            "pd-05-time-series-rolling",
            "np-10-signals-convolution-fft",
        ],
    },
    {
        "filename": "california_housing_sample.csv",
        "title": "California Housing Census Sample",
        "task_type": "Tabular Regression (Mixed + NaNs)",
        "license_source": "1990 US Census / sklearn.datasets (Public Domain)",
        "description": "600 stratified census block groups with income, rooms, lat/lon, categorical `Region`, realistic missing values in `AveBedrms`/`Region`, and median home value target `MedHouseVal`.",
        "related_lessons": [
            "ml-04-pandas-output-feature-names",
            "ml-08-validation-learning-curves",
            "ml-11-decision-trees-random-forests",
            "ml-12-hist-gradient-boosting-tabular",
        ],
    },
    {
        "filename": "wine_chemistry.csv",
        "title": "UCI Wine Chemical Profiles",
        "task_type": "PCA, Clustering & Multi-class ML",
        "license_source": "UCI ML Repository / sklearn.datasets (BSD-3)",
        "description": "178 Italian wine samples across 13 widely varying chemical scales (`alcohol` to `proline`) and 3 cultivars—ideal for demonstrating why `StandardScaler` is mandatory before PCA, K-Means, and regularized classifiers.",
        "related_lessons": [
            "ml-10-grid-randomized-search-nested-cv",
            "ml-14-pca-clustering-kmeans-dbscan",
        ],
    },
    {
        "filename": "diabetes_progression.csv",
        "title": "Clinical Diabetes Progression (Unscaled)",
        "task_type": "Regularized Regression (Ridge/Lasso)",
        "license_source": "Efron et al. (2004) / sklearn.datasets (BSD-3)",
        "description": "442 patient records with 10 unscaled baseline clinical features (`age`, `sex`, `bmi`, `bp`, blood serums `s1`–`s6`) predicting 1-year disease `progression`.",
        "related_lessons": [
            "ml-06-ridge-lasso-elasticnet",
        ],
    },
    {
        "filename": "auto_mpg_clean.csv",
        "title": "StatLib Auto MPG Fuel Efficiency",
        "task_type": "Non-Linear Regression & Residuals",
        "license_source": "CMU StatLib / UCI Auto MPG (Public Domain)",
        "description": "398 automobile specs with natural missing `horsepower` values, strong non-linear `weight` vs. `mpg` curvature, and messy car brand strings in `model_name`.",
        "related_lessons": [
            "pd-13-dirty-data-audit-capstone",
            "mpl-10-uncertainty-errorbars-residuals",
            "ml-05-linear-polynomial-regression-metrics",
        ],
    },
    {
        "filename": "retail_events.csv",
        "title": "Multi-Customer Transactional Events",
        "task_type": "Dirty Data Cleaning, GroupKFold & TimeSeriesSplit",
        "license_source": "Synthetic Deterministic Benchmark (MIT)",
        "description": "420 timestamped orders across 40 repeat customers containing dirty currency strings (`$1,240.50`, `USD 89.00`), 10 duplicate `order_id`s, whitespace-polluted regions, and strong customer-level + chronological return patterns.",
        "related_lessons": [
            "pd-10-method-chaining-assign-cow",
            "pd-13-dirty-data-audit-capstone",
            "ml-09-cv-leakage-timeseries-groups",
        ],
    },
]


def main() -> None:
    lessons = load_all_lessons(CURRICULUM_DIR)
    for cs in CHEATSHEETS:
        for lid in cs["related_lessons"]:
            assert lid in lessons, f"Unknown lesson '{lid}' in cheatsheet '{cs['id']}'"
    for ds in DATASET_METADATA:
        for lid in ds["related_lessons"]:
            assert lid in lessons, f"Unknown lesson '{lid}' in dataset '{ds['filename']}'"

    payload = {
        "cheatsheets": CHEATSHEETS,
        "decision_tables": DECISION_TABLES,
        "datasets": DATASET_METADATA,
    }
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    hub = build_reference_hub(CURRICULUM_DIR, DATASETS_DIR)
    print(
        f"Wrote {OUT_PATH}: {len(hub.cheatsheets)} cheatsheets, "
        f"{len(hub.decision_tables)} decision tables, {len(hub.datasets)} datasets inspected."
    )


if __name__ == "__main__":
    main()
