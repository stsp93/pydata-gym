import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  CheckCircle2,
  ChevronLeft,
  ChevronRight,
  Circle,
  Dumbbell,
  Eye,
  Lightbulb,
  Loader2,
  Search,
  Sparkles,
  TestTube2,
  XCircle,
} from "lucide-react";
import { api } from "../api/client";
import type {
  DatasetCatalogItem,
  DrillCategory,
  DrillDetail,
  DrillExecuteResponse,
  DrillListResponse,
} from "../types/api";
import { CodeEditorPane } from "./CodeEditorPane";

interface NumpyDrillsViewProps {
  initialDrillId?: string | null;
  datasets?: DatasetCatalogItem[];
  onOpenDatasetExplorer?: () => void;
  onSolvedCountChange?: (solved: number, total: number) => void;
}

function renderStars(difficulty: number): string {
  return "★".repeat(difficulty) + "☆".repeat(Math.max(0, 3 - difficulty));
}

function categoryPillClasses(cat: DrillCategory, active = false): string {
  if (cat === "python") {
    return active
      ? "bg-emerald-500/20 text-emerald-200 ring-1 ring-emerald-500/40"
      : "bg-emerald-500/15 text-emerald-300";
  }
  if (cat === "pandas") {
    return active
      ? "bg-violet-500/20 text-violet-200 ring-1 ring-violet-500/40"
      : "bg-violet-500/15 text-violet-300";
  }
  if (cat === "matplotlib") {
    return active
      ? "bg-cyan-500/20 text-cyan-200 ring-1 ring-cyan-500/40"
      : "bg-cyan-500/15 text-cyan-300";
  }
  if (cat === "sklearn") {
    return active
      ? "bg-rose-500/20 text-rose-200 ring-1 ring-rose-500/40"
      : "bg-rose-500/15 text-rose-300";
  }
  return active
    ? "bg-sky-500/20 text-sky-200 ring-1 ring-sky-500/40"
    : "bg-sky-500/15 text-sky-300";
}

function categoryLabel(cat: DrillCategory): string {
  if (cat === "python") return "Python";
  if (cat === "pandas") return "Pandas";
  if (cat === "matplotlib") return "Matplotlib";
  if (cat === "sklearn") return "Sklearn";
  return "NumPy";
}

