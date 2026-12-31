# Asset guide: what goes where

Drop originals into `assets-inbox/`. Send the largest, best-quality version you have; resizing and compression happen later. Files in that folder are **ignored by git**, so keep your own backup.

Use the exact file names below. Any missing file shows a labelled placeholder, so you can add them in any order.

**Priority:** 🔴 needed before sending · 🟡 makes it personal · ⚪ optional

## Screen map

Phone layout. `[ ]` marks a slot you can fill; everything else I build.

```
SCENE 1  ARRIVAL           SCENE 2  HALL              SCENE 3  THE 25
┌───────────────┐          ┌───────────────┐          ┌───────────────┐
│ [E1 emblem]   │          │  chandeliers  │          │               │
│ "An invitation│          │ "25 years of  │          │      25       │
│  to celebrate"│          │  love..."     │          │  (silver 3D)  │
│ ┌─────┬─────┐ │          │ [T1 father]   │          │               │
│ │door │door │ │          │       &       │          │ 25 years      │
│ └─────┴─────┘ │          │ [T2 mother]   │          │ 300 months    │
│ [ ENTER ]  [A1]│         │ [P0 couple ⚪]│          │ [T3 days]     │
└───────────────┘          └───────────────┘          └───────────────┘

SCENE 4  MEMORIES          SCENE 5  INVITATION        SCENE 6  COURTYARD
┌───────────────┐          ┌───────────────┐          ┌───────────────┐
│ ┌───────────┐ │          │ [E1 wax seal] │          │  [E1 emblem]  │
│ │ [P1..P12] │ │          │ [T4 wording]  │          │ [T5 closing]  │
│ │  photo    │ │          │ [D1 4 events] │          │ RSVP [C1]     │
│ └───────────┘ │          │ [D2 venue]    │          │ Share         │
│ [caption]     │          │ [D3 address]  │          │ Maps [D4]     │
│  ‹  swipe  ›  │          │ [D5 dress]    │          │ WhatsApp [C1] │
└───────────────┘          └───────────────┘          │               │
                                                      └───────────────┘
```

Background, stories and preferences go in `personal-md/` (ignored by git).

## 1. Details (type into `.env`)

`.env.example` lists every name. The IDs in the screen map are matched below.

| ID | Item | `.env` keys | Priority |
|----|------|-------------|----------|
| T1, T2 | Names, exactly as they should appear | `FATHER_NAME`, `MOTHER_NAME` | 🔴 |
| T3 | Wedding date | `WEDDING_DATE` | 🔴 |
| D1 | Dates and times of the four functions (already filled from your list) | `PATH_*`, `HALDI_*`, `MEHENDI_*`, `CELEBRATION_*` | 🔴 |
| D2, D3, D4 | Venue name, address, Google Maps link, for each of the four functions | `PATH_VENUE_*`, `HALDI_VENUE_*`, `MEHENDI_VENUE_*`, `CELEBRATION_VENUE_*` | 🔴 |
| D5 | Dress code per function | `..._DRESS_CODE` | 🟡 |
| C1 | RSVP WhatsApp number and reply-by date | `RSVP_WHATSAPP`, `RSVP_REPLY_BY`, `HOST_NAME` | 🔴 |
| T4, T5 | Invitation and closing wording (pre-filled) | in `content/event.config.ts` | 🟡 |

## 2. Photos (`assets-inbox/photos/`)

JPG, PNG or HEIC, at least 1600 px on the long side. Portrait orientation works best on phones. Scans of old prints: 600 dpi, flat, no glare. Aim for 8 to 12; do not go beyond 16.

| File name | Moment | Priority |
|-----------|--------|----------|
| `01-wedding.jpg`, `02-wedding.jpg` | Their wedding | 🟡 |
| `03-early-years.jpg`, `04-early-years.jpg` | Early years together | 🟡 |
| `05-family.jpg`, `06-family.jpg` | Family milestones | 🟡 |
| `07-travels.jpg`, `08-travels.jpg` | Travels | ⚪ |
| `09-celebrations.jpg`, `10-celebrations.jpg` | Celebrations | ⚪ |
| `11-recent.jpg`, `12-recent.jpg` | Recent | 🟡 |
| `00-couple-hero.jpg` (P0) | Best portrait of the two, for scene 2 and the link preview | 🟡 |

Put a caption and year for each in `.env` (`PHOTO_01_YEAR`, `PHOTO_01_CAPTION`, ...). Check that anyone pictured, children especially, is fine appearing on a link that can be forwarded.

## 3. Emblem (`assets-inbox/emblem/`)

| File | Notes | Priority |
|------|-------|----------|
| (`.env`) initials | The two initials; I design the crest from them | 🔴 |
| `emblem.svg` | Only if you already have a family crest or want your own design | ⚪ |
| `motifs.jpg` | Anything meaningful to weave in: a flower, symbol, mehndi pattern | ⚪ |

## 4. Audio (`assets-inbox/audio/`)

Use only music you have the right to publish. Film songs and commercial recordings usually do not qualify.

| File | Notes | Priority |
|------|-------|----------|
| `ambience.mp3` | 60 to 120 s loop, sitar, flute or santoor | 🟡 |
| `doors.mp3` | 3 to 4 s heavy door and chime | ⚪ |
| `voice-welcome.mp3` | A short spoken welcome from the family | ⚪ |

## 5. 3D models and textures (`assets-inbox/models/`, `assets-inbox/textures/`)

**All optional. You do not need to make any of these.** Add them only if you find something you like. `.glb` preferred (`.gltf` or `.fbx` also work). Save the download page link and licence in a `.txt` beside each file.

| File | What | Where to look |
|------|------|---------------|
| `door.glb` | Carved double door, leaves as separate objects | Sketchfab (check the licence) |
| `pillar.glb`, `arch.glb` | Rajasthani or Mughal pillar and arch | Sketchfab |
| `chandelier.glb` | Crystal chandelier | Sketchfab, Poly Haven |
| `diya.glb`, `florals.glb` | Courtyard decoration | Sketchfab, Poly Haven |
| `marble.jpg` | Floor texture | ambientCG, Poly Haven (CC0) |

## 6. Sharing image (`assets-inbox/share/`)

| File | Notes | Priority |
|------|-------|----------|
| `preview.jpg` | 1200×630. Leave empty and I make one from the emblem, names and date | ⚪ |

## Minimum to send an invitation

Names (T1, T2), the four venues (D2 to D4) and RSVP number (C1). The function dates are already in. Everything else can arrive later.
