from __future__ import annotations

import json
from pathlib import Path

from .config import CURRICULUM_DIR, TRACKS_MANIFEST_PATH
from .models import (
    CurriculumResponse,
    LessonProgress,
    LessonSchema,
    LessonSummary,
    ModuleWithLessons,
    TrackModuleSchema,
    TrackSchema,
    TrackWithLessons,
)


def load_tracks(curriculum_dir: Path | None = None) -> list[TrackSchema]:
    base = curriculum_dir or CURRICULUM_DIR
    manifest_path = base / "tracks.json" if curriculum_dir else TRACKS_MANIFEST_PATH
    if not manifest_path.exists():
        return []
    raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    tracks = [TrackSchema.model_validate(item) for item in raw.get("tracks", [])]
    return sorted(tracks, key=lambda t: t.order)


def load_all_lessons(curriculum_dir: Path | None = None) -> dict[str, LessonSchema]:
    base = curriculum_dir or CURRICULUM_DIR
    lessons: dict[str, LessonSchema] = {}
    if not base.exists():
        return lessons

    for json_path in sorted(base.glob("*/*.json")):
        if json_path.parent.name in ("numpy-100", "drills") or json_path.name.endswith("drills.json"):
            continue
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        lesson = LessonSchema.model_validate(raw)
        lessons[lesson.id] = lesson
    return lessons


def get_lesson_by_id(lesson_id: str, curriculum_dir: Path | None = None) -> LessonSchema | None:
    return load_all_lessons(curriculum_dir).get(lesson_id)


def build_curriculum_tree(
    progress_map: dict[str, LessonProgress],
    curriculum_dir: Path | None = None,
) -> CurriculumResponse:
    tracks = load_tracks(curriculum_dir)
    lessons_by_id = load_all_lessons(curriculum_dir)

    lessons_by_track: dict[str, list[LessonSchema]] = {}
    for lesson in lessons_by_id.values():
        lessons_by_track.setdefault(lesson.track, []).append(lesson)

    track_views: list[TrackWithLessons] = []
    grand_total = 0
    grand_completed = 0
    grand_due = 0

    for track in tracks:
        track_lessons = lessons_by_track.get(track.id, [])
        module_lookup: dict[str, TrackModuleSchema] = {m.id: m for m in track.modules}
        grouped: dict[str, list[LessonSchema]] = {m.id: [] for m in track.modules}

        for lesson in track_lessons:
            mod_id = lesson.module or "general"
            if mod_id not in grouped:
                module_lookup[mod_id] = TrackModuleSchema(
                    id=mod_id,
                    title=mod_id.replace("-", " ").replace("_", " ").title(),
                    description="",
                    order=99,
                )
                grouped[mod_id] = []
            grouped[mod_id].append(lesson)

        module_views: list[ModuleWithLessons] = []
        track_total = 0
        track_completed = 0
        track_due = 0

        for mod_id, mod_meta in sorted(module_lookup.items(), key=lambda kv: kv[1].order):
            mod_lessons_sorted = sorted(grouped.get(mod_id, []), key=lambda l: (l.order, l.id))
            summaries: list[LessonSummary] = []
            for lesson in mod_lessons_sorted:
                prog = progress_map.get(lesson.id, LessonProgress(lesson_id=lesson.id))
                track_total += 1
                if prog.status == "completed":
                    track_completed += 1
                if prog.is_due_for_review:
                    track_due += 1
                summaries.append(
                    LessonSummary(
                        id=lesson.id,
                        track=lesson.track,
                        module=mod_id,
                        order=lesson.order,
                        title=lesson.title,
                        source_ref=lesson.source_ref,
                        estimated_minutes=lesson.estimated_minutes,
                        progress=prog,
                    )
                )

            module_views.append(
                ModuleWithLessons(
                    id=mod_meta.id,
                    title=mod_meta.title,
                    description=mod_meta.description,
                    order=mod_meta.order,
                    lessons=summaries,
                )
            )

        effective_status = "active" if track_total > 0 else track.status
        track_views.append(
            TrackWithLessons(
                id=track.id,
                title=track.title,
                short_title=track.short_title,
                description=track.description,
                status=effective_status,
                order=track.order,
                accent=track.accent,
                total_lessons=track_total,
                completed_lessons=track_completed,
                due_reviews=track_due,
                modules=module_views,
            )
        )
        grand_total += track_total
        grand_completed += track_completed
        grand_due += track_due

    return CurriculumResponse(
        tracks=track_views,
        total_lessons=grand_total,
        completed_lessons=grand_completed,
        due_reviews=grand_due,
    )


def save_lesson_file(
    lesson: LessonSchema,
    overwrite: bool = False,
    curriculum_dir: Path | None = None,
) -> Path:
    base = curriculum_dir or CURRICULUM_DIR
    track_dir = base / lesson.track
    track_dir.mkdir(parents=True, exist_ok=True)
    target = track_dir / f"{lesson.id}.json"
    if target.exists() and not overwrite:
        raise FileExistsError(f"Lesson file '{lesson.id}.json' already exists in track '{lesson.track}'.")
    payload = lesson.model_dump(exclude_none=True)
    target.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return target
