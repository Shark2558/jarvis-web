Version v10.0.1 · 3 Dec 2026, 02:40 IST · Release R10 · Status: Current · Owner: 🛠 Mark XXVIII

# R10 — the I0 seams (code against these)

Built on `r10-i0` (from `r10-plan` @ `8693c60f`) from the plan's section 7.1, `docs/plans/r10-care.md` **v10.0.1**. Import, don't copy. A seam marked **frozen** changes only with a contract line at the end of this file. Names that **differ from the plan** are marked ⚠ (next section). Builders: **A** people, readings and the thermometer · **B** the home, the bed and R9.1's three follow-ups · **C** the nebuliser and the skin · **D** the screens (after the mockups are approved). The rows' own words: `ROWS.md` (the workbook wins where it asks more).

**The owner has not answered the approval stop yet** (Q1 the mockups, Q2 rows 279 and 280, Q3 who Care is for, Q4 the batter's target). I0 built only what no answer changes. Q3's defaults are single constants: `jarvis.coach.care.models.DEFAULT_WHO` ("me": Care is for him until he adds a person) and `jarvis.api.care.CHECK_GROUPS` (D3's two groups). Q4 is builder B's (plan 7.4): nothing in I0 names it. D waits for Q1.

## Differences from the plan ⚠

| Plan | Code | Why |
|---|---|---|
| S12: "12 places" and the plan-order pins | **The 12 grep places, the plan-order pins of test_r7, r8, r9, r13, r131, r14, r63 seams, `test_book_gen_plans.py` (the release's plan and its limitations first), `test_book_gen_determinism.py` (the Book's label R10), `test_r11_seams.py:62` (`startswith("10.0.")`), the r13 and r131 wiring answers (`v10.0.0`), the tour's facts in `r63_fakes_a.py` (`release.label`, `.version`, `.new` "Care & health assist: the plan") and the guide's version line** (`docs/architecture/JARVIS-Architecture.md`, read by `test_r63_seams.py`) | every one fails at 10.0.0 otherwise; the home kit stays 0.4.0 (R10 is the phone only) |
| S3: eight pin files | + `test_r131_seams.py:253` (the try-on model's pair `PURPOSES[-5:-3]`), the negative-index pins in `test_r14_seams` (-8 `backup_probe`), `test_r7_seams` (-11:-8), `test_r13_seams` (-7:-5), `test_r131_seams` (-5:-3, -7:-5), `test_r8_seams` (the last two are `coach`, `care`) and the tour's `keys.purposes` 29 | `care` is appended last, so every index from the end moves by one |
| S4: `permissions/models.py` | + `CARE_OPEN_TARGET` in `permissions/service._EXACT_TARGETS` (the pattern is enforced there) and `care_open` in `console-permissions.js`'s `prove()` allow-list (R6's allow-list pin and R7's end-of-list pin hold) | without the service entry any `cp_`-shaped or other target would pass; without the console entry D's skin door can't ask |
| S6: "the core's byte pin" | **the port core's SHA-256 is unchanged**: `CHECKS.digits` and the task's `v` sit below Part B's marker. Pins moved instead: `test_r7_b_console.py` (`id: 'digits', v: 2`), `test_r8_console_seams.py` and `test_r8_a_engine.py` (v 2), `test_r8_seams.py` (1000 now fits: 10000 is refused). The BP refusal refuses a **unit** too, not only `dp`; `proposal_from_digits` takes (value, score) pairs or (value, score, dp, unit) | a monitor shows neither; the BP reading never changes |
| S1: "modes and tasks of section 2" | `nebuliser` is `live` with tasks `pose measure` at 5 a second (one mode a use case: the mask's photo is the live pane's `still(['measure'])`); `bed-incline` is `still` with `quality` (the sensor way needs no task). `fall-survey`'s `seen` is a nested `FallSeen` (counts, `dim`); `ticks` are ids matching `CHECK_ID` (B's `falls.CHECKLIST` ids; a contract line may narrow it to that list). `sleep-setup`'s ten reason labels are fixed at I0 (`SleepReason`); usable exactly when no reason. The nebuliser's checklist fallback says so in both `mask` and `mode` | the registry holds one mode per use case; a tally keeps fixed labels only |
| S10: `store.py:item_of` | + `store.is_care(use)`, and **the AI's `coach_results` tool never names a care check** (`tools.USES` and its schema's enum) | Care is on the console only (D5); naming a care check to the AI would be a door even with nothing kept |
| S2: the store | one `care_skin` document **a person** (`care_skin/{uid}_{cp}`, AAD `care_skin/{uid}/{cp}/v1`), at most `SKIN_MAX` 400 results; `forget_person` deletes readings, then skin, then the person (their yes) last; `CareStore(keep_days=)` gives the readings' days until he sets his own | the AAD binds the person (plan 4.5); a crash mid-way leaves the person listed, so a retry finishes it |
| S2/S4: skin's door | a skin result and the `care_open` target are a **`cp_` person only** (`^cp_[0-9a-f]{12}$`, as the plan's S4 says): skin tracking for "me" is not possible | flagged for Q3: if he says Care is for himself, widening the target to `^(me|cp_[0-9a-f]{12})$` is a contract line on S2, S4 and S5 |
| S5: the routes of 4.9 | `DELETE /v1/care/people/{pid}` takes `{proof}` for **`privacy_delete`, target `care:<pid>`** (as Faces' delete uses `face:<id>`); the view token rides the header **`X-Care-View`**; "console only" is enforced with Google sign-in on (as Faces'), so token-mode dev still answers; `GET /v1/care` answers from I0's store (people, the `cc1` statements, settings, `CHECK_GROUPS`, `mask_live`, the sources) | 4.9 names no purpose for the delete; a token in a query string would reach the logs |
| S9: "`app.py`'s size pin (749 lines)" | `app.py` +3 (752: the import, `install_r10_routes`, `join_r10`), **eight** guards moved (`test_r7`, `r11_1`, `r13`, `r131`, `r14`, `r63` seams' `<= 749` / `== 749`, `test_r11_wiring.py` and `test_r6_wiring_seams.py`'s `<= 750`); `api/tick_wiring.py` gains `care_sweep` after `meals_sweep` (and `test_r2_wiring.py`'s job list); the Book's settings count 209 → 211 (`test_r63_a_facts_real.py`). `join_r10` sets `app.state.care` with the store at I0 (ports None) | the Privacy cap test counts the three rows now (77 + 30 ≤ 120); routes mounted at I0 keep the Book's route facts the app's |
| S9: `care_keep_days` | the readings' days **until he sets his own** in Care → Settings (D4's are per person's owner, 7 to 365; skin keeps its 30) | D4 makes retention his setting, not the server's |
| S7: the pins named | + `tests/test_r8_console_seams.py` (the pure set gains the tilt rule; its use-case loop skips the `care` spot: D's pane), `tests/r7_fakes_b.py` (`COACH_PANES` + the pane and its parts; `PURE_MODULES` + `console-coach-tilt.js`), `tests/test_r13_seams.py` (`PANELS` + the three), `tests/test_r51_console_assets_linked.py` (who loads each file), and **both** browser tests that count the tabs (`test_r8_camera_setup.py`, `test_r9_kitchen_pane.py`: 7 (4 + 3) → 8 (4 + 4), run in Chromium at 390 and 1920 px) | every guard list names each console file |
| S8: the care scan | `heal` never matches "health" (Privacy's "Health and fitness" is a name); a sourced line is a **`Quote(text, source)`** in its own module's upper-case table (`words.quotes_in`), let through only there; each `evals/r10` suite must call `care_hits` on its views (the test reads each suite for it) | the plan's "only from its own source table" needs a shape builders can use; an eval's own broken-on-purpose controls hold planted bad words, so its file is not scanned as text |
| S11 | `R10_ASSETS` holds 11 files: the pane, its two parts, its stylesheet, the six use-case modules and the tilt's pure rule (`console.py` +1: 476; its three guards moved) | as R9's I0 |
| — | **commit `df0eeaa5` holds S1 and S10 together**; its message names S10 only (a chained command skipped the S1 commit; never rewritten: no force-push) | the history is as pushed |

## The seams

### S1 · The registry (frozen) — `src/jarvis/coach/usecases.py`
- **API:** `Spot` + `care`, `Release` + `R10`; six entries, all `source` phone, `health` True, offered, module `console-coach-<js>.js`: `thermo` 260 `digits quality` still · `fall-survey` 261 `objects quality` still · `sleep-setup` 264 `objects pose quality measure` still · `skin` 265 `measure quality` still · `bed-incline` 273 `quality` still · `nebuliser` 278 `pose measure` live 5/s. Tallies: `ThermoTally {temp_c10 320..439, unit C|F, read camera|typed, corrected, score 0..100}`, `FallSurveyTally {room, seen: FallSeen{furniture, floor, pet, dim}, said_not, ticks (CHECK_ID, ≤ 40, unique), photos 0..3}`, `SleepSetupTally {usable, reasons (SleepReason, unique), retakes, night}`, `SkinTally {reach_d10 (8 × 10..29), change_d10 0..1500, white, reviewer person|nurse|owner, matches}`, `BedInclineTally {angle_d10 0..900, way sensor|photo, zeroed, inside yes|below|above|none}`, `NebuliserTally {parts_seen, parts_ticked (≤ 4 in all), joins 0..3, mask covers|low|high|not_sure|checklist, mode live|checklist}`. `CARE_USES` (row order), `R10_ROWS`.
- **Tests:** `tests/test_r10_seams.py` (S1 block), `tests/test_r8_console_seams.py` (the spot skipped).

### S2 · The care package (frozen; services A and C) — `src/jarvis/coach/care/`
- **API:** `models` (`ME`, `DEFAULT_WHO`, `PERSON_ID`, `MAX_PEOPLE` 8, `NAME_MAX` 40, `CONSENT_VERSION` cc1, `AgeGroup` adult|child|baby_3_6m|baby_under_3m, `BABIES`, `Clinician{bed_from < bed_to, 0..90}`, `PartSignature`, `MaskLook`, `References`, `CarePerson` (child ⇔ not adult; adult `self`, child `parent_guardian`), `Keep{readings 90, skin 30; 7..365}`, `CareSettings{keep_days, unit}`, `CarePeople{v, rev, people ≤ 8, settings}`, `Reading{id cr_, at, use ∈ READING_USES, who, tally}`, `SkinResult{id sk_, at, who cp_, tally}`, `reading_of(use, who, raw, at, *, confirmed)`, `skin_of(who, raw, at)`, `Dropped`); `store.CareStore(docs, keyring, *, prefix, now, tz, keep_days)` (`people`, `change_people`, `keep`, `readings`, `drop_readings`, `delete_reading`, `keep_skin`, `skin`, `drop_skin`, `forget_person`, `sweep`, `counts`, `export(uid, kind)`, `delete_people`, `delete_readings`; `CareOff`, `CareUnavailable`, `CareFull`; `PER_DAY_MAX` 200, `SKIN_MAX` 400); `consent` (`STATEMENTS`, `statement`, `check`, `may_keep`, `renewal_due`, `NoConsent` code `no_consent`; Faces' `ConsentRejected`); `ports` (`People`, `Readings`, `Bands`, `Checklist`, `Skin`, `MaskGate`, `NotBuilt`, `Refused`, `VIEW_S` 300); `privacy.care_privacy(store)` (`care_people`, `care_readings`, `care_skin`); `words` (6.2's fixed lines, `CARE_WORDS`, `CARE_NOT_MEDICAL`, `care_hits`, `scan`, `SOURCES`, `Quote`, `quotes_in`).
- **A fills:** `people.py` (`People`: the yes through `consent.check`, a Faces link only to fill in the name, renewal, `remove` = `forget_person`, `settings`), `readings.py` (`Readings`: `may_keep` then `reading_of`; the sweep), `thermo.py` (`Bands`, `SOURCES`: each NHS page's numbers and names word for word as `Quote`s, its address and review date). **C fills:** `nebuliser.py` (`MaskGate`, `MASK_LIVE`), `skin.py` (`Skin`: the view token in the instance's memory for `VIEW_S`, every open audited, `keep_skin`). **B fills:** `falls.py` (`Checklist`, the CDC's questions and tips as `Quote`s, each by id), `setups.py`.
- **Tests:** `tests/test_r10_care.py`.

### S3 · The keyring purpose `care` (frozen) — `src/jarvis/keyring.py`
- **API:** `PURPOSES[-1] == "care"` (the 29th), never `coach`'s key.
- **Tests:** `tests/test_r10_seams.py` (S3), the moved pins (above).

### S4 · The passkey purpose `care_open` (frozen) — `src/jarvis/permissions/models.py`, `service.py`, `console-permissions.js`
- **API:** `Purpose` and `TARGETED_PURPOSES` + `care_open`; `CARE_OPEN_TARGET` `^cp_[0-9a-f]{12}$`, enforced by `purpose_binding`; `JarvisPasskey.prove('care_open', pid)`.
- **Tests:** `tests/test_r10_seams.py` (S4), `tests/test_r6_seams.py` (the console's allow-list).

### S5 · The routes (I0) — `src/jarvis/api/care.py`
- **API:** `/v1/care`: `GET`, `POST /people`, `PUT`/`DELETE /people/{pid}`, `PUT /settings`, `GET`/`POST /readings`, `DELETE /readings/{rid}`, `POST /skin/open`, `GET`/`POST /skin`; `CareApp(store, people, readings, bands, checklist, skin, mask)` on `app.state.care`; 404 `care_off`, 501 `not_built`, 409 `not_sealed`/`full`, 422 `bad_request` (a `Refused`'s own words) or the yes's code, 403 `console_only`/`passkey_rejected`/`proof_required`, 503 `unavailable`; bodies ≤ 16 KB; `write_limit("care", 60)`; `CHECK_GROUPS`, `VIEW_HEADER` `X-Care-View`.
- **Tests:** `tests/test_r10_routes.py`.

### S6 · `digits` v2's contract (frozen; the body A) — `vision/results.py`, `console-vision.js`, `coach/bp.py`, `console-coach-bp.js`, R7's `INTEGRATION-B.md`
- **API:** `DigitLine{value 0..9999, score, dp 0..2 = 0, unit "" | C | F = ""}`, `DIGIT_MAX` 9999, `DIGIT_DP_MAX`, `DIGIT_UNITS`; `CHECKS.digits` the same; the task `v: 2`; `bp.proposal_from_digits` and the console's `proposal` refuse `dp` > 0 or a unit; the contract line in INTEGRATION-B v10.0.1.
- **A fills:** the digits section of `console-vision-r8.js` (a decimal point kept, C and F by their segments, any other letter below 0.8) and the R8 display screens read again.
- **Tests:** `tests/test_r10_seams.py` (S6; the core's own check in Node: `tests/fixtures/r10/core.mjs`).

### S7 · Camera → Care (frozen) — `console-camera-panel.js`, `console-r7.js`, `console-r7-links.js`, `mobile/ports.py`
- **API:** the eighth tab `['care', 'Care']` (4 + 4), `care` in `MODE_IDS` and `PIXEL_MODES`; `LAUNCH_WORDS[-1] == "care"`, `?do=care` opens the pane, never the camera; console-r7.js loads `console-coach-care.js` (still 99 lines).
- **Tests:** `tests/test_r10_console_seams.py`, the moved pins (above).

### S8 · The care scan (I0) — `tests/test_r8_not_medical.py`
- Every R10 console file, every `jarvis.coach.care` module, `api/care.py` and `api/r10_wiring.py` held to `care.scan`; sourced quotes only in their own module's table; every `evals/r10/*.py` calls `care_hits`; the six controls of 6.3 caught. A builder's new Python file under `coach/care/` is found by the glob; a file elsewhere joins `R10_PY` (one line).

### S9 · The wiring (I0, then I1) — `api/r10_wiring.py`, `config_coach.py`, `api/app.py`, `api/personal.py`, `api/tick_wiring.py`
- **API:** `install_r10_routes(app)`, `wire_r10(app, s, docs, keyring, now)`, `join_r10(app, s, docs)`, `r10_privacy_sources(app)` (after R9.1's), `r10_tick_jobs(app)` (`CareSweep`, `care_sweep`), `ROUTERS`; settings `care_enabled` (True), `care_keep_days` (90) in `CareConfig`, the base of `KitchenCameraConfig` (config.py stays 793).
- **Tests:** `tests/test_r10_routes.py` (S9 block: the settings, the real app's routes, rows and sweep).

### S10 · The coach store refuses care (frozen) — `coach/store.py`, `coach/tools.py`
- **API:** `is_care(use)`; `item_of` raises `Dropped` for any care use; `tools.USES` has no care id.
- **Tests:** `tests/test_r10_seams.py` (S10).

### S11 · Console files (I0) — `api/console_r10_assets.py`, `api/console.py`
- **API:** `R10_ASSETS` (11) in `APP_ASSETS`. I0's stubs: the pane (registers `care`, says it is not built), `console-coach-care-people.js`, `console-coach-care-checks.js` (`mount(host, P, K) -> {stop()}`), `console-care.css`, the six use-case modules (each registers its registry id and tasks; no tally) and `console-coach-tilt.js` (`SAMPLE_S` 2, `STILL_SPREAD` 0.3; `angleOf`, `between` answer null).
- **Tests:** `tests/test_r10_console_seams.py`, `tests/test_r51_console_assets_linked.py`.

### S12 · The version (I0) — 9.1.0 → **10.0.0**, every pin (above), the guide's version line.

### S13 · Fixtures and fakes (I0; builders add files beside them)
- `tests/fixtures/r10/seeds.mjs` (`rng`, `TUNING` 1000–4999 and `HELD_OUT` 5000–9999 never meeting, `seeds(kind, split, n)` with a 400-seed block per kind, `splitOf`, `SKIN_TONES` six, `canvas`, `rect`, `ellipse`, `noise`, `light`, `labToRgb`, `plain`), `tests/fixtures/r10/core.mjs` (the real core's `CHECKS.digits`, a task's `v`), `tests/r10_fakes.py` (`run_node`, `care_store`, `person`, `tally`, `FakePeople`, `FakeReadings`, `FakeBands`, `FakeChecklist`, `FakeSkin`, `FakeMaskGate`, `care_app`), `ROWS.md` (verbatim), this file.
- **Tests:** `tests/test_r10_fixtures.py`.

### S14 · The faces eval's chance match (I0) — `evals/faces/run.py`
- **API:** `names_in_clear(data, ring, uid, needles)`: no needle in any field but `blob`, and each inside the opened blob (`faces`, `faces/{uid}/v1`).
- **Tests:** `tests/test_r10_faces_eval_chance.py` (red first: a planted blob holding "mini" fails the old check, passes the new).

## Who owns which file after I0

| Builder | Files |
|---|---|
| **A** | `coach/care/people.py`, `readings.py`, `thermo.py` (new); the digits section of `console-vision-r8.js`; `console-coach-thermo.js` (from I0's stub); `tests/fixtures/r10/thermo.mjs`; `evals/r10/thermometer.py` |
| **B** | `console-coach-fallsurvey.js`, `console-coach-sleepcam.js`, `console-coach-incline.js`, `console-coach-tilt.js` (from I0's stubs); `coach/care/falls.py`, `setups.py` (new); `tests/fixtures/r10/rooms.mjs`, `sleep.mjs`, `tilt.mjs`; `evals/r10/falls.py`, `sleep_setup.py`, `bed_incline.py`; plan 7.4's files |
| **C** | `console-coach-nebuliser.js`, `console-coach-skin.js` (from I0's stubs); `coach/care/nebuliser.py`, `skin.py` (new); `tests/fixtures/r10/faces.mjs`, `parts.mjs`, `skin.mjs`; `evals/r10/nebuliser.py`, `skin.py` |
| **D** | `console-coach-care.js`, `console-coach-care-people.js`, `console-coach-care-checks.js`, `console-care.css` (from I0's stubs), after Q1 |
| **I0 (frozen)** | S1, S2's models, store, consent, ports, privacy and words, S3, S4, S6's contract, S7, S10; S5, S8, S9, S11, S13 change by a contract line too |

**How a builder changes a frozen seam.** In the builder's own branch: add a row to "Contract lines" below (the seam, the change, the test that holds it), change the seam in the same commit, and say so in the builder's notes; I1 merges the lines. A new console file joins `R10_ASSETS` and `NOT_IN_PAGE` in `tests/test_r51_console_assets_linked.py` with its loader.

## What a builder must know first

- **Everyone:** the version is 10.0.0 and the Book's release R10, so every Book page that cites a changed file is stale until the Book writers' step, and `scripts/arch_coverage.py`'s real-guide check lacks the new package, collections, routes and console files until then (plan 7.3 step 2). Every string you show passes the care scan (`jarvis.coach.care.words`; S8 finds `coach/care/*.py` by itself). Use `words`' fixed lines, never your own copies. A source's words are `Quote(text, source)` in your module's upper-case table, never in a console file or another module: the console shows them from the server (`GET /v1/care`'s sources, B's room questions). Tallies keep numbers and fixed labels only; nothing of a picture, a point, a box or a region. Draw fixtures from `seeds(kind, split, n)`: tune on `tuning`, measure every bar on `held-out` only.
- **A:** `Readings.keep` checks `consent.may_keep(people, who)` before `reading_of(..., confirmed=raw["confirmed"])`; the store never checks the yes. A °F reading is kept as tenths of a °C (`temp_c10`), shown his way (`unit`). `proposal_from_digits` already refuses decimals: the BP reading must read R8's 300 screens unchanged with your body.
- **B:** the incline's sensor way has no engine task: D's checks part reads `devicemotion` and hands samples to your `console-coach-tilt.js` (pure: no `window`, `navigator` or sensor in it). `FallSurveyTally.ticks` takes ids matching `CHECK_ID`; narrowing them to `falls.CHECKLIST` is a contract line on S1. Q4 (the batter) stays a single constant in your 7.4 change.
- **C:** the skin door is checked in the route (passkey `care_open` for that person, Google sign-in mode: console only); `Skin.open` gets only a proven request and must audit each open (when, which person id, never a number). `GET /v1/care`'s `mask_live` is your `MaskGate.live()`.
- **D:** blur before a photo shows (R13's `face` and `objects` run by the pane, never a use case's task); empty the photo on Confirm, Retake or Back; skin only after `POST /v1/care/skin/open`, then `X-Care-View` on every skin request; names with `textContent`.

## Left for I1 and the Book

- **I1 join:** `join_r10` wires A's `People`, `Readings`, `Bands`; B's `Checklist`; C's `Skin`, `MaskGate`; every `evals/r10` suite in `evals/run_all_mock.py` as "(gated)"; D10's gate into `nebuliser.MASK_LIVE`; the smoke run through the real pane.
- **The Book:** cards C104–C109, `scripts/arch_coverage.json` (the three collections, the routes, `care_enabled`, the console files), the restamped pages.

## Contract lines

Each builder's change to a frozen seam is a row here: the seam, the change, its test.

| Seam | The change | Test |
|---|---|---|
| S6 (the body, builder A) | No schema change. `digits` v2's lines always carry `dp` and `unit`; a line holds four digits only with a point or a unit; **a screen of letters (Lo, Hi, Err) is the one line `{value: 0, score: 0, dp: 0, unit: ""}`** (the reader's way to say "letters", since I0 refuses a `text` key); a screen read surely without a point (every blood-pressure reading) is never read again, so R8's screens read exactly as the v1 body read them | `tests/test_r10_a_digits.py` (the letters line; `tests/fixtures/r10/bp_v1.mjs`, the v1 body's lines on R8's screens), `tests/test_r10_a_thermo.py` (the rule) |
| S5 (builder A's rows; the route unchanged) | `GET /v1/care`'s `sources` from A's `Bands` are one row a band, strings only: `{use: "thermo", publisher, title, url, reviewed, next_review, ages (space-separated age groups), from_c10, urgent: "yes" or "no", line}`; the pane hands the `use: "thermo"` rows to the thermometer as `setup.bands` (its band lines come only from them) | `tests/test_r10_a_thermo.py::test_the_band_lines_are_the_servers_nhs_lines_urgent_first` |
| S1 (B) | `sleep-setup`'s tasks are `objects quality measure` (no `pose`). The lying person's points come from the **pane's own** `pose` run on the day photo (`JarvisVision.run('pose', photo)`, never kept), handed to the use case in `setup.person` (33 points; none or `[]` when nobody lies there). Why: the engine keeps a pose-asking use case's state per body (`console-vision.js` `tell`), so with nobody in view it has no state at all and its other tasks' Results are dropped; the plan's "with nobody in view, the bed alone is judged" can't happen otherwise. D: see `console-coach-sleepcam.js`'s header for the whole setup (`shot`, `take`, `person`, the nine cells' `key` and `box`, `skip`) | `tests/test_r10_b_sleep.py::test_the_registry_runs_objects_quality_and_measure_and_the_module_says_so`, `::test_nobody_lying_there_judges_the_bed_alone_and_says_so`; I0's pin moved in `tests/test_r10_seams.py` (S1 block) |
| S5 (B) | `GET /v1/care` gains `checklist`: `{items: [{id, question, tip}], rooms: {room: [id]}}` from B's `Checklist` port (`room(r)` for each of the registry's `ROOMS`; each question once), `None` while the port isn't wired. Why: the routes never called `Checklist.room`, so the console had no way to the CDC's questions without holding its own copy (I0's own rule: the console shows a source's words from the server) | `tests/test_r10_b_falls.py::test_get_care_hands_the_console_each_rooms_cdc_questions_with_the_source` |
| S2, S4, S5 (builder C) | **Skin works for "Me" too** (the Workshop's decision on I0's open point, the ⚠ row above): `models.SKIN_WHO` `^(me|cp_[0-9a-f]{12})$` is a `SkinResult`'s `who`; the store's skin document, AAD and Privacy row take "me" (`care_skin/{uid}_me`, AAD `care_skin/{uid}/me/v1`; counts, export, delete and the sweep include it; removing every person keeps mine); `CARE_OPEN_TARGET` `^(me|cp_[0-9a-f]{12})$` (S4, the service's binding and the console's comment); `POST /v1/care/skin/open`, `GET` and `POST /v1/care/skin` take "me" (S5). The same strict rules: a fresh passkey every time bound to whose skin it is, the 5-minute door, every open audited, numbers only, never a picture | `tests/test_r10_c_skin.py` (red first: the owner opens his own skin with his passkey); I0's pins moved in `test_r10_seams.py` (S4), `test_r10_care.py`, `test_r10_routes.py` |

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.1 | 3 Dec 2026, 02:40 IST | R10 | First edition: seams S1–S14 with their files, contracts, owners and tests; the differences from the plan; who owns which file; what each builder must know; what is left for I1 and the Book | 🛠 Mark XXVIII |
