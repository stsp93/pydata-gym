import { useEffect, useRef, useState } from "react";
import { EditorState, Prec } from "@codemirror/state";
import {
  EditorView,
  highlightActiveLine,
  highlightActiveLineGutter,
  keymap,
  lineNumbers,
} from "@codemirror/view";
import { defaultKeymap, history, historyKeymap, indentWithTab } from "@codemirror/commands";
import { python } from "@codemirror/lang-python";
import {
  HighlightStyle,
  bracketMatching,
  indentOnInput,
  indentUnit,
  syntaxHighlighting,
} from "@codemirror/language";
import { closeBrackets, closeBracketsKeymap } from "@codemirror/autocomplete";
import { tags } from "@lezer/highlight";
import { ArrowUpRight, Check, CheckCheck, Copy, Database, Loader2, Play, RotateCcw, X } from "lucide-react";
import type { DatasetCatalogItem } from "../types/api";

const labEditorTheme = EditorView.theme(
  {
    "&": {
      backgroundColor: "#0c1118",
      color: "#e2e8f0",
      fontSize: "13px",
      height: "100%",
    },
    ".cm-content": {
      caretColor: "#34d399",
      padding: "12px 0",
      lineHeight: "1.6",
    },
    ".cm-cursor, .cm-dropCursor": {
      borderLeftColor: "#34d399",
      borderLeftWidth: "2px",
    },
    "&.cm-focused .cm-selectionBackground, .cm-selectionBackground, .cm-content ::selection": {
      backgroundColor: "rgba(16, 185, 129, 0.22)",
    },
    ".cm-gutters": {
      backgroundColor: "#0c1118",
      color: "#475569",
      border: "none",
      borderRight: "1px solid #1b2432",
      paddingRight: "6px",
    },
    ".cm-activeLineGutter": {
      backgroundColor: "#131c29",
      color: "#94a3b8",
    },
    ".cm-activeLine": {
      backgroundColor: "rgba(30, 41, 59, 0.38)",
    },
    ".cm-matchingBracket": {
      backgroundColor: "rgba(56, 189, 248, 0.2)",
      outline: "1px solid rgba(56, 189, 248, 0.5)",
    },
  },
  { dark: true }
);

const labHighlightStyle = HighlightStyle.define([
  { tag: [tags.keyword, tags.operatorKeyword, tags.controlKeyword], color: "#c084fc" },
  { tag: [tags.definition(tags.function(tags.variableName)), tags.function(tags.variableName)], color: "#60a5fa" },
  { tag: [tags.string, tags.special(tags.string)], color: "#34d399" },
  { tag: [tags.number, tags.bool, tags.null], color: "#fbbf24" },
  { tag: [tags.comment], color: "#64748b", fontStyle: "italic" },
  { tag: [tags.className, tags.typeName, tags.self], color: "#38bdf8" },
  { tag: [tags.operator, tags.punctuation], color: "#94a3b8" },
  { tag: [tags.propertyName], color: "#7dd3fc" },
]);

interface CodeEditorPaneProps {
  lessonId: string;
  code: string;
  saveStatus: "saved" | "saving" | "dirty";
  isRunning: boolean;
  runningMode: "run" | "test" | null;
  testButtonLabel?: string;
  datasets?: DatasetCatalogItem[];
  onOpenDatasetExplorer?: () => void;
  onChange: (nextCode: string) => void;
  onRun: () => void;
  onRunTests: () => void;
  onReset: () => void;
}

