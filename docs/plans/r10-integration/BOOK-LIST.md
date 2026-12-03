Version v10.0.1 · 3 Dec 2026, 05:55 IST · Release R10 · Status: Current · Owner: 🛠 Mark XXVIII

# R10 "Care & health assist": the Build Book's list after the catalogue and the pages

Branch `r10-book`, from `r10-i1` @ `55a60ae8` (I1 phase 2). The guide's cards, the module map, the
traceability pointers and the plan as built were written first; the finished join (`r10-i1` @
`cfd16d5c`: phase 3, the nebuliser's parts with no person, the four screens' scenes run and their
fixes, `I0-SEAMS.md` v10.0.4, `I1-NOTES.md` v10.0.5) merged in as `4d1c35a7` before any page was
stamped, so nothing was stamped twice. The method is R9.1's (`docs/plans/r9-1-integration/BOOK-LIST.md`)
and R6.3.1's (`docs/plans/r6-3-1-book-at-build.md`): the Workshop writes the Book at build time,
JARVIS never calls an AI for it. The lists below come from `PYTHONPATH=src python -m
jarvis.buildbook.gen pages --list`, `pages --check` and `pages --narration-check` on this branch.
Pages are public: each passes the scrubber, the owner-address check and the private-word guard
(the hashed words in `gen/redact.json`); none cites or quotes the private design document.

**Now:** `pages --check` (strict): **197 pages ok, 28 narrations ok, 0 problems**;
`pages --narration-check`: **28 ok**; `evals/r6_3/run.py --mock`: **30 of 30** (the negative
control fails the suite); `python -m jarvis.buildbook.gen --check`: R10, 197 pages written, 0 the
generator's, two builds byte-identical.

## 1. What the catalogue now has

- **Guide v10.0.1** (`docs/architecture/JARVIS-Architecture.md`), cards in module **`coach`**, as
  the plan's section 5 names them, each written from the code: **C104** People in Care and their
  yes (L3: whose care, each person's own yes `cc1` by Faces' rule, "me"'s set-up `MeCare`, the
  sealed store under the keyring's `care` purpose, the routes, removal with `privacy_delete`
  on `care:<id>`, Privacy's three rows with export and delete behind the passkey, `care_sweep`),
  **C105** Thermometer readings (L5, `digits` v2 L2: the point, the unit, four digits, the letters
  line, the BP refusal; the one sure line with one decimal point; the NHS's own band lines from
  the server's rows; what is kept), **C106** Fall-hazard survey (L5: the floor line and path, the
  three findings and the dim question, the CDC's checklist word for word, the server's refusals),
  **C107** Set-up checks (L5: the sleep-study camera's rules, the bed incline's two gravity
  readings or the photo way against his clinician's range, the nebuliser's parts on still
  photos and the shut D10 gate), **C108** Skin tracking (L5: the `care_open` door audited first,
  the 80 areas against the person's own skin, the reviewer's answer, `care_skin`) and **C109**
  Camera → Care (L1: the eighth tab 4 + 4, `?do=care`, the blur before a photo shows, the
  request guard, Voice on). One R10 sentence each in **C11, C51, C52, C53, C59, C63, C84, C85,
  C87, C89, C99, C100, C102 and C103** (R9.1's three follow-ups among them); **C100 to C103** now
  say R9.1 is live since 2 Dec 2026. Also: the opening, the layers table, 2.1, 6.2 (the three
  collections), 6.4 (`care`), 6.6, section 10 (Care proved on made-up data), the roadmap (R10's
  row removed as built; **Medicine station**, rows 279 and 280, next; then Later), the glossary
  (Care, STEADI, Tilt sensor), the edition notes and the change log.
- `scripts/arch_coverage.py`: **OK** (74 packages/modules, 199 console modules, 2 Scheduler jobs,
  36 outside services, 149 Firestore collections); `tests/test_arch_coverage.py` passes.
  **`scripts/arch_coverage.json` is unchanged**: R10 adds no outside service, no secret-shaped
  setting and no API host, and the file holds none of the brief's other items: the three
  collections (`care_people`, `care_readings`, `care_skin`), the ten console modules and the
  package are found from the code and named in C104 to C109's fields; the `/v1/care` routes and
  `care_enabled` are named in C104 (the check reads no routes or plain switches).
- **Module map** (`src/jarvis/buildbook/gen/modules.py`): C104 to C109 join **`coach`**.
- **Pins moved:** 109 cards (`tests/test_r63_modules.py`, `test_r63_refs_services.py`,
  `test_r63_a_facts_real.py`, `tests/r63_fakes_a.py` `cards.count`, `evals/r6_3/facts.py`), 197
  pages, `coach`'s cards to C109, the tour's `roadmap.next` "Medicine station" (`roadmap.after`
  stays "Later"); the eval's settings count **209 → 211** (`evals/r6_3/facts.py`: I0 moved the
  test's pin for `care_enabled` and `care_keep_days` but not the eval's). Modules (20), chapters
  (28), screens (24) and services (36) are unchanged.
- **The traceability map** (`scripts/docs/adds_traceability.py`): reviewed pointers for R10's six
  rows, each the use case that does the row's job on the phone (260 `console-coach-thermo.js`,
  261 `console-coach-fallsurvey.js`, 264 `console-coach-sleepcam.js`, 265 `console-coach-skin.js`,
  273 `console-coach-incline.js` (the registry's module; the sensor way's pure rule is
  `console-coach-tilt.js`), 278 `console-coach-nebuliser.js`); the workbook module "Care & health
  assist" now homes in `jarvis.coach` (with `jarvis.coach.care`), `jarvis.api` and the console
  beside vision, not `jarvis.health` (the systems check). Its unit tests pass (23). A scratch run
  against workbook v13.1.16 (written to `/tmp`, deleted): no module without a home; the six rows
  are reported "not Done (Pending)" on standard error until the workbook marks them Done.
