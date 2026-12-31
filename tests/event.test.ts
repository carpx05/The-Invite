import assert from "node:assert/strict";
import { test } from "node:test";
import { calendarUrl, formatDate, formatTime, formatWhen, guestName, isFilled, mapsUrl, shareableUrl, whatsappUrl } from "../lib/event.ts";

const event = { title: "Jubilee", date: "2027-02-14", startTime: "19:00", endTime: "23:00", timeZone: "Asia/Kolkata", location: "Hall, Jaipur" };

test("placeholders count as unfilled", () => {
  assert.equal(isFilled("[VENUE NAME]"), false);
  assert.equal(isFilled(""), false);
  assert.equal(isFilled("Rambagh"), true);
});

test("date and time formatting", () => {
  assert.deepEqual(formatDate("2027-02-14"), { long: "14 February 2027", weekday: "Sunday" });
  assert.equal(formatDate("[YYYY-MM-DD]"), null);
  assert.equal(formatTime("19:00"), "7:00 PM");
  assert.equal(formatTime("00:30"), "12:30 AM");
  assert.equal(formatTime("25:00"), null);
});

test("calendar link keeps local time and zone", () => {
  const url = new URL(calendarUrl(event)!);
  assert.equal(url.searchParams.get("dates"), "20270214T190000/20270214T230000");
  assert.equal(url.searchParams.get("ctz"), "Asia/Kolkata");
  assert.equal(url.searchParams.get("location"), "Hall, Jaipur");
});

test("calendar link rolls past midnight and rejects placeholders", () => {
  const url = new URL(calendarUrl({ ...event, date: "2026-12-31", endTime: "01:00" })!);
  assert.equal(url.searchParams.get("dates"), "20261231T190000/20270101T010000");
  assert.equal(calendarUrl({ ...event, date: "[YYYY-MM-DD]" }), null);
});

test("two-day and open-ended events", () => {
  const dates = (e: Parameters<typeof calendarUrl>[0]) => new URL(calendarUrl(e)!).searchParams.get("dates");
  assert.equal(dates({ ...event, startTime: "11:00", endDate: "2027-02-15", endTime: "14:00" }), "20270214T110000/20270215T140000");
  assert.equal(dates({ ...event, startTime: "19:00", endTime: "" }), "20270214T190000/20270214T220000");
  assert.equal(dates({ ...event, startTime: "23:00", endTime: "" }), "20270214T230000/20270215T020000");
  assert.deepEqual(formatWhen({ date: "2027-02-14", startTime: "19:00" }), ["Sunday, 14 February 2027", "7:00 PM onwards"]);
  assert.deepEqual(formatWhen({ date: "2027-02-14", startTime: "11:00", endDate: "2027-02-15", endTime: "14:00" }), [
    "Sunday, 14 February 2027, 11:00 AM",
    "to Monday, 15 February 2027, 2:00 PM",
  ]);
});

test("whatsapp and maps links", () => {
  assert.equal(whatsappUrl("+91 98765-43210", "Yes & thanks"), "https://wa.me/919876543210?text=Yes%20%26%20thanks");
  assert.equal(whatsappUrl("[91XXXXXXXXXX]", "hi"), null);
  assert.equal(mapsUrl("[GOOGLE MAPS LINK]"), null);
  assert.equal(mapsUrl("https://maps.app.goo.gl/abc"), "https://maps.app.goo.gl/abc");
});

test("guest name is cleaned and capped", () => {
  assert.equal(guestName("?to=Sharma+Family"), "Sharma Family");
  assert.equal(guestName("?to=%3Cscript%3E"), "script");
  assert.equal(guestName("?to=शर्मा+परिवार"), "शर्मा परिवार");
  assert.equal(guestName(`?to=${"a".repeat(90)}`)!.length, 40);
  assert.equal(guestName(""), null);
});

test("shared link drops the recipient", () => {
  assert.equal(shareableUrl("https://x.app/?to=Sharma#details"), "https://x.app/");
});
