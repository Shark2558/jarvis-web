Version v9.0.2 · 1 Dec 2026, 21:10 IST · Release R9 · Status: Current · Owner: 🛠 Mark XXVII

# R9 "Kitchen & nutrition vision": the Build Book's list after the catalogue and the pages

Branch `r9-book`, from `r9-i1` (`1b88a70`: R9's I0 and builders A to D joined), then `r9-i1` @ `3b7b172`
(builder E joined) merged in (`86ac867`); sections 1 to 6 are the step before E, section 7 the step after. The method is R8's (`r8-book`'s `BOOK-LIST.md`, `docs/plans/r6-3-1-book-at-build.md`):
the Workshop writes the Book at build time, JARVIS never calls an AI for it. The lists below are the
output of `PYTHONPATH=src python -m jarvis.buildbook.gen pages --list`, `pages --check --allow-missing`
and `pages --narration-check` on this branch's head. Pages are public: each passes the scrubber, the
owner-address check and the private-word guard; none cites or quotes the private design document;
the R9 pages were also run through the kitchen's not-medical scan (`jarvis.meals.words.kitchen_hits`)
by hand: no hit (the scan itself does not read Book pages).

**Now (after E's join):** `pages --check` (strict, no `--allow-missing`): **187 pages ok**;
`pages --narration-check`: **28 narrations ok**; `evals/r6_3/run.py --mock`: **30 of 30**.
**C99 is the last two-digit card id; R9.1 widens the card-id patterns** (section 5, note 1) before
its first card, C100.

## 1. What the catalogue now has

- **Guide v9.0.1** (`docs/architecture/JARVIS-Architecture.md`): cards **C96** Meal log and dish
  learning (L5: the dish coach and his fingerprint library, the meal service, the starter list, the
  balanced plate beside ICMR-NIN's "My Plate for the Day", "Ask Claude about this dish", the `meals`
  tool, two Privacy rows), **C97** Labels and pantry stock (L5: the label scanner and its server
  rules, the pantry from a photo, the receipts' items, stock with running low and best-before, the
  expiry nudge, the basket's food groups, the spoken jar), **C98** Kitchen measures (L2: `still()`,
  `measure`, the registry's kitchen spot and R9.1's waiting six; fill level with the water log's
  Undo, ripeness, trim yield, browning, the door seal) and **C99** The Kitchen pane (L1: written
  from the plan's 4.8 and 4.10 and the approved mockups, marked "checked again when E's work
  joins"; it names E's files and row 400's `console-voice-safety.js`). They name the `meals`
  package, the 17 new console modules and the collections `kitchen_meals`, `kitchen_dishes` and
  `kitchen_products`. One R9 sentence each in **C60** (stock, running low, the brief's line, the
  expiry nudge), **C84** (the one-photo driver and `measure`), **C87** (the registry's kitchen spot)
  and **C91** (row 400: E's change sends the Workout pane's speech through the one speak helper;
  until it joins, Voice off still mutes the handstand's lines). Also: the opening (R8 and R8.1 live
  since 1 Dec 2026), the layers table, 2.1's skills row, 6.2 (three rows, and the kitchen
  document's stock), 6.5 (the paid dish check's one photo), section 10 (the kitchen coaches proved on
  synthetic data only), the roadmap (R9's row removed as built; **R9.1 "Your kitchen camera"** next),
  the glossary (Delta E, Dish fingerprint, FSSAI nutrition table, Kitchen pane, My Plate for the Day,
  One-photo driver), the edition line and the change log. `scripts/arch_coverage.py`: **OK** (74
  packages/modules, 188 console modules, 2 Scheduler jobs, 36 outside services, 145 Firestore
  collections). `scripts/arch_coverage.json` is unchanged: R9 adds no outside service or API host
  (the paid check reuses Anthropic through R11.1's picture path; the receipts' items reuse Gmail).
- **Module map** (`src/jarvis/buildbook/gen/modules.py`): C96 to C99 join **`coach`** ("Camera
  coaches and vision"), as R8.1's C91 to C95 did. No new module: the kitchen coaches are camera
  coaches in the Camera panel's Kitchen pane, a new module would move the tour's chapter names
  (`console-book-tour.js`) and the module, chapter and T14 pins for no gain, and its chapter would
  be held for E anyway. `meals` was placed in **L5** in `gen/layers.py` at I0. **C99 is the last
  card id the guide's `Cnn` headings can take** (see section 5).
- **No new screen or service page.** Camera → Kitchen is a pane of the Camera panel (no dock tab,
  ADR-35), told on `pg_screen_camera` (a Kitchen tab) and on C99.
- **Pins moved** (the tests and the eval that count the catalogue): 99 cards (`tests/test_r63_modules.py`,
  `tests/test_r63_refs_services.py`, `tests/test_r63_a_facts_real.py`, `tests/r63_fakes_a.py`
  `cards.count`, `evals/r6_3/facts.py`), 187 pages, `coach`'s cards C84 to C89 and C91 to C99; the
  loose-card fixture is **C00** now (never a card; C96 is placed), in `tests/test_r63_modules.py`
  and `tests/test_r63_a_pages.py`; the tour's `roadmap.next` is "R9.1, Your kitchen camera"
  (`roadmap.after` stays "Later"). Modules (20), chapters (28), screens (24), services (36) and
  T14's 13 are unchanged.
- **The generator's settings reader** (`src/jarvis/buildbook/gen/code.py`, found by the one test
  run): it read only the base classes `config.py` imports, so I0's `KitchenVisionConfig` (a base
  of `config_coach.CoachConfig`) and its `kitchen_vision_enabled` and `kitchen_ask_enabled` were
  missing from the Book (`tests/test_book_gen_code.py` failed). `_class_fields` now reads a base's
  own bases first (reversed MRO, at most `BASE_DEPTH` deep); the pins move to 208 settings
  (`tests/test_r63_a_facts_real.py`, `evals/r6_3/facts.py`), and `tests/test_book_gen_plans.py`'s
  real-plans check now expects R9's plan first (I0's version bump had left it at R8).

## 2. Pages and narrations

**187 pages: 177 ok, 9 stale (deferred), 1 missing (deferred).**
**28 narrations: 27 ok, 1 failing (deferred).**

**Written new and stamped (3):** `pg_card_c96`, `pg_card_c97`, `pg_card_c98`.

**Rewritten and stamped (8):** `pg_chapter_planned` (failing before: R9 built, R9.1 next; and its
flowchart `flows/pg_chapter_planned.json`, whose nodes cite `docs/plans/r9-kitchen.md`),
`pg_card_c84` (the one-photo driver and `measure`), `pg_card_c87` (the registry lists the kitchen
coaches), `pg_screen_camera` (the Kitchen tab), `pg_module_android` (the Kitchen pane's launch
address), `pg_card_c04` (the meals stay off on Telegram), `pg_service_firestore` (the kitchen's
sealed records, `r9_wiring.py` new to it), `pg_service_frankfurter` (the paid dish check's rate,
`r9_wiring.py` new to it).

**Restamped, words unchanged (36):** each changed file was read; what the page says stays true
(the version, the kind tables' `nudge_expiry`, the wiring's R9 lines, the register's `meals`, the
console's R9 assets, the evals' R9 suites, the module map). `pg_chapter_what`, `pg_chapter_example`,
`pg_chapter_answers`, `pg_chapter_setup`, `pg_chapter_technology`, `pg_chapter_costs`,
`pg_module_console`, `pg_module_brain`, `pg_module_alerts`, `pg_module_vitals`, `pg_module_approvals`,
`pg_module_delivery`, `pg_module_book`, `pg_module_wardrobe`, `pg_module_calls`, `pg_card_c01`,
`pg_card_c28`, `pg_card_c45`, `pg_card_c46`, `pg_card_c47`,
`pg_card_c55`, `pg_card_c57`, `pg_card_c59`, `pg_card_c62`, `pg_card_c67`, `pg_card_c68`,
`pg_card_c72`, `pg_card_c74`, `pg_card_c89`, `pg_card_c92`, `pg_card_c93`, `pg_card_c94`,
`pg_card_c95`, `pg_service_cloud_run`, `pg_service_cloud_scheduler`, `pg_service_google_drive`.

**Narrations rewritten and stamped (6):** `story_planned` (whole), `module_android`,
`module_integrations`, `module_vitals`, `module_home`, `module_console` (one line each).
`module_home` and `module_console` were stamped against the current words of their deferred pages
(`pg_module_home`, `pg_card_c63`, `pg_card_c02`): if E's join changes those pages' words, they go
stale again and need a re-stamp; a restamp of a page's `sources` alone doesn't stale them.

## 3. Deferred until builder E joined (and why) — all written after the join (section 7)

These cite builder E's files, which change when E joins (`console-coach-kitchen*.js`,
`console-kitchen.css`, `console-helpers-kitchen.js`, `console-camera.css`,
`console-coach-workout.js`, `console-voice-safety.js`), so writing them now would be redone:

