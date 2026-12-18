import { useEffect, useState } from "react";
import { CheckCircle2, HelpCircle, XCircle } from "lucide-react";
import type { LessonProgress, PredictQuiz } from "../types/api";

interface PredictQuizCardProps {
  lessonId: string;
  quiz: PredictQuiz;
  progress: LessonProgress;
  onSubmitAnswer: (selectedIndex: number) => Promise<void>;
}

export function PredictQuizCard({
  lessonId,
  quiz,
  progress,
  onSubmitAnswer,
}: PredictQuizCardProps) {
  const [selected, setSelected] = useState<number | null>(progress.predict_selected_index);
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    setSelected(progress.predict_selected_index);
  }, [lessonId, progress.predict_selected_index]);

  const hasAnswered = progress.predict_selected_index !== null;

  const handleChoose = async (idx: number) => {
    setSelected(idx);
    setSubmitting(true);
    try {
      await onSubmitAnswer(idx);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="rounded-xl border border-sky-500/30 bg-[#101826] p-4 shadow-sm">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="flex h-6 w-6 items-center justify-center rounded-md bg-sky-500/15 text-sky-400">
            <HelpCircle className="h-3.5 w-3.5" />
          </span>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-sky-300">
            Predict Output / Shape Before Running
          </h3>
        </div>
        {hasAnswered && (
          <span
            className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-medium ${
              progress.predict_correct
                ? "bg-emerald-500/15 text-emerald-300"
                : "bg-rose-500/15 text-rose-300"
            }`}
          >
            {progress.predict_correct ? (
              <>
                <CheckCircle2 className="h-3 w-3" /> Verified
              </>
            ) : (
              <>
                <XCircle className="h-3 w-3" /> Try Again
              </>
            )}
          </span>
        )}
      </div>

      <p className="mt-2.5 whitespace-pre-wrap font-mono text-xs leading-relaxed text-slate-100">
        {quiz.prompt}
      </p>

      <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-2">
        {quiz.options.map((opt, idx) => {
          const isChosen = selected === idx;
          const isCorrectOption = idx === quiz.answer_index;
          let style =
            "border-slate-700/80 bg-[#0b1019] text-slate-200 hover:border-sky-400/50 hover:bg-slate-800/70";
          if (hasAnswered && isChosen && isCorrectOption) {
            style = "border-emerald-500/70 bg-emerald-500/15 text-emerald-100";
          } else if (hasAnswered && isChosen && !isCorrectOption) {
            style = "border-rose-500/70 bg-rose-500/15 text-rose-100";
          } else if (hasAnswered && progress.predict_correct && isCorrectOption) {
            style = "border-emerald-500/50 bg-emerald-500/10 text-emerald-200";
          }

          return (
            <button
              key={idx}
              type="button"
              disabled={submitting}
              onClick={() => handleChoose(idx)}
              className={`flex items-start gap-2 rounded-lg border px-3 py-2 text-left text-xs transition ${style}`}
            >
              <span className="mt-0.5 shrink-0 font-mono text-[11px] text-slate-400">
                {String.fromCharCode(65 + idx)}.
              </span>
              <span className="font-mono leading-snug">{opt}</span>
            </button>
          );
        })}
      </div>

      {hasAnswered && (
        <div
          className={`mt-3 rounded-lg border px-3 py-2.5 text-xs leading-relaxed ${
            progress.predict_correct
              ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-100"
              : "border-amber-500/30 bg-amber-500/10 text-amber-100"
          }`}
        >
          <span className="font-semibold">
            {progress.predict_correct ? "Spot on — mechanism check: " : "Mechanism check: "}
          </span>
          {quiz.explanation}
        </div>
      )}
    </section>
  );
}
