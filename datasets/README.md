# Local Datasets (`datasets/`)

Curated, lightweight CSV datasets bundled for 100% offline hands-on lessons.

Inside the code editor, datasets are accessible via the `LAB_DATA_DIR` environment variable:

```python
import os
from pathlib import Path
import pandas as pd

DATA_DIR = Path(os.environ["LAB_DATA_DIR"])
df = pd.read_csv(DATA_DIR / "penguins_data.csv")
```

## Active v1 Datasets
- `penguins_data.csv` — Palmer Penguins measurements with real missing values (`NaN`) and categorical columns
- `breast_cancer_data.csv` — Binary classification diagnostic features (`Diagnosis` target)
- `flights_prepared.csv` — Monthly airline passenger time series (1949–1960)

## v1.1 Roadmap Datasets (Excluded from v1 Build)
The following datasets are deferred to v1.1 alongside the planned `core-ml` `supervised-unsupervised` module so v1 ships zero unused assets:
- `MLDataR_thyroid_class.csv` — Imbalanced binary classification & Precision–Recall threshold tuning
- `synth_customer_churn.csv` — Multi-class classification, tree ensembles & pipeline comparison
- `customer_data.csv` — Unsupervised customer segmentation (`KMeans` & Silhouette analysis)
