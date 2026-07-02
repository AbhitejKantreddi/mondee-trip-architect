"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { planTrip, TripRequest } from "@/lib/api";

const INTERESTS = [
  "food", "history", "art & museums", "nightlife", "nature & hikes",
  "beaches", "shopping", "architecture", "local markets", "family-friendly",
];

export default function TripForm() {
  const router = useRouter();
  const [freeText, setFreeText] = useState("");
  const [destination, setDestination] = useState("");
  const [dates, setDates] = useState("");
  const [duration, setDuration] = useState<string>("");
  const [budget, setBudget] = useState<string>("");
  const [currency, setCurrency] = useState<string>("");
  const [party, setParty] = useState<string>("2");
  const [interests, setInterests] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [err, setErr] = useState<string | null>(null);

  function toggle(i: string) {
    setInterests((prev) =>
      prev.includes(i) ? prev.filter((x) => x !== i) : [...prev, i]
    );
  }

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setErr(null);
    if (!freeText.trim() && !destination.trim()) {
      setErr("Tell us about your dream trip, or at least a destination.");
      return;
    }
    setLoading(true);
    try {
      const req: TripRequest = {
        free_text: freeText.trim() || undefined,
        destination: destination.trim() || undefined,
        dates: dates.trim() || undefined,
        duration_days: duration ? Number(duration) : undefined,
        budget_total: budget ? Number(budget) : undefined,
        currency: currency || undefined,
        party_size: party ? Number(party) : undefined,
        interests: interests.length ? interests : undefined,
      };
      const { run_id } = await planTrip(req);
      router.push(`/run/${run_id}`);
    } catch (e: any) {
      setErr(e.message || "Something went wrong.");
      setLoading(false);
    }
  }

  const inputCls =
    "w-full rounded-xl border border-hair bg-white dark:bg-ink/40 dark:border-white/10 px-4 py-3 text-sm text-ink dark:text-white placeholder:text-slate-400 focus:outline-none focus:ring-2 focus:ring-mblue/50";

  return (
    <form
      onSubmit={submit}
      className="w-full rounded-2xl border border-hair dark:border-white/10 bg-white dark:bg-ink/60 shadow-card p-5 sm:p-7"
    >
      <label className="block text-sm font-semibold text-ink dark:text-white mb-2">
        Tell us about your dream trip
      </label>
      <textarea
        value={freeText}
        onChange={(e) => setFreeText(e.target.value)}
        rows={3}
        placeholder="e.g. Five days in Lisbon, mid budget, food and history — surprise me with the neighborhoods."
        className={inputCls + " resize-none"}
      />

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 mt-4">
        <div>
          <label className="block text-xs font-medium text-slatetx dark:text-slate-300 mb-1">
            Destination <span className="text-slate-400">(or leave blank for “surprise me”)</span>
          </label>
          <input className={inputCls} value={destination}
            onChange={(e) => setDestination(e.target.value)} placeholder="Lisbon" />
        </div>
        <div>
          <label className="block text-xs font-medium text-slatetx dark:text-slate-300 mb-1">Dates</label>
          <input className={inputCls} value={dates}
            onChange={(e) => setDates(e.target.value)} placeholder="Sep 12–17" />
        </div>
        <div>
          <label className="block text-xs font-medium text-slatetx dark:text-slate-300 mb-1">Duration (days)</label>
          <input className={inputCls} type="number" min={1} max={30} value={duration}
            onChange={(e) => setDuration(e.target.value)} placeholder="5" />
        </div>
        <div>
          <label className="block text-xs font-medium text-slatetx dark:text-slate-300 mb-1">Total budget</label>
          <input className={inputCls} type="number" min={0} value={budget}
            onChange={(e) => setBudget(e.target.value)} placeholder="3000" />
        </div>
        <div>
          <label className="block text-xs font-medium text-slatetx dark:text-slate-300 mb-1">Currency</label>
          <select className={inputCls} value={currency}
            onChange={(e) => setCurrency(e.target.value)}>
            <option value="">Auto — detect from destination</option>
            {["USD","EUR","GBP","INR","JPY","AED","AUD","CAD","SGD","THB","CNY","IDR","MXN","BRL","ZAR"].map((c) => (
              <option key={c} value={c}>{c}</option>
            ))}
          </select>
        </div>
        <div>
          <label className="block text-xs font-medium text-slatetx dark:text-slate-300 mb-1">Party size</label>
          <input className={inputCls} type="number" min={1} max={20} value={party}
            onChange={(e) => setParty(e.target.value)} placeholder="2" />
        </div>
      </div>

      <div className="mt-4">
        <span className="block text-xs font-medium text-slatetx dark:text-slate-300 mb-2">Interests</span>
        <div className="flex flex-wrap gap-2">
          {INTERESTS.map((i) => {
            const on = interests.includes(i);
            return (
              <button
                type="button"
                key={i}
                onClick={() => toggle(i)}
                className={`px-3 py-1.5 rounded-full text-xs font-medium border transition ${
                  on
                    ? "bg-mblue text-white border-mblue"
                    : "bg-cloud dark:bg-white/5 text-slatetx dark:text-slate-300 border-hair dark:border-white/10 hover:border-mblue"
                }`}
              >
                {i}
              </button>
            );
          })}
        </div>
      </div>

      {err && (
        <div className="mt-4 rounded-xl border border-coral/40 bg-coral/10 text-coral text-sm px-4 py-3">
          {err}
        </div>
      )}

      <button
        type="submit"
        disabled={loading}
        className="mt-6 w-full sm:w-auto inline-flex items-center justify-center gap-2 rounded-xl bg-coral hover:brightness-105 disabled:opacity-60 text-white font-semibold px-7 py-3.5 shadow-card transition"
      >
        {loading ? "Starting your agent…" : "Plan my trip →"}
      </button>
      <p className="mt-3 text-xs text-slate-400">
        Powered by live search + multi-step AI reasoning.
      </p>
    </form>
  );
}
