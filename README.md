# Python for ML

Interactive coding workbench for **Python for Developers → NumPy → Pandas → Matplotlib → Scikit-learn** (**65 lessons** + **410 practice drills** + **Reference Hub & 8 bundled datasets**).

**[LIVE DEMO](https://stsp93.github.io/pydata-gym/)**

<a href="https://stsp93.github.io/pydata-gym/">
  <img src="docs/demo-preview.png" alt="Python for ML Live Demo" width="720" />
</a>

> Designed for developers already comfortable with another language (C/C++, Java, C#, JS/TS, PHP, or Go).

## What's Inside

- **Track 1 — Python for Developers** (14 lessons): object model, strings & regex, precision, mutability, closures, `collections`/`itertools`, generators, decorators, `typing.Protocol`, dataclasses, CSV ETL
- **Track 2 — NumPy Mastery** (13 lessons): dtypes, strides, indexing, broadcasting, vectorization, modern `default_rng` & bootstrapping, linear algebra/SVD, 2D convolution kernels & masked arrays, Ridge & Logistic GD from scratch, FFT
- **Track 3 — Pandas Mastery** (13 lessons): DataFrames, `.loc`/`.iloc`, Copy-on-Write `.assign`/`.pipe`, imputation, GroupBy, MultiIndex, time series & `merge_asof`, joins, reshaping, `.str` cleaning, dirty-data capstone
- **Track 4 — Matplotlib & Viz** (11 lessons): OO Figure/Axes API, bars, histograms, box/violin/ECDF distributions, error bars & residual diagnostics, heatmaps, multi-panel layouts, storytelling, 3D surfaces, ML decision boundaries & calibration
- **Track 5 — Core ML (Scikit-learn)** (14 lessons across 4 modules): leak-free splits, ROC/PR curves, `ColumnTransformer` + `set_output(transform="pandas")`, polynomial regression & target transforms, Ridge/Lasso/ElasticNet, `TunedThresholdClassifierCV`, validation/learning curves, `GroupKFold` & `TimeSeriesSplit`, Grid/RandomizedSearch & nested CV, Random Forests, `HistGradientBoosting`, `permutation_importance`, PCA/KMeans/DBSCAN
- **Practice Gym** (410 drills): 120 Python, 100 NumPy (40 auto-graded + 60 sandbox), 90 Pandas, 40 Matplotlib, and 60 Scikit-learn drills
- **Reference Hub & Dataset Explorer (`Ref` tab)**: 30 searchable stack cheat sheets, 5 ML/Pandas/Matplotlib decision tables, and schema/preview explorer for all 8 bundled `LAB_DATA_DIR` CSVs (see [curriculum/SOURCES_AND_LICENSES.md](curriculum/SOURCES_AND_LICENSES.md))

## Run Locally

Requires **Python 3.11+** and **Node.js 20+**.

```bash
git clone https://github.com/stsp93/pydata-gym.git
cd pydata-gym

# 1. Backend
python3 -m venv .venv
.venv/bin/pip install -r backend/requirements.txt

# 2. Frontend
cd frontend && npm install && cd ..

# 3. Start (macOS / Linux)
./scripts/dev.sh
```

**Windows (PowerShell):**
```powershell
py -m venv .venv
.venv\Scripts\pip install -r backend\requirements.txt
cd frontend; npm install; cd ..

# Run in two terminals:
.venv\Scripts\uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
cd frontend; npm run dev
```

Open **http://127.0.0.1:5173** — progress is saved locally in `data/lab.db`.

## License

This project is licensed under the [MIT License](LICENSE).
