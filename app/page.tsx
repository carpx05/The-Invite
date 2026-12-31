import { ActionLink } from "@/components/ActionLink";
import { Emblem } from "@/components/Emblem";
import { GuestGreeting } from "@/components/GuestGreeting";
import { ShareButton } from "@/components/ShareButton";
import { eventConfig } from "@/content/event.config";
import { calendarUrl, formatDate, formatWhen, isFilled, mapsUrl, whatsappUrl } from "@/lib/event";

const { couple, events, mainEventKey, rsvp, timeZone, wording } = eventConfig;
const title = `Silver Jubilee of ${couple.father} & ${couple.mother}`;
const replyBy = formatDate(rsvp.replyBy);
const mainDate = formatDate(events.find((e) => e.key === mainEventKey)?.date ?? "");

const schedule = events.map((e) => {
  return {
    ...e,
    when: formatWhen(e),
    calendar: calendarUrl({
      title: `${e.title}: ${couple.father} & ${couple.mother}`,
      date: e.date,
      startTime: e.startTime,
      endDate: e.endDate,
      endTime: e.endTime,
      timeZone,
      location: [e.venue.name, e.venue.address].filter(isFilled).join(", "),
    }),
  };
});

const rsvpLink = whatsappUrl(
  rsvp.whatsappNumber,
  `Namaste! Replying to the ${title}.\nName:\nAttending (yes/no):\nWhich functions:\nNumber of guests:`,
);
const contactLink = whatsappUrl(rsvp.whatsappNumber, `Namaste! I have a question about the ${title}.`);

const section = "mx-auto flex w-full max-w-md flex-col items-center px-6 text-center";

export default function Page() {
  return (
    <main>
      <header className={`${section} min-h-svh justify-center gap-7 py-16`}>
        <Emblem initials={couple.initials} className="w-28 text-silver" />
        <GuestGreeting />
        <p className="text-xs uppercase tracking-[0.35em] text-gold">An invitation to celebrate</p>
        <h1 className="font-title text-4xl leading-tight text-champagne">25 years of love &amp; togetherness</h1>
        <p className="font-title text-3xl">
          {couple.father}
          <span className="block py-1 text-xl text-gold">&amp;</span>
          {couple.mother}
        </p>
        {mainDate && <p className="text-sm uppercase tracking-[0.25em] text-gold">{mainDate.long}</p>}
        <a href="#invitation" className="btn btn-primary">View the invitation</a>
      </header>

      <section id="invitation" aria-labelledby="invitation-heading" className="px-4 py-12">
        <div className={`${section} border border-gold bg-ivory py-12 text-ink shadow-2xl outline outline-1 outline-offset-[-8px] outline-gold/60`}>
          <h2 id="invitation-heading" className="font-title text-xl leading-relaxed">{wording.invitation}</h2>
          <p className="mt-5 font-title text-3xl text-burgundy">
            {couple.father} &amp; {couple.mother}
          </p>
          <p className="mt-4 text-xs uppercase tracking-[0.25em]">25 years of love and togetherness</p>
          <h3 className="mt-10 w-full border-t border-gold/50 pt-8 text-xs uppercase tracking-[0.3em] text-burgundy">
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
        </div>
      </section>

      <footer className={`${section} gap-4 pb-[calc(4rem+env(safe-area-inset-bottom))] pt-8`}>
        {wording.closing.map((line) => (
          <p key={line} className="font-title text-2xl text-champagne">{line}</p>
        ))}
        <div className="mt-6 flex w-full flex-col gap-3">
          <ActionLink primary href={rsvpLink} label="RSVP on WhatsApp" missing="number" />
          {replyBy && <p className="text-sm text-gold">Kindly reply by {replyBy.long}</p>}
          <ActionLink href={contactLink} label="Contact the hosts" missing="number" />
          <ShareButton title={title} />
        </div>
        {isFilled(rsvp.hostName) && <p className="mt-6 text-sm text-gold">With love, {rsvp.hostName}</p>}
      </footer>
    </main>
  );
}
