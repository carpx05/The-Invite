// Server only: combines the events with their venues and calendar links.
import { eventConfig } from "@/content/event.config";
import { calendarUrl, formatWhen, isFilled } from "@/lib/event";

const { couple, events, timeZone } = eventConfig;

export const schedule = events.map((e) => ({
  ...e,
  when: formatWhen(e),
  calendar: calendarUrl({
    title: `${e.title}: ${couple.mother} & ${couple.father}`,
    date: e.date,
    startTime: e.startTime,
    endDate: e.endDate,
    endTime: e.endTime,
    timeZone,
    location: [e.venue.name, e.venue.address].filter(isFilled).join(", "),
  }),
}));
