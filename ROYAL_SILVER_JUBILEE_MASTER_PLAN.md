# The Royal Silver Jubilee: Master Plan

Status: **Place 1 still rendered (`renders/place-path.png`), awaiting your approval of the realism** before its camera move.  Pre-rendering confirmed.
Source brief: [plan.md](plan.md). Assets to supply: [ASSET_GUIDE.md](ASSET_GUIDE.md). Details to fill in: `.env` (template: [.env.example](.env.example)).

## 0. Current state and proposed changes to the brief

The repository holds only `README.md` and the brief. Node 24, npm 11 and pnpm 10 are installed. Blender and ffmpeg are not.

| # | Proposal | Reason |
|---|----------|--------|
| 1 | Build a plain, readable invitation **first** (phase 1), then layer 3D on top | You have something sendable at every point, and it doubles as the fallback |
| 2 | Photorealistic places, rendered in advance and played back | Gets path-traced light and detail onto ordinary phones; real-time 3D cannot |
| 3 | A night-time palace: dark stone, pools of warm light, haze | Looks richer than a bright hall and hides low detail cheaply |
| 4 | Replace Framer Motion with CSS transitions | GSAP already covers animation; one less dependency |
| 5 | Stories-like flow: one tap to enter, then scroll; "Skip to invitation" always visible | Older relatives must reach the date and venue in one tap |
| 6 | Guest name from `?to=Sharma+Family` | No guest list is stored anywhere. Anyone can edit the name in the link; that is the trade-off |

## The celebrations

One page covers all four functions across four days. Dates, times and places come from `.env`.

| Order | Function | `.env` prefix |
|-------|----------|---------------|
| Days 1 to 2 | Akhand Ramayan Path, followed by bhandara | `PATH_` |
| Day 3, morning | Haldi | `HALDI_` |
| Day 3, afternoon | Mehendi | `MEHENDI_` |
| Day 4, evening | Silver Jubilee celebration: ring ceremony, cake cutting, jai mala, dinner | `CELEBRATION_` |

- The celebration on day 4 is the headline event; its date appears on the opening screen.
- Each function has its own calendar link. An "onwards" function is given 3 hours in the calendar.
- Each function has its own venue and map link.
- Every guest sees all four functions.

**Personal details:** refer to the `personal-md/` folder (kept out of git) for family background, photo stories, venue notes and preferences. Values shown on the site are set in `.env`.
- The Path is a religious occasion: its entry stays calm, with no festive effects.

## A. Creative direction

**Theme:** "The palace opens at dusk for one evening." Gold is the warmth of the home; silver is reserved for the 25 and the emblem, so the jubilee reads clearly.

| Token | Hex | Use |
|-------|-----|-----|
| Night maroon | `#1E070C` | Backgrounds |
| Burgundy | `#5A0F22` | Velvet, panels |
| Antique gold | `#B08D57` | Ornament, rules |
| Champagne | `#E4CFA0` | Highlights, headings on dark |
| Ivory | `#F5EFE2` | Invitation paper, body text on dark |
| Silver | `#C9CCD1` | The 25, emblem |
| Ink | `#2A1A14` | Text on ivory |

**Typography** (all free under the SIL Open Font License, self-hosted): Cormorant Garamond for titles, Inter or Jost for details, Tiro Devanagari Hindi for sparing accents. Any Sanskrit or Hindi line is approved by your family before it ships.

**Lighting:** each place has its own time of day (see the storyboard), path-traced, with restrained glow.

**References by place** (search terms for a mood board): Mehrangarh Fort doors; South Indian and Rajasthani temple mandaps; Udaipur haveli courtyards; Mughal garden pavilions; Sheesh Mahal and Amber Fort halls at night.

## B and E. Storyboard: a journey through four places

The guest travels from place to place. Each place belongs to one event and shows that event's date, time, venue, map and calendar link as real text.

| Stop | Place | What is in it | Light |
|------|-------|---------------|-------|
| Arrival | Palace doors | Carved doors, emblem, names, "Enter the Celebration" | Dusk, warm light at the seam |
| Place 1: Ramayan Path | Temple mandap | Carved pillars, brass lamps, marigold strings, a cloth-covered book stand. Deity images only if your family asks for them | Quiet dawn |
| Place 2: Haldi | Sunlit courtyard | Yellow drapes, marigolds, brass bowls of haldi, low seats | Bright late morning |
| Place 3: Mehendi | Garden pavilion | Green and rose drapes, cushions, lanterns, planting | Golden afternoon |
| Place 4: Celebration | Royal hall at night | Stage, garlands, chandeliers, cake, the silver 25 | Night, warm and grand |
| Memories and farewell | Gallery, then courtyard | Photographs, closing words, RSVP, contact, share | Lamps and a few fireworks |

| Moment | Trigger | Motion | Duration |
|--------|---------|--------|----------|
| Doors open | Tap | Camera moves through the doors | about 4 s |
| Between places | Swipe or "Next" | A single camera move from one place to the next | 4 to 6 s, skippable |
| Within a place | Idle | Flames, petals and dust drawn live over the render | Loop |

A menu jumps straight to any event, and "Skip to invitation" stays visible. With reduced motion on, places cross-fade as still images.

## C. Technical architecture

**Proposed change: pre-render the places.** The phase 2 look test showed that 3D drawn on the phone looks smooth and simple. Instead, each place is built in Blender, rendered on your PC with its path tracer, and played on the site as a still image plus a short camera-move video.

| | Pre-rendered (proposed) | Real-time (phase 2 test) |
|---|---|---|
| Realism | Far higher: true soft shadows, reflections, bounced light | Limited |
| Weak phones | Plays like any video | Must be cut down |
| Look around freely | No, the camera path is fixed | Small parallax possible |
| Download | Larger, a few MB per place | Small |
| Changes | Re-render the place | Instant |

