import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../api/client";
import type { DatasetCatalogItem, ExecuteResponse, LessonDetail, LessonSummary } from "../types/api";
import { ConceptPane } from "./ConceptPane";
import { CodeEditorPane } from "./CodeEditorPane";
import { OutputPanel } from "./OutputPanel";

interface LessonWorkspaceProps {
  lesson: LessonDetail;
  prevLesson: LessonSummary | null;
  nextLesson: LessonSummary | null;
  datasets?: DatasetCatalogItem[];
  onNavigateLesson: (lessonId: string) => void;
  onOpenDrill: (drillId: string) => void;
  onOpenDatasetExplorer?: () => void;
  onLessonUpdated: (updated: LessonDetail) => void;
  onRefreshCurriculum: () => Promise<void>;
}

export function LessonWorkspace({
  lesson,
  prevLesson,
  nextLesson,
  datasets,
  onNavigateLesson,
  onOpenDrill,
  onOpenDatasetExplorer,
  onLessonUpdated,
  onRefreshCurriculum,
}: LessonWorkspaceProps) {
  const [code, setCode] = useState<string>(lesson.progress.saved_code ?? lesson.starter_code);
  const [saveStatus, setSaveStatus] = useState<"saved" | "saving" | "dirty">("saved");
  const [isRunning, setIsRunning] = useState(false);
  const [runningMode, setRunningMode] = useState<"run" | "test" | null>(null);
  const [execResult, setExecResult] = useState<ExecuteResponse | null>(null);
  const [leftPct, setLeftPct] = useState(46);

  const containerRef = useRef<HTMLDivElement | null>(null);
  const isDraggingRef = useRef(false);
  const saveTimerRef = useRef<number | null>(null);
  const latestCodeRef = useRef(code);
  latestCodeRef.current = code;

  useEffect(() => {
    setCode(lesson.progress.saved_code ?? lesson.starter_code);
    setSaveStatus("saved");
    setExecResult(null);
    if (saveTimerRef.current) {
      window.clearTimeout(saveTimerRef.current);
      saveTimerRef.current = null;
    }
  }, [lesson.id]);

  // Resizable split divider mouse handlers
  useEffect(() => {
    const onMove = (e: MouseEvent) => {
      if (!isDraggingRef.current || !containerRef.current) return;
      const rect = containerRef.current.getBoundingClientRect();
      const rawPct = ((e.clientX - rect.left) / rect.width) * 100;
      setLeftPct(Math.max(28, Math.min(68, rawPct)));
    };
    const onUp = () => {
      isDraggingRef.current = false;
      document.body.style.cursor = "";
      document.body.style.userSelect = "";
    };
    window.addEventListener("mousemove", onMove);
    window.addEventListener("mouseup", onUp);
    return () => {
      window.removeEventListener("mousemove", onMove);
      window.removeEventListener("mouseup", onUp);
    };
  }, []);

  const handleCodeChange = useCallback(
    (nextCode: string) => {
      setCode(nextCode);
      setSaveStatus("dirty");
      if (saveTimerRef.current) window.clearTimeout(saveTimerRef.current);
      saveTimerRef.current = window.setTimeout(async () => {
        setSaveStatus("saving");
        try {
          await api.saveDraft(lesson.id, nextCode);
          setSaveStatus("saved");
        } catch {
          setSaveStatus("dirty");
        }
      }, 750);
    },
    [lesson.id]
  );

  const handleReset = useCallback(async () => {
    setCode(lesson.starter_code);
    setSaveStatus("saving");
    try {
      const progress = await api.saveDraft(lesson.id, lesson.starter_code);
      onLessonUpdated({ ...lesson, progress });
      setSaveStatus("saved");
    } catch {
      setSaveStatus("dirty");
    }
  }, [lesson, onLessonUpdated]);

  const handleExecute = useCallback(
    async (mode: "run" | "test") => {
      if (isRunning) return;
      setIsRunning(true);
      setRunningMode(mode);
      if (saveTimerRef.current) {
        window.clearTimeout(saveTimerRef.current);
        saveTimerRef.current = null;
      }
      try {
        const res = await api.executeCode(lesson.id, latestCodeRef.current, mode);
        setExecResult(res);
        setSaveStatus("saved");
        if (res.progress) {
          onLessonUpdated({ ...lesson, progress: res.progress });
          await onRefreshCurriculum();
        }
      } catch (err) {
        setExecResult({
          mode,
          success: false,
          all_passed: false,
          timed_out: false,
          exit_code: 1,
          duration_ms: 0,
          stdout: "",
          stderr: err instanceof Error ? err.message : "Execution request failed.",
          tests: [],
          figures: [],
          progress: null,
        });
      } finally {
        setIsRunning(false);
        setRunningMode(null);
      }
    },
    [isRunning, lesson, onLessonUpdated, onRefreshCurriculum]
  );

  const handlePredict = useCallback(
    async (selectedIndex: number) => {
      const res = await api.submitPredict(lesson.id, selectedIndex);
      onLessonUpdated({ ...lesson, progress: res.progress });
      await onRefreshCurriculum();
    },
    [lesson, onLessonUpdated, onRefreshCurriculum]
  );

  const handleReview = useCallback(
    async (quality: "again" | "hard" | "good" | "easy") => {
      const progress = await api.submitReview(lesson.id, quality);
      onLessonUpdated({ ...lesson, progress });
      await onRefreshCurriculum();
    },
    [lesson, onLessonUpdated, onRefreshCurriculum]
  );

  const handleRevealNextHint = useCallback(async () => {
    const res = await api.requestHint(lesson.id, { action: "reveal_hint" });
    onLessonUpdated({
      ...lesson,
      revealed_hints: res.revealed_hints,
      progress: res.progress,
    });
  }, [lesson, onLessonUpdated]);

  const handleRevealSolution = useCallback(async () => {
    const res = await api.requestHint(lesson.id, { action: "reveal_solution" });
    return res.solution_code;
  }, [lesson.id]);

  const handleApplySolution = useCallback(
    (solutionCode: string) => {
      handleCodeChange(solutionCode);
    },
    [handleCodeChange]
  );

  return (
    <div ref={containerRef} className="flex h-full min-h-0 flex-1 overflow-hidden">
      {/* Left Pane: Concept + Predict Quiz + Hints */}
      <div className="h-full min-h-0 overflow-hidden" style={{ width: `${leftPct}%` }}>
        <ConceptPane
          lesson={lesson}
          prevLesson={prevLesson}
          nextLesson={nextLesson}
          onNavigateLesson={onNavigateLesson}
          onOpenDrill={onOpenDrill}
          onSubmitPredict={handlePredict}
          onSubmitReview={handleReview}
          onRevealNextHint={handleRevealNextHint}
          onRevealSolution={handleRevealSolution}
          onApplySolution={handleApplySolution}
        />
      </div>

      {/* Draggable Vertical Resizer */}
      <div
        role="separator"
        aria-orientation="vertical"
        title="Drag to resize panes"
        onMouseDown={() => {
          isDraggingRef.current = true;
          document.body.style.cursor = "col-resize";
          document.body.style.userSelect = "none";
        }}
        className="w-1.5 shrink-0 cursor-col-resize bg-slate-900 transition hover:bg-emerald-500/40 border-x border-slate-800/80"
      />

      {/* Right Pane: Code Editor (top 58%) + Output Panel (bottom 42%) */}
      <div
        className="flex h-full min-h-0 flex-col overflow-hidden"
        style={{ width: `${100 - leftPct}%` }}
      >
        <div className="min-h-0 flex-[1.35]">
          <CodeEditorPane
            lessonId={lesson.id}
            code={code}
            saveStatus={saveStatus}
            isRunning={isRunning}
            runningMode={runningMode}
            datasets={datasets}
            onOpenDatasetExplorer={onOpenDatasetExplorer}
            onChange={handleCodeChange}
            onRun={() => handleExecute("run")}
            onRunTests={() => handleExecute("test")}
            onReset={handleReset}
          />
        </div>
        <div className="min-h-0 flex-1">
          <OutputPanel result={execResult} testCode={lesson.test_code} isRunning={isRunning} />
        </div>
      </div>
    </div>
  );
}
