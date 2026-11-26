from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterator

from .config import DATA_DIR, DB_PATH
from .models import DrillProgress, LessonProgress


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def to_iso(dt: datetime) -> str:
    return dt.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    normalized = value.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(normalized)
    except ValueError:
        return None


class LabDatabase:
    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or DB_PATH

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA journal_mode=WAL;")
            yield conn
            conn.commit()
        finally:
            conn.close()

    def init_db(self) -> None:
        with self.connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS lesson_progress (
                    lesson_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL DEFAULT 'not_started',
                    saved_code TEXT,
                    predict_selected_index INTEGER,
                    predict_correct INTEGER,
                    predict_attempts INTEGER NOT NULL DEFAULT 0,
                    tests_passed INTEGER NOT NULL DEFAULT 0,
                    hints_revealed INTEGER NOT NULL DEFAULT 0,
                    completed_at TEXT,
                    last_run_at TEXT,
                    sr_repetitions INTEGER NOT NULL DEFAULT 0,
                    sr_interval_days INTEGER NOT NULL DEFAULT 0,
                    sr_ease_factor REAL NOT NULL DEFAULT 2.5,
                    next_review_at TEXT,
                    updated_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS run_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lesson_id TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    passed INTEGER NOT NULL DEFAULT 0,
                    duration_ms INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS drill_progress (
                    drill_id TEXT PRIMARY KEY,
                    solved INTEGER NOT NULL DEFAULT 0,
                    saved_code TEXT,
                    updated_at TEXT NOT NULL
                );
                """
            )

    def _row_to_progress(self, row: sqlite3.Row | None, lesson_id: str) -> LessonProgress:
        if row is None:
            return LessonProgress(lesson_id=lesson_id)
        next_review_dt = parse_iso(row["next_review_at"])
        is_due = bool(next_review_dt and next_review_dt <= utc_now())
        return LessonProgress(
            lesson_id=row["lesson_id"],
            status=row["status"],
            saved_code=row["saved_code"],
            predict_selected_index=row["predict_selected_index"],
            predict_correct=None if row["predict_correct"] is None else bool(row["predict_correct"]),
            predict_attempts=row["predict_attempts"],
            tests_passed=bool(row["tests_passed"]),
            hints_revealed=row["hints_revealed"],
            completed_at=row["completed_at"],
            last_run_at=row["last_run_at"],
            sr_repetitions=row["sr_repetitions"],
            sr_interval_days=row["sr_interval_days"],
            sr_ease_factor=row["sr_ease_factor"],
            next_review_at=row["next_review_at"],
            is_due_for_review=is_due,
        )

    def get_progress(self, lesson_id: str) -> LessonProgress:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM lesson_progress WHERE lesson_id = ?",
                (lesson_id,),
            ).fetchone()
        return self._row_to_progress(row, lesson_id)

    def get_all_progress(self) -> dict[str, LessonProgress]:
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM lesson_progress").fetchall()
        return {row["lesson_id"]: self._row_to_progress(row, row["lesson_id"]) for row in rows}

    def _ensure_row(self, conn: sqlite3.Connection, lesson_id: str) -> sqlite3.Row:
        row = conn.execute(
            "SELECT * FROM lesson_progress WHERE lesson_id = ?",
            (lesson_id,),
        ).fetchone()
        if row is None:
            now_iso = to_iso(utc_now())
            conn.execute(
                """
                INSERT INTO lesson_progress (lesson_id, status, updated_at)
                VALUES (?, 'not_started', ?)
                """,
                (lesson_id, now_iso),
            )
            row = conn.execute(
                "SELECT * FROM lesson_progress WHERE lesson_id = ?",
                (lesson_id,),
            ).fetchone()
        assert row is not None
        return row

    def save_draft(self, lesson_id: str, code: str) -> LessonProgress:
        now_iso = to_iso(utc_now())
        with self.connect() as conn:
            row = self._ensure_row(conn, lesson_id)
            next_status = "in_progress" if row["status"] == "not_started" else row["status"]
            conn.execute(
                """
                UPDATE lesson_progress
                SET saved_code = ?, status = ?, updated_at = ?
                WHERE lesson_id = ?
                """,
                (code, next_status, now_iso, lesson_id),
            )
            updated = conn.execute(
                "SELECT * FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)
            ).fetchone()
        return self._row_to_progress(updated, lesson_id)

    def record_predict_attempt(
        self, lesson_id: str, selected_index: int, correct: bool
    ) -> LessonProgress:
        now_iso = to_iso(utc_now())
        with self.connect() as conn:
            row = self._ensure_row(conn, lesson_id)
            next_status = "in_progress" if row["status"] == "not_started" else row["status"]
            conn.execute(
                """
                UPDATE lesson_progress
                SET predict_selected_index = ?,
                    predict_correct = ?,
                    predict_attempts = predict_attempts + 1,
                    status = ?,
                    updated_at = ?
                WHERE lesson_id = ?
                """,
                (selected_index, int(correct), next_status, now_iso, lesson_id),
            )
            updated = conn.execute(
                "SELECT * FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)
            ).fetchone()
        return self._row_to_progress(updated, lesson_id)

    def record_execution(
        self,
        lesson_id: str,
        code: str,
        mode: str,
        passed: bool,
        duration_ms: int,
    ) -> LessonProgress:
        now = utc_now()
        now_iso = to_iso(now)
        with self.connect() as conn:
            row = self._ensure_row(conn, lesson_id)
            conn.execute(
                """
                INSERT INTO run_history (lesson_id, mode, passed, duration_ms, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (lesson_id, mode, int(passed), duration_ms, now_iso),
            )

            status = row["status"]
            tests_passed = bool(row["tests_passed"])
            completed_at = row["completed_at"]
            sr_reps = row["sr_repetitions"]
            sr_interval = row["sr_interval_days"]
            sr_ef = row["sr_ease_factor"]
            next_review_at = row["next_review_at"]

            if status == "not_started":
                status = "in_progress"

            if mode == "test" and passed:
                status = "completed"
                tests_passed = True
                if completed_at is None:
                    completed_at = now_iso
                # Schedule first SM-2 review interval (+1 day) if not yet scheduled
                if sr_reps == 0:
                    sr_reps = 1
                    sr_interval = 1
                    next_review_at = to_iso(now + timedelta(days=1))

            conn.execute(
                """
                UPDATE lesson_progress
                SET saved_code = ?,
                    status = ?,
                    tests_passed = ?,
                    completed_at = ?,
                    last_run_at = ?,
                    sr_repetitions = ?,
                    sr_interval_days = ?,
                    sr_ease_factor = ?,
                    next_review_at = ?,
                    updated_at = ?
                WHERE lesson_id = ?
                """,
                (
                    code,
                    status,
                    int(tests_passed),
                    completed_at,
                    now_iso,
                    sr_reps,
                    sr_interval,
                    sr_ef,
                    next_review_at,
                    now_iso,
                    lesson_id,
                ),
            )
            updated = conn.execute(
                "SELECT * FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)
            ).fetchone()
        return self._row_to_progress(updated, lesson_id)

    def increment_hints_revealed(self, lesson_id: str, total_hints: int) -> LessonProgress:
        now_iso = to_iso(utc_now())
        with self.connect() as conn:
            row = self._ensure_row(conn, lesson_id)
            next_count = min(total_hints, row["hints_revealed"] + 1)
            next_status = "in_progress" if row["status"] == "not_started" else row["status"]
            conn.execute(
                """
                UPDATE lesson_progress
                SET hints_revealed = ?, status = ?, updated_at = ?
                WHERE lesson_id = ?
                """,
                (next_count, next_status, now_iso, lesson_id),
            )
            updated = conn.execute(
                "SELECT * FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)
            ).fetchone()
        return self._row_to_progress(updated, lesson_id)

    def record_review(self, lesson_id: str, quality: str) -> LessonProgress:
        """Apply SM-2 spaced-repetition update based on learner confidence."""
        quality_scores = {"again": 1, "hard": 3, "good": 4, "easy": 5}
        q = quality_scores[quality]
        now = utc_now()
        now_iso = to_iso(now)

        with self.connect() as conn:
            row = self._ensure_row(conn, lesson_id)
            reps = int(row["sr_repetitions"])
            interval = int(row["sr_interval_days"])
            ef = float(row["sr_ease_factor"])

            if q < 3:
                reps = 0
                interval = 1
            else:
                reps += 1
                if reps == 1:
                    interval = 1
                elif reps == 2:
                    interval = 6
                else:
                    interval = max(1, round(interval * ef))
                if quality == "hard":
                    interval = max(1, round(interval * 0.8))
                elif quality == "easy":
                    interval = max(2, round(interval * 1.3))

            ef = max(1.3, round(ef + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02)), 3))
            next_review_at = to_iso(now + timedelta(days=interval))

            conn.execute(
                """
                UPDATE lesson_progress
                SET sr_repetitions = ?,
                    sr_interval_days = ?,
                    sr_ease_factor = ?,
                    next_review_at = ?,
                    updated_at = ?
                WHERE lesson_id = ?
                """,
                (reps, interval, ef, next_review_at, now_iso, lesson_id),
            )
            updated = conn.execute(
                "SELECT * FROM lesson_progress WHERE lesson_id = ?", (lesson_id,)
            ).fetchone()
        return self._row_to_progress(updated, lesson_id)

    def _row_to_drill_progress(self, row: sqlite3.Row | None, drill_id: str) -> DrillProgress:
        if row is None:
            return DrillProgress(drill_id=drill_id)
        return DrillProgress(
            drill_id=row["drill_id"],
            solved=bool(row["solved"]),
            saved_code=row["saved_code"],
            updated_at=row["updated_at"],
        )

    def get_drill_progress(self, drill_id: str) -> DrillProgress:
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM drill_progress WHERE drill_id = ?", (drill_id,)
            ).fetchone()
        return self._row_to_drill_progress(row, drill_id)

    def get_all_drill_progress(self) -> dict[str, DrillProgress]:
        with self.connect() as conn:
            rows = conn.execute("SELECT * FROM drill_progress").fetchall()
        return {
            row["drill_id"]: self._row_to_drill_progress(row, row["drill_id"])
            for row in rows
        }

    def save_drill_draft(self, drill_id: str, code: str) -> DrillProgress:
        now_iso = to_iso(utc_now())
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO drill_progress (drill_id, solved, saved_code, updated_at)
                VALUES (?, 0, ?, ?)
                ON CONFLICT(drill_id) DO UPDATE SET
                    saved_code = excluded.saved_code,
                    updated_at = excluded.updated_at
                """,
                (drill_id, code, now_iso),
            )
            row = conn.execute(
                "SELECT * FROM drill_progress WHERE drill_id = ?", (drill_id,)
            ).fetchone()
        return self._row_to_drill_progress(row, drill_id)

    def set_drill_solved(self, drill_id: str, solved: bool) -> DrillProgress:
        now_iso = to_iso(utc_now())
        with self.connect() as conn:
            conn.execute(
                """
                INSERT INTO drill_progress (drill_id, solved, saved_code, updated_at)
                VALUES (?, ?, NULL, ?)
                ON CONFLICT(drill_id) DO UPDATE SET
                    solved = excluded.solved,
                    updated_at = excluded.updated_at
                """,
                (drill_id, int(solved), now_iso),
            )
            row = conn.execute(
                "SELECT * FROM drill_progress WHERE drill_id = ?", (drill_id,)
            ).fetchone()
        return self._row_to_drill_progress(row, drill_id)


db = LabDatabase(DB_PATH)