export function CodeEditorPane({
  lessonId,
  code,
  saveStatus,
  isRunning,
  runningMode,
  testButtonLabel = "Run Tests",
  datasets,
  onOpenDatasetExplorer,
  onChange,
  onRun,
  onRunTests,
  onReset,
}: CodeEditorPaneProps) {
  const hostRef = useRef<HTMLDivElement | null>(null);
  const viewRef = useRef<EditorView | null>(null);
  const callbacksRef = useRef({ onChange, onRun, onRunTests });
  callbacksRef.current = { onChange, onRun, onRunTests };
  const [datasetsOpen, setDatasetsOpen] = useState(false);
  const [copiedDs, setCopiedDs] = useState<string | null>(null);

  const handleCopySnippet = (filename: string, snippet: string) => {
    if (navigator.clipboard) {
      void navigator.clipboard.writeText(snippet);
    }
    setCopiedDs(filename);
    window.setTimeout(() => setCopiedDs((p) => (p === filename ? null : p)), 1400);
  };

  // Create editor once
  useEffect(() => {
    if (!hostRef.current) return;

    const runShortcutKeymap = Prec.highest(
      keymap.of([
        {
          key: "Mod-Enter",
          run: () => {
            callbacksRef.current.onRun();
            return true;
          },
        },
        {
          key: "Mod-Shift-Enter",
          run: () => {
            callbacksRef.current.onRunTests();
            return true;
          },
        },
      ])
    );

    const state = EditorState.create({
      doc: code,
      extensions: [
        lineNumbers(),
        highlightActiveLineGutter(),
        highlightActiveLine(),
        history(),
        indentOnInput(),
        bracketMatching(),
        closeBrackets(),
        indentUnit.of("    "),
        python(),
        labEditorTheme,
        syntaxHighlighting(labHighlightStyle),
        runShortcutKeymap,
        keymap.of([indentWithTab, ...closeBracketsKeymap, ...defaultKeymap, ...historyKeymap]),
        EditorView.updateListener.of((update) => {
          if (update.docChanged) {
            callbacksRef.current.onChange(update.state.doc.toString());
          }
        }),
      ],
    });

    const view = new EditorView({
      state,
      parent: hostRef.current,
    });
    viewRef.current = view;

    return () => {
      view.destroy();
      viewRef.current = null;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [lessonId]);

  // Keep editor synced when external updates occur (reset or load solution)
  useEffect(() => {
    const view = viewRef.current;
    if (!view) return;
    const currentDoc = view.state.doc.toString();
    if (currentDoc !== code) {
      view.dispatch({
        changes: { from: 0, to: currentDoc.length, insert: code },
      });
    }
  }, [code]);

  return (
    <div className="relative flex h-full min-h-0 flex-col bg-[#0c1118]">
      {/* Editor Toolbar */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800/90 bg-[#101620] px-3 py-2">
        <div className="flex items-center gap-2 min-w-0">
          <span className="truncate rounded bg-slate-800/90 px-2 py-0.5 font-mono text-xs text-slate-200">
            solution.py
          </span>
          <span className="hidden font-mono text-[11px] text-slate-500 2xl:inline">
            {saveStatus === "saving"
              ? "Saving..."
              : saveStatus === "dirty"
              ? "Unsaved"
              : "Saved"}
          </span>
        </div>

        <div className="flex items-center gap-1.5 shrink-0">
          {datasets && datasets.length > 0 && (
            <button
              type="button"
              onClick={() => setDatasetsOpen((v) => !v)}
              title="Inspect bundled LAB_DATA_DIR CSV schemas"
              className={`inline-flex items-center gap-1 rounded-md border px-2 py-1.5 text-xs font-medium transition ${
                datasetsOpen
                  ? "border-amber-500/50 bg-amber-500/15 text-amber-200"
                  : "border-slate-700/90 bg-slate-800/70 text-slate-300 hover:border-slate-600 hover:text-slate-100"
              }`}
            >
              <Database className="h-3.5 w-3.5" />
              <span className="hidden lg:inline">Datasets</span>
            </button>
          )}

          <button
            type="button"
            onClick={onReset}
            disabled={isRunning}
            title="Reset code to lesson starter template"
            className="inline-flex items-center gap-1 rounded-md border border-slate-700/90 bg-slate-800/70 px-2 py-1.5 text-xs font-medium text-slate-300 transition hover:border-slate-600 hover:text-slate-100 disabled:opacity-50"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            <span className="hidden lg:inline">Reset</span>
          </button>

          <button
            type="button"
            onClick={onRun}
            disabled={isRunning}
            title="Run Code (Cmd/Ctrl + Enter)"
            className="inline-flex items-center gap-1.5 rounded-md border border-sky-500/40 bg-sky-500/15 px-2.5 py-1.5 text-xs font-medium text-sky-200 transition hover:bg-sky-500/25 disabled:opacity-50"
          >
            {isRunning && runningMode === "run" ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
            ) : (
              <Play className="h-3.5 w-3.5 fill-current" />
            )}
            Run
            <span className="hidden font-mono text-[10px] text-sky-300/75 xl:inline">⌘↵</span>
          </button>

          <button
            type="button"
            onClick={onRunTests}
            disabled={isRunning}
            title="Run Lesson Tests (Cmd/Ctrl + Shift + Enter)"
            className="inline-flex items-center gap-1.5 rounded-md bg-emerald-600 px-2.5 py-1.5 text-xs font-semibold text-white shadow-sm transition hover:bg-emerald-500 disabled:opacity-50"
          >
            {isRunning && runningMode === "test" ? (
              <Loader2 className="h-3.5 w-3.5 animate-spin" />
            ) : (
              <CheckCheck className="h-3.5 w-3.5" />
            )}
            {testButtonLabel}
            <span className="hidden font-mono text-[10px] text-emerald-100/80 xl:inline">⇧⌘↵</span>
          </button>
        </div>
      </div>

      {/* Quick Dataset Schema Popover */}
      {datasetsOpen && datasets && datasets.length > 0 && (
        <div className="absolute right-3 top-12 z-30 w-[340px] max-w-[calc(100%-1.5rem)] max-h-80 overflow-y-auto rounded-xl border border-slate-700/90 bg-[#0f1622] p-3 shadow-2xl">
          <div className="mb-2 flex items-center justify-between border-b border-slate-800 pb-2">
            <div className="flex items-center gap-1.5 text-xs font-semibold text-amber-300">
              <Database className="h-3.5 w-3.5" />
              Bundled CSVs (LAB_DATA_DIR)
            </div>
            <div className="flex items-center gap-2">
              {onOpenDatasetExplorer && (
                <button
                  type="button"
                  onClick={() => {
                    setDatasetsOpen(false);
                    onOpenDatasetExplorer();
                  }}
                  className="inline-flex items-center gap-0.5 text-[11px] text-sky-300 hover:text-sky-200"
                >
                  Explorer
                  <ArrowUpRight className="h-3 w-3" />
                </button>
              )}
              <button
                type="button"
                onClick={() => setDatasetsOpen(false)}
                className="text-slate-400 hover:text-slate-200"
              >
                <X className="h-3.5 w-3.5" />
              </button>
            </div>
          </div>

          <ul className="space-y-2">
            {datasets.map((ds) => (
              <li
                key={ds.filename}
                className="rounded-lg border border-slate-800/90 bg-[#0a0f17] p-2.5 text-xs"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="truncate font-mono text-[11.5px] font-semibold text-emerald-300">
                    {ds.filename}
                  </span>
                  <button
                    type="button"
                    onClick={() => handleCopySnippet(ds.filename, ds.load_snippet)}
                    className="inline-flex shrink-0 items-center gap-1 rounded border border-slate-700 bg-slate-800/80 px-1.5 py-0.5 font-mono text-[10px] text-slate-300 hover:text-white"
                  >
                    {copiedDs === ds.filename ? (
                      <>
                        <Check className="h-2.5 w-2.5 text-emerald-400" />
                        Copied
                      </>
                    ) : (
                      <>
                        <Copy className="h-2.5 w-2.5" />
                        Copy
                      </>
                    )}
                  </button>
                </div>
                <div className="mt-0.5 font-mono text-[10px] text-slate-500">
                  {ds.rows} rows × {ds.cols} cols · {ds.task_type}
                </div>
                <div className="mt-1.5 flex flex-wrap gap-1">
                  {ds.columns.slice(0, 8).map((c) => (
                    <span
                      key={c.name}
                      className="rounded bg-slate-800/80 px-1.5 py-0.2 font-mono text-[10px] text-slate-300"
                    >
                      {c.name}
                    </span>
                  ))}
                  {ds.columns.length > 8 && (
                    <span className="font-mono text-[10px] text-slate-500">
                      +{ds.columns.length - 8} more
                    </span>
                  )}
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* CodeMirror mount */}
      <div ref={hostRef} className="min-h-0 flex-1 overflow-hidden" />
    </div>
  );
}
