import { useEffect, useState } from "react";
import {
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Circle,
  Clock,
  Cpu,
  Dumbbell,
  FlaskConical,
  Layers,
  Sparkles,
} from "lucide-react";
import type { CurriculumResponse, LessonSummary, TrackWithLessons } from "../types/api";

interface SidebarProps {
  curriculum: CurriculumResponse | null;
  activeView: "lesson" | "drills" | "reference" | "track_stub";
  selectedLessonId: string | null;
  selectedTrackId: string | null;
  drillsSolved: number;
  drillsTotal: number;
  onSelectLesson: (lesson: LessonSummary) => void;
  onSelectDrills: () => void;
  onSelectReference: () => void;
  onSelectStubTrack: (track: TrackWithLessons) => void;
}

function formatDueChip(lesson: LessonSummary): { label: string; urgent: boolean } | null {
  const { next_review_at, is_due_for_review, status } = lesson.progress;
  if (status !== "completed" || !next_review_at) return null;
  if (is_due_for_review) return { label: "Review due", urgent: true };
  const diffMs = new Date(next_review_at).getTime() - Date.now();
  const days = Math.max(1, Math.ceil(diffMs / (1000 * 60 * 60 * 24)));
  return { label: `In ${days}d`, urgent: false };
}

function accentBadgeClasses(accent: string, isStub: boolean): string {
  if (isStub) return "bg-slate-800/80 text-slate-400 border-slate-700/70";
  if (accent === "sky") return "bg-sky-500/15 text-sky-300 border-sky-500/30";
  if (accent === "violet") return "bg-violet-500/15 text-violet-300 border-violet-500/30";
  if (accent === "cyan") return "bg-cyan-500/15 text-cyan-300 border-cyan-500/30";
  if (accent === "rose") return "bg-rose-500/15 text-rose-300 border-rose-500/30";
  if (accent === "amber") return "bg-amber-500/15 text-amber-300 border-amber-500/30";
  return "bg-emerald-500/15 text-emerald-300 border-emerald-500/30";
}