- **The plan as built** (`docs/plans/r10-care.md` **v10.0.3**, a change-log row "as built"), each
  correction checked against the code: `sleep-setup`'s tasks `objects quality measure` (the pane's
  own `pose` on the day photo) and its 36 night cells; skin for "Me" (`care_open` and
  `care_skin/{uid}_{who}` take "me") and one result deleted through the door; "me"'s set-up
  (`PUT /v1/care/people/me`); `GET /v1/care` returning `me`, `checks`, `mask_live`, the sources'
  rows and the CDC `checklist`; the remove's `privacy_delete` on `care:<pid>`; exports behind the
  passkey; D10's gate shut (`MASK_LIVE` False, the mask his checklist, a live result refused); the
  nebuliser's still `measure` path while `MASK_LIVE` is False and its live `pose` path behind
  `MASK_LIVE` and the module's `LIVE` (phase 3); the thermometer's one sure line with one decimal
  point; `digits` v2's letters line and the BP's unit refusal; the bed's angle between two
  gravity readings and the photo way's `level`; the nebuliser's nearest signature; the skin's
  reach (halfway to the next area out) and change (without the first ring and the edge); the fall
  survey's server refusals; the pane's segmented control, "You" in Settings, no photo when the
  blur can't run, results read only with "Speak replies: Always"; `app.py` 752 lines; the batter
  target as built.

## 2. Pages and narrations

**197 pages ok** (109 cards). Since `55a60ae8`, 57 page files changed:

