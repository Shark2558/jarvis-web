# R9 mockups: Kitchen & nutrition vision, the four new screens

Version v9.0.1 · 1 Dec 2026 · Release R9 · Status: Draft — for the owner's approval · Owner: 🛠 Mark XXVII

Mockups only, for the owner's approval stop. No product code. They show where each new screen lives, what it says and
how it looks in every key state, in the console's own look (Workshop theme), Night and Day. Every picture the camera
takes stays on the phone; the only way a photo leaves it is the optional "Ask Claude about this dish · about ₹2", which
says so and asks first.

**Contact sheet:** [`contact-sheet.png`](contact-sheet.png): every shot of the four screens, small, on one page.
**One strip per screen and theme** (phone, every state side by side): `png/<n>-<page>-phone-night.png` and `-day.png`.

## Where they live (no new dock tab, ADR-35)

| Screen | Where | Opens from |
|---|---|---|
| 1. Camera → Kitchen | Camera panel, a new **Kitchen** tab after Workout; on the phone a running coach fills the screen, as a Workout session does | Camera tab; Helpers → Kitchen → "Log a meal" or "Take a pantry photo" |
| 2. Meals and plate | Helpers panel, **Kitchen** tab (R11 Part D), two new sections at the top: "Meals today" and "Plate balance" | Helpers tab → Kitchen; a confirmed meal or plate lands here |
| 3. Pantry from a photo | The "Fridge or pantry photo" coach in Camera → Kitchen proposes; the ticked items land in Helpers → Kitchen → **Pantry** (R11's section), which gains two markers | Camera → Kitchen; Helpers → Kitchen → Pantry |
| 4. The measure coaches | Camera → Kitchen: Fill level, Ripeness, Trim yield, Browning | Camera → Kitchen |

## Files

| File | What it is |
|---|---|
| `camera-kitchen.html` | Screen 1. `?v=laptop\|phone&s=night\|day&st=first\|more\|active\|result\|ask\|error` |
| `meals-plate.html` | Screen 2. `?v=laptop\|phone&s=…&st=first\|log\|plate` |
| `pantry-photo.html` | Screen 3, phone. `?v=phone&s=…&st=first\|seen\|pantry\|error` |
| `measure-coaches.html` | Screen 4, phone. `?v=phone&s=…&st=fillset\|fill\|ripe\|trim\|brown\|error` |
| `png/1-camera-kitchen-phone-{night,day}.png` | Screen 1 on the phone: its six states side by side |
| `png/1-camera-kitchen-laptop-{first,result}-{night,day}.png` | Screen 1 on the laptop (1920 × 1080): the picker and "Is this right?" |
| `png/2-meals-plate-phone-{night,day}.png` | Screen 2 on the phone: three states |
| `png/2-meals-plate-laptop-{log,plate}-{night,day}.png` | Screen 2 on the laptop: today's meals and the plate |
| `png/3-pantry-photo-phone-{night,day}.png` | Screen 3 on the phone: four states |
| `png/4-measure-coaches-phone-{night,day}.png` | Screen 4 on the phone: six states |
| `contact-sheet.png` | all 46 shots, small |
| `tools/kit.py` | copies the console's own CSS (`console.css`, `console-deck.css`, `console-memory.css`, `console-voice.css`, `console-helpers.css`, `console-vitals.css`, `console-camera.css`, `console-camera-setup.css`, `console-coach.css`) and its OFL fonts into each page, so each page is self-contained |
| `tools/r9-common.css` | the only new styling: the pieces these screens add, in the console's tokens only |
| `tools/deck.js` | R8's deck stand-in (top bar, ruler, rails, Core, dock or tab bar), with R9's date, the Camera panel's real tab order plus Kitchen, and the Helpers panel's frame |
| `tools/pics.js` | the drawn stand-ins for what the camera sees (a lunch plate, a fridge shelf, a bottle, bananas, greens, cut apple) |
| `tools/kitchen.js` | the panes' shared pieces (the picker, a coach's head row, "Is this right?", the paid question and its confirm step, "can't read", meals today, the plate, the pantry) |
| `tools/shoot.py` | takes every shot with Playwright and checks each one, then builds the strips and the contact sheet |
| `tools/squash.py` | R8's: shrinks the PNGs in place (a 256-colour palette, dithered), text unchanged |
| `.gitignore` | keeps `shots/` (the 46 single shots) and `tools/check-report.json` out of git |

