# R10 mockups, part B: Care screens 5 to 8

Version v10.0.1 · 3 Dec 2026, 01:15 IST · Release R10 · Status: Draft · Owner: 🛠 Mark XXVIII

Mockups only, for the owner's approval stop (the R10 plan's D14 and Q1). No product code. Part B (mockup agent M2,
branch `r10-mockups-b`) draws screens 5 to 8 of the plan's section 9; part A (branch `r10-mockups`, its own
`README.md`) draws screens 1 to 4. They follow the plan as drafted (`docs/plans/r10-care.md` v10.0.1 on `r10-plan`):
Camera → Care as the panel's eighth tab, 4 + 4 (D1); each check names its person (D2, D3); the sleep-study set-up
(D8), the bed incline (D9), the nebuliser (D10) and skin (D5, D11); Readings and Settings (4.3, D4). Every fixed line
is section 6.2's, word for word. Phone 390 × 844 first (Care runs on the phone in his hand), one laptop 1920 × 1080
frame per screen for context, Night and Day.

No photo, no person and no body is drawn anywhere. The pictures are flat shapes (a bedroom with a blanket and a
blurred blob where a face is, a bed from the side, the nebuliser's parts); the live mask view draws only the oval,
the face points and the mask's shape; skin shows **no photo on any result screen**, only numbers and the ring drawn
from them, and its capture step shows a neutral stand-in (a grey field, a white paper, a grey disc). The people
(Amma, Achan) are made up.

**Contact sheet:** [`contact-sheet.png`](contact-sheet.png): every shot of the four screens, small, on one page.
**Key shots:** `png/5-sleep-incline-phone-night.png`, `png/6-nebuliser-phone-night.png`,
`png/7-skin-phone-day.png`, `png/8-readings-settings-phone-night.png`.

## Where they live

| Screen | Where | Opens from |
|---|---|---|
| 5. Sleep-study camera and Bed incline | Camera → **Care** → "Set-up and skin checks" → Start. A check fills the phone's screen like a Kitchen coach (`#p-camera.r8-full`: Back and its name, the two fixed lines, whose check); on the laptop it stays in the Camera panel | Care's home (part A's screen 1); `?do=care` opens Care, never a check |
| 6. Nebuliser | the same, "Set-up and skin checks" → Nebuliser → Start | the same |
| 7. Skin tracking | the same, behind the passkey door every time it opens (D5) | the same |
| 8. Readings and Settings | Camera → Care → Readings, or Settings: views inside the Camera panel, under its eight tabs (4 + 4), with Back | Care's home |

## Files

| File | What it is |
|---|---|
| `sleep-incline.html` | Screen 5. `?v=phone\|laptop&s=night\|day&st=sleep-day\|sleep-night\|sleep-usable\|sleep-unusable\|incline-zero\|incline-measure\|incline-photo\|incline-inside\|incline-below\|incline-unset` |
| `nebuliser.html` | Screen 6. `st=setup\|part\|joins\|mask-fit\|mask-still\|mask-covers\|mask-low\|mask-high\|mask-unsure\|checklist\|kept` |
| `skin.html` | Screen 7. `st=door\|agree\|photo\|measuring\|result\|review\|history\|timeout` |
| `readings-settings.html` | Screen 8. `st=readings\|readings-delete\|settings\|settings-angle` |
| `png/<n>-<page>-phone-{night,day}.png` | every phone state of a screen, in rows of up to six, captioned |
| `png/<n>-<page>-laptop-<state>-{night,day}.png` | the one full 1920 × 1080 frame per screen and theme |
| `contact-sheet.png` | all 74 shots, small |
| `kit/kit.css`, `kit/kit.js` | made by `tools/kit.py`, linked by every page: the console's own CSS and OFL fonts, then the scripts below |
| `tools/kit.py` | copies the console's stylesheets verbatim from `src/jarvis/api/static` (R9.1's ten plus `console-kitchen-camera.css`, the Camera panel's newest pane), comments stripped, fonts inlined |
| `tools/r10b-common.css` | the only new styling: what these screens add, in the console's tokens only |
| `tools/deck.js` | R9.1's deck stand-in, with 3 Dec 2026 18:40 and the Camera panel's **eight tabs** (`CAM_TABS` + Care) |
| `tools/pics-b.js` | the drawn pictures (bedroom by day, by night in grey, too dark; the bed from the side; the four nebuliser parts and the kit put together; skin's neutral stand-in) |
| `tools/care-b.js` | the Care pane's shared pieces (the two lines, whose check, the coach frame, marks, the bullet chart) and screens 5 and 8 |
| `tools/care-b2.js` | screens 6 and 7 (the live mask view, the ring) and the page builder |
| `tools/shoot.py` | takes every shot with Playwright, checks each one (below), builds the sheets, the laptop frames and the contact sheet |
| `tools/squash.py` | R9.1's: shrinks the PNGs in place |
| `.gitignore` | keeps `shots/` (the 74 single shots) and `tools/check-report.json` out of git |

## How to shoot them again

From `docs/plans/r10-mockups/` (no server: the pages open as files):

1. `python3 -I tools/kit.py` (standard library; the kit was made from `src/jarvis/api/static` at `6c799c59`)
2. `python -I tools/shoot.py` with Playwright 1.63 and its Chromium (here `/tmp/venv-c`); `--only <page>` for one
   screen, `--sheet-only` to rebuild the sheets and the contact sheet from `shots/`
3. `python3 -I tools/squash.py --flat png/*-phone-*.png png/*-laptop-*-day.png contact-sheet.png` and
   `python3 -I tools/squash.py png/*-laptop-*-night.png` (Pillow). The phone sheets are mapped without dithering
   (flat panels, a third of the size); the night laptop frames keep dithering so the Core's glow doesn't band.

## What each screen shows (each state in Night and Day, phone; one laptop frame)

### 5. Sleep-study camera set-up (row 264) and bed incline (row 273)

Every state carries the two lines ("Pictures stay on this device. Only the numbers you confirm are kept." · "Not
medical advice. Talk to your doctor about any care decision."), whose check, and the check's own first line.

| # | State | What it shows |
|---|---|---|
| 1 | Day photo (live) | Sleep-study camera · Achan. **"Your sleep clinic's instructions come first.** This checks only what the camera will see." Photo 1 of 3: the live view of the bedroom from the camera's spot (the face a blurred blob), "Stand the phone where the sleep-study camera will stand", **Take the photo** (64 px), Choose a photo ("or a screenshot of the sleep-study camera's own app"), the three photos as steps, and "Faces and personal things are blurred on this screen. The photo is never kept or sent." The "Camera on · Stop" chip. |
| 2 | Night photo (live) | Photo 3 of 3: the room in the camera's grey night view; "Make the room as dark as at night"; the day photo and the second day photo (10 s later) as taken thumbnails. |
| 3 | Usable | "Is this right?" **Usable**: the three photos; the bed fully in view, Achan lying on it (head, hips and ankles inside), lit by day, visible at night, steady (1 of 9 parts changed in 10 s), sharp, each a mark AND a word; Confirm, Retake; "Never a picture, a box or a point." |
| 4 | Not usable | **Not usable yet: 2 things to fix.** "The bed is cut off on the left: move the camera back or turn it left." and the night photo too dark, each with its fix; the rest still fine; Retake the photos, Keep as not usable; retakes counted. |
| 5 | Incline: Zero | Bed incline · Amma. **"This measures the angle only.** Your clinician decides the angle." The two ways (Phone on the bed · Side photo); "Amma's clinician set 30–45°"; a drawing of the phone flat on the mattress; the steps Zero and Measure; **Zero** (64 px); the sensor is read only after the tap, for 2 s, never kept. |
| 6 | Incline: Measure | Zeroed (the mattress tilts 1.5°, taken out); the phone along the backrest; **32°** live, "Hold still", 1.2 of 2 s. |
| 7 | The photo way, above | The bed from the side with the four taps (1 and 2 on the backrest, 3 and 4 on the bed) and their lines; "Level when taken: 1.2° … a photo tilted past 5° is refused"; **Backrest: about 48°.** on the bullet chart (0–80°, the clinician's band, the marker, a key in words); "Above the 30–45° your clinician set." |
| 8 | Inside | "Backrest: about 32°." "Inside the 30–45° your clinician set."; zero taken out, the way; Confirm keeps the angle, the way and "inside", nothing else. |
| 9 | Below | "Backrest: about 24°." "Below the 30–45° your clinician set." (amber, a mark AND words). |
| 10 | Isn't set | Achan: "Backrest: about 32°." "Your clinician's angle isn't set. JARVIS never suggests one."; no band on the chart; Type the clinician's angle in Settings. |

Laptop: Inside, in the Camera panel with its eight tabs.

### 6. Nebuliser (row 278)

"The cup" and "session" throughout; never "medicine" or "treatment". Every state: **"Your nurse's or the leaflet's
steps come first.** This checks the parts you show and where the mask sits."

| # | State | What it shows |
|---|---|---|
| 1 | Set up the kit (live) | Once for each kit, part 3 of 4: the tubing alone inside the corners on a plain surface; the cup and the mask (or mouthpiece) set up; "Each part is kept as numbers: its colours. Never the photo." |
| 2 | Parts: seen, not sure | Step 1 of 3. **Not sure this is the compressor.** (its small photo): it doesn't match the one you set up; Retake, Tick it: it's the compressor. The cup, the mask, the tubing: Seen. "Your tick always wins." |
| 3 | The joins | Step 2 of 3: the kit drawn (not a photo) with joins 1 to 3 numbered; tick each: the cup to the mask, the tubing to the cup, the tubing to the compressor; "Your ticks: the camera doesn't check the joins." |
| 4 | Face not in the oval (live) | Step 3 of 3: the oval, the four bands (forehead, eyes, nose and mouth, chin) named, the face points outside it; "Fit Amma's face inside the oval: the eyes in its upper part, the nose and mouth in the middle." |
| 5 | Hold still (live) | The points inside the oval, the oval solid; "Hold still for a second.", 0.6 of 1 s. |
| 6 | Covers | One frame: **The mask covers the nose and mouth.** Eyes clear, nose and mouth covered, against Amma's own "mask on, right" and "mask off" looks; Confirm, Check again. |
| 7 | Low | "The mask sits low: the nose isn't covered." (amber) |
| 8 | High | "The mask sits high: it reaches the eyes." (amber) |
| 9 | Not sure | "Not sure: please check the mask in a mirror." (the mask faint, a glare on it) |
| 10 | Checklist fallback | "Checking the mask live isn't reliable enough yet, so this is a checklist you tick." (D10's gate) and three ticks. |
| 11 | Kept | Session check kept for Amma, 18:36: parts 3 seen + 1 ticked, joins 3 of 3, the mask covers (live); "Kept as numbers and your ticks only. Never a picture." |

Laptop: Covers.

### 7. Skin tracking (row 265, the strictest)

| # | State | What it shows |
|---|---|---|
| 1 | The passkey door | Locked: "Skin tracking is the most private part of Care: open it with your passkey." **Open with your passkey** (64 px); it opens for 5 minutes on this device; each opening is written to the audit (when, for whom, never a number). |
| 2 | Agreement | "Open · 4:48 left", closes by itself, Close now. **"Only with Achan's agreement."**: "Achan agrees to this check today" (asked at every check); the three steps (a plain white paper, the photo as the stoma nurse shows, the taps); Take the photo; **"This measures colour only.** It can't tell why the skin changed. Show your stoma nurse any change that worries you." |
| 3 | The paper and the two taps | The neutral stand-in: the white paper marked, tap 1 the stoma's centre, tap 2 its edge (the radius, a dashed circle); Measure, Retake; the photo stays in memory only until it is measured. |
| 4 | Measuring | 44 of 80 small areas, the ring's empty frame; each area compared with Achan's own skin further out, never a fixed colour. |
| 5 | Numbers and the ring | Colour change 6.8, furthest reach 1.9× (top right); the ring drawn from the eight reaches (× the stoma's radius) and the same eight as numbers; **"Numbers only: the photo is gone."** |
| 6 | Matches what I see? | Who is looking (Achan · Stoma nurse · You), "Matches what I see" / "Doesn't match", Save, Retake; saved: the eight reaches, the change and this answer, never a picture or a point. |
| 7 | History | Behind the passkey, 3:12 left: 4 results in 30 days, each a small ring, the change, the furthest reach and the reviewer's answer, Delete. |
| 8 | Timed out | "Closed after 5 minutes", nothing of Achan's on screen, Open again with your passkey. |

Laptop: Numbers and the ring.

### 8. Readings and Settings

| # | State | What it shows |
|---|---|---|
| 1 | Readings | The Camera panel's eight tabs (Care chosen), Back · Readings, the two lines, whose readings (Me · Amma · Achan); Amma's last 30 days: the thermometer's last 10 as a line (37.2 °C today), its key. |
| 2 | Delete asks first | The one reading at 38.4 °C with the NHS's band line and its source and "Talk to your doctor about this reading."; Every reading; the checks (Nebuliser covers, Bed incline inside, Fall hazards 2 found), each with Delete; one asking "Delete this check? It can't be undone." Delete · Keep it. |
| 3 | Settings | How long to keep (readings and checks 90 days, skin 30 days; 7 to 365; swept each morning); the thermometer unit (°C · °F). |
| 4 | The bed angle | Each person's clinician bed angle: Amma 30 to 45°, Achan not set ("JARVIS never suggests one."), Save. |

Laptop: Readings.

## Where the console lacks a piece, or the plan was unclear (UI invented here, in its tokens and components)

1. **The two fixed lines in one promise box** (`.r8-promise`, two lines) and **whose check** (a person icon and
   words) under it; each check's first line in a `.bnote`.
2. **The sleep set-up's photo order:** the plan lists "the day, night and second photos", but D8's second day photo is
   10 s after the first, so it is drawn second (day, second, night). Its fixes other than the plan's own example
   ("cut off on the left") are mine; builder B's words are final. The blur line on its screens is the fall survey's
   fixed line, reused (6.2 gives the sleep check none, but 4.3 and 6.1 blur its photos).
3. **The bed incline:** the two ways as a `.seg.two`, the guide drawing, the live angle, the level line, and a
   bullet chart (0–80°) with the clinician's band and a key in words.
4. **The live mask view draws no face:** in the product it is the live picture with the oval over it. The outcome
   lines for covers, low and high are mine (only "not sure" is the plan's), and the checklist fallback's three
   items are mine (the plan says only "a checklist he ticks").
5. **Skin:** the door card, the open timer row with Close now, the ring (an 8-axis radar, the most a radar should
   carry) with an 8-cell table as its words, the reviewer as two choices plus Save, the history's small rings.
   **Plan unclear:** section 1 says the photo "is gone at once"; 6.1 says it is "emptied at Save". The mockup shows
   "Numbers only: the photo is gone." on the result, before Save (so builder D drops it when measuring ends).
6. **Readings and Settings as views** inside the Care pane (Back and a title, under the tabs), with a `.seg` for
   whose readings: part A owns Care's home and its person chips, which builder D should use instead. The 112 line
   is not on these views (D12: Care's home only, never next to a reading). The delete question is mine (the plan
   says "Delete"). Retention as a choice of 7, 30, 90, 180 or 365 days (the plan: settable from 7 to 365).
7. **The people's names** (Amma, Achan) are made up here; part A may use others.

## Design rules followed

- **The console's look, unchanged:** its stylesheets copied verbatim; the new pieces use only its tokens, fonts and
  components (the Kitchen coaches' flow, the BP card's chart, the Helpers rows, `.seg`, `.vopt`, `.vt-chip`).
- **ui-ux-pro-max** (nextlevelbuilder/ui-ux-pro-max-skill), for checks only, not a new style: text contrast 4.5:1
  computed on every shot (lowest 4.70); never colour alone (every mark has a word, the charts have keys in words);
  44 px targets on the phone (checked on every shot), the main action 64 px; the radar keeps to 8 axes with a table
  as its fallback, and a single value against a range is a bullet chart (its chart rules); visible focus is the
  console's own `:focus-visible`; shots at Motion Off with reduced motion, and nothing new moves.
- **Not medical:** no diagnosis, dose or medicine; bands only from the NHS with the source, angles only from his
  clinician; "the cup" and "session".

## Check results

`tools/shoot.py`, 74 shots (66 phone, 8 laptop): no text below 4.5:1 (lowest 4.70), no cut text or label, no mark
outside its picture, no text under the "Camera on" chip, no icon past 24 px, no phone target under 44 px, no sideways
overflow, no script errors, and **the care scan** (the plan's 6.3: R8's `NOT_MEDICAL` plus R10's additions, matched as
`jarvis.coach.words` does) finds none of its words in any panel's text, labels or chart words; its negative controls
("You may have an infection.", "Take 5 ml of the medicine.", "The angle should be 30°.", "Your home is safe.",
"A 2.5 mg dose may help.", "This rash is healing.") are all caught. Every PNG was also looked at, single shots and
sheets. Committed pictures, after squashing: 17 files, about 5.1 MB; the whole folder about 5.7 MB.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.1 | 3 Dec 2026, 01:15 IST | R10 | First draft of part B: screens 5 to 8, 33 phone states and 4 laptop frames, Night and Day; the eighth tab, Care; drawn pictures with no person, face or body; the care scan added to the shot checks; aligned with the R10 plan v10.0.1 (D1–D5, D8–D11, 4.3, 4.6, 6.2) | 🛠 Mark XXVIII |
