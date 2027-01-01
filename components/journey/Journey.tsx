"use client";

import { useEffect, useRef, useState, useSyncExternalStore, type ReactNode } from "react";
import { GuestGreeting } from "@/components/GuestGreeting";

export type Stop = {
  id: string;
  title: string;
  when: string[];
  note: string;
  venue: string;
  address: string;
  calendar: string | null;
  map: string | null;
  alt: string;
  /** How far the picture slides up, in percent, so the details don't cover what matters. */
  lift: number;
};

type Props = {
  stops: Stop[];
  names: string;
  wording: string;
  /** The events on the ivory card, below the opening screen. */
  celebrations: ReactNode;
  footer: ReactNode;
};
type Phase = "invite" | "walking" | "arrived";

const noSubscribe = () => () => {};
const prefersStill = () =>
  matchMedia("(prefers-reduced-motion: reduce)").matches ||
  !!(navigator as Navigator & { connection?: { saveData?: boolean } }).connection?.saveData;

const smallLink = "inline-flex min-h-11 items-center justify-center text-xs uppercase tracking-[0.2em] underline underline-offset-4";
const layer = "absolute inset-0 h-full w-full object-cover";

/** The invitation, which blurs away into a walk from place to place, with each event's details on arrival. */
export function Journey({ stops, names, wording, celebrations, footer }: Props) {
  const [phase, setPhase] = useState<Phase>("invite");
  const [index, setIndex] = useState(0);
  const still = useSyncExternalStore(noSubscribe, prefersStill, () => false);
  const videos = useRef<(HTMLVideoElement | null)[]>([]);
  const heading = useRef<HTMLHeadingElement>(null);
  const stop = stops[index];
  const next = stops[index + 1];

  // Must be called straight from a tap, or phones refuse to play the video.
  function walk(to: number) {
    setIndex(to);
    const video = videos.current[to];
    if (still || !video) return setPhase("arrived");
    setPhase("walking");
    video.currentTime = 0;
    video.play().catch(() => setPhase("arrived"));
  }

  function showDetails() {
    videos.current[index]?.pause();
    setPhase("invite");
    document.getElementById("celebrations")?.scrollIntoView({ behavior: "instant" });
  }

  function arrive() {
    videos.current[index]?.pause();
    setPhase("arrived");
  }

  useEffect(() => {
    if (phase === "arrived") heading.current?.focus({ preventScroll: true });
  }, [phase, index]);

  return (
    <>
    <main className="relative mx-auto h-svh w-full max-w-[56.25svh] overflow-hidden">
      {/* The venue is one place, so the picture slides as one and each walk starts on the view the last one ended on. */}
      <div
        className="absolute inset-0 transition-transform duration-1000 ease-in-out"
        style={{ transform: phase === "arrived" ? `translateY(-${stop.lift}%)` : undefined }}
      >
        {stops.map((s, i) => (
          <div key={s.id} className={`absolute inset-0 transition-opacity duration-300 ${i <= index ? "opacity-100" : "opacity-0"}`} aria-hidden={i !== index}>
            {!still && (
              <video
                ref={(element) => void (videos.current[i] = element)}
                className={layer}
                src={`/places/${s.id}.mp4`}
                poster={`/places/${s.id}-start.webp`}
                muted
                playsInline
                preload={i <= index + 1 ? "auto" : "none"}
                onEnded={() => setPhase("arrived")}
                onError={() => i === index && phase === "walking" && setPhase("arrived")}
              />
            )}
            {/* The sharper still takes over once the walk is done. */}
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img
              className={`${layer} transition-opacity duration-700 ${still || (phase === "arrived" && i === index) || i < index ? "opacity-100" : "opacity-0"}`}
              src={`/places/${s.id}-end.webp`}
              alt={s.alt}
            />
          </div>
        ))}
      </div>

      {phase === "walking" && (
        <div className="absolute inset-x-0 bottom-0 flex justify-center px-6 pb-[calc(1rem+env(safe-area-inset-bottom))]">
          <button type="button" className="btn max-w-40 bg-night/60" onClick={arrive}>Skip</button>
        </div>
      )}

      {/* Details rise over the scene on arrival */}
      <section
        key={stop.id}
        aria-labelledby="stop-title"
        inert={phase !== "arrived"}
        className={`details absolute inset-x-0 bottom-0 max-h-[62%] overflow-y-auto bg-gradient-to-t from-night from-45% via-night/85 via-75% to-transparent px-6 pb-[calc(1rem+env(safe-area-inset-bottom))] pt-14 text-center ${phase === "arrived" ? "is-shown" : ""}`}
      >
        <h2 id="stop-title" ref={heading} tabIndex={-1} className="font-title text-3xl text-champagne outline-none">{stop.title}</h2>
        <div>
          {stop.when.map((line) => (
            <p key={line} className="text-balance font-title text-xl">{line}</p>
          ))}
          {stop.note && <p className="text-sm text-gold">{stop.note}</p>}
        </div>
        <div className="mt-2">
          <p className="break-words font-title text-xl">{stop.venue}</p>
          <p className="break-words text-sm">{stop.address}</p>
        </div>
        <div className="mt-2 flex justify-center gap-6">
          {stop.calendar && <a className={smallLink} href={stop.calendar} target="_blank" rel="noopener noreferrer">Add to calendar</a>}
          {stop.map && <a className={smallLink} href={stop.map} target="_blank" rel="noopener noreferrer">Open map</a>}
        </div>
        <div className="mt-2 flex flex-col gap-2">
          {next ? (
            <button type="button" className="btn btn-primary" onClick={() => walk(index + 1)}>Continue to {next.title}</button>
          ) : (
            <button type="button" className="btn btn-primary" onClick={showDetails}>All events and RSVP</button>
          )}
          <div className="flex justify-center gap-6">
            {!still && <button type="button" className={smallLink} onClick={() => walk(index)}>Walk again</button>}
            {next && <button type="button" className={smallLink} onClick={showDetails}>All events and RSVP</button>}
          </div>
        </div>
      </section>
    </main>

    {/* The invitation covers the walkthrough until the guest chooses to view it. */}
    <div
      className={`cover fixed inset-0 overflow-y-auto scroll-smooth bg-night ${phase === "invite" ? "" : "is-gone"}`}
      inert={phase !== "invite"}
    >
      <header className="mx-auto flex min-h-svh w-full max-w-md flex-col items-center justify-center px-10 py-12 text-center">
        <GuestGreeting className="mb-8 text-champagne" />
        <p className="font-title text-xl leading-relaxed">{wording}</p>
        <h1 className="mt-5 font-title text-3xl text-champagne">{names}</h1>
        <p className="mt-4 text-xs uppercase tracking-[0.25em] text-gold">25 years of love and togetherness</p>
        <button type="button" className="btn btn-primary mt-12" onClick={() => walk(0)}>View the invitation</button>
        <a href="#celebrations" className={`${smallLink} mt-4 text-champagne`}>Skip to the details</a>
      </header>
      <section id="celebrations" aria-label="The celebrations" className="scroll-mt-6 px-4 pb-12">
        <div className="mx-auto flex w-full max-w-md flex-col items-center border border-gold bg-ivory px-6 py-12 text-center text-ink shadow-2xl outline outline-1 outline-offset-[-8px] outline-gold/60">
          {celebrations}
        </div>
      </section>
      {footer}
    </div>
    </>
  );
}
