import type { Metadata, Viewport } from "next";
import { Cormorant_Garamond, Jost } from "next/font/google";
import type { ReactNode } from "react";
import { eventConfig } from "@/content/event.config";
import { isFilled } from "@/lib/event";
import "./globals.css";

const cormorant = Cormorant_Garamond({ subsets: ["latin"], weight: ["400", "500", "600"], variable: "--font-cormorant" });
const jost = Jost({ subsets: ["latin"], variable: "--font-jost" });

const { father, mother } = eventConfig.couple;
const names = isFilled(father) && isFilled(mother) ? `${father} & ${mother}` : "Our Parents";
const title = `The Silver Jubilee of ${names}`;
const description = "An invitation to celebrate 25 years of love and togetherness.";

export const metadata: Metadata = {
  title,
  description,
  openGraph: { title, description, type: "website" },
  // Keeps the page out of search results. It does not make the link private.
  robots: { index: false, follow: false },
};

export const viewport: Viewport = { themeColor: "#1e070c", viewportFit: "cover" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" className={`${cormorant.variable} ${jost.variable}`}>
      <body>{children}</body>
    </html>
  );
}
