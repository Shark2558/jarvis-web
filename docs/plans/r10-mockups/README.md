# R10 mockups (M1): Camera → Care, screens 1–4

Version v10.0.1 · 3 Dec 2026, 01:05 IST · Release R10 · Status: Draft · Owner: 🛠 Mark XXVIII

Mockups only, for the owner's approval stop (the R10 plan's D14 and Q1). No product code. They show where the first
four Care screens live, what they say and how they look in every state the plan's section 9 lists, in the console's own
look (Workshop theme), Night and Day, **phone 390 × 844 first** (Care runs on the phone in his hand) and one laptop
1920 × 1080 frame per screen for context. They follow the R10 plan as drafted (`docs/plans/r10-care.md` v10.0.1 on
`r10-plan`): Camera → Care as the panel's eighth tab, 4 + 4 (D1); whose care, each person with their own yes (D2); the
checks in two groups (D3); the thermometer (D6, 4.6); the fall survey (D7, 4.3); the fixed lines of section 6.2, word for
word. Screens 5–8 (sleep-study set-up and bed incline, nebuliser, skin, Readings and Settings) are M2's, on
`r10-mockups-b`, with their own `README-b.md`.

The pictures are drawings (`tools/carepics.js`): a thermometer's seven-segment screen on a bedsheet and a bedroom in flat
shapes. No photo, no person, no body, no brand. People's names are made up (Amma, Achan, Anu: the same people as M2's
screens, plus a baby for the NHS's rows).

**Contact sheet:** [`contact-sheet.png`](contact-sheet.png): every shot of the four screens, small, on one page.
**Key shots:** `png/1-care-home-phone-night.png`, `png/2-add-person-phone-night.png`, `png/3-thermometer-phone-night.png`,
`png/4-fall-survey-phone-night.png` (each with its `-day` twin and its laptop frame).

## Where they live

