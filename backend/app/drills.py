from __future__ import annotations

import json
from pathlib import Path

from .config import CURRICULUM_DIR, DRILLS_PATH
from .models import DrillListResponse, DrillProgress, DrillSchema, DrillSummary

CATEGORY_ORDER = {"python": 0, "numpy": 1, "pandas": 2, "matplotlib": 3, "sklearn": 4}


def _discover_drill_files(drills_path: Path | None = None) -> list[Path]:
    if drills_path is not None:
        if drills_path.is_file():
            return [drills_path]
        base = drills_path
    else:
        base = CURRICULUM_DIR

    files: list[Path] = []
    drills_dir = base / "drills"
    if drills_dir.exists():
        files.extend(sorted(drills_dir.glob("*.json")))
    np100 = base / "numpy-100" / "drills.json"
    if np100.exists():
        files.append(np100)
    elif drills_path is None and DRILLS_PATH.exists() and DRILLS_PATH not in files:
        files.append(DRILLS_PATH)
    return files


def load_drills(drills_path: Path | None = None) -> list[DrillSchema]:
    drills: list[DrillSchema] = []
    for path in _discover_drill_files(drills_path):
        raw = json.loads(path.read_text(encoding="utf-8"))
        for item in raw.get("drills", []):
            drills.append(DrillSchema.model_validate(item))
    drills.sort(key=lambda d: (CATEGORY_ORDER.get(d.category, 9), d.number, d.id))
    return drills


def get_drill_by_id(drill_id: str, drills_path: Path | None = None) -> DrillSchema | None:
    for drill in load_drills(drills_path):
        if drill.id == drill_id:
            return drill
    return None


def build_drill_list(
    progress_map: dict[str, DrillProgress],
    drills_path: Path | None = None,
) -> DrillListResponse:
    drills = load_drills(drills_path)
    topics_seen: list[str] = []
    categories: dict[str, int] = {
        "python": 0,
        "numpy": 0,
        "pandas": 0,
        "matplotlib": 0,
        "sklearn": 0,
    }
    summaries: list[DrillSummary] = []
    solved_count = 0

    for drill in drills:
        categories[drill.category] = categories.get(drill.category, 0) + 1
        if drill.topic not in topics_seen:
            topics_seen.append(drill.topic)
        prog = progress_map.get(drill.id)
        solved = bool(prog and prog.solved)
        if solved:
            solved_count += 1
        summaries.append(
            DrillSummary(
                id=drill.id,
                number=drill.number,
                title=drill.title,
                difficulty=drill.difficulty,
                category=drill.category,
                topic=drill.topic,
                has_tests=bool(drill.test_code),
                solved=solved,
            )
        )

    return DrillListResponse(
        total=len(summaries),
        solved_count=solved_count,
        categories=categories,
        topics=topics_seen,
        drills=summaries,
    )
