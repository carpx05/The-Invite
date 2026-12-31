import Link from "next/link";
import { PlaceStop } from "@/components/journey/PlaceStop";
import { mapsUrl } from "@/lib/event";
import { schedule } from "@/lib/schedule";

const path = schedule.find((e) => e.key === "PATH")!;
const map = mapsUrl(path.venue.mapsUrl);

export default function Journey() {
  return (
    <main>
      <PlaceStop
        video="/places/path.mp4"
        start="/places/path-start.webp"
        end="/places/path-end.webp"
        alt="A carved temple mandap at dawn, with marigold garlands, brass lamps and an open holy book on its stand"
      />
      <section id="details" aria-labelledby="path-heading" className="mx-auto flex max-w-md flex-col items-center gap-3 px-6 py-12 text-center">
        <h1 id="path-heading" className="font-title text-4xl text-champagne">{path.title}</h1>
        {path.when.map((line) => (
          <p key={line} className="text-balance font-title text-2xl">{line.replace(/ (AM|PM)/g, "\u00a0$1")}</p>
        ))}
        <p className="text-sm text-gold">{path.note}</p>
        <p className="mt-4 break-words font-title text-2xl">{path.venue.name}</p>
        <p className="break-words text-sm">{path.venue.address}</p>
        <div className="mt-6 flex w-full flex-col gap-3">
          {path.calendar && <a className="btn" href={path.calendar} target="_blank" rel="noopener noreferrer">Add to calendar</a>}
          {map && <a className="btn" href={map} target="_blank" rel="noopener noreferrer">Open map</a>}
          <Link className="btn btn-primary" href="/#invitation">All events and RSVP</Link>
        </div>
      </section>
    </main>
  );
}
