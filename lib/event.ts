// Pure helpers for dates and links. No runtime imports, so tests can load this file directly.

/** A value still in [BRACKETS] (or empty) has not been filled in yet. */
export const isFilled = (value: string) => value.trim() !== "" && !value.includes("[");

const isDate = (v: string) => /^\d{4}-\d{2}-\d{2}$/.test(v) && !Number.isNaN(Date.parse(`${v}T00:00:00Z`));
const isTime = (v: string) => /^([01]\d|2[0-3]):[0-5]\d$/.test(v);

export function formatDate(date: string) {
  if (!isDate(date)) return null;
  const d = new Date(`${date}T00:00:00Z`);
  const part = (options: Intl.DateTimeFormatOptions) =>
    new Intl.DateTimeFormat("en-GB", { ...options, timeZone: "UTC" }).format(d);
  return {
    long: part({ day: "numeric", month: "long", year: "numeric" }),
    weekday: part({ weekday: "long" }),
  };
}

export function formatTime(time: string) {
  if (!isTime(time)) return null;
  const [h, m] = time.split(":").map(Number);
  return `${h % 12 || 12}:${String(m).padStart(2, "0")} ${h < 12 ? "AM" : "PM"}`;
}

const stamp = (date: string, time: string) => `${date.replaceAll("-", "")}T${time.replace(":", "")}00`;

/** Calendars need an end, so an "onwards" event is given this many hours. */
const OPEN_ENDED_HOURS = 3;

// Date arithmetic is done as if in UTC; the result is read back as local wall-clock time.
function addHours(date: string, time: string, hours: number) {
  const iso = new Date(Date.parse(`${date}T${time}:00Z`) + hours * 3_600_000).toISOString();
  return [iso.slice(0, 10), iso.slice(11, 16)] as const;
}

export function calendarUrl(e: {
  title: string;
  date: string;
  startTime: string;
  endDate?: string;
  endTime?: string;
  timeZone: string;
  location: string;
}) {
  if (!isDate(e.date) || !isTime(e.startTime)) return null;
  let end: readonly [string, string];
  if (e.endTime) {
    if (!isTime(e.endTime) || (e.endDate && !isDate(e.endDate))) return null;
    // Without an end date, an end at or before the start means it runs past midnight.
    const endDate = e.endDate || (e.endTime <= e.startTime ? addHours(e.date, "00:00", 24)[0] : e.date);
    end = [endDate, e.endTime];
  } else {
    end = addHours(e.date, e.startTime, OPEN_ENDED_HOURS);
  }
  const params = new URLSearchParams({
    action: "TEMPLATE",
    text: e.title,
    dates: `${stamp(e.date, e.startTime)}/${stamp(...end)}`,
    ctz: e.timeZone,
  });
  if (isFilled(e.location)) params.set("location", e.location);
  return `https://calendar.google.com/calendar/render?${params}`;
}

/** "Sunday, 21 February 2027" and "7:00 PM onwards", or a two-day range. */
export function formatWhen(e: { date: string; startTime: string; endDate?: string; endTime?: string }) {
  const day = (date: string) => {
    const d = formatDate(date);
    return d ? `${d.weekday}, ${d.long}` : date;
  };
  const time = (t: string) => formatTime(t) ?? t;
  if (e.endDate && e.endDate !== e.date) {
    return [
      `${day(e.date)}, ${time(e.startTime)}`,
      `to ${day(e.endDate)}${e.endTime ? `, ${time(e.endTime)}` : ""}`,
    ];
  }
  return [day(e.date), e.endTime ? `${time(e.startTime)} to ${time(e.endTime)}` : `${time(e.startTime)} onwards`];
}

export function whatsappUrl(number: string, message: string) {
  const digits = number.replace(/[\s()+-]/g, "");
  if (!/^\d{8,15}$/.test(digits)) return null;
  return `https://wa.me/${digits}?text=${encodeURIComponent(message)}`;
}

export const mapsUrl = (url: string) => (/^https:\/\/\S+$/.test(url) ? url : null);

/** Guest name from ?to=. Anyone can edit a link, so keep it short and plain. */
export function guestName(search: string) {
  const raw = new URLSearchParams(search).get("to") ?? "";
  const clean = raw.replace(/[^\p{L}\p{M}\p{N} .,&'-]/gu, "").replace(/\s+/g, " ").trim();
  return clean.slice(0, 40).trim() || null;
}

/** The link to pass on, without the recipient's name. */
export function shareableUrl(href: string) {
  const url = new URL(href);
  url.search = "";
  url.hash = "";
  return url.toString();
}
