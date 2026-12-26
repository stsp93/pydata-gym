from __future__ import annotations

from typing import Literal
from pydantic import BaseModel, Field, model_validator


DrillCategoryLiteral = Literal["python", "numpy", "pandas", "matplotlib", "sklearn"]


class SourceRef(BaseModel):
    book: str
    pages: str


class ExternalResource(BaseModel):
    title: str
    url: str
    source: str
    kind: Literal["docs", "tutorial", "cheatsheet", "book"] = "docs"


class PredictQuiz(BaseModel):
    prompt: str
    options: list[str] = Field(min_length=2)
    answer_index: int
    explanation: str

    @model_validator(mode="after")
    def validate_answer_index(self) -> "PredictQuiz":
        if not (0 <= self.answer_index < len(self.options)):
            raise ValueError(
                f"answer_index {self.answer_index} out of range for {len(self.options)} options"
            )
        return self


class LanguageBridgeItem(BaseModel):
    concept: str
    other_lang: str
    python: str
    note: str = ""


class LessonSchema(BaseModel):
    """Canonical lesson JSON schema (matches user specification with optional metadata)."""

    id: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    track: str = Field(min_length=1, pattern=r"^[a-zA-Z0-9_-]+$")
    title: str = Field(min_length=1)
    source_ref: SourceRef | None = None
    mechanism_md: str = Field(min_length=1)
    predict_quiz: PredictQuiz
    starter_code: str
    test_code: str
    hints: list[str] = Field(default_factory=list)

    # Optional additive metadata with safe defaults so minimal JSON files always load
    module: str = "general"
    order: int = 99
    estimated_minutes: int = 15
    solution_code: str | None = None
    from_other_langs: list[LanguageBridgeItem] = Field(default_factory=list)
    related_drills: list[str] = Field(default_factory=list)
    resources: list[ExternalResource] = Field(default_factory=list)


class TrackModuleSchema(BaseModel):
    id: str
    title: str
    description: str = ""
    order: int = 1


class TrackSchema(BaseModel):
    id: str
    title: str
    short_title: str
    description: str
    status: Literal["active", "stub"] = "stub"
    order: int = 1
    accent: str = "emerald"
    modules: list[TrackModuleSchema] = Field(default_factory=list)


class LessonProgress(BaseModel):
    lesson_id: str
    status: Literal["not_started", "in_progress", "completed"] = "not_started"
    saved_code: str | None = None
    predict_selected_index: int | None = None
    predict_correct: bool | None = None
    predict_attempts: int = 0
    tests_passed: bool = False
    hints_revealed: int = 0
    completed_at: str | None = None
    last_run_at: str | None = None
    sr_repetitions: int = 0
    sr_interval_days: int = 0
    sr_ease_factor: float = 2.5
    next_review_at: str | None = None
    is_due_for_review: bool = False


class LessonSummary(BaseModel):
    id: str
    track: str
    module: str
    order: int
    title: str
    source_ref: SourceRef | None = None
    estimated_minutes: int
    progress: LessonProgress


class ModuleWithLessons(BaseModel):
    id: str
    title: str
    description: str
    order: int
    lessons: list[LessonSummary]


class TrackWithLessons(BaseModel):
    id: str
    title: str
    short_title: str
    description: str
    status: Literal["active", "stub"]
    order: int
    accent: str
    total_lessons: int
    completed_lessons: int
    due_reviews: int
    modules: list[ModuleWithLessons]


class CurriculumResponse(BaseModel):
    tracks: list[TrackWithLessons]
    total_lessons: int
    completed_lessons: int
    due_reviews: int


class LessonDetailResponse(BaseModel):
    id: str
    track: str
    module: str
    order: int
    title: str
    source_ref: SourceRef | None = None
    estimated_minutes: int
    mechanism_md: str
    predict_quiz: PredictQuiz
    starter_code: str
    test_code: str
    total_hints: int
    revealed_hints: list[str]
    has_solution: bool
    from_other_langs: list[LanguageBridgeItem] = Field(default_factory=list)
    related_drills: list[str] = Field(default_factory=list)
    resources: list[ExternalResource] = Field(default_factory=list)
    progress: LessonProgress


class DraftSaveRequest(BaseModel):
    code: str


class PredictSubmitRequest(BaseModel):
    selected_index: int


class PredictSubmitResponse(BaseModel):
    correct: bool
    answer_index: int
    explanation: str
    progress: LessonProgress


