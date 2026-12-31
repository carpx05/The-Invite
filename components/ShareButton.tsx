"use client";

import { useState } from "react";
import { shareableUrl } from "@/lib/event";

export function ShareButton({ title }: { title: string }) {
  const [status, setStatus] = useState("");

  async function share() {
    const url = shareableUrl(window.location.href);
    try {
      if (navigator.share) return await navigator.share({ title, url });
      await navigator.clipboard.writeText(url);
      setStatus("Link copied");
    } catch (error) {
      if (error instanceof Error && error.name === "AbortError") return; // guest closed the share sheet
      // Some in-app browsers block both APIs, so hand over to WhatsApp directly.
      window.location.href = `https://wa.me/?text=${encodeURIComponent(`${title} ${url}`)}`;
    }
  }

  return (
    <>
      <button type="button" className="btn" onClick={share}>Share the invitation</button>
      <p role="status" className="text-sm text-champagne empty:hidden">{status}</p>
    </>
  );
}
