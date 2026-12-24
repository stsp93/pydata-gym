# Datasets

All 8 bundled CSVs are available in the editor (both local FastAPI and browser Pyodide WebAssembly modes) via `LAB_DATA_DIR`:

```python
import os
from pathlib import Path
import pandas as pd

df = pd.read_csv(Path(os.environ["LAB_DATA_DIR"]) / "penguins_data.csv")
```

| File | Rows | Task / Focus | Provenance / License |
| --- | ---: | --- | --- |
| `penguins_data.csv` | 344 | Multi-class classification, NaN imputation, categoricals | Palmer Penguins (Gorman, Williams & Fraser; CC0) |
| `breast_cancer_data.csv` | 569 | Binary diagnostic classification, ROC/PR curves | UCI Wisconsin Diagnostic Breast Cancer / `sklearn.datasets` (BSD-3) |
| `flights_prepared.csv` | 144 | Monthly airline passenger time series (1949–1960) | Box & Jenkins classic series (Public Domain) |
| `california_housing_sample.csv` | 600 | Tabular regression, mixed dtypes, geographic features, missing values | Stratified sample of 1990 US Census via `sklearn.datasets.fetch_california_housing` (Public Domain / BSD-3) |
| `wine_chemistry.csv` | 178 | Scaling, PCA, K-Means, DBSCAN, multi-class classification | UCI Wine via `sklearn.datasets.load_wine` (UCI / BSD-3) |
| `diabetes_progression.csv` | 442 | Unscaled clinical tabular regression, Ridge/Lasso/ElasticNet | Efron et al. (2004) via `sklearn.datasets.load_diabetes(scaled=False)` (StatLib / BSD-3) |
| `auto_mpg_clean.csv` | 398 | Non-linear polynomial regression, residual analysis, natural `NaN`s | StatLib / CMU Auto MPG benchmark (UCI / Public Domain) |
| `retail_events.csv` | 420 | Dirty currency strings, duplicates, `merge_asof`, `MultiIndex`, `GroupKFold`, `TimeSeriesSplit` | Synthetic deterministic cohort log (MIT) |

Reproduce the 5 extended datasets cleanly with `.venv/bin/python scripts/build_datasets.py`.
