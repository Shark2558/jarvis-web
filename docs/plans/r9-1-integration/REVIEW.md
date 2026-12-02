Version v9.1.1 · 2 Dec 2026, 12:09 IST · Release R9.1 · Status: Draft · Owner: 🛠 Mark XXVIII

# R9.1 "Your kitchen camera": the combined security and code review

Branch `r9-1-review`, from `47ff018` (R9.1's final `r9-1-book` head: I0, builders E, F, G and H,
the I1 join and the Book). One reviewer with a fresh context read `git diff origin/main...HEAD`
(base `50a268a`, v9.0.0: 246 files; the mockup branch is not in it) against the plan
`docs/plans/r9-1-kitchen-camera.md` v9.1.3 (section 6, privacy and safety, is the bar),
`I0-SEAMS.md`, `ROWS.md` (the workbook's exit checks), `BUILDER-E.md` to `BUILDER-H.md`,
`I1-NOTES.md`, `BOOK-LIST.md` and R9's review for the form. Security first, then correctness, then
quality. Every finding fixed here has a test written red first; then the one final check pass
(section 4).

**Verdict:** approve after the fixes below. No CRITICAL. **1 HIGH** (the D11 gate read its own
tuning scenes: on held-out scenes visual cooking steps miss the bar, so they ship voice-guided),
**1 MEDIUM** (G89: the heartbeat's kitchen parts kept unsealed), **6 LOW fixed** (one of them the
release's own pin the final pass found) and **8 LOW left**
with their reasons.

## 1. Findings

| # | Severity | Where (base `47ff018`) | What | Fix | Test (red first) |
|---|---|---|---|---|---|
| 1 | HIGH | `evals/r9_1/cook_steps.py` (`RECORDED`, `_recipes`), `src/jarvis/coach/home/cook_steps.py:52` (`VISUAL`), `tests/fixtures/r9_1/cook_scenes.py` (`recipes`) | **The D11 gate was measured on the scenes its thresholds were tuned on.** Builder H tuned the cooking-step thresholds on `recipes()` (seeds 5 to 58, every recipe × I0's six looks; BUILDER-H.md: "tuned on the fixtures") and the gate's F1 (0.815, against a bar of 0.8) is the same scenes' F1, re-run identically at the join. The review ran the same rule, on F's `LaptopMeasure`, on the same recipes and looks with seeds never used to tune: **0.772** (base 1005: 49 seen, 6 wrong, 23 missed) and **0.778** (base 2005: 49, 5, 23), **0.775** together. Prompts (worst 1.1 s on the laptop, 4.1 s on the screen) and safety (0 misread) still pass. So visual step-watching shipped on an in-sample number and does not meet the bar | The eval's gate is F1 on **held-out scenes** (`HELD_OUT_BASES = (1005, 2005)`); the tuned scenes' F1 is reported as `events_tuned` and never gates (the `any_motion` control runs there, where the rule passes); the eval prints its gate first and a below-bar case as "BELOW (voice-guided, D11)". `RECORDED` is `{visual: False, f1_held_out: 0.775, f1_tuned: 0.815, ...}` and `VISUAL = False`: **cooking steps go step by step on "Jarvis, next" and the screen says "Watching the pot isn't reliable enough yet, …"** (D11's own fallback; the workbook's row 246: "If it isn't reliable, cooking stays voice-guided"). Boil-over watch still runs beside it. The smoke run, three pins and the guide's and Book's C102 follow | `tests/test_r91_h_steps.py::test_the_gate_is_measured_on_held_out_scenes_its_thresholds_were_never_tuned_on` (red: no held-out scenes); `::test_visual_is_the_gates_recorded_answer`; `tests/test_r91_runtime.py`, `test_r91_i1_parts.py`, `test_r91_i1_join.py` (the pins move to False); `tests/browser/test_r91_i1_smoke.py` (a recipe with camera steps is voice-guided, "Jarvis, next" twice, never undone by the laptop) |
| 2 | MEDIUM | `src/jarvis/home/store.py` (`seen`, `status`) | **G89, found by the design-document pass, holds.** The home heartbeat's `homevision` and `homevisions` parts were kept in the `home` document's clear `parts`: each runtime's camera id and frames a second, **the kitchen coaches running now** (when he cooks, when a batter ferments overnight) and the kitchen set-ups' counts. That is the same personal activity the sealed `kitchen_camera` document holds (sessions under `kitchen`) and what Privacy's "Kitchen set-ups" row lists as his, mirrored in clear (R8's desk part already did the same with the desk coaches) | The two parts are sealed under the `home` key (`vision`, AAD `home/vision/{uid}/v1`) at each heartbeat write and opened in `status()`, so every reader (Camera → Cameras, Vitals, the kitchen camera's view, Privacy's counts) gets them unchanged; an older clear document still reads; a seal that won't open drops only those parts (the link still reads); the same heartbeat again is not a write | `tests/test_r91_review.py::test_g89_the_camera_runtimes_heartbeat_parts_are_sealed_never_in_clear`, `::test_g89_the_same_heartbeat_again_is_not_a_change_and_a_new_one_reseals` (red: 2 failed), `::test_g89_an_older_clear_document_reads_and_a_bad_seal_drops_only_the_vision`; the 23 home-store test files (251 passed) |
| 3 | LOW | `evals/r9_1/packing.py`, `evals/r9_1/prep.py` (`recall`) | The recall cases named the gated number `recall` and the ungated one `recall_with_glare` / `recall_every_picture`: the printed result did not say plainly which number gates (the brief's item 6) | `recall_case` with `RECALL_GATE` (the gate's words), printed first; the keys `recall_clear_pictures_gated` and `recall_every_picture_not_gated`. The decision is section 2 | `tests/test_r91_review.py::test_the_tiffin_recall_case_names_the_clear_picture_number_as_the_gate`, `::test_the_prep_recall_case_names_the_clear_picture_number_as_the_gate` |
| 4 | LOW | `src/jarvis/api/static/console-camera-panel.js:226` (`paintMeta`) | The Camera panel's header said "Off" (this device's own camera) while the Kitchen camera section showed live results from the home laptop; the approved mockups (1 and 4) say "Kitchen camera on" there. Confusing, not a privacy fault: the section's own row says "Camera on" | The section tells the panel when the kitchen camera starts and stops looking (`jarvis:kitchen-looking`, once a change, off when the section closes); the header says "Kitchen camera on" then, unless this device's camera is live ("On"). Words only, no new style; the panel stays inside its 483-line pin | `tests/test_r7_b_dom.py::test_the_header_says_kitchen_camera_on_while_it_looks_and_this_device_is_off`; `tests/test_r91_e_part.py::test_the_section_tells_the_panel_when_the_kitchen_camera_starts_and_stops_looking` |
| 5 | LOW | `tests/test_r8_not_medical.py` | The not-medical and cooking-verdict scan held R9.1's coaches, modules and the laptop's page, not R9.1's other owner-facing words: Helpers' tiffin lists and step tags, Camera setup's Kitchen spot and coach switch, the boil-over alert's name, the Book's cards C100 to C103, the home kit's README section | The scan reaches them (0 hits; R11's pantry hint is its named exception, as in R9) | `::test_r91s_words_beyond_the_coaches_pass_the_kitchen_scan_and_never_give_a_verdict` (red: the list did not exist) |
| 6 | LOW | `src/jarvis/homebridge/local_page.py:163` (`guard`) | A request to the kitchen page from another Host (DNS rebinding) was told "Open this page as http://localhost:8098/faces." | It names `/kitchen` for the kitchen page | `tests/test_r91_review.py::test_a_refused_host_on_the_kitchen_page_names_the_kitchen_page` |
| 7 | LOW | `docs/architecture/JARVIS-Architecture.md` C84 to C99 | The Book writer's note: C96 to C99 said R9 "not yet deployed" (live since 2 Dec 2026, 01:26 IST); C84 to C95 said the same of R8 and R8.1 (live since 1 Dec 2026) | The words, the guide v9.1.2; the planned chapter restamped against it | `pages --check` (section 4) |
| 8 | LOW | `src/jarvis/api/r91_wiring.py` (`wanted_of`, `coach_part`) | I0's seam functions are used only by their own tests; the join sends `kitchen_wanted` | **Left**: I0's tested reference for the coach part (`tests/test_r91_kitchen.py`); removing them moves the seam's tests, nothing else | — |
| 9 | LOW | `src/jarvis/homebridge/local_page.py` (`Sessions`) | The Faces and kitchen pages share one session store (4 sessions, one wrong-code lock): a kitchen sign-in can end the oldest Faces session | **Left**: one owner, one code, one laptop; the cookies are bound to their own paths (`/faces`, `/kitchen`), `HttpOnly`, `SameSite=strict` | — |
| 10 | LOW | `src/jarvis/homebridge/kitchen_page.py` (`put_setup`, `forget_setup`) | A bad `kind` or `slot` in the path gets FastAPI's own 422 body on the laptop page; `forget_setup` reads and writes the small 0600 file on the event loop | **Left**: the page's own script never sends one; the Faces routes are the same; the file is a few KB | — |
| 11 | LOW | `src/jarvis/api/r91_join.py:174` (`_doc`) | A kitchen document unreadable after a good read logs without the error's class | **Left**: it uses the last read on purpose (I1: a running boil-over watch never stops on a blip); a first read still raises | — |
| 12 | LOW | `src/jarvis/api/console.py`, `scripts/docs/adds_traceability.py` | `ruff format --check` would reformat them | **Left**: both are unformatted on main too (compact tables); CI runs `ruff check`, clean | — |
| 13 | LOW | `src/jarvis/buildbook/book/narration/module_coach.md` | The coach module's narration now runs about 37 minutes (the Book writer's note) | **Left**: the Book's tooling keeps one narration per module page, so a split is a new page and narration, the Book writer's call | — |
| 14 | LOW | `src/jarvis/homebridge/homevision.py` (`KitchenCamera.still`) | The set-up still opens a second RTSP connection while a session may be streaming (known G96) | **Left**: refused unless the camera may look and passed; one frame, closed at once; most cameras take two readers | — |
| 15 | LOW | the Book's checks | The owner-address check did not run (`JARVIS_OWNER_EMAILS` unset in this sandbox) and the private words file is not here: the private-word guard ran with the in-repo hashes only (the Book writer's note; nothing invented) | **Left**: the Workshop's run with both | — |
| 16 | LOW (release pin) | `pyproject.toml` (`jarvis.homebridge` package data) | The final pass's whole unit suite failed one test, R14's rule that every data file under `src/jarvis` ships in the wheel: the laptop's kitchen page (`kitchen.html`, `.js`, `.css`) and the console fonts it serves with their OFL texts were not listed. The home kit is built from the source tree (`HOME_KIT_ROOT`), so the laptop has them; the wheel lacked them | Listed, as the Faces page's are | `tests/test_r14_i1_join.py::test_every_runtime_data_file_ships_in_the_wheel` (red in the pass); the 22 files that read `pyproject.toml`: 1,487 passed |

