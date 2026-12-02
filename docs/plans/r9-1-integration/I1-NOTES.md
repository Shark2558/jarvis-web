Version v9.1.1 · 2 Dec 2026, 10:05 IST · Release R9.1 · Status: Current · Owner: 🛠 Mark XXVIII

# R9.1 I1 — the join of builders F, G, H and E

Branch `r9-1-i1` (from `r9-1-i0` @ `84b8f41`, plan `docs/plans/r9-1-kitchen-camera.md` v9.1.2). The seams: `I0-SEAMS.md` v9.1.2 (every builder's contract line and the join's, in one table). The builders' notes: `BUILDER-F.md`, `BUILDER-G.md`, `BUILDER-H.md`, `BUILDER-E.md`. Made-up footage and made-up data only; the camera is not bought yet (plan section 10 is the live proof).

## 1. Merges (`git merge --no-ff`, one by one, each pushed)

| Order | Builder | Head | Merge | Conflicts |
|---|---|---|---|---|
| 1 | F — the kitchen spot, the second stream, the laptop's `measure` and `objects`, set-ups and their page | `be92779` | `456b55b` | none |
| 2 | G — tiffin, lid clips, prep | `1431ddb` | `be7fea3` | none: `tests/test_r8_not_medical.py`'s `R91_PY` took F's and G's lines side by side (git merged them) |
| 3 | H — boil-over, batter, cooking steps, sessions, the push | `f6177d2` | `4b4a5d5` | none textually; H's built rules made I0's stub test fail (as H said), narrowed at the join to **no kitchen rule is a stub** (`tests/test_r91_runtime.py::test_no_kitchen_rule_is_a_stub`, holding H's `view_every_s` 4 s and `VISUAL` True) |
| 4 | E — the Kitchen camera section, Helpers' lists and step tags, D15 | `009f654` | `52d7179` | none |

Join commits after the merges: `8e0f097` (the wiring), `d8bd905` (a new kitchen camera is the kitchen's before he marks a spot), `89a44b9` (the seams' tests follow the join), `657c8ee` (what the smoke run found), `d38fa8a` (R9's smoke picks Photo coaches), then these notes.

## 2. The wiring (`api/r91_wiring.py` + the join's own `api/r91_join.py`, called by `app.py` after R9's join)

- **Ports on `app.state.kitchen_camera`:** G's `ListService` and `PrepPlanService(store, recipe_names(<R11's KitchenStore>))` (R11's kitchen part's own document), H's `StepTagsService`, each change pushed to the laptop at once (`PushedLists`, `PushedPlans`, `PushedSteps`); H's `Sessions` as `JoinedSessions` (the join's gate and push; his tiffin answer kept with its check); `camera` (F's `kitchen_view` in E's shape, `screen_camera`) and `live` (HomeLive's newest view per kitchen coach, `{use, at, view}`).
- **The coach part:** R8's `CoachSwitches.kitchen` hook (`KitchenJoin.extend`) lays his running sessions, `allowed` and Privacy's `forget_rev` over the desk coaches; `coach/live.py`'s `Wanted` carries them, so a change is a new rev and every push (`HomeLive.send`) and heartbeat reply has them. A session reaches the laptop only while it runs and only where a camera may coach; "cameras off" sends none. An unreadable kitchen document keeps the last one read (a running boil-over watch never stops on a blip).
- **The coach event path:** R8's `CoachReports.amend` (H's `Sessions.amend`: his "Not boiling over" taps into `dismissed`, prep's ticks and unticks through G's `prep.fold_answers`; then a tiffin check that asks him held, `coach/kitchen/held.py`) before HomeLive keeps it, `.after` H's `BoilAlerts.warn` over the policy's alert sink (only for a coach that is on, or when the switches can't be read).
- **The session gate:** the camera's own words from F's view (none yet, not added, off and why, waiting for "Allow the kitchen coaches", the laptop offline, no-cloud not passed), then the heartbeat's set-up counts for that kind and slot (lid clips need clips). `no_stream` may start (it tries again; the screen's watchdog speaks if it still can't see).
- **Camera -> Cameras and Vitals:** R8's camera setup takes R9.1's `home_cameras` / `home_seen` (a late import in `r8_wiring._camera_setup`); Vitals' camera lines go through `KitchenCameras` (the kitchen camera seen when the kit last reported it healthy, its frames a second while a coach looks: "Seen 2 min ago, 2 frames a second.").
- **Privacy:** `r91_privacy_sources(app)` in the dashboard after R9's rows: "Your kitchen camera lists" (count, export, delete; the delete pushes so a running session ends on the laptop) and "Kitchen set-ups on the home laptop" (the heartbeat's counts, export, Forget).
- **The brief:** `KitchenBrief(spend, stock=..., batter=BatterLine(<a CoachStore over the same docs>))` in R11's kitchen part, with the token key and both the coaches and the kitchen camera on.
- **Registry:** `waits` off for all six (`_cam`); `KITCHEN_CAMERA` kept for its words.
- **Closers:** `("kitchen_join", "aclose")` in `app.py`'s `_CLOSABLES`: a held tiffin check is kept as it was when the server stops. `app.py` +2 lines (the six size pins 747 -> 749).

## 3. Every builder's "join must" item, closed with a test

| Builder · item | Done | Test |
|---|---|---|
| F · `KitchenCameraApp.camera` <- `kitchen_seen.camera_view` | `screen_camera(kitchen_view)` | `tests/test_r91_i1_parts.py::test_the_screen_reads_the_camera_as_e_asked_in_every_state`; `tests/test_r91_i1_join.py::test_every_kitchen_route_answers_for_real_and_none_says_not_built` |
| F · its health line in Vitals | `r91_join.KitchenCameras` in `selfcheck_wiring` | `test_r91_i1_join.py::test_camera_setup_offers_the_kits_kitchen_camera_and_vitals_says_its_line` |
| F · `home_cameras` into camera setup | `r8_wiring._camera_setup` | same test (`GET /v1/camera/spots` offers "Kitchen camera"); the smoke run |
| F · `evals/r9_1/kitchen_camera.py` in `run_all_mock` | added, gated | `test_r91_i1_join.py::test_the_six_r91_evals_are_gated_in_the_mock_run` |
| F · `-KitchenCamera` in `setup-windows.ps1` (owner step 3) | the switch (and `-KitchenCamera -Off`), asked after `-Update`; address, user, password (no echo), id (Enter: `kitchen_camera`) into `bridge.env` through `setup-wsl.sh kitchen-camera`; the kit README's section | `test_r91_i1_join.py::test_the_windows_setup_asks_for_the_kitchen_camera_and_keeps_it_on_the_laptop` |
| F · `PLUGIN_ENV_KEYS` carries `KITCHEN_RTSP_URL`, `KITCHEN_CAMERA` | confirmed | same test |
| G · `lists`, `plans` | §2 | `test_r91_i1_join.py::test_the_app_joins_every_r91_part`, the routes test |
| G · `packing.py`, `prep.py` in `run_all_mock` | added, gated | the evals test |
| G · prep ticks through `prep.fold_answers` | in H's `Sessions.amend` (ticks and unticks counted apart) | `test_r91_i1_parts.py::test_prep_ticks_and_unticks_fold_with_gs_fold_answers`; H's test updated (`corrected` 1 + 3, `seen` 1) |
| G · his tiffin Confirm recorded in the cloud | `coach/kitchen/held.py`: a check that asks him is held, his one answer folded in (`confirmed` True), else kept as it was after 90 s, at the next check or at shutdown | `test_r91_i1_parts.py::test_his_one_answer_folds_into_the_check`, `::test_a_check_that_asks_him_is_kept_with_his_answer_once`, `::test_a_held_check_is_never_lost`; the smoke run (kept `confirmed` True, `unsure` 0) |
| H · `Sessions(store, gate, push)`, `StepTagsService` | §2 | `test_r91_i1_join.py::test_the_app_joins_every_r91_part`, `::test_a_camera_not_allowed_yet_refuses_a_session_in_its_own_words`; `test_r91_i1_parts.py::test_the_gate_*` |
| H · `amend` before keeping, then `BoilAlerts.warn` | `CoachReports.amend` / `.after` | `test_r91_i1_join.py::test_a_started_watch_reaches_the_laptop_and_its_report_is_amended_kept_and_pushed` (dismissed 1 kept, one push, the view on `/live`, "cameras off" ends it) |
| H · `KitchenBrief(batter=BatterLine(...))` | R11's kitchen part | `test_the_app_joins_every_r91_part` |
| H · `boil_over.py`, `batter.py`, `cook_steps.py` in `run_all_mock`; a join test holding all six (G80) | added, gated | `test_the_six_r91_evals_are_gated_in_the_mock_run` |
| H · the D11 gate recorded | §6 | `tests/test_r91_h_steps.py::test_visual_is_the_gates_recorded_answer`, `test_r91_runtime.py::test_no_kitchen_rule_is_a_stub` |
| E · `camera` as `{id, on, passed, coach, looking, seen_at, fps, why?, visual?, setups}` | `screen_camera` (+ `label`, `state`, `words`, `health`) | the screen test above |
| E · `/live` as `{views: [{use, at, view}]}` | `KitchenJoin.live` | the watch test above |
| E · answer bodies `{use, part, answer}` | H's `Sessions.answer` | the routes test; the smoke run |
| E · checklist widgets `c/b/k/s1–8` with `ok/warn/wait` end to end | verified through the joined app | the smoke run (tiffin, clips, prep) |
| E · the cooking-steps screen moves to the laptop's step only forward | `stepAfter` in E's part | `tests/test_r91_e_part.py::test_the_screen_moves_to_the_laptops_step_only_forward_and_only_when_it_rose`; the smoke run (step 3 held after the laptop's step-2 refresh) |
| I0 · `waits` off for the six | `_cam` | `test_the_app_joins_every_r91_part`, `tests/test_r91_seams.py`, `tests/test_r9_seams.py` |
| I0 · every kitchen route answers for real (none 501) | §2 | `test_every_kitchen_route_answers_for_real_and_none_says_not_built` (11 calls, all 2xx) |
| I0 · Privacy's two rows answer | §2 | `test_r91_i1_join.py::test_privacys_two_kitchen_rows_count_export_and_delete` |
| I0 · `kitchen_boil_over` reaches Web Push and Telegram's urgent bucket through the real notify path | `BoilAlerts(PolicyAlerts(NotifyService))` | `test_r91_i1_parts.py::test_the_boil_over_warning_rings_on_telegrams_urgent_bucket_and_web_push[False/True]` (noon and in quiet hours: loud on Telegram, `urgency: high` on Web Push, the urgent counter taken) |

## 4. Mismatches between the parts, and their fixes (each with its test)

1. **The coach part never carried the kitchen.** I0's `coach_part` was not on HomeLive's path: HomeLive built `CoachState` from R8's `Wanted` only, so no session, `allowed` or `forget_rev` would ever reach the laptop. `Wanted` gains the three, the switches' `kitchen` hook fills them, `HomeLive.send` pushes the whole part (`test_a_started_watch_*`, `test_his_running_sessions_reach_*`).
2. **A stopped session's last tally was dropped.** Prep's Done is `DELETE …/sessions/prep`; H's `stop` removed the session, so the laptop's final tally arrived for a coach that was off and HomeLive dropped it (the batter's end the same, a second after `until`). `Sessions.stop` now ENDS a session (its `until` now; one stopped the moment it started is dropped) and the cloud takes a coach's reports for `END_GRACE_S` (120 s) after its end, never sending it to the laptop as running (`test_a_stopped_or_ended_session_*`, `test_stop_ends_a_session_*`).
3. **Privacy's Forget had nowhere to keep `forget_rev`.** `KitchenCamera.forget_rev` (centiseconds, only growing, even after his lists are deleted; a contract line on S8); sent only until a heartbeat after it shows the set-ups gone, and never longer than a week, so a reinstalled kit's new marks are never deleted by an old tap (`test_forget_*`, `test_privacys_two_kitchen_rows_*`).
4. **A new kitchen camera was offered as "Home camera".** `vision_cameras` and F's `kitchen_view` told the kitchen's runtime by its set-ups or kitchen coaches, which a camera has none of before he adds it and marks a spot, so it never joined the Kitchen spot (F's console keys on the label) and the screen said "No kitchen camera yet". One rule now: a kit of R9.1 always reports the home camera's runtime (`homevision`); every other runtime is the kitchen's (`kitchen_seen.home_camera_of`, `is_kitchen`; `test_a_new_kitchen_camera_with_nothing_marked_yet_*`).
5. **E's screens read recipe words R11 never sent.** R11's `GET /v1/helpers/kitchen` gives a recipe's `ingredients` as a count and no steps; E's mocks had full recipes. In the joined app the prep checklist had no names, cooking steps had no steps, Helpers' "What the camera looks for" had nothing to tag, and a first prep start wrote a plan with no spots (refused). R11's row gains `names` and `steps` (his words, shown with `textContent`, never sent to the laptop); E's part reads a row through `recipeOf` (`test_helpers_kitchen_gives_each_recipes_ingredient_names_and_steps`, `test_his_recipe_from_helpers_kitchen_*`).
6. **A camera just added said "Not seen by the home kit yet".** `PUT /v1/camera/spots` answered without health, which the console merges over its last view; it now answers with health as `GET` does (`test_saving_the_cameras_answers_with_their_health_too`).
7. **The screen's cooking step was undone by the laptop** (H's note): fixed in E's file (`stepAfter`).
8. **"Watching" for a recipe with no camera step:** E's card followed `VISUAL` alone; `cook_steps.py` goes voice-guided when the recipe has no visual step. `visualFor` needs both (`test_cooking_steps_say_watching_only_when_*`).
9. **The batter chart drew the last session's rise** (HomeLive keeps a coach's last view 2 minutes): a live coach's view counts only while its session runs and from its start (`ofThisSession`, `test_a_view_from_the_session_before_*`).
10. **Vitals:** the kitchen camera was "seen" only while a coach looked, so it would turn amber after a day without a session; it is seen when the kit reports it with nothing wrong (F's own meaning), with its frames a second while it looks.

## 5. Decisions

- One answer per tiffin check (E's screen asks about one place); lid clips are not held (`asked` is the laptop's own).
- A session may start while the stream doesn't answer (`no_stream`); offline, not passed, off, not allowed and not set up refuse in their own words.
- The boil-over push goes only for a coach that is on, or when the switches can't be read (a warning pushed is better than one lost).
- The join's parts live in their own module (`api/r91_join.py`) so `r91_wiring.py` stays the seam's (410 lines; `r91_join.py` 306, `held.py` 119); E's part is 717 lines.

## 6. The D11 gate (cooking steps)

H recorded on F's real measure (scratch merge): F1 0.815, worst prompt 4.1 s on the screen (1.1 s on the laptop + < 1 s signed event + ≤ 2 s poll), 0 safety misclassifications → `VISUAL = True`. **The join re-ran it on the merged code: identical** — F1 **0.815** (53 seen, 5 wrong, 19 missed), worst 1.1 s laptop / **4.1 s** screen, **0** misclassified, 0 verdict words; the `gate` case passes (visual True = `RECORDED` = `cook_steps.VISUAL`). Its three controls fail as they must. The margin is thin (0.815 against 0.8): his first week may move it, and a recipe with no camera step goes voice-guided and says so.

## 7. Evals (`evals/r9_1/*`, F's `LaptopMeasure`, `/tmp/venv-12`, behind the lock, 2 Dec 08:03–08:23 IST; the commands `run_all_mock.py` runs)

| Suite | Result | Controls (each must fail) | Time |
|---|---|---|---|
| `kitchen_camera` (F) | all 9 pass: parity 96/96 with `console-vision-r9.js`; numbers only (48 looks, 24 scenes); 19 leaky reports refused; the still never kept; 0 frames after "cameras off"; 0 frames before the no-cloud pass; his tally "me"; region only; 4.9 ms CPU a look (bar 25) | all 7 fail | 13 s |
| `packing` (G) | all pass: missing-item recall **1.0** on clear pictures (0.867 on every picture: the washed-out ones ask him), false rejection 0.0, unsure 0.0 clean / 0.089 all, off its spot 30/30 no verdict, unlatched clips 1.0 (verification 0.25 of checks), light changed: missed 0 | all 4 fail | 114 s |
| `prep` (G) | all pass: recall **0.939** clear (0.878 every picture; whole fruit 32/32; white bowls 35/44), 0 early ticks, corrections counted (0.292), time kept, light changed recall 0.885 | both fail | 186 s |
| `boil_over` (H) | all 6 pass: recall **1.0** on 26 pots (min lead 4.4 s), **0** false alerts a 30-minute meal, spoken (3 urgent views, 1 push), the extra-warning words in all 1,442 views, no kitchen module reaches a home device, 33 tallies fit | all 4 fail | 463 s |
| `batter` (H) | all 5 pass: worst top line 1.3 % of the jar's height (3,438 readings, 7 jars), bubble precision **0.904**, repeatable, "doubled" only from 100 %, 108 tallies fit | both fail | 119 s |
| `cook_steps` (H, D11) | §6 | all 3 fail | 312 s |

The join's later changes touch no rule; `kitchen_camera` and `boil_over` (whose device scan reads every kitchen module, the join's `held.py` among them) were run again on the final code: the same results (§8a).

## 8. Runs (once each; failing files again after their fix)

- **Unit, run 1** (126 files: every `tests/test_r91_*.py` and every existing file that imports or names a module the merges or the join changed, except the app's ubiquitous `create_app` users; `/tmp/venv-12`): **4,652 passed, 7 failed** in 14 min 33 s. Fixed: H's three session tests (the join's stop and fold semantics), `test_r91_seams` (S1 offered; I0-SEAMS' version line), `test_r9_seams` (offered). Left: `test_arch_coverage.py::test_the_real_guide_passes` (the Book's cards C100–C103 not written yet; it fails the same at `r9-1-i0`). Re-run of the failing and touched files: **232 passed**.
- **Browser** (`/tmp/venv-c`, Chromium): the smoke run `tests/browser/test_r91_i1_smoke.py` **8 passed**; the touched files (`test_r91_kitchen_camera`, `test_r91_camera_setup`, `test_r9_kitchen_pane`, `test_r9_i1_smoke`, `test_r11_d_kitchen`, `test_r8_camera_setup`, `test_alerts`): **158 passed, 6 failed** — R9's smoke (4: the Kitchen pane now opens on the kitchen camera with a token key; it taps Photo coaches first) and two of E's (a closed-page route callback and a card drawn again under a scroll: flakes); re-run **33 passed**.

### 8a. Unit run 2 and the evals' second run

- **Unit, run 2** (55 files: every `tests/test_r91_*.py`, R8's `b_spots`, `b_health`, `i1_wiring`, `review_limits`, `seams`, `b_camcheck`, `review_me_face`, `j_homevision`, R11's `d_*`, R9's `i1_join`, `seams`, `b_stock`, the not-medical scan, the assets test; 2 Dec 09:51–09:56 IST): **1,762 passed, 0 failed**.
- **The evals again on the final code** (09:57–10:05 IST): `kitchen_camera` all 9 pass, its 7 controls fail (CPU 2.8 ms a look); `boil_over` all 6 pass with the same numbers (recall 1.0 on 26 pots, min lead 4.4 s, 0 false alerts, 1,442 views with the extra-warning words, **no device reached in 20 kitchen modules, the join's `held.py` among them**), its 4 controls fail.
- **Lint and types on the final code:** `ruff check` and `ruff format --check` on all 80 changed Python files; `mypy` (strict) on all 35 changed `src` files: clean.

## 9. The smoke run (`/home/claude/notes/r9-1/smoke/`, outside the repo; every one looked at beside the approved mockups)

The joined app as a real server (mock brain, a made-up token key), a fake home heartbeat with a kitchen camera that passed the no-cloud check (four set-ups), and a test door handing the real coach-report path made-up views of each coach. 34 screenshots: `cameras-allow-{wide,phone}-night`, `cameras-allowed-{wide,phone}-night` (Camera -> Cameras: the kit's kitchen camera, Kitchen spot, "Allow the kitchen coaches"), and for each of wide/phone × night/day: `1-ready-*` (mockup 1, left), `3-tiffin-please-look-*` (one missing item and "Please look at cabbage thoran", his answer kept with the check), `3-live-results-*` (the clips, the prep ticks named from his recipe), `3-batter-*` (the rise and its chart), `4-boil-over-warning-*` (the banner, said with Voice off: asserted), `4-steps-visual-*` ("Watching", step 3 held after the laptop's refresh), `4-steps-voice-*` (voice-guided for a recipe with no camera step); `r9-amber-chips-phone-{night,day}` (D15: the pantry's amber chips). They match the mockups' screens 1, 3 and 4; the differences are E's own (BUILDER-E.md "Decisions") and: the fixed list's names show as kept ("rice", "dal": G's fixed form, the mockup wrote "Rice"); the camera panel's header stays the console's own "Off" (E's decision 7).

## 10. Known limits

- A report that arrives after "cameras off" is dropped (R8's rule): a watch's last minutes are then not kept. A stopped session's last tally is taken for 2 minutes only.
- A held tiffin check is lost only if the server dies (not stops) within 90 s with no further traffic; his answers and "Not boiling over" counts live in memory (H's).
- The kitchen camera is "seen" when the kit last reported it healthy, not when it last sent a frame (its stream is shut between sessions).
- After a cloud restart, an unreadable kitchen document stops the laptop's sessions only if it was never read since the restart (else the last read is used).
- `test_arch_coverage.py::test_the_real_guide_passes` fails until the Book's cards land (below).
- His list words keep the fixed list's own form ("rice"); a mockup capitalised them.

## 11. Open items for the Book writer (plan 7.3 step 2)

- Cards **C100–C103** in `docs/architecture/JARVIS-Architecture.md` (module `coach`), so `test_arch_coverage.py::test_the_real_guide_passes` passes: its two misses are `console-coach-kitchen-camera.js` (a card's Where in the code) and the collection `kitchen_camera` (a card's Data it keeps).
- `scripts/arch_coverage.json`: the collection `kitchen_camera`, the setting `kitchen_camera_enabled`, the ten routes of `/v1/kitchen/camera`, the laptop page `/kitchen`.
- The join's own parts for the cards: `api/r91_join.py` (KitchenJoin, the gate, Vitals' line, Forget), `coach/kitchen/held.py`, `Wanted`'s kitchen fields and `HomeLive.send`, `CoachSwitches.kitchen`, `CoachReports.amend` / `.after`, `KitchenCamera.forget_rev`, R11's recipe row `names` / `steps`, `PUT /v1/camera/spots` with health, `setup-windows.ps1 -KitchenCamera`.
- Every page and narration `pages --list` names, until `pages --check` and `pages --narration-check` pass.

## 12. The ADD (kept privately; plan section 5) and the review

- **ADD:** the chapters of plan section 5, plus: the join's coach part (sessions, `allowed`, `forget_rev` on R8's `Wanted`; a stopped session ended, not forgotten; the 2-minute grace), the held tiffin check, the push only for a coach that is on, the kitchen runtime told by the home camera's `homevision` (chapter 03 L6, chapter 04 `kitchen_camera.forget_rev`), R11's recipe row's new keys (chapter 04), ADR-73's push gating and ADR-74's "seen" meaning.
- **For the review (one combined security and code review):** **G's recall gating** — G gates the tiffin and prep recall bars on clear pictures (tiffin **1.0**, prep **0.939**) and reports every picture (tiffin **0.867**, prep **0.878**), on the ground that a washed-out or grey-night picture can't tell pale food from a steel or white bowl, so the check asks him ("Please look at compartment 4.") instead of saying "seen". The review decides whether the bar is the clear-picture number (as built) or the strict every-picture one (then both rows miss their 90 % and the thresholds need a pass). Also for the security reviewer: the laptop page (F), the push path (§2), `forget_rev` (§4.3), the test door exists only in the smoke file's own server program.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.1.1 | 2 Dec 2026, 10:05 IST | R9.1 | First edition: the four merges, the wiring, every builder's join item with its test, ten mismatches and their fixes, decisions, the D11 gate, the evals per suite, the runs and counts, the smoke run's screenshots, known limits, open items for the Book writer, the ADD and the review (G's recall-gating question) | 🛠 Mark XXVIII |
