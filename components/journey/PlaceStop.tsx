"use client";

import Link from "next/link";
import { useRef, useState, useSyncExternalStore } from "react";

type Props = { video: string; start: string; end: string; alt: string };

const noSubscribe = () => () => {};
const prefersStill = () =>
  matchMedia("(prefers-reduced-motion: reduce)").matches ||
  !!(navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData;

/** One place on the journey: a still, a camera move on tap, then the arrival view. */
export function PlaceStop({ video, start, end, alt }: Props) {
  const player = useRef<HTMLVideoElement>(null);
  const [state, setState] = useState<"waiting" | "moving" | "arrived">("waiting");
  const still = useSyncExternalStore(noSubscribe, prefersStill, () => false);
  const arrived = still || state === "arrived";

  function enter() {
    setState("moving");
    // Falls back to the arrival picture if the browser refuses to play.
    player.current?.play().catch(() => setState("arrived"));
  }

  const layer = "absolute inset-0 h-full w-full object-cover";
  return (
    <div className="relative mx-auto h-svh w-full max-w-[56.25svh] overflow-hidden">
      {!still && (
        <video
          ref={player}
          className={layer}
          src={video}
          poster={start}
          muted
          playsInline
          preload="auto"
          aria-hidden="true"
          onEnded={() => setState("arrived")}
          onError={() => setState("arrived")}
        />
      )}
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img className={`${layer} transition-opacity duration-500 ${arrived ? "opacity-100" : "opacity-0"}`} src={end} alt={alt} />
      {/* Fades the strip of sky that shows above the wall at the start of the camera move. */}
      <div className="pointer-events-none absolute inset-x-0 top-0 h-[12svh] bg-gradient-to-b from-night to-transparent" />
      <div className="absolute inset-x-0 bottom-0 flex flex-col items-center gap-3 bg-gradient-to-t from-night via-night/70 to-transparent px-6 pb-[calc(1rem+env(safe-area-inset-bottom))] pt-16 text-center">
        {!arrived && state === "waiting" && (
          <button type="button" className="btn btn-primary" onClick={enter}>Enter the celebration</button>
        )}
        {!arrived && state === "moving" && (
          <button type="button" className="btn bg-night/70" onClick={() => setState("arrived")}>Skip</button>
        )}
        {arrived ? (
          <a href="#details" className="btn bg-night/70">See the details</a>
        ) : (
          <Link href="/#invitation" className="inline-flex min-h-11 items-center text-xs uppercase tracking-[0.2em] underline underline-offset-4">
            Skip to invitation
          </Link>
        )}
      </div>
    </div>
  );
}
