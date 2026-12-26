import type {
  CurriculumResponse,
  DrillDetail,
  DrillExecuteResponse,
  DrillListResponse,
  DrillProgress,
  ExecuteResponse,
  HealthResponse,
  HintResponse,
  LessonDetail,
  LessonProgress,
  PredictSubmitResponse,
  ReferenceHubResponse,
} from "../types/api";
import { staticApi } from "./staticClient";

export const IS_STATIC_DEMO = import.meta.env.VITE_STATIC_DEMO === "true";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(init?.headers ?? {}) },
    ...init,
  });
  if (!res.ok) {
    let detail = `HTTP ${res.status}`;
    try {
      const body = await res.json();
      if (typeof body.detail === "string") {
        detail = body.detail;
      } else if (Array.isArray(body.detail)) {
        detail = body.detail
          .map((d: { msg?: string; loc?: string[] }) => `${(d.loc ?? []).join(".")}: ${d.msg ?? ""}`)
          .join("; ");
      }
    } catch {
      // ignore non-json error body
    }
    throw new Error(detail);
  }
  return res.json() as Promise<T>;
}

const httpApi = {
  getHealth: () => request<HealthResponse>("/api/health"),

  getCurriculum: () => request<CurriculumResponse>("/api/curriculum"),

  getLesson: (lessonId: string) =>
    request<LessonDetail>(`/api/lessons/${encodeURIComponent(lessonId)}`),

  saveDraft: (lessonId: string, code: string) =>
    request<LessonProgress>(`/api/lessons/${encodeURIComponent(lessonId)}/draft`, {
      method: "PUT",
      body: JSON.stringify({ code }),
    }),

  submitPredict: (lessonId: string, selectedIndex: number) =>
    request<PredictSubmitResponse>(`/api/lessons/${encodeURIComponent(lessonId)}/predict`, {
      method: "POST",
      body: JSON.stringify({ selected_index: selectedIndex }),
    }),

  executeCode: (lessonId: string, code: string, mode: "run" | "test") =>
    request<ExecuteResponse>(`/api/lessons/${encodeURIComponent(lessonId)}/execute`, {
      method: "POST",
      body: JSON.stringify({ code, mode }),
    }),

  submitReview: (lessonId: string, quality: "again" | "hard" | "good" | "easy") =>
    request<LessonProgress>(`/api/lessons/${encodeURIComponent(lessonId)}/review`, {
      method: "POST",
      body: JSON.stringify({ quality }),
    }),

  requestHint: (
    lessonId: string,
    payload: {
      action: "reveal_hint" | "reveal_solution";
    }
  ) =>
    request<HintResponse>(`/api/lessons/${encodeURIComponent(lessonId)}/hints`, {
      method: "POST",
      body: JSON.stringify(payload),
    }),

  listDrills: () => request<DrillListResponse>("/api/drills"),

  getDrill: (drillId: string) =>
    request<DrillDetail>(`/api/drills/${encodeURIComponent(drillId)}`),

  saveDrillDraft: (drillId: string, code: string) =>
    request<DrillProgress>(`/api/drills/${encodeURIComponent(drillId)}/draft`, {
      method: "PUT",
      body: JSON.stringify({ code }),
    }),

  setDrillSolved: (drillId: string, solved: boolean) =>
    request<DrillProgress>(`/api/drills/${encodeURIComponent(drillId)}/solved`, {
      method: "POST",
      body: JSON.stringify({ solved }),
    }),

  revealDrillSolution: (drillId: string) =>
    request<{ drill_id: string; solution_code: string }>(
      `/api/drills/${encodeURIComponent(drillId)}/solution`,
      { method: "POST" }
    ),

  executeDrill: (drillId: string, code: string, compareReference: boolean) =>
    request<DrillExecuteResponse>(`/api/drills/${encodeURIComponent(drillId)}/execute`, {
      method: "POST",
      body: JSON.stringify({ code, compare_reference: compareReference }),
    }),

  getReferenceHub: () => request<ReferenceHubResponse>("/api/reference"),
};

export const api = IS_STATIC_DEMO ? staticApi : httpApi;
