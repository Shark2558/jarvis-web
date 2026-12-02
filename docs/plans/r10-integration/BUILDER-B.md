Version v10.0.1 · 3 Dec 2026, 03:30 IST · Release R10 · Status: Current · Owner: 🛠 Mark XXVIII

# R10 builder B: the home, the bed and R9.1's follow-ups (notes for I1 and builder D)

Branch `r10-b` from `r10-i0` @ `9065acdc`; the plan `docs/plans/r10-care.md` v10.0.1 (7.2 row B, 7.4), the seams `I0-SEAMS.md`. Every behaviour was tested red first (against I0's stubs, or against `main`'s behaviour for 7.4).

## What B built

| Row / item | Files | Tests |
|---|---|---|
| 261 fall survey | `console-coach-fallsurvey.js`; `coach/care/falls.py` (the CDC's STEADI questions and tips word for word, `Quote`s by id; `FallChecklist`, the `Checklist` port; `refusal`) | `tests/test_r10_b_falls.py`, `tests/fixtures/r10/rooms.mjs`, `evals/r10/falls.py` |
| 264 sleep-study set-up | `console-coach-sleepcam.js`; `coach/care/setups.py` (`SLEEP_FIX`, `sleep_lines`, `sleep_refusal`) | `tests/test_r10_b_sleep.py`, `tests/fixtures/r10/sleep.mjs`, `evals/r10/sleep_setup.py` |
| 273 bed incline | `console-coach-tilt.js` (pure: the sensor way), `console-coach-incline.js` (the photo way); `setups.py` (`inside_of`, `incline_lines`, `incline_refusal`) | `tests/test_r10_b_incline.py`, `tests/fixtures/r10/tilt.mjs`, `evals/r10/bed_incline.py` |
| 7.4 item 1 | `deploy/home/setup-windows.ps1`, `README.txt` (kitchen section), `homebridge/camcheck.py` (`W_LOGIN_NEED` only) | `tests/test_r10_b_kit_order.py` |
| 7.4 item 2 (Q4: "go with the defaults", 02:53 IST) | `console-coach-kitchen-camera.js` (the batter row: a `minput` select, Doubled default, +50/+150/+200 %, sent with Start; 739 lines); the laptop page's sentence unchanged | `tests/test_r10_b_batter_target.py` |
| 7.4 item 3 | `coach/kitchen/sessions.py` (`Sessions.end_all`), `api/camera_spots.py` (`POST /v1/camera/off` ends them) | `tests/test_r10_b_cameras_off.py` |

## Contract lines (in `I0-SEAMS.md`)

- **S1:** `sleep-setup`'s tasks are `objects quality measure`. The engine keeps a pose-asking use case's state per body, so with nobody in view it had no state and its other Results were dropped; the pane runs `pose` itself and hands the points in `setup.person`. I0's pin in `tests/test_r10_seams.py` moved.
- **S5:** `GET /v1/care` gains `checklist: {items: [{id, question, tip}], rooms: {room: [id]}}` from the `Checklist` port (None until wired).

## For builder D (the pane calls these)

- **Fall survey** (`still(['objects', 'quality'], photo, {uses: ['fall-survey'], setup})`): `setup = {room, shot: 1..3, floor?, path?: [from, to], answers?: ['yes' | 'no' | null], dark?: 'yes' | 'no', ticks?: [id]}`; his answers, the dim answer and ticks ride on a re-run `still(['quality'], samePhoto, …)` with the same `shot`. View: `checklist` (the findings; `ok` true = "Yes, a hazard", false = "Not a hazard", null = not answered) and `targets` (their marks, same order), the dim question, "I can't see rugs, …", and "This is not a safety inspection. …" last. The CDC questions come from `GET /v1/care`'s `checklist`, never a copy. The blur (faces and personal things) is the pane's: `evals/r10/falls.py` can't hold it, so its "unblurred face" control is D's test and I1's smoke run.
- **Sleep set-up**: per photo `still(['objects', 'quality'])` (day; day2 and night `['quality']`) with `{shot, take, person?}` (`take`: the pane's own id per photo, so a new one for a shot is a counted retake; `person`: the pane's `JarvisVision.run('pose', dayPhoto)` points, `[]` for nobody), then one `still(['measure'])` per cell with `{shot, take, key, mode: 'mean', box}`: day and day2 `c0..c8` (3 × 3), night `n0..n35` (6 × 6). No night photo: a Result with `{shot: 'night', skip: true}`.
- **Bed incline**: the sensor way is pure: `gravityOf(samples)` for Zero and for Measure, `angleOf(samples)` for the live angle ("Hold still." while null), `reading({zero, back, clinician, started_at, ended_at})` → `{view, tally}`; `WORDS.place` asks him to lay the phone the same way both times. The photo way: `still(['quality'], photo, {uses: ['bed-incline'], setup: {way: 'photo', taps: [4 points], level: degrees from upright, clinician}})`.

## For I1

- Wire `falls.FallChecklist()` as `CareApp.checklist`. Nothing calls `falls.refusal`, `setups.incline_refusal` or `setups.sleep_refusal` yet: they are for A's `Readings.keep` (a `Refused` with their words). The registry takes any `CHECK_ID`-shaped tick; `falls.refusal` narrows it to the room's list.
- `FallChecklist.sources()` keys are `name, publisher, address, reviewed`: align with A's `Bands.sources()`.
- Put `falls`, `sleep_setup` and `bed_incline` in `evals/run_all_mock.py` as "(gated)"; each runs in about 10 s.
- `tests/fixtures/r10/rooms.mjs` `drive()` runs a plain use case inside the real core's realm: Node keeps a plain `.js` file once whatever its query string, so re-importing it does not re-run it. A and C can reuse it.

## Held-out numbers (bars from the plan's section 2)

| Suite | Held-out result | Bar |
|---|---|---|
| `falls` | 10 of 10 test photos; recall 0.978 (40 rooms); 0 false hazards in 200 photos | 10 of 10; ≥ 0.90; ≤ 1 in 10 |
| `sleep_setup` | unusable 0.99, usable 1.00, one retake fixes 1.00 (100 sequences) | ≥ 0.95; ≥ 0.90; (≥ 0.95) |
| `bed_incline` | sensor MAE 0.15°, photo MAE 1.0°; every knock and tilted photo refused | ≤ 1.5°; ≤ 3° |

Every control fails its suite. The fixtures are made up, so these numbers show the rules work as designed. They are not proof on his phone (plan 11.10).

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.1 | 3 Dec 2026, 03:30 IST | R10 | First edition: builder B's rows, contract lines, the pane's calls, I1's wiring and the held-out numbers | 🛠 Mark XXVIII |
