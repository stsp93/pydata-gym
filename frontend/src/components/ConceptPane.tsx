import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import {
  ArrowLeft,
  ArrowRight,
  BookOpen,
  CalendarClock,
  CheckCircle2,
  Clock,
  Dumbbell,
  ExternalLink,
} from "lucide-react";
import type { LessonDetail, LessonSummary } from "../types/api";
import { LanguageBridgeCard } from "./LanguageBridgeCard";
import { PredictQuizCard } from "./PredictQuizCard";
import { HintPanel } from "./HintPanel";

interface ConceptPaneProps {
  lesson: LessonDetail;
  prevLesson: LessonSummary | null;
  nextLesson: LessonSummary | null;
  onNavigateLesson: (lessonId: string) => void;
  onOpenDrill: (drillId: string) => void;
  onSubmitPredict: (selectedIndex: number) => Promise<void>;
  onSubmitReview: (quality: "again" | "hard" | "good" | "easy") => Promise<void>;
  onRevealNextHint: () => Promise<void>;
  onRevealSolution: () => Promise<string | null>;
  onApplySolution: (code: string) => void;
}

const TRACK_LABELS: Record<string, string> = {
  "python-zero": "Python for Developers",
  "numpy-mastery": "NumPy Mastery",
  "pandas-mastery": "Pandas Mastery",
  "matplotlib-viz": "Matplotlib & Viz",
  "core-ml": "Core ML (sklearn)",
};

