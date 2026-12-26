import type {
  CurriculumResponse,
  DrillCategory,
  DrillDetail,
  DrillExecuteResponse,
  DrillListResponse,
  DrillProgress,
  DrillSummary,
  ExecuteResponse,
  ExternalResource,
  HealthResponse,
  HintResponse,
  LanguageBridgeItem,
  LessonDetail,
  LessonProgress,
  LessonSummary,
  ModuleWithLessons,
  PredictQuiz,
  PredictSubmitResponse,
  ReferenceHubResponse,
  SourceRef,
  TrackWithLessons,
} from "../types/api";
import { pyodideRuntime } from "./pyodideRuntime";

interface RawTrackModule {
  id: string;
  title: string;
  description: string;
  order: number;
}

interface RawTrack {
  id: string;
  title: string;
  short_title: string;
  description: string;
  status: "active" | "stub";
  order: number;
  accent: string;
  modules: RawTrackModule[];
}

interface RawLesson {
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
  hints: string[];
  solution_code: string | null;
  from_other_langs: LanguageBridgeItem[];
  related_drills: string[];
  resources?: ExternalResource[];
}

interface RawDrill {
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
  solution_code: string;
  test_code: string | null;
}

interface StaticBundle {
  generated_at: string;
  tracks: RawTrack[];
  lessons: Record<string, RawLesson>;
  drills: RawDrill[];
  reference?: ReferenceHubResponse;
}

const LESSON_STORAGE_KEY = "py_ml_lab_demo_lessons_v1";
const DRILL_STORAGE_KEY = "py_ml_lab_demo_drills_v1";

const memoryStore: Record<string, string> = {};

function readJsonStore<T>(key: string, fallback: T): T {
  try {
    const raw = window.localStorage.getItem(key) ?? memoryStore[key];
    return raw ? (JSON.parse(raw) as T) : fallback;
  } catch {
    return memoryStore[key] ? (JSON.parse(memoryStore[key]) as T) : fallback;
  }
}

function writeJsonStore(key: string, value: unknown): void {
  const serialized = JSON.stringify(value);
  memoryStore[key] = serialized;
  try {
    window.localStorage.setItem(key, serialized);
  } catch {
    // Private browsing or quota full — keep in-memory fallback
  }
}

export function resetStaticDemoProgress(): void {
  delete memoryStore[LESSON_STORAGE_KEY];
  delete memoryStore[DRILL_STORAGE_KEY];
  try {
    window.localStorage.removeItem(LESSON_STORAGE_KEY);
    window.localStorage.removeItem(DRILL_STORAGE_KEY);
  } catch {
    // ignore
  }
}

let bundlePromise: Promise<StaticBundle> | null = null;

function getBundleUrl(): string {
  const base = import.meta.env.BASE_URL || "/";
  const resolved = new URL(base, window.location.href).href;
  return `${resolved.endsWith("/") ? resolved : `${resolved}/`}demo-data/bundle.json`;
}

async function loadBundle(): Promise<StaticBundle> {
  if (!bundlePromise) {
    bundlePromise = fetch(getBundleUrl()).then(async (res) => {
      if (!res.ok) {
        throw new Error(`Failed to load static curriculum bundle (HTTP ${res.status})`);
      }
      const data = (await res.json()) as StaticBundle;
      // Quietly boot Pyodide in the background while the user reads the first lesson
      pyodideRuntime.warmUp();
      return data;
    });
    bundlePromise.catch(() => {
      bundlePromise = null;
    });
  }
  return bundlePromise;
}

function defaultLessonProgress(lessonId: string): LessonProgress {
  return {
    lesson_id: lessonId,
    status: "not_started",
    saved_code: null,
    predict_selected_index: null,
    predict_correct: null,
    predict_attempts: 0,
    tests_passed: false,
    hints_revealed: 0,
    completed_at: null,
    last_run_at: null,
    sr_repetitions: 0,
    sr_interval_days: 0,
    sr_ease_factor: 2.5,
    next_review_at: null,
    is_due_for_review: false,
  };
}

