"use client";

import { RunResult } from "@/lib/api";

function scoreColor(s: number) {
  if (s >= 80) return "bg-success";
  if (s >= 60) return "bg-mblue";
  return "bg-coral";
}

export function RankedSection({ result }: { result: RunResult }) {
  const ranked = result.results.ranked?.ranked || [];
  if (!ranked.length) return null;
  return (
    <section>
      <h2 className="text-lg font-bold text-ink dark:text-white mb-3">Top stays & experiences</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {ranked.map((r, i) => (
          <div
            key={i}
            className="rounded-2xl border border-hair dark:border-white/10 bg-white dark:bg-ink/60 shadow-card p-4"
          >
            <div className="flex items-start justify-between gap-3">
              <div>
                <div className="font-semibold text-ink dark:text-white">{r.name}</div>
                <div className="text-xs uppercase tracking-wide text-slate-400">{r.type}</div>
              </div>
              <span
                className={`shrink-0 rounded-full ${scoreColor(
                  r.match_score
                )} text-white text-xs font-bold px-2.5 py-1`}
              >
                {r.match_score}% match
              </span>
            </div>
            {r.fits?.length > 0 && (
              <ul className="mt-3 space-y-1">
                {r.fits.map((f, j) => (
                  <li key={j} className="text-xs text-slatetx dark:text-slate-300 flex gap-1.5">
                    <span className="text-success">✓</span> {f}
                  </li>
                ))}
              </ul>
            )}
            {r.tradeoffs?.length > 0 && (
              <ul className="mt-1.5 space-y-1">
                {r.tradeoffs.map((t, j) => (
                  <li key={j} className="text-xs text-slate-400 flex gap-1.5">
                    <span className="text-coral">–</span> {t}
                  </li>
                ))}
              </ul>
            )}
          </div>
        ))}
      </div>
    </section>
  );
}

export function ItinerarySection({ result }: { result: RunResult }) {
  const days = result.results.itinerary?.itinerary || [];
  const cur = result.results.itinerary?.currency || "USD";
  if (!days.length) return null;
  return (
    <section>
      <h2 className="text-lg font-bold text-ink dark:text-white mb-3">Your itinerary</h2>
      <div className="space-y-4">
        {days.map((d) => (
          <div
            key={d.day}
            className="rounded-2xl border border-hair dark:border-white/10 bg-white dark:bg-ink/60 shadow-card p-4"
          >
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2.5">
                <span className="flex h-8 w-8 items-center justify-center rounded-full bg-ink dark:bg-mblue text-white text-sm font-bold">
                  {d.day}
                </span>
                <span className="font-semibold text-ink dark:text-white">{d.title}</span>
              </div>
              <span className="text-xs font-bold text-coral">~{d.est_cost} {cur}</span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mt-2">
              {[
                ["Morning", d.morning],
                ["Afternoon", d.afternoon],
                ["Evening", d.evening],
              ].map(([label, txt]) => (
                <div key={label} className="rounded-xl bg-cloud dark:bg-white/5 p-3">
                  <div className="text-[11px] font-bold uppercase tracking-wide text-mblue mb-1">{label}</div>
                  <div className="text-xs text-slatetx dark:text-slate-300">{txt}</div>
                </div>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}

export function BriefSection({
  result,
  onDownload,
  downloading,
}: {
  result: RunResult;
  onDownload: () => void;
  downloading: boolean;
}) {
  const b = result.results.brief;
  if (!b) return null;
  const max = Math.max(...b.budget_breakdown.map((x) => x.amount), 1);
  return (
    <section>
      <h2 className="text-lg font-bold text-ink dark:text-white mb-3">Trip brief & budget</h2>
      <div className="rounded-2xl border border-hair dark:border-white/10 bg-white dark:bg-ink/60 shadow-card p-5">
        <div className="text-xl font-extrabold text-ink dark:text-white">{b.headline}</div>
        <p className="mt-2 text-sm text-slatetx dark:text-slate-300">{b.why_youll_love_it}</p>

        <div className="mt-5">
          <div className="text-sm font-bold text-ink dark:text-white mb-2">Budget breakdown</div>
          <div className="space-y-2">
            {b.budget_breakdown.map((row, i) => (
              <div key={i}>
                <div className="flex justify-between text-xs text-slatetx dark:text-slate-300">
                  <span>{row.category}</span>
                  <span className="font-semibold">
                    {row.amount.toLocaleString()} {b.currency}
                  </span>
                </div>
                <div className="mt-1 h-2 rounded-full bg-cloud dark:bg-white/10 overflow-hidden">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-mblue to-coral"
                    style={{ width: `${(row.amount / max) * 100}%` }}
                  />
                </div>
              </div>
            ))}
          </div>
          <div className="mt-3 flex justify-between border-t border-hair dark:border-white/10 pt-3">
            <span className="text-sm font-bold text-ink dark:text-white">Total estimate</span>
            <span className="text-sm font-extrabold text-coral">
              {b.total_estimate.toLocaleString()} {b.currency}
            </span>
          </div>
        </div>

        {b.packing_tips?.length > 0 && (
          <div className="mt-5">
            <div className="text-sm font-bold text-ink dark:text-white mb-2">Packing & tips</div>
            <ul className="grid grid-cols-1 sm:grid-cols-2 gap-1.5">
              {b.packing_tips.map((t, i) => (
                <li key={i} className="text-xs text-slatetx dark:text-slate-300 flex gap-1.5">
                  <span className="text-mblue">•</span> {t}
                </li>
              ))}
            </ul>
          </div>
        )}

        <button
          onClick={onDownload}
          disabled={downloading}
          className="mt-6 inline-flex items-center gap-2 rounded-xl bg-ink dark:bg-mblue hover:brightness-110 disabled:opacity-60 text-white font-semibold px-6 py-3 shadow-card transition"
        >
          {downloading ? "Building PDF…" : "↓ Download PDF"}
        </button>
      </div>
    </section>
  );
}
