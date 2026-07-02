import Wordmark from "@/components/Wordmark";
import FlightPath from "@/components/FlightPath";
import TripForm from "@/components/TripForm";

const FEATURES = [
  { t: "Live web research", d: "Calls a real search tool to study your destination right now — nothing hardcoded." },
  { t: "Multi-step reasoning", d: "A six-node agent parses, profiles, researches, ranks, plans, and briefs." },
  { t: "Autonomous decisions", d: "It scores and ranks stays & experiences against your budget and taste." },
];

export default function Home() {
  return (
    <main className="relative overflow-hidden">
      {/* nav */}
      <header className="relative z-10 mx-auto max-w-6xl px-5 py-5 flex items-center justify-between">
        <Wordmark />
        <a
          href="#plan"
          className="text-sm font-semibold text-mblue hover:text-sky transition"
        >
          Plan a trip
        </a>
      </header>

      {/* hero */}
      <section className="relative">
        <FlightPath className="absolute inset-x-0 top-8 h-40 w-full opacity-70 pointer-events-none" />
        <div className="relative z-10 mx-auto max-w-6xl px-5 pt-10 pb-8 sm:pt-16">
          <span className="inline-flex items-center gap-2 rounded-full bg-mblue/10 text-mblue text-xs font-semibold px-3 py-1">
            <span className="h-1.5 w-1.5 rounded-full bg-coral" />
            Autonomous · Tool-using · Production agentic AI
          </span>
          <h1 className="mt-5 max-w-3xl text-4xl sm:text-6xl font-extrabold tracking-tight text-ink dark:text-white leading-[1.05]">
            Your dream trip,{" "}
            <span className="text-mblue">planned autonomously</span> in real time.
          </h1>
          <p className="mt-5 max-w-2xl text-base sm:text-lg text-slatetx dark:text-slate-300">
            Describe a trip and watch a six-step AI agent research the destination
            with live search, score and rank the best-fit options, and hand you a
            real day-by-day itinerary, budget, and downloadable PDF.
          </p>
          <p className="mt-3 text-sm font-medium text-coral">
            Setting a new standard for meaningful travel.
          </p>

          <div className="mt-8 grid grid-cols-1 sm:grid-cols-3 gap-4">
            {FEATURES.map((f) => (
              <div
                key={f.t}
                className="rounded-2xl border border-hair dark:border-white/10 bg-white dark:bg-ink/50 shadow-card p-4"
              >
                <div className="text-sm font-bold text-ink dark:text-white">{f.t}</div>
                <div className="mt-1 text-xs text-slatetx dark:text-slate-400">{f.d}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* form */}
      <section id="plan" className="relative z-10 mx-auto max-w-3xl px-5 pb-20 pt-4">
        <TripForm />
      </section>

      <footer className="relative z-10 border-t border-hair dark:border-white/10 py-6">
        <div className="mx-auto max-w-6xl px-5 flex flex-col sm:flex-row items-center justify-between gap-2 text-xs text-slate-400">
          <span>A Mondee-themed demo · built to mirror the Abhi pattern: plan → live search → rank → itinerary.</span>
          <span>FastAPI · Next.js · Groq · Tavily</span>
        </div>
      </footer>
    </main>
  );
}
