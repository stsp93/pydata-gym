from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .config import CURRICULUM_DIR, DATASETS_DIR
from .models import (
    CheatSheetItem,
    DatasetCatalogItem,
    DatasetColumnSummary,
    DecisionTableSchema,
    ReferenceHubResponse,
)


def _format_cell(val: object) -> str:
    if pd.isna(val):
        return "NaN"
    if isinstance(val, float):
        if val.is_integer() and abs(val) < 1e9:
            return str(int(val))
        return f"{val:.4g}"
    s = str(val)
    return s if len(s) <= 28 else s[:25] + "..."


def _inspect_csv(csv_path: Path, meta: dict) -> DatasetCatalogItem:
    df = pd.read_csv(csv_path)
    size_kb = round(csv_path.stat().st_size / 1024.0, 1)

    columns: list[DatasetColumnSummary] = []
    for col in df.columns:
        ser = df[col]
        missing = int(ser.isna().sum())
        non_null = ser.dropna().head(3).tolist()
        samples = [_format_cell(v) for v in non_null]
        columns.append(
            DatasetColumnSummary(
                name=str(col),
                dtype=str(ser.dtype),
                missing_count=missing,
                sample_values=samples,
            )
        )

    preview_rows: list[dict[str, str]] = []
    for _, row in df.head(5).iterrows():
        preview_rows.append({str(col): _format_cell(row[col]) for col in df.columns})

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
        rows=int(len(df)),
        cols=int(len(df.columns)),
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