| Screen | Where | Opens from |
|---|---|---|
| 1. Care home | Camera panel → **Care**, the eighth tab (Look, Results, Cameras, Wardrobe / Desk, Workout, Kitchen, Care: the console's own 4-column rule, no CSS change) | The Camera tab; `?do=care` (opens, never acts) |
| 2. Add a person and their yes | Care → **Add a person**; Care → **Edit Amma** → Remove. On a phone it fills the screen like a Kitchen coach (`#p-camera.r8-full`), with Back | Care home |
| 3. Thermometer | Care → Thermometer reading → **Start**. Fills the phone like a coach; the camera starts only from Start | Care home |
| 4. Fall survey | Care → Fall hazards at home → **Start**. Fills the phone like a coach | Care home |

## Files

| File | What it is |
|---|---|
| `care-home.html` | Screen 1. `?v=phone\|laptop&s=night\|day&st=empty\|me\|person\|due\|footer` |
| `add-person.html` | Screen 2. `?…&st=adult\|child\|refused\|remove` |
| `thermometer.html` | Screen 3. `?…&st=take\|confirm\|correct\|unread\|letters\|implausible\|kept\|baby` |
| `fall-survey.html` | Screen 4. `?…&st=room\|photo\|findings\|ticks\|kept` |
| `png/<n>-<page>-phone-{night,day}.png` | every phone state of a screen side by side (shot at 2x, drawn at 1.5x) |
| `png/<n>-<page>-laptop-<state>-{night,day}.png` | the one whole 1920 × 1080 frame per screen and theme (context) |
| `contact-sheet.png` | all 52 shots, small |
| `kit/kit.css`, `kit/kit.js` | made by `tools/kit.py`, linked by every page: the console's own CSS and OFL fonts, then the scripts below |
| `tools/kit.py` | copies the console's own stylesheets verbatim from `src/jarvis/api/static` (R9.1's ten plus `console-wardrobe.css` and `console-kitchen-camera.css`, the sheets the Camera panel's newest panes load), comments stripped, fonts inlined |
| `tools/r10-common.css` | the only new styling (builder D's `console-care.css`): the Care pane's places, in the console's tokens only |
| `tools/deck.js` | R9.1's deck stand-in, with this evening's time (Thu 3 Dec 2026, 19:05) and the Camera panel's eighth tab |
| `tools/carepics.js` | the drawn stand-ins: the thermometer (read, glary, "Lo", 25.4 °C) and the bedroom with its blurred blobs |
| `tools/care.js` | the four screens' pieces and the plan's fixed lines |
| `tools/shoot.py` | takes every shot with Playwright, checks each one, builds the strips, the laptop frames and the contact sheet |
| `tools/squash.py` | R8's: shrinks the PNGs in place (a 256-colour palette; `--flat` without dithering) |
| `.gitignore` | keeps `shots/` (the 52 single shots) and `tools/check-report.json` out of git |

## How they were made, and how to shoot them again

R9.1's method (itself R9's and R8's). Each page is plain HTML that opens on its own in a browser from this folder. From
`docs/plans/r10-mockups/`:

1. `python3 -I tools/kit.py` (standard library; writes `kit/kit.css` and `kit/kit.js` from the console's files at
   `main` @ `c491865` (static at `6c799c5`) and the tools)
2. `python -I tools/shoot.py` with Playwright 1.63 and its Chromium (`/tmp/venv-c`); `--only <page>` for one screen,
   `--sheet-only` to rebuild the strips and the sheet from `shots/`
3. `python3 -I tools/squash.py png/*-phone-*.png png/*-laptop-*-day.png` and
   `python3 -I tools/squash.py --flat png/*-laptop-*-night.png contact-sheet.png` (Pillow)

The markup uses the console's own classes: the Camera panel's frame (`.hp-tabs`, `.hp-pane`), the Desk pane's rows
(`.hp-sec`, `.hp-row.r8-sess`), the Kitchen pane's coach pieces from `console-kitchen.css` (`.r9-head`, `.r9-stage`,
`.r9-corners`, `.r9-cap`, `.r9-hint`, `.r9-ctl`, `.r9-shot`, `.r9-steps`), `.vt-card.r8-card` (amber `.r8-warn`),
`.vt-chip` with `data-status`, the BP card's urgent box (`.bnote.bad.r8-bp-steps`), category line (`.r8-bp-cat`), chart
and table (`.r8-bp-chart`, `.r8-bp-every`), `.seg`, `.vlist`/`.vopt`, `label.hp-field`, `.minput`, `.lerr`, `.r8-checks`,
`.tiles`, `.bnote`, `.r8-promise`, `.btn.sact` (`.primary`, `.danger`) and the confirm dialog `.bdialog`. The Care root
is its own class (`.r10-care`), repeating the Kitchen pane's few `.r9-kit` rules, so builder D loads
`console-kitchen.css` for the coach pieces (as the Kitchen pane does) and never borrows the Kitchen pane's root.

## What each screen shows (each state in Night and Day)

Every Care screen carries the plan's two lines in the coaches' promise box: **"Pictures stay on this device."** Only the
numbers you confirm are kept. **"Not medical advice."** Talk to your doctor about any care decision.

### 1. Camera → Care home

| # | State | What it shows |
|---|---|---|
| 1 | Empty | The eight tabs, 4 + 4, Care chosen. Whose care: "Care is for you until you add someone, with their yes." and **Add a person**. "Checks for you": Thermometer reading, Fall hazards at home, each with Start; then "Set-up and skin checks", "For someone at home who uses one.", Sleep-study camera, Bed incline, Nebuliser, Skin (Passkey). |
| 2 | Me chosen | The person picker: Me, Amma, Achan, Anu (Me chosen); "Your own checks: no yes is needed for you."; Add a person. |
| 3 | A person chosen | Amma chosen: "Amma · family · adult · yes given 1 Dec 2025", **Edit Amma**; "Checks for Amma" (each Start's name says whose: "Start Thermometer reading for Amma"). |
| 4 | Yearly yes due | An amber card: **Still OK to keep Amma's care readings?** "Amma said yes on 1 Dec 2025. Ask Amma again before you tap. Care asks once a year, as Faces does." **Yes, still OK** · Remove Amma. |
| 5 | The rest and the 112 line | The set-up and skin checks; "Readings and settings": Readings (Amma's last 30 days) and Settings, each **Open** (M2's screen 8); the footer: **"In an emergency, call 112** (India's Emergency Response Support System)." Never tied to a reading (D12). |

### 2. Add a person and their yes

| # | State | What it shows |
|---|---|---|
| 1 | An adult | Back · ADD A PERSON. Name (his words, up to 40 letters), Relation (family, friend, helper, other: Faces' list), Age group (Adult, Child, Baby 3 to 6 months, Baby under 3 months; "the NHS's rows need it; never a birth date"; a baby's is asked again at each reading), Link to someone in Faces ("A yes to face recognition is not a yes to care readings: it is asked here."). **Amma's own yes**: "Read this to Amma. Amma ticks it.", the statement, the tick "Amma agrees · Ticked by Amma", Save · Cancel, "Nothing is kept for Amma until this is ticked and saved." |
| 2 | A baby | Anu, Baby 3 to 6 months, not linked ("Linking only fills in the name. It never skips the yes."). **A parent's or guardian's yes**: the child statement (Faces' child form plus the care parts), "I confirm this · Parent or legal guardian". |
| 3 | Refused | Amma's statement not ticked: the tick's red rule and the error under it (role alert): "Tick the statement first: Care keeps nothing for Amma without Amma's yes."; and the rule in words: "An adult agrees for themselves; a parent or guardian can't agree for them. A child's yes is a parent's or legal guardian's." |
| 4 | Remove (the passkey) | Back · EDIT · AMMA, the form, "Remove": "Deletes Amma and everything of Amma's in Care: the yes, the readings, the checks and the skin results. You will be asked for your passkey." Then the console's confirm dialog: **Remove Amma?** "Amma's yes, readings, checks and skin results are deleted now. This can't be undone." "You will be asked for your passkey." **Keep Amma** · **Remove Amma** (red). |

### 3. Thermometer (row 260)

| # | State | What it shows |
|---|---|---|
| 1 | Taking the photo | Back · THERMOMETER · AMMA; the "Camera on · Stop" chip; the live picture with the corners round the thermometer's screen; "Live view · on this phone only"; "Fit the thermometer's screen inside the corners, flat and steady."; **Take the photo** (64 px), Choose a photo, Type it instead. |
| 2 | Is this right? | Card "Thermometer reading", "Not kept yet": a small copy of the photo ("Looked at on this phone."), **Is this right?**, **37.8 °C** large ("read by the camera · °C from the screen"), Confirm · Correct · Retake, "Nothing is kept until you confirm." |
| 3 | Correct | "Change what the camera read.": the number typed (32.0 to 43.9 °C) and the unit, °C or °F; "°F readings are kept as °C and shown your way."; Confirm · Cancel. |
| 4 | Can't read it | Amber "Can't read this one": the photo's small copy with the glare, **"I can't read that screen. Please type the number, or hold it steady and retake."**, Type the number · Retake · Choose a photo, "Nothing was kept from this photo." |
| 5 | Letters | The screen shows "Lo": **"The screen shows letters, not a number. Measure again, then retake."** |
| 6 | Not a body temperature | 25.4 °C: **"That doesn't look like a body temperature. Check the screen, then retake or type it."** |
| 7 | Kept | "Amma's reading is kept.", **38.4 °C** (today 19:05, read by the camera), the NHS band line **"38 °C or above: a high temperature (by NHS, High temperature (fever) in adults, 2026)."** and "Talk to your doctor about this reading."; Amma's last 10 readings as the BP card's line chart with a summary in words and "Every reading (10)"; Read another · Done. |
| 8 | A baby | Anu, 39.2 °C: the NHS's urgent row FIRST, in the BP card's urgent box: **"The NHS (High temperature (fever) in children, 2024) says a baby this age with this temperature needs urgent medical advice. Talk to your doctor now."**; Is this right?; "Anu's age group today" asked again (Under 3 months · **3 to 6 months** · Child); the children's band line; Confirm · Correct · Retake. |

### 4. Fall survey (row 261)

"**This is not a safety inspection.** It points out what the camera can see; you decide what to change." is on every
survey screen and stays at the top while the survey scrolls.

| # | State | What it shows |
|---|---|---|
| 1 | The room | Which room? Bedroom, Bathroom, Kitchen, Hall, Stairs, Living room, Other; the up-to-3 photos (the doorway, the way through, the bed or the bath); "Faces and personal things are blurred on this screen. The photo is never kept or sent."; **Start**, Choose a photo. |
| 2 | The photo | "Photo 1 of 3 · the doorway": the bedroom drawn dim (19:05), the framed photo's face, the bag, the book and the laptop blurred; the **floor line** (55 % down, a 44 px handle) and the **path** (the floor's middle third) he can drag ("Tab to one and use the arrow keys"); numbers 1–3 on what it found. |
| 3 | What the camera can see | 1 Furniture in the way (a chair covers part of the path): **Yes, a hazard**; 2 Something on the floor (a bag by the bed): **Not a hazard**; 3 A pet in the way (a cat on the path): not answered yet; ? **"The photo looks dim: is the room this dark at night?"** (Yes, this dark · No, lighter); Next photo · Retake · Tick the rest. |
| 4 | His ticks | "Bedroom: what you tick", **"I can't see rugs, cords or wires, wet floors, loose steps or handrails: please tick those yourself."**, the CDC's questions for a bedroom, word for word (throw rugs; papers, shoes, books on the floor; wires or cords; the light near the bed; the dark path to the bathroom), each ticked one with its CDC tip; **"Questions and tips from the CDC's STEADI checklist, Check for Safety (2017)."**; Save. |
| 5 | Kept | "Amma's bedroom survey is kept." "The photos are gone. Kept: the room, your answers and your ticks." 2 hazards you confirmed, 1 not a hazard, 3 you ticked; what the camera saw and what he answered; what he ticked with the tips; Another room · Done. |

## Where the console lacks a piece (UI invented here, in its tokens and components)

1. **The person picker** is the console's `.seg` (one of many), four across, wrapping for up to 9; the plan says "chips",
   and the console has no choosable chip. Add a person and Edit <name> are `.btn.sact` beside it.
2. **The yearly yes** is an amber `.r8-card.r8-warn` with Faces' words "Yes, still OK"; Faces shows only a line.
3. **Readings and Settings** are reached from two home rows with **Open** (M2 draws them as sub-views with Back).
4. **Add a person** is a full-phone sub-view, not Faces' small dialog (the statement must be read aloud). The statement
   wears Faces' `.fstmt` look (a 3 px rule; `console-faces.css` isn't loaded in the Camera panel, so the rule is copied);
   the tick is a `.vopt` row naming who ticks.
5. **The statement words** (`cc1`) are drafts from 4.4's description; builder A's final words replace them.
6. **Remove** uses the console's `.bdialog` (as Faces and Privacy confirm), drawn open over its scrim, with named buttons
   (Keep Amma, Remove Amma) and `.btn.danger`.
7. **The thermometer's corners** are R9's `.r9-corners`, wide and low for a screen; **the reading** is the BP card's
   `.r8-bpnum` look as one tile; **the trend** is the BP card's chart with one series; Correct's unit is a `.seg.two`.
8. **The baby's age group**, asked again at each reading, sits on the "Is this right?" card as a three-way `.seg`.
9. **The fall survey's marks** (dashed floor line and path, a 44 px handle, tags, amber numbered markers matching the
   list) follow R9.1's set-up marks; each answer is a `.seg.two`; the not-an-inspection line is `position: sticky`.
10. **Button and answer words** the plan doesn't give: Edit Amma, Open, Type the number, Next photo, Tick the rest, Back
    to the photos, Another room, "Yes, this dark" / "No, lighter", the refusal's words, the check rows' one-line
    descriptions, and the can't-read causes ("A lamp's glare covers the screen.").

## Where the plan was unclear (for the Workshop and the owner)

1. **The kept thermometer example:** the plan's "Is this right? 37.8 °C" has no band line (none below 38 °C), so "kept,
   with the trend and the NHS band line" shows a later reading, 38.4 °C.
2. **Where the baby's urgent row shows:** "the card follows the BP card", whose steps come first on the proposal and on
   the saved card; drawn on the proposal (with the age group asked there). Builder D: on the kept card too.
3. **The CDC's own questions trip the not-medical scan:** "Do you have throw rugs on the floor?" and "Do you have to walk
   over or around wires or cords…?" hit `NOT_MEDICAL`'s "you have", and the bathroom's "Do you need some support…" hits
   the care list's "you need". 6.3 says sourced lines pass as their source's words: I0 and builder B must list the CDC's
   lines that way. A scan of every state here found no other hit.
4. **"When you walk through a room, do you have to walk around furniture?"** is left out of his ticks: the camera's
   "Furniture in the way" answers it, and 4.6's tick list doesn't name it. Confirm.
5. **The yearly yes:** D2 says "Faces' yearly question"; drawn as his tap after asking the person, as Faces does. If the
   person should tick the statement again, the card needs the statement and the tick.
6. **Shared example data with M2:** the same people (Me, Amma, Achan; Anu is added here for the NHS's baby rows) but
   different readings (M2's Readings shows 37.2 °C today 18:20). Align at the join if wanted.

## Design rules followed

- **The console's look, unchanged:** its stylesheets copied verbatim; the new places use only its tokens, fonts
  (Orbitron, Rajdhani, Share Tech Mono, the system sans) and components. Nothing in the console's own files changes.
- **ui-ux-pro-max** (nextlevelbuilder/ui-ux-pro-max-skill), for checks only, not a new style: text contrast 4.5:1
  computed on every shot (lowest 4.70, Night and Day checked apart); never colour alone (every finding, answer and
  state is a word; the marks are numbered); 44 px phone targets on every shot and 8 px between them; inline errors
  under the field with `role="alert"` and `aria-invalid` ("Focusable Error Summary", "Inline Validation"); the
  destructive Remove behind a confirm dialog with named buttons ("Confirmation Dialogs", "Modal Dialog Focus": the
  console's own `showModal()` dialog keeps focus); the drag marks have a keyboard way; the trend chart has an axis, a
  summary in words and "Every reading"; visible focus is the console's own `:focus-visible`; shots at the console's
  Motion Off with reduced motion, and nothing new moves.
- **Plain words; not medical, not a safety device:** no diagnosis, dose or medicine; band lines only as the NHS's with
  the source; "This is not a safety inspection." on every survey screen; 112 only on the home, with its source.

## Check results

`tools/shoot.py`, 52 shots (44 phone, 8 laptop): no text below 4.5:1 (lowest 4.70), no cut text or label, no mark
outside its photo, no icon past 24 px, no phone target under 44 px, no sideways overflow, no script errors. Every PNG
was also looked at, single shots and strips. A scan of every state's words against R8's `NOT_MEDICAL` and the care
list of 6.3 found only the CDC's sourced questions (above). Committed pictures, after squashing: 17 files, about
4.8 MB; everything committed here about 5.2 MB.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.1 | 3 Dec 2026, 01:05 IST | R10 | First draft (M1): screens 1–4, 22 phone states and 4 laptop frames, Night and Day; the eight tabs 4 + 4; whose care with each person's yes; the thermometer with the NHS's lines; the fall survey with the CDC's questions and the blur; R9.1's tools adapted (the kit's two newer sheets, the deck's eighth tab, drawn thermometer and room, phone strips at 1.5x, laptop frames only) | 🛠 Mark XXVIII |
