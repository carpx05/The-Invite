"use client";

import { Canvas, useFrame } from "@react-three/fiber";
import Link from "next/link";
import { useEffect, useRef, useState } from "react";
import { forcedTier, pickTier, stepDown, TIERS, type Tier } from "@/lib/quality";
import { PillarBay } from "./PillarBay";

function detectTier(): Tier {
  const nav = navigator as Navigator & { deviceMemory?: number; connection?: { saveData?: boolean } };
  return pickTier({
    webgl2: !!document.createElement("canvas").getContext("webgl2"),
    touch: matchMedia("(pointer: coarse)").matches,
    saveData: nav.connection?.saveData ?? false,
    memoryGb: nav.deviceMemory,
    cores: nav.hardwareConcurrency,
  });
}

/** Reports frames per second every 2 seconds, and asks for a lower tier after two slow windows. */
function FrameMonitor({ onFps, onSlow }: { onFps: (fps: number) => void; onSlow: () => void }) {
  const state = useRef({ frames: 0, start: 0, slow: 0, settled: false });
  useFrame(() => {
    const s = state.current;
    const now = performance.now();
    s.frames++;
    if (!s.start) s.start = now;
    const span = now - s.start;
    if (span < 2000) return;
    const fps = Math.round((s.frames * 1000) / span);
    s.frames = 0;
    s.start = now;
    if (!s.settled) return void (s.settled = true); // ignore start-up stutter
    if (span > 4000) return; // the tab was hidden
    onFps(fps);
    s.slow = fps < 28 ? s.slow + 1 : 0;
    if (s.slow >= 2) {
      s.slow = 0;
      onSlow();
    }
  });
  return null;
}

export default function LookTest() {
  const [initial] = useState(() => {
    const forced = forcedTier(window.location.search);
    return { forced: !!forced, tier: forced ?? detectTier(), still: matchMedia("(prefers-reduced-motion: reduce)").matches };
  });
  const [tier, setTier] = useState<Tier>(initial.tier);
  const [fps, setFps] = useState<number | null>(null);
  const [visible, setVisible] = useState(true);

  useEffect(() => {
    const update = () => setVisible(!document.hidden);
    document.addEventListener("visibilitychange", update);
    return () => document.removeEventListener("visibilitychange", update);
  }, []);

  return (
    <main className="fixed inset-0 bg-night">
      {tier === "lite" ? (
        <p className="flex h-full items-center justify-center px-8 text-center font-title text-2xl text-champagne">
          This device is shown the lighter version, without 3D.
        </p>
      ) : (
        <Canvas
          key={tier}
          shadows={TIERS[tier].shadows ? "percentage" : false}
          dpr={[1, TIERS[tier].dpr]}
          camera={{ fov: 42, near: 0.1, far: 60 }}
          frameloop={!visible ? "never" : initial.still ? "demand" : "always"}
          onCreated={({ gl }) => gl.domElement.addEventListener("webglcontextlost", () => setTier("lite"))}
        >
          <PillarBay settings={TIERS[tier]} still={initial.still} />
          {!initial.still && (
            <FrameMonitor onFps={setFps} onSlow={() => !initial.forced && setTier(stepDown)} />
          )}
        </Canvas>
      )}
      <div className="absolute inset-x-0 bottom-0 flex flex-col items-center gap-2 p-4 pb-[calc(1rem+env(safe-area-inset-bottom))]">
        <p className="text-xs uppercase tracking-[0.25em] text-champagne" role="status">
          Look test · {tier} quality{fps !== null && tier !== "lite" ? ` · ${fps} fps` : ""}
        </p>
        <Link href="/" className="btn max-w-xs bg-night/70">Back to the invitation</Link>
      </div>
    </main>
  );
}
