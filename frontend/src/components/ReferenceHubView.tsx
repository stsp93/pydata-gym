import { useMemo, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import {
  ArrowUpRight,
  BookOpen,
  Check,
  Copy,
  Database,
  ExternalLink,
  FileSpreadsheet,
  Search,
  Table2,
} from "lucide-react";
import type {
  DatasetCatalogItem,
  DrillCategory,
  LessonSummary,
  ReferenceHubResponse,
} from "../types/api";

interface ReferenceHubViewProps {
  hub: ReferenceHubResponse | null;
  lessonsById: Record<string, LessonSummary>;
  initialSubTab?: "cheatsheets" | "datasets";
  onNavigateLesson: (lessonId: string) => void;
}

const CATEGORY_META: Record<
  DrillCategory,
  { label: string; pill: string; activePill: string }
> = {
  python: {
    label: "Python",
    pill: "bg-emerald-500/15 text-emerald-300",
    activePill: "bg-emerald-500/20 text-emerald-200 ring-1 ring-emerald-500/40",
  },
  numpy: {
    label: "NumPy",
    pill: "bg-sky-500/15 text-sky-300",
    activePill: "bg-sky-500/20 text-sky-200 ring-1 ring-sky-500/40",
  },
  pandas: {
    label: "Pandas",
    pill: "bg-violet-500/15 text-violet-300",
    activePill: "bg-violet-500/20 text-violet-200 ring-1 ring-violet-500/40",
  },
  matplotlib: {
    label: "Matplotlib",
    pill: "bg-cyan-500/15 text-cyan-300",
    activePill: "bg-cyan-500/20 text-cyan-200 ring-1 ring-cyan-500/40",
  },
  sklearn: {
    label: "Scikit-learn",
    pill: "bg-rose-500/15 text-rose-300",
    activePill: "bg-rose-500/20 text-rose-200 ring-1 ring-rose-500/40",
  },
};

export function ReferenceHubView({
  hub,
  lessonsById,
  initialSubTab = "cheatsheets",
  onNavigateLesson,
}: ReferenceHubViewProps) {
  const [subTab, setSubTab] = useState<"cheatsheets" | "datasets">(initialSubTab);
  const [category, setCategory] = useState<"all" | DrillCategory>("all");
  const [query, setQuery] = useState("");
  const [copiedId, setCopiedId] = useState<string | null>(null);
  const [selectedDatasetFile, setSelectedDatasetFile] = useState<string | null>(null);

  const handleCopy = (id: string, text: string) => {
    if (navigator.clipboard) {
      void navigator.clipboard.writeText(text);
    }
    setCopiedId(id);
    window.setTimeout(() => {
      setCopiedId((prev) => (prev === id ? null : prev));
    }, 1500);
  };

  const filteredSheets = useMemo(() => {
    if (!hub) return [];
    const q = query.trim().toLowerCase();
    return hub.cheatsheets.filter((item) => {
      if (category !== "all" && item.category !== category) return false;
      if (!q) return true;
      const hay = [
        item.title,
        item.subtitle,
        item.summary_md,
        item.snippet,
        ...item.symptom_tags,
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }, [hub, category, query]);

  const filteredTables = useMemo(() => {
    if (!hub) return [];
    const q = query.trim().toLowerCase();
    return hub.decision_tables.filter((tbl) => {
      if (category !== "all" && tbl.category !== category) return false;
      if (!q) return true;
      const hay = [
        tbl.title,
        tbl.description,
        ...tbl.headers,
        ...tbl.rows.flat(),
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }, [hub, category, query]);

  const filteredDatasets = useMemo(() => {
    if (!hub) return [];
    const q = query.trim().toLowerCase();
    return hub.datasets.filter((ds) => {
      if (!q) return true;
      const hay = [
        ds.filename,
        ds.title,
        ds.task_type,
        ds.description,
        ...ds.columns.map((c) => c.name),
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }, [hub, query]);

  const activeDataset: DatasetCatalogItem | null = useMemo(() => {
    if (!filteredDatasets.length) return null;
    return (
      filteredDatasets.find((d) => d.filename === selectedDatasetFile) ??
      filteredDatasets[0]
    );
  }, [filteredDatasets, selectedDatasetFile]);

  if (!hub) {
    return (
      <div className="flex flex-1 items-center justify-center text-sm text-slate-400">
        Loading Reference Hub...
      </div>
    );
  }

  return (
    <div className="flex h-full min-h-0 flex-1 flex-col overflow-hidden bg-[#0b0f14]">
      {/* Top Reference Header */}
      <header className="border-b border-slate-800/90 bg-[#101620] px-6 py-4 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-amber-500/15 ring-1 ring-amber-500/35">
              <BookOpen className="h-4 w-4 text-amber-300" />
            </div>
            <div>
              <h2 className="text-base font-semibold text-slate-100">
                Stack Reference Hub &amp; Dataset Explorer
              </h2>
              <p className="text-xs text-slate-400">
                Curated official patterns, ML decision matrices, and live{" "}
                <code className="font-mono text-amber-300/90">LAB_DATA_DIR</code> CSV schemas
              </p>
            </div>
          </div>

          <div className="flex items-center gap-1 rounded-lg bg-[#0a0e14] p-1 ring-1 ring-slate-800">
            <button
              type="button"
              onClick={() => setSubTab("cheatsheets")}
              className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                subTab === "cheatsheets"
                  ? "bg-slate-800 text-amber-300 shadow-sm"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              <Table2 className="h-3.5 w-3.5" />
              Cheat Sheets &amp; Tables
              <span className="rounded bg-slate-700/80 px-1.5 py-0.2 font-mono text-[10px]">
                {hub.cheatsheets.length + hub.decision_tables.length}
              </span>
            </button>

            <button
              type="button"
              onClick={() => setSubTab("datasets")}
              className={`inline-flex items-center gap-1.5 rounded-md px-3 py-1.5 text-xs font-medium transition ${
                subTab === "datasets"
                  ? "bg-slate-800 text-emerald-300 shadow-sm"
                  : "text-slate-400 hover:text-slate-200"
              }`}
            >
              <Database className="h-3.5 w-3.5" />
              Datasets (LAB_DATA_DIR)
              <span className="rounded bg-slate-700/80 px-1.5 py-0.2 font-mono text-[10px]">
                {hub.datasets.length}
              </span>
            </button>
          </div>
        </div>

        {/* Search + Stack Filter Bar */}
        <div className="flex flex-wrap items-center gap-2.5">
          <div className="relative min-w-[240px] flex-1 max-w-md">
            <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-slate-500" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder={
                subTab === "cheatsheets"
                  ? "Search recipe, pitfall, API (e.g. leakage, merge_asof, HistGradientBoosting)..."
                  : "Search CSV filename, task, or column name..."
              }
              className="w-full rounded-md border border-slate-800 bg-[#0a0e14] py-1.5 pl-8 pr-3 text-xs text-slate-100 placeholder:text-slate-500 focus:border-amber-500/70 focus:outline-none"
            />
          </div>

          {subTab === "cheatsheets" && (
            <div className="flex flex-wrap items-center gap-1">
              <button
                type="button"
                onClick={() => setCategory("all")}
                className={`rounded px-2.5 py-1 font-mono text-[11px] transition ${
                  category === "all"
                    ? "bg-slate-700 text-white"
                    : "bg-[#0a0e14] text-slate-400 hover:text-slate-200"
                }`}
              >
                All
              </button>
              {(["python", "numpy", "pandas", "matplotlib", "sklearn"] as const).map((cat) => {
                const active = category === cat;
                const meta = CATEGORY_META[cat];
                return (
                  <button
                    key={cat}
                    type="button"
                    onClick={() => setCategory(cat)}
                    className={`rounded px-2.5 py-1 font-mono text-[11px] transition ${
                      active ? meta.activePill : "bg-[#0a0e14] text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    {meta.label}
                  </button>
                );
              })}
            </div>
          )}
        </div>
      </header>

      {/* Main Content */}
      {subTab === "cheatsheets" ? (
        <div className="min-h-0 flex-1 overflow-y-auto px-6 py-5 space-y-8">
          {/* Interactive Decision Tables */}
          {filteredTables.length > 0 && (
            <section className="space-y-4">
              <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-amber-300/90">
                <Table2 className="h-3.5 w-3.5" />
                Decision Matrices ({filteredTables.length})
              </div>

              <div className="space-y-4">
                {filteredTables.map((tbl) => (
                  <div
                    key={tbl.id}
                    className="overflow-hidden rounded-xl border border-slate-800/90 bg-[#0f151f]"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-800/80 bg-[#121a26] px-4 py-3">
                      <div>
                        <h3 className="text-sm font-semibold text-slate-100">{tbl.title}</h3>
                        {tbl.description && (
                          <p className="mt-0.5 text-xs text-slate-400">{tbl.description}</p>
                        )}
                      </div>
                      <span
                        className={`rounded px-2 py-0.5 font-mono text-[10.5px] font-medium ${
                          CATEGORY_META[tbl.category].pill
                        }`}
                      >
                        {CATEGORY_META[tbl.category].label}
                      </span>
                    </div>

                    <div className="overflow-x-auto">
                      <table className="w-full border-collapse text-left text-xs">
                        <thead>
                          <tr className="border-b border-slate-800/90 bg-[#0b1017] text-[11px] uppercase tracking-wider text-slate-400">
                            {tbl.headers.map((h, i) => (
                              <th key={i} className="px-4 py-2.5 font-semibold">
                                {h}
                              </th>
                            ))}
                          </tr>
                        </thead>
                        <tbody className="divide-y divide-slate-800/60">
                          {tbl.rows.map((row, rIdx) => (
                            <tr key={rIdx} className="hover:bg-slate-800/30">
                              {row.map((cell, cIdx) => (
                                <td
                                  key={cIdx}
                                  className="px-4 py-2.5 align-top text-slate-200 leading-relaxed"
                                >
                                  <ReactMarkdown
                                    remarkPlugins={[remarkGfm, remarkMath]}
                                    rehypePlugins={[rehypeKatex]}
                                    components={{
                                      p: ({ children }) => <span>{children}</span>,
                                      code: ({ children }) => (
                                        <code className="rounded bg-slate-800/90 px-1 py-0.5 font-mono text-[11px] text-sky-200">
                                          {children}
                                        </code>
                                      ),
                                    }}
                                  >
                                    {cell}
                                  </ReactMarkdown>
                                </td>
                              ))}
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          )}

          {/* Code Recipes & Cheat Sheet Cards */}
          <section className="space-y-4">
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-sky-300/90">
              <BookOpen className="h-3.5 w-3.5" />
              Idiomatic Recipes &amp; Pitfall Cards ({filteredSheets.length})
            </div>

            {filteredSheets.length === 0 ? (
              <div className="rounded-xl border border-slate-800 bg-[#0f151f] p-8 text-center text-xs text-slate-400">
                No cheat-sheet cards match &ldquo;{query}&rdquo;. Try clearing your filter or
                searching by API name (e.g. <code className="font-mono">merge_asof</code>,{" "}
                <code className="font-mono">Ridge</code>, <code className="font-mono">zorder</code>).
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
                {filteredSheets.map((card) => (
                  <article
                    key={card.id}
                    className="flex flex-col justify-between rounded-xl border border-slate-800/90 bg-[#0f151f] p-4 space-y-3"
                  >
                    <div className="space-y-2.5">
                      <div className="flex items-start justify-between gap-2">
                        <div className="min-w-0">
                          <h3 className="text-sm font-semibold text-slate-100">{card.title}</h3>
                          {card.subtitle && (
                            <p className="mt-0.5 text-xs text-slate-400">{card.subtitle}</p>
                          )}
                        </div>
                        <span
                          className={`shrink-0 rounded px-2 py-0.5 font-mono text-[10.5px] font-medium ${
                            CATEGORY_META[card.category].pill
                          }`}
                        >
                          {CATEGORY_META[card.category].label}
                        </span>
                      </div>

                      <div className="text-xs leading-relaxed text-slate-300">
                        <ReactMarkdown
                          remarkPlugins={[remarkGfm, remarkMath]}
                          rehypePlugins={[rehypeKatex]}
                          components={{
                            p: ({ children }) => <p className="m-0">{children}</p>,
                            code: ({ children }) => (
                              <code className="rounded bg-slate-800/90 px-1 py-0.5 font-mono text-[11px] text-emerald-300">
                                {children}
                              </code>
                            ),
                          }}
                        >
                          {card.summary_md}
                        </ReactMarkdown>
                      </div>

                      <div className="relative rounded-lg border border-slate-800 bg-[#090d13]">
                        <button
                          type="button"
                          onClick={() => handleCopy(card.id, card.snippet)}
                          className="absolute right-2 top-2 inline-flex items-center gap-1 rounded border border-slate-700/80 bg-[#101620] px-2 py-1 font-mono text-[10px] text-slate-300 transition hover:border-slate-500 hover:text-white"
                          title="Copy code snippet"
                        >
                          {copiedId === card.id ? (
                            <>
                              <Check className="h-3 w-3 text-emerald-400" />
                              Copied
                            </>
                          ) : (
                            <>
                              <Copy className="h-3 w-3" />
                              Copy
                            </>
                          )}
                        </button>
                        <pre className="overflow-x-auto p-3 pr-20 font-mono text-[11.5px] leading-relaxed text-slate-200">
                          {card.snippet}
                        </pre>
                      </div>
                    </div>

                    <div className="flex flex-wrap items-center justify-between gap-2 border-t border-slate-800/80 pt-2.5">
                      <div className="flex flex-wrap gap-1.5">
                        {card.related_lessons.map((lid) => {
                          const summary = lessonsById[lid];
                          return (
                            <button
                              key={lid}
                              type="button"
                              onClick={() => onNavigateLesson(lid)}
                              className="inline-flex items-center gap-1 rounded border border-emerald-500/30 bg-emerald-500/10 px-2 py-0.5 text-[11px] text-emerald-200 transition hover:bg-emerald-500/20"
                            >
                              {summary ? summary.title.split(":")[0] : lid}
                              <ArrowUpRight className="h-3 w-3" />
                            </button>
                          );
                        })}
                      </div>

                      {card.doc_url && (
                        <a
                          href={card.doc_url}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="inline-flex items-center gap-1 text-[11px] font-medium text-sky-300 hover:text-sky-200"
                        >
                          {card.doc_label || "Official Docs"}
                          <ExternalLink className="h-3 w-3" />
                        </a>
                      )}
                    </div>
                  </article>
                ))}
              </div>
            )}
          </section>
        </div>
      ) : (
        /* Dataset Explorer Sub-View */
        <div className="flex min-h-0 flex-1 overflow-hidden">
          {/* Left Dataset List */}
          <aside className="flex w-72 xl:w-80 shrink-0 flex-col border-r border-slate-800/90 bg-[#0e131b] overflow-y-auto divide-y divide-slate-800/60">
            {filteredDatasets.map((ds) => {
              const selected = activeDataset?.filename === ds.filename;
              return (
                <button
                  key={ds.filename}
                  type="button"
                  onClick={() => setSelectedDatasetFile(ds.filename)}
                  className={`flex w-full items-start gap-2.5 px-3.5 py-3 text-left transition ${
                    selected
                      ? "bg-emerald-500/15 text-emerald-100"
                      : "text-slate-300 hover:bg-slate-800/50"
                  }`}
                >
                  <FileSpreadsheet
                    className={`mt-0.5 h-4 w-4 shrink-0 ${
                      selected ? "text-emerald-400" : "text-slate-500"
                    }`}
                  />
                  <div className="min-w-0 flex-1">
                    <div className="truncate font-mono text-xs font-semibold">{ds.filename}</div>
                    <div className="mt-0.5 truncate text-[11px] text-slate-400">{ds.title}</div>
                    <div className="mt-1.5 flex flex-wrap items-center gap-1.5 font-mono text-[10px]">
                      <span className="rounded bg-slate-800 px-1.5 py-0.5 text-slate-300">
                        {ds.rows}×{ds.cols}
                      </span>
                      <span className="rounded bg-slate-800 px-1.5 py-0.5 text-slate-400">
                        {ds.size_kb} KB
                      </span>
                    </div>
                  </div>
                </button>
              );
            })}
            {filteredDatasets.length === 0 && (
              <div className="p-4 text-center text-xs text-slate-500">
                No bundled CSVs match &ldquo;{query}&rdquo;.
              </div>
            )}
          </aside>

          {/* Right Dataset Inspector */}
          {activeDataset ? (
            <div className="min-h-0 flex-1 overflow-y-auto px-6 py-5 space-y-6">
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-800/80 pb-4">
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="rounded bg-emerald-500/15 px-2 py-0.5 font-mono text-xs font-semibold text-emerald-300">
                      {activeDataset.filename}
                    </span>
                    <span className="rounded bg-sky-500/15 px-2 py-0.5 text-[11px] text-sky-300">
                      {activeDataset.task_type}
                    </span>
                  </div>
                  <h3 className="text-lg font-semibold text-slate-50">{activeDataset.title}</h3>
                  <p className="text-xs leading-relaxed text-slate-300 max-w-3xl">
                    {activeDataset.description}
                  </p>
                  <p className="text-[11px] text-slate-500">
                    Provenance / License: {activeDataset.license_source} ·{" "}
                    <span className="font-mono text-slate-400">
                      {activeDataset.rows} rows × {activeDataset.cols} cols ({activeDataset.size_kb} KB)
                    </span>
                  </p>
                </div>
              </div>

              {/* Copyable LAB_DATA_DIR Load Snippet */}
              <div className="space-y-2">
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Load in Editor (`LAB_DATA_DIR`)
                  </h4>
                  <button
                    type="button"
                    onClick={() => handleCopy(activeDataset.filename, activeDataset.load_snippet)}
                    className="inline-flex items-center gap-1.5 rounded-md border border-emerald-500/35 bg-emerald-500/15 px-2.5 py-1 text-xs font-medium text-emerald-200 transition hover:bg-emerald-500/25"
                  >
                    {copiedId === activeDataset.filename ? (
                      <>
                        <Check className="h-3.5 w-3.5 text-emerald-400" />
                        Snippet Copied
                      </>
                    ) : (
                      <>
                        <Copy className="h-3.5 w-3.5" />
                        Copy pd.read_csv Snippet
                      </>
                    )}
                  </button>
                </div>
                <pre className="overflow-x-auto rounded-lg border border-slate-800 bg-[#090d13] p-3 font-mono text-xs text-slate-200">
                  {activeDataset.load_snippet}
                </pre>
              </div>

              {/* Used in Lessons */}
              {activeDataset.related_lessons.length > 0 && (
                <div className="space-y-2">
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    Used in Lessons
                  </h4>
                  <div className="flex flex-wrap gap-1.5">
                    {activeDataset.related_lessons.map((lid) => {
                      const summary = lessonsById[lid];
                      return (
                        <button
                          key={lid}
                          type="button"
                          onClick={() => onNavigateLesson(lid)}
                          className="inline-flex items-center gap-1 rounded-md border border-sky-500/30 bg-sky-500/10 px-2.5 py-1 text-xs text-sky-200 transition hover:bg-sky-500/20"
                        >
                          {summary ? summary.title : lid}
                          <ArrowUpRight className="h-3.5 w-3.5" />
                        </button>
                      );
                    })}
                  </div>
                </div>
              )}

              {/* Column Schema Table */}
              <div className="space-y-2">
                <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                  Column Schema ({activeDataset.cols} Columns)
                </h4>
                <div className="overflow-x-auto rounded-xl border border-slate-800/90 bg-[#0f151f]">
                  <table className="w-full border-collapse text-left text-xs">
                    <thead>
                      <tr className="border-b border-slate-800 bg-[#0b1017] text-[10.5px] uppercase tracking-wider text-slate-400">
                        <th className="px-3.5 py-2">Column</th>
                        <th className="px-3.5 py-2">Dtype</th>
                        <th className="px-3.5 py-2">Missing (NaN)</th>
                        <th className="px-3.5 py-2">Sample Values</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60 font-mono text-[11.5px]">
                      {activeDataset.columns.map((col) => (
                        <tr key={col.name} className="hover:bg-slate-800/30">
                          <td className="px-3.5 py-2 font-semibold text-slate-100">{col.name}</td>
                          <td className="px-3.5 py-2 text-sky-300">{col.dtype}</td>
                          <td className="px-3.5 py-2">
                            {col.missing_count > 0 ? (
                              <span className="rounded bg-amber-500/20 px-1.5 py-0.5 text-amber-300">
                                {col.missing_count} NaN
                              </span>
                            ) : (
                              <span className="text-slate-500">0</span>
                            )}
                          </td>
                          <td className="px-3.5 py-2 text-slate-400">
                            {col.sample_values.join(", ")}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* First 5 Rows Preview */}
              {activeDataset.preview_rows.length > 0 && (
                <div className="space-y-2">
                  <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
                    First 5 Rows Preview
                  </h4>
                  <div className="overflow-x-auto rounded-xl border border-slate-800/90 bg-[#0f151f]">
                    <table className="w-full border-collapse text-left font-mono text-[11px]">
                      <thead>
                        <tr className="border-b border-slate-800 bg-[#0b1017] text-slate-400">
                          {activeDataset.columns.map((c) => (
                            <th key={c.name} className="whitespace-nowrap px-3 py-2 font-semibold">
                              {c.name}
                            </th>
                          ))}
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-800/60">
                        {activeDataset.preview_rows.map((row, idx) => (
                          <tr key={idx} className="hover:bg-slate-800/30">
                            {activeDataset.columns.map((c) => (
                              <td
                                key={c.name}
                                className={`whitespace-nowrap px-3 py-1.5 ${
                                  row[c.name] === "NaN"
                                    ? "italic text-amber-400/80"
                                    : "text-slate-200"
                                }`}
                              >
                                {row[c.name]}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="flex flex-1 items-center justify-center text-xs text-slate-500">
              Select a dataset to inspect its schema.
            </div>
          )}
        </div>
      )}
    </div>
  );
}
