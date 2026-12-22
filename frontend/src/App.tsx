import { useCallback, useEffect, useMemo, useState } from "react";
import { AlertCircle, Loader2 } from "lucide-react";
import { api } from "./api/client";
import type { CurriculumResponse, LessonDetail, LessonSummary, TrackWithLessons } from "./types/api";
import { Sidebar } from "./components/Sidebar";
import { LessonWorkspace } from "./components/LessonWorkspace";
import { NumpyDrillsView } from "./components/NumpyDrillsView";
import { TrackStubView } from "./components/TrackStubView";

type ActiveView = "lesson" | "drills" | "track_stub";

export default function App() {
  const [curriculum, setCurriculum] = useState<CurriculumResponse | null>(null);
  const [activeView, setActiveView] = useState<ActiveView>("lesson");
  const [selectedLessonId, setSelectedLessonId] = useState<string | null>(null);
  const [selectedStubTrackId, setSelectedStubTrackId] = useState<string | null>(null);
  const [selectedDrillId, setSelectedDrillId] = useState<string | null>(null);

  const [drillsSolved, setDrillsSolved] = useState<number>(0);
  const [drillsTotal, setDrillsTotal] = useState<number>(280);

  const [lesson, setLesson] = useState<LessonDetail | null>(null);
  const [loadingLesson, setLoadingLesson] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadCurriculum = useCallback(async () => {
    try {
      const data = await api.getCurriculum();
      setCurriculum(data);
      setError(null);
      return data;
    } catch (err) {
      setError(
        err instanceof Error
          ? `Cannot reach backend API (${err.message}). Make sure FastAPI is running on port 8000.`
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
      const [data] = await Promise.all([loadCurriculum(), loadDrillStats()]);
      if (!data) return;
      const firstLesson = data.tracks
        .flatMap((t) => t.modules)
        .flatMap((m) => m.lessons)[0];
      if (firstLesson) {
        await openLesson(firstLesson.id);
      }
    })();
  }, [loadCurriculum, loadDrillStats, openLesson]);

  const orderedLessons = useMemo<LessonSummary[]>(() => {
    if (!curriculum) return [];
    return curriculum.tracks.flatMap((t) => t.modules).flatMap((m) => m.lessons);
  }, [curriculum]);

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
        onSelectStubTrack={handleSelectStubTrack}
      />

      <main className="flex min-w-0 flex-1 flex-col overflow-hidden">
        {error && (
          <div className="flex items-center gap-2 border-b border-rose-500/35 bg-rose-950/50 px-4 py-2 text-xs text-rose-200">
            <AlertCircle className="h-4 w-4 shrink-0 text-rose-400" />
            <span>{error}</span>
          </div>
        )}

        {activeView === "drills" && (
          <NumpyDrillsView
            initialDrillId={selectedDrillId}
            onSolvedCountChange={(solved, total) => {
              setDrillsSolved(solved);
              setDrillsTotal(total);
            }}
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
                onNavigateLesson={(id) => void openLesson(id)}
                onOpenDrill={handleOpenDrill}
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