- **Written new and stamped (6):** `pg_card_c104` to `pg_card_c109`.
- **Rewritten and stamped (19):** `pg_chapter_planned` (failing before: R10 built, its plan and
  limits, the medicine station next, then Later; its flowchart's nodes cite
  `docs/plans/r10-care.md`), `pg_module_coach` (Care on the phone; its flowchart's photo node
  "Kitchen or Care, one photo"), `pg_card_c02` (Care's routes), `c51` (`care`), `c52`
  (`care_open`), `c59` (the six gated suites), `c63` and `c84` (`digits` v2), `c85` and `c100` (the
  kit's set-up step before Check a camera), `c87` (the BP refuses a point or a unit; Care's checks
  in the registry), `c89` (the coach store refuses care), `c102` (cameras off ends every session),
  `c103` (the batter's target), `pg_chapter_data`, `pg_module_android` (`?do=care`),
  `pg_module_delivery`, `pg_screen_camera` (the eighth tab, cameras off), `pg_service_firestore`.
- **Restamped, words unchanged (32):** each changed file read (the version, `console.py`'s
  `R10_ASSETS`, `app.py`'s three wiring lines, `personal.py`'s Privacy sources, `tick_wiring`'s
  `care_sweep`, `console-r7.js`'s load line, the camera check's words, the registry's care spot,
  the module map): `pg_chapter_what`, `_costs`, `_example`, `_setup`, `pg_module_approvals`,
  `_book`, `_calls`, `_console`, `_home`, `_vitals`, `_wardrobe`, `pg_card_c01`, `c39`, `c55`,
  `c57`, `c61`, `c62`, `c67`, `c72`, `c74`, `c91`, `c92`, `c93`, `c94`, `c95`, `c98`, `c99`,
  `c101`, `pg_screen_show`, `pg_service_cloud_run`, `_cloud_scheduler`, `_google_drive`. (The
  commit `8c55fc0b` says 25 rewritten and 24 restamped; the counts above, from the diff, are
  right.)

**28 narrations ok.** Rewritten and stamped (8): `story_planned` (whole: R10 built, its limits,
the medicine station next, then Later), `module_coach` (C104 to C109 told after C103 and before
Google Cloud Storage; Care on the module page, its own key, the mask a tick while its live check
is shut; one R10 line each for C84, C85, C87 (two), C89, C100, C102, C103; 27 pages, about 46
minutes), and one or two R10 lines in `story_data`, `module_console`, `module_home`,
`module_approvals`, `module_android` and `module_delivery`.

## 3. Checks run (once, on this branch, after the I1 merge)

- `pages --check` (strict) and `pages --narration-check`: exit 0, 0 problems (above).
- `scripts/arch_coverage.py`: OK. `scripts/check_doc_versions.py`: all 39 documents pass (the
  private ADD's chapters skipped: not passed to it).
- `python -m jarvis.buildbook.gen --check`: passes (above).
- `evals/r6_3/run.py --mock`: **30 of 30**; the negative control fails the suite.
- **The Book's tests** (`tests/test_book*.py`, every `tests/test_r63*.py`, `test_r64*.py`,
  `test_r631*.py`, `test_arch*.py`, `test_r91_book_ids.py`, `test_adds_traceability.py`,
  `test_check_doc_versions.py`: 95 files): **1,680 passed, 5 skipped, 0 failed**.
- **The guide- and plan-reading seam files** (`tests/test_markdy_export.py`, `test_r7_seams.py`,
  `test_r8_seams.py`, `test_r9_seams.py`, `test_r91_seams.py`, `test_r10_seams.py`,
  `test_r11_seams.py`, `test_r11_1_seams.py`, `test_r13_seams.py`, `test_r13_i1_docs.py`,
  `test_r131_seams.py`, `test_r131_i1_docs.py`, `test_r14_seams.py`, `test_r63_modules.py`):
  **1,297 passed, 0 failed**.
- `ruff check` and `ruff format --check` on every Python file changed: clean, except
  `scripts/docs/adds_traceability.py`, which `ruff format --check` already refused before this
  branch (its tables keep their hand layout; `ruff check` is clean).
- **Not run here:** the owner-address check needs `JARVIS_OWNER_EMAILS`, which this sandbox does
  not set; no private words file is here either (the pages' private-word guard reads the hashes in
  `gen/redact.json`, which ran). None was invented.

## 4. Notes for the review

1. **The roadmap's next row is "Medicine station"** (rows 279 and 280, Pending until he chooses a
   camera), not a release number: the tour now says "Next: Medicine station. After that: Later."
   If the review prefers R12 first, the guide's row and `tests/r63_fakes_a.py` move together.
2. **`module_coach`'s narration is about 46 minutes**, over the authoring guide's 14 (R9.1's was
   about 37): splitting the coach chapter (Care as a module of its own) is a later Book decision.
3. **"Not yet deployed"** stays on R10's cards C104 to C109 until the PR deploys; older releases'
   cards (R5.2, R13.1, R14, R18) still say "not yet deployed" though the workbook says they are
   live, left for the review as before.
4. **C107 and the plan describe the nebuliser as phase 3 left it:** parts measured on stills with
   no person while `MASK_LIVE` is False; a re-tune that passes D10's bar must move the registry
   back to `pose measure` (live), and then the guide's C107, the plan's 4.6 and the coach pages
   change with it.
5. **The traceability pointers** show only once the workbook marks rows 260, 261, 264, 265, 273
   and 278 Done; until then the script reports them on standard error, by design.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.1 | 3 Dec 2026, 05:55 IST | R10 | First edition: the catalogue (guide v10.0.1, C104 to C109 in `coach`, R10 lines in 14 cards, R9.1 live), `arch_coverage.json` unchanged with the reason, the pins (109 cards, 197 pages, the roadmap's next, the eval's settings count), the traceability map's R10 pointers and Care's home, the plan as built (v10.0.3, the nebuliser's two paths after phase 3), 6 pages written, 19 rewritten, 32 restamped, 8 narrations; the strict checks, the mock eval and the Book's tests after the I1 merge; notes for the review | 🛠 Mark XXVIII |
