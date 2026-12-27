"""Generate static demo assets for GitHub Pages (Pyodide WebAssembly mode).

Produces `frontend/public/demo-data/` containing:
- `bundle.json`: tracks, all lessons, and all Practice Gym drills (from `curriculum/`)
- `datasets.json`: active CSV datasets (from `datasets/`)
- `runner_harness.py`: exact execution & grading harness (from `backend/app/runner_harness.py`)
"""

from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.config import CURRICULUM_DIR, DATASETS_DIR  # noqa: E402
from backend.app.curriculum import load_all_lessons, load_tracks  # noqa: E402
from backend.app.drills import load_drills  # noqa: E402
from backend.app.reference import build_reference_hub  # noqa: E402


def build_demo_bundle(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)

    tracks = [t.model_dump() for t in load_tracks(CURRICULUM_DIR)]
    lessons = {
        lesson_id: lesson.model_dump()
        for lesson_id, lesson in sorted(load_all_lessons(CURRICULUM_DIR).items())
    }
    drills = [d.model_dump() for d in load_drills(CURRICULUM_DIR)]
    reference = build_reference_hub(CURRICULUM_DIR, DATASETS_DIR).model_dump()

    bundle = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "tracks": tracks,
        "lessons": lessons,
        "drills": drills,
        "reference": reference,
    }
    bundle_path = out_dir / "bundle.json"
    bundle_path.write_text(json.dumps(bundle, separators=(",", ":")), encoding="utf-8")

    datasets: dict[str, str] = {}
    for csv_path in sorted(DATASETS_DIR.glob("*.csv")):
        datasets[csv_path.name] = csv_path.read_text(encoding="utf-8")
    datasets_path = out_dir / "datasets.json"
    datasets_path.write_text(json.dumps(datasets, separators=(",", ":")), encoding="utf-8")

    harness_src = ROOT / "backend" / "app" / "runner_harness.py"
    harness_dst = out_dir / "runner_harness.py"
    shutil.copyfile(harness_src, harness_dst)

    print(
        f"Built static demo bundle in {out_dir}:\n"
        f"  - bundle.json: {len(tracks)} tracks, {len(lessons)} lessons, {len(drills)} drills, "
        f"{len(reference['cheatsheets'])} cheatsheets, {len(reference['decision_tables'])} tables, "
        f"{len(reference['datasets'])} datasets ({bundle_path.stat().st_size / 1024:.1f} KB)\n"
        f"  - datasets.json: {len(datasets)} CSVs ({datasets_path.stat().st_size / 1024:.1f} KB)\n"
        f"  - runner_harness.py: {harness_dst.stat().st_size / 1024:.1f} KB"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--out",
        type=Path,
        default=ROOT / "frontend" / "public" / "demo-data",
        help="Output directory for generated static demo assets.",
    )
    args = parser.parse_args()
    build_demo_bundle(args.out)


if __name__ == "__main__":
    main()