export function NumpyDrillsView({
  initialDrillId,
  datasets,
  onOpenDatasetExplorer,
  onSolvedCountChange,
}: NumpyDrillsViewProps) {
  const [listData, setListData] = useState<DrillListResponse | null>(null);
  const [selectedId, setSelectedId] = useState<string>(initialDrillId || "py-001");
  const [drill, setDrill] = useState<DrillDetail | null>(null);
  const [code, setCode] = useState<string>("");
  const [saveStatus, setSaveStatus] = useState<"saved" | "saving" | "dirty">("saved");

  // Filters
  const [categoryFilter, setCategoryFilter] = useState<"all" | DrillCategory>("all");
  const [search, setSearch] = useState("");
  const [difficultyFilter, setDifficultyFilter] = useState<number | 0>(0);
  const [topicFilter, setTopicFilter] = useState<string>("all");
  const [onlyUnsolved, setOnlyUnsolved] = useState(false);

  // Interactive states
  const [showHint, setShowHint] = useState(false);
  const [confirmSolution, setConfirmSolution] = useState(false);
  const [solutionCode, setSolutionCode] = useState<string | null>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [runningMode, setRunningMode] = useState<"run" | "test" | null>(null);
  const [execResult, setExecResult] = useState<DrillExecuteResponse | null>(null);

  const saveTimerRef = useRef<number | null>(null);
  const latestCodeRef = useRef(code);
  latestCodeRef.current = code;

  const refreshList = useCallback(async () => {
    const data = await api.listDrills();
    setListData(data);
    onSolvedCountChange?.(data.solved_count, data.total);
    return data;
  }, [onSolvedCountChange]);

  const loadDrill = useCallback(async (drillId: string) => {
    setSelectedId(drillId);
    setShowHint(false);
    setConfirmSolution(false);
    setSolutionCode(null);
    setExecResult(null);
    const detail = await api.getDrill(drillId);
    setDrill(detail);
    setCode(detail.progress.saved_code ?? detail.starter_code);
    setSaveStatus("saved");
  }, []);

  useEffect(() => {
    void refreshList();
  }, [refreshList]);

  useEffect(() => {
    const target = initialDrillId || "py-001";
    if (
      target.startsWith("py-") ||
      target.startsWith("np100-") ||
      target.startsWith("pd-") ||
      target.startsWith("mpl-") ||
      target.startsWith("sk-")
    ) {
      setCategoryFilter("all");
    }
    void loadDrill(target);
  }, [initialDrillId, loadDrill]);

  const visibleTopics = useMemo(() => {
    if (!listData) return [];
    const topics = new Set<string>();
    for (const d of listData.drills) {
      if (categoryFilter === "all" || d.category === categoryFilter) {
        topics.add(d.topic);
      }
    }
    return Array.from(topics);
  }, [listData, categoryFilter]);

  useEffect(() => {
    if (topicFilter !== "all" && !visibleTopics.includes(topicFilter)) {
      setTopicFilter("all");
    }
  }, [topicFilter, visibleTopics]);

  const filteredDrills = useMemo(() => {
    if (!listData) return [];
    const q = search.trim().toLowerCase();
    return listData.drills.filter((d) => {
      if (categoryFilter !== "all" && d.category !== categoryFilter) return false;
      if (difficultyFilter && d.difficulty !== difficultyFilter) return false;
      if (topicFilter !== "all" && d.topic !== topicFilter) return false;
      if (onlyUnsolved && d.solved) return false;
      if (q) {
        const hay = `${d.category} #${d.number} ${d.title} ${d.topic}`.toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }, [listData, categoryFilter, search, difficultyFilter, topicFilter, onlyUnsolved]);

  const currentIdx = filteredDrills.findIndex((d) => d.id === selectedId);
  const prevDrill = currentIdx > 0 ? filteredDrills[currentIdx - 1] : null;
  const nextDrill =
    currentIdx >= 0 && currentIdx < filteredDrills.length - 1
      ? filteredDrills[currentIdx + 1]
      : null;

  const handleCodeChange = useCallback(
    (nextCode: string) => {
      setCode(nextCode);
      setSaveStatus("dirty");
      if (saveTimerRef.current) window.clearTimeout(saveTimerRef.current);
      saveTimerRef.current = window.setTimeout(async () => {
        setSaveStatus("saving");
        try {
          await api.saveDrillDraft(selectedId, nextCode);
          setSaveStatus("saved");
        } catch {
          setSaveStatus("dirty");
        }
      }, 750);
    },
    [selectedId]
  );

  const handleExecute = useCallback(
    async (verifyOrCompare: boolean) => {
      if (isRunning || !drill) return;
      setIsRunning(true);
      setRunningMode(verifyOrCompare ? "test" : "run");
      if (saveTimerRef.current) {
        window.clearTimeout(saveTimerRef.current);
        saveTimerRef.current = null;
      }
      try {
        const res = await api.executeDrill(drill.id, latestCodeRef.current, verifyOrCompare);
        setExecResult(res);
        setSaveStatus("saved");
        setDrill((prev) => (prev ? { ...prev, progress: res.progress } : prev));
        if (res.progress.solved) {
          await refreshList();
        }
      } finally {
        setIsRunning(false);
        setRunningMode(null);
      }
    },
    [drill, isRunning, refreshList]
  );

  const handleToggleSolved = async () => {
    if (!drill) return;
    const nextSolved = !drill.progress.solved;
    const progress = await api.setDrillSolved(drill.id, nextSolved);
    setDrill((prev) => (prev ? { ...prev, progress } : prev));
    await refreshList();
  };

  const handleRevealSolution = async () => {
    if (!drill) return;
    if (!confirmSolution) {
      setConfirmSolution(true);
      return;
    }
    const res = await api.revealDrillSolution(drill.id);
    setSolutionCode(res.solution_code);
  };

  const handleReset = async () => {
    if (!drill) return;
    setCode(drill.starter_code);
    const progress = await api.saveDrillDraft(drill.id, drill.starter_code);
    setDrill((prev) => (prev ? { ...prev, progress } : prev));
    setSaveStatus("saved");
  };

  const outputsExactMatch =
    Boolean(execResult?.reference) &&
    execResult!.user.success &&
    execResult!.reference!.success &&
    execResult!.user.stdout.trim().length > 0 &&
    execResult!.user.stdout.trim() === execResult!.reference!.stdout.trim();

  const solvedPct =
    listData && listData.total > 0
      ? Math.round((listData.solved_count / listData.total) * 100)
      : 0;

  return (
    <div className="flex h-full min-h-0 flex-1 overflow-hidden bg-[#0b0f14]">
      {/* Left Drill Browser */}
      <div className="flex w-72 xl:w-80 shrink-0 flex-col border-r border-slate-800/90 bg-[#0e131b]">
        <div className="border-b border-slate-800/90 p-3.5 space-y-2.5">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Dumbbell className="h-4 w-4 text-sky-400" />
              <h2 className="text-sm font-semibold text-slate-100">Practice Gym</h2>
            </div>
            <span className="rounded bg-sky-500/15 px-1.5 py-0.5 font-mono text-[11px] text-sky-300">
              {listData?.solved_count ?? 0}/{listData?.total ?? 410}
            </span>
          </div>

          <div className="h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
            <div
              className="h-full rounded-full bg-gradient-to-r from-emerald-500 via-sky-500 to-cyan-400 transition-all"
              style={{ width: `${solvedPct}%` }}
            />
          </div>

          {/* Library Category Filter Pills */}
          <div className="flex flex-wrap gap-1">
            {(
              [
                { id: "all", label: "All", count: listData?.total ?? 410 },
                { id: "python", label: "Py", count: listData?.categories?.python ?? 120 },
                { id: "numpy", label: "NP", count: listData?.categories?.numpy ?? 100 },
                { id: "pandas", label: "PD", count: listData?.categories?.pandas ?? 90 },
                { id: "matplotlib", label: "MPL", count: listData?.categories?.matplotlib ?? 40 },
                { id: "sklearn", label: "SK", count: listData?.categories?.sklearn ?? 60 },
              ] as const
            ).map(({ id, label, count }) => {
              const active = categoryFilter === id;
              return (
                <button
                  key={id}
                  type="button"
                  onClick={() => setCategoryFilter(id)}
                  className={`rounded px-2 py-1 font-mono text-[10.5px] transition ${
                    active
                      ? id === "all"
                        ? "bg-slate-700 text-white"
                        : categoryPillClasses(id, true)
                      : "bg-[#0a0e14] text-slate-400 hover:text-slate-200"
                  }`}
                >
                  {label} {count}
                </button>
              );
            })}
          </div>

          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-slate-500" />
            <input
              type="text"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search # or keyword..."
              className="w-full rounded-md border border-slate-800 bg-[#0a0e14] py-1.5 pl-8 pr-2.5 text-xs text-slate-100 placeholder:text-slate-500 focus:border-sky-500 focus:outline-none"
            />
          </div>

          <div className="flex items-center gap-1">
            {[
              { v: 0, label: "All" },
              { v: 1, label: "★☆☆" },
              { v: 2, label: "★★☆" },
              { v: 3, label: "★★★" },
            ].map(({ v, label }) => (
              <button
                key={v}
                type="button"
                onClick={() => setDifficultyFilter(v)}
                className={`flex-1 rounded px-1.5 py-1 font-mono text-[11px] transition ${
                  difficultyFilter === v
                    ? "bg-sky-500/20 text-sky-200 ring-1 ring-sky-500/40"
                    : "bg-[#0a0e14] text-slate-400 hover:text-slate-200"
                }`}
              >
                {label}
              </button>
            ))}
          </div>

          <div className="flex items-center gap-2">
            <select
              value={topicFilter}
              onChange={(e) => setTopicFilter(e.target.value)}
              className="min-w-0 flex-1 rounded-md border border-slate-800 bg-[#0a0e14] px-2 py-1 text-[11px] text-slate-200 focus:border-sky-500 focus:outline-none"
            >
              <option value="all">All Topics</option>
              {visibleTopics.map((t) => (
                <option key={t} value={t}>
                  {t}
                </option>
              ))}
            </select>
            <button
              type="button"
              onClick={() => setOnlyUnsolved((v) => !v)}
              className={`shrink-0 rounded-md border px-2 py-1 text-[11px] transition ${
                onlyUnsolved
                  ? "border-amber-500/50 bg-amber-500/15 text-amber-200"
                  : "border-slate-800 bg-[#0a0e14] text-slate-400 hover:text-slate-200"
              }`}
            >
              Unsolved
            </button>
          </div>
        </div>

        <ul className="min-h-0 flex-1 overflow-y-auto divide-y divide-slate-800/60">
          {filteredDrills.map((item) => {
            const active = item.id === selectedId;
            return (
              <li key={item.id}>
                <button
                  type="button"
                  onClick={() => void loadDrill(item.id)}
                  className={`flex w-full items-start gap-2 px-3 py-2 text-left transition ${
                    active
                      ? "bg-sky-500/15 text-sky-100"
                      : "text-slate-300 hover:bg-slate-800/50"
                  }`}
                >
                  <span className="mt-0.5 shrink-0">
                    {item.solved ? (
                      <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                    ) : (
                      <Circle className="h-3.5 w-3.5 text-slate-600" />
                    )}
                  </span>
                  <div className="min-w-0 flex-1">
                    <div className="flex items-center justify-between gap-1">
                      <div className="flex items-center gap-1.5">
                        <span
                          className={`rounded px-1 py-0.2 font-mono text-[9.5px] font-medium ${categoryPillClasses(
                            item.category
                          )}`}
                        >
                          {categoryLabel(item.category)} #{item.number}
                        </span>
                        {item.has_tests ? (
                          <span className="font-mono text-[9.5px] text-emerald-400/80">tests</span>
                        ) : (
                          <span className="font-mono text-[9.5px] text-slate-500">sandbox</span>
                        )}
                      </div>
                      <span className="font-mono text-[10px] text-amber-400/90">
                        {renderStars(item.difficulty)}
                      </span>
                    </div>
                    <div className="mt-0.5 line-clamp-2 text-xs leading-snug">{item.title}</div>
                  </div>
                </button>
              </li>
            );
          })}
          {filteredDrills.length === 0 && (
            <li className="p-4 text-center text-xs text-slate-500">
              No drills match the current filters.
            </li>
          )}
        </ul>
      </div>

      {/* Right Interactive Drill Workbench */}
      {!drill ? (
        <div className="flex flex-1 items-center justify-center gap-2 text-xs text-slate-400">
          <Loader2 className="h-4 w-4 animate-spin text-sky-400" />
          Loading drill...
        </div>
      ) : (
        <div className="flex min-w-0 flex-1 flex-col overflow-hidden">
          {/* Prompt Header & Hint/Solution Bar */}
          <div className="border-b border-slate-800/90 bg-[#101620] px-5 py-3.5 space-y-3 overflow-y-auto max-h-[38%]">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div className="flex flex-wrap items-center gap-2">
                <span
                  className={`rounded px-2 py-0.5 font-mono text-xs font-semibold ${categoryPillClasses(
                    drill.category
                  )}`}
                >
                  {categoryLabel(drill.category)} #{drill.number}
                </span>
                <span className="font-mono text-xs text-amber-400">
                  {renderStars(drill.difficulty)}
                </span>
                <span className="rounded bg-slate-800 px-2 py-0.5 text-[11px] text-slate-300">
                  {drill.topic}
                </span>
                {drill.has_tests ? (
                  <span className="inline-flex items-center gap-1 rounded bg-emerald-500/15 px-1.5 py-0.5 font-mono text-[10px] text-emerald-300">
                    <TestTube2 className="h-3 w-3" /> Auto-tested
                  </span>
                ) : (
                  <span className="inline-flex items-center gap-1 rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[10px] text-slate-300">
                    Open Practice Sandbox
                  </span>
                )}
              </div>

              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  disabled={!prevDrill}
                  onClick={() => prevDrill && void loadDrill(prevDrill.id)}
                  className="rounded border border-slate-700 bg-slate-800/70 p-1 text-slate-300 hover:text-white disabled:opacity-35"
                  title="Previous drill"
                >
                  <ChevronLeft className="h-3.5 w-3.5" />
                </button>
                <button
                  type="button"
                  disabled={!nextDrill}
                  onClick={() => nextDrill && void loadDrill(nextDrill.id)}
                  className="rounded border border-slate-700 bg-slate-800/70 p-1 text-slate-300 hover:text-white disabled:opacity-35"
                  title="Next drill"
                >
                  <ChevronRight className="h-3.5 w-3.5" />
                </button>
                <button
                  type="button"
                  onClick={handleToggleSolved}
                  className={`inline-flex items-center gap-1.5 rounded-md border px-2.5 py-1 text-xs font-medium transition ${
                    drill.progress.solved
                      ? "border-emerald-500/50 bg-emerald-500/20 text-emerald-200"
                      : "border-slate-700 bg-slate-800 text-slate-200 hover:border-emerald-500/40"
                  }`}
                >
                  <CheckCircle2 className="h-3.5 w-3.5" />
                  {drill.progress.solved ? "Solved" : "Mark Solved"}
                </button>
              </div>
            </div>

            <div className="lab-prose text-sm">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>{drill.prompt_md}</ReactMarkdown>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={() => setShowHint((v) => !v)}
                className="inline-flex items-center gap-1.5 rounded-md border border-amber-500/35 bg-amber-500/10 px-2.5 py-1 text-xs font-medium text-amber-200 hover:bg-amber-500/20"
              >
                <Lightbulb className="h-3.5 w-3.5" />
                {showHint ? "Hide Hint" : "Show Hint"}
              </button>

              {!solutionCode ? (
                <button
                  type="button"
                  onClick={handleRevealSolution}
                  className={`inline-flex items-center gap-1.5 rounded-md border px-2.5 py-1 text-xs font-medium transition ${
                    confirmSolution
                      ? "border-rose-500/50 bg-rose-500/15 text-rose-200"
                      : "border-slate-700 bg-slate-800/70 text-slate-300 hover:text-white"
                  }`}
                >
                  <Eye className="h-3.5 w-3.5" />
                  {confirmSolution ? "Confirm Reveal Official Solution" : "Official Solution"}
                </button>
              ) : (
                <button
                  type="button"
                  onClick={() => handleCodeChange(solutionCode)}
                  className="inline-flex items-center gap-1.5 rounded-md bg-emerald-500/20 px-2.5 py-1 text-xs font-medium text-emerald-200 hover:bg-emerald-500/30"
                >
                  <Sparkles className="h-3.5 w-3.5" />
                  Load Solution into Editor
                </button>
              )}

              <span className="ml-auto font-mono text-[10.5px] text-slate-500">
                Source: {drill.source}
              </span>
            </div>

            {showHint && (
              <div className="rounded-lg border border-amber-500/25 bg-[#151c28] px-3 py-2 font-mono text-xs text-amber-100">
                <span className="font-semibold text-amber-400">Hint: </span>
                {drill.hint}
              </div>
            )}

            {solutionCode && (
              <pre className="max-h-40 overflow-auto rounded-lg border border-slate-700 bg-[#0b1017] p-3 font-mono text-[11.5px] leading-relaxed text-slate-200">
                {solutionCode}
              </pre>
            )}
          </div>

          {/* Code Editor */}
          <div className="min-h-0 flex-[1.2]">
            <CodeEditorPane
              lessonId={drill.id}
              code={code}
              saveStatus={saveStatus}
              isRunning={isRunning}
              runningMode={runningMode}
              testButtonLabel={drill.has_tests ? "Run Tests" : "Compare Ref"}
              datasets={datasets}
              onOpenDatasetExplorer={onOpenDatasetExplorer}
              onChange={handleCodeChange}
              onRun={() => void handleExecute(false)}
              onRunTests={() => void handleExecute(true)}
              onReset={handleReset}
            />
          </div>

          {/* Output / Test Assertions / Side-by-Side Reference Panel */}
          <div className="min-h-0 flex-1 overflow-y-auto border-t border-slate-800/90 bg-[#0b0f16] p-3">
            {!execResult ? (
              <div className="flex h-full items-center justify-center text-center text-xs text-slate-500">
                {drill.has_tests ? (
                  <span>
                    Write your function and click{" "}
                    <strong className="text-emerald-400">Run Tests</strong> (⇧⌘↵) to verify all
                    assertions automatically.
                  </span>
                ) : (
                  <span>
                    <strong className="text-slate-300">Open Practice Sandbox</strong> — run your
                    NumPy code (⌘↵) or click{" "}
                    <strong className="text-emerald-400">Compare Ref</strong> (⇧⌘↵) to inspect
                    your output side-by-side against the seeded reference.
                  </span>
                )}
              </div>
            ) : execResult.user.mode === "test" ? (
              <div className="space-y-2.5">
                <div
                  className={`flex items-center justify-between rounded-lg border px-3 py-2 text-xs ${
                    execResult.user.all_passed
                      ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-200"
                      : "border-rose-500/40 bg-rose-500/10 text-rose-200"
                  }`}
                >
                  <span className="flex items-center gap-2 font-medium">
                    {execResult.user.all_passed ? (
                      <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                    ) : (
                      <XCircle className="h-4 w-4 text-rose-400" />
                    )}
                    {execResult.user.all_passed
                      ? `All ${execResult.user.tests.length} checks passed! Marked as Solved.`
                      : `Tests failed — inspect failing assertions below.`}
                  </span>
                  <span className="font-mono text-[11px] opacity-80">
                    {execResult.user.duration_ms} ms
                  </span>
                </div>

                <ul className="space-y-1.5">
                  {execResult.user.tests.map((t, idx) => (
                    <li
                      key={idx}
                      className={`rounded-lg border px-3 py-1.5 text-xs ${
                        t.passed
                          ? "border-emerald-500/20 bg-[#0f171c]"
                          : "border-rose-500/35 bg-[#1b1015]"
                      }`}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <span className="break-all font-mono text-[11.5px] text-slate-200">
                          {t.name}
                        </span>
                        <span
                          className={`shrink-0 rounded px-1.5 py-0.5 font-mono text-[10px] font-semibold ${
                            t.passed
                              ? "bg-emerald-500/15 text-emerald-300"
                              : "bg-rose-500/20 text-rose-300"
                          }`}
                        >
                          {t.passed ? "PASS" : "FAIL"}
                        </span>
                      </div>
                      {!t.passed && t.message && (
                        <pre className="mt-1.5 whitespace-pre-wrap rounded bg-black/40 p-2 font-mono text-[11px] text-rose-200">
                          {t.message}
                        </pre>
                      )}
                    </li>
                  ))}
                </ul>

                {execResult.user.stderr && (
                  <pre className="whitespace-pre-wrap rounded-lg border border-rose-500/30 bg-[#180f14] p-2.5 font-mono text-[11px] text-rose-200">
                    {execResult.user.stderr}
                  </pre>
                )}

                {execResult.user.figures.length > 0 && (
                  <div className="grid grid-cols-1 gap-2.5 pt-1">
                    {execResult.user.figures.map((fig, idx) => (
                      <div
                        key={idx}
                        className="overflow-hidden rounded-lg border border-slate-700/80 bg-[#101621]"
                      >
                        <div className="border-b border-slate-800 px-3 py-1 font-mono text-[11px] text-slate-300">
                          {fig.name}
                        </div>
                        <div className="flex justify-center bg-white p-2.5">
                          <img
                            src={fig.data_url}
                            alt={fig.name}
                            className="max-h-72 w-auto object-contain"
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            ) : (
              <div className="space-y-2.5">
                {outputsExactMatch && (
                  <div className="flex items-center justify-between rounded-lg border border-emerald-500/40 bg-emerald-500/10 px-3 py-1.5 text-xs text-emerald-200">
                    <span className="flex items-center gap-1.5 font-medium">
                      <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                      Exact output match with official reference!
                    </span>
                    {!drill.progress.solved && (
                      <button
                        type="button"
                        onClick={handleToggleSolved}
                        className="rounded bg-emerald-600 px-2 py-0.5 text-[11px] font-semibold text-white hover:bg-emerald-500"
                      >
                        Mark Solved
                      </button>
                    )}
                  </div>
                )}

                {(execResult.user.stdout ||
                  execResult.user.stderr ||
                  execResult.user.figures.length === 0 ||
                  execResult.reference) && (
                  <div
                    className={`grid gap-3 ${
                      execResult.reference ? "grid-cols-1 md:grid-cols-2" : "grid-cols-1"
                    }`}
                  >
                    <div className="rounded-lg border border-slate-800 bg-[#070a0f] p-3 font-mono text-xs">
                      <div className="mb-1.5 flex items-center justify-between text-[10px] uppercase tracking-wider text-slate-400">
                        <span>Your Output</span>
                        <span>{execResult.user.duration_ms} ms</span>
                      </div>
                      {execResult.user.stdout && (
                        <pre className="whitespace-pre-wrap text-slate-200">
                          {execResult.user.stdout}
                        </pre>
                      )}
                      {execResult.user.stderr && (
                        <pre className="mt-2 whitespace-pre-wrap text-rose-300">
                          {execResult.user.stderr}
                        </pre>
                      )}
                      {!execResult.user.stdout &&
                        !execResult.user.stderr &&
                        execResult.user.figures.length === 0 && (
                          <div className="text-slate-500">
                            {drill.category === "matplotlib"
                              ? "(No plot rendered yet — implement the function above, then click Run to preview or Run Tests to verify.)"
                              : "(No stdout — add `print(...)` to inspect output, or click Run Tests.)"}
                          </div>
                        )}
                    </div>

                    {execResult.reference && (
                      <div className="rounded-lg border border-sky-500/25 bg-[#090f18] p-3 font-mono text-xs">
                        <div className="mb-1.5 flex items-center justify-between text-[10px] uppercase tracking-wider text-sky-400">
                          <span>Official Reference Output</span>
                          <span>{execResult.reference.duration_ms} ms</span>
                        </div>
                        {execResult.reference.stdout ? (
                          <pre className="whitespace-pre-wrap text-sky-100">
                            {execResult.reference.stdout}
                          </pre>
                        ) : (
                          <div className="text-slate-500">
                            (Official reference prints no stdout — inspect solution to check setup.)
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                )}

                {execResult.user.figures.length > 0 && (
                  <div className="grid grid-cols-1 gap-2.5 pt-1">
                    {execResult.user.figures.map((fig, idx) => (
                      <div
                        key={idx}
                        className="overflow-hidden rounded-lg border border-slate-700/80 bg-[#101621]"
                      >
                        <div className="flex items-center justify-between border-b border-slate-800 px-3 py-1 font-mono text-[11px] text-slate-300">
                          <span>{fig.name}</span>
                          <span className="text-[10px] text-slate-500">
                            {execResult.user.duration_ms} ms
                          </span>
                        </div>
                        <div className="flex justify-center bg-white p-2.5">
                          <img
                            src={fig.data_url}
                            alt={fig.name}
                            className="max-h-72 w-auto object-contain"
                          />
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
