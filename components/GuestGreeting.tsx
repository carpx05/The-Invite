"use client";

import { useSyncExternalStore } from "react";
import { guestName } from "@/lib/event";

const subscribe = () => () => {};

export function GuestGreeting({ className = "text-champagne" }: { className?: string }) {
  const name = useSyncExternalStore(subscribe, () => guestName(window.location.search), () => null);
  if (!name) return null;
  return (
    <p className={`text-xs uppercase tracking-[0.3em] ${className}`}>
      The royal court welcomes
      <span className="mt-2 block font-title text-2xl normal-case tracking-normal">{name}</span>
    </p>
  );
}