function computeIsDue(nextReviewAt: string | null): boolean {
  if (!nextReviewAt) return false;
  const ts = Date.parse(nextReviewAt);
  return !Number.isNaN(ts) && ts <= Date.now();
}

function getAllLessonProgress(): Record<string, LessonProgress> {
  const stored = readJsonStore<Record<string, LessonProgress>>(LESSON_STORAGE_KEY, {});
  const out: Record<string, LessonProgress> = {};
  for (const [id, prog] of Object.entries(stored)) {
    out[id] = {
      ...defaultLessonProgress(id),
      ...prog,
      lesson_id: id,
      is_due_for_review: computeIsDue(prog.next_review_at),
    };
  }
  return out;
}

function getLessonProgress(lessonId: string): LessonProgress {
  const all = getAllLessonProgress();
  return all[lessonId] ?? defaultLessonProgress(lessonId);
}

function saveLessonProgress(prog: LessonProgress): LessonProgress {
  const all = getAllLessonProgress();
  const normalized: LessonProgress = {
    ...prog,
    is_due_for_review: computeIsDue(prog.next_review_at),
  };
  all[prog.lesson_id] = normalized;
  writeJsonStore(LESSON_STORAGE_KEY, all);
  return normalized;
}

function defaultDrillProgress(drillId: string): DrillProgress {
  return {
    drill_id: drillId,
    solved: false,
    saved_code: null,
    updated_at: null,
  };
}

function getAllDrillProgress(): Record<string, DrillProgress> {
  const stored = readJsonStore<Record<string, DrillProgress>>(DRILL_STORAGE_KEY, {});
  const out: Record<string, DrillProgress> = {};
  for (const [id, prog] of Object.entries(stored)) {
    out[id] = { ...defaultDrillProgress(id), ...prog, drill_id: id };
  }
  return out;
}

function getDrillProgress(drillId: string): DrillProgress {
  const all = getAllDrillProgress();
  return all[drillId] ?? defaultDrillProgress(drillId);
}

function saveDrillProgress(prog: DrillProgress): DrillProgress {
  const all = getAllDrillProgress();
  all[prog.drill_id] = prog;
  writeJsonStore(DRILL_STORAGE_KEY, all);
  return prog;
}

function addDaysIso(days: number): string {
  const d = new Date(Date.now() + days * 24 * 60 * 60 * 1000);
  return d.toISOString();
}

