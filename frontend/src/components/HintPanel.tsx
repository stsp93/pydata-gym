import { useEffect, useState } from "react";
import { Eye, Lightbulb, Loader2, Sparkles } from "lucide-react";

interface HintPanelProps {
  lessonId: string;
  revealedHints: string[];
  totalHints: number;
  hasSolution: boolean;
  onRevealNextHint: () => Promise<void>;
  onRevealSolution: () => Promise<string | null>;
  onApplySolution: (code: string) => void;
}

export function HintPanel({
  lessonId,
  revealedHints,
  totalHints,
  hasSolution,
  onRevealNextHint,
  onRevealSolution,
  onApplySolution,
}: HintPanelProps) {
  const [loadingAction, setLoadingAction] = useState<string | null>(null);
  const [confirmSolution, setConfirmSolution] = useState(false);
  const [solutionCode, setSolutionCode] = useState<string | null>(null);

  useEffect(() => {
    setConfirmSolution(false);
    setSolutionCode(null);
  }, [lessonId]);

  const remainingHints = Math.max(0, totalHints - revealedHints.length);

  const handleNextHint = async () => {
    setLoadingAction("hint");
    try {
      await onRevealNextHint();
    } finally {
      setLoadingAction(null);
    }
  };

  const handleRevealSolution = async () => {
    if (!confirmSolution) {
      setConfirmSolution(true);
      return;
    }
    setLoadingAction("solution");
    try {
      const code = await onRevealSolution();
      setSolutionCode(code);
    } finally {
      setLoadingAction(null);
    }
  };

  return (
    <section className="rounded-xl border border-slate-800 bg-[#101621] p-4">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <span className="flex h-6 w-6 items-center justify-center rounded-md bg-amber-500/15 text-amber-400">
            <Lightbulb className="h-3.5 w-3.5" />
          </span>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-200">
            Hints & Guidance
          </h3>
        </div>
      </div>

      {/* Action buttons */}
      <div className="mt-3 flex flex-wrap items-center gap-2">
        <button
          type="button"
          disabled={remainingHints === 0 || loadingAction !== null}
          onClick={handleNextHint}
          className="inline-flex items-center gap-1.5 rounded-lg border border-amber-500/40 bg-amber-500/10 px-3 py-1.5 text-xs font-medium text-amber-200 transition hover:bg-amber-500/20 disabled:cursor-not-allowed disabled:opacity-45"
        >
          {loadingAction === "hint" ? (
            <Loader2 className="h-3.5 w-3.5 animate-spin" />
          ) : (
            <Sparkles className="h-3.5 w-3.5" />
          )}
          {remainingHints > 0
            ? `Get Hint ${revealedHints.length + 1} of ${totalHints}`
            : `All ${totalHints} Hints Revealed`}
        </button>

        {hasSolution && !solutionCode && (
          <button
            type="button"
            disabled={loadingAction !== null}
            onClick={handleRevealSolution}
            className={`ml-auto inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs font-medium transition ${
              confirmSolution
                ? "border-rose-500/50 bg-rose-500/15 text-rose-200 hover:bg-rose-500/25"
                : "border-slate-700 bg-slate-800/70 text-slate-300 hover:border-slate-600 hover:text-slate-100"
            }`}
          >
            <Eye className="h-3.5 w-3.5" />
            {confirmSolution ? "Click Again to Reveal Solution" : "Solution"}
          </button>
        )}
      </div>

      {/* Progressive static hints */}
      {revealedHints.length > 0 && (
        <ol className="mt-3 space-y-2">
          {revealedHints.map((hint, idx) => (
            <li
              key={idx}
              className="rounded-lg border border-amber-500/25 bg-[#151c28] px-3 py-2 text-xs leading-relaxed text-slate-200"
            >
              <span className="mr-1.5 font-mono font-semibold text-amber-400">
                Hint {idx + 1}:
              </span>
              {hint}
            </li>
          ))}
        </ol>
      )}

      {/* Revealed Reference Solution */}
      {solutionCode && (
        <div className="mt-3 overflow-hidden rounded-lg border border-slate-700 bg-[#0b1017]">
          <div className="flex items-center justify-between border-b border-slate-800 px-3 py-1.5">
            <span className="font-mono text-[11px] text-slate-400">Reference Solution</span>
            <button
              type="button"
              onClick={() => onApplySolution(solutionCode)}
              className="rounded bg-emerald-500/15 px-2 py-0.5 text-[11px] font-medium text-emerald-300 hover:bg-emerald-500/25"
            >
              Load into Editor
            </button>
          </div>
          <pre className="max-h-64 overflow-auto p-3 font-mono text-[11.5px] leading-relaxed text-slate-200">
            {solutionCode}
          </pre>
        </div>
      )}
    </section>
  );
}
