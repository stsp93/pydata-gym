# Python for ML

A local-first interactive learning workbench for **Python for Developers → NumPy → Pandas → Matplotlib → Scikit-learn** through hands-on coding, mechanism-first explanations, curated local datasets, and **321 interactive exercises** (**41 full lessons** + **280 Practice Gym drills**).

**[LIVE DEMO](https://stsp93.github.io/pydata-gym/)**

<a href="https://stsp93.github.io/pydata-gym/">
  <img src="docs/demo-preview.png" alt="Python for ML Live Demo" width="720" />
</a>

> **Assumed background:** Track 1 (*Python for Developers*) is designed as a fast-track for engineers already comfortable with another language (C/C++, Java, C#, JavaScript/TypeScript, PHP, or Go). It assumes familiarity with variables, conditionals, loops, and functions and jumps straight into Python's object reference model, idioms, and data-prep tooling.

## Prerequisites

- **Python 3.11+** (with `venv` and `pip`)
- **Node.js 20+** and **npm**

## Setup (First Time)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   ```

2. **Create the Python virtual environment and install backend dependencies**
   > Create the virtualenv at `.venv` in the project root — both `./scripts/dev.sh` and the isolated local Python subprocess runner automatically use `.venv`.

   **macOS / Linux:**
   ```bash
   python3 -m venv .venv
   .venv/bin/pip install --upgrade pip
   .venv/bin/pip install -r backend/requirements.txt
   ```

   **Windows (PowerShell):**
   ```powershell
   py -m venv .venv
   .venv\Scripts\python -m pip install --upgrade pip
   .venv\Scripts\pip install -r backend\requirements.txt
   ```

3. **Install frontend dependencies**
   ```bash
   cd frontend
   npm install
   cd ..
   ```

4. **(Optional) Configure environment variables**
   The app works 100% locally with built-in progressive hints and requires no API keys. To customize the code runner timeout, copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
   Supported variables:
   - `EXECUTION_TIMEOUT_SECONDS` *(optional, default `5.0`)* — per-run timeout for the code runner

## Running the App

### macOS / Linux (single command)
```bash
./scripts/dev.sh
```

### Manual startup (macOS / Linux / Windows)
Run the backend and frontend in two separate terminals:

**Terminal 1 — FastAPI backend (`http://127.0.0.1:8000`):**
```bash
# macOS / Linux
.venv/bin/uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000

# Windows (PowerShell)
.venv\Scripts\uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

**Terminal 2 — Vite React frontend (`http://127.0.0.1:5173`):**
```bash
cd frontend
npm run dev
```

Then open **http://127.0.0.1:5173** in your browser.
- Vite proxies `/api` requests automatically to `http://127.0.0.1:8000`.
- Your progress, saved code drafts, and spaced-repetition schedule are stored locally in `data/lab.db` (created automatically on first launch — no manual database setup required).

## Zero-Friction Live Demo (GitHub Pages + Pyodide)

This app can also run **100% in the browser** on GitHub Pages with no backend server using **Pyodide (Python in WebAssembly)**:
- Executes all 41 lessons, 280 Practice Gym drills, AST-based auto-grading tests, Matplotlib PNG plots, and curated CSV datasets (`LAB_DATA_DIR=/datasets`) inside an isolated Web Worker with hard infinite-loop timeouts.
- Lazily downloads `numpy`, `pandas`, `matplotlib`, and `scikit-learn` on first import and persists each visitor's drafts, hints, and SM-2 schedule in `localStorage`.

### Deploy to GitHub Pages (Free)
1. Push to `main` — [`.github/workflows/deploy-pages.yml`](.github/workflows/deploy-pages.yml) automatically builds the static bundle and deploys `frontend/dist`.
2. In your repository **Settings → Pages**, set **Source** to **GitHub Actions**.
3. *(Optional) Free visit counter / analytics:* In **Settings → Secrets and variables → Actions → Variables**, add either:
   - `VITE_GOATCOUNTER_URL` (e.g., `https://<your-site>.goatcounter.com/count`), or
   - `VITE_CF_BEACON_TOKEN` (Cloudflare Web Analytics token).

### Preview the static Pyodide demo locally
```bash
.venv/bin/python scripts/build_static_demo_bundle.py
cd frontend && npm run build:demo && npm run preview:demo
```

## Curriculum & Integrated Resources
- **Track 1 — Python for Developers (`curriculum/python-zero/`, 11 lessons)**: Fast-track for developers coming from C, Java, JS, PHP, or Go with *Other Language → Python* translation tables covering object references, strings & formatting, numeric precision & booleans, collections & mutability, functions & default-arg traps, comprehensions, generators, `@decorator` wrappers, `@dataclass`/dunder protocols, context managers, and a pure-Python CSV ETL capstone.
- **Track 2 — NumPy Mastery (`curriculum/numpy-mastery/`, 10 lessons)**: Memory layout & strides, slicing/masks/fancy indexing, broadcasting rules, reshaping/stacking, live loop-vs-SIMD timing benchmarks, linear algebra & SVD PCA, NaN-safe statistics & IQR outliers, 3D/4D tensor axes & `einsum`, pure-NumPy linear regression & gradient descent, and convolution/FFT signal processing.
- **Track 3 — Pandas Mastery (`curriculum/pandas-mastery/`, 9 lessons)**: Series/DataFrames on real `penguins_data.csv`, `.loc`/`.iloc` filtering, group-aware NaN imputation, GroupBy & Matplotlib plots, time-series resampling & rolling windows on `flights_prepared.csv`, memory downcasting & chunked I/O, relational `pd.merge` joins with cardinality validation, `pivot_table`/`melt` reshaping, and vectorized `.str`/coercion/binning EDA.
- **Track 4 — Matplotlib & Data Visualization (`curriculum/matplotlib-viz/`, 8 lessons)**: OO `Figure`/`Axes`/`Artist` hierarchy & `zorder`, grouped/stacked bars & density histograms, perceptual colormaps & heatmaps, `subplot_mosaic` & `twinx()` dual-axis dashboards, spines/tick formatters/dates & `transAxes`, visual storytelling with direct labels & `ax.annotate`, 3D loss surfaces & 2D contour maps, and scoped `plt.rc_context` themes.
- **Track 5 — Core ML with Scikit-learn (`curriculum/core-ml/`, 3 v1 foundation lessons)**: Estimator API & stratified leak-free splits, binary classification & ROC curves on `breast_cancer_data.csv`, and leak-free `ColumnTransformer` + `Pipeline` cross-validation on `penguins_data.csv` *(additional supervised/unsupervised modeling lessons and datasets are planned for v1.1 — see `datasets/README.md`)*.
- **Practice Gym (`280` interactive drills: `200` auto-tested + `80` Open Practice Sandbox)**:
  - **120 auto-tested Python drills** (`curriculum/drills/python_drills.json`)
  - **100 NumPy drills** (`curriculum/numpy-100/drills.json`): **20 high-value ML drills** (broadcasting, masking, axis ops, normalization, linear algebra) converted to function-based auto-graded exercises + **80 deterministic Open Practice Sandbox** exercises with side-by-side reference comparison
  - **40 auto-tested Pandas drills** (`curriculum/drills/pandas_drills.json`)
  - **20 auto-tested Matplotlib drills** (`curriculum/drills/matplotlib_drills.json`) with live PNG plot previews right inside the Gym

## Running Tests & Build
```bash
# Backend + full curriculum & drill verification
.venv/bin/pytest -v

# Production frontend build
cd frontend && npm run build
```
