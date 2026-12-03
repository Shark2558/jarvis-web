Version v10.0.5 · 3 Dec 2026, 05:50 IST · Release R10 · Status: Current · Owner: 🛠 Mark XXVIII

# R10 I1 — the join of builders A, B, C and D

Branch `r10-i1` (from `r10-i0` @ `1e5038ac`, plan `docs/plans/r10-care.md` v10.0.2, Approved). The seams: `I0-SEAMS.md` v10.0.2 (every builder's contract line and the join's, in one table). The builders' notes: A's at `/home/claude/notes/r10-a-notes.md` (outside the repo), `BUILDER-B.md`, `BUILDER-C.md`, D's at `/home/claude/notes/r10/BUILDER-D.md` (outside the repo). Made-up data only throughout.

## 1. Merges (`git merge --no-ff`, one by one, each pushed)

| Builder | Head | Conflicts | Merge |
|---|---|---|---|
| A people, readings, thermometer | `7ccbcaf1` | none | `b1c0348d` |
| B home, bed, R9.1's follow-ups | `2964f04a` | `I0-SEAMS.md` (A's and B's contract lines: both kept) | `b918dcaa` (its message carries git's "# Conflicts" lines after the trailers; pushed, never rewritten) |
| C nebuliser, skin | `19c470ed` | `I0-SEAMS.md` (C's line beside A's and B's: kept) | `346c7c09` |
| D the screens | `0184cc88` | none (D touched only its four files and two tests) | `35b5d4dd` |

`tests/test_r8_not_medical.py` and `tests/r10_fakes.py` merged without a conflict (only I0 and the join changed them).

## 2. The wiring (`api/r10_wiring.py`)

`join_r10(app, s, docs, audit)` (`app.py` passes the app's audit chain; its line count stays 752) builds the sealed store (`wire_r10`) and fills every port through `join_ports`: A's `CarePeopleService` (a Faces link through `FacesNames` only when Faces is wired, else refused in plain words), `ReadingsService` (with C's gate), `NhsBands`; B's `FallChecklist`; C's `SkinService(store, audit=<the app's chain>, now=<the helpers' clock>)` and `MaskGateService()` (`MASK_LIVE` False). Privacy's three rows and `care_sweep` were I0's and now count real data.

## 3. Every builder's "join must" item, closed with a test (`tests/test_r10_i1_join.py` unless named)

| Item | Closed by | Test |
|---|---|---|
| A: `People`, `Readings`, `Bands` wired | `join_ports` | `test_the_app_joins_every_r10_part` |
| A: the thermometer's set-up (`unit`, the band rows) from `GET /v1/care` | the rows and `settings.unit` served | `test_the_band_rows_and_the_checklist_row_share_their_source_keys` |
| A: the typed reading's formula | server and pane agree from 89.6 to 111.0 °F; past 32.0–43.9 °C refused | `test_a_typed_reading_is_kept_as_tenths_of_a_degree_c_at_both_ends` |
| A: the children's band line in the NHS page's words ("38 °C or more") | served as A wrote it; D's screen shows the server's line | same as above (the line word for word) |
| A: the baby's urgent row on the kept card | D's kept card repeats it (D's own) | D's `tests/browser/test_r10_care_pane.py` |
| A: `evals/r10/thermometer.py` in the mock run | `evals/run_all_mock.py` | `test_the_six_r10_evals_are_gated_in_the_mock_run` |
| B: `CareApp.checklist` ← `FallChecklist()` | `join_ports` | `test_the_app_joins_every_r10_part` |
| B: `falls.refusal`, `setups.incline_refusal`, `setups.sleep_refusal` from `Readings.keep`, in the plan's words | `ReadingsService._refusal` (the incline against `CarePeople.clinician(who)` now) | `test_b_and_cs_refusals_reach_the_screen_in_the_plans_words` (7 cases), `test_what_the_rules_allow_is_kept` |
| B: the source keys the same as A's | every row carries `use, name, publisher, address, reviewed` (A's `title`/`url` renamed) | `test_the_band_rows_...`, `tests/test_r10_a_thermo.py` |
| B: three evals "(gated)" | `run_all_mock.py` | the evals test |
| C: `SkinService` and `MaskGateService` wired | `join_ports` | `test_the_app_joins_every_r10_part` (an open audited in the app's chain) |
| C: `allows()` where nebuliser readings are kept | `ReadingsService._refusal` (`words.CHECKLIST_ONLY`) | the refusals test (a live result refused) |
| C's gap: the nebuliser's set-up for "me" | `MeCare{references, clinician}` on `CarePeople.me`; `People.change_me`; `PUT /v1/care/people/me`; `GET /v1/care`'s `me`; Privacy's People row exports and clears it | `test_mes_nebuliser_set_up_and_bed_range_are_kept_like_a_persons` |
| C: two evals "(gated)" | `run_all_mock.py` | the evals test |
| C: the skin door per instance | recorded as a known limit (section 10) | — |
| D 1: the shapes the screens expect | section 4 | `test_the_panes_calls_carry_each_modules_own_setup`; B's `test_the_port_names_its_source` |
| D 2: "Me" has no clinician range or kit colours | the same `MeCare`; the pane reads `K.setup()`; Settings has a "You" row | the "me" test and the pane test |
| D 3: delete one skin result | `DELETE /v1/care/skin/{sid}?who=` behind the same door (audited `care_skin_delete`); a Delete on each history line | `test_one_skin_result_is_deleted_only_through_the_open_door`; D's door pin (3 calls) |
| D 4: "Readings and settings" once he has a person or a reading | D's choice kept | D's browser test |
| D 5: `GET /v1/faces` | the owner's only (401 otherwise), no picture or face; the pane reads `id`, `name`, `state` and sends nothing | `test_faces_gives_the_link_names_and_ids_only_and_only_to_the_owner` |
| Phase 2, item 6: the skin export | Privacy's exports already ask for the passkey (`privacy_export`, target `export:<id>`, or a fresh sign-in; a bearer token never) for every row whose delete class is "passkey" while it holds data; all three Care rows are. The join closed the one gap: "People in Care" holding only "me"'s set-up fell back to no class, so its export asked nothing; it now stays "passkey" (and deletable) | `test_the_skin_and_people_exports_need_the_passkey_like_their_deletes` |
| Phase 2, item 7: D13, results read with Voice on | the kit's `say()`: only when his "Speak replies" on this device is "Always", through S16's one `speak()` (`voice: true`); the thermometer's proposal and refusal, the sleep verdict, the bed's angle, the skin result; no Care line joins `SAFETY_LINES`; no voice phrase starts a check | D's `tests/test_r10_d_pane.py::test_a_result_is_read_only_with_voice_on_and_never_as_a_safety_line` (Node) |
| Everyone: every route for real | 13 routes, none 501 | `test_every_care_route_answers_for_real_and_none_says_not_built` |
| Everyone: Privacy's three rows | count, export (numbers only), delete; `test_r91_privacy_cap.py` passes | `test_privacys_three_care_rows_count_export_and_delete` |
| Everyone: `care_sweep` past retention | readings past 90 days, skin past 30 | `test_the_morning_sweep_deletes_what_is_past_its_keep_days` |
| Everyone: the coach store and `coach_results` | nothing kept there; no care id in the tool; no Care tool | `test_the_coach_store_and_the_ais_tool_never_see_a_care_reading` |
| Everyone: nothing in the brief, a push, a nudge, Telegram, Vitals | only Care's own modules import Care; a generated brief, Vitals and Helpers carry no care needle | `test_only_cares_own_modules_import_care`, `test_nothing_of_care_reaches_the_brief_a_nudge_or_vitals` |
| Everyone: the six evals in the mock run (G80) | `run_all_mock.py` | `test_the_six_r10_evals_are_gated_in_the_mock_run` |

## 4. Mismatches between the parts, and their fixes

D built the screens before B's and C's notes existed, against stand-in use cases; the join moved the pane's calls to each module's documented shape (D's files stay under 800 lines: 745, 781, 517).

1. **Fall survey (D ↔ B).** D summed `tally.seen` per photo, but B offers a tally only once every finding is answered, so a survey with a "Not a hazard" was kept as zero findings and refused by `falls.refusal` ("more 'Not a hazard' answers than things the camera pointed out"). Now "Next photo" and "Tick the rest" first send his answers and the dim answer through B's rule (`answers`, `dark` on a `quality` re-run of the same photo) and keep that photo's counts and "Not a hazard"s; an unanswered finding shows B's own line and stays. The numbers on the photo come from B's `targets`. The dim answer is asked per photo.
2. **The CDC questions (D ↔ B).** D reads `sources` rows `{use: 'fall-survey', id, rooms, question, tip}`; B served `checklist`. `FallChecklist.sources()` now gives one row a question in D's shape, the source named on each; `checklist` stays (B's contract).
3. **Sleep set-up (D ↔ B).** D sent `{photo, retakes, after_s}`, a `pose` task the registry no longer asks for, and `cell0..8` regions. Now B's protocol: `shot` (day, day2, night), `take`, the pane's own `run('pose')` points as `person` on the day photo, the cells `c0..c8` (3 × 3) and `n0..n35` (6 × 6). `TASKS` follows the registry.
4. **Bed incline, photo way (D ↔ B).** D sent `{roll_d10, aspect, from_d10, to_d10}`; now `{way: 'photo', taps, level (degrees), clinician: {bed_from, bed_to}}`.
5. **Skin (D ↔ C).** D sent `{step, dir, ring}`; C counts a box only with `taps: {centre, edge}` and `cell: {d, k}`. Now C's keys (the box arithmetic was already C's).
6. **"Me" (D ↔ the models).** See section 3; the request guard lets `people/me` and one skin result through.
7. **Nebuliser parts (C ↔ the engine; phase 3, the Workshop's decision).** R8's engine tells a pose-asking use case a photo's Result only through a body it holds, so a parts photo (nobody in it) never reached C's rule: every part was "Not sure". While `MASK_LIVE` is False the registry's `nebuliser` is `measure`, `still`, and the module asks only `measure` (`const LIVE = false`, held equal to `MASK_LIVE`); the live mask path waits behind LIVE, and the gate's eval runs it in its own copy (`skin.mjs` `load(..., edit)`), its numbers unchanged. D's pane reviews a part in C's shape (base setup, bands then mean, the item by its name). Test, red first: `tests/test_r10_i1_parts.py` (a part with nobody in view recognised through the real engine).
8. **Bed incline, sensor way (D ↔ B; found by the phase 3 smoke run).** D handed B's `between()` two angles; B's rule takes the two gravity vectors (zero and backrest), so every real measurement said "That didn't work". The pane now keeps `gravityOf` for Zero and Measure (and the zero's angle for its words). Test: the scenes smoke run (inside, above, unset, each kept with a 201).
9. **Nebuliser set-up then review (D; found by the smoke run).** A kit set up in the session was reviewed as if not set up (D's `refs` and `setUp` were fixed at the start), so the parts became ticks; they now update when the set-up is saved. Test: the scenes run ("3 seen; 1 you ticked").
10. **Skin history wording (D; found by the smoke run).** "Colour change 16.8 on today, 16.8 today." now reads "Colour change 16.8 today." Test: the smoke run.

## 5. Decisions

- "Me"'s set-up lives in the People record (`CarePeople.me`), so Privacy's "People in Care" row holds and deletes it; his own readings stay when that row is deleted (the row's words say so).
- The source rows share one set of keys; the CDC rows carry them too.
- The skin door stays in the instance's memory (section 10).

## 6. D10's gate (the live mask)

`evals/r10/nebuliser.py` on held-out faces: the mask right 12.5 / 66.7 / 83.3 / 62.5 / 91.7 / 75 % by skin tone, coloured masks 100 %, clear 40.3 %, tinted 84.6 %, "covers" when it doesn't: 2. The bar (≥ 90 % on each tone, never a false "covers") is missed, so `MASK_LIVE` stays False (held equal to the eval's answer by `tests/test_r10_c_nebuliser.py`): the mask is his checklist and the screen says so; a live result is refused by the server.

## 7. Evals (`/tmp/venv-12`, behind the lock, 3 Dec 04:20–04:25 IST; the commands `run_all_mock.py` runs; held-out seeds only; every control fails its suite)

| Suite | Held-out results | Bar |
|---|---|---|
| thermometer | exit 20 of 20; harder 200: 184 right, **0 wrong**, 16 refused (8 %); unreadable 60 of 60 refused; corrected rate 7.3 % | 20/20; 0 wrong; ≤ 10 % |
| falls | 10 of 10 photos; recall 0.978 (40 rooms); 0 false hazards in 200 photos | 10/10; ≥ 0.90; ≤ 1 in 10 |
| sleep_setup | unusable 0.99, usable 1.00, one retake fixes 1.00 | ≥ 0.95; ≥ 0.90 |
| bed_incline | sensor MAE 0.145°; photo MAE 0.996°; clinician 313 of 313 | ≤ 1.5°; ≤ 3° |
| nebuliser | parts recognised 0.944, wrong part 0.003, empty 0.009; checklist equal 1.0; D10 as section 6 | ≥ 0.90; ≤ 0.05 |
| skin | reach within 0.25 r: 0.990–0.997 on each of six tones; colour within 2 ΔE 1.0 on each; made-up reviewer concordance 0.958 | ≥ 0.90 each tone |

## 8. Runs (once each)

- Phase 1: 113 test files (every `tests/test_r10_*.py` and every test naming a module the merges changed), 4,379 passed, 0 failed (796 s). ruff, format and mypy clean on every changed file.
- Phase 2: every `tests/test_r10_*.py`, the care scan, the console guards, the Privacy cap and the R13.1 CI guard (1,560 passed, after D's door and guard pins moved with the new Delete and paths). Browser (Chromium, Playwright 1.63.0, `/tmp/venv-c`): the smoke run (2), D's `test_r10_care_pane.py` (42), `test_r8_camera_setup.py` (11: eight tabs 4 + 4), `test_r91_camera_setup.py` (7), `test_r91_kitchen_camera.py` (38: the batter target), `test_r9_kitchen_pane.py` (87), `test_privacy.py` (13): 200 passed. D's screen 5 gate failed 4 times on the first pass because its stand-in vision answered no `pose` run, which B's sleep protocol now asks the pane for; the stand-in answers it now (a test fix: the pane stays strict, a pose that can't run is a retake). The first pass was stopped by the environment at 163 of 200; the rest ran again.

## 9. The smoke run (`tests/browser/test_r10_i1_smoke.py`; screenshots in `/home/claude/notes/r10/smoke/`, outside the repo)

A real server with a made-up token key, the real pane, the real use cases and tasks, made-up photos from the R10 fixtures handed over by "Choose a photo", the passkey a stand-in (its proof dropped at the network edge; a dev server with none enrolled accepts that). At 390 × 844 Night and 1920 × 1080 Day: Care home with Me, adding an adult with their yes, a person on the home; the thermometer for Me (a made-up 37.8 °C screen read by the real `digits` v2, "Is this right?", Confirm, kept) and for the person (38.4 °C with the NHS adults' line and its source, kept); skin for Me (the door, the agreement, the photo with the white paper and the three taps, the real 80 measures, the ring drawn from the numbers, "Numbers only: the photo is gone.", the nurse's "Matches what I see", Save, the history, one result deleted); Settings (the "You" bed-range row) and Readings. 13 screenshots each; looked at: the 38.4 proposal (phone, Night), the skin result's ring (phone, Night) and Settings with the eight tabs 4 + 4 (wide, Day), each as the approved mockups draw them.

**Phase 3: the four screens** (`tests/browser/test_r10_i1_scenes.py`): the real pane and the real modules of B and C, with only the vision engine's task results injected at its boundary (`JarvisVision.use` wrapped so each module registers as on the phone; `still`/`run` hand it the made-up results of the R10 scenes: a held-out room from `rooms.mjs` with its objects and light, drawn from its own boxes with a face so the blur shows on real shapes; a usable and a "bed cut off on the left" set-up from `sleep.mjs` with their bed, person, light and cells; each part's colour bands; a fake tilt stream). The fall survey (room, the blurred photo with B's marks, his answers, the CDC ticks, kept: a 201), the sleep set-up (usable and not usable with its fix, each kept), the bed incline (inside, above, "isn't set" for Me, the photo way; each kept), the nebuliser for Me (the kit set up, three parts seen by C's rule and one "Not sure" ticked, the joins, D10's checklist, kept). It found mismatches 8 to 10 (section 4).

**Every R10 screenshot was looked at** (64: 32 states × 390 px Night and 1920 px Day, as contact sheets in `/home/claude/notes/r10/smoke/sheets/`) beside the approved mockups: the tabs 4 + 4, the promise on every screen, "This is not a safety inspection." on the survey, the faces and personal things blurred before the photo shows, the NHS line with its source, D10's sentence, the ring drawn from the numbers. Nothing else broken. Shots from other browser files that ran with the same folder set are kept apart in `other-tests/`.

Still not on screen (listed for the review): a child's guardian and a refusal, the baby's urgent row (D's browser file covers them with stand-ins), Privacy's three rows (the join test holds them), the R9.1 batter target (B's test).

## 10. Known limits

1. **The skin door lives in one instance's memory.** Cloud Run runs at most one instance (`deploy/cloudrun.sh --max-instances 1`), so a restart or a new revision inside the 5 minutes asks for the passkey again (the safe direction). Holding it in the store would add a sealed write and read for a rare case.
2. **The live mask check needs `pose` again when it is re-tuned:** a re-tune that passes D10's bar sets `MASK_LIVE` and the module's `LIVE` to true and moves the registry back to `pose measure` (live); the parts then need the session's body again (section 4, item 7).
7. **The smoke run injects task results, not pixels,** for the survey, sleep, incline and nebuliser: SSD-MobileNet and MediaPipe can't see drawn rooms; his phone is the live proof (plan 11.10).
3. **A typed 111.1 °F is kept as 43.9 °C** (it rounds inside the body range); the pane's hint names 111.0 °F.
4. **The photo way with no tilt sensor** sends level 0 (the pane says "Level not read.").
5. **Privacy's "People in Care" row counts people;** with no one added, "me"'s set-up alone shows 0 people (its export and delete are offered, behind the passkey).
6. **Care reads results aloud only with "Speak replies: Always"** on that device (no Voice switch of its own: the mockups draw none).

## 11. Open items for the Book writer (plan 7.3 step 2)

Cards C104–C109; `scripts/arch_coverage.json`: the three collections, the routes (14 with `DELETE /v1/care/skin/{sid}` and `PUT /v1/care/people/me`), `care_enabled`, the console files; the restamped pages.

## 12. The ADD (kept privately) and the review

The ADD step adds: `CarePeople.me` and the skin delete to chapter 04; the nebuliser's open step (limit 2) and the per-instance door (limit 1) to chapter 12. The review: limit 2 needs the Workshop's (or his) decision; the security reviewer should read `join_ports`, `Readings._refusal`, `PUT /people/me` and `DELETE /skin/{sid}`.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.3 | 3 Dec 2026, 04:40 IST | R10 | First edition: merges, wiring, every join item and its test, the mismatches fixed, D10's gate, evals, runs, known limits, open items | 🛠 Mark XXVIII |
| v10.0.4 | 3 Dec 2026, 05:00 IST | R10 | Phase 2 items 6 (the skin and People exports behind the passkey) and 7 (D13: results read with Voice on); the smoke run | 🛠 Mark XXVIII |
| v10.0.5 | 3 Dec 2026, 05:50 IST | R10 | Phase 3: the nebuliser's parts need no person; the four screens smoke-run with the scenes' results injected (three mismatches found and fixed); all 64 screenshots looked at | 🛠 Mark XXVIII |
