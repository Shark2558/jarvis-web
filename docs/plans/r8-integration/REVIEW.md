Version v8.0.1 · 30 Nov 2026, 14:20 IST · Release R8 · Status: Current · Owner: 🛠 Mark XXVI

# R8 "Vision core & your desk camera": the combined security and code review

Branch `r8-review`, from `e77214fe0` (r8-i1 + r8-k + the Book). One reviewer with a fresh context
read the release (`git diff origin/main...HEAD`: 425 files, `src/jarvis/coach/**`,
`coach/home/**`, `camera/**`, `homebridge/{homevision,camcheck,activitywatch}.py`,
`api/{coach,coach_day,camera_spots,r8_wiring}.py`, `vitals/own.py`, the console's `console-coach-*`,
`console-camera*`, `console-vision*`, `console-dock*` modules, the workflow, `deploy/home/**`, the
Book), against the plan `docs/plans/r8-vision.md` (D1–D13 final), `I0-SEAMS.md`, `ROWS.md`,
`I1-NOTES.md` and `K-PLAN.md`. Security first, then correctness, then quality. Every finding fixed
here has a test written red first; then the one final check pass (section 4).

## 1. Findings

No CRITICAL. Counts: **3 HIGH** (3 fixed), **5 MEDIUM** (5 fixed), **9 LOW** (3 fixed, 6 left
with the reason). The brief's nine must-fix items: 1 G36 → row 1; 2 G44 → row 3; 3 camera Vitals →
row 4; 4 posture nudges → "checked and sound" below; 5 the Book's number check → row 8; 6 `aspect`
→ row 2; 7 C's visual gate → row 9; 8 the workbook → section 2; 9 model pins → row 13.