class ExecuteRequest(BaseModel):
    code: str
    mode: Literal["run", "test"] = "run"


class TestCaseResult(BaseModel):
    name: str
    passed: bool
    message: str = ""
    line: int | None = None


class FigureResult(BaseModel):
    name: str
    data_url: str


class ExecuteResponse(BaseModel):
    mode: Literal["run", "test"]
    success: bool
    all_passed: bool = False
    timed_out: bool = False
    exit_code: int = 0
    duration_ms: int = 0
    stdout: str = ""
    stderr: str = ""
    tests: list[TestCaseResult] = Field(default_factory=list)
    figures: list[FigureResult] = Field(default_factory=list)
    progress: LessonProgress | None = None


class ReviewSubmitRequest(BaseModel):
    quality: Literal["again", "hard", "good", "easy"]


class HintRequest(BaseModel):
    action: Literal["reveal_hint", "reveal_solution"]


class HintResponse(BaseModel):
    action: Literal["reveal_hint", "reveal_solution"]
    hints_revealed: int
    total_hints: int
    revealed_hints: list[str] = Field(default_factory=list)
    solution_code: str | None = None
    notice: str | None = None
    progress: LessonProgress


class SaveLessonRequest(BaseModel):
    lesson: LessonSchema
    overwrite: bool = False


class SaveLessonResponse(BaseModel):
    saved_path: str
    lesson_id: str
    track: str


class DrillSchema(BaseModel):
    id: str
    number: int
    title: str
    prompt_md: str
    difficulty: int = Field(ge=1, le=3)
    category: DrillCategoryLiteral = "numpy"
    topic: str
    source: str = "NumPy 100 Exercises"
    hint: str
    starter_code: str
    solution_code: str
    test_code: str | None = None


class DrillProgress(BaseModel):
    drill_id: str
    solved: bool = False
    saved_code: str | None = None
    updated_at: str | None = None


class DrillSummary(BaseModel):
    id: str
    number: int
    title: str
    difficulty: int
    category: DrillCategoryLiteral = "numpy"
    topic: str
    has_tests: bool = False
    solved: bool


class DrillListResponse(BaseModel):
    total: int
    solved_count: int
    categories: dict[str, int] = Field(default_factory=dict)
    topics: list[str]
    drills: list[DrillSummary]


class DrillDetailResponse(BaseModel):
    id: str
    number: int
    title: str
    prompt_md: str
    difficulty: int
    category: DrillCategoryLiteral = "numpy"
    topic: str
    source: str = "NumPy 100 Exercises"
    hint: str
    starter_code: str
    has_tests: bool = False
    test_code: str | None = None
    progress: DrillProgress


class DrillExecuteRequest(BaseModel):
    code: str
    compare_reference: bool = False


class DrillExecuteResponse(BaseModel):
    user: ExecuteResponse
    reference: ExecuteResponse | None = None
    progress: DrillProgress


class DrillSolvedRequest(BaseModel):
    solved: bool


class DrillSolutionResponse(BaseModel):
    drill_id: str
    solution_code: str


class CheatSheetItem(BaseModel):
    id: str
    category: DrillCategoryLiteral
    title: str
    subtitle: str = ""
    symptom_tags: list[str] = Field(default_factory=list)
    summary_md: str
    snippet: str
    related_lessons: list[str] = Field(default_factory=list)
    doc_url: str = ""
    doc_label: str = ""


class DecisionTableSchema(BaseModel):
    id: str
    category: DrillCategoryLiteral
    title: str
    description: str = ""
    headers: list[str]
    rows: list[list[str]]


class DatasetColumnSummary(BaseModel):
    name: str
    dtype: str
    missing_count: int = 0
    sample_values: list[str] = Field(default_factory=list)


class DatasetCatalogItem(BaseModel):
    filename: str
    title: str
    task_type: str
    rows: int
    cols: int
    size_kb: float
    license_source: str
    description: str
    load_snippet: str
    columns: list[DatasetColumnSummary] = Field(default_factory=list)
    preview_rows: list[dict[str, str]] = Field(default_factory=list)
    related_lessons: list[str] = Field(default_factory=list)


class ReferenceHubResponse(BaseModel):
    cheatsheets: list[CheatSheetItem] = Field(default_factory=list)
    decision_tables: list[DecisionTableSchema] = Field(default_factory=list)
    datasets: list[DatasetCatalogItem] = Field(default_factory=list)
