# The Royal Silver Jubilee: Master Plan

Status: **approved. Phase 1 built**; awaiting your review and a test on a real phone.
Source brief: [plan.md](plan.md). Assets to supply: [ASSET_GUIDE.md](ASSET_GUIDE.md). Details to fill in: `.env` (template: [.env.example](.env.example)).

## 0. Current state and proposed changes to the brief

The repository holds only `README.md` and the brief. Node 24, npm 11 and pnpm 10 are installed. Blender and ffmpeg are not.

| # | Proposal | Reason |
|---|----------|--------|
| 1 | Build a plain, readable invitation **first** (phase 1), then layer 3D on top | You have something sendable at every point, and it doubles as the fallback |
| 2 | Stylised, jewel-box palace with baked lighting, not photorealism | Photoreal interiors in real time will not hold up on mid-range Android inside WhatsApp |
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

**Lighting:** warm key light from behind openings, cool low fill, baked shadows, restrained bloom on desktop only.

**References by scene** (search terms for a mood board):

| Scene | Reference |
|-------|-----------|
| 1 Arrival | City Palace Jaipur, Peacock Gate; Mehrangarh doors |
| 2 Hall | Sheesh Mahal mirror work; Amber Fort pillared halls |
| 3 The 25 | Luxury watch and jewellery campaign on a dark plinth |
| 4 Memories | Royal portrait galleries; archival albums |
| 5 Invitation | Letterpress and foil stationery; wax seals |
| 6 Courtyard | Udaipur courtyards at night with marigold and diyas |

## B and E. Storyboard and animation timeline

Portrait camera is the primary composition; desktop widens the field of view and adds cursor parallax.

| Scene | Trigger | Camera | Objects | Duration / easing | Exit |
|-------|---------|--------|---------|-------------------|------|
| 0 Loader | Page load | none | Emblem draws itself in gold line | Until scene 1 ready; text readable at once | Fade |
| 1 Arrival | Idle | Slow 2% breathing push | Dust drifts, light leaks at door seam | Loop | Tap "Enter the Celebration" |
| 1 Doors | Tap | Dolly to the threshold | Doors swing 100°, light swells, dust pushed outward | 3.5 s, `power2.inOut` | Light fills frame, then reveals hall |
| 2 Hall | After doors | Travel down the nave, slight upward tilt | Chandeliers light in sequence; headline, then names, line by line | 6 s, `power1.inOut`, skippable | Scroll |
| 3 The 25 | Scroll | 40° orbit, scroll-scrubbed | 25 rises and catches a moving highlight; "25 years / 300 months / countless memories" | Scroll-linked, `none` | Camera passes through the numeral |
| 4 Memories | Scroll | Lateral glide along gallery | Framed photos with parallax; tap to enlarge, swipe | Scroll-linked | Gallery ends at a pedestal |
| 5 Invitation | Scroll | Settle, straight on | Seal breaks, card unfolds with the four functions in order; **details are real HTML text** | 2.5 s, `power3.out` | Scroll |
| 6 Courtyard | Scroll | Crane up to the night sky | Diyas light, petals, a few fireworks, final emblem, action buttons | 5 s, `sine.out` | End |

Emotional arc: anticipation, awe, the couple, the milestone, memory, invitation, welcome.

With reduced motion on, camera moves become cross-fades and particles stop.

## C. Technical architecture

| Need | Choice | Why |
|------|--------|-----|
| Framework | Next.js 16, static export | Static hosting, real meta tags for WhatsApp previews |
| Language / style | TypeScript, Tailwind CSS 4 | As briefed |
| 3D | Three.js, React Three Fiber 9, Drei 10 | As briefed |
| Animation | GSAP 3 with ScrollTrigger | One timeline system for camera, objects and text |
| Scroll | Lenis on desktop; native scroll on touch | Native scroll is more reliable in in-app browsers |
| State | Small Zustand store: scene, quality tier, sound | Readable inside and outside the canvas |
| Audio | One HTML audio element, off by default | No library needed |

- **One canvas** fixed behind the HTML. All text and buttons are HTML above it.
- **Scene manager** mounts only the current and next scene and disposes the rest.
- **Ownership rule:** GSAP drives anything in 3D and scroll; CSS drives UI hover and modal states.
- **Render on demand** when a scene is still; pause when the tab is hidden.

## D. 3D asset requirements

