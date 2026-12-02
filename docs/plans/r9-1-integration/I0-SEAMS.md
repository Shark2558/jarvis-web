Version v9.1.2 · 2 Dec 2026, 09:40 IST · Release R9.1 · Status: Current · Owner: 🛠 Mark XXVIII

# R9.1 — the I0 seams (code against these)

Built on `r9-1-i0` (from `r9-1-plan` @ `9d2bd6d`) from the plan's section 7.1, `docs/plans/r9-1-kitchen-camera.md` **v9.1.1**. Import, don't copy. A seam marked **frozen** changes only with a contract line at the end of this file. Names that **differ from the plan** are marked ⚠ (next section). Builders: **F** the kitchen spot, the second stream, the laptop's `measure` and `objects`, the set-ups and their page · **G** tiffin, lid clips and prep · **H** boil-over, batter, then cooking steps · **E** the screens (after the mockups). The rows' own words: `ROWS.md` (the workbook wins where it asks more).

## Differences from the plan ⚠

| Plan | Code | Why |
|---|---|---|
| S15: "12 places" and the R13 and Book plan-order tests | **12 version pins, and 14 more**: the plan-order pins in `test_r7_seams`, `test_r8_seams`, `test_r9_seams`, `test_r14_seams`, `test_r63_seams`, `test_r131_seams` (R9.1, `r9-1-kitchen-camera.md` first), `test_book_gen_plans.py:253` (this release's limitations first), `test_book_gen_determinism.py:214` (the Book's label R9.1), `test_r11_seams.py:62` (`startswith("9.0.")`, which the plan's grep can't see), the kit's `0.3.0` in `test_home_api.py:131`, and the guide's version line (`tests/test_r63_seams.py` reads it: moved to R9.1 as R9 I0 moved it to R9) | every one fails at 9.1.0 otherwise |
| S3: `measure_asks(state)` | **`measure_asks(state, setup)`** | the regions come from his set-up, which rides on the Results: with `state` alone the first look of every check would measure nothing |
| S3: `once`, `every_s` on the use case | the **session's** `KitchenPart.once` / `every_s` win over the class's; a new hook **`check_gap_s`** (default 0.7 s; the batter 1 s) | the cloud decides the batter's 5 minutes (D9); the plan gives the batter "3 looks 1 s apart" |
| S3: "a view a use case marks urgent" | urgent = **a view holding a line of `kitchen_words.SAFETY_LINES`**; no new field on `CoachReport` | "its line in the safety list" (plan 4.3); the frozen R8 wire stays as it is |
| S3: the kitchen runtime | `HomeRuntime(camera, source, pose=None, sink, *, measure=, setup_of=, objects=, ...)` | a kitchen camera has no pose engine and no face matching |
| S2: `KitchenPart` "use, slot, numbers, labels, steps, `once`, `until`" | + **`every_s`**, **`target`** (the batter's), **`things`** as `(spot, label)` pairs | the laptop needs the batter's interval and target, and which spot a spoon or a fruit is looked for in |
| S6: "its one include line" | `local_page.py` +4: the `kitchen` keyword of `create_local_app`, the include (a function-level import: `kitchen_page.py` imports `local_page.py`), and the `homevision` peer in `serve_local_page`. The page has **its own login route** (`POST /kitchen/api/login`, the same code and `Sessions`) | the Faces cookie's path is `/faces`, so a browser never sends it to `/kitchen` |
| S9: the routes of 4.8 | + **`PUT /v1/kitchen/camera/plans/{recipe}`** (G's `PrepPlans`); the start body names the list **`list_no`**; the routes are **mounted at I0** (`api/app.py` +2; its six size pins 745 → 747), answering 404 `kitchen_camera_off` until I1 | prep plans have a port and a place in the store but no route in 4.8; `list` shadows Python's; the Book's route facts need every declared route to be the app's (as R9 I0) |
| S10: settings in `src/jarvis/config.py` | **`jarvis.config_coach.KitchenCameraConfig`** (`kitchen_camera_enabled`, True), a base of R9's `KitchenVisionConfig` | config.py's size guard (793), as R9 did; the Book's settings count 208 → 209 (`tests/test_r63_a_facts_real.py`) |
| S11: `alerts.py`, `notify/ports.py`, `webpush/service.py` | + `notify/models.NO_SWITCH` (**no off switch**: never silent while a watch he started runs), `buildbook/plain.ALERT_WORDS`, `console-alerts.js`; the seven "58 kinds" pins → 59, `test_r3_seams`' urgent set, `test_r11_seams`' Alerts-card offset, `tests/browser/test_alerts.py`' lists (not run at I0) | every kind table is held complete by a test |
| S12: (R9's notes) "R9.1's builder H adds the boil-over line" | **I0 added both lines** (the boil-over warning and the lost-pot line) | the plan's S12; `test_r9_console_seams` now pins the handstand's three and the kitchen's two |
| S13: the four hook files | + **E's two files as honest stubs** (`console-coach-kitchen-camera.js`: "The kitchen camera section is not built yet."; `console-kitchen-camera.css`: empty), `console_r91_assets.py` (`R91_ASSETS`; `console.py` +1, its pins 474 → 475); the phrases are also **ids in the router's table** (`kitchen.*`, `tests/test_r5_seams.py`) | the asset allow-list and its loader test need the files; E registers the phrases with `exact(id)` |
| S14: the not-medical scan | + **`kitchen_words.VERDICTS`** (`verdict_hits`): never "done", "cooked", "safe", "spoiled", "fermented enough", never "leave the stove", "walk away", never the stove or the gas worked by JARVIS | plan 6.7 ("nothing says food is safe, done or spoiled") and 6.6; R9's kitchen scan has no such words |
| S16: two sorting places | also `pages_index._citing` (a page's card sources) and `modules.check`'s messages, through `facts_model.card_key` / `by_card` | three places sorted ids as text |
| — | `tests/r63_fakes_a.NOT_MOUNTED_HERE` + `kitchen_page.py` `/kitchen` | the laptop's routes are not the cloud app's |

## The seams

### S1 · The registry (frozen) — `src/jarvis/coach/usecases.py`
- **API:** the six R9.1 entries final: `tiffin` `objects measure` still (a check, rate 0) · `prep` `objects measure` live 1/s · `cook-steps` `measure` live 2/s · `boil-over` `measure` live 2/s · `batter` `measure` still (rate 0) · `latch` `measure` still. All `source` home, spot `kitchen`, module `jarvis.coach.home.<rule>`, `waits` = `KITCHEN_CAMERA` (I1 turns it off for the built ones). Tallies: `TiffinTally {items, missing, unsure, confirmed}`, `LatchTally {clips, open, unsure, asked}`, `BoilOverTally {warnings, minutes, dismissed}`, `BatterTally {rise 0..300 whole %, bubbles, hours, per_hour -300..300}`, prep and cook-steps unchanged. `KITCHEN_HOME_USES` (row order).
- **Tests:** `tests/test_r91_seams.py` (S1 block), `tests/test_r9_seams.py` (its R9.1 tally cases moved).

### S2 · The home ports (frozen) — `src/jarvis/home/ports.py`
- **API:** `CoachState.allowed` (camera ids that may look now: the set-up still), `.kitchen: tuple[KitchenPart, ...]` (one per coach), `.forget_rev`. `KitchenPart {use, slot 1..5, compartments 1..8, beside 1..4, spots 1..8, things [(spot, KitchenObject)], steps [StepEvent] <= 10, target 50..200, once, every_s 0..3600, until}`: numbers and fixed labels only (`KITCHEN_OBJECTS`, `STEP_EVENTS`). `HomeVisionPart.camera`, `.setups: tuple[SetupCount, ...]` (`{kind box|prep|pot|jar, slot, parts, beside, clips, small, lid}`: counts only). `HeartbeatParts.homevisions` (at most `MAX_RUNTIMES` 2) beside `homevision`.
- **Tests:** `tests/test_r91_seams.py` (S2 block).

### S3 · The runtime (frozen; the six rules G and H) — `src/jarvis/coach/home/runtime.py`, `report.py`, `__init__.py`, `tiffin.py`, `latch.py`, `prep.py`, `boil_over.py`, `batter.py`, `cook_steps.py`
- **Split:** `report.py` holds `Tracker`, the report checks (`clean_view`, `clean_tally`, `GEOMETRY`, `needles`), `_Use`, `_Body`, `Look`, `_Window` and R9.1's `_Checks`, `measured`, `inside`; `runtime.py` re-exports what it exported (runtime 737 lines, report 366).
- **The contract (`jarvis.coach.home`):** `MeasureAsk(region, mode, box, ref=())` (`ok()`: a region name `^[a-z][a-z0-9_]{0,11}$`, a mode of `MEASURE_MODES`, a box inside the frame, <= 16 reference numbers); `MeasureEngine` (`status`, `measure(frame, asks, key) -> {region: numbers}`, `forget(key)`, `close()`); `MAX_ASKS` 24; `NOT_BUILT`; optional hooks `measure_asks(state, setup)`, `once`, `every_s`, `check_gap_s`, `tally_every_s`, `view_every_s` (beside R8's `wanted_rate`, `kept`).
- **Behaviour:** engines by need (pose only for a pose coach; `measure` for a measure coach, `NO_MEASURE` without one; `objects` never waited for); a kitchen coach runs only with its session in `CoachState.kitchen` and until its `until`; a no-pose coach's Results and tallies are `who` "me"; a session's Results carry `setup = {"session": KitchenPart, "slot": setup_of(part)}`; a `measure` Result's data is `{"regions": {...}}` (only asked regions, numbers only); objects outside the asked regions are dropped in the same step; the asked boxes are needles; checks (`CHECK_LOOKS` 3, `CHECK_GAP_S` 0.7): once → its tally and the end (`forget`); every `every_s` → the stream closed between when nothing else looks, views and tallies kept up from the state; `URGENT_EVERY_S` 10; `OPEN_WAIT_S` 10. A new `once` part (or another slot) restarts the coach; any other change (Keep watching) only moves `until`.
- **The six stubs:** each `make()` gives a class with the registry's id and tasks, `on_result` returning the state, `measure_asks` returning (), `summary` = `{"view": [{"kind": "paused", "why": "Not built yet."}], "tally": None}`; hooks set: tiffin and latch `once`; batter `every_s` 300, `check_gap_s` 1, `tally_every_s` 3600; boil-over `view_every_s` 3; `cook_steps.VISUAL = False` (D11: I1 records the gate).
- **Tests:** `tests/test_r91_runtime.py`, `tests/test_r8_j_homevision.py` (R8's, green), `tests/test_r8_i1_wiring.py` (the kit carries the ten rules, `report.py`, `kitchen_words.py`).

### S4 · The laptop's measure (shell; F) — `src/jarvis/coach/home/measure.py`
- **API:** `LaptopMeasure` (a `MeasureEngine`), `MODE_NUMBERS` (the numbers each of the eight modes gives: `mean` l a b spread; `level` level sure; `area`; `bands` shares; `fill` de spread score; `motion` change; `blobs` appeared vanished count; `edges` strength hist), `SIGNATURE_SIDE` 32, `SIGNATURE_KEEP_S` 10, `BLOB_MIN_PX`/`MAX_PX` 2/12, `EDGE_BINS` 8. I0: `status()` = `NOT_INSTALLED`, `measure()` = {}.
- **F fills:** the NumPy body (parity with `console-vision-r9.js` on the same arrays), the signature rule and its test (never in a report, a log line or the data folder).
- **Tests:** `tests/test_r91_shells.py` (S4).

### S5 · The set-ups (model frozen, I0; store F) — `src/jarvis/coach/home/setups.py`
- **API:** `Setups {v, rev, frame, boxes <= 5, prep <= 1, pots <= 3, jars <= 3}`; `BoxSetup {slot, outline: Part, compartments <= 8, beside <= 4, clips <= 6}`, `PrepSetup {slot 1, spots <= 8}`, `PotSetup {slot <= 3, rim: Part, pot: Box?, lid: Ref?}`, `JarSetup {slot <= 3, box, bottom, level, top}` (image y), `Part {box, empty: Ref?}`, `Clip {box, shut: Ref, open: Ref?}`, `Ref {lab, spread, strength, hist (0 or 8)}`, `Box {x, y, w, h}` (`small(frame)`: under `MIN_PX` 24); `Setups.counts()` (the heartbeat's `SetupCount`s), `Setups.for_part(part)` (the runtime's `setup_of`; `USE_KIND`); `SetupStore(data_dir)` (`load`, `save`, `forget`, `counts`, `for_part`): I0 raises `NotBuilt`.
- **F fills:** the 0600 store (temporary file, then rename), `forget` on a newer `forget_rev`, the heartbeat's `setups`.
- **Tests:** `tests/test_r91_shells.py` (S5).

### S6 · The kitchen page (routes I0; bodies F) — `src/jarvis/homebridge/kitchen_page.py`, `local_page.py`
- **API:** `kitchen_routes(app, session, sessions, code, kitchen)`: `GET /kitchen`, `/kitchen/{kitchen.js|kitchen.css}`, `POST /kitchen/api/login`, `/kitchen/api/logout`, `GET /kitchen/api/setups`, `POST`/`DELETE /kitchen/api/still`, `PUT`/`DELETE /kitchen/api/setups/{kind}/{slot}`. Host and Origin checks, sign-in and CSRF are real; the rest answer 501 `not_built` after them; `STILL_KEEP_S` 600.
- **F fills:** the routes' bodies, `static/kitchen.{html,js,css}` (the console's look), the still (refused when not allowed or not passed; never written, logged or sent).
- **Tests:** `tests/test_r91_shells.py` (S6), `tests/test_homebridge_local_page.py` (the Faces page unchanged).

### S7 · The kitchen spot (frozen) — `src/jarvis/camera/spots.py`
- **API:** `Spot` + `kitchen`; `COACH_SPOTS` + `kitchen`; `Camera.coach: bool = True`; `kitchen_waits(cur, new)` (a camera that comes to the kitchen is saved with `coach` False; `SpotsStore.put` applies it); `coach_allowed` = looking allowed AND the switch. `why_off`, rooms and "never" unchanged.
- **Tests:** `tests/test_r91_seams.py` (S7), `tests/test_r8_b_spots.py`.

### S8 · The cloud package (I0; services G and H) — `src/jarvis/coach/kitchen/__init__.py`, `models.py`, `store.py`, `ports.py`, `privacy.py`
- **API:** models `Item {name (fixed list or his words <= 40), compartment | beside}`, `TiffinList {n 1..5, box slot, label?, items <= 12}`, `PrepPlan {recipe, spots (0 = he ticks), things}`, `StepTag {recipe, events 1..10}`, `Session {use, slot, started, until, list_no?, recipe?, target}`, `KitchenCamera {v, rev, lists, plans, tags, sessions}`; `part_of(session, doc) -> KitchenPart` (numbers and fixed labels; `FIXED_ITEMS`, `ITEM_OBJECTS`, `PREP_OBJECTS`, `BATTER_EVERY_S` 300); `KitchenCameraStore(docs, keyring, prefix, now)` (`get`, `change(uid, fn)` → rev + 1, `count`, `delete_all`, `export`; `KitchenCameraOff`, `KitchenCameraUnavailable`, `KitchenCameraFull`); ports `Lists`, `PrepPlans` (G), `StepTags`, `Sessions`, `BoilAlert` (H), `NotBuilt`, `Refused` (plain words, shown), `Answer`; Privacy `kitchen_camera_privacy(store, counts, forget)` → `kitchen_camera`, `kitchen_setups` (Helpers, passkey).
- **G fills:** `lists.py` (`Lists`), `prep_plan.py` (`PrepPlans`: the ingredient names matched to `PREP_OBJECTS`). **H fills:** `sessions.py` (`Sessions`: D6's lengths, cook-steps with boil-over on the same pot, Keep watching, the no-cloud and "never" refusals as `Refused`), `steps.py` (`StepTags`), `boil_alert.py` (`BoilAlert`: one urgent `kitchen_boil_over` per event).
- **Tests:** `tests/test_r91_kitchen.py` (S8).

### S9 · The routes (I0) — `src/jarvis/api/kitchen_camera.py`
- **API:** `/v1/kitchen/camera`: `GET`, `GET /live`, `POST /sessions`, `DELETE /sessions/{use}`, `PUT`/`DELETE /lists/{n}`, `PUT /plans/{recipe}`, `PUT /steps/{recipe}`, `POST /answer`, `POST /dismiss`; `KitchenCameraApp(store, camera, live, lists, plans, steps, sessions)` on `app.state.kitchen_camera`; 404 `kitchen_camera_off`, 501 `not_built`, 409 `not_sealed`/`full`, 422 `bad_request` (a `Refused`'s own words), 503 `unavailable`; bodies <= 16 KB; `write_limit("kitchen_camera", 60)`.
- **Tests:** `tests/test_r91_kitchen.py` (S9).

### S10 · The wiring (I0, then I1) — `src/jarvis/api/r91_wiring.py`, `src/jarvis/config_coach.py`, `src/jarvis/__init__.py`
- **API:** `install_r91_routes(app)` (called by `app.py`), `wire_r91(app, s, docs, keyring, now)`, `kitchen_uses(spots, doc, now)` (`PRIORITY`: boil-over first, at most 4), `wanted_of(spots, target, me, doc, now)`, `kitchen_parts(doc, now)`, `allowed_cameras(spots)`, `coach_part(state, spots, doc, now, *, forget_rev)`, `vision_cameras(parts)`, `vision_seen(parts, last_seen_at)`, `home_cameras(app)`, `home_seen(app)`, `r91_privacy_sources(app, counts, forget)`; setting `kitchen_camera_enabled`; version 9.1.0, kit 0.4.0.
- **Tests:** `tests/test_r91_kitchen.py` (S10).

### S11 · The alert kind (I0) — `src/jarvis/alerts.py` and every kind table
- **API:** `kitchen_boil_over` in `AlertKind`, `R91_ALERT_KINDS`; `DEFAULT_URGENCY` urgent; `NO_SWITCH`; `TARGETS` → `camera`; `ALERT_WORDS`; the Alerts card's row.
- **Tests:** `tests/test_r91_kitchen.py` (S11) and the moved pins (above).

### S12 · The safety lines (frozen) — `console-voice-safety.js`, `src/jarvis/coach/home/kitchen_words.py`
- **API:** `SAFETY_LINES` (5: the handstand's three, `BOIL_OVER` "Your pot may boil over. Check the stove.", `LOST_POT` "I can't see the pot now. Please watch it yourself."), the same list in Python, `is_safety`; the kitchen camera's fixed words (`EXTRA_WARNING`, `LID_ON`, `NOT_BOILING`, `BATTER_DOUBLED`, `PUT_THE_BOX`, `LOOK_AT_COMPARTMENT`, `LOOK_AT_SPOT`, `LOOK_AT_CLIP`, `LOOKS_EMPTY`, `VOICE_GUIDED`, `NOT_PASSED`, `TOO_SMALL`, `WATCHING`, `NOT_IN_VIEW`; `KITCHEN_WORDS`).
- **Tests:** `tests/test_r91_console_seams.py` (the two lists equal through Node; Voice off says only the safety lines), `tests/test_r9_console_seams.py`.

### S13 · The console hooks (I0) — `console-coach-kitchen.js`, `api/console.py` (+ `console_r91_assets.py`), `voice/commands.py`, `console-voice-commands.js`
- **API:** `CAMERA = () => import('./console-coach-kitchen-camera.js')` (exported) in the Kitchen pane; `R91_ASSETS` in `APP_ASSETS`; `R91_PHRASES` (`kitchen.tiffin`, `.clips`, `.watch`, `.unwatch`, `.next`, `.back`, `.repeat`) as hints (never "next" alone) and in the router's table.
- **E fills:** the section (`mount(host, K)`, `stop()`), its stylesheet, the phrases' registration (`JarvisVoiceCommands.register(id, {match: exact(id), ...})`; "next" only when `addressed`), each phrase opening the section first.
- **Tests:** `tests/test_r91_console_seams.py` (S13), `tests/test_r51_console_assets_linked.py`, `tests/test_r5_seams.py`.

### S14 · The not-medical scan (I0) — `tests/test_r8_not_medical.py`
- Every R9.1 Python file that shows words, `kitchen_words`, the laptop's kitchen page and its static files (once F adds them) and the console part: the kitchen scan and `VERDICTS`, with negative controls; the kitchen coach count 15.

### S15 · The version (I0) — 9.0.0 → **9.1.0**, the home kit 0.3.0 → **0.4.0**, every pin (above), the guide's version line.

### S16 · Book card ids (I0) — `facts_model.CARD_ID` `^C[0-9]{2,3}$`, `card_key`, `by_card`; `gen/modules._CARD`, `gen/facts_guide._HEAD`, `writer/checks._CID`, `writer/packs._CARD` and `CARD_SOURCE` take `C\d{2,3}`; ids sorted by number (`guide_cards`, `pages_index._citing`, a service's cards, `modules.check`). No card added. **Tests:** `tests/test_r91_book_ids.py`.

### S17 · Notes and fakes (I0; builders add files beside them)
- `ROWS.md` (verbatim), this file; `tests/fixtures/r9_1/scenes.py` (made-up footage: `tiffin`, `clips`, `jar`, `pot`, `cook`, `Look`, `VARIATIONS`; each `Scene(frame, regions, truth)`), `tests/r91_fakes.py` (`SceneSource`, `FakeMeasure`, `FakeKitchenObjects`, `KitchenRule`, `part`, `coach`, `kitchen`, `steps`, `scenes()`, `setups_of`, `setup_store`). **Tests:** `tests/test_r91_fixtures.py`.

## Who owns which file after I0

| Builder | Files |
|---|---|
| **F** | `coach/home/measure.py` (S4's body), `objects_onnx.py` (new), `setups.py` (the `SetupStore` only; the model by a contract line); `homebridge/homevision.py`, `kitchen_page.py` (the bodies; the routes' list by a contract line), `homebridge/static/kitchen.{html,js,css}` (new), `camcheck.py` (the pass record); `camera/kitchen_seen.py` (new); `deploy/home/*` (requirements, models, env example, setup); `console-camera-setup.js` (the spot and the switch) |
| **G** | `coach/home/tiffin.py`, `latch.py`, `prep.py`; `coach/kitchen/lists.py`, `prep_plan.py` (new); `tests/fixtures/r9_1/tiffin_scenes.py`, `prep_scenes.py`; `evals/r9_1/packing.py`, `prep.py` |
| **H** | `coach/home/boil_over.py`, `batter.py`, `cook_steps.py`; `coach/kitchen/boil_alert.py`, `steps.py`, `sessions.py` (new); the batter line in `helpers/kitchen/brief.py` (a contract line); `tests/fixtures/r9_1/pot_scenes.py`, `jar_scenes.py`, `cook_scenes.py`; `evals/r9_1/boil_over.py`, `batter.py`, `cook_steps.py` |
| **E** | `console-coach-kitchen-camera.js`, `console-kitchen-camera.css` (from I0's stubs); `console-helpers-kitchen.js` (the two new sections only) |
| **I0 (frozen)** | S1, S2, S3 (runtime, report, `__init__`), S5's model, S7, S12; S8–S11, S13, S14, S16 change by a contract line too |

**How a builder changes a frozen seam.** In the builder's own branch: add a row to "Contract lines" below (the seam, the change, the test that holds it), change the seam in the same commit, and say so in the builder's notes; I1 merges the lines. A new console file joins `R91_ASSETS` and `NOT_IN_PAGE` in `tests/test_r51_console_assets_linked.py` with its loader.

## What a builder must know first

- **Everyone:** the version is 9.1.0 and the Book's release R9.1, so every Book page that cites a changed file is stale until the Book writers' step (plan 7.3 step 2). Every string you show passes the kitchen scan and `kitchen_words.VERDICTS` (S14 finds your files by name: add yours to `R91_PY` in `tests/test_r8_not_medical.py`, one line). Use `kitchen_words`' sentences, never your own copies. Tallies keep numbers and fixed labels only; nothing of a region, a box or a frame.
- **F:** the runtime calls `measure.status()` before a measure coach's look and `measure(frame, asks, key)` on the worker thread; return numbers per asked region only (`MODE_NUMBERS`), never a key of `GEOMETRY`; `forget(key)` at a session's end and `close()` at "cameras off" and between interval checks (the stream closes then). Build the kitchen runtime with `pose=None`, `measure=LaptopMeasure()`, `setup_of=store.for_part`; put `setups=store.counts()` and `camera=` on its `part()` for `HeartbeatParts.homevisions`. The page's still must be refused unless the camera is in `CoachState.allowed` and its no-cloud pass is kept.
- **G and H:** your rule gets `setup = {"session": KitchenPart (plain), "slot": the set-up (plain, with "frame")}` on every Result and in `measure_asks(state, setup)`; ask regions by their set-up boxes (`MeasureAsk(region, mode, (x, y, w, h), ref)`). A check rule sets nothing for `once` (the session part says so); its `summary` after the third look is its tally. Boil-over: put `BOIL_OVER` in a `line` widget to make the view urgent (it goes up at once, at most one in 10 s, and H's `BoilAlert` pushes it); `view_every_s` 3 alone uses the runtime's 20 views a minute, so cook-steps' changes compete with it: 4 s leaves room. Until F's measure lands, test with `tests/r91_fakes.py` (`FakeMeasure` gives `light`, `spread` and `motion`'s `change`).
- **E:** the section takes no pixels and calls no `JarvisVision` or `JarvisCamera` (a guard test); the boil-over banner speaks through `console-voice-safety.js` (Voice off says `BOIL_OVER` and `LOST_POT` only); poll `GET /v1/kitchen/camera/live` every 2 s only while the section is open; register the phrases with `exact(id)` and open the section first; "next" alone only when `addressed`.

## Left for I1 and the Book

- **I1 join:** `wire_r91` in the app's join (after R8's and R9's); every port (G's, H's); `KitchenCameraApp.camera` (switches, health, `vision_cameras`) and `.live` (HomeLive's kitchen views); HomeLive's state through `coach_part` (the kitchen sessions, `allowed`, `forget_rev`) and `wanted_of`; `home_cameras`/`home_seen` into the camera setup; `BoilAlert` on the coach event path; `r91_privacy_sources` where the dashboard lists sources; `waits` off for the built coaches; the D11 gate into `cook_steps.VISUAL`; every `evals/r9_1` suite.
- **The Book:** cards C100–C103 (three-digit ids work since S16), `scripts/arch_coverage.json` (the new collection `kitchen_camera`, the setting, the routes), the restamped pages.

## Contract lines

Each builder's change to a frozen seam is a row here: the seam, the change, its test.

| Seam | The change | Test |
|---|---|---|
| S2 (F) | `HomeVisionPart.why: VisionWhy | None` (`not_passed`, `no_stream`): why a runtime isn't looking, a fixed code | `tests/test_r91_f_streams.py`, `tests/test_r91_f_seen.py` |
| — (F; `homebridge/plugins.py`) | `PLUGIN_ENV_KEYS` + `KITCHEN_RTSP_URL`, `KITCHEN_CAMERA` | `tests/test_r91_f_streams.py`, `tests/test_deploy_home.py`, `tests/test_r91_i1_join.py` |
| S4 (F) | `measure.py`: + `measure_of`, `reference`, `BANDS`; `LaptopMeasure(clock=)`, `kept()`; `status()` "ready" | `tests/test_r91_f_measure.py`, `tests/test_r91_shells.py` |
| S5 (F, the store) | + `SetupStore.apply_forget(rev)`, `FORGET_FILE` | `tests/test_r91_f_page.py` |
| S6 (F) | `/kitchen/{name}` also serves the console's six font files; `StillRefused`, `StillHolder`, `STEPS`, `SLOT_MAX` | `tests/test_r91_f_page.py`, `tests/test_r91_shells.py` |
| S3 (G; I0's runtime test) | the stub test held only the stubs (I1 then narrowed it: no kitchen rule is a stub) | `tests/test_r91_runtime.py::test_no_kitchen_rule_is_a_stub` |
| S14 (G, H, I1) | `R91_PY` + G's `lists.py`, `prep_plan.py`; H's `boil_alert.py`, `steps.py`, `sessions.py`, `helpers/kitchen/brief.py`; I1's `api/r91_join.py`, `coach/kitchen/held.py` | `tests/test_r8_not_medical.py` |
| R9 S13 hook (H; `helpers/kitchen/brief.py`) | `KitchenBrief(spend, *, stock=None, batter=None)`; `BatterLine`, `CoachResults` | `tests/test_r91_h_batter.py`, `tests/test_r9_b_stock.py`, `tests/test_r9_i1_join.py` |
| S3 (H; stub hook) | `boil_over.BoilOver.view_every_s` 3 s -> 4 s | `tests/test_r91_h_boil.py`, `tests/test_r91_runtime.py` |
| S13 (E; `console-coach-kitchen.js`) | the pane's two-way choice (Kitchen camera / Photo coaches), `CAMERA` in `.r91-camhost`; D15's `chip()` | `tests/test_r91_e_part.py`, `tests/browser/test_r9_kitchen_pane.py` |
| — (E; `console-helpers-kitchen.js`) | R9's and R11's lines: `openKitchen()` dispatches `jarvis:kitchen-photos`; `load()` reads `GET /v1/kitchen/camera`; D15's pantry chip | `tests/browser/test_r91_kitchen_camera.py`, `tests/browser/test_r11_d_kitchen.py` |
| — (E; `tests/browser/test_console.py`) | allow-lists the section's by-design 404/409/501 | `tests/browser/test_console.py` |
| S1 (I1) | `waits` off for all six (`_cam`; `KITCHEN_CAMERA` kept for its words) | `tests/test_r91_i1_join.py::test_the_app_joins_every_r91_part`, `tests/test_r91_seams.py` |
| S8 (I1; `models.py`) | `KitchenCamera.forget_rev` (centiseconds, only growing): Privacy's Forget of the laptop's set-ups | `tests/test_r91_i1_parts.py::test_forget_*`, `tests/test_r91_i1_join.py::test_privacys_*` |
| S8 (I1; H's `sessions.py`) | `stop` ENDS a session (its `until` now) so its last tally is still taken; prep's ticks and unticks through G's `prep.fold_answers` | `tests/test_r91_i1_parts.py::test_stop_*`, `::test_prep_ticks_*`, `tests/test_r91_h_sessions.py` |
| S9 (I1) | `KitchenCameraApp.camera` may answer None (no kitchen camera) | `tests/test_r91_i1_parts.py::test_the_screen_reads_*` |
| S10 (I1) | `r91_wiring`: `END_GRACE_S`, `kitchen_wanted`, `forget_pending`, `screen_camera`, `gate_words`, `home_status`, `kitchen_part`, `join_r91`; `vision_cameras`/`vision_seen` and F's `kitchen_view` tell the kitchen's runtime by the home camera's `homevision` (`kitchen_seen.home_camera_of`, `is_kitchen`); the join's own module `api/r91_join.py` | `tests/test_r91_i1_parts.py`, `tests/test_r91_i1_join.py` |
| — (I1; R8's `coach/live.py`, `api/r8_wiring.py`) | `Wanted` + `kitchen`, `allowed`, `forget_rev`; `HomeLive.send`; `CoachSwitches.kitchen`; `CoachReports.amend` / `.after`; `app.state.coach_switches` / `.coach_reports`; the camera setup's readers are R9.1's (`r91_wiring.home_cameras` / `home_seen`) | `tests/test_r91_i1_join.py`, `tests/test_r8_j_homevision.py`, `tests/test_r8_i1_wiring.py` |
| — (I1; `api/selfcheck_wiring.py`) | Vitals' camera lines through `r91_join.KitchenCameras` (the kitchen's seen and frames a second) | `tests/test_r91_i1_join.py::test_camera_setup_offers_*` |
| S15 (I1) | `api/app.py` +2 (the join, its closer): the six size pins 747 -> 749 | `tests/test_r63_seams.py` and the five `<=` pins |
| — (I1; E's file) | the cooking-steps screen moves to the laptop's step only forward (`stepAfter`); "Watching" only when the gate passed and the recipe has a camera step (`visualFor`) | `tests/test_r91_e_part.py` |

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.1.1 | 2 Dec 2026, 04:20 IST | R9.1 | First edition: seams S1–S17 with their files, contracts, owners and tests; the differences from the plan; who owns which file; what each builder must know; what is left for I1 and the Book | 🛠 Mark XXVIII |
| v9.1.2 | 2 Dec 2026, 09:40 IST | R9.1 | I1: the builders' contract lines (F, G, H, E) and the join's own merged into one table | 🛠 Mark XXVIII |
