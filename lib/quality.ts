// Pure quality-tier logic, kept free of imports so tests can load it directly.

export type Tier = "high" | "balanced" | "lite";

export const TIERS = {
  high: { dpr: 2, particles: 2500, shadows: true, segments: 1, reflection: true },
  balanced: { dpr: 1.5, particles: 600, shadows: false, segments: 0.5, reflection: true },
} as const;

export type Device = {
  webgl2: boolean;
  touch: boolean;
  saveData: boolean;
  memoryGb?: number; // not reported by Safari or Firefox
  cores?: number;
};

export function pickTier(d: Device): Tier {
  if (!d.webgl2 || d.saveData || (d.memoryGb ?? 8) <= 2) return "lite";
  if (d.touch || (d.memoryGb ?? 8) <= 4 || (d.cores ?? 8) <= 4) return "balanced";
  return "high";
}

export const stepDown = (tier: Tier): Tier => (tier === "high" ? "balanced" : "lite");

/** ?q=high|balanced|lite forces a tier, for comparing on a real device. */
export function forcedTier(search: string): Tier | null {
  const q = new URLSearchParams(search).get("q");
  return q === "high" || q === "balanced" || q === "lite" ? q : null;
}
