Version v9.1.1 · 2 Dec 2026, 07:00 IST · Release R9.1 · Status: Current · Owner: 🛠 Mark XXVIII

# R9.1 — builder F's notes: the kitchen spot, the second stream, the laptop's tasks, set-ups

Branch `r9-1-f` (from `r9-1-i0` @ `84b8f41`). Plan `docs/plans/r9-1-kitchen-camera.md` v9.1.2 (sections 4.3 to 4.5, D1 to D5, G41, G75; ADR-71, ADR-72, ADR-74), seams S4, S5 (store), S6 (bodies) of `I0-SEAMS.md`. The owner's D3 answer (the spots marked on the home laptop only) is what is built: the page binds as the Faces page does (127.0.0.1, published by the kit on the laptop's 127.0.0.1 only) and its Host check admits only `localhost:8098` / `127.0.0.1:8098`.

## What F built

| Part | File | What it does |
|---|---|---|
| S4 · the laptop's `measure` | `src/jarvis/coach/home/measure.py` | NumPy port of `console-vision-r9.js measureOf`: `mean`, `level`, `area`, `bands` give the browser's numbers on the same arrays (float32 storage, left-to-right sums and JS rounding as the browser); plus `fill`, `motion`, `blobs`, `edges`; `measure_of` (one region), `reference` (a set-up's `Ref` numbers), `LaptopMeasure` (the engine: numbers per asked region only, a bad ask left out) |
| the signature rule | same | per (session key, region) ONE copy of at most 32 x 32 numbers (`motion`: block-mean grey; `blobs`: the spots' cells), until the next look and at most 10 s (swept on every call), dropped by `forget(key)` and `close()`; `kept()` shows shapes only |
| `objects` on the laptop | `src/jarvis/coach/home/objects_onnx.py` | `OnnxObjects`: R13's SSD-MobileNet v1 int8 (`SSD_MODEL`, the r13-1 manifest's SHA-256 and size), through onnxruntime 1.30.0 (the browser's onnxruntime-web release); 300 x 300 RGB; `coco_objects` = the browser's `cocoObjects` (score >= 0.5, best first, <= 50), then only the engine's labels; `every_s` throttle; "not installed" (`NO_OBJECTS`, `NO_RUNTIME`) loads nothing |
| S5 · the set-ups' store | `src/jarvis/coach/home/setups.py` (`SetupStore` only) | `/data/kitchen_setups.json`, 0600, whole (temporary file, then rename), read again only when the file changed; a damaged file is no set-up; `apply_forget(rev)`: Privacy's Forget once per newer `forget_rev` (the last obeyed kept in `kitchen_setups.forget`, 0600) |
| S6 · the laptop's page | `src/jarvis/homebridge/kitchen_page.py`, `static/kitchen.{html,js,css}`, `static/fonts/*` | the still: one JPEG to the page, the array held in memory for at most 10 minutes (`StillHolder`), dropped on save, Cancel, logout; refused in plain words (409) unless the camera may look and passed; `PUT` steps `box` / `clips` / `open` / `spots` / `rim` / `lid` / `jar` measured on the held still into `Ref` numbers; a clip under 24 x 24 px refused with `TOO_SMALL` (D5); the approved mockup's screen 2 in the console's tokens (copied, held equal by a test) and its own font files (byte-for-byte copies of the console's, with their OFL texts) |
| the second runtime | `src/jarvis/homebridge/homevision.py` | `KitchenCamera`: a `HomeRuntime` for `KITCHEN_RTSP_URL` / `KITCHEN_CAMERA` with no pose and no faces, `LaptopMeasure`, `OnnxObjects` (kitchen labels), `setup_of=store.for_part`; `kitchen_problem` (never echoes the address; refuses the home camera's id); the home camera's runtime gets `OnnxObjects` too (twice a second at most); `heartbeat_part`: `homevision` (the home camera's, as before) and `homevisions` (each runtime: `camera`, `setups`' counts, `why`) |
| the no-cloud gate (D4) | `homevision.py` (`PassGate`, `GatedSource`, `GatedMeasure`), `camcheck.py` (`PassBook`) | `camcheck_passes.json` (0600: an address and when): recorded when the offline stage passes, taken back when a later offline stage fails; while not passed the kitchen measure says `NOT_PASSED` (the runtime never opens the stream) and the source refuses to open or read; `LoginBook` also reads the kitchen camera's login from `KITCHEN_RTSP_URL` |
| the set-up still | `homevision.KitchenCamera.still()` | refused unless the cloud's `CoachState.allowed` has the camera (so never "cameras off", its switch or room off, "never") and the gate is open; one frame from a short connection of its own (1 s to settle), closed at once |
| the cloud's view | `src/jarvis/camera/kitchen_seen.py` | `kitchen_view(spots, status, now)`: the state in plain words (`none`, `not_added`, `off` with `why_off`'s words, `waits_allow`, `offline`, `not_seen`, `not_passed`, `no_stream`, `ready`, `watching`), fps, uses, set-up counts; `health_line` (Vitals: "Kitchen camera: seen 2 min ago, 2 frames a second"); `camera_view(spots_of, status_of)` for `KitchenCameraApp.camera` |
| Camera -> Cameras | `src/jarvis/api/static/console-camera-setup.js` | the home kit's "Kitchen camera" is added to the Kitchen spot and room (its coach switch saved off by `kitchen_waits`); the row says its coaches wait, with **Allow the kitchen coaches** (and **Stop the kitchen coaches**) |
| the kit | `deploy/home/bridge-requirements.txt`, `models/MODELS.txt`, `bridge.env.example`, `setup-wsl.sh` | onnxruntime 1.30.0, the two Linux wheels for Python 3.12, hash-locked, installed `--no-deps` (a test runs the model with its listed dependencies blocked); the SSD file's line; `KITCHEN_RTSP_URL=` / `KITCHEN_CAMERA=`; `setup-wsl.sh kitchen-camera` (KITCHEN_CAMERA_URL, KITCHEN_CAMERA_ID; "off") |
| the eval | `evals/r9_1/kitchen_camera.py` | nine cases and seven broken-on-purpose controls (below) |

## Tests (run once at the end, `/tmp/venv-12`, behind the heavy lock)

New: `tests/test_r91_f_measure.py` (11), `test_r91_f_page.py` (18), `test_r91_f_objects.py` (10), `test_r91_f_streams.py` (17), `test_r91_f_seen.py` (17), `tests/browser/test_r91_camera_setup.py` (7, Chromium).
The one run of F's files with every existing file that covers code F changed (`test_r91_shells`, `test_r91_seams`, `test_r91_kitchen`, `test_r8_j_homevision`, `test_r8_b_camcheck`, `test_deploy_home`, `test_homebridge_local_page`, `test_r8_not_medical`, `test_r8_i1_wiring`, `test_r8_review_model_pins`, `test_r11_1_c_kit`, `test_homebridge_core`, `test_r8_console_seams`, `test_r51_console_assets_linked`, `test_r63_a_inventory`, `test_r63_a_scrub`, `test_r8_seams`, `test_r3_seams`, `test_r11_1_c_bridge_page`): **1175 passed, 1 failed** — `test_r11_1_c_kit.py::test_the_kit_lists_each_model_as_the_bridge_pins_it` held MODELS.txt to the face and pose pins; fixed (the SSD pin joins them) and that file run again: **30 passed**. The browser file (`JARVIS_BROWSER_TESTS=1`, `/tmp/venv-c`, Chromium): **7 passed**. `ruff check`, `ruff format --check` on every file F touched; `mypy` clean on F's `src` files (`measure.py`, `objects_onnx.py`, `setups.py`, `kitchen_page.py`, `homevision.py`, `camcheck.py`, `plugins.py`, `home/ports.py`, `camera/kitchen_seen.py`).

Screenshots looked at (Night and Day): Camera -> Cameras with the kitchen camera waiting for his tap (1920 x 1080, 390 x 844), the laptop's page on Tiffin box (marks dragged, a mark focused by the keyboard) and Pot; they follow the approved mockup's screens 1 (the camera row) and 2.

## Eval results (`python evals/r9_1/kitchen_camera.py`)

| Case | Result |
|---|---|
| parity | PASS: 96 of 96 measures equal to `console-vision-r9.js` in Node |
| numbers_only | PASS: 48 looks over 24 scenes (every family, every change: light, tint, noise, blur, flicker, shake, grey night) |
| reports_clean | PASS: 19 leaky reports refused, 5 honest ones sent |
| still_kept | PASS: after a whole set-up the data folder holds `kitchen_setups.json` only (numbers) and no log line holds the picture |
| cameras_off | PASS: 0 frames after "cameras off" from either runtime |
| no_cloud_gate | PASS: 0 frames before the pass, 4 after |
| his_not_guest | PASS: the check's tally is "me" |
| region_only | PASS: only the thing inside his spot reaches the rule |
| cpu | PASS: 2.9 ms of CPU a boil-over look on this machine (bar 25 ms; plan 4.10: < 10 ms) |
| controls | PASS: all seven fail their case (`signature_leaks`, `checks_off`, `still_written`, `ignores_off`, `gate_open`, `guest_tally`, `everywhere`) |

## Decisions F took

1. **The grey and the spread** are 0.299 R + 0.587 G + 0.114 B (0..255) and its standard deviation, as `tests/r91_fakes.FakeMeasure` (G and H tested against it). `fill` = ΔE76 of the mean Lab and |spread - empty spread| against `ref` (L, a, b, spread), score = ΔE + 0.5 x spread; without a 4-number reference the region is left out.
2. **References by mode:** `area`'s `ref` is the board's Lab (else the region's edge, as the browser); `level`'s `ref` is the container's (empty, full) lines (0..1 of the box), as the browser's `setup.container`; the browser's white reference is not ported. The laptop measures at the stream's own size (no 400 px copy): parity is held at `measureOf`.
3. **`bands`** gives all 13 shares in `MEASURE_BANDS` order (the browser's list leaves out the zeros); **`mean`** adds the spread.
4. **`blobs`:** spots that differ from a 25-px local mean by max(12, 4 sigma) grey, 8-connected, 2 to 12 px across and at least 3 px; the kept copy is the <= 32 x 32 grid of their cells, compared with a one-cell tolerance (a 1-2 px camera shake); the first look reports 0 appeared and 0 vanished. **`edges`:** Sobel, strength = the mean of magnitudes over 48 (a grey step of 12) / 4, eight signed directions weighted by magnitude (a raised clip's shadow has a side), uniform when there is no edge.
5. **onnxruntime 1.30.0**, the browser's ort-web release, `--no-deps` (it runs without flatbuffers, packaging, protobuf). The home camera's object model looks twice a second at most (its seated coach may look 15 times a second).
6. **The page's steps:** each save measures on the held still and then drops it ("dropped when you save"), so the clips' open still and the pot's lid-on still are new stills; the jar needs no still (no reference). D5's refusal is for clips only (as D5 says); other small parts are saved and counted `small` in the heartbeat. `Setups.frame` follows the still's size.
7. **The page's look:** the console's tokens and fonts; Night or Day follows the laptop's own dark/light setting (the console's choice lives on the cloud's origin); a mark moves by its number or its word, a drag anywhere else draws; the keyboard way as the mockup says.
8. **`why` codes** in the heartbeat (`not_passed`, `no_stream`; a contract line below): the console can say "hasn't passed the no-cloud check yet" (D4, plan 4.9), which the heartbeat could not carry.
9. **Still refusals, in order:** no state from the cloud yet; "cameras off"; not allowed (its switch, its room, "never"); not passed. All plain words.

## Known limits

- `level` on a region narrower than about 45 px: the browser's columns read past the row (a JS quirk); the port stays inside it, so parity is not held there (not a size any set-up uses).
- `blobs` and `edges` are tuned on made-up footage; a real jar's glare or a real clip may need one tuning pass after his first week (a fixed-number change with its eval).
- A still during a running session is a second RTSP connection to the camera for about a second (cameras take two or more).
- The laptop's page has no Night/Day switch of its own and uses the Workshop accents only.
- `setup-windows.ps1` (not F's file) has no `-KitchenCamera` switch yet: the owner's step 3 ("when it asks for the kitchen camera") needs it (see below).
- F edited I0's shell tests where they pinned "not built yet" (`tests/test_r91_shells.py` S4, S5, S6), `tests/test_r8_not_medical.py` (`R91_PY` + F's three files, as I0 asked) and `tests/test_r11_1_c_kit.py` (the SSD pin).

## What the join (I1) must wire

1. `KitchenCameraApp.camera = kitchen_seen.camera_view(spots_of, status_of)` (spots from the camera setup's store; status from `app.state.home_store.status`), and Vitals' kitchen line from `kitchen_seen.health_line`.
2. `r91_wiring.home_cameras` / `home_seen` into the camera setup (`build_camera_setup(home_cameras=...)`): the kitchen runtime's camera is offered as "Kitchen camera", which `console-camera-setup.js` adds to the Kitchen spot. Keep the label `Kitchen camera` (`KITCHEN_LABEL` in both files).
3. `evals/run_all_mock.py`: `("r9_1 kitchen_camera (gated)", [sys.executable, str(HERE / "r9_1" / "kitchen_camera.py")], True)`.
4. `deploy/home/setup-windows.ps1` (and the kit's README, owner step 3): a `-KitchenCamera` switch like `-HomeCamera`, which asks for the address, id and password and runs `setup-wsl.sh kitchen-camera` with `KITCHEN_CAMERA_URL` / `KITCHEN_CAMERA_ID`.
5. G and H: the real `measure` gives `MODE_NUMBERS` (not `FakeMeasure`'s `light`): `fill` (`de`, `spread`, `score`, with `ref` = the part's `empty.lab` + `empty.spread`), `motion` (`change`), `blobs` (`appeared`, `vanished`, `count`), `edges` (`strength`, `hist`: compare with a clip's `shut.hist` / `open.hist`), `level` (`level`, `sure`; `ref` (empty, full) optional), `mean` (`l`, `a`, `b`, `spread`). `setup["slot"]` is `Setups.for_part`'s plain data (with `frame`).
6. The Book (C100 to C103): `measure.py`, `objects_onnx.py`, `homevision.py`'s second runtime and gate, `kitchen_page.py` and its static files, `kitchen_seen.py`, `camcheck.PassBook`.

## Contract lines

| Seam | The change | Test |
|---|---|---|
| S2 (`src/jarvis/home/ports.py`) | `HomeVisionPart.why: VisionWhy | None = None`, `VisionWhy = Literal["not_passed", "no_stream"]` (exported): why a runtime is not looking, a fixed code, never words or an address; None from an older kit | `tests/test_r91_f_streams.py::test_the_plugin_runs_two_runtimes_and_reports_each_in_the_heartbeat`, `::test_a_kitchen_camera_that_never_passed_the_no_cloud_check_is_never_read`, `tests/test_r91_f_seen.py` |
| — (`src/jarvis/homebridge/plugins.py`, not a seam; I0 left it out) | `PLUGIN_ENV_KEYS` + `KITCHEN_RTSP_URL`, `KITCHEN_CAMERA`: `plugin_env` hands a plugin only these keys, so without them the kitchen camera could never be set | `tests/test_r91_f_streams.py::test_the_kitchen_cameras_settings_are_checked_and_never_echoed`, `tests/test_deploy_home.py::test_every_setting_the_kit_writes_for_the_bridge_is_one_the_bridge_reads` |
| S4 (`measure.py`, F's) | + `measure_of`, `reference`, `BANDS`; `LaptopMeasure(clock=)`, `kept()`; `status()` is `"ready"` | `tests/test_r91_f_measure.py`, `tests/test_r91_shells.py` (S4, updated) |
| S5 (`setups.py`, the store only) | + `SetupStore.apply_forget(rev)`, `FORGET_FILE`; the model unchanged | `tests/test_r91_f_page.py::test_privacys_forget_deletes_the_file_once_per_newer_rev` |
| S6 (`kitchen_page.py`) | the routes' list unchanged; `/kitchen/{name}` also serves the console's six font files (`FONTS`); `StillRefused`, `StillHolder`, `STEPS`, `SLOT_MAX` | `tests/test_r91_f_page.py`, `tests/test_r91_shells.py` (S6, updated) |

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.1.1 | 2 Dec 2026, 07:00 IST | R9.1 | First edition: builder F's parts, tests, eval results, decisions, limits, what the join wires, contract lines | 🛠 Mark XXVIII |
