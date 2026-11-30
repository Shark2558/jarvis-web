Version v8.1.1 · 30 Nov 2026, 15:20 IST · Release R8.1 · Status: Current · Owner: 🛠 Mark XXVI

# R8 and R8.1 — the I0 seams (code against these)

Built on `r8-i0` (from `r8-plan` @ `a17a00b`) from the plan's section 7.1, `docs/plans/r8-vision.md` **v8.0.4**, which folds in the owner's answers of 28 Nov 2026 (04:24 and 04:33 IST) and the coordinator's correction to the bar mockup. Import, don't copy. A seam marked **frozen** changes only with a contract line in this file. Names that **differ from the plan** are marked ⚠. Builders: A engine and models · B camera setup, privacy, the no-cloud check · C posture, the day strip, screen time, the Desk pane · D the desk coaches · E–H the workout coaches (R8.1) · **I** your bar, your way (D13) · **J** the home camera's vision on the laptop (D3).

## The owner's answers, as built

| Decision | What the seams do |
|---|---|
| **D3** the ordered home camera (Imou Ranger S2, RTSP and ONVIF, 3 Dec) | Rows **181, 182, 227 and 262's checklist run on the home laptop** (`source: "home"` in the registry); the bridge's `homevision` plugin (J) reads the RTSP sub-stream there and sends only `CoachReport`s (views and tallies). Rows 224, 238, 248, 268, 276 and 262's reading stay on the webcam (`browser`); R8.1 is the tripod `phone`. Nothing names the camera's model |
| **D4** | Full pose model on the laptop if it keeps 15 frames a second, else lite (`HomeVisionPart.model`); lite stays the browser's default; the `r8-1` release carries the full model |
| **D6** final: track everyone, "track me", "track <name>"; save everyone's results | Pose v2 is `bodies` (≤ 4, each `track`, `who`, `points`); the driver's `target` {all \| me \| person}; a state **per body**; kept tallies for `me`, an enrolled `fp_` id, or a session's **"Guest N"** (`gst_` id: rename, merge); three Privacy rows (you, people you enrolled, guests). The pause rule of v8.0.1 is gone |
| **D7** the camera reads the monitor, he confirms | The `digits` task (a seven-segment display's lines), `BpProposal` → `BpConfirm` (only `confirmed: true` is stored) → `BpReading`; the category table's shape with its named source (empty until D fills it); the not-medical scan stays |
| **D8, D9** | Unchanged: the CI fetch-and-hash job; EfficientDet-Lite0 only with its licence read |
| **D13** your bar, your way | The layout model (`console-dock-layout.js`); builder I's editor opens from a **right-click on the bar, a long-press, a shortcut and a settings line** — never a new always-visible button; **More keeps today's behaviour** (it shows only when tabs overflow or one was removed: an always-visible More would push Camera into More at 1920 px, R18's rule); on the phone, a list in the More sheet |

## Differences from the plan ⚠

| Plan | Code | Why |
|---|---|---|
| `console-vision-r8.js` "statically imported by `console-vision.js`" | **imported on first use** (`r8()`), the R13 split pattern; the pose, hands and digits **shells** are registered before the seal in Part B | a static import would stop the whole engine if that file failed, and the engine runs as a classic script in the Node harness (`tests/fixtures/r7/b_dom.js`) |
| R7's `pose` v1 body stays | the pose task is **v2's shell only**; its body is A's (`loadPose`, `runPose`) | one pose task: v2 replaces v1 (a v1 Result still parses on the server) |
| `live(taskIds, {uses, rate, people, onError}) → {end()}` | `live(taskIds, {uses, rate, target, onError}) → {end(), tracks()}`; `tally(id, track?) → {view, tally, who}`; `tracks(id)` | the owner's D6 replaced the pause rule with a tracking target and per-body states |
| `PoseData.others` (v8.0.1) | `PoseData.bodies` (`Body`: `track`, `who`, `points`) | D6 |
| per-person Privacy rows | **three rows** (`coach_me`, `coach_people`, `coach_guests`); one person or guest at a time through `/v1/coach/people`, `/v1/coach/export?who=` | the privacy dashboard takes one row per source; a row per person needs the dashboard to take many rows from one source (I1, if the owner wants it literally) |
| `src/jarvis/config.py` gets the settings | **`src/jarvis/config_coach.py`** (`CoachConfig`, a `Settings` base class like R18's and R5.2's) | config.py's size guard (now 793, +1) |
| posture, activity, seated coaches as `console-coach-*.js` (C, D) | **home rules in Python** (`jarvis.coach.home.posture`, `activity`, `seated`, `bp_posture`) | D3: they run on the home laptop |
| S13 "one item per camera" | plus the **screen-time** line (`screen_time`, C's reader) | row 183's acceptance names Vitals; own.py is I0's |
| — | `src/jarvis/homebridge/r8_stub.py` (the three plugins' stub shape) | one refusal ("not built yet") for B's, C's and J's stubs |
| — | `LAUNCH_WORDS` (`mobile/ports.py`) gains desk, workout, cameras | the server's list and the console's stay equal (`tests/test_r7_a_push.py`) |

## The seams

| # | Seam | File(s) | Contract (the names to code against) | Uses it |
|---|---|---|---|---|
| S1 | Result contract (frozen) | `src/jarvis/vision/results.py`; R7's `INTEGRATION-B.md` section 3 | `TASKS` = text, code, objects, pose, quality, **hands, digits**; `HandsData` (≤ `HANDS_MAX` 2 `Hand`: `side`, `score`, exactly `HAND_POINTS` 21 `HandPoint`); `DigitsData` (≤ 4 `DigitLine`: `value` 0..999, `score`); `PoseData.bodies` (≤ `BODIES_MAX` 4 `Body`: `track` 0..63, `who` matching `WHO` "" / "me" / `fp_<12 hex>`, `points`); v1 `points` still fits, never both | A, every builder |
| S2 | Port core (frozen) | `src/jarvis/api/static/console-vision.js` (core hash pinned in `tests/test_r7_b_console.py`) | `JarvisVision.live(taskIds, {uses, rate, target, onError}) → {end(), tracks()}` (frames from `JarvisCamera` only while a tap-started look is live; only the named uses; one body at a time; a lone body on a device is "me"; things and hands reach every body's state; the camera stopping ends it with "The camera was stopped."); `tally(id, track?)`, `tracks(id)`, `reset(id)`; `run()`/`stream()` tell no use case; `stream` honours `opts.rate` (≤ the task's); `VIEW_KINDS` big, line, tip, timer, pacer, targets, checklist, bar, paused | C, E (panes) |
| S3 | R8 task bodies | `src/jarvis/api/static/console-vision-r8.js` | exports `loadPose`, `runPose`, `loadHands`, `runHands`, `loadDigits`, `runDigits`, `unload`; each gets `KIT8` (`look`, `qualityOf`, `drawn`, `clamp`, `model`, `model8`, `mp`, `sha256hex`, the model names, `MP_FILES`); at I0 each says "not installed" (a missing model file still says so first, a failing server "could not load") | A (D for `digits`' method) |
| S4 | Assets `r8-1` | `src/jarvis/vision/assets.py`, `.../vendor/vision/r8-1/MANIFEST.json`, `scripts/vision_assets.py` | `R8_RELEASE` "r8-1", `HAND_MODEL`, `POSE_FULL_MODEL`, `R8_FILES`; `installed(served, served13, served8)` (hands needs MediaPipe's runtime and the hand model); `vision_assets.py fetch --models --release r8-1`, `check --release r8-1`. `api/vision.py` does not pass `served8` yet (A) | A, J |
| S5 | Fetch and hash in CI | `.github/workflows/vision-models.yml` | dispatch + PRs touching vendored vision files; fetch twice, fail on any differing SHA-256, the summary table, both manifests checked, a 7-day artifact; `vars.OBJECT_LICENCE` for the object model; contents: read; actions pinned by commit | A, the Workshop |
| S6 | Use-case registry (frozen) | `src/jarvis/coach/usecases.py`, `src/jarvis/coach/sources.py` | 29 `UseCase`s for 34 rows (`id`, `row`, `release`, `spot`, `source` browser / phone / home, `tasks`, `rate`, `health`, `module`), `TALLIES` (one `Tally` model each, `extra="forbid"`, strict numbers, labels from fixed lists; `space-check` keeps nothing), `parse_tally(use, raw)` (dropped, never repaired), `listing()`, `R8_ROWS`, `R81_ROWS` | all builders |
| S7 | Sealed stores | `src/jarvis/coach/store.py`, `src/jarvis/keyring.py` (`coach`, the 28th purpose) | `CoachStore.keep(uid, use, who, session, tally)` (`coach_results`, ≤ 200 a day, BP readings under `BP_USE` "bp-reading"), `list`, `count`, `delete`, `delete_who`, `delete_all`, `sweep`, `export`; `RoutineStore` (`coach_routines`: `posture`, `dance-1`..`20`, `tai-chi-1`..`9`; joint angles only); `CoachOff`, `CoachUnavailable`, `Dropped`, `DayFull` | C, D, F, I1 |
| S8 | Privacy "Health and fitness" | `src/jarvis/coach/privacy.py` | `coach_privacy(store, people)` → `coach_me`, `coach_people`, `coach_guests` (passkey delete, never-kept note) | I1 |
| S9 | Routes | `src/jarvis/api/coach.py` (mounted) | `/v1/coach`: `usecases`, `results` (GET, POST: `who` "" → a session's guest), `results/{id}` DELETE, `export`, `people` (GET, PATCH `{label}` / `{merge_into}`; DELETE 501 until I1's passkey path), `routines/{rid}`, `target` (GET, PUT `{kind, person}` or `{name}`: 501 until I1's Faces lookup), `bp/readings` (confirmed only), `live?use=` (501 until J); `app.state.coach` is a `CoachApp` | C, D, E–H, J |
| S10 | The brain's tool | `src/jarvis/coach/tools.py`, `skills/catalogue.json` (Health & Wellbeing → `coach`), `telegram/rules.py` (`coach_*` private) | `results_tool(store, names)`: `coach_results` (R1) | I1 |
| S11 | Ports | `src/jarvis/coach/ports.py` | `CameraSpots`, `CameraHealth` + `CameraLine` (B), `WaterLog` (D), `ScreenTime` + `ScreenTimeDay` (C), `PostureNudge` (C), `HomeVision` (J), `PeopleLookup` (I1) | B, C, D, J |
| S12 | Camera spots (skeleton) | `src/jarvis/camera/spots.py`, `src/jarvis/api/camera_spots.py` (501s) | `Camera` (`kind` device / home matching `source`), `Room` (`never`), `Spots` (`all_off`), `looking_allowed`, `coach_allowed`, `RECHECK_S` 60 | B |
| S13 | Vitals | `src/jarvis/vitals/own.py`, `words.py`, `service.py` | `OwnSources.cameras` (`CameraLineReader`) → one quiet item `camera_<id>` per camera (amber after 24 h unseen, "is switched off"), `OwnSources.screen` (`ScreenTimeReader`) → `screen_time`; both reserved ids | B, C |
| S14 | Bridge routes and plugins | `src/jarvis/home/ports.py`, `homebridge/registry.py`, `activitywatch.py`, `camcheck.py` (stubs) | `GET /bridge/v1/screentime`, `POST /bridge/v1/camera-check` (`SCREENTIME_ROUTE`, `CAMERA_CHECK_ROUTE`); `PLUGIN_ENV_KEYS` + `AW_URL` | C, B |
| S15 | The posture nudge | `src/jarvis/helpers/kinds.py`, `alerts.py` and every kind table | `nudge_posture` (`R8_ALERT_KINDS`), `POSTURE_PER_HOUR` 3, `POSTURE_PER_DAY` 8, off by default, sent through the helpers' gate | C |
| S16 | Camera panel panes (frozen) | `src/jarvis/api/static/console-camera-panel.js` | tabs Desk, Workout; `JarvisCameraModes.register(id, {mount, stop})` for `wardrobe`, `desk`, `workout`, `cameras`, each once; one pixel mode at a time | B, C, E |
| S17 | Deep links | `src/jarvis/api/static/console-r7-links.js`, `mobile/ports.py` | `?do=desk`, `?do=workout`, `?do=cameras` open the pane, never the camera | E (the app's shortcut) |
| S18 | Every new console file | `src/jarvis/api/console_r8_assets.py` (`R8_ASSETS`, joined into `APP_ASSETS`), `console-r7.js` | stubs, each loaded by code (`tests/test_r51_console_assets_linked.py`): the panes, `console-coach-view.js`, `console-coach.css`, `console-camera-setup.js`/`.css`, `console-vision-check.js` (`run(taskIds, {seconds}) → {fps, ms, core}`), `console-coach-bp.js`, `console-dock-edit.js`/`.css`, 25 use-case modules | every console builder |
| S19 | The guard on every coach file | `tests/r7_fakes_b.py`, `tests/r7_jsguard.py`, `tests/test_r13_seams.py` | `use_case_modules()` = every `console-coach-*.js` but `COACH_PANES` and `PURE_MODULES`; a use case may `import { … } from './console-coach-geom.js'`; `pure_problems` for the pure modules; `PANELS` + desk, workout, camera-setup; `ENGINE` + `console-vision-r8.js`, `console-vision-check.js` | every console builder |
| S20 | Geometry (frozen; additions by contract line) | `src/jarvis/api/static/console-coach-geom.js` | `angle`, `dist`, `ema`, `reps(state, value, {down, up, t})`, `hold(state, ok, t)`, `sway(points)`, `sequence(steps, expected)`; pure, new objects | D, E–H |
| S21 | Not medical | `tests/test_r8_not_medical.py`, `src/jarvis/coach/words.py` | `NOT_MEDICAL`, `medical_hits`, `scan`, `COACH_WORDS`, `STOP`, `PRACTICE`; scans every `console-coach-*.js` string, every home rule's strings, the BP category lines; negative controls | every coach builder (evals call `medical_hits` on their views) |
| S22 | Wiring, settings, version | `src/jarvis/api/r8_wiring.py`, `src/jarvis/config_coach.py`, `src/jarvis/__init__.py` (8.0.0), `api/app.py` (+2: the routes) | `install_r8_routes`, `wire_r8(app, s, docs, keyring, now)`, `r8_privacy_sources`, `r8_tools`; `coach_enabled` (True), `coach_keep_days` (90, 7–365) | I1 |
| S23 | Fakes and synthetic data | `tests/fixtures/r8/poses.mjs`, `hands.mjs`, `tests/r8_fakes.py` | `body(angles, opts)`, `sequence(fn, opts)`, `pose(bodies)`, `drop`, `tilt`, `child`, `second`; `hand(opts)`, `tap`, `hands`; `run_node(module, call, *args)` (`{"$fixture": "poses.body", "args": [...]}`) | every builder |
| S24 | Home vision (D3) | `src/jarvis/home/ports.py`, `homebridge/homevision.py` (stub), `src/jarvis/coach/home/__init__.py` | `CoachReport` event (`type` "coach": camera, use, session, track, who, view (fixed widgets, scalars), tally; never a frame, point or box), `CoachState` in `BridgeState.coach` (uses per camera, target, `all_off`; never the alarm), `HeartbeatParts.homevision` (`HomeVisionPart`); `PLUGIN_ENV_KEYS` + `HOMEVISION_RTSP_URL`, `HOMEVISION_CAMERA`, `HOMEVISION_MODELS_DIR`; `HomeUseCase` (`on_result`, `summary`), `REGISTRY` (empty) | J, C, D |
| S25 | Tracking target (D6) | `src/jarvis/coach/target.py` | `TrackTarget` (all / me / person + fp_ id), `TargetStore` (`coach_target`), `phrase_target(text)`, `resolve_name(uid, name, lookup)`, `NOT_ENROLLED` "I don't know {name} yet: enrol their face first.", `NOT_HERE` | I1 (voice router), B, C, E |
| S26 | BP reading (D7) | `src/jarvis/coach/bp.py`, `console-coach-bp.js` | `BpProposal`, `BpReading`, `BpConfirm`, `proposal_from_digits(lines)` (and its JS twin `proposal(lines)`), `BpCategory`, `Source`, `CATEGORIES` (empty), `SOURCE` (None), `category_of`, `category_line`, `TALK_TO_DOCTOR` | D, C |
| S27 | People and guests (D6) | `src/jarvis/coach/people.py` | `PeopleStore.guest_for(uid, session, track)` ("Guest N" per session), `resolve`, `rename`, `merge`, `forget`, `export`; `is_who`, `new_session` (`cs_<12 hex>`); sealed under `coach` | C, E, I1 |
| S28 | The bar's layout (D13, frozen) | `src/jarvis/api/static/console-dock-layout.js` | `KEY` "jarvis_dock_layout_v1", `VERSION` 1, `FIXED` [chat], `parse`, `apply(defaults, saved)` (unknown ids dropped, new tabs at the end, chat stays), `isDefault`, `move`, `toMore`, `fromMore`, `hide`, `serialize` | I |

## Contract lines from the I1 join (28 Nov 2026)

The join (`r8-i1`, docs/plans/r8-integration/I1-NOTES.md) changed these seams; each with a test.

| Seam | The change | Test |
|---|---|---|
| S1 (frozen) | `Result.aspect`: the frame's width / height, optional, 0.2 to 5 (an older device's Result still parses) | `tests/test_r8_i1_engine.py` |
| S2 (frozen) | every Result carries `aspect` (from the task's decoded frame, else the camera's canvas); `live(taskIds, {…, setup})` puts `setup` (plain data, frozen once, a routine's rows up to 2,000) on every Result it hands its use cases as `r.setup` (R8.1's builder F). The pinned core hash is now `1170f49c…b175` (`tests/test_r7_b_console.py`) | `tests/test_r8_i1_engine.py`, `tests/test_r7_b_dom.py` |
| S16 (frozen) | a mode's builders `P` gain `deviceSwitch(on)`: the Cameras pane hides the panel's own "This device" row while this device is in its list (one switch) | `tests/browser/test_r8_camera_setup.py` |
| S20 (frozen) | `angle(a, b, c, aspect?)`, `dist(a, b, aspect?)`: x scaled by the Result's aspect (1 when not given: unchanged) | `tests/test_r8_i1_engine.py` |
| S24 | `REGISTRY` holds the four home rules; `aspect_of(result)`; the runtime's rate hook is `wanted_rate`; an all-day coach keeps a known body's state while it is out of view (`AWAY_KEEP_S`) | `tests/test_r8_j_homevision.py`, `tests/test_r8_i1_engine.py` |
| S25 | `phrase_target`: a name is one or two words, never one of `NOT_NAMES` ("track my parcel" stays a chat message); the console's local router holds the same lists | `tests/test_r8_i1_track.py` |
| S26 | `SEVERE_STEPS` (the AHA's own steps above 180/120), `CANT_READ`, `severe()`; `reading_view` gives `steps` first | `tests/test_r8_i1_safety.py` |
| S14 / S24 | `HomeWebhook.join(handler, source)`: a later part joins Home's webhook after it is wired | `tests/test_r8_i1_wiring.py` |

## Contract lines from the review (30 Nov 2026)

The combined review (`r8-review`, `docs/plans/r8-integration/REVIEW.md`) changed these seams; each with a test.

| Seam | The change | Test |
|---|---|---|
| S24, S25, S9 | G36: "me" on the home camera is his ENROLLED FACE. `CoachState.me` (the fp_ id of his own enrolled, consented face; an id, never a name); the laptop reports that face as "me" and uses the lone-body rule only while `me` is None; a target of his own fp_ id is "me". The target document keeps `me` (`TargetStore.me`, `set_me`; `set` keeps it); `PeopleLookup` gains `name_of`, `choices`; `GET /v1/coach/me` {me, name, choices} and `PUT /v1/coach/me` {name} or {name: null}, by name through Faces' consent registry; `Wanted.me`, `Wanted.as_me` (a report of that id is "me" in the cloud too, so his nudge comes) | `tests/test_r8_review_me_face.py`, `tests/browser/test_r8_desk_pane.py::test_review_*` |
| S20 (frozen) | `aspectOf(r)`: a Result's own aspect (0.2 to 5, else 1), for a coach that scales its points itself (hand rehab's 3D bends: x and z). The webcam coaches pass `r.aspect` to `dist` (breath, the reaction game, reach-and-grasp; reach's cup margin too) | `tests/test_r8_review_aspect.py` |

## Contract lines from the R8.1 review (30 Nov 2026)

The R8.1 review (`r8-1-review`, `docs/plans/r8-integration/REVIEW-R81.md`) changed these seams; each with a test.

| Seam | The change | Test |
|---|---|---|
| S20 (frozen) | `scaled(points, aspect)`: the points in the frame's height units, x (and z, on x's scale) times the aspect (0.2 to 5, else 1); a new array of new points, a missing point stays missing. Every R8.1 coach reads the Result's aspect: most take their points through `scaled`; the band's elbow and the agility gates pass it to `angle` / `dist`; the band's edge check, the agility marks and the kettlebell's drawn path stay in the picture's own units | `tests/test_r81_review_aspect.py` |
| S7, S8 | `RoutineStore.list`, `export`, `delete_all`; Privacy's fourth "Health and fitness" row `coach_routines` ("Your recorded routines": view, export, delete with the passkey) | `tests/test_r81_review_routines.py` |

## Left for I1 and the Book

- **I1 join:** wire `wire_r8` into the app's startup (docs, keyring, clock) and register `r8_privacy_sources` where the privacy dashboard's sources are listed and `r8_tools` with the gateway; B's `CameraHealth` and C's `ScreenTime` into `OwnSources` (Vitals); C's posture nudge on the helpers' gate; J's `CoachReport` handler on the home webhook and the coach part of the state push; the daily sweep (`coach_keep_days`); the voice router's tracking phrases (`phrase_target`) beside "cameras off"; the Faces lookup (`PeopleLookup`) for "track <name>"; the passkey path for `DELETE /v1/coach/people/{who}`; `api/vision.py` passing `served8`.
- **The Book:** `tests/test_arch_coverage.py::test_the_real_guide_passes` fails until R8's cards (C84 onwards) name `src/jarvis/coach` and the new console modules (the Book writers' step, plan 7.3); the guide's version line moved to R8 at I0 only. Layers: `coach` L5, `config_coach` X (`buildbook/gen/layers.py`); `python -m jarvis.buildbook.gen --check` passes on this branch (R8, two builds byte-identical).
- **Open items for the review** (ROWS.md): the workbook's row 184 check ("A family member in frame leaves no record") conflicts with D6's "save everyone's results"; row 217's "every camera light off" can't hold for the home camera while the alarm is armed (D11).

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v8.1.1 | 30 Nov 2026, 15:20 IST | R8.1 | The R8.1 review's contract lines (S20's `scaled`; S7 and S8: the recordings' store reads and Privacy row) | 🛠 Mark XXVI |
| v8.0.4 | 30 Nov 2026, 13:20 IST | R8 | The review's contract lines (S20's `aspectOf`; G36's `me` in S24, S25 and S9) | 🛠 Mark XXVI |
| v8.0.3 | 28 Nov 2026, 09:15 IST | R8 | The I1 join's contract lines (S1, S2, S16, S20, S24, S25, S26 and the webhook's `join`), each with its test | 🛠 Mark XXVI |
| v8.0.2 | 28 Nov 2026, 06:05 IST | R8 | The book's layers for `coach` and `config_coach`; the generator's check passes; the facts index counts R8's two settings | 🛠 Mark XXVI |
| v8.0.1 | 28 Nov 2026, 05:55 IST | R8 | First edition: seams S1–S28 with their files, contracts and builders; the owner's answers of 28 Nov (D3, D4, D6, D7, D13) as built; the differences from the plan; what is left for I1 and the Book | 🛠 Mark XXVI |
