import { FolderCode, Layers } from "lucide-react";
import type { TrackWithLessons } from "../types/api";

interface TrackStubViewProps {
  track: TrackWithLessons;
}

export function TrackStubView({ track }: TrackStubViewProps) {
  const accentText = track.accent === "amber" ? "text-amber-300" : "text-sky-300";
  const accentBorder = track.accent === "amber" ? "border-amber-500/35" : "border-sky-500/35";
  const accentBg = track.accent === "amber" ? "bg-amber-500/10" : "bg-sky-500/10";

  return (
    <div className="flex-1 overflow-y-auto bg-[#0b0f14] px-8 py-10">
      <div className="mx-auto max-w-3xl space-y-6">
        <div className={`rounded-2xl border ${accentBorder} bg-[#101621] p-6`}>
          <div className="flex flex-wrap items-center gap-2">
            <span
              className={`inline-flex items-center gap-1.5 rounded-full border ${accentBorder} ${accentBg} px-2.5 py-0.5 font-mono text-[11px] font-medium ${accentText}`}
            >
              <Layers className="h-3.5 w-3.5" />
              Schema-Ready Track Stub
            </span>
            <span className="font-mono text-xs text-slate-500">curriculum/{track.id}/</span>
          </div>

          <h2 className="mt-3 text-2xl font-semibold tracking-tight text-slate-50">
            {track.title}
          </h2>
          <p className="mt-2 text-sm leading-relaxed text-slate-300">{track.description}</p>
        </div>

        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400">
            Planned Module Architecture
          </h3>
          <div className="mt-3 grid grid-cols-1 gap-3 sm:grid-cols-2">
            {track.modules.map((mod) => (
              <div
                key={mod.id}
                className="rounded-xl border border-slate-800 bg-[#101620] p-4"
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="font-mono text-[11px] text-slate-500">Module {mod.order}</span>
                  <span className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-[10px] text-slate-400">
                    {mod.id}
                  </span>
                </div>
                <h4 className="mt-1.5 text-sm font-semibold text-slate-100">{mod.title}</h4>
                <p className="mt-1 text-xs leading-relaxed text-slate-400">{mod.description}</p>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-xl border border-slate-800 bg-[#0e141e] p-4 text-xs text-slate-400">
          <div className="flex items-center gap-2 font-medium text-slate-200">
            <FolderCode className="h-4 w-4 text-emerald-400" />
            How to Activate This Track
          </div>
          <p className="mt-1.5 leading-relaxed">
            Drop any validated lesson JSON file with{" "}
            <code className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-sky-300">
              "track": "{track.id}"
            </code>{" "}
            into{" "}
            <code className="rounded bg-slate-800 px-1.5 py-0.5 font-mono text-slate-200">
              curriculum/{track.id}/
            </code>
            . The sidebar automatically promotes this track to active as soon as its first lesson is
            added.
          </p>
        </div>
      </div>
    </div>
  );
}
