Version v9.0.1 · 1 Dec 2026 · Release R9 · Status: Current · Owner: 🛠 Mark XXVII

# R9 builder C — the `measure` task and the measure coaches

Branch `r9-c` (from `r9-i0` @ `c27bddc`). Plan `docs/plans/r9-kitchen.md` v9.0.1 sections 2.1, 4.2, 4.6, 7.2 (row C); seams `I0-SEAMS.md` S3 (mine) and S11; the rows' own checks `ROWS.md`. No frozen seam was changed, so there is no contract line.

## What I built, per row

| Row | Use case | File | What it does | Acceptance test, and where it is proved |
|---|---|---|---|---|
| — | task `measure` | `console-vision-r9.js` | Plain arithmetic on one photo, numbers only, exactly one shape of `MeasureData`: `bands` (shares of the 13 fixed CIE Lab bands), `mean` (the region's Lab), `level` (a liquid line in the box and how `sure`), `area` (the leaves' share of a board). A white reference (`setup.white` Lab, or `setup.white_box`) corrects the light. Pixels come only from the kit's `sized()`; nothing is sent, kept or stored | `tests/test_r9_c_measure.py` (bands, mean, white reference, level, tilt, blur, range, area, determinism, the engine's `CHECKS.measure` and the server's `MeasureData`, the body's no-network/no-camera rules, one run through the REAL port core) |
| 250 | `fill` | `console-coach-fill.js` | The calibrated container's line as ml ("about", give or take 7 %); a photo too dark (light < 0.2), blurred (sharp < 0.08) or whose line `measure` is not sure of (faint, blurred, or tilted past 15°: `sure` is 0.5 at 15°) says "I can't read the level." and is never guessed; the drink since his last reading as glasses of 250 ml for R8's water count | Volume within 10 % of the size, unreadable photos refused: `test_r9_c_coaches.py` (fill tests); `evals/r9/measures.py` `fill` (volume MAE **3.0 ml** over 90 readable photos of three containers; **18/18** dark, blurred or tilted photos refused; 1/90 readable refused) and `calibration` |
| 252 | `ripeness` | `console-coach-ripe.js` | Per fruit (banana, mango, tomato, papaya, guava), a weight per colour band from unripe to ripe; the dark-spot share (dark and brown bands); five steps shown (unripe, turning, ripe, very ripe, past ripe), the registry's three stages kept; "eat soon" when very ripe; "Colour only: taste may differ." and "If in doubt, throw it out." on every card; "about" with no white reference | Stage F1 ≥ 0.9, spots within 5 points, "eat soon": `test_r9_c_coaches.py`; eval `ripeness` (F1 **1.0** for each stage on 90 patches including turning colours and warm or cool light; worst spot error **1.0** point) |
| 256 | `trim` | `console-coach-trim.js` | Leaf area after over before on the same board (any leaf colour: green or red amaranth); his two weights shown beside the camera's figure and kept (`before_g`, `after_g`) | Kept share within 5 points, weights side by side and kept: `test_r9_c_coaches.py`; eval `trim` (worst **1.0** point) |
| 258 | `browning` | `console-coach-browning.js` | ΔE (CIE76) of the cut side from the first photo, a score 0–100 (4 per unit of ΔE) shown 0–10 as in the mockup, the minutes since the first photo; the first colour can be handed back after a reload (`setup.first`, `setup.at`) | ΔE within ±2, the score rises, the same pair gives the same score, minutes kept: `test_r9_c_coaches.py`; eval `browning` (worst **0.24** with light changes and a white reference; repeatability checked) |
| 255 | `gasket` | `console-coach-gasket.js` (PURE) | The guided paper test: `SIDES`, `RESULTS`, `WORDS`, `result(sides)` (the tally's fields, `technician` when two or more sides are loose or fall; null when a side is missing or all are skipped), `verdicts(result)` (pass, fail or null per side), `trend(results)` (each side's results oldest first, and the sides whose last two tested results got worse). No tear detection is claimed | `test_r9_c_coaches.py` (seal tests, frozen answers, the pure guard); eval `seal` (all 81 tests, the trend, the words) |

Cross-cutting, proved in both test files and the eval: every tally fits its `jarvis.coach.usecases` model (eval `tallies`: 233 kept); every view holds only the fixed widget kinds; every string and view passes the kitchen's not-medical scan (eval `not_medical`: 1,224 lines); the four coaches pass the use-case guard and the seal the pure guard; no file passes 800 lines (the largest, the measure body, is 289).

**Counts.** `tests/test_r9_c_measure.py` + `tests/test_r9_c_coaches.py`: **79 passed**. `evals/r9/measures.py`: **8 cases pass**, and each of its **6 negative controls fails its case** (`guesses_blurred` → fill, `spots_ignored` → ripeness, `no_white_correction` → browning, `technician_never` → seal, `pixel_in_tally` → tallies, `medical_view` → not_medical). Registered in `evals/run_all_mock.py` as "r9 measures (gated)". `ruff check`, `ruff format --check` and `mypy` (the eval) clean.

## Decisions I took

