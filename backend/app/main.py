from __future__ import annotations

import asyncio
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from . import curriculum as curriculum_service
from . import drills as drills_service
from . import executor as executor_service
from . import reference as reference_service
from .config import CURRICULUM_DIR, DATA_DIR, DATASETS_DIR, EXECUTION_TIMEOUT_SECONDS, get_venv_python
from .db import LabDatabase, db as default_db
from .models import (
    CurriculumResponse,
    DraftSaveRequest,
    DrillDetailResponse,
    DrillExecuteRequest,
    DrillExecuteResponse,
    DrillListResponse,
    DrillProgress,
    DrillSolutionResponse,
    DrillSolvedRequest,
    ExecuteRequest,
    ExecuteResponse,
    HintRequest,
    HintResponse,
    LessonDetailResponse,
    LessonProgress,
    PredictSubmitRequest,
    PredictSubmitResponse,
    ReferenceHubResponse,
    ReviewSubmitRequest,
    SaveLessonRequest,
    SaveLessonResponse,
)


def create_app(
    database: LabDatabase | None = None,
    curriculum_dir: Path | None = None,
    drills_path: Path | None = None,
    datasets_dir: Path | None = None,
) -> FastAPI:
    active_db = database or default_db
    active_curriculum_dir = curriculum_dir or CURRICULUM_DIR
    active_drills_path = drills_path or active_curriculum_dir
    active_datasets_dir = datasets_dir or DATASETS_DIR

    @asynccontextmanager
    async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
        active_db.init_db()
        mpl_cache = DATA_DIR / ".mplconfig"
        mpl_cache.mkdir(parents=True, exist_ok=True)
        if not list(mpl_cache.glob("fontlist-*.json")):
            import os
            import subprocess

            env = {**os.environ, "MPLBACKEND": "Agg", "MPLCONFIGDIR": str(mpl_cache)}
            subprocess.Popen(
                [str(get_venv_python()), "-c", "import matplotlib.pyplot"],
                env=env,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        yield

    app = FastAPI(
        title="Python for ML API",
        version="0.1.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://127.0.0.1:5173",
            "http://localhost:4173",
            "http://127.0.0.1:4173",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/api/health")
    def health() -> dict:
        return {
            "status": "ok",
            "python_version": sys.version.split()[0],
            "venv_python": str(get_venv_python()),
            "timeout_seconds": EXECUTION_TIMEOUT_SECONDS,
        }

    @app.get("/api/curriculum", response_model=CurriculumResponse)
    def get_curriculum() -> CurriculumResponse:
        progress_map = active_db.get_all_progress()
        return curriculum_service.build_curriculum_tree(progress_map, active_curriculum_dir)

    @app.get("/api/lessons/{lesson_id}", response_model=LessonDetailResponse)
    def get_lesson(lesson_id: str) -> LessonDetailResponse:
        lesson = curriculum_service.get_lesson_by_id(lesson_id, active_curriculum_dir)
        if lesson is None:
            raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")
        progress = active_db.get_progress(lesson_id)
        revealed = lesson.hints[: progress.hints_revealed]
        return LessonDetailResponse(
            id=lesson.id,
            track=lesson.track,
            module=lesson.module,
            order=lesson.order,
            title=lesson.title,
            source_ref=lesson.source_ref,
            estimated_minutes=lesson.estimated_minutes,
            mechanism_md=lesson.mechanism_md,
            predict_quiz=lesson.predict_quiz,
            starter_code=lesson.starter_code,
            test_code=lesson.test_code,
            total_hints=len(lesson.hints),
            revealed_hints=revealed,
            has_solution=bool(lesson.solution_code),
            from_other_langs=lesson.from_other_langs,
            related_drills=lesson.related_drills,
            resources=lesson.resources,
            progress=progress,
        )

    @app.put("/api/lessons/{lesson_id}/draft", response_model=LessonProgress)
    def save_draft(lesson_id: str, req: DraftSaveRequest) -> LessonProgress:
        lesson = curriculum_service.get_lesson_by_id(lesson_id, active_curriculum_dir)
        if lesson is None:
            raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")
        return active_db.save_draft(lesson_id, req.code)

    @app.post("/api/lessons/{lesson_id}/predict", response_model=PredictSubmitResponse)
    def submit_predict(lesson_id: str, req: PredictSubmitRequest) -> PredictSubmitResponse:
        lesson = curriculum_service.get_lesson_by_id(lesson_id, active_curriculum_dir)
        if lesson is None:
            raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")
        if not (0 <= req.selected_index < len(lesson.predict_quiz.options)):
            raise HTTPException(status_code=400, detail="Selected option index out of range.")
        correct = req.selected_index == lesson.predict_quiz.answer_index
        progress = active_db.record_predict_attempt(lesson_id, req.selected_index, correct)
        return PredictSubmitResponse(
            correct=correct,
            answer_index=lesson.predict_quiz.answer_index,
            explanation=lesson.predict_quiz.explanation,
            progress=progress,
        )

    @app.post("/api/lessons/{lesson_id}/execute", response_model=ExecuteResponse)
    async def execute_lesson_code(lesson_id: str, req: ExecuteRequest) -> ExecuteResponse:
        lesson = curriculum_service.get_lesson_by_id(lesson_id, active_curriculum_dir)
        if lesson is None:
            raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")
        result = await asyncio.to_thread(
            executor_service.execute_python,
            req.code,
            req.mode,
            lesson.test_code if req.mode == "test" else "",
        )
        progress = active_db.record_execution(
            lesson_id=lesson_id,
            code=req.code,
            mode=req.mode,
            passed=result.all_passed if req.mode == "test" else result.success,
            duration_ms=result.duration_ms,
        )
        result.progress = progress
        return result

    @app.post("/api/lessons/{lesson_id}/review", response_model=LessonProgress)
    def submit_review(lesson_id: str, req: ReviewSubmitRequest) -> LessonProgress:
        lesson = curriculum_service.get_lesson_by_id(lesson_id, active_curriculum_dir)
        if lesson is None:
            raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")
        return active_db.record_review(lesson_id, req.quality)

    @app.post("/api/lessons/{lesson_id}/hints", response_model=HintResponse)
    def request_hint(lesson_id: str, req: HintRequest) -> HintResponse:
        lesson = curriculum_service.get_lesson_by_id(lesson_id, active_curriculum_dir)
        if lesson is None:
            raise HTTPException(status_code=404, detail=f"Lesson '{lesson_id}' not found.")

        if req.action == "reveal_hint":
            progress = active_db.increment_hints_revealed(lesson_id, len(lesson.hints))
            revealed = lesson.hints[: progress.hints_revealed]
            return HintResponse(
                action="reveal_hint",
                hints_revealed=progress.hints_revealed,
                total_hints=len(lesson.hints),
                revealed_hints=revealed,
                progress=progress,
            )

        progress = active_db.get_progress(lesson_id)
        revealed = lesson.hints[: progress.hints_revealed]
        return HintResponse(
            action="reveal_solution",
            hints_revealed=progress.hints_revealed,
            total_hints=len(lesson.hints),
            revealed_hints=revealed,
            solution_code=lesson.solution_code,
            notice=None if lesson.solution_code else "This lesson does not include a bundled solution.",
            progress=progress,
        )

    @app.post("/api/curriculum/lessons", response_model=SaveLessonResponse)
    def create_curriculum_lesson(req: SaveLessonRequest) -> SaveLessonResponse:
        try:
            saved = curriculum_service.save_lesson_file(
                req.lesson,
                overwrite=req.overwrite,
                curriculum_dir=active_curriculum_dir,
            )
        except FileExistsError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
        return SaveLessonResponse(
            saved_path=str(saved),
            lesson_id=req.lesson.id,
            track=req.lesson.track,
        )

    # --- NumPy 100 Drill Gym Endpoints ---

    @app.get("/api/drills", response_model=DrillListResponse)
    def list_drills() -> DrillListResponse:
        progress_map = active_db.get_all_drill_progress()
        return drills_service.build_drill_list(progress_map, active_drills_path)

    @app.get("/api/drills/{drill_id}", response_model=DrillDetailResponse)
    def get_drill(drill_id: str) -> DrillDetailResponse:
        drill = drills_service.get_drill_by_id(drill_id, active_drills_path)
        if drill is None:
            raise HTTPException(status_code=404, detail=f"Drill '{drill_id}' not found.")
        progress = active_db.get_drill_progress(drill_id)
        return DrillDetailResponse(
            id=drill.id,
            number=drill.number,
            title=drill.title,
            prompt_md=drill.prompt_md,
            difficulty=drill.difficulty,
            category=drill.category,
            topic=drill.topic,
            source=drill.source,
            hint=drill.hint,
            starter_code=drill.starter_code,
            has_tests=bool(drill.test_code),
            test_code=drill.test_code,
            progress=progress,
        )

    @app.put("/api/drills/{drill_id}/draft", response_model=DrillProgress)
    def save_drill_draft(drill_id: str, req: DraftSaveRequest) -> DrillProgress:
        drill = drills_service.get_drill_by_id(drill_id, active_drills_path)
        if drill is None:
            raise HTTPException(status_code=404, detail=f"Drill '{drill_id}' not found.")
        return active_db.save_drill_draft(drill_id, req.code)

    @app.post("/api/drills/{drill_id}/solved", response_model=DrillProgress)
    def set_drill_solved(drill_id: str, req: DrillSolvedRequest) -> DrillProgress:
        drill = drills_service.get_drill_by_id(drill_id, active_drills_path)
        if drill is None:
            raise HTTPException(status_code=404, detail=f"Drill '{drill_id}' not found.")
        return active_db.set_drill_solved(drill_id, req.solved)

    @app.post("/api/drills/{drill_id}/solution", response_model=DrillSolutionResponse)
    def reveal_drill_solution(drill_id: str) -> DrillSolutionResponse:
        drill = drills_service.get_drill_by_id(drill_id, active_drills_path)
        if drill is None:
            raise HTTPException(status_code=404, detail=f"Drill '{drill_id}' not found.")
        return DrillSolutionResponse(drill_id=drill.id, solution_code=drill.solution_code)

    @app.post("/api/drills/{drill_id}/execute", response_model=DrillExecuteResponse)
    async def execute_drill(drill_id: str, req: DrillExecuteRequest) -> DrillExecuteResponse:
        drill = drills_service.get_drill_by_id(drill_id, active_drills_path)
        if drill is None:
            raise HTTPException(status_code=404, detail=f"Drill '{drill_id}' not found.")
        progress = active_db.save_drill_draft(drill_id, req.code)

        if req.compare_reference and drill.test_code:
            user_res = await asyncio.to_thread(
                executor_service.execute_python, req.code, "test", drill.test_code
            )
            if user_res.all_passed:
                progress = active_db.set_drill_solved(drill_id, True)
            return DrillExecuteResponse(user=user_res, reference=None, progress=progress)

        user_res = await asyncio.to_thread(executor_service.execute_python, req.code, "run", "")
        ref_res = None
        if req.compare_reference:
            ref_res = await asyncio.to_thread(
                executor_service.execute_python, drill.solution_code, "run", ""
            )
        return DrillExecuteResponse(user=user_res, reference=ref_res, progress=progress)

    @app.get("/api/reference", response_model=ReferenceHubResponse)
    def get_reference_hub() -> ReferenceHubResponse:
        return reference_service.build_reference_hub(active_curriculum_dir, active_datasets_dir)

    return app


app = create_app()