## How they were made

The R8 method, unchanged. Each page is plain HTML that opens on its own in a browser. `tools/kit.py` puts the console's
own stylesheets between the page's `KIT` markers, copied verbatim from `src/jarvis/api/static` (comments stripped),
with its self-hosted fonts inlined, then `tools/r9-common.css` and the three scripts. The markup uses the console's own
classes: the panel chrome, `.hp-tabs` / `.hp-pane` / `.hp-row` / `.hp-sec`, `.vt-card` and `.vt-chip`, `.tiles`,
`.seg`, the Voice panel's `.vopt` choice rows and `.vrange` slider, `.btn.sact`, `.bnote`, `.r8-promise`,
`.r8-checks`, `.r8-progs` and the Camera panel's full-screen session (`#p-camera.r8-full`). R8's Desk and Workout panes
are built now, so their stylesheet (`console-coach.css`) is copied in place of R8's mockup-only `r8-common.css`.
To rebuild: `python3 -I tools/kit.py`, then `python -I tools/shoot.py` (Playwright 1.63 with Chromium), then
`python3 -I tools/squash.py png/*.png contact-sheet.png` (Pillow).

## What each screen shows (each state in Night and Day)

### 1. Camera → Kitchen: the photo coaches

| # | State | What it shows |
|---|---|---|
| 1 | First time: the picker | The Camera panel's tabs with **Kitchen** after Workout. The promise ("Pictures stay on this device …"), a first-time note (suggestions learn from his own meals; until he has logged five they come from a starter list for his cuisines). The eleven coaches in three groups, each a row with Start: **Meals and labels** (Log a meal, Plate check, Scan a label), **Pantry and shopping** (Fridge or pantry photo, Basket mix, What's in this jar? marked "Live · spoken"), **Measure and check** (Fill level, Ripeness, Trim yield, Browning, Door seal check). |
| 2 | The picker, scrolled | The rest of the list on the phone. |
| 3 | Taking the photo | Log a meal fills the phone's screen: Back, the "Camera on · Stop" chip, "The picture stays on this phone. It is looked at here, then dropped." The live view with corners to fit the plate in and "Live view · on this phone only"; "Light good · the whole plate is in view"; **Take the photo**, Choose a photo, Type it instead. |
| 4 | Is this right? | The photo it looked at (small) and "Looked at on this phone. The photo is dropped when you confirm." The top 5 dishes **from his own past meals** (how often he logged each), editable; the portion (Half · Usual · Large · Double, with what "usual" means for him); about 650 kcal, 22 g protein, 106 g carbs, 15 g fat with **"US reference values (USDA FoodData Central); Indian recipes differ."**; **Confirm · Correct · Retake**. Below, the optional **Ask Claude about this dish · about ₹2**: "The photo is sent once, for this answer only, and not kept." |
| 5 | Ask Claude: the confirm step | It spends and a picture leaves the phone, so it asks first (amber, the console's colour for privacy notices): the photo leaves once for this one answer; it is not kept, JARVIS keeps only the answer for him to confirm; about ₹2, counted in Vitals like any reply; pictures sent from this phone today: 0. **Send once · about ₹2** or Cancel. |
| 6 | Can't read it | "I can't make out the dish. The photo is too dark, and half the plate is outside it." Three numbered fixes, Retake / Type it instead / Choose a photo, "Nothing was kept from this photo." The paid question is offered, never pushed. |
| L | Laptop | The same pane in the Camera panel beside the Conversation: the picker, and "Is this right?" ("this device" instead of "this phone"). |

### 2. Meals and plate (Helpers → Kitchen)

| # | State | What it shows |
|---|---|---|
| 1 | First time: no meals yet | "Nothing logged today", **Log a meal** (opens Camera → Kitchen) and Type a meal; the empty pantry below. |
| 2 | Today's meals | Each meal: the dish, the time, which meal, the portion, how it was logged, and about kcal, protein, carbs and fat; Edit. "Today so far": about 1,280 kcal, 42 g, 208 g, 30 g, with the USDA label and "No targets: this shows what you ate, not what you should." |
| 3 | Plate balance | Lunch's shares by weight against **"My Plate for the Day", ICMR-NIN (Dietary Guidelines for Indians, 2024)**, named on the card: vegetables and fruit 25 % (guide 42 %), cereals and millets 48 % (21 %), pulses, egg, meat, fish 15 % (7 %), milk and curd 8 % (25 %), nuts, seeds, fats, oils 4 % (5 %). A slider for each (the guide's share marked under it by a diamond, and said in words); moving one moves the others so the five stay 100 %. The wording is never medical: "More rice, fewer vegetables and less curd than the guide's day", "a direction for the day, not a rule for one plate", and that the guide counts raw weight. |

