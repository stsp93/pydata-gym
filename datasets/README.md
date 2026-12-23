# Datasets

Bundled CSVs available in the editor via `LAB_DATA_DIR`:

```python
import os
from pathlib import Path
import pandas as pd

df = pd.read_csv(Path(os.environ["LAB_DATA_DIR"]) / "penguins_data.csv")
```

- `penguins_data.csv` — Palmer Penguins measurements with real `NaN`s and categorical columns
- `breast_cancer_data.csv` — Binary classification diagnostic features
- `flights_prepared.csv` — Monthly airline passenger time series (1949–1960)
