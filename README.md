# Python for ML

Interactive coding workbench for **Python for Developers → NumPy → Pandas → Matplotlib → Scikit-learn** (**41 lessons** + **280 practice drills**).

**[LIVE DEMO](https://stsp93.github.io/pydata-gym/)**

<a href="https://stsp93.github.io/pydata-gym/">
  <img src="docs/demo-preview.png" alt="Python for ML Live Demo" width="720" />
</a>

> Designed for developers already comfortable with another language (C/C++, Java, C#, JS/TS, PHP, or Go).

## What's Inside

- **Track 1 — Python for Developers** (11 lessons): object model, mutability, closures, generators, decorators, dataclasses, CSV ETL
- **Track 2 — NumPy Mastery** (10 lessons): dtypes, strides, indexing, broadcasting, vectorization, linear algebra, Ridge GD from scratch, FFT
- **Track 3 — Pandas Mastery** (9 lessons): DataFrames, `.loc`/`.iloc`, imputation, GroupBy, time series, joins, reshaping, `.str` cleaning
- **Track 4 — Matplotlib & Viz** (8 lessons): OO Figure/Axes API, bars, histograms, heatmaps, multi-panel layouts, storytelling, 3D surfaces
- **Track 5 — Core ML** (3 lessons): leak-free splits, binary classification & ROC curves, `ColumnTransformer` + `Pipeline`
- **Practice Gym** (280 drills): 120 Python, 100 NumPy (20 auto-graded + 80 sandbox), 40 Pandas, and 20 Matplotlib drills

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
