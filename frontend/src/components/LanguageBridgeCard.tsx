import { useState } from "react";
import { ArrowRightLeft, ChevronDown, ChevronRight } from "lucide-react";
import type { LanguageBridgeItem } from "../types/api";

interface LanguageBridgeCardProps {
  items: LanguageBridgeItem[];
  defaultOpen?: boolean;
}

export function LanguageBridgeCard({ items, defaultOpen = true }: LanguageBridgeCardProps) {
  const [open, setOpen] = useState(defaultOpen);
  if (items.length === 0) return null;

  return (
    <section className="overflow-hidden rounded-xl border border-emerald-500/30 bg-[#0f191a]">
      <button
        type="button"
        onClick={() => setOpen((v) => !v)}
        className="flex w-full items-center justify-between gap-2 px-4 py-2.5 text-left transition hover:bg-emerald-500/5"
      >
        <div className="flex items-center gap-2">
          <span className="flex h-6 w-6 items-center justify-center rounded-md bg-emerald-500/15 text-emerald-400">
            <ArrowRightLeft className="h-3.5 w-3.5" />
          </span>
          <span className="text-xs font-semibold uppercase tracking-wider text-emerald-300">
            Coming from C / Java / JS / PHP / Go? — Python Translation
          </span>
        </div>
        {open ? (
          <ChevronDown className="h-4 w-4 text-emerald-400" />
        ) : (
          <ChevronRight className="h-4 w-4 text-emerald-400" />
        )}
      </button>

      {open && (
        <div className="border-t border-emerald-500/20 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-[#0b1214] text-[10px] uppercase tracking-wider text-slate-400">
              <tr>
                <th className="px-3.5 py-2 font-semibold">Concept</th>
                <th className="px-3.5 py-2 font-semibold">C / Java / JS / PHP</th>
                <th className="px-3.5 py-2 font-semibold text-emerald-300">Python Idiom</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/80">
              {items.map((item, idx) => (
                <tr key={idx} className="align-top">
                  <td className="px-3.5 py-2 font-medium text-slate-200 whitespace-nowrap">
                    {item.concept}
                  </td>
                  <td className="px-3.5 py-2 font-mono text-[11px] text-slate-400">
                    {item.other_lang}
                  </td>
                  <td className="px-3.5 py-2">
                    <div className="font-mono text-[11px] text-emerald-200">{item.python}</div>
                    {item.note && (
                      <div className="mt-0.5 text-[11px] text-slate-400">{item.note}</div>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