export const staticApi = {
  getHealth: async (): Promise<HealthResponse> => {
    const st = pyodideRuntime.getStatus();
    return {
      status: "ok",
      python_version: st.pythonVersion,
      venv_python: "pyodide-wasm",
      timeout_seconds: 15,
    };
  },

  getCurriculum: async (): Promise<CurriculumResponse> => {
    const bundle = await loadBundle();
    const progressMap = getAllLessonProgress();

    const lessonsByTrack: Record<string, RawLesson[]> = {};
    for (const lesson of Object.values(bundle.lessons)) {
      (lessonsByTrack[lesson.track] ??= []).push(lesson);
    }

    const trackViews: TrackWithLessons[] = [];
    let grandTotal = 0;
    let grandCompleted = 0;
    let grandDue = 0;

    const sortedTracks = [...bundle.tracks].sort((a, b) => a.order - b.order);
    for (const track of sortedTracks) {
      const trackLessons = lessonsByTrack[track.id] ?? [];
      const moduleLookup: Record<string, RawTrackModule> = {};
      const grouped: Record<string, RawLesson[]> = {};

      for (const mod of track.modules) {
        moduleLookup[mod.id] = mod;
        grouped[mod.id] = [];
      }
      for (const lesson of trackLessons) {
        const modId = lesson.module || "general";
        if (!grouped[modId]) {
          moduleLookup[modId] = {
            id: modId,
            title: modId
              .replace(/[-_]/g, " ")
              .replace(/\b\w/g, (c) => c.toUpperCase()),
            description: "",
            order: 99,
          };
          grouped[modId] = [];
        }
        grouped[modId].push(lesson);
      }

      const moduleViews: ModuleWithLessons[] = [];
      let trackTotal = 0;
      let trackCompleted = 0;
      let trackDue = 0;

      const sortedMods = Object.values(moduleLookup).sort((a, b) => a.order - b.order);
      for (const mod of sortedMods) {
        const modLessons = [...(grouped[mod.id] ?? [])].sort(
          (a, b) => a.order - b.order || a.id.localeCompare(b.id)
        );
        const summaries: LessonSummary[] = modLessons.map((lesson) => {
          const prog = progressMap[lesson.id] ?? defaultLessonProgress(lesson.id);
          trackTotal += 1;
          if (prog.status === "completed") trackCompleted += 1;
          if (prog.is_due_for_review) trackDue += 1;
          return {
            id: lesson.id,
            track: lesson.track,
            module: mod.id,
            order: lesson.order,
            title: lesson.title,
            source_ref: lesson.source_ref,
            estimated_minutes: lesson.estimated_minutes,
            progress: prog,
          };
        });

        moduleViews.push({
          id: mod.id,
          title: mod.title,
          description: mod.description,
          order: mod.order,
          lessons: summaries,
        });
      }

      trackViews.push({
        id: track.id,
        title: track.title,
        short_title: track.short_title,
        description: track.description,
        status: trackTotal > 0 ? "active" : track.status,
        order: track.order,
        accent: track.accent,
        total_lessons: trackTotal,
        completed_lessons: trackCompleted,
        due_reviews: trackDue,
        modules: moduleViews,
      });

      grandTotal += trackTotal;
      grandCompleted += trackCompleted;
      grandDue += trackDue;
    }

    return {
      tracks: trackViews,
      total_lessons: grandTotal,
      completed_lessons: grandCompleted,
      due_reviews: grandDue,
    };
  },

  getLesson: async (lessonId: string): Promise<LessonDetail> => {
    const bundle = await loadBundle();
    const lesson = bundle.lessons[lessonId];
    if (!lesson) {
      throw new Error(`Lesson '${lessonId}' not found.`);
    }
    const progress = getLessonProgress(lessonId);
    const revealedHints = lesson.hints.slice(0, progress.hints_revealed);
    return {
      id: lesson.id,
      track: lesson.track,
      module: lesson.module,
      order: lesson.order,
      title: lesson.title,
      source_ref: lesson.source_ref,
      estimated_minutes: lesson.estimated_minutes,
      mechanism_md: lesson.mechanism_md,
      predict_quiz: lesson.predict_quiz,
      starter_code: lesson.starter_code,
      test_code: lesson.test_code,
      total_hints: lesson.hints.length,
      revealed_hints: revealedHints,
      has_solution: Boolean(lesson.solution_code),
      from_other_langs: lesson.from_other_langs,
      related_drills: lesson.related_drills,
      resources: lesson.resources ?? [],
      progress,
    };
  },

  saveDraft: async (lessonId: string, code: string): Promise<LessonProgress> => {
    const prog = getLessonProgress(lessonId);
    return saveLessonProgress({
      ...prog,
      saved_code: code,
      status: prog.status === "not_started" ? "in_progress" : prog.status,
    });
  },

  submitPredict: async (
    lessonId: string,
    selectedIndex: number
  ): Promise<PredictSubmitResponse> => {
    const bundle = await loadBundle();
    const lesson = bundle.lessons[lessonId];
    if (!lesson) throw new Error(`Lesson '${lessonId}' not found.`);
    const correct = selectedIndex === lesson.predict_quiz.answer_index;
    const prev = getLessonProgress(lessonId);
    const progress = saveLessonProgress({
      ...prev,
      predict_selected_index: selectedIndex,
      predict_correct: correct,
      predict_attempts: prev.predict_attempts + 1,
      status: prev.status === "not_started" ? "in_progress" : prev.status,
    });
    return {
      correct,
      answer_index: lesson.predict_quiz.answer_index,
      explanation: lesson.predict_quiz.explanation,
      progress,
    };
  },

  executeCode: async (
    lessonId: string,
    code: string,
    mode: "run" | "test"
  ): Promise<ExecuteResponse> => {
    const bundle = await loadBundle();
    const lesson = bundle.lessons[lessonId];
    if (!lesson) throw new Error(`Lesson '${lessonId}' not found.`);

    const result = await pyodideRuntime.execute(
      code,
      mode,
      mode === "test" ? lesson.test_code : ""
    );

    const nowIso = new Date().toISOString();
    const prev = getLessonProgress(lessonId);
    let status = prev.status === "not_started" ? "in_progress" : prev.status;
    let testsPassed = prev.tests_passed;
    let completedAt = prev.completed_at;
    let srReps = prev.sr_repetitions;
    let srInterval = prev.sr_interval_days;
    let nextReviewAt = prev.next_review_at;

    if (mode === "test" && result.all_passed) {
      status = "completed";
      testsPassed = true;
      if (!completedAt) completedAt = nowIso;
      if (srReps === 0) {
        srReps = 1;
        srInterval = 1;
        nextReviewAt = addDaysIso(1);
      }
    }

    const progress = saveLessonProgress({
      ...prev,
      saved_code: code,
      status,
      tests_passed: testsPassed,
      completed_at: completedAt,
      last_run_at: nowIso,
      sr_repetitions: srReps,
      sr_interval_days: srInterval,
      next_review_at: nextReviewAt,
    });

    return { ...result, progress };
  },

  submitReview: async (
    lessonId: string,
    quality: "again" | "hard" | "good" | "easy"
  ): Promise<LessonProgress> => {
    const qualityScores = { again: 1, hard: 3, good: 4, easy: 5 } as const;
    const q = qualityScores[quality];
    const prev = getLessonProgress(lessonId);

    let reps = prev.sr_repetitions;
    let interval = prev.sr_interval_days;
    let ef = prev.sr_ease_factor;

    if (q < 3) {
      reps = 0;
      interval = 1;
    } else {
      reps += 1;
      if (reps === 1) {
        interval = 1;
      } else if (reps === 2) {
        interval = 6;
      } else {
        interval = Math.max(1, Math.round(interval * ef));
      }
      if (quality === "hard") {
        interval = Math.max(1, Math.round(interval * 0.8));
      } else if (quality === "easy") {
        interval = Math.max(2, Math.round(interval * 1.3));
      }
    }

    ef = Math.max(
      1.3,
      Math.round((ef + (0.1 - (5 - q) * (0.08 + (5 - q) * 0.02))) * 1000) / 1000
    );

    return saveLessonProgress({
      ...prev,
      sr_repetitions: reps,
      sr_interval_days: interval,
      sr_ease_factor: ef,
      next_review_at: addDaysIso(interval),
    });
  },

  requestHint: async (
    lessonId: string,
    payload: { action: "reveal_hint" | "reveal_solution" }
  ): Promise<HintResponse> => {
    const bundle = await loadBundle();
    const lesson = bundle.lessons[lessonId];
    if (!lesson) throw new Error(`Lesson '${lessonId}' not found.`);

    const prev = getLessonProgress(lessonId);
    if (payload.action === "reveal_hint") {
      const nextCount = Math.min(lesson.hints.length, prev.hints_revealed + 1);
      const progress = saveLessonProgress({
        ...prev,
        hints_revealed: nextCount,
        status: prev.status === "not_started" ? "in_progress" : prev.status,
      });
      return {
        action: "reveal_hint",
        hints_revealed: progress.hints_revealed,
        total_hints: lesson.hints.length,
        revealed_hints: lesson.hints.slice(0, progress.hints_revealed),
        solution_code: null,
        notice: null,
        progress,
      };
    }

    return {
      action: "reveal_solution",
      hints_revealed: prev.hints_revealed,
      total_hints: lesson.hints.length,
      revealed_hints: lesson.hints.slice(0, prev.hints_revealed),
      solution_code: lesson.solution_code,
      notice: lesson.solution_code ? null : "This lesson does not include a bundled solution.",
      progress: prev,
    };
  },

  listDrills: async (): Promise<DrillListResponse> => {
    const bundle = await loadBundle();
    const progressMap = getAllDrillProgress();
    const categories: Record<string, number> = {
      python: 0,
      numpy: 0,
      pandas: 0,
      matplotlib: 0,
      sklearn: 0,
    };
    const topics: string[] = [];
    let solvedCount = 0;

    const summaries: DrillSummary[] = bundle.drills.map((d) => {
      categories[d.category] = (categories[d.category] ?? 0) + 1;
      if (!topics.includes(d.topic)) topics.push(d.topic);
      const solved = Boolean(progressMap[d.id]?.solved);
      if (solved) solvedCount += 1;
      return {
        id: d.id,
        number: d.number,
        title: d.title,
        difficulty: d.difficulty,
        category: d.category,
        topic: d.topic,
        has_tests: Boolean(d.test_code),
        solved,
      };
    });

    return {
      total: summaries.length,
      solved_count: solvedCount,
      categories,
      topics,
      drills: summaries,
    };
  },

  getDrill: async (drillId: string): Promise<DrillDetail> => {
    const bundle = await loadBundle();
    const drill = bundle.drills.find((d) => d.id === drillId);
    if (!drill) throw new Error(`Drill '${drillId}' not found.`);
    return {
      id: drill.id,
      number: drill.number,
      title: drill.title,
      prompt_md: drill.prompt_md,
      difficulty: drill.difficulty,
      category: drill.category,
      topic: drill.topic,
      source: drill.source,
      hint: drill.hint,
      starter_code: drill.starter_code,
      has_tests: Boolean(drill.test_code),
      test_code: drill.test_code,
      progress: getDrillProgress(drill.id),
    };
  },

  saveDrillDraft: async (drillId: string, code: string): Promise<DrillProgress> => {
    const prev = getDrillProgress(drillId);
    return saveDrillProgress({
      ...prev,
      saved_code: code,
      updated_at: new Date().toISOString(),
    });
  },

  setDrillSolved: async (drillId: string, solved: boolean): Promise<DrillProgress> => {
    const prev = getDrillProgress(drillId);
    return saveDrillProgress({
      ...prev,
      solved,
      updated_at: new Date().toISOString(),
    });
  },

  revealDrillSolution: async (
    drillId: string
  ): Promise<{ drill_id: string; solution_code: string }> => {
    const bundle = await loadBundle();
    const drill = bundle.drills.find((d) => d.id === drillId);
    if (!drill) throw new Error(`Drill '${drillId}' not found.`);
    return { drill_id: drill.id, solution_code: drill.solution_code };
  },

  executeDrill: async (
    drillId: string,
    code: string,
    compareReference: boolean
  ): Promise<DrillExecuteResponse> => {
    const bundle = await loadBundle();
    const drill = bundle.drills.find((d) => d.id === drillId);
    if (!drill) throw new Error(`Drill '${drillId}' not found.`);

    let progress = await staticApi.saveDrillDraft(drillId, code);

    if (compareReference && drill.test_code) {
      const userRes = await pyodideRuntime.execute(code, "test", drill.test_code);
      if (userRes.all_passed) {
        progress = await staticApi.setDrillSolved(drillId, true);
      }
      return { user: userRes, reference: null, progress };
    }

    const userRes = await pyodideRuntime.execute(code, "run", "");
    const refRes = compareReference
      ? await pyodideRuntime.execute(drill.solution_code, "run", "")
      : null;

    return { user: userRes, reference: refRes, progress };
  },

  getReferenceHub: async (): Promise<ReferenceHubResponse> => {
    const bundle = await loadBundle();
    return (
      bundle.reference ?? {
        cheatsheets: [],
        decision_tables: [],
        datasets: [],
      }
    );
  },
};