export function ConceptPane({
  lesson,
  prevLesson,
  nextLesson,
  onNavigateLesson,
  onOpenDrill,
  onSubmitPredict,
  onSubmitReview,
  onRevealNextHint,
  onRevealSolution,
  onApplySolution,
}: ConceptPaneProps) {
  const [reviewSaving, setReviewSaving] = useState(false);

  const handleReview = async (quality: "again" | "hard" | "good" | "easy") => {
    setReviewSaving(true);
    try {
      await onSubmitReview(quality);
    } finally {
      setReviewSaving(false);
    }
  };

  const nextReviewLabel = lesson.progress.next_review_at
    ? new Date(lesson.progress.next_review_at).toLocaleDateString(undefined, {
        month: "short",
        day: "numeric",
      })
    : null;

  return (
    <div className="flex h-full min-h-0 flex-col overflow-y-auto bg-[#0d1219]">
      {/* Lesson Header */}
      <header className="border-b border-slate-800/90 bg-[#101620] px-6 py-4">
        <div className="flex flex-wrap items-center gap-2 text-[11px]">
          <span className="rounded bg-emerald-500/15 px-2 py-0.5 font-mono font-medium text-emerald-300">
            {TRACK_LABELS[lesson.track] ?? lesson.track}
          </span>
          <span className="text-slate-500">/</span>
          <span className="font-mono text-slate-400">{lesson.module}</span>
          <span className="ml-auto inline-flex items-center gap-1 text-slate-400">
            <Clock className="h-3 w-3" /> ~{lesson.estimated_minutes} min
          </span>
        </div>

        <h2 className="mt-2 text-lg font-semibold tracking-tight text-slate-50">{lesson.title}</h2>

        {lesson.progress.status === "completed" && (
          <div className="mt-2.5 flex flex-wrap items-center gap-2">
            <span className="inline-flex items-center gap-1 rounded-md border border-emerald-500/35 bg-emerald-500/15 px-2 py-1 text-[11px] font-medium text-emerald-300">
              <CheckCircle2 className="h-3.5 w-3.5" />
              Completed
            </span>
          </div>
        )}

        {/* Spaced-Repetition Review Scheduling Bar */}
        {lesson.progress.status === "completed" && (
          <div className="mt-3 flex flex-wrap items-center justify-between gap-2 rounded-lg border border-slate-800 bg-[#0b1017] px-3 py-2 text-xs">
            <div className="flex items-center gap-1.5 text-slate-300">
              <CalendarClock className="h-3.5 w-3.5 text-amber-400" />
              <span>
                Spaced Review:{" "}
                <strong className="font-mono text-slate-100">
                  {lesson.progress.sr_interval_days}d interval
                </strong>
                {nextReviewLabel && (
                  <span className="text-slate-400"> (next: {nextReviewLabel})</span>
                )}
              </span>
            </div>
            <div className="flex items-center gap-1">
              {(["again", "hard", "good", "easy"] as const).map((q) => (
                <button
                  key={q}
                  type="button"
                  disabled={reviewSaving}
                  onClick={() => handleReview(q)}
                  className={`rounded px-2 py-0.5 text-[11px] font-medium capitalize transition disabled:opacity-50 ${
                    q === "again"
                      ? "bg-rose-500/15 text-rose-300 hover:bg-rose-500/25"
                      : q === "hard"
                      ? "bg-amber-500/15 text-amber-300 hover:bg-amber-500/25"
                      : q === "good"
                      ? "bg-emerald-500/15 text-emerald-300 hover:bg-emerald-500/25"
                      : "bg-sky-500/15 text-sky-300 hover:bg-sky-500/25"
                  }`}
                >
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}
      </header>

      {/* Scrollable Mechanism Content + Language Bridge + Predict Check + Related Drills + Hints */}
      <div className="space-y-6 px-6 py-5">
        {lesson.from_other_langs.length > 0 && (
          <LanguageBridgeCard
            key={lesson.id}
            items={lesson.from_other_langs}
            defaultOpen={lesson.track === "python-zero"}
          />
        )}

        <article className="lab-prose">
          <ReactMarkdown remarkPlugins={[remarkGfm, remarkMath]} rehypePlugins={[rehypeKatex]}>
            {lesson.mechanism_md}
          </ReactMarkdown>
        </article>

        <PredictQuizCard
          lessonId={lesson.id}
          quiz={lesson.predict_quiz}
          progress={lesson.progress}
          onSubmitAnswer={onSubmitPredict}
        />

        {lesson.related_drills.length > 0 && (
          <section className="rounded-xl border border-sky-500/25 bg-[#0e1722] p-3.5">
            <div className="flex items-center gap-2 text-xs font-semibold text-sky-300">
              <Dumbbell className="h-3.5 w-3.5" />
              Reinforce in Practice Gym
            </div>
            <p className="mt-1 text-[11px] text-slate-400">
              Jump directly to matching quick-fire drills to lock in this mechanism:
            </p>
            <div className="mt-2.5 flex flex-wrap gap-1.5">
              {lesson.related_drills.map((drillId) => {
                const isSk = drillId.startsWith("sk-");
                const label = drillId.startsWith("py-")
                  ? `Python #${Number(drillId.replace("py-", ""))}`
                  : drillId.startsWith("pd-")
                  ? `Pandas #${Number(drillId.replace("pd-", ""))}`
                  : drillId.startsWith("mpl-")
                  ? `Matplotlib #${Number(drillId.replace("mpl-", ""))}`
                  : isSk
                  ? `Sklearn #${Number(drillId.replace("sk-", ""))}`
                  : `NumPy #${Number(drillId.replace("np100-", ""))}`;
                return (
                  <button
                    key={drillId}
                    type="button"
                    onClick={() => onOpenDrill(drillId)}
                    className={`rounded-md border px-2.5 py-1 font-mono text-[11px] transition ${
                      isSk
                        ? "border-rose-500/35 bg-rose-500/10 text-rose-200 hover:bg-rose-500/20"
                        : "border-sky-500/35 bg-sky-500/10 text-sky-200 hover:bg-sky-500/20"
                    }`}
                  >
                    {label} →
                  </button>
                );
              })}
            </div>
          </section>
        )}

        {lesson.resources && lesson.resources.length > 0 && (
          <section className="rounded-xl border border-amber-500/25 bg-[#12161f] p-3.5">
            <div className="flex items-center gap-2 text-xs font-semibold text-amber-300">
              <BookOpen className="h-3.5 w-3.5" />
              Official Docs &amp; Deep Dives
            </div>
            <p className="mt-1 text-[11px] text-slate-400">
              Authoritative documentation and open-access references for this mechanism:
            </p>
            <ul className="mt-2.5 space-y-1.5">
              {lesson.resources.map((res, idx) => (
                <li key={idx}>
                  <a
                    href={res.url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="group flex items-center justify-between gap-2 rounded-lg border border-slate-800/90 bg-[#0b1017] px-3 py-2 text-xs transition hover:border-amber-500/40 hover:bg-[#141b27]"
                  >
                    <div className="min-w-0">
                      <div className="truncate font-medium text-slate-200 group-hover:text-amber-200">
                        {res.title}
                      </div>
                      <div className="mt-0.5 flex items-center gap-1.5 text-[10.5px] text-slate-500">
                        <span>{res.source}</span>
                        <span>·</span>
                        <span className="rounded bg-slate-800/90 px-1.5 py-0.2 font-mono text-[9.5px] uppercase text-slate-400">
                          {res.kind}
                        </span>
                      </div>
                    </div>
                    <ExternalLink className="h-3.5 w-3.5 shrink-0 text-slate-500 transition group-hover:text-amber-300" />
                  </a>
                </li>
              ))}
            </ul>
          </section>
        )}

        <HintPanel
          lessonId={lesson.id}
          revealedHints={lesson.revealed_hints}
          totalHints={lesson.total_hints}
          hasSolution={lesson.has_solution}
          onRevealNextHint={onRevealNextHint}
          onRevealSolution={onRevealSolution}
          onApplySolution={onApplySolution}
        />

        {/* Sequential Prev / Next Lesson Footer */}
        <footer className="flex items-center justify-between gap-3 border-t border-slate-800/80 pt-4 pb-2">
          {prevLesson ? (
            <button
              type="button"
              onClick={() => onNavigateLesson(prevLesson.id)}
              className="flex min-w-0 items-center gap-2 rounded-lg border border-slate-800 bg-[#101620] px-3 py-2 text-left text-xs text-slate-300 transition hover:border-slate-700 hover:text-white"
            >
              <ArrowLeft className="h-3.5 w-3.5 shrink-0 text-slate-400" />
              <div className="min-w-0">
                <div className="text-[10px] uppercase tracking-wider text-slate-500">Previous</div>
                <div className="truncate font-medium max-w-[160px]">{prevLesson.title}</div>
              </div>
            </button>
          ) : (
            <div />
          )}

          {nextLesson && (
            <button
              type="button"
              onClick={() => onNavigateLesson(nextLesson.id)}
              className="flex min-w-0 items-center gap-2 rounded-lg border border-emerald-500/35 bg-emerald-500/10 px-3 py-2 text-right text-xs text-emerald-100 transition hover:bg-emerald-500/20"
            >
              <div className="min-w-0">
                <div className="text-[10px] uppercase tracking-wider text-emerald-400">Next Lesson</div>
                <div className="truncate font-medium max-w-[180px]">{nextLesson.title}</div>
              </div>
              <ArrowRight className="h-3.5 w-3.5 shrink-0 text-emerald-400" />
            </button>
          )}
        </footer>
      </div>
    </div>
  );
}