Realism also depends on the models. Scripted architecture is combined with free CC0 scanned textures, lighting and props (Poly Haven, ambientCG). Fine carving may still need licensed models. The PC has an RTX 3050 Ti with 4 GB of video memory, which limits scene size; render time is unknown until the first test.

| Need | Choice |
|------|--------|
| Site | Next.js 16 static export, TypeScript, Tailwind CSS 4 |
| Places | Blender scenes built by scripts in `scripts/blender/`, rendered with Cycles |
| Playback | HTML video, muted and inline, with a still image as poster and fallback |
| Live effects | A light canvas layer for flames, petals and dust |
| Video processing | ffmpeg |
| Text | Real HTML over the pictures |

Two renders per place: portrait for phones and landscape for desktop. Only the current and next place are loaded.

## D. Asset requirements per place

| Asset | Source | Target size (phone) |
|-------|--------|---------------------|
| Architecture | Scripted in Blender, or licensed model | in the render |
| Textures and environment light | Poly Haven, ambientCG (CC0) | in the render |
| Props | CC0 or licensed models | in the render |
| Still image | Rendered | under 300 KB |
| Camera-move video | Rendered | under 2.5 MB |

Every third-party asset is logged in `CREDITS.md` with its licence.

## F. Mobile architecture

| | Desktop | Phone | Fallback |
|---|---------|-------|----------|
| Picture | Landscape, 1920 x 1080 | Portrait, 1080 x 1920 stills, 720 x 1280 video | Stills only |
| Live effects | Full | Reduced | None |

- **Fallback** applies with data saver, reduced motion, or a video that will not play.
- **Portrait** is composed and rendered separately, not cropped from desktop.
- **WhatsApp browser:** video starts only after the guest's tap; no reliance on fullscreen or motion sensors.

## G. Project structure

```
app/                 layout, page, metadata
components/ui/       buttons, sound toggle, modal, loader
components/sections/ one HTML overlay per scene
components/journey/  place player, transitions, live effects
scripts/blender/     one scene script per place
lib/                 animation, quality tiers, calendar, whatsapp, maps, guest name
.env                 names, places, numbers, dates (kept out of git)
personal-md/         family notes and preferences (kept out of git)
content/             event.config.ts (wording, reads .env), assets.ts
assets-inbox/        your originals (kept out of git)
public/              optimised files the site serves
scripts/             image and model optimisation
```

## H. Performance strategy

- Invitation text readable before any 3D loads: under 200 KB of JavaScript and under 2.5 s to largest paint on 4G.
- Each place loads lazily; the next one preloads during the current one.
- On phones: under 1 MB to enter, about 15 MB for the whole journey including photos.
- Photos and stills served as WebP in several sizes; video as H.264 for the widest support.
- Video plays without stutter on a budget Android phone.

## I. Deployment and privacy

- **Vercel** free tier (Netlify equivalent), HTTPS included, deploys on push. A custom domain is optional.
- Static Open Graph tags and a 1200×630 preview image. The preview is the same for every guest name.
- **RSVP** opens WhatsApp with a prefilled message. No server or database.
- **Privacy:** anyone with the link can see the photos, address and contact number. The site will ask search engines not to index it, which does not make it private.
- The GitHub repository is private. `.env` stays out of git, but its values are visible on the published page.
- **On Vercel**, the `.env` values are added under Project Settings, Environment Variables. A change needs a redeploy.

## J. Test checklist

- [ ] Desktop: Chrome, Edge, Firefox, Safari if available
- [ ] iPhone Safari, small and large screens
- [ ] Android Chrome, including one budget phone
- [ ] WhatsApp in-app browser on both platforms, from a real shared link
- [ ] Link preview shows the right image and title
- [ ] Throttled 3G/4G: details appear before 3D
- [ ] Tap, swipe, back button; no horizontal overflow
- [ ] Video: plays inline on iPhone, still-image fallback, tab switching, heat after 3 minutes
- [ ] Sound: off by default, toggle works, complete without it
- [ ] RSVP message, calendar entry (time zone), map pin, share sheet
- [ ] Keyboard only, reduced motion, contrast
- [ ] No console errors or broken assets

## K. What you need to provide

See [ASSET_GUIDE.md](ASSET_GUIDE.md).

## L. Roadmap

One place at a time. Each is approved before the next starts.

| Phase | Deliverables | Needs from you | Done when |
|-------|--------------|----------------|-----------|
| 1 Plain invitation | **Done** | Details in `.env` | Every button works on a phone |
| 2 Real-time look test | **Done**, superseded by pre-rendering | | |
| 3 Place 1: Ramayan Path | Render tools, one realistic still, then its camera move and event card | Permission to install Blender and ffmpeg | You approve the realism |
| 4 Place 2: Haldi | Scene and transition from place 1 | Approval | Approved on your phone |
| 5 Place 3: Mehendi | Scene and transition | Approval | Approved on your phone |
| 6 Place 4: Celebration | Scene, silver 25, transition | Approval | Approved on your phone |
| 7 Arrival | Palace doors, emblem, sound toggle | Initials, music | Tap opens the doors |
| 8 Memories and farewell | Gallery, closing, actions | Photos and captions | Swipe and actions work |
| 9 Optimise and test | Sizes, fallbacks, phones | Family phones | Checklist J passes |
| 10 Deploy | Preview image, live URL | Vercel account | Link works in WhatsApp |

## Open questions

1. When should invitations go out?
2. Is there a budget for paid 3D models, or free and generated assets only?
3. English only, or Hindi (or another language) as well?
