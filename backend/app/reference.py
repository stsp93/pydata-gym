from __future__ import annotations

import csv
import json
from pathlib import Path

from .config import CURRICULUM_DIR, DATASETS_DIR
from .models import (
    CheatSheetItem,
    DatasetCatalogItem,
    DatasetColumnSummary,
    DecisionTableSchema,
    ReferenceHubResponse,
)

_MISSING_TOKENS = {"", "na", "n/a", "nan", "null", "none"}


def _is_missing(raw: str | None) -> bool:
    if raw is None:
        return True
    return raw.strip().lower() in _MISSING_TOKENS


def _format_cell(raw: str | None) -> str:
    if _is_missing(raw):
        return "NaN"
    assert raw is not None
    s = raw.strip()
    try:
        num = float(s)
        if num.is_integer() and "." not in s and abs(num) < 1e9:
            return str(int(num))
        if "." in s and len(s) > 8:
            return f"{num:.4g}"
    except ValueError:
        pass
    return s if len(s) <= 28 else s[:25] + "..."


def _infer_dtype(non_null_values: list[str], has_missing: bool) -> str:
    if not non_null_values:
        return "float64"
    all_int = True
    all_float = True
    for val in non_null_values:
        s = val.strip()
        try:
            float(s)
        except ValueError:
            all_int = False
            all_float = False
            break
        if all_int:
            try:
                int(s)
            except ValueError:
                all_int = False
    if all_int and not has_missing:
        return "int64"
    if all_float:
        return "float64"
    return "str"


def _inspect_csv(csv_path: Path, meta: dict) -> DatasetCatalogItem:
    size_kb = round(csv_path.stat().st_size / 1024.0, 1)

    with csv_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        header = next(reader, [])
        rows = list(reader)

    n_rows = len(rows)
    n_cols = len(header)

    columns: list[DatasetColumnSummary] = []
    for col_idx, col_name in enumerate(header):
        missing = 0
        non_null: list[str] = []
        for row in rows:
            cell = row[col_idx] if col_idx < len(row) else ""
            if _is_missing(cell):
                missing += 1
            else:
                non_null.append(cell)
        dtype = _infer_dtype(non_null, has_missing=missing > 0)
        samples = [_format_cell(v) for v in non_null[:3]]
        columns.append(
            DatasetColumnSummary(
                name=str(col_name),
                dtype=dtype,
                missing_count=missing,
                sample_values=samples,
            )
        )

    preview_rows: list[dict[str, str]] = []
    for row in rows[:5]:
        preview_rows.append(
            {
                str(col_name): _format_cell(row[col_idx] if col_idx < len(row) else "")
                for col_idx, col_name in enumerate(header)
            }
        )

    filename = csv_path.name
    default_snippet = (
        "import os\n"
        "from pathlib import Path\n"
        "import pandas as pd\n\n"
        f'df = pd.read_csv(Path(os.environ["LAB_DATA_DIR"]) / "{filename}")\n'
        "print(df.shape)\n"
        "print(df.head())"
    )

    return DatasetCatalogItem(
        filename=filename,
        title=meta.get("title") or filename.replace(".csv", "").replace("_", " ").title(),
        task_type=meta.get("task_type") or "Tabular EDA",
        rows=n_rows,
        cols=n_cols,
        size_kb=size_kb,
        license_source=meta.get("license_source") or "Bundled Dataset",
        description=meta.get("description") or f"Bundled CSV dataset ({filename}).",
        load_snippet=meta.get("load_snippet") or default_snippet,
        columns=columns,
        preview_rows=preview_rows,
        related_lessons=list(meta.get("related_lessons", [])),
    )


def build_reference_hub(
    curriculum_dir: Path | None = None,
    datasets_dir: Path | None = None,
) -> ReferenceHubResponse:
    base_curriculum = curriculum_dir or CURRICULUM_DIR
    base_datasets = datasets_dir or DATASETS_DIR
    hub_path = base_curriculum / "reference_hub.json"

    raw: dict = {}
    if hub_path.exists():
        raw = json.loads(hub_path.read_text(encoding="utf-8"))

    cheatsheets = [CheatSheetItem.model_validate(item) for item in raw.get("cheatsheets", [])]
    decision_tables = [
        DecisionTableSchema.model_validate(item) for item in raw.get("decision_tables", [])
    ]

    meta_by_file: dict[str, dict] = {
        item["filename"]: item for item in raw.get("datasets", []) if "filename" in item
    }
    ordered_filenames: list[str] = [
        item["filename"] for item in raw.get("datasets", []) if "filename" in item
    ]

    if base_datasets.exists():
        for csv_path in sorted(base_datasets.glob("*.csv")):
            if csv_path.name not in ordered_filenames:
                ordered_filenames.append(csv_path.name)

    datasets: list[DatasetCatalogItem] = []
    for fname in ordered_filenames:
        csv_path = base_datasets / fname
        if csv_path.exists():
            datasets.append(_inspect_csv(csv_path, meta_by_file.get(fname, {})))

    return ReferenceHubResponse(
        cheatsheets=cheatsheets,
        decision_tables=decision_tables,
        datasets=datasets,
    )
