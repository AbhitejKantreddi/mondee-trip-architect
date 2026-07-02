"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import Wordmark from "@/components/Wordmark";
import StepProgress from "@/components/StepProgress";
import { RankedSection, ItinerarySection, BriefSection } from "@/components/Results";
import {
  RunResult,
  Step,
  getResult,
  streamUrl,
  downloadPdf,
} from "@/lib/api";

export default function RunPage({ params }: { params: { runId: string } }) {
  const runId = params.runId;
  const [steps, setSteps] = useState<Step[]>([]);
  const [status, setStatus] = useState<string>("running");
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<RunResult | null>(null);
  const [downloading, setDownloading] = useState(false);
  const [dlError, setDlError] = useState<string | null>(null);
  const esRef = useRef<EventSource | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchFinal() {
      try {
        const res = await getResult(runId);
        if (!cancelled) {
          setResult(res);
          setStatus(res.status);
          setSteps(res.steps);
          if (res.error) setError(res.error);
        }
      } catch (e: any) {
        if (!cancelled) setError(e.message);
      }
    }

    const es = new EventSource(streamUrl(runId));
    esRef.current = es;

    es.addEventListener("progress", (ev: MessageEvent) => {
      try {
        const data = JSON.parse(ev.data);
        setSteps(data.steps);
        setStatus(data.status);
        if (data.error) setError(data.error);
      } catch {}
    });

    es.addEventListener("done", (ev: MessageEvent) => {
      try {
        const data = JSON.parse(ev.data);
        setStatus(data.status);
        if (data.error) setError(data.error);
      } catch {}
      es.close();
      fetchFinal();
    });

    es.onerror = () => {
      // stream dropped — fall back to polling the result once
      es.close();
      fetchFinal();
    };

    return () => {
      cancelled = true;
      es.close();
    };
  }, [runId]);

  async function handleDownload() {
    if (!result) return;
    setDlError(null);
    setDownloading(true);
    try {
      await downloadPdf(runId, result.results.trip?.destination || "trip");
    } catch (e: any) {
      setDlError(e.message || "PDF download failed.");
    } finally {
      setDownloading(false);
    }
  }

  const done = status === "completed";
  const failed = status === "failed";

  return (
    <main className="mx-auto max-w-5xl px-5 py-6">
      <header className="flex items-center justify-between mb-6">
        <Link href="/"><Wordmark /></Link>
        <Link href="/" className="text-sm font-semibold text-mblue hover:text-sky transition">
          ← New trip
        </Link>
      </header>

      {failed && error && (
        <div className="mb-6 rounded-2xl border border-coral bg-coral/10 px-5 py-4">
          <div className="font-bold text-coral">The run failed</div>
          <div className="mt-1 text-sm text-coral/90 whitespace-pre-wrap break-words">{error}</div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-[320px_1fr] gap-6 items-start">
        <div className="lg:sticky lg:top-6">
          <StepProgress steps={steps} />
          <div className="mt-3 text-center text-xs">
            {done && <span className="text-success font-semibold">✓ Plan complete</span>}
            {failed && <span className="text-coral font-semibold">Run failed</span>}
            {!done && !failed && <span className="text-slate-400">Planning your trip…</span>}
          </div>
        </div>

        <div className="space-y-8">
          {!result && !failed && (
            <div className="rounded-2xl border border-hair dark:border-white/10 bg-white dark:bg-ink/60 shadow-card p-8 text-center text-slatetx dark:text-slate-400">
              <div className="mx-auto mb-3 h-8 w-8 animate-spin rounded-full border-2 border-mblue border-t-transparent" />
              Your autonomous agent is researching and planning…
            </div>
          )}

          {result && (
            <>
              <RankedSection result={result} />
              <ItinerarySection result={result} />
              {dlError && (
                <div className="rounded-xl border border-coral/40 bg-coral/10 text-coral text-sm px-4 py-3">
                  {dlError}
                </div>
              )}
              <BriefSection
                result={result}
                onDownload={handleDownload}
                downloading={downloading}
              />
            </>
          )}
        </div>
      </div>
    </main>
  );
}
