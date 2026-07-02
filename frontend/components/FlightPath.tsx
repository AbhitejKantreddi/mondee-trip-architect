// Decorative dashed coral flight-path arc with a small plane marker.
export default function FlightPath({ className = "" }: { className?: string }) {
  return (
    <svg
      className={className}
      viewBox="0 0 800 160"
      fill="none"
      preserveAspectRatio="none"
      aria-hidden
    >
      <path
        d="M20 130 C 220 20, 520 20, 780 90"
        stroke="#FF6A3D"
        strokeWidth="2.5"
        strokeLinecap="round"
        className="flight-dash"
        opacity="0.85"
      />
      <circle cx="20" cy="130" r="5" fill="#1D4ED8" />
      <g className="floaty" transform="translate(772,82)">
        <path
          d="M2 8 L18 2 L14 9 L18 16 L2 10 L0 9 Z"
          fill="#FF6A3D"
          transform="rotate(18)"
        />
      </g>
    </svg>
  );
}
