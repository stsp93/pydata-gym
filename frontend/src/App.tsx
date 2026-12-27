import { useCallback, useEffect, useMemo, useState } from "react";
import { AlertCircle, Cpu, Loader2, RotateCcw } from "lucide-react";
import { api, IS_STATIC_DEMO } from "./api/client";
import { pyodideRuntime, type PyodideStatus } from "./api/pyodideRuntime";
import { resetStaticDemoProgress } from "./api/staticClient";
import type {
  CurriculumResponse,
  LessonDetail,
  LessonSummary,
  ReferenceHubResponse,
  TrackWithLessons,
} from "./types/api";
import { Sidebar } from "./components/Sidebar";
import { LessonWorkspace } from "./components/LessonWorkspace";
import { NumpyDrillsView } from "./components/NumpyDrillsView";
import { ReferenceHubView } from "./components/ReferenceHubView";
import { TrackStubView } from "./components/TrackStubView";

type ActiveView = "lesson" | "drills" | "reference" | "track_stub";

export default function App() {
  const [curriculum, setCurriculum] = useState<CurriculumResponse | null>(null);
  const [referenceHub, setReferenceHub] = useState<ReferenceHubResponse | null>(null);
  const [activeView, setActiveView] = useState<ActiveView>("lesson");
  const [referenceSubTab, setReferenceSubTab] = useState<"cheatsheets" | "datasets">("cheatsheets");
  const [selectedLessonId, setSelectedLessonId] = useState<string | null>(null);
  const [selectedStubTrackId, setSelectedStubTrackId] = useState<string | null>(null);
  const [selectedDrillId, setSelectedDrillId] = useState<string | null>(null);

  const [drillsSolved, setDrillsSolved] = useState<number>(0);
  const [drillsTotal, setDrillsTotal] = useState<number>(410);

  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [loadingLesson, setLoadingLesson] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [wasmStatus, setWasmStatus] = useState<PyodideStatus>(() => pyodideRuntime.getStatus());

  useEffect(() => {
    if (!IS_STATIC_DEMO) return;
    return pyodideRuntime.subscribe(setWasmStatus);
  }, []);

  const loadCurriculum = useCallback(async () => {
    try {
      const data = await api.getCurriculum();
      setCurriculum(data);
      setError(null);
      return data;
    } catch (err) {
      setError(
        err instanceof Error
          ? IS_STATIC_DEMO
            ? `Failed to load demo curriculum (${err.message}).`
            : `Cannot reach backend API (${err.message}). Make sure FastAPI is running on port 8000.`
          : "Cannot reach backend API."
      );
      return null;
    }
  }, []);

  const loadDrillStats = useCallback(async () => {
    try {
      const d = await api.listDrills();
      setDrillsSolved(d.solved_count);
      setDrillsTotal(d.total);
    } catch {
      // ignore if backend unavailable
    }
  }, []);

  const loadReferenceHub = useCallback(async () => {
    try {
      const hub = await api.getReferenceHub();
      setReferenceHub(hub);
    } catch {
      // ignore if backend unavailable
    }
  }, []);

  const openLesson = useCallback(async (lessonId: string) => {
    setActiveView("lesson");
    setSelectedLessonId(lessonId);
    setSelectedStubTrackId(null);
    setLoadingLesson(true);
    try {
      const detail = await api.getLesson(lessonId);
      setLesson(detail);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load lesson.");
    } finally {
      setLoadingLesson(false);
    }
  }, []);

  useEffect(() => {
    (async () => {
      const [data] = await Promise.all([loadCurriculum(), loadDrillStats(), loadReferenceHub()]);
      if (!data) return;
      const firstLesson = data.tracks
        .flatMap((t) => t.modules)
        .flatMap((m) => m.lessons)[0];
      if (firstLesson) {
        await openLesson(firstLesson.id);
      }
    })();
  }, [loadCurriculum, loadDrillStats, loadReferenceHub, openLesson]);

  const orderedLessons = useMemo<LessonSummary[]>(() => {
    if (!curriculum) return [];
    return curriculum.tracks.flatMap((t) => t.modules).flatMap((m) => m.lessons);
  }, [curriculum]);

  const lessonsById = useMemo<Record<string, LessonSummary>>(() => {
    const map: Record<string, LessonSummary> = {};
    for (const l of orderedLessons) map[l.id] = l;
    return map;
  }, [orderedLessons]);

  const currentLessonIdx = orderedLessons.findIndex((l) => l.id === selectedLessonId);
  const prevLesson = currentLessonIdx > 0 ? orderedLessons[currentLessonIdx - 1] : null;
  const nextLesson =
    currentLessonIdx >= 0 && currentLessonIdx < orderedLessons.length - 1
      ? orderedLessons[currentLessonIdx + 1]
      : null;

  const handleSelectLesson = (summary: LessonSummary) => {
    void openLesson(summary.id);
  };

  const handleSelectStubTrack = (track: TrackWithLessons) => {
    setActiveView("track_stub");
    setSelectedStubTrackId(track.id);
  };

  const handleOpenDrill = (drillId: string) => {
    setSelectedDrillId(drillId);
    setActiveView("drills");
  };

  const handleOpenReference = (subTab: "cheatsheets" | "datasets" = "cheatsheets") => {
    setReferenceSubTab(subTab);
    setActiveView("reference");
  };

  const activeStubTrack = curriculum?.tracks.find((t) => t.id === selectedStubTrackId) ?? null;

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#0b0f14] text-slate-100">
      <Sidebar
        curriculum={curriculum}
        activeView={activeView}
        selectedLessonId={selectedLessonId}
        selectedTrackId={selectedStubTrackId}
        drillsSolved={drillsSolved}
        drillsTotal={drillsTotal}
        onSelectLesson={handleSelectLesson}
        onSelectDrills={() => setActiveView("drills")}
        onSelectReference={() => handleOpenReference("cheatsheets")}
        onSelectStubTrack={handleSelectStubTrack}
      />

      <main className="flex min-w-0 flex-1 flex-col overflow-hidden">
        {IS_STATIC_DEMO && (
          <div className="flex items-center justify-between gap-3 border-b border-slate-800/90 bg-[#0d141d] px-4 py-1.5 text-[11px] text-slate-300">
            <div className="flex items-center gap-2 min-w-0">
              <span className="inline-flex items-center gap-1 rounded border border-sky-500/30 bg-sky-500/10 px-1.5 py-0.5 font-medium text-sky-300">
                <Cpu className="h-3 w-3" />
                Live Browser Demo
              </span>
              <span className="flex items-center gap-1.5 truncate text-slate-400">
                {(wasmStatus.state === "booting" ||
                  wasmStatus.state === "loading_packages" ||
                  wasmStatus.state === "running") && (
                  <Loader2 className="h-3 w-3 shrink-0 animate-spin text-emerald-400" />
                )}
                {wasmStatus.state === "ready" && (
                  <span className="h-2 w-2 shrink-0 rounded-full bg-emerald-400" />
                )}
                {wasmStatus.state === "error" && (
                  <span className="h-2 w-2 shrink-0 rounded-full bg-rose-400" />
                )}
                <span className="truncate">{wasmStatus.message}</span>
              </span>
            </div>
            <div className="flex items-center gap-3 shrink-0 text-slate-500">
              <span className="hidden sm:inline">Progress saved in browser</span>
              <button
                type="button"
                onClick={() => {
                  if (!window.confirm("Reset all demo progress, drafts, and solved drills in this browser?")) {
                    return;
                  }
                  resetStaticDemoProgress();
                  window.location.reload();
                }}
                className="inline-flex items-center gap-1 rounded border border-slate-700/80 px-2 py-0.5 text-[11px] text-slate-400 transition hover:border-slate-500 hover:text-slate-200"
                title="Clear local demo progress"
              >
                <RotateCcw className="h-3 w-3" />
                Reset
              </button>
            </div>
          </div>
        )}

        {error && (
          <div className="flex items-center gap-2 border-b border-rose-500/35 bg-rose-950/50 px-4 py-2 text-xs text-rose-200">
            <AlertCircle className="h-4 w-4 shrink-0 text-rose-400" />
            <span>{error}</span>
          </div>
        )}

        {activeView === "drills" && (
          <NumpyDrillsView
            initialDrillId={selectedDrillId}
            datasets={referenceHub?.datasets}
            onOpenDatasetExplorer={() => handleOpenReference("datasets")}
            onSolvedCountChange={(solved, total) => {
              setDrillsSolved(solved);
              setDrillsTotal(total);
            }}
          />
        )}

        {activeView === "reference" && (
          <ReferenceHubView
            key={referenceSubTab}
            hub={referenceHub}
            lessonsById={lessonsById}
            initialSubTab={referenceSubTab}
            onNavigateLesson={(id) => void openLesson(id)}
          />
        )}

        {activeView === "track_stub" && activeStubTrack && (
          <TrackStubView track={activeStubTrack} />
        )}

        {activeView === "lesson" && (
          <>
            {loadingLesson && !lesson ? (
              <div className="flex flex-1 items-center justify-center gap-2 text-sm text-slate-400">
                <Loader2 className="h-4 w-4 animate-spin text-emerald-400" />
                Loading lesson...
              </div>
            ) : lesson ? (
              <LessonWorkspace
                lesson={lesson}
                prevLesson={prevLesson}
                nextLesson={nextLesson}
                datasets={referenceHub?.datasets}
                onNavigateLesson={(id) => void openLesson(id)}
                onOpenDrill={handleOpenDrill}
                onOpenDatasetExplorer={() => handleOpenReference("datasets")}
                onLessonUpdated={setLesson}
                onRefreshCurriculum={async () => {
                  await loadCurriculum();
                }}
              />
            ) : (
              <div className="flex flex-1 items-center justify-center text-sm text-slate-500">
                Select a lesson from the sidebar to begin.
              </div>
            )}
          </>
        )}
      </main>
    </div>
  );
}
