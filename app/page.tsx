import { ActionLink } from "@/components/ActionLink";
import { Journey } from "@/components/journey/Journey";
import { eventConfig } from "@/content/event.config";
import { formatDate, isFilled, mapsUrl, whatsappUrl } from "@/lib/event";
import { schedule } from "@/lib/schedule";

const { couple, rsvp, wording } = eventConfig;
const title = `Silver Jubilee of ${couple.mother} & ${couple.father}`;
const replyBy = formatDate(rsvp.replyBy);

const rsvpLink = whatsappUrl(
  rsvp.whatsappNumber,
  `Namaste! Replying to the ${title}.\nName:\nAttending (yes/no):\nWhich functions:\nNumber of guests:`,
);
const contactLink = whatsappUrl(rsvp.whatsappNumber, `Namaste! I have a question about the ${title}.`);

const section = "mx-auto flex w-full max-w-md flex-col items-center px-6 text-center";

// The places built so far, in order. Video and stills live in public/places/<id>*.
const places = [
  { key: "PATH", id: "path", lift: 4, alt: "A temple mandap at dawn with marigold garlands, brass lamps and an open holy book on its stand" },
  { key: "HALDI", id: "haldi", lift: 20, alt: "A sunlit haveli courtyard with yellow drapes, flower strings, two carved seats and a petal rangoli" },
  { key: "MEHENDI", id: "mehendi", lift: 18, alt: "A garden pavilion with green and rose drapes, cushions, lanterns and a lotus pool" },
  { key: "CELEBRATION", id: "celebration", lift: 14, alt: "A royal hall at night with a silver 25, two thrones, a flower arch, a tiered cake and candles" },
];

const stops = places.map(({ key, id, alt, lift }) => {
  const e = schedule.find((event) => event.key === key)!;
  return {
    id,
    alt,
    lift,
    title: e.title,
    when: e.when.map((line) => line.replace(/ (AM|PM)/g, "\u00a0$1")),
    note: e.note,
    venue: e.venue.name,
    address: e.venue.address,
    calendar: e.calendar,
    map: mapsUrl(e.venue.mapsUrl),
  };
});

const celebrations = (
  <>
    <h3 className="text-xs uppercase tracking-[0.3em] text-burgundy">
      The celebrations
    </h3>
    <ol className="w-full divide-y divide-gold/30">
      {schedule.map((e) => (
        <li key={e.key} className="py-7">
          <h4 className="font-title text-3xl text-burgundy">{e.title}</h4>
          {e.when.map((line) => (
            <p key={line} className="mt-1 text-balance font-title text-xl">{line.replace(/ (AM|PM)/g, "\u00a0$1")}</p>
          ))}
          {e.note && <p className="mt-2 text-sm">{e.note}</p>}
          <p className="mt-3 break-words font-title text-xl">{e.venue.name}</p>
          <p className="break-words text-sm">{e.venue.address}</p>
          {mapsUrl(e.venue.mapsUrl) && (
            <a className="mt-2 flex min-h-11 items-center justify-center text-xs uppercase tracking-[0.2em] text-burgundy underline underline-offset-4" href={e.venue.mapsUrl} target="_blank" rel="noopener noreferrer">
              Open map<span className="sr-only">: {e.title}</span>
            </a>
          )}
          {e.dressCode && <p className="mt-2 text-sm">Dress code: {e.dressCode}</p>}
          {e.calendar && (
            <a className="mt-2 inline-flex min-h-11 items-center text-xs uppercase tracking-[0.2em] text-burgundy underline underline-offset-4" href={e.calendar} target="_blank" rel="noopener noreferrer">
              Add to calendar<span className="sr-only">: {e.title}</span>
            </a>
          )}
        </li>
      ))}
    </ol>
    <p className="mt-10 font-title text-xl">{wording.honour}</p>
  </>
);

const footer = (
  <footer className={`${section} gap-4 pb-[calc(4rem+env(safe-area-inset-bottom))] pt-8`}>
    {wording.closing.map((line) => (
      <p key={line} className="font-title text-2xl text-champagne">{line}</p>
    ))}
    <div className="mt-6 flex w-full flex-col gap-3">
      <ActionLink primary href={rsvpLink} label="RSVP on WhatsApp" missing="number" />
      {replyBy && <p className="text-sm text-gold">Kindly reply by {replyBy.long}</p>}
      <ActionLink href={contactLink} label="Contact the hosts" missing="number" />
    </div>
    {isFilled(rsvp.hostName) && <p className="mt-6 text-sm text-gold">With love, {rsvp.hostName}</p>}
  </footer>
);

export default function Page() {
  return (
    <Journey
      stops={stops}
      names={`${couple.mother} & ${couple.father}`}
      wording={wording.invitation}
      celebrations={celebrations}
      footer={footer}
    />
  );
}
