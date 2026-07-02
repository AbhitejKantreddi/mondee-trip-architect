import { Step } from "@/lib/api";

function Icon({ status }: { status: Step["status"] }) {
  if (status === "done")
    return (
      <span className="flex h-7 w-7 items-center justify-center rounded-full bg-success text-white text-sm">✓</span>
    );
  if (status === "running")
    return (
      <span className="flex h-7 w-7 items-center justify-center rounded-full bg-mblue text-white">
        <span className="h-3.5 w-3.5 animate-spin rounded-full border-2 border-white border-t-transparent" />
      </span>
    );
  if (status === "error")
    return (
      <span className="flex h-7 w-7 items-center justify-center rounded-full bg-coral text-white text-sm">!</span>
    );
  return (
    <span className="flex h-7 w-7 items-center justify-center rounded-full border-2 border-hair dark:border-white/20 text-slate-400 text-xs">
      ○
    </span>
  );
}

export default function StepProgress({ steps }: { steps: Step[] }) {
  return (
    <div className="rounded-2xl border border-hair dark:border-white/10 bg-white dark:bg-ink/60 shadow-card p-5 sm:p-6">
      <div className="flex items-center gap-2 mb-4">
        <span className="text-sm font-bold text-ink dark:text-white">Agent progress</span>
        <span className="text-xs text-slate-400">6 steps · live</span>
      </div>
      <ol className="space-y-1">
        {steps.map((s, i) => (
          <li key={s.index} className="relative flex gap-3 pb-4 last:pb-0">
            {i < steps.length - 1 && (
              <span className="absolute left-[13px] top-8 bottom-0 w-px bg-hair dark:bg-white/10" />
            )}
            <Icon status={s.status} />
            <div className="pt-0.5">
              <div
                className={`text-sm font-semibold ${
                  s.status === "pending"
                    ? "text-slate-400"
                    : "text-ink dark:text-white"
                }`}
              >
                {s.name}
              </div>
              {s.detail && (
                <div
                  className={`text-xs mt-0.5 ${
                    s.status === "error" ? "text-coral" : "text-slatetx dark:text-slate-400"
                  }`}
                >
                  {s.detail}
                </div>
              )}
            </div>
          </li>
        ))}
      </ol>
    </div>
  );
}