No source file is over 800 lines (the largest changed: `scripts/docs/adds_traceability.py` 792, `src/jarvis/api/app.py` 749, `coach/home/runtime.py` 737, `homebridge/camcheck.py` 737, `console-coach-kitchen-camera.js` 726); test files over 800 are allowed by the rule.

**Checked and sound (no finding).**
*Privacy.* No picture leaves the laptop or is kept: the kitchen runtime's frames live inside one step and its reports pass R8's `clean_view`, `clean_tally`, `GEOMETRY` and `needles` (F's eval: 19 leaky reports refused, numbers only in 48 looks); the grey signatures stay in memory until the next look. The set-up page (`kitchen_page.py`) is on the laptop's local app: the uvicorn bind is `127.0.0.1` or the container's address, and the kit publishes it on the laptop's `127.0.0.1:8098` only (`deploy/home/docker-compose.yml`, the owner's D3 answer); a Host check against DNS rebinding, an Origin check on writes, the Faces code (12 characters, 5 tries a minute), an `HttpOnly`, `SameSite=strict` cookie on `/kitchen`, a CSRF header on every write, `no-store` and the strict CSP. The still: one frame on its own short connection, refused unless the cloud allows the camera now (`allowed`: not "cameras off", the camera and its room on, never a "never" room) and its no-cloud pass is on the laptop; held as an array in memory, dropped on save, Cancel, sign-out, the page leaving or 10 minutes; encoded in memory for the page only; never written, logged (the error's class only) or put in an event (F's tests scan the data folder, the logs and the outbox). `/data/kitchen_setups.json` and `camcheck_passes.json` are 0600 (temporary file, `chmod`, rename) and hold boxes and reference numbers only. Privacy: "Your kitchen camera lists" (count, export, delete with the passkey; the delete pushes so a running session ends) and "Kitchen set-ups on the home laptop" (the counts, export, Forget with the passkey: `forget_rev` grows only, is sent until a later heartbeat shows the set-ups gone, at most a week, and the laptop deletes its file once per newer rev). "Cameras off", a camera or room off and a "never" room stop the kitchen runtime twice over: the cloud sends no kitchen session or use then (`kitchen_wanted`, `home_uses`, `coach_allowed` with the new coach switch), and the runtime itself wants a kitchen coach only with its use on its camera, its session running and `all_off` false. No frame is read before the no-cloud pass: `GatedMeasure` says `NOT_PASSED` so the runtime never opens the stream, and `GatedSource` refuses to open or read (F's eval: 0 frames).
*Safety.* Boil-over never reaches a stove or any home device: `tests/test_r91_h_boil.py::test_no_kitchen_module_calls_a_home_device` reads every kitchen module (20, the join's among them) and its negative control plants one. The two lines are in `SAFETY_LINES` in JS and Python (held equal), so the banner and the watchdog speak them through `console-voice-safety.js` even with Voice off (E's Node tests and the smoke run). "This is an extra warning only. It is not a fire or gas detector." is in every boil-over view (1,442 views in the eval) and under Boil-over watch on the section. The 10 s lost-pot watchdog (E's tests). The push: `kitchen_boil_over` is urgent, has no off switch, opens Camera, and reaches Web Push (`urgency: high`) and Telegram's urgent bucket by day and in quiet hours (I1's test), its text the fixed line.
*Secrets.* `KITCHEN_RTSP_URL` holds the camera's login. The codebase keeps `HOMEVISION_RTSP_URL` as a plain string behind `OpenCvSource.__repr__`, never `SecretStr`, and the kitchen's follows it: `OpenCvSource` and a closure hold it, `PassGate` keeps only the host behind its own `__repr__`; errors are `SourceDown` codes, the page logs classes only, the heartbeat carries the camera id and fixed codes (`why`), and the kit's scripts never echo it (the password is typed without echo and URL-escaped; `setup-wsl.sh` refuses characters `bridge.env` can't hold).
*Routes.* Every `/v1/kitchen/camera` route is behind `require_auth` and takes the owner from `current_user`; writes spend from `write_limit("kitchen_camera", 60)` (reads are not limited, as R8's; the screen polls `/live` every 2 s); bodies are JSON objects of at most 16 KB; list numbers, recipe ids and coach ids are matched by pattern; a session's body takes its own fields only; answers are `{use, part, answer}` from fixed sets; his words (≤ 40 characters, no `<`, `>` or control characters) are kept sealed, never sent to the laptop (`part_of` sends numbers and fixed labels), never logged (every log line in the kitchen modules carries a class or a fixed word) and never put in a prompt (no tool or brain reads `kitchen_camera`); the screens write text only (no `innerHTML` in any R9.1 file, the laptop page's included). Errors are `{error, detail}` in plain words.
*The dependency and the kit.* `onnxruntime==1.30.0` (MIT), the two cp312 manylinux wheels' SHA-256 match PyPI's own (checked by the review), installed `--no-deps` in the bridge image only (`python:3.12-slim`); the SSD file's SHA-256 and size are pinned in both `deploy/home/models/MODELS.txt` and `objects_onnx.SSD_MODEL`, the same as the browser's R13 file, and the kit keeps a download only when its hash matches. The kit 0.4.0 and app 9.1.0 pins all moved (`grep` of the brief: 26 places).
*Rows.* The six rules against the plan's acceptance tests and the workbook's exit checks (`ROWS.md`), in this run's evals (section 4). The review also ran the tiffin, prep and boil-over evals on held-out seeds, so no other gate rests on a tuned number alone: tiffin recall on clear pictures **1.0** and 1.0 (every picture 0.883; false rejection 0.008 and 0.0; never called seen), prep **0.971** and **0.94** (every picture 0.905 and 0.893; 0 early ticks), boil-over recall **1.0** on 26 held-out pots (minimum lead 4.4 s) and **0** false alerts in a 30-minute meal.
*Screens.* Every screenshot of the final browser run was looked at beside the approved mockups (section 4).
*Public repo.* No personal detail of the owner in code, words, fixtures or tests; the private Architecture Design Document is referred to by name only.

## 2. The recall-gating decision (G's question, rows 243 and 244)

**Kept: the 90 % bar is recall on clear pictures**, and every picture's number is reported, not
gated. Reason: on a washed-out picture (I0's 1.4 × cool light) or the camera's grey night picture,
an empty steel compartment and smooth white food read the same white, and a pale ingredient can't
be told from its bowl; the rules then do not guess. The tiffin check says "Please look at
compartment 4." and **never** says "seen" for a left-out item (gated on every picture: left-out
items called empty or asked ≥ 0.90, measured 1.0; called seen: 0); prep leaves the bowl for his
tick (gated on every picture: no tick before a bowl fills, measured 0). The harm the bar guards
against, a missing item passed as packed, does not happen on any picture; what an unclear picture
costs is a question to him, which the workbook's safeguard asks for ("users confirm missing
items", "permit human quality-control verification"). The plan already says the tiffin and prep
checks want the kitchen light on (section 11.7). The held-out seeds give the same answer (section
1). The printed results now say so (row 3): `the gate (row 243): missing-item recall >= 0.90 on
clear pictures (in colour, not washed out); on every picture a left-out item is called empty or
asked (>= 0.90) and never called seen`, then `recall_clear_pictures_gated` and
`recall_every_picture_not_gated`.

## 3. Contract lines, the guide and the Book

**Contract lines:** none on a frozen seam. Row 1 changes H's `cook_steps.VISUAL` (the recorded
gate answer the seams expected to move with the eval) and H's fixture; row 2 changes R3's
`home/store.py` behind its unchanged `status()` and `seen()`; row 4 adds one event between E's part
and R7's panel.

**The guide v9.1.2:** C84 to C99 live (row 7); C100's data line (the sealed heartbeat parts); C102's
D11 gate on held-out scenes and `VISUAL` off; C103's header words. **The Book:** C102's page and
the coach narration say cooking steps go on "Jarvis, next" because watching the pot for each step
isn't reliable enough yet; C38 says the heartbeat's camera parts are sealed; C103 names the
header; every page whose cited file changed was read again and restamped (section 4).

## 4. The one final check pass

Running after the fixes (the server restarted during the first whole-suite run; it is run again from the start). Its numbers come in the next edition.

## 5. Left for the owner and the Workshop

1. **Cooking steps are voice-guided** until his own kitchen's footage tunes and gates them again
   (a fixed-number change with its eval, on held-out footage); boil-over watch is unchanged.
2. **His first week** (plan section 10): the tiffin, the clips, a boil, a batter, a recipe; the
   thresholds may need one tuning pass, each gated on footage it was not tuned on.
3. **The PR:** GitHub runs Python 3.11 and the whole browser suite; the workbook marks the six
   rows Done after the merge, so the traceability pointers say "not Done" until then (expected).
4. **The Book's private checks** (row 15): the owner-address check and the private words file.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.1.1 | 2 Dec 2026, 12:09 IST | R9.1 | First edition (draft, before the final check pass): 1 HIGH (the D11 gate on held-out scenes; cooking steps voice-guided) and 1 MEDIUM (G89 sealed) fixed red first, 5 LOW fixed and 8 LOW left with reasons, the recall-gating decision, the held-out checks of the other gates, the guide and Book changes | 🛠 Mark XXVIII |
