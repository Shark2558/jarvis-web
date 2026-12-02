Version v9.1.1 · 2 Dec 2026, 10:40 IST · Release R9.1 · Status: Current · Owner: 🛠 Mark XXVIII

# R9.1 "Your kitchen camera": the Build Book's list after the catalogue and the pages

Branch `r9-1-book`, from `r9-1-i1` @ `657c8ee`; the finished join (`r9-1-i1` @ `1744a85`: the
smoke run's fixes and `I1-NOTES.md`) merged in as `8d95690` after the guide's cards and before any
page was stamped, so nothing was stamped twice. The method is R9's (`docs/plans/r9-integration/BOOK-LIST.md`)
and R6.3.1's (`docs/plans/r6-3-1-book-at-build.md`): the Workshop writes the Book at build time,
JARVIS never calls an AI for it. The lists below come from `PYTHONPATH=src python -m
jarvis.buildbook.gen pages --list`, `pages --check` and `pages --narration-check` on this branch.
Pages are public: each passes the scrubber, the owner-address check and the private-word guard
(the hashed words in `gen/redact.json`); none cites or quotes the private design document.

**Now:** `pages --check` (strict): **191 pages ok, 28 narrations ok, 0 problems**;
`pages --narration-check`: **28 ok**; `evals/r6_3/run.py --mock`: **30 of 30** (the negative
control fails the suite); `python -m jarvis.buildbook.gen --check`: R9.1, 191 pages written, 0 the
generator's, two builds byte-identical.

## 1. What the catalogue now has

- **Guide v9.1.1** (`docs/architecture/JARVIS-Architecture.md`): cards **C100** Kitchen camera on
  the home laptop (L6: the second runtime with no pose and no faces, `measure` and `objects` on the
  laptop, his set-ups kept there, the no-cloud gate `PassBook`, the Kitchen spot and its own coach
  switch, `kitchen_seen`, the cloud's sealed `kitchen_camera` document, the coach part's sessions,
  the 2-minute grace, Privacy's two rows, the kit 0.4.0 and `-KitchenCamera`), **C101** Tiffin,
  lid clips and prep (L5: the box's ring, fill from `mean`, the clips' distances, prep filled at 8,
  his lists and prep plans, the held tiffin check), **C102** Boil-over, batter and cooking steps
  (L5: six bands, a warning at 4 of 6, an extra warning only, spoken with Voice off and pushed as
  `kitchen_boil_over` with no off switch; the batter's rise and trend, the brief's line; the steps'
  events and the D11 gate; sessions and step tags) and **C103** The Kitchen camera section and the
  set-up page (L1: the pane's two-way choice, the section, the banner and its watchdog, Helpers'
  two sections, the local phrases, the routes, `localhost:8098/kitchen`, D15), all written from
  the code. They name `console-coach-kitchen-camera.js` and the collection `kitchen_camera`, the
  two misses I1 left. One R9.1 sentence each in **C60, C85, C86, C87, C88, C98 and C99**; **C93**
  now says once that Privacy's "Your recorded routines" row lists, exports and deletes the
  recordings with the passkey (`coach/privacy.py:routines_row`, wired in `r8_wiring`), the
  contradiction of gap **G59** gone. Also: the opening (R9 live since 2 Dec 2026; R9.1 built and
  joined on made-up footage), the layers table, 2.1, 6.2 (`kitchen_camera`), 6.5, 6.6, section 10
  (the kitchen camera proved on made-up footage), the roadmap (R9.1's row removed as built; **R10
  Care & health assist** next, from workbook rows 260, 261, 264, 265, 273, 278–280; "an 11th
  core skill" dropped from Later, as 2.1 says it is built), the glossary (Boil-over watch, Kitchen
  camera, ONNX / onnxruntime, Set-up still), the edition notes and the change log.
- `scripts/arch_coverage.py`: **OK** (74 packages/modules, 189 console modules, 2 Scheduler jobs,
  36 outside services, 146 Firestore collections); `tests/test_arch_coverage.py` passes (50).
  **`scripts/arch_coverage.json` is unchanged**: R9.1 adds no outside service, no secret-shaped
  setting and no API host (the laptop runs onnxruntime locally; the SSD file's address is a
  download in the kit, not an API host the inventory reads). The collection is found from the
  code and named in C100's "Data it keeps".
- **Module map** (`src/jarvis/buildbook/gen/modules.py`): C100 to C103 join **`coach`**, as R9's
  C96 to C99 did. `modules.py` sorts card ids with its own standard-library helper again: I0's
  S16 import of `facts_model.by_card` (which needs Pydantic) broke
  `tests/test_r63_refs_services.py::test_the_moved_modules_are_standard_library_only[modules.py]`.
- **Pins moved:** 103 cards (`tests/test_r63_modules.py`, `test_r63_refs_services.py`,
  `test_r63_a_facts_real.py`, `tests/r63_fakes_a.py` `cards.count`, `evals/r6_3/facts.py`), 191
  pages, `coach`'s cards to C103, the tour's `roadmap.next` "R10, Care & health assist"
  (`roadmap.after` stays "Later"); the eval's settings count **208 → 209** (`evals/r6_3/facts.py`:
  I0 moved the test's pin for `kitchen_camera_enabled` but not the eval's, so `facts:index`
  failed). Modules (20), chapters (28), screens (24), services (36) and T14's 13 are unchanged.
- **The traceability map** (`scripts/docs/adds_traceability.py`, gap **G77**): reviewed pointers
  for R9's Done rows (175 the fridge coach, 176 `helpers/kitchen/stock.py`, 241 the dish coach,
  242, 245, 250–253, 255, 256, 258 their console coaches, 400 `console-voice-safety.js`) and R9.1's
  rows (243 `tiffin.py`, 244 `prep.py`, 246 `cook_steps.py`, 249 `boil_over.py`, 257 `batter.py`,
  259 `latch.py`, 401 `console-coach-kitchen.js`); the Kitchen, Kitchen & nutrition and Vision
  engine modules' homes now hold `meals`, `coach` and the console. A scratch run against workbook
  v13.1.15 (written to `/tmp`, deleted): no module without a home; R9.1's seven rows are reported
  "not Done (Next up)" on standard error until the workbook marks them Done.
