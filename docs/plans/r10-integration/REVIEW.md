Version v10.0.1 · 3 Dec 2026, 10:58 IST · Release R10 · Status: Current · Owner: 🛠 Mark XXVIII

# R10 "Care & health assist": the combined security and code review

Branch `r10-review`, from `4dbefccd` (R10's final `r10-book` head: I0, builders A, B, C and D, the
I1 join with its three phases and the Book). One reviewer with a fresh context read
`git diff origin/main...HEAD` (base `c491865`, v9.1.0: 212 files; the mockup branches are not in
it) against the plan `docs/plans/r10-care.md` v10.0.3 (as built; section 6, privacy and safety,
is the bar), `I0-SEAMS.md`, `ROWS.md` (the workbook's exit checks), `BUILDER-B.md`,
`BUILDER-C.md`, `I1-NOTES.md`, `BOOK-LIST.md` and R9.1's review for the form (builders A's and
D's notes are outside the repository, as I1-NOTES.md says). Security first, then correctness,
then quality. Every finding fixed here has a test written red first; then the one final check
pass (section 3).

**Verdict:** approve after the fixes below. No CRITICAL, no HIGH. **2 MEDIUM** (Care's own browser
test failed 8 of its 32 visual-gate states at the head, unseen since I1's phase 3; the
traceability script crossed the 800-line ceiling), **7 LOW fixed** and **8 LOW left** with their
reasons.

## 1. Findings

| # | Severity | Where (base `4dbefccd`) | What | Fix | Test (red first) |
|---|---|---|---|---|---|
| 1 | MEDIUM | `tests/browser/test_r10_care_pane.py:103` (`TILT`), `:122` (the nebuliser stand-in) | **8 of the Care pane's 32 visual-gate states failed at the head** (screens 5 and 6, both sizes, both themes). I1's phase 3 moved the pane to B's two gravity readings (`gravityOf`, then `between` of the two vectors) and to C's part names ("The cup: seen"); this file's stand-ins kept the old shapes (a tilt rule over angles; a part named "cup"), so every sensor measurement stopped at "Zeroed" and every part was "Not sure". Phase 3 smoke-ran the screens through the real modules (`test_r10_i1_scenes.py`), but this file was not run again: GitHub's browser shard would have failed the PR | The stand-ins take the real shapes: the tilt rule's `gravityOf` and `between` of two gravity vectors (as `console-coach-tilt.js`), the parts' checklist items in C's words | `::test_every_state_passes_the_visual_gate[5-sleep-incline-*, 6-nebuliser-*]` (red: 8 failed; now 8 passed) |
| 2 | MEDIUM | `scripts/docs/adds_traceability.py` | R10's comments took it from 792 to **805** lines, past the rules' soft 800-line ceiling with no stated reason (`.claude/rules/ecc/common/code-review.md`: MEDIUM) | Its R10 comments compacted, the same facts (Care's code, never `jarvis.health`; the six rows' phone use cases, shown once Done): 799 | `tests/test_r10_review.py::test_every_source_file_r10_changed_stays_under_the_800_line_ceiling` (the 57 source files R10 changed; red on 805) |
| 3 | LOW | `src/jarvis/coach/care/skin.py:119` (`keep`), `src/jarvis/api/care.py:375` (`care_skin_open`) | A skin result's body with anything beside `who` and its tally (a `photo`, `points`, words) was accepted and the extra dropped quietly; a reading's body is refused (`readings._KEYS`). Nothing extra was kept (the tally's model forbids extra keys), but the strictest door took more than it reads | `SkinService.keep` refuses any other key in its own words ("That result can't be kept: only the numbers and the reviewer's answer are."); skin's door takes `who` and `proof` only (422) | `tests/test_r10_review.py::test_a_skin_result_with_anything_but_who_and_its_tally_is_refused_whole`, `::test_skins_door_takes_whose_skin_and_the_proof_only` (2 failed) |
| 4 | LOW | `src/jarvis/api/static/console-coach-care-checks.js:210` (the survey's `shoot`) | After "Retake" or "Next photo" the fall survey kept the last photo (unblurred, in the pane's memory, off screen) until another was taken or he went back; the plan empties the photo on Confirm, Retake and Back | The survey's camera step drops the last photo and its blurred copy first | `tests/test_r10_d_pane.py::test_a_survey_photo_is_emptied_on_retake_and_on_the_next_photo` (both cases red: 640 pixels wide after the tap) |
| 5 | LOW | `tests/test_r8_not_medical.py`; the guide's and the Book's C107 | The care scan held every R10 console file, module, route and eval view, but not the owner-facing cards C104 to C109 (the Book's pages and the guide's own; R9.1's review put C100 to C103 under the kitchen scan). They name what Care never says, and C107 said "none gives an angle, a band, a dose or a diagnosis" | The cards reach the care scan; the one shape let through is a "never ..." list of the plan's own nouns ("JARVIS never gives a diagnosis, a medicine or a dose of its own", 'never "medicine"'), with negative controls ("Never skip a dose." is caught); C107's two sentences say "never give" | `tests/test_r8_not_medical.py::test_r10s_cards_in_the_book_and_the_guide_pass_the_care_scan` (red on C107), `::test_only_a_never_list_of_the_plans_own_nouns_is_let_through` (5 controls) |
| 6 | LOW | `src/jarvis/api/static/console-care.css` (the skin result's tiles) | At 390 px the skin result's "Where" tile cut "Bottom right" to "Bottom r..." (the smoke run's real measures; the console's tile is one line by design, for numbers); the mockup's "Top right" fitted | That tile's words wrap inside it: one layout line, no new colour, font or component | `tests/browser/test_r10_care_pane.py::test_the_where_tile_shows_its_whole_direction_at_phone_width` (red: clipped) |
| 7 | LOW | `src/jarvis/api/static/console-coach-care-people.js:197` (`paintReadings`) | With one thermometer reading kept, Readings said "Last 1 readings" (and its chart "last 1 temperatures"; seen on the smoke run's screenshot) | "Last reading" and "last temperature" for one | `tests/test_r10_d_pane.py::test_one_thermometer_reading_is_the_last_reading_never_last_1_readings` (red for one reading) |
| 8 | LOW (the Book writer's note) | `docs/architecture/JARVIS-Architecture.md` (its opening, the cards of those releases, section 11) | The cards and the opening still said R5.2, R6.3.1, R6.4, R7, R11.1, R13, R13.1, R14 and R18 were "not yet deployed"; each was merged to main (PRs #30 to #45) before R9.1's merge, and main is what runs | They say live; R18's phone app and the two laptop programs still say they wait for his own first run. The guide v10.0.2; R13.1's docs pin moves with the words | `tests/test_r10_review.py::test_no_card_of_a_live_release_says_not_yet_deployed` (red on the old guide) |
| 9 | LOW (the Book writer's note) | the guide's section 11; `pg_chapter_planned` (page, narration, flowchart); the tour's `roadmap.next` | The roadmap named the medicine station (rows 279 and 280) as next, but nothing is decided | The first row is "Nothing decided yet" and says what each remaining free item waits on: the medicine station on a camera he chooses, R12's smart-home extras on his list of devices, gesture control and the 3D maps on his approval, the wardrobe extras on his use; the tour says "Next: Nothing decided yet." | `tests/test_r10_review.py::test_the_roadmap_names_no_next_build_until_the_owner_chooses` (red: "Medicine station"); the pin in `tests/r63_fakes_a.py` |
| 10 | LOW | `src/jarvis/buildbook/book/narration/module_coach.md` | The coach module's narration runs about 46 minutes (the Book writer's note; R9.1's was 37) | **Left**: the Book's tooling keeps one narration per module page, so a split is a new page and narration, the Book writer's call, not a simple change | — |
| 11 | LOW | the Book's private checks | The owner-address check did not run (`JARVIS_OWNER_EMAILS` unset in this sandbox) and the private words file is not here: the private-word guard ran with the in-repo hashes only (the Book writer's note; nothing invented) | **Left**: the Workshop's run with both | — |
| 12 | LOW | `evals/faces/run.py` (843 lines) | Over the ceiling | **Left**: it was 811 on `main`; R10's 32 lines are D16's fix (the plan put it there, 4.11); an eval harness, like a test file | — |
| 13 | LOW | `src/jarvis/coach/care/store.py` (`forget_person` → `drop_readings`) | Removing a person skips a readings day whose record won't open (it can't be read to tell whose readings it holds), so such a day keeps theirs | **Left**: nobody can read it either; the sweep deletes it after his keep days, and Privacy's "Care readings and checks" delete removes it whole; refusing the removal would let one bad day block it for ever | — |
| 14 | LOW | `console-coach-care-checks.js` (the bed incline's photo way) | The side photo of the bed is shown unblurred while he taps the backrest and the bed (a person may lie on it) | **Left**: the plan blurs the survey's and the sleep set-up's photos (4.3); this one is needed for his four taps, stays in the pane's memory and goes on Confirm, Retake and Back | — |
| 15 | LOW | the photo way's level | The phone's tilt is read while the photo way's camera is open, not only after a tap (plan 4.8 says after his tap, for the sensor way) | **Left**: only the level in degrees is used (refused past 5°), never kept or sent with anything else | — |
| 16 | LOW | `care_skin/{uid}_{who}`; the skin door's audit entries | The skin document's id, `who` and count, and each audited open ("skin tracking opened: me"), say whose skin results exist, in clear (never a number) | **Left**: the plan's S2 layout and ADR-77's audit (when and which person id); every sealed store's metadata is the same (`coach`, `care_readings`); the numbers are sealed under `care` | — |
| 17 | LOW | `src/jarvis/api/console.py`, `scripts/docs/adds_traceability.py` | `ruff format --check` would reformat them | **Left**: both are unformatted on `main` too (compact tables); CI runs `ruff check`, clean | — |

No changed source file is over 800 lines now (the largest: `adds_traceability.py` 799,
`console-vision-r8.js` 797, `console-coach-care-checks.js` 783, `usecases.py` 776,
`console-vision.js` 766, `app.py` 752, `console-coach-care.js` 750); test and eval files over 800
are allowed by the rule.

**Checked and sound (no finding).**
*Consent.* Nothing is kept for anyone but him without their yes: `Readings.keep` and the skin
door's `open` and `keep` call `consent.may_keep` (no person or no current statement:
`no_consent`); `People.add` always runs `consent.check` (an adult for themselves, a child or baby
through a parent or guardian), and a Faces link only fills in a name he didn't type, never the
yes; crossing between adult and child needs the other one's yes in the same change; the yearly
question is Faces' (`renew` restarts the year; it stops nothing, as Faces'). Removing a person
(`privacy_delete` on `care:<pid>`, console only) deletes their readings, then their skin
document, then the person with their clinician's range and nebuliser references; Privacy's
"People in Care" does it for everyone and clears "Me"'s set-up. "Me" needs no yes and is sealed
the same way (`care_people`, `care_readings`, `care_skin`, AAD bound to the owner and, for skin,
to whose).
*The skin door.* `POST /v1/care/skin/open` is console only (a bearer token: 403 with Google
sign-in on), checks `care_open` for exactly "me" or that `cp_` id (`purpose_binding`'s exact
target), each time; the audit is written before the door opens (`strict`: no audit, no door),
with when and whose, never a number or the key. The view token is 32 random bytes, kept only as
its SHA-256, bound to (owner, whose), 5 minutes; `list`, `keep` and the one-result `delete` refuse
another person's or another owner's door and a closed one (C's tests); a new open closes the last
door for the same skin; at most 32 doors, the oldest closing first. Per-instance doors (the join's
known limit) can't reach another owner (the owner is in the door). Privacy's exports of skin and
"People in Care" ask for the passkey (`privacy_export`, `export:<id>`) while they hold anything
(the class stays "passkey"; the join's test).
*Privacy.* Every `/v1/care` body is a JSON object of at most 16 KB; names at most 40 characters
with no control characters, shown with `textContent` only (no `innerHTML` in any R10 file), never
in a prompt or a log (logs carry classes and counts); tallies are the registry's models with
`extra="forbid"`: temperatures, angles, reaches and changes as bounded integers, counts and fixed
labels, never a point, a box, a region or a picture; nebuliser references are colour numbers.
The console's `numbersOnly` guard refuses picture-like keys and `data:`/`blob:` strings on every
request, a passkey proof only on its two routes. The blur runs R13's `face` and `objects` on a new
canvas before a survey or sleep photo shows, and no photo shows when it can't run. Care never
reaches the AI: the coach store drops every care use (`is_care`), `coach_results` never names one,
only Care's own modules import `jarvis.coach.care`, and no brief, push, nudge, Telegram or Vitals
line reads it (the join's tests). Sealed under the `care` purpose (the 29th, never `coach`);
`care_sweep` after `meals_sweep` deletes readings and skin past his keep days.
*Not medical.* The NHS lines are `Quote`s in `thermo.py`'s own table; read again on 3 Dec 2026
against the live pages, word for word, with their review dates (adults 19 Oct 2026, children
3 Jan 2024); the CDC's questions and tips are `Quote`s in `falls.py`; the scan lets a quote
through only from its own module; 112 is on Care's home only, with its source, never beside a
reading. The care scan covers every R10 string and now the cards (row 5).
*Routes.* Every `/v1/care` route is behind `require_auth` with the owner from `current_user`;
writes spend from `write_limit("care", 60)` (reads unlimited, as R8's); ids by pattern; `days`
1 to 365; errors `{error, detail}` in plain words. `care_enabled` off: 404 `care_off`.
*The evals' seeds.* Every R10 fixture draws from `seeds(kind, split, n)` (tuning 1000 to 4999,
held-out 5000 to 9999, a 400-seed block per kind) and every suite refuses a non-held-out seed in
its bar. The review measured the closest bars again on held-out seeds no suite reads (scratch
runs outside the repository): the thermometer on 600 harder screens and 200 plain ones from seeds
8200 to 8999, **0 wrong**, 8.5 % refused, 200 of 200 plain right (the 100 unused harder screens
of its own block: 0 wrong, 17 % refused; over all 900 held-out harder screens 9.3 %, under the
10 % bar; its tuning screens 5.7 %); the fall survey on the 360 held-out rooms past the suite's 40:
recall 0.976, every one of 28 sets of 10 lit photos 10 of 10, 0 false hazards in 200; the
nebuliser's parts on 200 unread kits: recognised 0.935, a wrong part 0.001, an empty box 0.016.
`MASK_LIVE` is False, held equal to the eval's recorded answer and to the module's `LIVE` by tests;
the parts are a still `measure` that needs no person. `digits` v2 reads R8's BP screens as v1 did
(`bp_v1.mjs`).
*R9.1's follow-ups.* The kit's script and README say "run `-KitchenCamera` (or `-HomeCamera`)
first, then Check a camera until it says Works"; `W_LOGIN_NEED` names the set-up step; the batter's
target (Doubled unless he picks another) goes with Start; "cameras off" ends every running kitchen
session (`Sessions.end_all`) and only reads whether the burglar alarm is armed.
*Pins and CI.* The 10.0.0 pins all moved (the brief's grep); keyring purposes 29, `care_open`
targeted, eight tabs 4 + 4, Privacy 77 rows under the cap; no browser file imports Playwright at
its top; R10's Node tests skip without Node; nothing needs NumPy.
*Screens.* Section 3.

## 2. Contract lines, the guide and the Book

**Contract lines:** none on a frozen seam. Row 3 adds a key check inside C's `SkinService.keep`
and I0's skin-open route (bodies they already read); row 4 changes D's survey, row 6 one layout
line of D's stylesheet and row 7 two words of D's Readings.

**The guide v10.0.2:** the live wording (row 8), the roadmap (row 9), C107's line (row 5).
**The Book:** the planned chapter, its narration and flowchart (row 9; the page's two caps
held), C107's page (row 5); every page whose cited file changed was read again and restamped
(section 3). **Noted for later:** C107 and the plan (4.6, D10) say the mask is a checklist while
`MASK_LIVE` is False; a re-tune that passes the bar changes both with `MASK_LIVE`, the module's
`LIVE` and the registry in one commit.

## 3. The one final check pass

Run once each, after the fixes, never two heavy runs at once (`flock /tmp/jarvis-heavy.lock`). Two
server restarts stopped the first whole-suite run (at 83 %) and the first mock-eval run (at
R9.1's boil-over); each was run again from the start, their outputs kept outside the repository
(`/home/claude/notes/r10/review-*`).

| Check | Result |
|---|---|
| Unit suite, whole, Python 3.12 with coverage (`/tmp/venv-12`, `pytest -q --cov=jarvis` as CI runs it), head `57f0232f` (every code and test fix; later commits are the Book's restamp and this file) | **23,966 passed, 0 failed, 183 skipped** (48 min 51 s) |
| Coverage | **95.17 %** of 120,945 statements (5,839 missed); `scripts/coverage_floor.py`: floor 95 %, passes; ECC's target 80 %. R10's modules 89 % to 100 % (`coach/care/store.py` 89 %, `api/care.py` 94 %, `api/r10_wiring.py` and `coach/care/people.py` 96 %, `consent.py` and `setups.py` 97 %, `models.py`, `readings.py` and `thermo.py` 98 %, `falls.py`, `nebuliser.py`, `skin.py`, `privacy.py`, `words.py` and `ports.py` 100 %) |
| `ruff check src tests evals scripts` | clean (ruff 0.17.6) |
| `ruff format --check`, every changed Python file | 105 of 107 formatted; the two are `main`'s own (row 17) |
| `mypy src` | 1 error, the baseline (`memory/redis_store.py:67`), nothing new (1,198 files) |
| Mock evals (`evals/run_all_mock.py`'s 69 suites, `/tmp/venv-b`, each suite's exit code kept) | **69 of 69 passed**. **R10's six, gated, on held-out seeds:** `thermometer` 8 of 8 (exit 20 of 20; harder 200: 184 right, **0 wrong**, 16 refused, 8 %; 60 of 60 refused that should be; corrected rate 7.3 %; 480 band lines checked); `falls` 6 of 6 (10 of 10 photos, 16 hazards; recall 0.978 on 40 rooms; 0 false hazards in 200 photos, 526 decoys; agreement 1.0); `sleep_setup` 6 of 6 (unusable called 0.99, usable 1.0, one retake fixes 1.0); `bed_incline` 6 of 6 (sensor MAE 0.145°, photo 0.996°, clinician 313 of 313, completion 1.0); `nebuliser` 7 of 7 (parts recognised 0.944, a wrong part 0.003, an empty box 0.009; checklist equal 1.0; D10's gate shut as recorded: right by tone 0.125 to 0.917, clear masks 0.403, 2 false "covers"; shipped as the checklist); `skin` 5 of 5 (reach within 0.25 r in 0.990 to 0.997 of directions on each of six tones, colour within 2 ΔE 1.0 on each; made-up reviewer concordance 0.958). Every R10 negative control fails its suite (**23 of 23**: 5, 4, 3, 3, 4, 4); the faces eval passes with D16's check |
| Docs | `scripts/check_doc_versions.py`: all 39 documents versioned; `scripts/arch_coverage.py`: OK (74 packages and modules, 199 console modules, 2 Scheduler jobs, 36 outside services, 149 Firestore collections); after the restamp (`5fce1145`: 7 pages and 2 narrations read again), `pages --check` and `pages --narration-check`: **197 pages, 28 narrations, 0 problems**; the PR title `v10.0.0 · R10 Care & health assist · Mark XXVIII`: OK |
| Browser (`JARVIS_BROWSER_TESTS=1`, `/tmp/venv-c`, Playwright 1.63.0, `-m browser`), head `96ba9607` (the same code as the unit run's): R10's three files and every file touching a changed screen (15: `test_r10_care_pane` 43, `test_r10_i1_scenes` 3, `test_r10_i1_smoke` 2, `test_r8_camera_setup` 11 (eight tabs 4 + 4), `test_r91_camera_setup` 7, `test_r91_kitchen_camera` 38 (the batter target), `test_r9_kitchen_pane` 87, `test_privacy` 13, `test_console` 19, `test_r8_desk_pane` 13, `test_r8_k_bp_card_ui` 18 (the BP card after `digits` v2), `test_r7_b_camera` 13, `test_r13_d_camera` 12, `test_r7_a_links` 24 (`?do=care`), `test_permissions` 3) | **306 passed, 0 failed** (about 42 min, one file at a time). Then `tests/test_r131_i1_ci.py` and the 42 unit files that read `tests/browser`: **1,646 passed, 1 skipped** |
| Screens | **436** screenshots in `/home/claude/notes/r10/review-browser/shots/` (not the repository): the Care pane's 32 states and the smoke and scenes runs', 390 × 844 and 1920 × 1080, Night and Day. Looked at as contact sheets beside the approved mockups (`r10-mockups` @ `6c49f5d` screens 1 to 4, `r10-mockups-b` @ `fc8f489` screens 5 to 8) and the earlier runs' (`/home/claude/notes/r10/smoke/`, `screens-d/`): the eight tabs 4 + 4, the two fixed lines on every screen, the 112 line on Care's home only, "This is not a safety inspection." on the survey, the blurred photo with the floor line and the path, the NHS line with its source and the baby's urgent row first, the sleep set-up's fix, the bed's gauge against the clinician's range, D10's checklist sentence, the skin door, its ring drawn from the numbers and "Bottom right" whole in its tile (row 6), "Last reading" (row 7). No clash with the mockups or the console's look; "Speak replies: Always" reads results and no Care line is a safety line (D's Node test) |

## 4. Left for the owner and the Workshop

1. **His first week** (plan section 10): every bar is on made-up photos and sensor streams; his
   phone and home are the live proof.
2. **The live mask check** stays a checklist until a re-tune passes D10's bar on held-out faces
   (clear plastic masks above all).
3. **The PR:** GitHub runs Python 3.11 and the whole browser suite; the workbook marks the six
   rows Done after the merge, so the traceability pointers say "not Done" until then (expected).
4. **The Book's private checks** (row 11): the owner-address check and the private words file.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.1 | 3 Dec 2026, 10:58 IST | R10 | First edition (a draft was pushed at 07:20 IST when the server restarted; completed with the final check pass): 2 MEDIUM (Care's browser test after I1's phase 3; the 800-line ceiling) and 7 LOW fixed red first, 8 LOW left with reasons; the held-out re-measurements; the guide v10.0.2 and the Book; the one final check pass and its numbers | 🛠 Mark XXVIII |
