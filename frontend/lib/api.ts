export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") || "http://localhost:8000";

export type TripRequest = {
  free_text?: string;
  origin?: string | null;
  destination?: string | null;
  dates?: string | null;
  duration_days?: number | null;
  budget_total?: number | null;
  currency?: string | null;
  party_size?: number | null;
  interests?: string[];
  constraints?: string[];
};

export type Step = {
  index: number;
  name: string;
  status: "pending" | "running" | "done" | "error";
  detail: string | null;
};

export type RankedItem = {
  name: string;
  type: string;
  match_score: number;
  fits: string[];
  tradeoffs: string[];
};

export type ItineraryDay = {
  day: number;
  title: string;
  morning: string;
  afternoon: string;
  evening: string;
  est_cost: number;
};

export type Brief = {
  headline: string;
  why_youll_love_it: string;
  budget_breakdown: { category: string; amount: number }[];
  total_estimate: number;
  currency: string;
  packing_tips: string[];
};

export type RunResult = {
  run_id: string;
  status: "running" | "completed" | "failed";
  error: string | null;
  steps: Step[];
  results: {
    trip?: any;
    profile?: any;
    research?: any;
    ranked?: { ranked: RankedItem[] };
    itinerary?: { itinerary: ItineraryDay[]; currency: string };
    brief?: Brief;
  };
  request?: any;
};

export async function planTrip(req: TripRequest): Promise<{ run_id: string }> {
  const res = await fetch(`${API_BASE}/api/plan-trip`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(req),
  });
  if (!res.ok) throw new Error(`plan-trip failed: ${res.status} ${await res.text()}`);
  return res.json();
}

export async function getResult(runId: string): Promise<RunResult> {
  const res = await fetch(`${API_BASE}/api/run-result/${runId}`);
  if (!res.ok) throw new Error(`run-result failed: ${res.status}`);
  return res.json();
}

export function streamUrl(runId: string): string {
  return `${API_BASE}/api/run-stream/${runId}`;
}

export async function downloadPdf(runId: string, destination: string) {
  const res = await fetch(`${API_BASE}/api/generate-pdf`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ run_id: runId }),
  });
  if (!res.ok) throw new Error(`generate-pdf failed: ${res.status} ${await res.text()}`);
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  const safe = (destination || "trip").replace(/[^a-zA-Z0-9-_]/g, "");
  a.download = `mondee-${safe}-itinerary.pdf`;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
