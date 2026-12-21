import { useEffect, useState } from "react";
import {
  AlertTriangle,
  BarChart3,
  CheckCircle2,
  ChevronDown,
  ChevronRight,
  Clock,
  Download,
  Terminal,
  TestTube2,
  XCircle,
} from "lucide-react";
import type { ExecuteResponse } from "../types/api";

interface OutputPanelProps {
  result: ExecuteResponse | null;
  testCode: string;
  isRunning: boolean;
}

type OutputTab = "tests" | "console" | "plots";

export function OutputPanel({ result, testCode, isRunning }: OutputPanelProps) {
  const [activeTab, setActiveTab] = useState<OutputTab>("console");
  const [showTestCode, setShowTestCode] = useState(false);

  useEffect(() => {
    if (!result) return;
    if (result.mode === "test") {
      setActiveTab("tests");
    } else if (result.figures.length > 0 && result.success) {
      setActiveTab("plots");
    } else {
      setActiveTab("console");
    }
  }, [result]);

  const passedCount = result ? result.tests.filter((t) => t.passed).length : 0;
  const totalTests = result ? result.tests.length : 0;
  const plotCount = result ? result.figures.length : 0;
  const hasStderr = Boolean(result && result.stderr.trim().length > 0);

  return (
    <div className="flex h-full min-h-0 flex-col border-t border-slate-800/90 bg-[#0b0f16]">
      {/* Header Tabs */}
      <div className="flex items-center justify-between border-b border-slate-800/90 bg-[#101620] px-3 py-1.5">
        <div className="flex items-center gap-1">
          <button
            type="button"
            onClick={() => setActiveTab("tests")}
            className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-medium transition ${
              activeTab === "tests"
                ? "bg-slate-800 text-slate-100"
                : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <TestTube2 className="h-3.5 w-3.5" />
            Tests
            {result && result.mode === "test" && totalTests > 0 && (
              <span
                className={`rounded-full px-1.5 py-0.2 font-mono text-[10px] ${
                  result.all_passed
                    ? "bg-emerald-500/20 text-emerald-300"
                    : "bg-rose-500/20 text-rose-300"
                }`}
              >
                {passedCount}/{totalTests}
              </span>
            )}
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("console")}
            className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-medium transition ${
              activeTab === "console"
                ? "bg-slate-800 text-slate-100"
                : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <Terminal className="h-3.5 w-3.5" />
            Console
            {hasStderr && <span className="h-1.5 w-1.5 rounded-full bg-rose-400" />}
          </button>

          <button
            type="button"
            onClick={() => setActiveTab("plots")}
            className={`inline-flex items-center gap-1.5 rounded-md px-2.5 py-1 text-xs font-medium transition ${
              activeTab === "plots"
                ? "bg-slate-800 text-slate-100"
                : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <BarChart3 className="h-3.5 w-3.5" />
            Plots
            {plotCount > 0 && (
              <span className="rounded-full bg-sky-500/20 px-1.5 py-0.2 font-mono text-[10px] text-sky-300">
                {plotCount}
              </span>
            )}
          </button>
        </div>

        {/* Status & Duration */}
        <div className="flex items-center gap-2 text-[11px] font-mono">
          {isRunning && <span className="text-sky-300">Executing in .venv...</span>}
          {!isRunning && result && (
            <>
              {result.timed_out && (
                <span className="inline-flex items-center gap-1 rounded bg-rose-500/20 px-1.5 py-0.5 text-rose-300">
                  <AlertTriangle className="h-3 w-3" /> TIMEOUT (5s)
                </span>
              )}
              <span className="inline-flex items-center gap-1 text-slate-400">
                <Clock className="h-3 w-3" />
                {result.duration_ms} ms
              </span>
            </>
          )}
        </div>
      </div>

      {/* Body */}
      <div className="min-h-0 flex-1 overflow-y-auto p-3">
        {!result && !isRunning && (
          <div className="flex h-full flex-col items-center justify-center text-center text-xs text-slate-500">
            <Terminal className="mb-2 h-5 w-5 text-slate-600" />
            <p>
              Click <span className="font-semibold text-slate-300">Run Code</span> (⌘↵) to inspect
              stdout & plots, or <span className="font-semibold text-emerald-400">Run Tests</span>{" "}
              (⇧⌘↵) to verify assertions.
            </p>
          </div>
        )}

        {activeTab === "tests" && result && (
          <div className="space-y-3">
            {result.mode === "test" ? (
              <>
                <div
                  className={`flex items-center justify-between rounded-lg border px-3 py-2 text-xs ${
                    result.all_passed
                      ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-200"
                      : "border-rose-500/40 bg-rose-500/10 text-rose-200"
                  }`}
                >
                  <div className="flex items-center gap-2 font-medium">
                    {result.all_passed ? (
                      <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                    ) : (
                      <XCircle className="h-4 w-4 text-rose-400" />
                    )}
                    {result.all_passed
                      ? `All ${totalTests} checks passed! Lesson completed & scheduled for spaced review.`
                      : `${passedCount} of ${totalTests} checks passed. Inspect failing assertions below.`}
                  </div>
                </div>

                <ul className="space-y-1.5">
                  {result.tests.map((test, idx) => (
                    <li
                      key={idx}
                      className={`rounded-lg border px-3 py-2 text-xs ${
                        test.passed
                          ? "border-emerald-500/20 bg-[#0f171c]"
                          : "border-rose-500/35 bg-[#1b1015]"
                      }`}
                    >
                      <div className="flex items-start justify-between gap-2">
                        <div className="flex items-start gap-2 min-w-0">
                          {test.passed ? (
                            <CheckCircle2 className="mt-0.5 h-3.5 w-3.5 shrink-0 text-emerald-400" />
                          ) : (
                            <XCircle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-rose-400" />
                          )}
                          <span className="break-all font-mono text-[11.5px] text-slate-200">
                            {test.name}
                          </span>
                        </div>
                        <span
                          className={`shrink-0 rounded px-1.5 py-0.5 font-mono text-[10px] font-semibold uppercase ${
                            test.passed
                              ? "bg-emerald-500/15 text-emerald-300"
                              : "bg-rose-500/20 text-rose-300"
                          }`}
                        >
                          {test.passed ? "PASS" : "FAIL"}
                        </span>
                      </div>
                      {!test.passed && test.message && (
                        <pre className="mt-2 overflow-x-auto whitespace-pre-wrap rounded bg-black/40 p-2 font-mono text-[11px] text-rose-200">
                          {test.message}
                        </pre>
                      )}
                    </li>
                  ))}
                </ul>

                {result.stderr && (
                  <div className="rounded-lg border border-rose-500/30 bg-[#180f14] p-2.5">
                    <div className="mb-1 font-mono text-[10px] uppercase tracking-wider text-rose-300">
                      Traceback / Stderr
                    </div>
                    <pre className="overflow-x-auto whitespace-pre-wrap font-mono text-[11.5px] text-rose-200">
                      {result.stderr}
                    </pre>
                  </div>
                )}
              </>
            ) : (
              <div className="rounded-lg border border-slate-800 bg-[#101621] p-3 text-xs text-slate-400">
                Last execution was in <span className="font-mono text-sky-300">Run Code</span> mode.
                Click <span className="font-semibold text-emerald-300">Run Tests</span> to evaluate
                all lesson assertions.
              </div>
            )}

            {/* Collapsible Lesson Test Inspector */}
            <div className="rounded-lg border border-slate-800/80 bg-[#0d121a]">
              <button
                type="button"
                onClick={() => setShowTestCode((v) => !v)}
                className="flex w-full items-center gap-1.5 px-3 py-2 text-left font-mono text-[11px] text-slate-400 hover:text-slate-200"
              >
                {showTestCode ? (
                  <ChevronDown className="h-3.5 w-3.5" />
                ) : (
                  <ChevronRight className="h-3.5 w-3.5" />
                )}
                Inspect Lesson Assertions (`test_code`)
              </button>
              {showTestCode && (
                <pre className="border-t border-slate-800/80 overflow-x-auto p-3 font-mono text-[11px] leading-relaxed text-slate-300">
                  {testCode}
                </pre>
              )}
            </div>
          </div>
        )}

        {activeTab === "console" && result && (
          <div className="space-y-3 font-mono text-xs">
            {result.stdout ? (
              <div>
                <div className="mb-1 text-[10px] uppercase tracking-wider text-slate-500">
                  stdout
                </div>
                <pre className="whitespace-pre-wrap rounded-lg border border-slate-800 bg-[#070a0f] p-3 leading-relaxed text-slate-200">
                  {result.stdout}
                </pre>
              </div>
            ) : null}

            {result.stderr ? (
              <div>
                <div className="mb-1 text-[10px] uppercase tracking-wider text-rose-400">
                  stderr
                </div>
                <pre className="whitespace-pre-wrap rounded-lg border border-rose-500/35 bg-[#170e13] p-3 leading-relaxed text-rose-200">
                  {result.stderr}
                </pre>
              </div>
            ) : null}

            {!result.stdout && !result.stderr && (
              <div className="rounded-lg border border-slate-800 bg-[#0d121a] p-3 text-slate-400">
                Process exited cleanly (exit code {result.exit_code}) with no console output.
                {result.figures.length > 0 && " Check the Plots tab for rendered figures."}
              </div>
            )}
          </div>
        )}

        {activeTab === "plots" && result && (
          <div>
            {result.figures.length === 0 ? (
              <div className="rounded-lg border border-slate-800 bg-[#0d121a] p-4 text-center text-xs text-slate-400">
                No Matplotlib figures captured in the last run. Use{" "}
                <code className="font-mono text-sky-300">plt.show()</code> or{" "}
                <code className="font-mono text-sky-300">plt.savefig("plot.png")</code> to render
                plots here.
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-3">
                {result.figures.map((fig, idx) => (
                  <div
                    key={idx}
                    className="overflow-hidden rounded-xl border border-slate-700/80 bg-[#101621]"
                  >
                    <div className="flex items-center justify-between border-b border-slate-800 px-3 py-1.5">
                      <span className="font-mono text-[11px] text-slate-300">{fig.name}</span>
                      <a
                        href={fig.data_url}
                        download={`${fig.name.toLowerCase().replace(/\s+/g, "-")}.png`}
                        className="inline-flex items-center gap-1 rounded px-2 py-0.5 text-[11px] text-slate-400 hover:bg-slate-800 hover:text-slate-100"
                      >
                        <Download className="h-3 w-3" /> PNG
                      </a>
                    </div>
                    <div className="flex justify-center bg-white p-3">
                      <img
                        src={fig.data_url}
                        alt={fig.name}
                        className="max-h-80 w-auto object-contain"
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
  );
}
