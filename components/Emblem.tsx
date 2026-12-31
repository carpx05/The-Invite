import { isFilled } from "@/lib/event";

/** Temporary crest. The bespoke emblem arrives in phase 3. */
export function Emblem({ initials, className }: { initials: string[]; className?: string }) {
  const [a, b] = initials.map((v, i) => (isFilled(v) ? v : ["F", "M"][i]));
  return (
    <svg viewBox="0 0 120 120" className={className} role="img" aria-label={`Emblem with initials ${a} and ${b}`}>
      <g fill="none" stroke="currentColor">
        <circle cx="60" cy="60" r="56" strokeWidth="1" />
        <circle cx="60" cy="60" r="49" strokeWidth="0.5" strokeDasharray="1 4" />
        <path d="M60 14 66 22 60 30 54 22ZM60 90 66 98 60 106 54 98Z" strokeWidth="1" />
      </g>
      <text x="60" y="71" textAnchor="middle" fill="currentColor" fontSize="32" style={{ fontFamily: "var(--font-title)" }}>
        {a}
        <tspan fontSize="20" dx="3">&amp;</tspan>
        <tspan dx="3">{b}</tspan>
      </text>
    </svg>
  );
}