| # | Severity | Where (base `e77214fe0`) | What | Fix | Test |
|---|---|---|---|---|---|
| 1 | HIGH | `coach/home/runtime.py:583` (`_name`), `home/ports.py:418` (`CoachState`) | **G36.** On the home camera "me" was only "a body that came into view alone and is nobody else". Once he enrolled his own face, the laptop named him by his `fp_` id: his results went to "people you enrolled", "track me" followed a stranger who walked in alone, and his posture nudge (sent for `who` "me" only) never came again | "Me" is his enrolled face. The coach's target document keeps `me` (his own enrolled, consented face's id; `TargetStore.me`, `set_me`, `read`); `GET` / `PUT /v1/coach/me` set it by name through Faces' consent registry (`FacesLookup.name_of`, `choices`); `CoachState.me` rides the state push; the laptop reports that face as "me" and keeps the lone-body rule only while `me` is unset (`HomeRuntime._as_who`), and a target of his own id is "me"; the cloud does the same for a report sent before the laptop knew (`Wanted.as_me`), so his nudge comes and nobody else's. Camera → Desk → On the home camera: **Your face** (a select of enrolled, consented names, as text only: a test plants `<b>Bo</b>`) | `test_r8_review_me_face.py` (13), browser `test_r8_desk_pane.py::test_review_*` (3) |
| 2 | HIGH | `console-coach-handrehab.js:53`, `-breath.js:67`, `-reaction.js:39`, `-reach.js:49` | **`aspect` (must-fix 6).** The four webcam coaches mixed x and y without the Result's `aspect`. Through a 16:9 webcam hand rehab read a range of motion of 131.5° for a true 116.8° (row 268 allows 10°), a hand 0.124 of the frame's height from a circle counted as a touch, reach's thresholds and cup margin were wider across than down | Each passes `r.aspect` (`dist(a, b, aspect)`); geometry's new `aspectOf(r)` for rehab's 3D bends (x and z, MediaPipe's z being on x's scale); reach's cup margin through the aspect. Water compares boxes one axis at a time: unchanged. The home rules (posture, seated, bp-posture) already used it. S20 contract line | `test_r8_review_aspect.py` (10: the same scene through a square and a 16:9 frame) |
| 3 | HIGH | `tests/test_telegram_tool_guard.py:162` (`linked_gateway`) | **G44.** `tests/test_r14_skill_coverage.py` failed: the fullest registry never built R8's tool, so the catalogue's `coach_*` pattern matched nothing (CI red) | The fixture builds R8's tool through the real wiring (`wire_r8`, `coach_tools`); `coach_results` is filed under Health & Wellbeing and private on Telegram | `test_r14_skill_coverage.py`, `test_telegram_tool_guard.py` (60) |
| 4 | MEDIUM | `vitals/service.py:204`, `vitals/own.py` | **Camera Vitals (must-fix 3), decided:** a camera turning amber (switched on, unseen 24 h, or never seen) showed amber AND sent a `vitals_warn`: the per-camera ids (`camera_<id>`) were not in the quiet set. A camera nobody used today is normal; the alert was noise | `Own.is_quiet` matches the camera items by prefix (`QUIET_PREFIXES`); `check_and_alert` uses it. The board still shows amber; every other item alerts as before | `test_r8_review_vitals_cameras.py` (3) |
| 5 | MEDIUM | `api/coach.py:65`, `api/camera_spots.py:76` | The R8 write routes had only the app-wide limit, unlike every other panel's changes; the no-cloud check makes the home laptop probe a camera on each call | Per-owner buckets (`write_limit`): the coaches' writes 60 a minute, camera setup's changes 30, the camera check 6; past one, 429 `{error: rate_limited, detail}` with Retry-After (`limited_answer`, in `install_r8_routes`). Reads are left to the app-wide limit | `test_r8_review_limits.py` (3) |
| 6 | MEDIUM | `coach/tools.py:69` | Health safety: `coach_results` handed the brain a confirmed blood-pressure reading as bare numbers, although its own contract says "only with the published category and its source", leaving the model to categorise or diagnose | Each reading carries `shown` (`bp.reading_view`): above 180/120 the AHA's steps first (112 named), the category line with its source, the not-medical note | `test_r8_review_bp_tool.py` (3) |
| 7 | MEDIUM | `api/r8_wiring.py:131` (`CoachSwitches.read`) | Cost: each home coach report read B's switches and the target document twice (HomeLive's check, then the nudge's): at the laptop's view cap (20 a minute) a day at the desk came to about 38,000 Firestore reads, about 58,000 with row 1's `me` (the free tier is 50,000) | One read serves the reports of `SWITCHES_TTL_S` (10 s); every change on this server reads afresh through `push`; `TargetStore.read` gives the target and `me` in one read | `test_r8_review_me_face.py::test_review_reports_reuse_one_switch_read_*` |
| 8 | MEDIUM | `buildbook/writer/checks.py:205` | **The Book's number check (must-fix 5).** The pack's release words were taken out of a page as substrings, so while the release is R8 "R8.1" became " .1" and failed as a typed number | Release words are matched as whole tokens (`_whole`); "R8.1" is a label; a number glued to a release word still fails | `test_r8_review_book_numbers.py` (4) |
| 9 | LOW | `tests/browser/test_r8_desk_pane.py:381` | **C's visual gate (must-fix 7)** failed only with `JARVIS_SHOTS_DIR` set (also on the base): the screenshot step scrolled to the first `.r8-add`, which is in B's hidden Cameras pane | Scoped to the visible pane. The Desk screens in `screens/c/` refreshed (all 12 now; two were missing) | the gate with screenshots: 4 passed |
| 10 | LOW | `docs/architecture/JARVIS-Architecture.md` (C87) | `scripts/arch_coverage.py` (CI's docs job) failed: builder K's `console-coach-bpcard.js` was named by no card (K arrived after the cards were written) | C87 names it and its test; the guide (v8.0.2) also follows rows 1, 2 and 4 (C85, C87, C88, C89); three pages restamped | `arch_coverage.py`: OK |
| 11 | LOW | `tests/test_r11_1_b_guard.py:105` | The whole suite found `test_every_gateway_tool_verb_is_an_action_word` red on the joined tree (the real app registers `coach_results`; I1 ran only the touched files): "coach" was neither an action word nor a known tool noun | "coach" classified as a noun, like "vision" | the test: green |
| 12 | LOW | `coach/target.py:114`, Privacy | `coach_target/{uid}` (a kind, and now his face's `fp_` id) has no Privacy row | **Left**: ids only, never a name or a picture; the Faces row deletes the person the id names. A row (view, delete) is a small R8.1 item if he wants it listed | — |
| 13 | LOW | `vendor/vision/r8-1/MANIFEST.json`, `console-vision-r8.js:29`, `coach/home/engines.py:68` | **Model pins (must-fix 9)** are empty | **Left as asked** (the Workshop pins them from the PR's `vision-models` run). Verified refused, never loaded, on every side: the server says hands not installed, the browser never makes an unpinned hand or full pose model (full falls back to lite), the laptop loads no file under an empty pin | `test_r8_review_model_pins.py` (5) |
| 14 | LOW | `coach/tools.py:32` | The tool reads at most `KEEP_DAYS` (90) days while `coach_keep_days` may be set to 365 | **Left**: the default keeps 90; a longer setting is read in Privacy's export. One line for R8.1 if he sets it longer | — |
| 15 | LOW | `console-coach-water.js:29, 41` | Water's margins are fractions of each side | **Left by design**: boxes compared one axis at a time (row 2) | — |
| 16 | LOW | `coach/people.py:163` (`merge`) | Results kept under his `fp_` id before he picks his face stay under "people you enrolled"; a merge takes guests only | **Left**: Privacy exports and deletes them; few exist (no home camera before 3 Dec) | — |
| 17 | LOW | `api/coach.py:220` | `DELETE /v1/coach/people/{who}` still answers 501 | **Left** (I1's known limit): Privacy's three rows delete a person's or every guest's results with the passkey | — |

**Checked and sound (no finding):** posture nudges go only to "me" (must-fix 4): the one path is
Home's webhook → `CoachReports` → `on_report`, each gated on `who == "me"`, the home camera's
only (posture's source is `home`); with row 1, "me" is his enrolled face (a guest, an enrolled
person or a stranger alone in view after he picked his face never nudges; tested). No picture,
frame, point or box leaves a device or is kept (the runtime's `needles`, `clean_view`,
`clean_tally`; the R7 guard on every `console-coach-*.js`; the BP card posts numbers only after
Confirm). The camera's RTSP address and password stay in `bridge.env` on the laptop, FFmpeg's own
logging is off, `SourceDown` carries fixed codes, the camera check's login stays on the laptop
and `CheckView` refuses anything but pass/fail and the piece. Stream addresses are private-range
only (`rtsp_url_ok`: RFC 1918 or fc00::/7; the check: RFC 1918 IPv4 literals, the camera's
returned hosts replaced by the typed address, no redirects, DOCTYPE refused before XML parsing).
Kept tallies, people, routines and spots are sealed (`coach`, `vision` purposes); no keyring → off,
never in clear. Consent: a name becomes a person only through one enrolled, consented Faces entry;
the laptop compares faces with consented named groups only, read-only. "Cameras off" (D11): the
door reads the switches at start, every 60 s and on change; the home runtime closes its stream at
once; the arm state is read, never changed (tested). Model files load only pinned (row 13). Every
new route is behind `require_auth` (CSRF header for cookie writes) and `current_user`. The console
modules write text only (no `innerHTML` in any new module). Nothing outside `jarvis.llm` imports a
vendor SDK (MediaPipe and OpenCV load through `importlib` on the laptop). No new secret, key or
account. Health safety: only `BpConfirm` with `confirmed: true` is stored; above 180/120 the AHA's
own steps first, 112 and the source named, on the card, the saved card and now the brain's tool;
the digits reader refuses a line below 0.8 (`SURE`) with `CANT_READ`; the not-medical test stays
green (category names are the published table's own).

## 2. The workbook's success checks that conflict with D6 / D11 (must-fix 8, for the Workshop)

The workbook is not in this repository. The code follows the owner's later decisions; these two
rows' "Your one check" (ROWS.md, verbatim from v13.1.10) need his new wording:

| Row | Workbook check | The owner's decision the code follows | Suggested wording for him to confirm |
|---|---|---|---|
| 184 | "A family member in frame leaves no record." | D6 final (28 Nov, 04:33 IST): "Keep everything and save the results." A family member is saved as counts, times and scores under their name (enrolled with consent) or as a session's "Guest N"; never a picture | "A family member in frame is kept only as counts and times, under their name or as a guest, never a picture, and can be viewed, exported and deleted in Privacy." |
| 217 | "'Jarvis, cameras off' turns every camera light off." | D11: "cameras off" stops every camera's looking and never disarms the burglar alarm; the webcam's and phone's tracks stop (their lights go off), the home camera's coaches stop on the laptop, but Frigate keeps its stream while the alarm is armed, so the home camera's own light may stay on | "'Jarvis, cameras off' stops every camera's looking (the webcam's and the phone's lights go off); the home camera keeps only the burglar alarm while it is armed." |

## 3. Contract lines and the Book

`I0-SEAMS.md` v8.0.4: S20 (`aspectOf`), S24 / S25 / S9 (`CoachState.me`, `TargetStore.me`,
`set_me`, `read`, `PeopleLookup.name_of` / `choices`, `/v1/coach/me`). The Book: 19 pages and 2
narrations cited code the fixes changed; each was read against the change and its untrue sentences
fixed (C55, C85, C86, C87, C88, C89, `pg_module_coach`, narrations `module_vitals`, `module_coach`)
before stamping; the rest still read true and were restamped as they are (C02, C38, C57, C80,
chapter What, modules Book and Voice, the Camera screen, the Anthropic, Firestore, Gemini and
Telegram pages). No stamp was refused.

## 4. The one final check pass (head after the fixes)

Run once, on Python 3.12, after the fixes (head `71f4e64d0` for the suite; the two red items it
found were fixed and their files re-run).

| Check | Result |
|---|---|
| Unit suite, whole, with coverage (`/tmp/venv-12`, under the heavy lock, 42 min 41 s) | **21,994 passed, 2 failed, 172 skipped**. The two: `test_arch_coverage.py::test_the_real_guide_passes` (row 10, fixed while the suite ran) and `test_r11_1_b_guard.py::test_every_gateway_tool_verb_is_an_action_word` (row 11); both base failures of the joined tree; both files re-run after the fixes: **75 passed** |
| Coverage (`--cov=jarvis`) | **95.14 %** of 112,927 statements; `scripts/coverage_floor.py`: floor 95 %, passes; ECC target 80 % |
| `ruff check src tests evals` | clean |
| `mypy src` | 1 error, the baseline (`memory/redis_store.py:67`, the installed redis stubs), nothing new |
| Mock evals (`evals/run_all_mock.py`) | **ALL MOCK EVALS: PASS**: 23 gated suites 1,173 of 1,173 cases (each negative control fails its suite as it must), the calls-language suites 5 of 5, wake word, the phase-0 plumbing |
| `evals/r8/run.py --mock` | **41 / 41**, the negative control fails the suite |
| `scripts/check_doc_versions.py` | all 50 documents have their version line and change log |
| `scripts/arch_coverage.py` | OK: 73 packages and modules, 172 console modules, 2 Scheduler jobs, 36 outside services, 142 collections |
| `pages --check`, `--narration-check` (strict) | **178 pages, 28 narrations, 0 problems** |
| `python -m jarvis.buildbook.gen --check` | R8, 178 pages written, two builds byte-identical |
| R8 browser files (`JARVIS_BROWSER_TESTS=1`, `/tmp/venv-c`, `tests/browser/test_r8*`: camera setup, desk pane, dock edit, the BP card) | **49 passed** (8 min 22 s), the review's three new tests and the desk gate with screenshots among them |
| Screens (`screens/`) | looked at: the Desk pane at both sizes and surfaces (`c/`, all 12 refreshed), the face row (`review/`, wide Night, phone Day), the BP card's severe confirm and saved states (`k/`: the AHA's steps first, 112 and the source named, "Nothing is kept until you confirm"), the camera check (`b/`), the bar's edit mode (`I/`) |

## 5. Left for the owner and the Workshop

1. **Pick his face once** (after 3 Dec, with the Imou): enrol his face in Faces with his own
   consent, then Camera → Desk → On the home camera → **Your face** → his name. Until then the
   person alone in view is taken to be him (I1-NOTES owner step 4 gains this tap).
2. **Model pins**: run `vision-models` on the R8 pull request, pin both manifests, `POSE_MODELS`
   and `MODELS.txt`, then `python scripts/vision_assets.py sums`.
3. **Workbook rows 184 and 217**: his wording (section 2).
4. **R8.1's review**: its 20 workout modules are stubs here; each must pass `r.aspect` as row 2
   does (`aspectOf` for 3D work).

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v8.0.1 | 30 Nov 2026, 14:20 IST | R8 | First edition: 17 findings (3 HIGH, 5 MEDIUM, 9 LOW; 11 fixed, each with a test), the nine must-fix items, the workbook rows for the Workshop, the contract lines and Book restamps, the final check pass | 🛠 Mark XXVI |