1. **The setup contract of `measure`** (my file's header is the full text): `mode`, `box`; `white` or `white_box` (bands, mean, area); `container: {empty, full}` (level: the line is looked for only from just above the empty line to 8 % above the full line, so the container's own top and bottom edges are never taken for the liquid); `target: 'green'` and `board` (area). The I0 stub's `setup.bands` (custom band ranges) is **not** built: the bands are a fixed list, as plan 4.2 says. `measureOf(img, setup, box)` is exported beside S3's four exports, for the tests.
2. **The level's `sure`** is the smallest of three: the contrast across the line (ΔE 4 → 0, 14 → 1), the line's tilt from nine narrow columns (10° → 1, 20° → 0, so 0.5 at 15°), and how many rows the line takes to change (2 → 1, 6 → 0: blur). The coach's stop rule is `sure < 0.5` (ADR-64: the rule lives in the coach, where the eval's control switches it off).
3. **The photo-quality stop rules** are the camera panel's own (`light < 0.2` "too dark", `sharp < 0.08` "blurred"), in each coach.
4. **Ripeness**: five steps on the card (the mockup's scale), three stages kept (the registry's frozen `STAGE`): unripe and turning keep `unripe`, very ripe and past ripe keep `very_ripe`. "If in doubt, throw it out." is on every ripeness card (plan 6.7).
5. **Trim** counts every pixel far (ΔE > 22) from the board's colour, so red amaranth counts as leaves; the board's colour is the median of the region's edge (or `setup.board`).
6. **Browning** keeps its first colour in the use case's state for the session; `reset('browning')` starts a new fruit. A session is at most a day (the tally's span).
7. **The drink for the water count** is the fall since his last reading (`setup.last.ml`), as glasses of 250 ml (R8's log counts glasses); a fuller bottle adds nothing.
8. **No safety line** in these coaches, so nothing to mark for G58 / row 400.

## Known limits (honest)

- Everything is proved on **synthetic** photos; the owner's own bottle, fruit, greens and cut fruit are the live check.
- Fill level: the liquid must show against its container (a coloured drink, or water in glass with a visible line). Clear water in clear plastic is often too faint and is refused; a steel or opaque bottle can't be read. The ml is linear between the empty and full lines (a tapered bottle reads its line's height, not its volume). An empty or brim-full container has no line and is refused ("type the amount"); a thin layer at the very bottom of a tilted photo may be refused too (1 of 90 in the eval), never guessed.
- Ripeness is colour only: some mango varieties stay green when ripe; the colour weights are the module's own, from synthetic skins. The white reference is taken to be neutral (a cream plate tints the colours).
- **No bruise, mould or cut detection**: only dark spots. The mockup's "Visible defects: bruises, mould, cuts — none seen" rows can't be backed and must not be shown (E).
- Trim: leaf shadows on the board can count as leaves; both photos must be from the same spot.
- Row 255's "visible tear recall" and "technician agreement" can't be measured (no permissive tear model): the guided test stands, as ROWS.md records for the review.

## What the join (I1) and E must wire

1. **I0's two stub tests in `tests/test_r9_console_seams.py` now fail by design** (I did not run or edit them; they are I0's):
   - `test_the_measure_body_is_not_installed_until_builder_c`: `runMeasure` with no mode now says "No measure was named.", and `pure_problems` cannot hold a task body (reading pixels is computed member access). Replace with the rules `tests/test_r9_c_measure.py::test_the_body_exports_its_contract_and_reads_no_camera_and_sends_nothing` checks (the body stays in `ENGINE` of `tests/test_r13_seams.py`).
   - `test_each_r9_use_case_registers_its_registry_id_and_tasks_and_is_not_built`: `fill`, `ripeness`, `trim` and `browning` are built (their registration is checked in `tests/test_r9_c_coaches.py`).
2. **`evals/run_all_mock.py`**: my one line ("r9 measures (gated)") sits after R8.1's; A, B and D add theirs at the same spot.
3. **For E's measure part** (`console-coach-kitchen-measure.js`):
   - Fill set-up: `JarvisVision.run('measure', photo, {setup: {mode: 'level', box}})` on the full photo gives `full` (it must be `sure` ≥ 0.5); the empty photo usually has no line (`sure` 0): use `empty` 0 (the box's bottom) unless it is sure. Then `PUT /v1/kitchen/containers/{slot}`.
   - Readings: `still(['measure', 'quality'], photo, {uses: ['fill'], setup: {mode: 'level', box, container, last?}})`; ripeness `still(['measure'], …, {setup: {mode: 'bands', fruit, box, white_box?}})`; trim `{mode: 'area', box, step, before_g?, after_g?}`; browning `{mode: 'mean', box, white_box?, first?, at?}`.
   - The pane fills what only it knows: fill's `logged` (after the water log's Undo window opens), `corrected` with his typed `ml` and `level`; trim's weights if typed after the photos; the seal's `started_at`, `ended_at`, `asked`. A refused fill reading's tally carries `refused: true` and no amount: keep it only if the mockup's "Nothing was kept from this photo" allows (E's call).
   - `reset(id)` before a new container, fruit, bunch or cut.
   - The seal: `import('./console-coach-gasket.js')` gives `SIDES`, `RESULTS`, `WORDS`, `result`, `verdicts`, `trend` (the I0 stub's `NOT_BUILT` export is gone).
   - Mockup words I could not back: the ripeness "bruises, mould, cuts" rows (drop them); "60 % left · 300 ml gone · filled 09:10" and "your usual 61 %" come from the pane's own history, not the coach.
4. **The water count**: one `CoachWaterLog.add_glass` per glass the fill coach offers, with Undo (the route is I1's).
