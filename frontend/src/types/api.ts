export interface SourceRef {
  book: string;
  pages: string;
}

export interface ExternalResource {
  title: string;
  url: string;
  source: string;
  kind: "docs" | "tutorial" | "cheatsheet" | "book";
}

export interface PredictQuiz {
  prompt: string;
  options: string[];
  answer_index: number;
  explanation: string;
}

export interface LessonProgress {
  lesson_id: string;
  status: "not_started" | "in_progress" | "completed";
  saved_code: string | null;
  predict_selected_index: number | null;
  predict_correct: boolean | null;
  predict_attempts: number;
  tests_passed: boolean;
  hints_revealed: number;
  completed_at: string | null;
  last_run_at: string | null;
  sr_repetitions: number;
  sr_interval_days: number;
  sr_ease_factor: number;
  next_review_at: string | null;
  is_due_for_review: boolean;
}

export interface LessonSummary {
  id: string;
  track: string;
  module: string;
  order: number;
  title: string;
  source_ref?: SourceRef | null;
  estimated_minutes: number;
  progress: LessonProgress;
}

export interface ModuleWithLessons {
  id: string;
  title: string;
  description: string;
  order: number;
  lessons: LessonSummary[];
}

export interface TrackWithLessons {
  id: string;
  title: string;
  short_title: string;
  description: string;
  status: "active" | "stub";
  order: number;
  accent: string;
  total_lessons: number;
  completed_lessons: number;
  due_reviews: number;
  modules: ModuleWithLessons[];
}

export interface CurriculumResponse {
  tracks: TrackWithLessons[];
  total_lessons: number;
  completed_lessons: number;
  due_reviews: number;
}

export interface LanguageBridgeItem {
  concept: string;
  other_lang: string;
  python: string;
  note: string;
}

export interface LessonDetail {
  id: string;
  track: string;
  module: string;
  order: number;
  title: string;
  source_ref?: SourceRef | null;
  estimated_minutes: number;
  mechanism_md: string;
  predict_quiz: PredictQuiz;
  starter_code: string;
  test_code: string;
  total_hints: number;
  revealed_hints: string[];
  has_solution: boolean;
  from_other_langs: LanguageBridgeItem[];
  related_drills: string[];
  resources: ExternalResource[];
  progress: LessonProgress;
}

export interface PredictSubmitResponse {
  correct: boolean;
  answer_index: number;
  explanation: string;
  progress: LessonProgress;
}

export interface TestCaseResult {
  name: string;
  passed: boolean;
  message: string;
  line: number | null;
}

export interface FigureResult {
  name: string;
  data_url: string;
}

export interface ExecuteResponse {
  mode: "run" | "test";
  success: boolean;
  all_passed: boolean;
  timed_out: boolean;
  exit_code: number;
  duration_ms: number;
  stdout: string;
  stderr: string;
  tests: TestCaseResult[];
  figures: FigureResult[];
  progress: LessonProgress | null;
}

export interface HintResponse {
  action: "reveal_hint" | "reveal_solution";
  hints_revealed: number;
  total_hints: number;
  revealed_hints: string[];
  solution_code: string | null;
  notice: string | null;
  progress: LessonProgress;
}

export interface HealthResponse {
  status: string;
  python_version: string;
  venv_python: string;
  timeout_seconds: number;
}

export interface DrillProgress {
  drill_id: string;
  solved: boolean;
  saved_code: string | null;
  updated_at: string | null;
}

export type DrillCategory = "python" | "numpy" | "pandas" | "matplotlib" | "sklearn";

export interface DrillSummary {
  id: string;
  number: number;
  title: string;
  difficulty: number;
  category: DrillCategory;
  topic: string;
  has_tests: boolean;
  solved: boolean;
}

export interface DrillListResponse {
  total: number;
  solved_count: number;
  categories: Record<string, number>;
  topics: string[];
  drills: DrillSummary[];
}

export interface DrillDetail {
  id: string;
  number: number;
  title: string;
  prompt_md: string;
  difficulty: number;
  category: DrillCategory;
  topic: string;
  source: string;
  hint: string;
  starter_code: string;
  has_tests: boolean;
  test_code: string | null;
  progress: DrillProgress;
}

export interface DrillExecuteResponse {
  user: ExecuteResponse;
  reference: ExecuteResponse | null;
  progress: DrillProgress;
}

export interface CheatSheetItem {
  id: string;
  category: DrillCategory;
  title: string;
  subtitle: string;
  symptom_tags: string[];
  summary_md: string;
  snippet: string;
  related_lessons: string[];
  doc_url: string;
  doc_label: string;
}

export interface DecisionTable {
  id: string;
  category: DrillCategory;
  title: string;
  description: string;
  headers: string[];
  rows: string[][];
}

export interface DatasetColumnSummary {
  name: string;
  dtype: string;
  missing_count: number;
  sample_values: string[];
}

export interface DatasetCatalogItem {
  filename: string;
  title: string;
  task_type: string;
  rows: number;
  cols: number;
  size_kb: number;
  license_source: string;
  description: string;
  load_snippet: string;
  columns: DatasetColumnSummary[];
  preview_rows: Record<string, string>[];
  related_lessons: string[];
}

export interface ReferenceHubResponse {
  cheatsheets: CheatSheetItem[];
  decision_tables: DecisionTable[];
  datasets: DatasetCatalogItem[];
}
