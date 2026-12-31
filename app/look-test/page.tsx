"use client";

import dynamic from "next/dynamic";

// 3D needs the browser, and its code is only downloaded on this page.
const LookTest = dynamic(() => import("@/components/three/LookTest"), {
  ssr: false,
  loading: () => <p className="p-10 text-center text-champagne">Opening the palace…</p>,
});

export default function Page() {
  return <LookTest />;
}