| Id | Status now | Cites E's | After E |
|---|---|---|---|
| `pg_card_c99` | missing | all of them but `console-coach-workout.js` | write it from E's code; first check card C99 in the guide against the code and correct it (it was written from the plan and mockups) |
| `pg_card_c91` | stale | `console-coach-workout.js` | the Workout pane's speech through `console-voice-safety.js` (row 400); update the guide's C91 sentence ("until that change joins, Voice off still mutes them") |
| `pg_card_c02` | stale | every E file (it cites `src/jarvis/api/`) | restamp; R9's `kitchen_vision.py`, `r9_wiring.py`, `console_r9_assets.py` are new to it |
| `pg_card_c60` | stale | `console-helpers-kitchen.js` | Helpers → Kitchen's new sections; stock, `receipt_items.py`, `stock.py`, `expiry.py` are new to it |
| `pg_card_c63` | stale | `console-camera.css` | restamp (the tabs 4 + 3) |
| `pg_module_coach` | stale | every E file (its cards' files) | rewrite with C96 to C99, and its flowchart |
| `pg_module_helpers` | stale | `console-helpers-kitchen.js` | the kitchen's stock line, the expiry nudge, Helpers → Kitchen |
| `pg_module_home` | stale | `console-camera.css` | restamp |
| `pg_screen_voice` | stale | `console-voice-safety.js` (new to it) | row 400's safety lines |
| `pg_screen_helpers` | ok now | `console-helpers-kitchen.js` | goes stale at E's join |
| narration `module_coach` | failing | its chapter holds C91, C99 and `pg_module_coach` | write after the pages: tell C96 to C99 in the chapter's order, after C95 and before `pg_service_google_cloud_storage` (the missing C96 cue is what makes the check also say the service has no line) |
| narrations `module_helpers`, `module_voice` | ok now | their chapters hold `pg_card_c60`, `pg_module_helpers`, `pg_screen_helpers`, `pg_screen_voice` | re-check and re-stamp once those pages change |

`pages --check --allow-missing` and `pages --narration-check` report only these ids.

## 4. Checks run (once, on this branch)

- `scripts/arch_coverage.py`: OK. `scripts/check_doc_versions.py`: all 37 documents pass.
- `python -m jarvis.buildbook.gen --check`: passes (R9, 186 pages written, 1 the generator's,
  two builds byte-identical).
- `pages --check --allow-missing`: exit 1, only the deferred pages above.
  `pages --narration-check`: exit 1, only `module_coach`.
- The Book's suites (every `tests/test_r63*`, `test_r64*`, `test_r631*`, `test_book*`, `test_r6_*`,
  `test_r62*`, `test_r61*`, `test_arch*`: 112 files) and `evals/r6_3/run.py --mock`: section 6.