The guide's shares are ICMR-NIN's own day for about 2,000 kcal by raw weight: vegetables 400 g and fruit 100 g, cereals
250 g, pulses 85 g, milk or curd 300 ml, nuts and seeds 35 g, fats and oils 27 g (about 1,200 g), so 42, 21, 7, 25
and 5 % (nuts and seeds join fats and oils).

### 3. Pantry from a photo (phone)

| # | State | What it shows |
|---|---|---|
| 1 | First time: empty pantry | R11's empty pantry, plus **Take a pantry photo** and how it works. |
| 2 | What the photo found | The shelf with numbered marks; eight proposals he ticks, each saying how it was found (**Seen**, **Read** on the pack, **Barcode**): milk with "Best before 3 Dec, read on the pack", toor dal "about a quarter of 1 kg left: running low", a green bottle whose label wasn't read (unticked). **Add 7 to the pantry** / Retake; "Rice and onions are in your pantry already. Nothing is added until you tap Add; the photo is dropped then." |
| 3 | The pantry, marked | "2 running low · 1 to use soon · 9 items", the two rules in plain words, then each item with its marker as a word: **Running low** (toor dal, eggs), **Use soon · best before 3 Dec** (milk); where each came from. |
| 4 | Only part read (glare) | "The packs shine too much to read. 3 things seen; no words or barcodes could be read." Three fixes, the three seen items, Retake / Add these 3. |

### 4. The measure coaches (phone)

| # | State | What it shows |
|---|---|---|
| 1 | Fill level: set up a bottle | Once per bottle: a photo empty, a photo full (the dashed lines are where JARVIS found the bottom and the top), how much it holds (750 ml) and its name; Save this bottle. "Your bottles" lists the others. |
| 2 | Fill level: a reading | **About 450 ml of 750 ml**, a bar, give or take 50 ml; 60 % left, 300 ml gone, filled 09:10; earlier readings today; Save / Retake. |
| 3 | Ripeness | Pick the fruit (Banana · Mango · Papaya · Tomato); **Ripe · eat in 1–2 days** on a five-step scale; 8 % of the skin with visible spots; bruises, mould, cuts: none seen; "From the skin only … it can't see inside the fruit." |
| 4 | Trim yield | Before and after; **Kept 68 % of the bunch**; 32 % trimmed, his usual 61 %, his last trims; "By leaf area … weigh the bunch if you want grams." |
| 5 | Browning | Apple slices: **Light browning · 2 of 10** on a 0–10 scale, **25 min since cut**, the scores since it was cut; Check again in 15 min / Done. |
| 6 | Can't find the bottle | "I can't find the bottle's edges. The background is busy, and the cap is outside the photo." Three fixes; Retake / Set it up again. |

