Version v8.0.0 · 30 Nov 2026, 12:10 IST · Release R8 · Status: Current · Owner: 🛠 Mark XXVI

# R8 builder K — the BP reading card (branch `r8-k`, from `r8-i1` @ 9451fcd4)

The gap from `I1-NOTES.md` ("Known limits"): the server answers the reading flow (`POST /v1/coach/bp/readings` → `{kept: {id, corrected}, view: {steps, category, trend, note}}`) and D's `console-coach-bp.js` has the rule (`proposal`, `shown`, `steps`, `CANT_READ`, `SEVERE_STEPS`), but no screen draws the card. This adds it to Camera → Desk (row 262).

## Where

| File | What |
|---|---|
| `static/console-coach-bpcard.js` (new) | The card: its states and its DOM. Never names the camera or the engine (`tests/test_r13_seams.py`: not a pixel pane) and never fetches: the Desk pane hands it `read`, `save`, `history`, `cancel`, `busy`, `session`. Pure helpers exported for the unit tests: `fromLines`, `checkTyped`, `bodyOf`, `savedOf`, `seriesOf`. |
| `static/console-coach-desk.js` | Mounts the card after "On the home camera"; `readMonitor()` (the tap starts the camera, frames go to `JarvisVision.run('digits', …)` until two reads in a row agree, at most 8 s, then the camera stops); `saveReading` (POST), the 30-day history (`GET /v1/coach/results?days=30&who=me`, use `bp-reading`). A session and a reading never share the camera. |
| `static/console-coach.css` | The card's places (console tokens only). |
| `api/console_r8_assets.py`, `tests/test_r51_console_assets_linked.py`, `tests/r7_fakes_b.py` | The new file allow-listed, loaded by the Desk pane, a known non-use-case coach module. |

## The card's states

idle → (Read my monitor) reading → **confirm** (three numbers large, "Is this right?": Confirm / Correct / Retake) or **refused** (`CANT_READ`: Type the numbers / Retake); Correct and Type open **edit** (numbers only, the server's ranges: top 60–260, bottom 30–160, pulse 30–220, the top the larger); Confirm → saving → **saved** (the category line with its source, the trend line, a 30-day chart of his readings with a table view, the note). Above 180/120 the AHA's steps (`SEVERE_STEPS`, word for word) come **first** and prominent, on the proposal and on the saved card. Nothing is sent before Confirm; never a diagnosis or a dose (the not-medical scan reads the new file).

## Tests (first)

- Unit, `tests/test_r8_k_bp_card.py` (Node): the lines → card states; the reply → the saved state (from the server's own `reading_view`); typed numbers' checks; the body `BpConfirm` accepts; the 30-day series; the file's guard.
- Browser, `tests/browser/test_r8_k_bp_card_ui.py`: Chromium's fake camera with drawn monitor screens (128/82/72, 186/104/80, and the default picture, which can't be read): confirm, correct, retake, refused → typed, severe; one test that nothing is posted before Confirm; the visual gate and the screenshots (1920 × 1080, 390 × 844, Night and Day, every state) in `screens/k/`.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v8.0.0 | 30 Nov 2026, 12:10 IST | R8 | First edition: the card's place, states and tests | 🛠 Mark XXVI |
