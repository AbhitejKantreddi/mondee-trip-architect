export default function Wordmark({ compact = false }: { compact?: boolean }) {
  return (
    <div className="flex items-center gap-2 select-none">
      <div className="relative">
        <span
          className={`font-extrabold tracking-tight text-ink dark:text-white ${
            compact ? "text-xl" : "text-2xl sm:text-3xl"
          }`}
        >
          mondee
        </span>
        {/* coral flight-path arc + dot over the wordmark */}
        <svg
          className="absolute -top-2 right-0 left-0 w-full pointer-events-none"
          viewBox="0 0 120 20"
          fill="none"
          aria-hidden
        >
          <path
            d="M4 16 C 40 2, 80 2, 116 12"
            stroke="#FF6A3D"
            strokeWidth="2"
            strokeLinecap="round"
            strokeDasharray="4 5"
          />
          <circle cx="116" cy="12" r="2.6" fill="#FF6A3D" />
        </svg>
      </div>
      {!compact && (
        <span className="hidden sm:inline text-xs font-semibold uppercase tracking-wider text-coral">
          AI Trip Architect
        </span>
      )}
    </div>
  );
}
