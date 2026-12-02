Version v10.0.2 · 3 Dec 2026, 02:55 IST · Release R10 · Status: Approved · Owner: 🛠 Mark XXVIII

# R10 — Care & health assist: the plan

**Release:** R10 "Care & health assist" (`v10.0.0`): the six care rows that run on the phone in his hand (260, 261, 264, 265, 273, 278). He approved them on 14 Nov 2026 for "build 6, with your phone in hand"; R9 did not build them. One plan, one pull request, after R9.1 (live since 2 Dec 2026, 22:09 IST, `v9.1.0`, PR #54, `main` at `c491865`). Rows 279 and 280 need a camera fixed at a medicine station and stay Pending (Q2). Three small R9.1 follow-ups ride along (section 7.4).

**Order and approval:** the owner's order (17 Nov 2026, reaffirmed 27 Nov) ran to R9 and R9.1; R10 is the next build. This plan goes to him at the approval stop with the mockups and four questions (section 9). Nothing is built before his answer; "go with the defaults" is an answer, and every decision below has one.

**Layers:** 1 (Camera → Care, the panel's eighth tab; the person picker; the six checks' screens), 2 (`digits` v2: a decimal point, four digits, the °C or °F glyph; the phone's tilt sensor, read by the pane; R13's `face` boxes to blur faces on the screen), 3 (the registry's six care use cases; whose care: people with their own yes), 5 (the six checks, fixed rules, no AI), 7 (`care_people`, `care_readings`, `care_skin`, sealed under a new keyring purpose `care`; three Privacy rows), 8 (fixed words on the cards; no push, nudge or brief line). Cross-cutting: privacy (consent, restricted access, a passkey for skin), safety (never a diagnosis or a dose), evals on made-up photos. **Skill:** Health & Wellbeing (ADR-20's 11th). **Phase:** 5 (home and camera), with Phase 3's people.

**Sources read for this plan (3 Dec 2026):** the workbook `JARVIS_Requirements_Complete_v13.1.16.xlsx` (sheet Requirements rows 260, 261, 264, 265, 273, 278–280; sheets "Vision use cases", "Cameras", "Release Plan"); the Architecture Design Document v9.1.2 (kept privately; chapters 00–13); `docs/plans/r9-1-kitchen-camera.md` v9.1.3, `docs/plans/r9-kitchen.md` v9.0.3, `docs/plans/r8-vision.md`, `docs/plans/r4-vitals-health-people.md`; the code in `src/jarvis/api/static/console-camera-panel.js`, `console-camera.css`, `console-vision.js` (`still`, `CHECKS.digits`, R13's `face` and `person`), `console-vision-r8.js` (`readDisplay`, `cocoObjects`), `console-vision-r9.js` (`measure`), `console-coach-kitchen.js` (`flow`, `shoot`, `look`, `cantRead`), `console-coach-bpcard.js`, `console-coach-kitchen-camera.js` (`start`), `console-voice-safety.js`, `console-privacy.js` (`MAX_CARDS`), `console-r7.js`, `console-r7-links.js`; `src/jarvis/coach/usecases.py`, `store.py` (`item_of`), `bp.py`, `words.py`, `privacy.py`, `people.py`, `kitchen/sessions.py`; `src/jarvis/faces/consent.py`, `models.py`; `src/jarvis/vision/results.py` (`DigitLine`, `DIGIT_MAX`); `src/jarvis/keyring.py` (`PURPOSES`); `src/jarvis/permissions/models.py` (`Purpose`, `TARGETED_PURPOSES`); `src/jarvis/api/privacy.py`, `personal.py`, `coach.py`, `camera_spots.py`, `r91_wiring.py`, `app.py`; `src/jarvis/config_coach.py`; `src/jarvis/mobile/ports.py` (`LAUNCH_WORDS`); `src/jarvis/homebridge/camcheck.py`, `static/kitchen.js`; `deploy/home/setup-windows.ps1`, `README.txt`; `evals/faces/run.py`; `tests/test_r8_not_medical.py`, `test_r91_privacy_cap.py`, `test_r13_seams.py`, `test_r13_d_scan.py`, `test_r9_console_seams.py`, `tests/browser/test_r8_camera_setup.py`, `tests/r7_jsguard.py`; `.github/workflows/ci.yml`. Public sources (read 3 Dec 2026): the NHS pages "High temperature (fever) in adults" (last reviewed 19 Oct 2026) and "High temperature (fever) in children" (last reviewed 3 Jan 2024); the CDC's STEADI brochure "Check for Safety: A Home Fall Prevention Checklist for Older Adults" (2017, a US government work); the Ministry of Home Affairs' page on 112, India's Emergency Response Support System (ERSS).

---

## 1. What you get (in plain words)

**A Care tab in the Camera panel, for you and the people you look after at home.** Each check runs on your phone with fixed rules and no AI. You pick whose check it is first; anyone other than you is added once, with their own yes (a parent's or guardian's for a child). You always see what it found and tap **Confirm**, **Correct** or **Retake**; nothing is kept before that, and never a picture.

- **Thermometer reading (row 260).** Photograph a digital thermometer's screen: JARVIS reads "37.8 °C" on the phone. You confirm it or type it. It is kept with the time for that person, with a small trend. At 38 °C or more it shows the NHS's own words with the source and "Talk to your doctor about this reading."; for a baby, the NHS's urgent rows. Never a diagnosis.
- **Fall hazards at home (row 261).** Photograph a room from its doorway. JARVIS points out what the camera can see: furniture in the way, things on the floor, a pet in the way, a dim photo. It asks you to tick what it can't see (rugs, cords and wires, a wet floor, loose steps, handrails) from the CDC's home checklist. Faces and personal things are blurred on the screen. **This is not a safety inspection.**
- **Sleep-study camera set-up (row 264).** From where the sleep-study camera will stand (or a screenshot of its own app's picture): is the whole bed, and the person lying on it, in view, lit by day, visible at night and steady? Your sleep clinic's instructions come first.
- **Bed incline (row 273).** Lay your phone flat on the mattress, then along the backrest: "Backrest: about 32°." If the person's clinician gave an angle, you type it once and JARVIS says whether the bed is inside it; it never suggests one. A side photo with four taps is the second way.
- **Nebuliser check (row 278).** Show each part to the camera (the cup, the mask or mouthpiece, the tubing, the compressor), tick the joins, then the live camera checks whether the mask covers the nose and mouth. Never a dose or a medicine.
- **Skin around a stoma (row 265).** The most private check: opened with your passkey each time, and only with the person's agreement. A guided photo beside a plain white paper; you tap the stoma's centre and its edge; JARVIS measures the colour change and how far it reaches, as numbers. The person or their nurse says whether that matches what they see. The photo is gone at once: never a picture, never "infection" or any diagnosis.

**Privacy.** Pictures stay on the phone and are emptied after each check. What is kept: the numbers you confirmed, the time and whose they are, sealed with a key of their own. Care stays on the console: never in the morning brief, a push, a nudge, Telegram or the AI's tools. Privacy lists it in three rows with export and delete (your passkey), and Care removes one person and everything of theirs.

**What it costs.** ₹0 a month: everything on your phone, fixed rules, no AI call, no new account or key. Nothing to buy.

**What you do.** Open Camera → Care, add the person you care for (with their yes), then try the thermometer and one room (section 10).

---

## 2. The rows and their acceptance tests

The exit checks and privacy safeguards are the workbook's (v13.1.16), copied verbatim into `docs/plans/r10-integration/ROWS.md` at I0; where the workbook asks more, it wins. CI proves each on made-up photos, sensor streams and task results (section 8); his phone and home are the live proof (section 10). **Every bar is measured on held-out fixtures the thresholds were never tuned on** (R9.1's cooking-steps gate passed on its tuning scenes and missed on held-out ones: ADD chapter 12, G88).

| Row | Feature (sheet id, priority) | Use case (mode: tasks) | Acceptance test (the workbook's exit check, then the numbers) |
|---|---|---|---|
| 260 | Digital Thermometer Screen OCR Care Logger (HC-94, Must) | `thermo` (still: `digits quality`) | "Numeric transcription error; manual correction rate": **20 of 20** made-up screens read right (a release exit check); on 200 harder screens **no wrong number is ever proposed** (a doubtful one is refused) and refusals stay ≤ 10 %; a typed or corrected reading counts in `corrected`, and the rate is reported |
| 261 | Home Fall-Hazard Photo Survey (HC-20, Must) | `fall-survey` (still: `objects quality`; the pane runs `face` to blur) | "Visible-hazard recall; reviewer agreement; correction rate": every planted visible hazard found in **10 of 10** test photos (a release exit check) and recall ≥ 90 % on 40 held-out scenes; ≤ 1 false hazard in 10 photos; his "Yes, a hazard" and "Not a hazard" taps counted (agreement and correction rates reported); every face and personal thing blurred on the screen |
| 264 | Home Sleep-Study Camera Setup Quality Auditor (HC-117, Should) | `sleep-setup` (still: `objects pose quality measure`) | "Usable coverage recall; retake reduction": an unusable set-up (bed or person cut off, too dark by day or not visible at night, moved, blurred) is called unusable in ≥ 95 %, a usable one usable in ≥ 90 %; each reason names its fix, and on fixture sequences one guided retake fixes each single fault (retakes counted) |
| 265 | Peristomal Skin Appearance Tracking (HC-45, Should) | `skin` (still: `measure quality`) | "Boundary agreement; reviewer concordance": the changed area's reach within **0.25 of the stoma's radius** in ≥ 90 % of directions and its colour change within ±2 ΔE, **on each of six skin tones separately**; the reviewer's "Matches what I see" or "Doesn't match" kept with every result (concordance reported) |
| 273 | Head-of-Bed Inclination Setup Photo Checker (HC-110, Should) | `bed-incline` (sensor: no task; photo: `quality`) | "Backrest angle MAE; setup-check completion rate": MAE ≤ **1.5°** by the tilt sensor (made-up streams 0–80°, noise, a bump, a floor that isn't level) and ≤ **3°** by the photo's taps; checks started and finished counted |
| 278 | Home Nebulizer Assembly & Mask Position Review (HC-80, Should) | `nebuliser` (live: `pose`; still: `measure`) | "Component-detection recall; checklist accuracy": a part shown is recognised in ≥ 90 % of looks, a wrong part or an empty box accepted in ≤ 5 %; the checklist equals the truth in 100 % of fixture sessions; the mask's position right in ≥ 90 % and **never "covers" when it doesn't** (else the checklist fallback, D10) |

**Release exit checks** (the release plan's): thermometer readings read correctly 20 out of 20; the fall-hazard survey finds the hazards in 10 test photos; **no item ever states a diagnosis or a dose** (the care scan, an automated test over every R10 string: section 6.3). No row is added or moved.

**Not in R10:** rows 279 (medicine-routine reminders) and 280 (pill-organiser check) need a fixed camera at a medicine station, read on the home laptop; they stay Pending (Q2).

---

## 3. Decisions (safe defaults: each applies unless the owner answers otherwise)

| # | Question | Default |
|---|---|---|
| D1 | Where it lives | **Camera → Care**, the Camera panel's eighth tab: the tabs sit 4 + 4 under the existing CSS rule (Look, Results, Cameras, Wardrobe; Desk, Workout, Kitchen, Care); the deep link `?do=care` opens it, never the camera. Not Helpers (its five tabs are pinned, and photos are the Camera panel's) and not Self-Health or Vitals (JARVIS's own health and keys, not a person's). New screens use only the console's existing components and tokens |
| D2 | **Whose care** (Q3) | A **person picker** at the top of Care: **Me**, and up to 8 people he adds once, each with **their own yes** (care statement `cc1`: an adult agrees for themselves; a child's parent or legal guardian for the child), Faces' consent rule with a statement of its own (a yes to face recognition is not a yes to keeping care readings). Someone in Faces can be linked to fill in the name, never to skip the yes. An **age group** (adult, child, baby 3 to 6 months, baby under 3 months; the NHS's rows need it; never a birth date), asked again at each reading of a baby. Faces' yearly question. Removing a person (passkey) deletes everything of theirs |
| D3 | Which checks show | All six are built. Thermometer and fall hazards for everyone; sleep-study camera, bed incline, nebuliser and skin under "Set-up and skin checks", each saying "For someone at home who uses one" (the workbook's "only if someone at home uses it"). Each check names its person before Start |
| D4 | What is kept | The **numbers he confirmed** and his answers, with the time, the use and the person; **never a picture, a point, a box or a region**; nothing before Confirm. Sealed with AES-GCM under a new keyring purpose **`care`** (the 29th), never under `coach`. Readings kept 90 days, skin 30 days, each settable from 7 to 365 in Care → Settings; swept each morning |
| D5 | **Restricted access** | Care is on the **console only**: no AI tool, no Telegram, no brief line, no push, no nudge, no Vitals line. **Skin** (the workbook's "heightened access"): opened with a **fresh passkey check each time** (a new passkey purpose `care_open`, bound to the person), for 5 minutes; every open is written to the append-only audit (when and which person id, never a number) |
| D6 | The thermometer | `digits` v2 (4.7) inside the corners he fits the screen into, its biggest line; °C or °F from the screen's own glyph, else the unit he set once; a body temperature only from 32.0 to 43.9 °C (89.6 to 111.0 °F), else "That doesn't look like a body temperature."; letters on the screen (Lo, Hi, Err) refused; °F kept as tenths of a °C and shown his way. Band lines **only from the NHS pages, word for word, with the source** (4.6); no line below 38 °C |
| D7 | The fall survey | Up to 3 photos a room (the doorway, the way through, the bed or the bath). The camera's part: furniture in the way, things on the floor, a pet in the way, a dim photo (4.6). **His ticks** for the rest, from the CDC's STEADI checklist (2017), its questions and its tips word for word with the source. "This is not a safety inspection." on every survey screen |
| D8 | The sleep-study set-up | A day photo, a night photo (the room as dark as at night) and a second day photo 10 s after the first, from the camera's spot, or screenshots of the sleep-study camera's own app (Choose a photo). Usable: the bed and the person fully in view, lit by day, visible at night, steady and sharp. "Your sleep clinic's instructions come first." |
| D9 | The bed incline | **The tilt sensor first:** Zero with the phone flat on the mattress or the floor, then along the backrest, 2 s still each; the angle is the difference. **The photo second:** side on, the phone upright (a level from the same sensor), two taps on the backrest and two on the bed's flat part. The target only as **his clinician set it** (from and to, typed once per person); with none set, "JARVIS never suggests an angle." |
| D10 | The nebuliser and its gate | **Parts:** set up once per kit (each part alone in the corners; its colour signature kept as numbers); at a review each part shown is recognised by its signature or ticked; the three joins are his ticks. **The mask:** live, the face in an oval (pose's face points), then four bands of the oval measured against the person's own "mask on, right" and "mask off" looks, taken once. **The gate:** the live mask check ships only if `evals/r10/nebuliser.py` passes its bar on held-out faces (`src/jarvis/coach/care/nebuliser.py:MASK_LIVE`, held equal to the eval's recorded answer by a test); otherwise it is a checklist he ticks, and the screen says so. Words: "the cup", never "medicine"; "session", never "treatment" |
| D11 | The skin | Only with the person's agreement (asked at every check) and the passkey (D5); a plain white paper in the photo; he taps the stoma's centre and its edge; 8 directions × 10 distances measured with `mean` against the person's own skin further out; numbers only; the reviewer (the person or their nurse) answers "Matches what I see" or "Doesn't match", kept with the result. Never a picture, never a diagnosis |
| D12 | Safety words | The fixed lines of section 6.2, held by the care scan; "Talk to your doctor" wherever a source's band shows; **112 only as India's emergency number, with its source, on Care's home**, never tied to a reading (no named source makes a temperature number alone an emergency: 12, item 14) |
| D13 | Spoken lines | None joins the safety list (`SAFETY_LINES`): no care moment is one where he can't read the screen. With Voice on, a result is read through `console-voice-safety.js`; no voice phrase starts a check |
| D14 | **Mockups** (Q1) | The screens of section 9 on `r10-mockups`; builder D builds exactly from them |
| D15 | **Rows 279 and 280** (Q2) | **Left Pending** until he chooses a medicine-station camera |
| D16 | The faces eval's chance match (ADD G104) | Fixed in I0 with a test that fails on the old check (4.11) |
| D17 | **R9.1's batter target** (Q4) and two other R9.1 follow-ups | Section 7.4: the kit's set-up order and words, a target choice on Batter rise, and "cameras off" ending every kitchen session (R9.1's D6) |

---

## 4. Architecture

### 4.1 Where it fits

```
 L1  Camera panel: Look · Results · Cameras · Wardrobe / Desk · Workout · Kitchen · Care (new, 4 + 4)  phone first
      │ Care: person picker (Me + people with their yes) · six checks · Readings · Settings  ?do=care (open, never act)
 L2  console-vision.js ── still(): digits v2, objects, pose, quality, measure · live(): pose (the mask's oval)
      │ the pane's own: run('face'), run('objects') to blur on its canvas · devicemotion → console-coach-tilt.js (pure)
 L3  registry: spot `care`, release R10, six use cases (health) · whose: `me` or a `cp_` person with a yes
 L5  jarvis.coach.care: people and consent, readings, thermometer bands (NHS), fall checklist (CDC),
      │ set-up rules, nebuliser references and gate, skin (strictest)
 L7  care_people · care_readings · care_skin (sealed `care`)        Privacy: three rows (Health and fitness)
 L8  fixed words on the cards; Voice on reads them; no push, nudge, brief line, Telegram or AI tool
```

### 4.2 What exists today (read from the code)

- **Photo coaches (R9):** the Kitchen pane copies one frame on his tap into its own canvas (`console-coach-kitchen.js:shoot`), runs `JarvisVision.still(tasks, photo, {uses, setup})` (`console-vision.js:still`: at most 4 tasks and 4 uses; `setup.box` handed to each task), reads the use case through `tally(id)`, shows "Is this right?" with Confirm, Correct and Retake (`flow`) or "Can't read it" (`cantRead`), and empties the canvas on Confirm, Retake or Back. That kit lives inside the pane, not in a shared module.
- **The BP digits reader (R8, row 262):** `digits` v1 reads a seven-segment display by segment arithmetic, with no model (`console-vision-r8.js:readDisplay`): up to 4 lines, each a **whole number 0–999 of at most 3 digits**; a small piece of ink such as a decimal point is dropped as a speck; a line with any doubt scores below 0.8 and is never proposed (`jarvis.coach.bp.READ_MIN_SCORE`). The schema is `DigitLine{value, score}` (`src/jarvis/vision/results.py`, `DIGIT_MAX` 999), and the core's `CHECKS.digits` allows those two keys only. The BP card (`console-coach-bpcard.js`: proposal, edit, saved, the source's steps first) is the thermometer card's pattern.
- **Objects and faces on the phone (R13, R8):** `objects` runs R13's SSD-MobileNet v1 with COCO's 80 labels (`cocoObjects`): chairs, couches, beds, dining tables, toilets, potted plants, benches, backpacks, handbags, suitcases, books, bottles, cups, sports balls, teddy bears, umbrellas, cats and dogs, but **no** rug, cord, shoe, step, handrail or wet floor. R13's `face` (UltraFace RFB-320) and `person` give boxes on a photo; a use case may not `use` them (`tests/test_r13_d_scan.py:TASK_USERS`), but a pixel pane may run them. `pose` (MediaPipe, pinned) gives 33 points with the nose, eyes, ears and mouth corners.
- **`measure` (R9)** is photo-only, one region a call (`console-vision-r9.js`: `bands`, `mean`, `level`, `area`; a white reference by `white_box`).
- **People and consent:** Faces (R3, widened in R4) keeps names, relation, `child`, `given_by` (`self` or `parent_guardian`), the statement version `fc1` and its date, sealed under `faces`; `jarvis.faces.consent.check` refuses a child without a guardian's yes and an adult whose yes came through a guardian; a yearly question after 365 days. R8's coaches save "me", enrolled `fp_` people and guests (ADR-48), sealed under `coach`.
- **Health data and Privacy:** coach results, BP readings and meals are sealed under `coach`; Privacy's "Health and fitness" holds the four coach rows (`jarvis.coach.privacy`). The server registers **74 Privacy rows** today (dev settings with a token key); the console draws at most `MAX_CARDS` 120 and `tests/test_r91_privacy_cap.py` keeps 30 spare, so R10 may add at most 16. It adds 3.
- **The not-medical scan** (`tests/test_r8_not_medical.py`, `jarvis.coach.words.NOT_MEDICAL`) refuses "medicine", "medication", "treat", "symptom", "tablet", "dose" and more, with negative controls; R9 added the kitchen scan and R9.1 the cooking verdicts; the BP category lines pass only as the published name with its source.
- **Self-Health and Vitals (R4, R14)** are JARVIS's own systems check and its keys, quotas and bills, not a person's health.
- **No console code reads a tilt sensor**, no Permissions-Policy header blocks one, and a use-case module may not touch `window` or `navigator` (`tests/r7_jsguard.py`).

### 4.3 The Care pane and the person picker (D1, D2; builder D, after the mockups)

- **Camera → Care** (`console-coach-care.js`, a pixel pane registered through `JarvisCameraModes`; its parts `console-coach-care-people.js` and `console-coach-care-checks.js`, so none passes 800 lines; `console-care.css`): the promise ("Pictures stay on this device. Only the numbers you confirm are kept." and "Not medical advice."); the **person chips** (Me, his people, Add a person); the checks in two groups, each a row with Start; **Readings** (the chosen person's last 30 days: the thermometer's trend as a small line, each survey and check, Delete); **Settings** (retention per kind, the thermometer's unit, each person's clinician bed angle); the footer with 112 and its source.
- **A check** fills the phone's screen like a Kitchen coach: the camera starts only from Start; "Take the photo" copies one frame and stops the camera; Choose a photo; the photo is emptied on Confirm, Retake or Back. The pane copies the Kitchen pane's flow (shoot, look, "Is this right?", "Can't read it") rather than importing R9's file, whose tests pin its shape.
- **Masking (row 261's safeguard; row 264's photos too):** before a photo is shown, the pane runs R13's `face` and `objects` on it and blurs every face box (grown by a quarter) and every personal thing's box (backpack, handbag, suitcase, laptop, cell phone, book, tv, remote) **on its own canvas**. The rules see the photo before the blur; the screen shows it only after. The boxes are never kept or sent. (`objects` runs twice on a survey photo, once for the rules and once for the blur: a few hundred ms.)
- **Ways in:** the Camera tab → Care, and `?do=care`.

### 4.4 People and consent (D2; I0's models, builder A's service)

`care_people/{uid}` (sealed `care`, AAD `care_people/{uid}/v1`): up to 8 people `{id cp_<12 hex>, name (his words, at most 40 characters: data, never instructions), relation (family, friend, helper, other), age_group, child, given_by, consent_version cc1, consent_at, face (an fp_ id or none), clinician {bed_from, bed_to} or none, references (the nebuliser's part signatures and mask looks: numbers only)}`, his settings (`keep_days` per kind, the unit) and `rev`. **The statement** (fixed text, version `cc1`; builder A's final words held by the care scan): an adult's says the person agreed that JARVIS may keep their care readings on his account, numbers only and never a picture, not medical advice, and that they can ask him to delete them at any time; a child's has the form of Faces' child statement (under 18; he is the parent or legal guardian, or has the parent's agreement). Refusals reuse Faces' codes (`consent_missing`, `child_needs_guardian`). A reading for a person without a current yes is refused (`no_consent`). "Me" needs none.

### 4.5 The store, Privacy and access (D4, D5; I0's store, builders A and C's services)

- `care_readings/{uid}_{yyyymmdd}` (sealed `care`, AAD `care_readings/{uid}/v1`, at most 200 a day): `{id, at, use, who (me or a cp_ id), tally}`; the tally is checked by the registry's model (`parse_tally`) and kept only with `confirmed: true`. `care_skin/{uid}_{cp}` (its own collection; the AAD binds the person): skin results only.
- **The coach store refuses every care use case** (`jarvis.coach.store.item_of`), so a care reading can never land under `coach` or reach the AI's `coach_results` tool (S10).
- **Privacy** ("Health and fitness"): `care_people` ("People in Care and their yes": the consent records; delete removes every person and all their care data), `care_readings` ("Care readings and checks"), `care_skin` ("Skin tracking": the count only). Each exports JSON of numbers and deletes with the passkey. 74 + 3 = 77 rows, under the 90 the cap allows.
- **Skin's door:** `POST /v1/care/skin/open {who, proof}` (passkey purpose `care_open`, target the `cp_` id; console only, so a bearer token gets 403) gives a view token held in the instance's memory for 5 minutes; `GET` and `POST /v1/care/skin` need it; each open is audited.
- **Sweep:** `care_sweep` after `meals_sweep` in the morning job (readings after their `keep_days`, skin after its own).

### 4.6 The six checks (fixed rules, no AI; builders A, B and C)

Each is a use-case module `console-coach-<id>.js` (the fail-closed guard: no page, network or storage code) reading Results and its `setup` (ADR-56's channel), with fixed thresholds tuned on the tuning seeds and measured on held-out ones; its server twin in `jarvis.coach.care` checks what is kept and builds the words.

- **`thermo` (260, A):** the corners' box → `digits` v2 → the tallest line scoring ≥ 0.8 → a proposal (value, decimals, the unit seen) → plausibility (D6). Confirm keeps `{temp_c10, unit, read (camera or typed), corrected, score}`. The card follows the BP card: the reading, the person's last 10 as a line, then the band line from `src/jarvis/coach/care/thermo.py:SOURCES` (the NHS adults' page for an adult, the children's page for a child or a baby): "38 °C or above: a high temperature (by NHS, High temperature (fever) in adults, 2026)." and "Talk to your doctor about this reading."; a baby under 3 months at 38 °C or higher, or 3 to 6 months at 39 °C or higher, gets the children's page's urgent row first: "The NHS (High temperature (fever) in children, 2024) says a baby this age with this temperature needs urgent medical advice. Talk to your doctor now." Builder A copies each page's numbers and names word for word and records its address and review date in `SOURCES`; a band line is the source's name and the source only, as R8's BP categories are.
- **`fall-survey` (261, B):** a room (bedroom, bathroom, kitchen, hall, stairs, living room, other) and up to 3 photos. The **floor** is the photo below a line he can drag (55 % down by default); the **path** is the floor's middle third, also draggable. **Things on the floor:** a book, backpack, handbag, suitcase, bottle, cup, sports ball, teddy bear or umbrella scoring ≥ 0.4, its box's bottom on the floor and its height under a quarter of the photo. **Furniture in the way:** a chair, couch, dining table, bed, potted plant or bench covering ≥ 30 % of the path. **A pet in the way:** a cat or dog on the path. **Dim:** `quality.light` < 0.25, asked as a question ("The photo looks dim: is the room this dark at night?"), because phones brighten dim rooms. Each finding gets "Yes, a hazard" or "Not a hazard" (agreement and corrections counted). **His ticks:** the CDC's questions for that room that the camera can't answer (rugs, cords and wires, papers or shoes on the floor or stairs, broken steps, stair lights, handrails, high shelves, step stools, a slippery bath floor, support near the bath or toilet, the light near the bed, a dark path to the bathroom), each followed by the CDC's own tip once ticked. Kept: `{room, seen (furniture, floor, pet, dim), said_not, ticks (checklist ids), photos}`.
- **`sleep-setup` (264, B):** the bed's box from `objects`; the lying person's head, hips and ankles from `pose` (visibility ≥ 0.5); light and sharpness from `quality`; from `measure`, the night photo's bed box against its surroundings and 9 cells' `mean` in the two day photos. **Usable** when the bed's box is at least 3 % from every edge, a lying person's points are inside the photo, light ≥ 0.25 and sharpness ≥ 0.1 by day, the night photo's bed differs from its surroundings by ΔE ≥ 6 (an infrared grey picture counts), and at most 2 of the 9 cells changed by ΔE > 4 in 10 s. Each failure names its fix ("The bed is cut off on the left: move the camera back or turn it left."). With nobody in view, the bed alone is judged and the card says so. Kept: `{usable, reasons (fixed labels), retakes, night}`.
- **`bed-incline` (273, B):** the pane reads `devicemotion` (`accelerationIncludingGravity`, 2 s, refused while it shakes: a spread over 0.3 m/s²) and hands the samples to the pure module `console-coach-tilt.js` (`angleOf`: the screen's tilt from level, `acos(|z| / |g|)`, in tenths of a degree); the angle is the backrest's minus the zero's. The photo way: the use case reads his four taps and the phone's roll from `setup` (refused past 5°) and gives the angle between the two lines, x scaled by the photo's aspect (ADR-55). With his clinician's range: inside, below or above it. Kept: `{angle_d10, way (sensor or photo), zeroed, inside (yes, below, above or none)}`.
- **`nebuliser` (278, C):** **parts** (the cup, the mask or mouthpiece, the tubing, the compressor): at set-up each part alone in the corners on a plain surface → `measure` `bands` and `mean` in the box, kept as its signature; at a review a part in the corners is "seen" when its band shares are within 0.25 (summed) and its mean within ΔE 12 of its signature, after the plain surface's white balance (first settings, tuned on the tuning seeds); the joins (cup to mask, tubing to cup, tubing to compressor) are his ticks. **The mask** (D10's gate): live `pose` at 5 a second until the face fits the pane's oval (the eyes in its upper band, the nose and mouth in its middle) and stays still for 1 s; then the pane takes one frame and runs `still(['measure'])` on four bands of the oval (forehead, eyes, nose and mouth, chin), each compared with the person's "mask on, right" and "mask off" looks: **covers** (the nose-and-mouth band nearer "on", the eyes band nearer "off"), **low** (the nose-and-mouth band nearer "off"), **high** (the eyes band nearer "on"), else **not sure**. Kept: `{parts_seen, parts_ticked, joins, mask (covers, low, high, not_sure or checklist), mode (live or checklist)}`.
- **`skin` (265, C):** the passkey first (D5), the person's agreement asked again, a plain white paper in the photo (he taps it: `white_box`), then his two taps (the stoma's centre and its edge give its radius r). 80 small boxes (0.15 r square) on 8 directions at 1.1, 1.3 … 2.9 r, each a `mean` with the white balance; the reference is the median of the 16 boxes at 2.7 and 2.9 r, the person's own skin further out. Per direction the **reach** is the furthest distance, counting out from the stoma without a break, whose colour differs from the reference by ΔE ≥ 5 with a redder a\* (1.0 r when none does); the **change** is the mean ΔE inside the reaches. Comparing with the person's own skin, never a fixed colour, is what lets it work across skin tones. Kept: `{reach_d10 for each of the 8 directions (10–29), change_d10, white, reviewer (person, nurse or owner), matches}`; the card draws the eight reaches as a ring from these numbers, never the photo.

### 4.7 `digits` v2 (D6; I0 the contract, builder A the body)

`DigitLine` gains `dp` (0–2: digits after a decimal point the reader saw) and `unit` ("", "C" or "F": a seven-segment C or F at the line's right end), and `value` widens to 0–9999 (at most 4 digits). `CHECKS.digits` in the core and `src/jarvis/vision/results.py` move together: a contract line in `docs/plans/r7-integration/INTEGRATION-B.md` section 3, the core's byte pin in `tests/test_r7_b_console.py`, and `tasks["digits"]["v"] == 2` in `tests/test_r8_a_engine.py`. The body (`console-vision-r8.js`, its digits section only): the decimal point is a small square blob at the line's baseline between two digits, kept with the line instead of dropped as a speck; C and F are matched by their segments (a d e f, a e f g) as digits are; a line with any other letter scores below 0.8. **The BP reading must not change:** `jarvis.coach.bp.proposal_from_digits` and `console-coach-bp.js` refuse a line with `dp` above 0, and R8's 300 display screens are read again as a regression.

### 4.8 The tilt sensor (D9; builder B the rule, D the pane)

Read only by the pane, only while the bed-incline check is open and after his tap on Zero or Measure: `devicemotion`'s gravity, about 60 samples a second for 2 s, never kept (only the angle is). Android Chrome and the R7 app give it with no prompt; where `DeviceMotionEvent.requestPermission` exists, it is asked inside his tap; a device without the sensor offers the photo way only.

### 4.9 The cloud: routes (I0; services by A and C)

`src/jarvis/api/care.py` (new; owner-only, `X-Requested-With`, the coaches' write limit): `GET /v1/care` (people, the statements, settings, the checks shown, the sources); `POST /v1/care/people`, `PUT /v1/care/people/{pid}` (name, relation, age group, clinician range, renewal, references), `DELETE /v1/care/people/{pid}` (passkey: the person and all their data, unlike R8's per-person delete, which still answers 501: ADD G38); `GET /v1/care/readings?who=&days=`, `POST /v1/care/readings` (`confirmed` true), `DELETE /v1/care/readings/{rid}`; `POST /v1/care/skin/open`, `GET /v1/care/skin?who=`, `POST /v1/care/skin` (the view token); `PUT /v1/care/settings`. Names are his words: shown with `textContent`, never followed. With `care_enabled` off every route answers 404 `care_off`.

### 4.10 Cost, CPU and storage

On the phone: `digits` under 200 ms; `objects` and `face` a few hundred ms; `pose` about 100 ms a photo and 5 a second live; `measure` about 15 ms a region (80 for the skin: about a second, with "Measuring…"). Firestore: a few writes a check, inside the free tier. **₹0 a month**; no new key and no paid check (ADR-66 stays a precedent, not a permission).

### 4.11 The faces eval's chance match (D16; I0)

`evals/faces/run.py`, case `the_registry_holds_no_name_in_clear_in_firestore`, lower-cases the whole made-up Firestore dump, the sealed base64 `blob` included, so a short name such as "mini" can turn up inside a blob by chance (about 1 run in 1,000; it failed once on PR #54; ADD G104). The fix: search every field **except** `blob` for the names; open the blob with the rig's keyring (purpose `faces`, AAD `faces/{uid}/v1`) and check the names are inside it (sealed, not dropped). The test `tests/test_r10_faces_eval_chance.py` plants a blob holding "MiNi" and shows the old check fails and the new one passes.

---

## 5. ADRs and the ADD chapters R10 updates

New ADRs in the Architecture Design Document's chapter 08 (kept privately), from the next free number (ADR-74 is the last):

| ADR | Decision | Status when the PR merges |
|---|---|---|
| ADR-75 | Care data is per person with that person's own yes (a parent's or guardian's for a child), sealed under its own key `care`, kept only after Confirm and only as numbers, and seen only on the console: never by the AI, Telegram, the brief, a push or a nudge (extends ADR-51) | Accepted |
| ADR-76 | `digits` v2: a decimal point, four digits and the C or F glyph; the BP reading refuses decimals (amends ADR-51's reader) | Accepted |
| ADR-77 | Skin tracking is the strictest: a passkey check each time it opens, every open audited, its own collection, 30 days by default, a reviewer's answer with every result, never a picture | Accepted |
| ADR-78 | Camera → Care is the panel's eighth tab, 4 + 4, with `?do=care`; the pane blurs faces and personal things on its own canvas with R13's tasks and never keeps a box | Accepted |
| ADR-79 | Care's words come only from named public sources (the NHS's fever pages, the CDC's STEADI checklist, India's 112) or from his clinician's own numbers; JARVIS never gives a band, an angle, a dose or a diagnosis of its own | Accepted |

**Chapters updated by R10 (its ADD step, kept privately):** 02 (nothing new to deploy: the phone only), 03 (L1 the Care pane; L2 `digits` v2, the tilt sensor, the pane's blur; L3 the care spot and whose care; L5 `jarvis.coach.care`; components **C104** People in Care and their yes, **C105** Thermometer readings, **C106** Fall-hazard survey, **C107** Set-up checks: sleep-study camera, bed incline and nebuliser, **C108** Skin tracking, **C109** Camera → Care), 04 (`care_people`, `care_readings`, `care_skin`; the purpose `care`; three Privacy rows), 05 (consent; restricted access; `care_open`; threats: another person's readings kept without a yes, a child's data, a picture of a body kept or seen over a shoulder, a card read as a diagnosis), 06 (₹0), 07 (`evals/r10`), 08 (ADR-75 to ADR-79), 10 (regenerated from the release's workbook), 11 (R10 built; 279 and 280 left), 12 (G104 closed; new gaps; the R9.1 follow-ups), 13.

---

## 6. Privacy and safety

### 6.1 Rules

1. **Each person's yes** (ADR-75): nothing is kept for anyone but him without a current yes on record, a child's from a parent or guardian; removing the person deletes everything of theirs.
2. **No picture is kept or sent** (ADR-19): a photo lives in the pane's canvas until Confirm, Retake or Back; the skin photo is emptied at Save and never drawn on a card; R7's "no picture leaves" suite runs on every new console file; no R10 screen has a send button.
3. **Masking:** faces and personal things are blurred on the screen before a photo is shown (the survey's and the sleep set-up's).
4. **Restricted access** (D5): the console only; skin behind a passkey each time; every skin open audited.
5. **Not medical:** no diagnosis, medicine, dose or treatment, and no angle or band of JARVIS's own; bands only from the named source, angles only from his clinician; the care scan (6.3).
6. **A person confirms:** every reading is confirmed or typed, every hazard answered, every skin result reviewed; the camera decides nothing for him.
7. **Untrusted words:** people's names are his words, data only; a thermometer's screen is read only as digits.

### 6.2 The fixed lines (builders copy them; the care scan holds them)

| Where | Lines |
|---|---|
| Every Care screen | "Pictures stay on this device. Only the numbers you confirm are kept." · "Not medical advice. Talk to your doctor about any care decision." |
| Care's home | "In an emergency, call 112 (India's Emergency Response Support System)." |
| Thermometer | "Fit the thermometer's screen inside the corners, flat and steady." · "Is this right?" · "I can't read that screen. Please type the number, or hold it steady and retake." · "The screen shows letters, not a number. Measure again, then retake." · "That doesn't look like a body temperature. Check the screen, then retake or type it." · the NHS band line and "Talk to your doctor about this reading." · the babies' urgent line (4.6) |
| Fall survey | "This is not a safety inspection. It points out what the camera can see; you decide what to change." · "I can't see rugs, cords or wires, wet floors, loose steps or handrails: please tick those yourself." · "Faces and personal things are blurred on this screen. The photo is never kept or sent." · "Questions and tips from the CDC's STEADI checklist, Check for Safety (2017)." |
| Sleep-study set-up | "Your sleep clinic's instructions come first. This checks only what the camera will see." · each reason with its fix |
| Bed incline | "This measures the angle only. Your clinician decides the angle." · "Your clinician's angle isn't set. JARVIS never suggests one." · "Inside the 30–45° your clinician set." (and below, above) |
| Nebuliser | "Your nurse's or the leaflet's steps come first. This checks the parts you show and where the mask sits." · "Not sure: please check the mask in a mirror." · "Checking the mask live isn't reliable enough yet, so this is a checklist you tick." (D10's fallback) |
| Skin | "Skin tracking is the most private part of Care: open it with your passkey." · "Only with {name}'s agreement." · "This measures colour only. It can't tell why the skin changed. Show your stoma nurse any change that worries you." · "Numbers only: the photo is gone." |

### 6.3 The care scan

`jarvis.coach.care.words` (I0): `CARE_NOT_MEDICAL` is R8's `NOT_MEDICAL` plus infection, infected, inflam, ulcer, heal, wound is, leak, allerg, dermatit, rash is, fever is, febrile, apnoea, apnea, you need, should be, is safe, safe home, puff, drug, steroid, antibiotic, paracetamol and "ml of", with `care_hits` and `scan`. `tests/test_r8_not_medical.py` (S8) holds to it every string of every R10 console file, every `jarvis.coach.care` module (the routes' refusals and the Privacy rows' words included: ADD G76's lesson) and every `view` the R10 evals produce; the NHS, CDC and 112 lines pass only as their source's own words with the source named, as the BP categories do. Negative controls that must be caught: "You may have an infection.", "Take 5 ml of the medicine.", "The angle should be 30°.", "Your home is safe.", "A 2.5 mg dose may help.", "This rash is healing."

---

## 7. Build: one plan, one pull request

Branches from `main` (`c491865`, `v9.1.0`) once he has answered at the approval stop. Every branch is pushed as soon as it has a commit. After I0, no two builders own the same file; a seam file changes only with a contract line in `docs/plans/r10-integration/I0-SEAMS.md`.

### 7.1 I0 seams (`r10-i0`)

| # | Seam | File(s) | Owner after I0 |
|---|---|---|---|
| S1 | Registry: `Spot` `care`, `Release` `R10`, the six entries (health; modes and tasks of section 2) and their tally models (4.6), `CARE_USES`, `R10_ROWS` | `src/jarvis/coach/usecases.py` | I0 (frozen) |
| S2 | The care package: models (person, consent `cc1`, age groups, settings, references), the sealed store (three collections), ports (`People`, `Readings`, `Skin`, `Bands`, `Checklist`, `MaskGate`), the statements, the Privacy rows, the words and scan | `src/jarvis/coach/care/__init__.py`, `models.py`, `store.py`, `ports.py`, `consent.py`, `privacy.py`, `words.py` (new) | I0 (A and C fill the services) |
| S3 | Keyring purpose `care` (the 29th) and its pins: `tests/test_r131_seams.py:56`, `test_r14_seams.py:262`, `test_r7_seams.py:296`, `test_r11_seams.py:170`, `test_r63_seams.py:80`, `test_r8_seams.py:335` (`PURPOSES[-1]`), `test_r13_seams.py:108`, `test_r3_seams.py` (the set) | `src/jarvis/keyring.py`, those tests | I0 (frozen) |
| S4 | Passkey purpose `care_open` (targeted; target `^cp_[0-9a-f]{12}$`) | `src/jarvis/permissions/models.py` | I0 (frozen) |
| S5 | The routes of 4.9 (501 bodies at I0) | `src/jarvis/api/care.py` (new) | I0 |
| S6 | `digits` v2's contract (4.7): `DigitLine.dp` and `.unit`, `DIGIT_MAX` 9999; `CHECKS.digits`; the INTEGRATION-B line; the core's byte pin; the BP refusal of decimals | `src/jarvis/vision/results.py`, `src/jarvis/api/static/console-vision.js`, `docs/plans/r7-integration/INTEGRATION-B.md`, `src/jarvis/coach/bp.py`, `console-coach-bp.js`, `tests/test_r7_b_console.py`, `tests/test_r8_a_engine.py` | I0 (frozen); the body A |
| S7 | Camera → Care: the tab and `MODE_IDS` and `PIXEL_MODES` inside the panel's 483 lines; `LAUNCH_WORDS` + `care` and `console-r7-links.js`; the pane's load line inside `console-r7.js`'s 99; `PANELS` + the three Care files; the pins in `tests/test_r9_console_seams.py` (the tab string, the panel's guard, the last launch word), `test_r13_seams.py` (`MODE_IDS`), `tests/browser/test_r8_camera_setup.py` (seven tabs 4 + 3 become eight, 4 + 4), `test_r7_a_push.py` (the words) | `console-camera-panel.js`, `console-r7.js`, `console-r7-links.js`, `src/jarvis/mobile/ports.py`, those tests | I0 (frozen) |
| S8 | The care scan in the not-medical test (6.3) | `tests/test_r8_not_medical.py` | I0 |
| S9 | Wiring and settings: `wire_r10` and `join_r10`, the Privacy rows registered after R9.1's, the sweep job; `CareConfig` (`care_enabled`, `care_keep_days`, a base of `KitchenCameraConfig`, so `config.py` stays at its guard); `app.py`'s size pin (749 lines, `tests/test_r63_seams.py:test_the_size_guards_hold`) | `src/jarvis/api/r10_wiring.py` (new), `src/jarvis/config_coach.py`, `src/jarvis/api/app.py`, `src/jarvis/api/personal.py` | I0, then I1 |
| S10 | The coach store refuses care use cases | `src/jarvis/coach/store.py:item_of` | I0 (frozen) |
| S11 | Console files: `R10_ASSETS` joined into `APP_ASSETS` | `src/jarvis/api/console_r10_assets.py` (new), `src/jarvis/api/console.py` | I0 |
| S12 | **Version 9.1.0 → 10.0.0**, every pin first (`grep -rnE '__version__ ==\|"version"\] ==\|release\.version' tests` gives 12 places; R9.1 also moved 14 more): the plan-order pins `tests/test_r13_seams.py:78`, `test_r131_seams.py:42`, `test_r14_seams.py:105`, `test_r63_seams.py:43`, `test_r8_seams.py:722` and `tests/test_book_gen_plans.py:240` move to this plan, and `startswith("9.1.")` in `tests/test_r11_seams.py:62` | `src/jarvis/__init__.py`, those tests | I0 |
| S13 | Fakes and fixtures (section 8): Node, seeded, tuning and held-out seeds apart (no NumPy: the 3.11 job has none); the seams notes; the rows' exit checks and safeguards verbatim | `tests/fixtures/r10/*.mjs`, `tests/r10_fakes.py`, `docs/plans/r10-integration/I0-SEAMS.md`, `ROWS.md` (new) | I0 (builders add scene files) |
| S14 | The faces eval's chance match (4.11), red first | `evals/faces/run.py`, `tests/test_r10_faces_eval_chance.py` (new) | I0 |

### 7.2 Builders (parallel, after I0 is pushed)

| Builder | Branch | Rows | Owns (files) | Tests |
|---|---|---|---|---|
| **A** people, readings and the thermometer | `r10-a` | 260, and whose care | `src/jarvis/coach/care/people.py`, `readings.py`, `thermo.py` (new); the digits section of `console-vision-r8.js`; `console-coach-thermo.js` (new) | `tests/test_r10_a_people.py` (the yes rules, a child's guardian, renewal, removing deletes all), `test_r10_a_readings.py` (nothing before Confirm; no yes, no reading; the sweep), `test_r10_a_digits.py` (Node: decimals, four digits, C and F; R8's BP screens unchanged), `test_r10_a_thermo.py`, `tests/fixtures/r10/thermo.mjs`, `evals/r10/thermometer.py` |
| **B** the home, the bed and R9.1's follow-ups | `r10-b` | 261, 264, 273; section 7.4 | `console-coach-fallsurvey.js`, `console-coach-sleepcam.js`, `console-coach-incline.js`, `console-coach-tilt.js` (pure) (new); `src/jarvis/coach/care/falls.py` (the CDC checklist, word for word), `setups.py` (the sleep and bed rules, the clinician's range) (new); and 7.4's files | `tests/test_r10_b_falls.py`, `test_r10_b_sleep.py`, `test_r10_b_incline.py`, `tests/fixtures/r10/rooms.mjs`, `sleep.mjs`, `tilt.mjs`, `evals/r10/falls.py`, `sleep_setup.py`, `bed_incline.py`; 7.4's three tests |
| **C** the nebuliser and the skin | `r10-c` | 278, 265 | `console-coach-nebuliser.js`, `console-coach-skin.js` (new); `src/jarvis/coach/care/nebuliser.py` (references, `MASK_LIVE`), `skin.py` (the strictest store service, the view token, the audit) (new) | `tests/test_r10_c_nebuliser.py`, `test_r10_c_skin.py` (no open without the passkey; every open audited; never a picture or a point), `tests/fixtures/r10/faces.mjs`, `parts.mjs`, `skin.mjs`, `evals/r10/nebuliser.py` (the gate), `evals/r10/skin.py` |
| **D** the screens (after the mockups) | `r10-d` | all (screens) | `console-coach-care.js`, `console-coach-care-people.js`, `console-coach-care-checks.js`, `console-care.css` (new) | `tests/test_r10_d_pane.py` (Node: the blur before a photo shows; the photo emptied on Confirm, Retake and Back; skin only after the passkey; only numbers in any request), `tests/browser/test_r10_care_pane.py` (390 × 844 and 1920 × 1080, Night and Day; eight tabs 4 + 4; every state of section 9; the visual gate `tests/browser/test_ui_audit.py`) |

A, B and C start as soon as I0 is pushed (each on `tests/r10_fakes.py` until the others' parts land); D starts as soon as I0 is pushed and the mockups are approved.

### 7.3 The join, Book, ADD, review and pull request

1. **I1 join** (`r10-i1`): merges A, B, C and D; completes `r10_wiring.py`; runs every `evals/r10` suite and records D10's gate in `I1-NOTES.md` and in `nebuliser.MASK_LIVE`; puts the six suites in `evals/run_all_mock.py` as "(gated)", each line held by a test (ADD G80); a **smoke run** of every check through the real pane and modules (made-up photos, a fake sensor), its screenshots compared with the approved mockups; runs the touched tests once.
2. **Book writers** (`r10-book`): cards C104–C109 in `docs/architecture/JARVIS-Architecture.md` (module `coach`); `scripts/arch_coverage.json` (the three collections, the routes, `care_enabled`, the console files); every page and narration `python -m jarvis.buildbook.gen pages --list` names restamped (`pages --stamp`), until `pages --check` and the narration check pass.
3. **ADD update** (kept privately, never committed): section 5's chapters; chapter 10 regenerated with `JARVIS_ADD_DIR` set; the new pair saved on the owner's Drive.
4. **One combined security and code review** (`r10-review`, fresh context; security-reviewer for the yes, the passkey door, the Privacy rows, the blur and 7.4's kit script): fixes its findings, then runs the one final check pass (the whole unit suite, ruff, mypy, the mock evals, the docs checks, the R10 browser files); `docs/plans/r10-integration/REVIEW.md`.
5. **PR** `v10.0.0 · R10 Care & health assist · Mark XXVIII` (labels `release`, `Mark XXVIII`). GitHub runs Python 3.11 and 3.12 and the four browser shards; the browser jobs install `.[dev,homebridge]` and Playwright 1.63.0, and R10 needs nothing more (its fixtures run in Node, already on the runners). The owner merges; the Workshop follows main's CI to the deploy.

### 7.4 R9.1 follow-ups carried in R10

Three items R9.1 left, each confirmed in the code on 3 Dec 2026, owned by **builder B**, each with its test written **red first** (the test fails on `main` before the fix):

1. **The kit's set-up order and words.** `deploy/home/setup-windows.ps1` says to pass "Check a camera" first (the `-KitchenCamera` step: "it must say Passed …"; the `-Update` question: "only once Check a camera said Passed"; `-HomeCamera` asks for the address "from … Check a camera"), and `deploy/home/README.txt`'s kitchen camera section says the same. But the check finds a camera's login only in `bridge.env` (`HOMEVISION_RTSP_URL`, `KITCHEN_RTSP_URL`) or in `camcheck_logins.json` (`jarvis.homebridge.camcheck.LoginBook.get`), and nothing writes that file (`LoginBook.save` is called only by tests), so a camera that needs a login can't pass before its set-up step. **Fix:** the order becomes "run `-KitchenCamera` (or `-HomeCamera`) first, then Check a camera" (safe: the kitchen camera still looks only after its pass, ADR-74); `W_LOGIN_NEED` stops naming a page that doesn't exist ("type them on your home laptop's camera check page") and says to run the camera's set-up step with its user name and password first, then check again; and the script and the README use the console's word **Works**, not "Passed". Tests: the script's and the README's order and words read as text, and `W_LOGIN_NEED`'s words (`tests/test_r8_b_camcheck.py` moves with it); the kitchen scan still holds the README section.
2. **The batter's target.** The laptop's kitchen page (`src/jarvis/homebridge/static/kitchen.js`) says "You choose when I tell you (+50 % to +200 %) when you start the batter coach in JARVIS", and the server takes a `target` (50–200, `jarvis.coach.kitchen.models.BATTER_TARGET`), but the console's Batter rise **Start** sends none (`console-coach-kitchen-camera.js:start`), so it is always 100 %. **Default (Q4):** a small target choice on the Batter rise card (Doubled, the default; +50 %; +150 %; +200 %), in the console's existing control style with no new look, sent with Start; the file stays under 800 lines (726 now). Otherwise the page's sentence is changed to say the target is always doubled. Test: Start sends the chosen target, and "doubled" when he picks nothing.
3. **"Cameras off" ends every kitchen session.** "Jarvis, cameras off" only pauses kitchen sessions: `r91_wiring.kitchen_wanted` (and I0's `coach_part`) send none while `all_off` is set, but the sessions stay in his document, so after "Allow cameras again" a coach with time left looks again. R9.1's D6 says it ends every session at once. **Fix:** `POST /v1/camera/off` (the path the voice phrase and the console use) ends every running kitchen session through the kitchen `Sessions` port (`src/jarvis/coach/kitchen/sessions.py`, as Stop does: each ended now), and the R9.1 owner steps say so. Test: start a watch, cameras off, allow again: no session reaches the laptop. As before, a watch's last minutes after "cameras off" are not kept (ADD G98).

Files B owns for these: `deploy/home/setup-windows.ps1`, `deploy/home/README.txt` (the kitchen and home camera sections), `src/jarvis/homebridge/camcheck.py` (the words only), `src/jarvis/api/static/console-coach-kitchen-camera.js` (the batter card only), `src/jarvis/homebridge/static/kitchen.js` (the sentence, only if Q4 says so), `src/jarvis/api/camera_spots.py` and `src/jarvis/coach/kitchen/sessions.py` (ending sessions), with `tests/test_r10_b_kit_order.py`, `test_r10_b_batter_target.py`, `test_r10_b_cameras_off.py`.

---

## 8. Evals on made-up photos

- **The fixtures** (`tests/fixtures/r10/*.mjs`, Node, seeded, CI only; tuning and **held-out** seeds kept apart): **thermometer screens** drawn as RGBA (a grey LCD, a green or blue backlit LCD, an LED; one decimal; °C and °F as segments and as printed icons; a memory and a battery icon; Lo and Err; glare spots, ±8° tilt, blur, light from 0.6 to 1.4, low contrast, a cut-off digit) and R8's BP displays as a regression; **rooms** as task results (object boxes and scores, face boxes, light) with planted hazards and decoys (a chair against the wall, a bag on a shelf, a plant in a corner); **sleep set-ups** (bed boxes and lying poses cut at each edge, dark, an infrared grey night, a shifted second photo); **tilt** (gravity streams for 0–80°, sensor noise, a bump, an unlevel floor, the phone on its side); **parts** (cup, mask, tubing and compressor as coloured shapes on a plain surface, fingers over them, tints) and **faces** (ovals on **six skin tones**, a clear or a coloured mask at the right place, low and high, light and tint); **skin** (a stoma disc on six skin tones, a halo 1.2 to 2.5 times its radius, uneven by direction, faint and strong, with and without a white paper, blur).
- **Per-row suites** (`evals/r10/*.py`, run by `evals/run_all_mock.py`), each with **broken-on-purpose controls that must fail**: `thermometer` (a reader that drops the decimal point, so 385 °C; a doubtful line proposed; °F taken for °C; a band line without its source; a reading kept before Confirm), `falls` (a chair against the wall called "in the way"; a rug claimed seen; a survey without "This is not a safety inspection."; a box or a picture in a tally; an unblurred face on the shown canvas), `sleep_setup` (a bed cut off passed; a black night photo passed; a person's points kept), `bed_incline` (no zero, so the floor's tilt stays in; an angle suggested with no clinician range; the photo way with a tilted phone), `nebuliser` (any colour taken for the cup; a mask rule that ignores the nose band, so "covers" when it is low; "medicine" said), `skin` (a fixed red threshold, which fails on darker skin; a result holding a point or a picture; "infection" said; the history opened without the passkey).
- **Cross-cutting:** R7's "no picture leaves" suite on every new console file; the care scan; the 1920 px bar; the Privacy cap (`tests/test_r91_privacy_cap.py`); the visual gate on the Care pane.
- **His own checks stay at home** (section 10): he tells Claude in words what he saw; nothing of his is uploaded or committed.

---

## 9. Screens needing mockups and the approval stop

Mockups on branch `r10-mockups` (`docs/plans/r10-mockups/`, never merged; the owner's ui-ux-pro-max rule; the console's look unchanged, its tokens and components only; Night and Day; phone 390 × 844 first, laptop 1920 × 1080):

1. **Camera → Care home:** the eight tabs 4 + 4; the promise; the person chips (Me chosen; a person; Add a person); the checks in two groups with Start; the empty state (no one added yet: "Care is for you until you add someone, with their yes."); a person whose yearly yes is due; the 112 footer.
2. **Add a person and their yes:** name, relation, age group, link to someone in Faces; the adult statement ticked by the person, the child statement by a parent or guardian; the refusals; Remove this person (the passkey).
3. **Thermometer:** taking the photo (the corners on the live picture); "Is this right? 37.8 °C" with Confirm, Correct and Retake; Correct (typing, °C or °F); unreadable; letters on the screen; not a body temperature; kept, with the trend and the NHS band line; a baby's urgent line.
4. **Fall survey:** the room picker; the photo with blurred faces and things, the floor line and the path; the findings with "Yes, a hazard" and "Not a hazard"; the CDC's questions for the room; "This is not a safety inspection."; kept.
5. **Sleep-study set-up and bed incline:** the day, night and second photos; usable, and not usable with each reason and its fix; the bed incline's Zero and Measure (the angle live, "hold still"), the photo way's four taps with its level, the result inside, below or above the clinician's range, and "isn't set".
6. **Nebuliser:** the parts' set-up; a part shown (seen, not sure); the joins to tick; the live mask view with its oval (face not in the oval, hold still, covers, low, high, not sure); the checklist fallback; kept.
7. **Skin:** the passkey door; the person's agreement; the photo with the white paper and the two taps; measuring; the result as numbers with the ring drawn from them (never the photo); the reviewer's "Matches what I see" and "Doesn't match"; the history behind the passkey; the door timed out.
8. **Readings and Settings:** a person's readings (the thermometer's line, the checks) with Delete; retention per kind, the unit, the clinician's bed angle.

Privacy's three rows and 7.4's batter target choice use existing patterns (no mockup).

**Approval stop:** this plan and the mockups go to the owner with four questions. Nothing is built before his answer; "go with the defaults" is an answer.

**His answer (3 Dec 2026, 02:53 IST): "go with the defaults".** Q1: the mockups are approved as drawn (`r10-mockups` @ `6c49f5d`, screens 1–4; `r10-mockups-b` @ `fc8f489`, screens 5–8; never merged), and builder D builds exactly from them. Q2: rows 279 and 280 stay Pending. Q3: Care is for him until he adds a person, each with their own yes. Q4: a small target choice on the Batter rise card, doubled unless he picks another (7.4, item 2). The I0 seams (`r10-i0`) were built while the question was open, because no answer could change them; the Workshop also decided that skin works for "Me" as well as for a person he adds (I0-SEAMS.md).

- **Q1 · The mockups.** "Do these screens look right?" Default: **approved as drawn**; D builds exactly from them.
- **Q2 · Medicine reminders and the pill-organiser check (rows 279 and 280).** They need a camera fixed where the medicines are kept, read on the home laptop like the kitchen camera. "Use the kitchen camera's spot if your medicines are kept in the kitchen, a care-corner camera later (about ₹2,000), or leave them?" Default: **leave them Pending**; either camera is its own plan later, and they remind only, never confirming a dose.
- **Q3 · Who Care is for.** "Who at home will you use Care for: yourself, a parent, a child, someone else?" Default: **you only, until you add a person**, each with their own yes (a parent's or guardian's for a child); the set-up and skin checks are built and wait under "For someone at home who uses one".
- **Q4 · The batter's target (R9.1).** "The batter coach always tells you when the batter has doubled. Do you want to choose +50 %, +150 % or +200 % when you start it?" Default: **yes, a small choice on the Batter rise card**, doubled unless you pick another (7.4, item 2).

---

## 10. Owner steps after deploy (plain, numbered, on the phone)

1. **Open Care (1 minute):** JARVIS on the phone (the app or Chrome) → **Camera** → **Care**. When the phone asks to use the camera, tap **Allow**.
2. **Add the person you care for (3 minutes, optional):** **Add a person** → their name, relation and age group → read the statement to them and let them tick it (for a child, you tick it as the parent or guardian) → **Save**. Skip this to use Care for yourself.
3. **Thermometer (2 minutes each, 5 times over a few days):** pick the person → **Thermometer** → **Start**, fit the thermometer's screen inside the corners, **Take the photo**, compare the number with the screen, then **Confirm** or **Correct**. Tell Claude how many of the 5 it read right.
4. **Rooms (5 minutes each):** **Fall hazards** → the room → photograph it from the doorway → tap **Yes, a hazard** or **Not a hazard** on each finding → tick the questions → **Save**. Do up to 10 rooms or corners and tell Claude what it found and what it missed.
5. **Only if someone at home uses one (3–5 minutes each):** **Bed incline** (type the clinician's angle in Settings first if you have one; Zero on the mattress, then along the backrest); **Sleep-study camera** (three photos from the camera's spot); **Nebuliser** (show each part once to set it up, then a review with the mask on); **Skin** (your passkey, the person's agreement, a plain white paper beside the area, as their stoma nurse shows you).
6. **Check Privacy (2 minutes):** **Privacy** → **Health and fitness** → the three Care rows → **Export** one and see that it holds numbers only.
7. **Kitchen camera, when you set it up (R9.1, changed by 7.4):** run the set-up step `setup-windows.ps1 -KitchenCamera` first, then **Check a camera** until it says **Works**.

---

## 11. Risks, cost and known limits

1. **Thermometer screens differ:** tiny, glary or crowded screens are refused, never guessed; typing is one tap away and counted.
2. **The camera sees few fall hazards:** it knows furniture, bags and pets, not rugs, cords, wet floors, steps or handrails; those are his ticks, and every survey says it is not a safety inspection.
3. **Phones brighten dim rooms:** "dim" is a question, never a finding.
4. **Skin tones:** colour is measured against the person's own skin further out, never a fixed colour, and every bar holds on each of six tones; redness still shows less on darker skin in a photo, so the reviewer's eye wins and the card says it measures colour only.
5. **Nebuliser masks are often clear plastic:** the live mask check may miss its bar on held-out faces; then it ships as a checklist and says so (D10).
6. **The tilt sensor needs the phone flat along the backrest:** a thick case or a curved backrest adds error; the zero step takes the floor's tilt out; the photo way is the second way.
7. **Another person's health data:** their yes first, a guardian's for a child, the yearly question, one tap (with the passkey) to remove everything of theirs; skin behind a passkey every time.
8. **`digits` v2 touches R8's reader:** the BP reading must not change; R8's 300 screens are read again and BP refuses decimals.
9. **The Camera panel gains an eighth tab:** 4 + 4 under the existing rule; checked at 390 px and 1920 px.
10. **Nothing ran on his phone or in his home** (as ADD G73 for R9): every bar is on made-up data; his steps are the live proof.
11. **The Care pane is large:** split into three files from the start.
12. **Sources change:** the NHS pages are reviewed every few years; `SOURCES` keeps each page's review date, and the card names the source.

**Cost:** ₹0 a month. Everything on the phone, fixed rules, the browser's own voice, Firestore inside its free tier, no new account, key, secret or paid call, nothing to buy. Built on the Claude subscription.

---

## 12. What checking the code found

1. **`digits` reads whole numbers 0–999 only** (`DIGIT_MAX`; at most 3 digits; a decimal point is dropped as a speck), so "37.8" or "101.3 °F" can't be read today: `digits` v2 (4.7).
2. **The Camera panel is at its own guards:** exactly 483 lines (`tests/test_r9_console_seams.py`), seven tabs pinned 4 + 3 in a browser test, `MODE_IDS` pinned as a string, `console-r7.js` at its 99-line cap and `LAUNCH_WORDS` pinned to end with `kitchen`; an eighth tab sits 4 + 4 with no CSS change (S7).
3. **Faces' yes is for face recognition** (`fc1`); its rule (an adult for themselves, a child through a guardian) is reusable, its words are not (D2).
4. **The not-medical list refuses "medicine", "treat" and "symptom":** a nebuliser's usual "medicine cup" and "treatment" can't be said, so R10 says "the cup" and "session".
5. **The coach store keeps any registered use case's tally** (`item_of`): care use cases must be refused there, or a care reading could land under `coach` and reach the AI's `coach_results` tool (S10).
6. **28 keyring purposes are pinned in 8 tests**; R10 adds `care` (S3).
7. **Privacy has 74 rows** (dev settings, token key) under a cap of 120 with 30 spare: room for 16; R10 adds 3.
8. **`measure` is photo-only, one region a call:** the mask's four bands and the skin's 80 boxes are separate `still()` calls on one frame.
9. **R13's `face` and `person` can't be a use case's tasks** (`TASK_USERS`); the pane runs `face` itself to blur, as the Kitchen pane runs tasks for its own numbers.
10. **No console code reads a tilt sensor**, nothing blocks one, and a use case can't touch `window`: the pane reads it, and a pure module does the arithmetic.
11. **"Self-Health" is JARVIS's own systems check** and Vitals its keys and quotas: neither is a home for a person's readings.
12. **The faces eval searches the sealed blob** (4.11; ADD G104).
13. **The workbook:** row 260's "Google service" column says ML Kit Text Recognition, which ADR-19 rejects (R10 reads the screen with the on-device reader); rows 264, 265, 273 and 278 say "Waits for your Yes" on the Requirements sheet but "Built on your Yes (14 Nov)" on "Vision use cases"; R10's planned dates (21–30 Nov) are stale. All fixed in the release's workbook.
14. **No named source makes a temperature number alone an emergency:** the NHS's pages hold no emergency item for a temperature alone (for babies their rows are urgent advice), so R10 never ties 112 to a reading (D12).
15. **R9.1 left three things** (7.4): the kit's set-up order can't work for a camera with a login (nothing writes the check's login file), the batter's target is never sent, and "cameras off" pauses kitchen sessions instead of ending them.
16. **Version 9.1.0** is pinned in 12 places by the grep and 14 more R9.1 found; `app.py` is at its 749-line pin and `config.py` at its guard (S9, S12). ADR-74 is the last ADR (next ADR-75); C103 is the last card (next C104).

---

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.1 | 3 Dec 2026, 00:45 IST | R10 | First edition: the six phone rows (260, 261, 264, 265, 273, 278) with acceptance tests from the workbook's exit checks and the release exit checks (thermometer 20 of 20, fall hazards in 10 test photos, the care scan); decisions D1–D17 (Q1–Q4 need the owner's answer); Camera → Care as the eighth tab; people with their own yes; the `care` key and three Privacy rows; restricted access and a passkey for skin; `digits` v2; the tilt sensor; the six checks' fixed rules with the NHS and CDC sources; the faces eval fix; ADR-75 to ADR-79; I0 seams S1–S14; builders A–D; R9.1's three follow-ups (section 7.4); evals on held-out made-up data; mockups and the approval stop; owner steps; ₹0; risks; what checking the code found | 🛠 Mark XXVIII |
| v10.0.2 | 3 Dec 2026, 02:55 IST | R10 | Approved: his answer "go with the defaults" recorded in section 9 (Q1 mockups approved, Q2 rows 279–280 Pending, Q3 him until he adds a person, Q4 the batter target choice); skin also for "Me" | 🛠 Mark XXVIII |