| Asset | Source | Complexity | Target (mobile) | Optimisation |
|-------|--------|-----------|-----------------|--------------|
| Doors | Custom in code, carved detail from normal maps; or licensed model | High | 600 KB | Draco/Meshopt, KTX2 |
| Pillars, arches, ceiling | Custom modular kit in code; or licensed model | High | 900 KB | Instancing, baked light |
| Marble floor | CC0 texture (ambientCG, Poly Haven) | Low | 200 KB | Tiled KTX2, fake reflection |
| Chandeliers | Licensed model, or code with instanced crystals | Medium | 300 KB | Instancing, no real refraction |
| Number 25 | Custom, extruded from font outline with ornament | Medium | 250 KB | Env map only |
| Invitation card, seal | Custom | Medium | 150 KB | Text stays in HTML |
| Emblem | Custom SVG, extruded for 3D | Medium | 30 KB | One source for favicon, seal, loader |
| Photo frames | Custom | Low | 80 KB | One mesh, instanced |
| Florals, diyas | Licensed or AI-generated, billboards where possible | Medium | 300 KB | Instancing |
| Dust, petals, fireworks | Shader particles | Medium | ~0 | Count scales with tier |
| Environment map | Poly Haven HDRI, CC0 | Low | 150 KB | 512 px on mobile |

**The main risk is ornament quality.** I can generate architecture in code, but it will not match a skilled 3D artist's carving. If the phase 2 look test falls short, the options are (a) buy or download licensed models, (b) use an AI 3D tool for single ornaments (not whole halls), or (c) use pre-rendered or painted backdrops with 3D foreground. Every third-party asset is logged in `CREDITS.md` with its licence.

## F. Mobile architecture

| Setting | Desktop (high) | Mobile (balanced) | Fallback (lite) |
|---------|----------------|-------------------|-----------------|
| Pixel ratio | up to 2 | up to 1.5 | n/a |
| Shadows | soft, live on hero objects | baked only | n/a |
| Post effects | bloom, vignette | vignette in CSS | n/a |
| Particles | 3000 | 600 | CSS only |
| Textures | 2K | 1K | stills |
| 3D | full | portrait camera, reduced meshes | layered images and video-free parallax |

- **Detection:** WebGL2 support, GPU tier, device memory where available, then a live frame-rate monitor that steps quality down.
- **Lite** also covers WebGL context loss, data saver and very low frame rates.
- **Portrait:** separate camera positions per scene, `svh` units, safe-area insets, 44 px targets, actions in thumb reach.
- **WhatsApp browser:** no reliance on fullscreen, motion sensors or autoplay; `.ics` and image downloads may fail there, so show an "Open in browser" hint beside them.

## G. Project structure

```
app/                 layout, page, metadata
components/ui/       buttons, sound toggle, modal, loader
components/sections/ one HTML overlay per scene
components/three/    Canvas, SceneManager, shared materials, particles
components/three/scenes/  Entrance, Hall, Jubilee, Gallery, Invitation, Courtyard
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
- 3D code and each scene load lazily; the next scene preloads during the current one.
- Mobile 3D assets: under 2 MB to enter, under 10 MB in total including photos.
- Photos served as AVIF/WebP in several sizes; models compressed with Meshopt or Draco; textures as KTX2.
- Target 30 to 60 fps, stable first.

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
- [ ] 3D: context loss, tab switching, quality step-down, heat after 3 minutes
- [ ] Sound: off by default, toggle works, complete without it
- [ ] RSVP message, calendar entry (time zone), map pin, share sheet
- [ ] Keyboard only, reduced motion, contrast
- [ ] No console errors or broken assets

## K. What you need to provide

See [ASSET_GUIDE.md](ASSET_GUIDE.md).

## L. Roadmap

Each phase ends with a build, a browser check and your review. Phone testing needs your devices.

| Phase | Deliverables | Needs from you | Complexity | Done when |
|-------|--------------|----------------|-----------|-----------|
| 1 Foundation + plain invitation | Project, design tokens, `.env` config, four-function schedule, RSVP, calendar, maps, share | Names, event details, WhatsApp number (placeholders work to start) | Low-medium | Every button works on a phone |
| 2 Look test + asset pipeline | Canvas, quality tiers, one pillar bay with lighting, optimise scripts | Approve the look or choose an asset route | High | Look approved, 30+ fps on your phone |
| 3 Entrance and doors | Scene 1, loader, sound toggle | Emblem initials, music | High | Tap opens doors smoothly |
| 4 Palace reveal | Scene 2 with names | Correct spelling of names | High | Readable in portrait |
| 5 The 25 | Scene 3 | Wedding date | Medium | Reads instantly, stable fps |
| 6 Memories | Scene 4 gallery | Photos and captions | Medium | Swipe and enlarge work |
| 7 Invitation card | Scene 5 unfold around the phase 1 text | Final wording | Medium | Legible without zoom |
| 8 Finale | Scene 6 and actions | none | Medium | All actions work |
| 9 Mobile optimisation | Tier tuning, lite mode | Test on family phones | Medium-high | Meets section H |
| 10 Polish and deploy | Preview image, favicon, live URL | Vercel account | Low-medium | Checklist J passes |

## Open questions

1. When should invitations go out?
2. Is there a budget for paid 3D models, or free and generated assets only?
3. English only, or Hindi (or another language) as well?