Every coach is free and works on the phone. Only what he confirms or saves is kept, as words and numbers; never a photo.

## Where the console's look forced a choice

1. **Seven Camera tabs as 4 + 3.** R8 set the Camera strip to 3 columns for six tabs (`console-camera.css`); a seventh
   would sit alone on a third row and cost the phone 48 px. The strip takes the Helpers panel's own 4 columns
   (`console-helpers.css`), the look the Helpers strip already has with 4 + 2. The longest name, WARDROBE, fits at
   390 px (checked on every shot). One rule changes.
2. **A coach fills the phone's screen**, with the Workout session's own rule (`#p-camera.r8-full`): the panel's 620 px
   between the top bar and the tab bar can't hold a live view, or "Is this right?" with its actions. The head row steps
   down for the camera-on chip only while the camera is on (the built Workout pane keeps that gap always).
3. **The sliders are the Voice panel's `.vrange` as it is.** Chromium draws its unfilled track light grey on Night
   too; it is left as the console shows it, not restyled. The guide's mark is a diamond under the track, and the words
   say the guide's share, so nothing rests on the mark.
4. **Headings inside Camera cards.** `console-camera-setup.css` zeroes every `h4` in a Camera card
   (`#p-camera .r8-card h4`); two R9 sub-headings keep their gaps with a rule of the same weight.
5. **The photos are drawings in food's own colours**, not console tokens: they stand for what the camera sees and look
   the same in Night and Day. Only what JARVIS adds on top of them uses tokens (the corners, the numbered marks, the
   bottle's dashed lines, the captions on the panel material).
6. **Amber for the paid question's confirm step**: the console keeps amber for privacy notices and approvals, and a
   photo leaving the phone is both. "Can't read" cards use the same amber card as R8's warnings.
7. **Long panes scroll**, as R8's did: the picker on the phone, Helpers → Kitchen below the plate.

## Design rules followed

- **The console's look, unchanged:** its stylesheets are copied verbatim; the new pieces use only its tokens, fonts
  (Orbitron, Rajdhani, Share Tech Mono, the system sans) and components. Nothing in the console's own files changes.
- **ui-ux-pro-max** (nextlevelbuilder/ui-ux-pro-max-skill): followed for UX and accessibility: text contrast 4.5:1
  checked by computation on every shot (lowest 4.70, white on the accent button); never colour alone (every marker,
  source and stage is a word; the plate's swatches have names and numbers); 44 px targets on the phone; every input
  has a visible label; confirm before a cost; errors next to their cause with numbered fixes and a way on (its
  "Error Recovery" and "Actionable Error Messages" rules); shots at the console's Motion Off. Its generated design
  system (Flat Design, an emerald and orange palette, a landing-page "Hero + Testimonials" pattern) was not used: the
  console's own look is fixed, and a landing pattern does not fit a panel.
- **Plain words** for a non-technical owner; no medical words. The nutrition label and the guide are named where the
  numbers are.

## Check results

`tools/shoot.py`, 46 shots (38 phone, 8 laptop): no text below 4.5:1 (lowest 4.70), no cut text or label, no icon
past 24 px, no sideways overflow, no script errors. Every PNG was also looked at, single shots and strips.
Committed pictures, after squashing: 17 files, about 7.8 MB.

## Change log

| Version | Date | Change |
|---|---|---|
| v9.0.1 | 1 Dec 2026 | First draft: four screens, 23 states (19 phone, 4 laptop), Night and Day; one phone strip per screen and theme, the laptop shots of screens 1 and 2, the contact sheet; the kit (R8's method), `tools/pics.js`, `tools/kitchen.js` and the checks. |