- **The plan as built** (`docs/plans/r9-1-kitchen-camera.md` **v9.1.3**, a change-log row "as
  built"), each correction checked against the code: boil-over's six lightness bands in the rim
  box and a warning at 4 of 6 (`boil_over.py:SLICES`, `WARN_LINE`; `level` is not used), a view
  every 4 s (`view_every_s`), the extra-warning words in every view; tiffin and prep compare
  `mean` (l, a, b, spread) and the lid clips `mean` and `edges`, none uses `fill`; no outline ΔE
  ≤ 12 test (the box's ring, `STRIP_DE` 10); prep filled at 8; cooking steps' `added` without the
  prep spots (ΔE ≥ 4, settled); the batter's start is the session's first sure reading;
  `measure_asks(state, setup)`; 26 version pins, not 12 (I0-SEAMS.md); the setting in
  `config_coach.py`; owner step 3 names `-KitchenCamera`, which the join added to
  `setup-windows.ps1` (with `-Off`; also asked after `-Update`).

## 2. Pages and narrations

**191 pages ok** (103 cards). Since `657c8ee`, 59 page files changed:

- **Written new and stamped (4):** `pg_card_c100`, `pg_card_c101`, `pg_card_c102`, `pg_card_c103`.
- **Rewritten and stamped (26):** `pg_chapter_planned` (failing before: R9.1 built, its plan, R10
  next; and its flowchart, whose nodes now cite `docs/plans/r9-1-kitchen-camera.md`),
  `pg_module_coach` (the kitchen camera; its flowchart's home node "Home and kitchen cameras" and a
  "kitchen: no faces" connector), `pg_card_c02`, `c38`, `c39`, `c46`, `c59`, `c60`, `c85`, `c86`
  (the object model now comes with the kit), `c87`, `c88`, `c97`, `c98` (the kitchen camera's
  use cases are offered, no longer "never offered"), `c99`, `pg_module_voice`, `pg_screen_camera`,
  `pg_screen_helpers`, `pg_service_firestore`; and seven pages whose "Since
  {{fact:release.label}}" now read "since R9.1" though written at R5.2 or R8: `pg_card_c05`,
  `c06`, `c55`, `c56`, `pg_module_vitals`, `pg_module_helpers`, `pg_service_hugging_face` (each
  now names the release that added it).
- **Restamped, words unchanged (29):** each changed file read (the version, the console's
  `R91_ASSETS`, `app.py`'s two wiring lines, `personal.py`'s Privacy sources, `selfcheck_wiring`'s
  `KitchenCameras`, the card-id patterns, `PLUGIN_ENV_KEYS`, Web Push's `camera` target, the
  alert's words, `run_all_mock.py`'s six suites, the registry's six entries): `pg_chapter_what`,
  `_costs`, `_example`, `_setup`, `_technology`, `pg_module_alerts`, `_android`, `_book`,
  `_console`, `_delivery`, `_home`, `pg_card_c01`, `c40`, `c45`, `c47`, `c57`, `c61`, `c62`,
  `c63`, `c89`, `c92`, `c93`, `c94`, `c95`, `pg_screen_voice`, `pg_service_cloud_run`,
  `_cloud_scheduler`, `_google_drive`, `_redis`.

**28 narrations ok.** Rewritten and stamped (10): `story_planned` (whole: R9.1 built, its limits,
R10 next; the flowchart's `care` node), `module_coach` (C100 to C103 told after C99 and before
Google Cloud Storage, the home-and-kitchen node, one R9.1 line for C85, C88, C97, C99; 21 pages,
about 37 minutes), and one line each in `module_console`, `module_home`, `module_alerts`,
`module_helpers`, `module_delivery`, `module_voice`; the "since {{fact:release.label}}" lines in
`module_calls`, `module_voice` and `module_vitals` now name R5.2 or R8.

## 3. Checks run (once, on this branch, after the I1 merge)

- `pages --check` (strict) and `pages --narration-check`: exit 0, 0 problems (above).
- `scripts/arch_coverage.py`: OK. `scripts/check_doc_versions.py`: all 38 documents pass (top-level
  `docs/plans` and `docs/architecture`; the private ADD's chapters skipped: not passed to it).
- `python -m jarvis.buildbook.gen --check`: passes (above).
- `evals/r6_3/run.py --mock`: **30 of 30**; the negative control fails the suite.
- **The Book's tests** (`tests/test_book*.py`, every `tests/test_r63*.py`, `test_r64*.py`,
  `test_r631*.py`, `test_arch*.py`, `test_r91_book_ids.py`, `test_adds_traceability.py`,
  `test_check_doc_versions.py`: 95 files): **1,680 passed, 5 skipped, 0 failed**.
- **The guide- and plan-reading seam files** (`tests/test_markdy_export.py`, `test_r7_seams.py`,
  `test_r8_seams.py`, `test_r9_seams.py`, `test_r91_seams.py`, `test_r11_seams.py`,
  `test_r11_1_seams.py`, `test_r13_seams.py`, `test_r13_i1_docs.py`, `test_r131_seams.py`,
  `test_r131_i1_docs.py`, `test_r14_seams.py`, `test_r18_review_privacy.py`,
  `test_r52_review_words.py`, `test_r52_review_selftest.py`, `test_r81_review_routines.py`,
  `test_r8_not_medical.py`): **1,334 passed, 0 failed**.
- `ruff check` and `ruff format --check` on every Python file changed: clean, except
  `scripts/docs/adds_traceability.py`, which `ruff format --check` already refused before this
  branch (its tables keep their hand layout; `ruff check` is clean).
- **Not run here:** the owner-address check needs `JARVIS_OWNER_EMAILS`, which this sandbox does
  not set; the private words file of earlier Book steps (`/tmp/r63-private/scrub-words.txt`) is
  not here either (the pages' private-word guard reads the hashes in `gen/redact.json`, which ran).

## 4. Notes for the review

1. **Cooking steps' gate is thin** (F1 0.815 against 0.8, I1-NOTES section 6): C102 and its page
   say the gate passed on made-up footage and that a recipe with no camera step goes voice-guided.
2. **G's recall gating** (I1-NOTES section 12): C101 gives both numbers (clear pictures and every
   picture); if the review chooses the strict bar, C101's "When it fails" and the plan change too.
3. **"Not yet deployed"** stays on R9's cards C96 to C99 though R9 is live since 2 Dec 2026 (the
   opening, 2.1 and the roadmap say so); as R8's cards at R9, left for the review (no page depends
   on it).
4. **R9.1's traceability pointers** show only once the workbook marks rows 243, 244, 246, 249,
   257, 259 and 401 Done; until then the script reports them on standard error, by design.
5. `module_coach`'s narration is about 37 minutes, over the authoring guide's 14 (R9's was about
   30): a split of the coach chapter is a later Book decision.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.1.1 | 2 Dec 2026, 10:40 IST | R9.1 | First edition: the catalogue (guide v9.1.1, C100 to C103 in `coach`, C93's G59, the pins, `modules.py` standard library again), the traceability map's R9 and R9.1 pointers (G77), the plan as built (v9.1.3), 4 pages written, 26 rewritten, 29 restamped, 10 narrations, the eval's settings count; the strict checks, the mock eval and the Book's tests after the I1 merge; notes for the review | 🛠 Mark XXVIII |