- `ruff check` and `ruff format --check` on every Python file changed: clean.

## 5. Notes for the join, the review and R9.1

1. **C99 is the last two-digit card id.** The guide's card headings and ids are matched as `C\d{2}`
   in `buildbook/facts_model.py` (`CARD_ID`), `gen/facts_guide.py` (`_HEAD`), `gen/modules.py`
   (`_CARD`), `writer/checks.py` (`_CID`) and `writer/packs.py` (`_CARD`, and the `C\d{2}` in
   `pages`' sources). R9.1's first card (C100) needs these, the page ids and their tests to take
   three digits first (a small seam change; not this step's).
2. **"Not yet deployed" words.** R8 and R8.1 are live since 1 Dec 2026 (v8.1.0, hotfix v8.1.1); the
   guide's opening and roadmap now say so, but cards C84 to C95 and the R18 and R5.2 sentences
   still say "not yet deployed" (left for the review; no page depends on them).
3. **C98's water routes**: `/v1/kitchen/water` is I1's contract line on S7; C98 and its page tell it.
4. The kitchen's not-medical scan is not run on Book pages by any test; two R8 pages
   (`pg_card_c87`, `pg_service_firestore`) hold phrases it would flag ("never a diagnosis or dose",
   "you have run"), written before R9.

## 6. Test and eval results

- **The one run** of the 112 Book files (under the heavy lock, after the catalogue and the pages):
  **2,029 passed, 5 skipped, 2 failed**. Both failures came from I0's changes, not the catalogue:
  `tests/test_book_gen_code.py::test_settings_are_read_from_config_by_ast_names_and_descriptions`
  (the settings reader, fixed above) and `tests/test_book_gen_plans.py::test_the_real_plans_parse`
  (its R8 pin).
- **After the fix**, only the files it touches: `tests/test_book_gen_code.py`,
  `tests/test_book_gen_plans.py`, `tests/test_r63_a_facts_real.py`: **43 passed**; the files that
  read the settings or the catalogue (`tests/test_r63_fakes.py`, `test_r63_refs_services.py`,
  `test_r63_a_book.py`, `test_r63_a_facts_units.py`, `test_book_gen_costs.py`,
  `test_arch_coverage.py`): **115 passed**.
- `evals/r6_3/run.py --mock`: **29 of 30** cases pass; `narration:checkout` fails on
  `module_coach` only (deferred, section 3); the negative control fails the suite.

## 7. After builder E joined (`r9-i1` @ `3b7b172`, merged as `86ac867`)

- **The guide, v9.0.2.** C99 rewritten as built, checked against E's code
  (`console-coach-kitchen.js`, `-meal.js`, `-measure.js`, `console-helpers-kitchen.js`,
  `console-voice-safety.js`, `console-r7-send.js`) and the smoke run's screens
  (`/home/claude/notes/r9/screens-i1/`: the picker, Log a meal's "Is this right?", Helpers → Kitchen,
  phone and laptop, Night and Day): the picker's three groups and eleven coaches, a coach full screen,
  the camera only from Start, "Can't read this one", the paid check's computed price and amber card
  through R7's picture door (counted), Helpers → Kitchen's Meals today (Remove, not Edit), Plate balance
  and the pantry markers ("2 days away or less"), "Jarvis, log my meal" (opens the pane, never the
  camera), row 400 in the Workout pane. What the plan-and-mockup card had wrong is gone: the
  pre-Confirm nutrition tiles (shown after Confirm), "being built". Also C91 (row 400 joined), C96 (the
  plate guide on `GET /v1/kitchen/meals`), C97 (`ProductRefused`: the refusal names the number), C98
  (the glasses on his tick) and C63 (the door's `kitchen`); the opening, section 10 and the roadmap.
  `scripts/arch_coverage.py`: OK.
- **Written new and stamped:** `pg_card_c99`.
- **Rewritten and stamped:** the held-back `pg_module_coach` (with the kitchen, and its flowchart's
  `kitchen` node), `pg_card_c02`, `pg_card_c60`, `pg_card_c63`, `pg_card_c91`, `pg_module_helpers`,
  `pg_screen_helpers`, `pg_screen_voice`; and the join's `pg_card_c96`, `pg_card_c97`,
  `pg_chapter_planned`.
- **Restamped, words unchanged:** `pg_module_home`, `pg_card_c71`, `pg_card_c73`, `pg_module_wardrobe`
  (the picture door's new `kitchen`), `pg_card_c98`, `pg_service_firestore`, `pg_service_frankfurter`.
- **Narrations stamped:** `module_coach` (C96 to C99 told after C95 and before Google Cloud Storage;
  17 pages, about 30 minutes), `story_planned`, `module_console`, `module_voice`, `module_home`,
  `module_helpers`.
- **The one run** (after the join's pages): the 112 Book files and the ten guide-reading seam files
  (`tests/test_r11_seams.py`, `test_r11_1_seams.py`, `test_r13_seams.py`, `test_r13_i1_docs.py`,
  `test_r131_seams.py`, `test_r131_i1_docs.py`, `test_r14_seams.py`, `test_r7_seams.py`,
  `test_r81_review_routines.py`, `test_check_doc_versions.py`): **3,076 passed, 5 skipped, 0 failed**.
  `evals/r6_3/run.py --mock`: **30 of 30**; the negative control fails the suite.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.0.1 | 1 Dec 2026, 18:40 IST | R9 | First edition: the catalogue (guide v9.0.1, C96 to C99 in `coach`, the pins), the generator's settings reader fixed for a base's own base (208 settings), the pages and narrations written and stamped, the deferred ids and why, the checks and the one test run, the notes for the join and R9.1 | 🛠 Mark XXVII |
| v9.0.2 | 1 Dec 2026, 21:10 IST | R9 | After builder E joined (`r9-i1` @ `3b7b172` merged): guide v9.0.2 (C99 as built, checked against E's code and the smoke screens; C63, C91, C96, C97, C98), `pg_card_c99` written, the held-back pages and the join's stale pages written or restamped, `module_coach` and five more narrations stamped; strict `pages --check` and `--narration-check` pass; the one run: 3,076 passed, r6_3 30 of 30; C99 is the last two-digit card, R9.1 widens the card-id patterns | 🛠 Mark XXVII |
