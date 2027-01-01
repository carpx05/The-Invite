// Names, places, numbers and dates come from .env (see .env.example).
// Wording lives here. Import this from server components only: the browser cannot read .env.

const env = (key: string, placeholder = "") => process.env[key]?.trim() || placeholder;

function event(key: string, title: string, note = "") {
  return {
    key,
    title,
    note,
    date: env(`${key}_DATE`, "[DATE]"),
    startTime: env(`${key}_START`, "[TIME]"),
    endDate: env(`${key}_END_DATE`),
    endTime: env(`${key}_END`),
    dressCode: env(`${key}_DRESS_CODE`),
    venue: {
      name: env(`${key}_VENUE_NAME`, "[VENUE NAME]"),
      address: env(`${key}_VENUE_ADDRESS`, "[FULL ADDRESS]"),
      mapsUrl: env(`${key}_VENUE_MAPS_URL`),
    },
  };
}

export const eventConfig = {
  couple: {
    father: env("FATHER_NAME", "[FATHER'S NAME]"),
    mother: env("MOTHER_NAME", "[MOTHER'S NAME]"),
    initials: [env("MOTHER_INITIAL", "[M]"), env("FATHER_INITIAL", "[F]")],
    weddingDate: env("WEDDING_DATE", "[DATE]"),
  },

  timeZone: "Asia/Kolkata",

  // In the order they happen.
  events: [
    event("PATH", "Akhand Ramayan Path", "Followed by bhandara"),
    event("HALDI", "Haldi"),
    event("MEHENDI", "Mehendi"),
    event("CELEBRATION", "Silver Jubilee Celebration", "Ring ceremony, cake cutting, jai mala and dinner"),
  ],
  mainEventKey: "CELEBRATION",

  rsvp: {
    whatsappNumber: env("RSVP_WHATSAPP"),
    hostName: env("HOST_NAME"),
    replyBy: env("RSVP_REPLY_BY"),
  },

  wording: {
    invitation:
      "With immense joy and gratitude, we invite you to celebrate the Silver Jubilee of",
    honour: "We would be honoured by your presence.",
    closing: [
      "Some journeys are measured in years.",
      "Ours is measured in memories.",
      "We look forward to celebrating this beautiful milestone with you.",
    ],
  },

  // Files live in assets-inbox/photos/. Years and captions come from .env.
  gallery: [
    { file: "01-wedding.jpg", year: env("PHOTO_01_YEAR"), caption: env("PHOTO_01_CAPTION") },
    { file: "02-wedding.jpg", year: env("PHOTO_02_YEAR"), caption: env("PHOTO_02_CAPTION") },
    { file: "03-early-years.jpg", year: env("PHOTO_03_YEAR"), caption: env("PHOTO_03_CAPTION") },
    { file: "04-early-years.jpg", year: env("PHOTO_04_YEAR"), caption: env("PHOTO_04_CAPTION") },
    { file: "05-family.jpg", year: env("PHOTO_05_YEAR"), caption: env("PHOTO_05_CAPTION") },
    { file: "06-family.jpg", year: env("PHOTO_06_YEAR"), caption: env("PHOTO_06_CAPTION") },
    { file: "07-travels.jpg", year: env("PHOTO_07_YEAR"), caption: env("PHOTO_07_CAPTION") },
    { file: "08-travels.jpg", year: env("PHOTO_08_YEAR"), caption: env("PHOTO_08_CAPTION") },
    { file: "09-celebrations.jpg", year: env("PHOTO_09_YEAR"), caption: env("PHOTO_09_CAPTION") },
    { file: "10-celebrations.jpg", year: env("PHOTO_10_YEAR"), caption: env("PHOTO_10_CAPTION") },
    { file: "11-recent.jpg", year: env("PHOTO_11_YEAR"), caption: env("PHOTO_11_CAPTION") },
    { file: "12-recent.jpg", year: env("PHOTO_12_YEAR"), caption: env("PHOTO_12_CAPTION") },
  ],
};