export function Sidebar({
  curriculum,
  activeView,
  selectedLessonId,
  selectedTrackId,
  drillsSolved,
  drillsTotal,
  onSelectLesson,
  onSelectDrills,
  onSelectReference,
  onSelectStubTrack,
}: SidebarProps) {
  const [expandedTracks, setExpandedTracks] = useState<Record<string, boolean>>({
    "python-zero": true,
    "numpy-mastery": false,
    "pandas-mastery": false,
    "matplotlib-viz": false,
    "core-ml": false,
  });
  const [onlyDue, setOnlyDue] = useState(false);

  // Auto-expand the track containing the currently selected lesson
  useEffect(() => {
    if (!curriculum || !selectedLessonId) return;
    for (const track of curriculum.tracks) {
      const hasLesson = track.modules.some((m) =>
        m.lessons.some((l) => l.id === selectedLessonId)
      );
      if (hasLesson) {
        setExpandedTracks((prev) => (prev[track.id] ? prev : { ...prev, [track.id]: true }));
        break;
      }
    }
  }, [curriculum, selectedLessonId]);

  const toggleTrack = (trackId: string) => {
    setExpandedTracks((prev) => ({ ...prev, [trackId]: !prev[trackId] }));
  };

  const completionPct =
    curriculum && curriculum.total_lessons > 0
      ? Math.round((curriculum.completed_lessons / curriculum.total_lessons) * 100)
      : 0;

  return (
    <aside className="flex h-full w-64 xl:w-72 shrink-0 flex-col border-r border-slate-800/90 bg-[#0e131b]">
      {/* Brand header */}
      <div className="border-b border-slate-800/90 px-3.5 py-3.5">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg bg-gradient-to-br from-emerald-500/25 to-sky-500/25 ring-1 ring-emerald-400/30">
            <Cpu className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="min-w-0">
            <h1 className="truncate text-sm font-semibold tracking-tight text-slate-100">
              Python for ML
            </h1>
            <p className="truncate text-[11px] text-slate-400">Python (Devs) → NumPy → Pandas → Viz → ML</p>
          </div>
        </div>

        {/* 3-Mode Switcher: Lab | Gym | Ref */}
        <div className="mt-3 grid grid-cols-3 gap-1 rounded-lg bg-[#0a0e14] p-1 ring-1 ring-slate-800">
          <button
            type="button"
            onClick={() => {
              if ((activeView === "drills" || activeView === "reference") && curriculum) {
                const target =
                  curriculum.tracks
                    .flatMap((t) => t.modules)
                    .flatMap((m) => m.lessons)
                    .find((l) => l.id === selectedLessonId) ??
                  curriculum.tracks.flatMap((t) => t.modules).flatMap((m) => m.lessons)[0];
                if (target) onSelectLesson(target);
              }
            }}
            className={`flex items-center justify-center gap-1 rounded-md px-2 py-1.5 text-[11px] font-medium transition ${
              activeView === "lesson" || activeView === "track_stub"
                ? "bg-slate-800 text-emerald-300 shadow-sm"
                : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <FlaskConical className="h-3.5 w-3.5 shrink-0" />
            Lab
          </button>

          <button
            type="button"
            onClick={onSelectDrills}
            className={`flex items-center justify-center gap-1 rounded-md px-2 py-1.5 text-[11px] font-medium transition ${
              activeView === "drills"
                ? "bg-slate-800 text-sky-300 shadow-sm"
                : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <Dumbbell className="h-3.5 w-3.5 shrink-0" />
            Gym
          </button>

          <button
            type="button"
            onClick={onSelectReference}
            className={`flex items-center justify-center gap-1 rounded-md px-2 py-1.5 text-[11px] font-medium transition ${
              activeView === "reference"
                ? "bg-slate-800 text-amber-300 shadow-sm"
                : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <BookOpen className="h-3.5 w-3.5 shrink-0" />
            Ref
          </button>
        </div>
      </div>

      {/* Progress & Spaced Repetition Summary */}
      {curriculum && (
        <div className="border-b border-slate-800/80 px-3.5 py-3 space-y-2">
          <div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-slate-400">Curriculum</span>
              <span className="font-mono text-slate-200">
                {curriculum.completed_lessons}/{curriculum.total_lessons} ({completionPct}%)
              </span>
            </div>
            <div className="mt-1.5 h-1.5 w-full overflow-hidden rounded-full bg-slate-800">
              <div
                className="h-full rounded-full bg-gradient-to-r from-emerald-500 to-teal-400 transition-all duration-300"
                style={{ width: `${completionPct}%` }}
              />
            </div>
          </div>

          <div className="flex items-center justify-between text-[11px] text-slate-400">
            <button
              type="button"
              onClick={onSelectDrills}
              className="hover:text-sky-300 transition"
            >
              Practice Gym
            </button>
            <span className="font-mono text-sky-300">
              {drillsSolved}/{drillsTotal}
            </span>
          </div>

          <button
            type="button"
            onClick={() => setOnlyDue((v) => !v)}
            className={`flex w-full items-center justify-between rounded-md border px-2.5 py-1.5 text-xs transition ${
              onlyDue
                ? "border-amber-500/50 bg-amber-500/15 text-amber-200"
                : "border-slate-800 bg-[#0b1017] text-slate-400 hover:border-slate-700 hover:text-slate-200"
            }`}
          >
            <span className="flex items-center gap-1.5">
              <Clock className="h-3.5 w-3.5 text-amber-400" />
              Review Queue
            </span>
            <span
              className={`rounded-full px-1.5 py-0.5 font-mono text-[10px] ${
                curriculum.due_reviews > 0
                  ? "bg-amber-500/20 text-amber-300"
                  : "bg-slate-800 text-slate-400"
              }`}
            >
              {curriculum.due_reviews} due
            </span>
          </button>
        </div>
      )}

      {/* Tracks -> Modules -> Lessons Tree */}
      <nav className="flex-1 overflow-y-auto px-2.5 py-3 space-y-2">
        {!curriculum && (
          <div className="px-2 py-4 text-xs text-slate-500">Loading curriculum...</div>
        )}

        {curriculum?.tracks.map((track) => {
          const isStub = track.total_lessons === 0;
          const isOpen = expandedTracks[track.id] ?? false;
          const trackMatchesSelectedStub =
            activeView === "track_stub" && selectedTrackId === track.id;

          const visibleModules = track.modules
            .map((mod) => ({
              ...mod,
              lessons: onlyDue
                ? mod.lessons.filter((l) => l.progress.is_due_for_review)
                : mod.lessons,
            }))
            .filter((mod) => !onlyDue || mod.lessons.length > 0);

          if (onlyDue && !isStub && visibleModules.length === 0) {
            return null;
          }

          return (
            <div key={track.id} className="rounded-lg border border-slate-800/80 bg-[#111722]/70">
              <button
                type="button"
                onClick={() => {
                  if (isStub) {
                    onSelectStubTrack(track);
                  } else {
                    toggleTrack(track.id);
                  }
                }}
                className={`flex w-full items-start gap-2 rounded-lg px-2.5 py-2 text-left transition ${
                  trackMatchesSelectedStub
                    ? "bg-slate-800/90 ring-1 ring-amber-500/40"
                    : "hover:bg-slate-800/50"
                }`}
              >
                <span className="mt-0.5 text-slate-400">
                  {isStub ? (
                    <Layers className="h-3.5 w-3.5" />
                  ) : isOpen ? (
                    <ChevronDown className="h-3.5 w-3.5" />
                  ) : (
                    <ChevronRight className="h-3.5 w-3.5" />
                  )}
                </span>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center justify-between gap-1.5">
                    <span className="truncate text-xs font-semibold text-slate-100">
                      {track.short_title}
                    </span>
                    <span
                      className={`shrink-0 rounded border px-1.5 py-0.5 font-mono text-[10px] ${accentBadgeClasses(
                        track.accent,
                        isStub
                      )}`}
                    >
                      {isStub ? "Stub" : `${track.completed_lessons}/${track.total_lessons}`}
                    </span>
                  </div>
                  <p className="mt-0.5 line-clamp-1 text-[11px] text-slate-400">{track.title}</p>
                </div>
              </button>

              {!isStub && isOpen && (
                <div className="border-t border-slate-800/70 px-2 pb-2 pt-1.5 space-y-2.5">
                  {visibleModules.map((mod) => {
                    if (mod.lessons.length === 0) return null;
                    return (
                      <div key={mod.id}>
                        <div className="px-1.5 pb-1 text-[10px] font-semibold uppercase tracking-wider text-slate-500">
                          {mod.title}
                        </div>
                        <ul className="space-y-0.5">
                          {mod.lessons.map((lesson) => {
                            const isSelected =
                              activeView === "lesson" && selectedLessonId === lesson.id;
                            const dueChip = formatDueChip(lesson);
                            return (
                              <li key={lesson.id}>
                                <button
                                  type="button"
                                  onClick={() => onSelectLesson(lesson)}
                                  className={`group flex w-full items-start gap-2 rounded-md px-2 py-1.5 text-left transition ${
                                    isSelected
                                      ? "bg-emerald-500/15 text-emerald-100 ring-1 ring-emerald-500/40"
                                      : "text-slate-300 hover:bg-slate-800/70 hover:text-slate-100"
                                  }`}
                                >
                                  <span className="mt-0.5 shrink-0">
                                    {lesson.progress.status === "completed" ? (
                                      <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                                    ) : lesson.progress.status === "in_progress" ? (
                                      <Sparkles className="h-3.5 w-3.5 text-amber-400" />
                                    ) : (
                                      <Circle className="h-3.5 w-3.5 text-slate-600 group-hover:text-slate-400" />
                                    )}
                                  </span>
                                  <div className="min-w-0 flex-1">
                                    <div className="line-clamp-2 text-xs font-medium leading-snug">
                                      {lesson.order}. {lesson.title}
                                    </div>
                                    <div className="mt-0.5 flex items-center gap-1.5 text-[10px] text-slate-500">
                                      <span className="font-mono">~{lesson.estimated_minutes}m</span>
                                      {dueChip && (
                                        <span
                                          className={`rounded px-1 py-0.2 font-mono ${
                                            dueChip.urgent
                                              ? "bg-amber-500/20 text-amber-300"
                                              : "bg-slate-800 text-slate-400"
                                          }`}
                                        >
                                          {dueChip.label}
                                        </span>
                                      )}
                                    </div>
                                  </div>
                                </button>
                              </li>
                            );
                          })}
                        </ul>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>
          );
        })}

        {onlyDue && curriculum && curriculum.due_reviews === 0 && (
          <div className="rounded-lg border border-slate-800 bg-[#0b1017] p-3 text-center text-xs text-slate-400">
            No lessons due for spaced-repetition review right now.
          </div>
        )}
      </nav>
    </aside>
  );
}
