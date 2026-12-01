Version v9.0.2 · 1 Dec 2026 · Release R9 · Status: Current · Owner: 🛠 Mark XXVII

# R9 builder E — Camera → Kitchen, Helpers → Kitchen, the Camera tabs 4 + 3, and row 400

Branch `r9-e` (from `r9-i0` @ `bf5d076`). Plan `docs/plans/r9-kitchen.md` v9.0.2 sections 1, 4.8, 4.10, 6, 7.2; seams `I0-SEAMS.md` S11 and S16 (both contract lines were written by I0; E made the changes they allow); the approved mockups on `r9-mockups` @ `c2684ef` (D2). The flows follow builders A–D's notes (`BUILDER-A.md` @ `7168b8e`, `BUILDER-B.md` @ `6d50481`, `BUILDER-C.md` @ `fb0f6bc`, `BUILDER-D.md` @ `894138a`): their real modules were not merged here; the browser tests drive the pane with stand-ins that answer in the same shapes.

## What was built

| Piece | Files | What it does |
|---|---|---|
| Row 400 (G58) | `console-coach-workout.js` (+2 lines net: 785) | The Workout pane's `speak()` is now `sayLine(String(text), { voice: S.voice })` from S16's `console-voice-safety.js`: with Voice off the handstand's three safety lines are still said; a count or a tip is not. No split was needed (gap G60: 785 of 800) |
| The Camera tabs | `console-camera.css` (one rule, S11's contract line) | Seven tabs in four columns: Look, Results, Cameras, Wardrobe / Desk, Workout, Kitchen |
| Camera → Kitchen | `console-coach-kitchen.js` (551 lines: the picker, the frame and the kit), `console-coach-kitchen-meal.js` (564: Log a meal, Plate check, Scan a label, Fridge or pantry photo, Basket mix, What's in this jar?), `console-coach-kitchen-measure.js` (475: Fill level, Ripeness, Trim yield, Browning, Door seal check), `console-kitchen.css` (160); every function under 50 lines | The picker of the eleven coaches in the mockup's three groups; a coach fills the phone (`#p-camera.r8-full`); the camera from the Start tap only (`JarvisCamera.start`), one frame copied into the pane's own canvas and the camera stopped; "Choose a photo" and "Type it instead"; `JarvisVision.still(tasks, photo, {uses: [id], setup})` and `tally(id)`; "Is this right?" (Confirm, Correct, Retake); "Can't read this one" (the coach's own words, numbered fixes, Retake / Type it instead / Choose a photo, "Nothing was kept from this photo."); the paid check; each coach's own card; the photo emptied on Confirm, Retake or Back |
| The paid check (D4) | `console-coach-kitchen.js` (`paid`, `askCard`, `sendOnce`) | `GET /v1/kitchen/ask?kind=` first: the button shows the **computed** price (`rupees`, e.g. "about ₹0.03"), never the mockup's ₹2; a 409 shows the server's own words and offers nothing; 404/501 offer nothing; No-AI on offers nothing. Tap → the amber confirm card (the photo leaves once, it is not kept, "About ₹0.03, counted in Vitals like any reply", the server's words). Only "Send once" redraws the photo as a JPEG of at most 1,024 px and 1 MB and posts it with the one-use token (`POST /v1/kitchen/ask?kind=&token=`, `image/jpeg`); Cancel or a refused card fetches a fresh card. The names come back as suggestions he picks ("Suggested by Claude · check it"); `asked` rides on the dish's Confirm |
| Helpers → Kitchen | `console-helpers-kitchen.js` (new sections only, +175 / −6 lines) | **Meals today** (each meal, its time, slot, portion, "about" values; "Today so far" with R11's honest USDA label and "No targets: this shows what you ate, not what you should."; Log a meal opens Camera → Kitchen and never the camera; Type a meal keeps a meal he types; Remove); **Plate balance** (his newest plate check today as the same sliders, the guide's share marked and said, the ICMR-NIN source; Save keeps his correction); the pantry's **Running low** and **Use soon · best before …** chips with the rule in words ("2 days away or less", B), "Take a pantry photo", and one item's level and best-before date (`PUT /v1/kitchen/stock`); the cuisines' note. A section whose route is off (`kitchen_off`, 501) is left out, so R11's tab reads as before |

## How each screen matches its mockup (D2)

| Mockup state | Built | Differences, and why |
|---|---|---|
| 1·1 picker, 1·2 scrolled | the promise, the first-time note or "Today: n meals, about … kcal" + Open in Helpers, three groups of rows with Start, "Live · spoken" on the jar | The first-time note says "Indian regional cuisines, the ones you pick in Helpers, Kitchen first" (D2's note; the mockup named two regions). The seal's line says "a paper test at each side" (plan 4.6), not "cracks, gaps, mould" |
| 1·3 taking the photo | Back + name, the camera-on chip room (`.r9-live`), the promise, the live view in the corners with "Live view · on this phone only", the hint, Take the photo, Choose a photo, Type it instead | — |
| 1·4 Is this right? | the photo small with "Looked at on this phone…", the five from his own meals (A's checklist), Portion (Half · Usual · Large · Double), Confirm · Correct · Retake, the USDA label | The pre-Confirm nutrition tiles are not shown: A works the values out on the server (`MealService`), so they show on the Kept card after Confirm. "You logged it 14 times" is A's `text`/`sub` if it gives one |
| 1·5 ask Claude | the amber card, the computed price on the chip and the button | the price is computed; "Pictures sent from this phone today" is not on the card (see the join, 1) |
| 1·6 can't read | the amber card with the coach's words, the three fixes, the ways on, the paid question offered under it (dish) | — |
| L laptop | the same pane in the Camera panel; "this device" on the laptop, "this phone" on a phone | — |
| 2·1–2·3 meals and plate | as built above | Edit became Remove: no route changes a kept meal. Shares come from A's bars `{n, group, guide}`; the Helpers plate shows the guide only when the server gives it (the join, 2) |
| 3·1–3·4 pantry | the proposals as ticks (B's `proposals`: Seen / Read / Barcode / Receipt), "Add n to the pantry", the markers in Helpers | "Use soon" is 2 days (B, D7), not the mockup's 3. Amounts like "about a quarter of 1 kg" are not read from a photo (B): the level comes from his tap or cooking |
| 4·1 fill set-up | three steps, the two photos side by side, Holds (ml) and Its name, Save this bottle, Start again, Your bottles with Read it | the empty photo reads as the bottom when no line is sure (C) |
| 4·2 fill reading | About n ml of size, the meter, Left / Gone / Seen tiles, "Or type the amount (ml): yours wins", Save / Retake | "Earlier today" and the water count are not shown (no history route here; the water route is I1's, C note 4) |
| 4·3 ripeness | the fruit (Banana · Mango · Tomato · Papaya · Guava), an optional white tap, C's five steps on the scale, dark spots, "Colour only: taste may differ. If in doubt, throw it out." | **No "bruises, mould, cuts" rows** (C: only dark spots are measured); the card says they are not judged |
| 4·4 trim | before and after, Kept n %, Kept / Trimmed tiles, the two optional weights and "By weight: kept n %" | "Your usual" and "your last trims" are not shown (no history read here) |
| 4·5 browning | the score 0–10 on the eleven-step scale (C shows 0–10), Score / Since cut / Seen, the checks since it was cut | — |
| 4·6 can't find the bottle | the amber card, its fixes, Retake / Set it up again | — |

Every screen uses only the console's classes and tokens (`.hp-*`, `.vt-card`, `.vt-chip`, `.tiles`, `.seg`, `.vopt`, `.vrange`, `.mbar`, `.btn.sact`, `.r8-*`); `console-kitchen.css` holds no colour, font family or shadow (I0's seam test); the mockup's two inset shadows became a border and an outline of the same token.

## Tests (run once each)

| File | What it proves | Result |
|---|---|---|
| `tests/browser/test_r9_kitchen_pane.py` | row 400 red first (Voice off: "Come down now." said once, no count, no tip; Voice on unchanged); the seven tabs in two rows of 4 and 3 with WARDROBE fitting, at 390 × 844 and 1920 × 1080; the picker starts nothing; Log a meal: no POST, PUT or DELETE before Confirm, then the meal (`confirmed: true`), the fingerprint (`PUT /v1/kitchen/dishes`, never the photo), and the dish tally from A's `picks` re-run; the paid check: the computed ₹0.03 on the button, nothing sent before the confirm card's "Send once", one `image/jpeg` POST with the token, Claude's names as suggestions; a 409 card offers nothing; can't-read states for the label and the dish (Retake then works); label (one field fixed, both columns apart), pantry (only the ticked items, the best-before day, the receipt's line in setup), basket (a group change re-runs D's coach with `edits`), plate (a slider re-runs A's coach, Save with `saved`); the five measure coaches (fill set-up and reading with his typed amount, ripeness, trim's `step`, browning's state, the seal with the technician line); the jar says D's `say` line once and keeps nothing; Helpers → Kitchen's sections and Log a meal opening the pane without the camera; the visual gate (`ui_checks.DOM_CHECKS_JS`) on 18 screens × 2 sizes × 2 themes; never a picture in any request but the paid check's | **85 passed** (with `tests/browser/test_console.py`, touched: 104 passed) |
| `tests/test_r9_e_pane.py` | row 400's static check; the files served, loaded, ASCII, under 800 lines; the Camera tab rule; no network, storage or HTML strings, and only the allowed paths; the one `chat.raw(` send; the cuisine words ("Indian regional cuisines", no Indian state or territory named in the pane); the kitchen not-medical scan on every string; the honest labels and the plate's source; the computed price; the parts' pure helpers in Node (`rebalance`, `dishTally`, `labelBody`, `keyOf`, `sharesOf`, `slotOf`, `howOf`) | 39 passed |
| `tests/browser/test_r81_workout_pane.py`, `tests/browser/test_r11_d_kitchen.py` | the two panes E touched, unchanged in behaviour | all pass (34 with the row 400 and Log a meal tests, run after the lazy-load fix of decision 8) |
| the unit files that read E's files: `tests/test_r9_console_seams.py`, `test_r8_not_medical.py`, `test_r51_console_assets_linked.py`, `test_r13_seams.py`, `test_r81_review_safety.py`, `test_r8_console_seams.py` (not edited) | the seams, the kitchen scan of every R9 coach file, the loaders, the pixel-pane rule, the Workout pane's pins | 1,073 passed with E's own |

Screenshots of every new screen, both sizes and both themes, are in `/home/claude/notes/r9/screens-e/` (not in the repo); each was looked at.

## Decisions taken

1. **Nothing is kept before Confirm** is a rule of the pane: every write sits in a Confirm, Save or Add handler; the photo lives in one canvas of the pane's own and is emptied on Confirm, Retake or Back; the use cases' states (numbers only) are reset when a coach ends.
2. **A look "found something"** when it gives a tally (not a refused one), a list, bars or a number; otherwise the card is "Can't read this one" with the coach's own words (A's dish and plate give their tally only after Confirm or Save).
3. **Confirm, Save and edits go back through `still()` on the same photo** (`fresh: false`), as A and D ask: the dish's `picks`, `taps`, `asked`; the plate's `edits` and `saved`; the basket's `edits`. Trim and browning keep their first number in the use case's state between photos (C).
4. **The pane fills only what it knows** (the coordinator's note 1): `ticked`, `fields_corrected`, `kept`, the fill's typed `ml` and `corrected`, the trim's weights, the seal's `asked`, a missing `started_at`/`ended_at`. `logged` stays false (no water route yet).
5. **The paid check's photo** goes through the console's own byte transport (`JarvisChat.raw`), redrawn on the pane's canvas (no camera data), once per one-use card.
6. **Label keys are built** (`keyOf(row)`: the row id and its unit), so no string holds "…_mg" for the kitchen scan to read as a dose (B's note 5).
7. **The fridge pre-ticks the sure proposals** but never a receipt's line (B's note 6; D12); he still taps Add.
8. **The pane asks nothing until its tab is shown** (it mounts when the console starts): a hidden Kitchen pane made a request on every page load, which the shared browser harness rightly counted as a console error where `/v1/kitchen` is off. Helpers → Kitchen asks `/v1/kitchen/meals` first and nothing more when it is off.
9. **`tests/browser/test_console.py`** (the shared harness) gains one "by design" line, as R8, R8.1, R13.1 and R18 E added theirs: a 404 or 501 under `/v1/kitchen/` is not a console error (before I1 the routes answer `kitchen_off`; a section is then left out).
10. **R11's cuisine placeholder**, which named two particular regional cuisines, became the generic example "North Indian, Gujarati, Bengali" (the public-repo rule: nothing that points at the owner in code). It is the one change to an R11 section's words.

## Known limits

- The pane is proved with stand-in use cases in the shapes A–D documented; their real modules meet the pane first at the join.
- The guide's shares in Helpers → Kitchen appear only when `GET /v1/kitchen/meals` carries `reference` (no route serves `PlateTable` today; the Kitchen pane's plate card gets the guide from A's bars).
- A plate check is kept as a coach result (`PlateTally`), not on the meal's own `plate` field.
- "Earlier today", "your usual", the water count and the fill's history are not shown (no history read or water route in R9's seams).
- The paid check's photo is not counted in "Pictures sent from this device today" (the join, 1).

## What the join (I1) must wire

1. **The picture door's counter:** `console-r7-send.js` (R7's frozen door) has no kitchen method. Add `kitchen(blob, {kind, token})` (its `postPicture` and `bump`) and switch `sendOnce` in `console-coach-kitchen.js` to `M.parts.send.kitchen`, so the paid check's photo is counted (then the confirm card can show `send.line()` as the mockup does).
2. **The plate guide for Helpers:** answer `reference` (`PlateTable.reference()`: `{shares, source, url}`) on `GET /v1/kitchen/meals` (a contract line on S7), or export A's `GUIDE`.
3. **The meal's `plate`:** if the owner wants it on the meal, post the plate check's shares with the meal (A's note) — the pane keeps it as `PlateTally` today.
4. **The water count:** a route over `CoachWaterLog.add_glass` with Undo (C's note 4); the fill card then sets `logged` and shows Undo.
5. **"Jarvis, log my meal"** in the voice router: it opens Camera → Kitchen (`JarvisDeck.open('camera')` and `parts.panel.choose('kitchen')`, as Helpers' Log a meal does), never a photo.
6. **I0's stub tests** that the builders' modules break are A–D's (their notes list them); E changed no seam file.
7. **A smoke run with the real modules** (the stand-ins in E's browser test register first and win): one Log a meal, one label and one fill reading through A's, B's and C's real modules after the merge.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.0.2 | 1 Dec 2026 | R9 | First edition: row 400 wired red first; the Camera tabs 4 + 3; Camera → Kitchen's picker, photo, "Is this right?", "Can't read it", the paid check with the computed price and the eleven coaches; Helpers → Kitchen's meals, plate and pantry markers; the tests, decisions, limits and what the join must wire | 🛠 Mark XXVII |
