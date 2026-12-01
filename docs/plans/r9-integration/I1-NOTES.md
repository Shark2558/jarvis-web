Version v9.0.2 · 1 Dec 2026, 16:45 IST · Release R9 · Status: Current · Owner: 🛠 Mark XXVII

# R9 I1 — the join of builders A–E

Branch `r9-i1` (from `r9-i0` @ `bf5d076`, which carries plan v9.0.2 and seam S16). Builders A–D started from `c27bddc`, E from `bf5d076`. Sections 1–7 are step 1 (A–D); section 8 is step 2 (E, its open points, the smoke run of the real modules).

## 1. Merges (`git merge --no-ff`, one by one)

| Builder | Head | Merge commit | Conflicts and how they were settled |
|---|---|---|---|
| A meals, the plate, the paid check | `7168b8e` | `82233c6` | `I0-SEAMS.md` contract lines (I0's S11 and S16 rows kept, A's S4 row added); `starter_dishes.json` and `dishes.py`: A's text (I0's follow-up only reworded the stub's "about" line, which A's full list replaces; A's words cover India's regional kitchens broadly, nothing personal) |
| B labels, the pantry, running low | `6d50481` | `d7a1c50` | `I0-SEAMS.md` (B's S6 and S13 rows after A's); `evals/run_all_mock.py` (B's two suites after A's) |
| C `measure` and the measure coaches | `fb0f6bc` | `db0f1e2` | `evals/run_all_mock.py` (C's suite after A's and B's) |
| D basket and jar | `894138a` | `bfbb9ab` | `evals/run_all_mock.py` (D's suite last) |

The join's own work is `7cd1b1f` and these notes.

## 2. Seam changes the builders asked for (each has its contract line in `I0-SEAMS.md`)

| Seam | Change | Accepted because |
|---|---|---|
| S4 (A) | `plate`'s tasks `colour` → `measure quality` | `colour` names one colour of a box; the plate needs colour SHARES, which only `measure`'s `bands` mode gives. Proved across parts at the join: A's plate coach through the REAL port core and C's REAL measure body splits two synthetic plates within 10 points (`tests/test_r9_i1_join.py::test_the_plates_split_reads_cs_real_measure`) |
| S6 (B) | `Stock.full_grams` (optional, 1..50,000) | "Running low at or below a quarter" needs the amount the quarter is taken of; optional, so R11 documents and I0 stock lines read unchanged (B's tests) |
| S13 (B) | `R9_ALERT_KINDS` in `helpers/gate.py`'s kind set | without it the gate refused `nudge_expiry` ("not a helper alert kind"), so no expiry nudge could ever be sent; one line, the other kind tables already had it |
| S7 (I1's own) | `POST /v1/kitchen/water`, `DELETE /v1/kitchen/water/{undo}`, `KitchenVisionApp.water` | see mismatch 2 below |

## 3. The wiring

- **`wire_r9(app, s, docs, keyring, now, *, audit=None)`** builds every port: A's `MealService` (values from R11's `Nutrition`, the starter list, a scanned label; `stock` = B's `PantryStock`, `kitchen` = R11's store), `DishLibrary(dishes, starters)`, `DishAsk` over R11.1's `BrainEyes` (brains, billing and No-AI read late, as `picture/part.py` does; `rate` = `usd_inr_rate`); B's `CheckedProductStore` in place of the plain store, `PantryStock`, `ReceiptItems` (the kitchen part's `SpendStore`, Google, the gateway's governed path); R8's `CoachWaterLog` over the nudges part's service. When R11's helpers are on, the kitchen part's own `KitchenStore`, `SpendStore` and `Nutrition` are used (one document, one copy of the data); without them the kitchen's own stores over the same documents stand in.
- **`join_r9(app, s, docs, audit)`** in `api/app.py`, right after `r8.join_r8` (after R11's parts, before the gateway and Privacy), on the helpers' clock function. `build_gateway(r9=r9.r9_tools(app))` (a new `r9` parameter in `tools/setup.py`). `api/app.py` 743 → 745 lines: the six size pins moved (`tests/test_r7_seams.py`, `test_r11_1_seams.py`, `test_r13_seams.py`, `test_r14_seams.py`, `test_r131_seams.py`, `test_r63_seams.py`).
- **Privacy**: `r9_privacy_sources` after R8's in `api/personal.py`. **Morning tick**: `meals_sweep` after `coach_sweep` (`api/tick_wiring.py`; `tests/test_r2_wiring.py`'s list). **The register**: `meals` registered, `planned` emptied (`skills/catalogue.json`); the fullest registry fake (`tests/test_telegram_tool_guard.linked_gateway`) builds it through `wire_r9`.
- **B's `StockLine`** goes into R11's `KitchenBrief` in the kitchen part (`helpers/kitchen/part.py`), while `kitchen_vision_enabled` is on.
- **B's `ExpiryNudger`** rides the helpers' 5-minute clock as `expiry_nudge` (`r9_clock_jobs(s, parts)`, added in `api/r11_wiring._wire` beside R11.1's jobs), only with the token key (without it no stock is kept) and with the kitchen coaches on. Its job counts `sent` and `failed`, never a name.

**S7's routes, wired (with the token key and the helpers on): none answers 501.** Checked route by route on the real app (`test_every_kitchen_route_answers_for_real_and_none_says_not_built`). What is left: `GET /v1/kitchen/ask` answers 409 `cant_look` in R11.1's words when No-AI is on, the limit is reached or no seeing brain is set (by design); `/v1/kitchen/water` answers 501 when the helpers are switched off (no water log exists then); `/v1/kitchen/proposals` answers an empty list until Google is linked and receipts are switched on.

## 4. Mismatches between the parts, and their fixes

| # | Between | The mismatch | Fix | Test |
|---|---|---|---|---|
| 1 | B's label coach ↔ I0's `Product` (S5) ↔ B's store | The checklist's `product` carried `best_before` and `basis`; `Product` forbids extra keys, so EVERY confirmed label would answer 422 (40 of 40 fixture labels refused, probed at the join) | `best_before` and `basis` now sit beside `product` on the checklist widget; `product` is exactly what `PUT /v1/kitchen/products` keeps (the day belongs on the pantry's stock line). B's tests read them from the widget | `test_the_label_coachs_product_is_what_the_products_route_keeps` (every fixture label kept: 200); `tests/test_r9_b_label.py` |
| 2 | C's fill coach (row 250) ↔ R8's `WaterLog` ↔ S7 | The plan (4.6, row 250) logs a confirmed drink "through R8's `WaterLog`, with Undo" and C left the route to I1; no route reached `coach/water.py` (R8 left it unjoined, its Book note C87) | I1's contract line on S7: `POST /v1/kitchen/water` (one glass → `{undo}`) and `DELETE /v1/kitchen/water/{undo}` (once, ten minutes), over `CoachWaterLog`; `WellbeingOff` is a 409 `not_sealed` | `test_the_fill_levels_glasses_reach_the_water_log_with_undo`, `test_without_a_token_key_nothing_is_kept_and_no_expiry_nudge_runs`; `tests/test_r9_seams.py` `ROUTES` |
| 3 | A's `MealService` ↔ B's `PantryStock` | A calls `StockRules.deduct` but nothing gave it one | wired; a meal cooked from a saved recipe takes it down once (rice 1,000 g → 850 g; toor dal with no amount: one level step); a meal not cooked from it takes nothing | `test_a_meal_cooked_from_a_saved_recipe_takes_the_pantry_down_once` |
| 4 | B's `StockLine` ↔ R11's `KitchenBrief` | the brief's hook (S13) was empty | wired in the kitchen part | `test_the_brief_says_the_stock_line_first` ("Running low: rice; use soon: toor dal.") |
| 5 | B's `ExpiryNudger` ↔ the helpers' clock | nothing ticked it | `expiry_nudge` on the helpers' clock (with the key) | `test_the_app_joins_every_r9_part`, `test_the_expiry_job_counts_what_it_sent_and_one_owners_failure_stops_no_one`, the no-key and switched-off tests |
| 6 | A's library (server) ↔ A's dish coach (phone) through S7 | not a mismatch; checked across the seam | — | `test_the_dish_librarys_pages_feed_the_phones_suggestions` (a print learned through `PUT /v1/kitchen/dishes` is suggested first from `GET`'s pages) |
| 7 | I0's stub tests | failed by design once A–D built their parts | narrowed: `test_r9_seams.py::test_every_builders_part_is_built_and_none_raises_not_built` (was `…stub_exists…says_not_built`), `::test_a_stub_port_answers_501_and_the_built_ones_answer_for_real` (was `…wired_stub_still_answers_501…`), `::test_the_meals_tool_is_read_only_registered_…` (`planned` empty), `::test_the_wiring_builds_the_stores_only_when_enabled` (every port wired); `test_r9_console_seams.py::test_the_measure_body_is_built_and_the_core_loads_it` (was `…not_installed_until_builder_c`), `::test_each_r9_use_case_registers_its_registry_id_and_tasks_and_is_built` (was `…is_not_built`). After A–D no server part and no R9 use case is a stub; only E's three pane files still say "not built yet" (E's step) | the files themselves |
| 8 | `I0-SEAMS.md`'s change log | v9.0.2 said 16:10 IST; the commit (`bf5d076`) was 14:07 IST. v9.0.1 said 15:20 IST; its commit (`54f5a2a`) was 13:50 IST, before v9.0.2 | both corrected ("about 14:05", "about 13:50") in a v9.0.3 row that also records the merged contract lines and I1's S7 line | — |

Also checked at the join, no mismatch: the starter dishes' colour bands are all in `MEASURE_BANDS`; A's, D's and the registry's food groups are the same five (D adds `other`); the receipts' `Proposal` is what the route answers; B's `ExpiryNudger` uses `NudgeService` as it is (`zone`, `day_of`, `deliver`); A's `BATCH` (1.0) is inside B's portion range.

## 5. Decisions

1. **D's `GroupKey`: no route.** S7 holds no `FoodGroups` port, the phone carries its own copy of the key (a test holds them equal), and row 251's checks need nothing from the server. A receipt-only basket mix (an e-mailed receipt with no photo) would need a new contract line on S7 and its own tests: kept out. `PlateFile(foods=GroupKey())` is ready but no route reads it, so it is not built on the app either.
2. **The water route** (mismatch 2) is added rather than sending E to R11's `POST /v1/helpers/nudges/water`, because that route has no Undo and the plan's row 250 asks for one; it is small, owner-only, write-limited and sealed. R8's desk pane could use it too (R8's open note C87); not wired here.
3. **One kitchen document**: R9 uses the kitchen part's own `KitchenStore` (the same transactions as the pantry's tools), never a second store with its own state.
4. **The expiry nudge only with the token key**: without it nothing is kept, so there is nothing to nudge, and R11's clock lists stay exactly R11's.
5. **The receipts' read only with the audit chain** (`join_r9` passes it): without it `ReceiptItems` offers nothing (the governed path can't be taken).
6. **The brief's stock line follows `kitchen_vision_enabled`**: R9 switched off leaves R11's brief exactly R11's.

## 6. Left open (not the join's to fix in step 1)

- **E (step 2):** use `POST`/`DELETE /v1/kitchen/water` for the fill level's glasses; put the label's `product` (plus his name) to `PUT /v1/kitchen/products` and its `best_before` to the pantry's stock; say "2 days" where the pantry mockup says 3 (B); drop the ripeness mockup's "bruises, mould, cuts" rows (C); "Jarvis, log my meal" opens the pane (plan section 5; the pane's comment already names it).
- **A:** his answer for an unlisted dish's group is not remembered (needs a field on `Dish`, a contract line on S5). The plate's colour split by area cannot tell two dishes of one colour apart (his drag fixes it).
- **mypy:** one error remains, `src/jarvis/memory/redis_store.py:67` (R2's, already on `r9-i0`, reached through the imports); none in `src/jarvis/meals` or the wiring.

## 7. Runs (once each)

- **Tests:** the 34 files `git diff --name-only origin/main...HEAD -- tests` lists (every `tests/test_r9_*.py` among them, with `test_r8_not_medical.py`), plus five files the join's source changes reach directly (`test_r11_wiring.py`, `test_r11_d_part.py`, `test_r11_d_routes.py`, `test_r14_skill_coverage.py`, `test_r8_i1_wiring.py`): 39 files, **2,608 passed, 1 skipped**, none failed (9 min 16 s, under the heavy lock). The new `tests/test_r9_i1_join.py` (13 tests) was also run once on its own while it was written.
- **Evals** (`evals/r9/*.py`, `/tmp/venv-b`): meals 12/12, labels 7/7, pantry 8/8, measures 8/8, basket_jar 9/9 cases pass (**44/44**); every negative control fails its case (**32/32**). (Run twice: the first run's output was cut short when read, so each was run again to a file.)
- **ruff** check and format: clean on every changed Python file. **mypy** on `src/jarvis/meals`, `api/r9_wiring.py`, `api/kitchen_vision.py`, `helpers/kitchen/part.py`: clean but for the R2 error above.

## 8. Step 2 — builder E, its open points, the real modules through the pane

**Merge.** `origin/r9-e` @ `7be8325` merged with `--no-ff` as `d20e59f`: no conflicts. The fixes are `77868d2` and the commit with these notes.

### E's open points (BUILDER-E.md "What the join must wire"), each closed with a test

| # | Open point | Closed by | Test |
|---|---|---|---|
| 1 | The paid check's photo was not counted by the picture door | R7's one door (`console-r7-send.js`) gains `kitchen(blob, {kind, token})` (`postPicture`: redrawn, JPEG, at most 900 KB, counted); the pane's `sendOnce` uses it (no `chat.raw` left in the pane), and the confirm card shows the door's own line "Pictures sent from this device today: n". The door stays 165 lines (its pins unchanged) | `tests/test_r9_i1_join.py::test_the_paid_checks_photo_goes_through_the_picture_door`; the browser paid check (`sentToday() == 1` after the one send); `tests/test_r9_e_pane.py` |
| 2 | Helpers → Kitchen had no plate guide | `GET /v1/kitchen/meals` answers `reference` `{shares, source, url}` from A's `PlateTable` (`plate_table.json`, ICMR-NIN named, its pages) through `KitchenVisionApp.plate` (A's `PlateFile` with D's `GroupKey`); I1's contract line on S7 | `test_the_meals_route_serves_the_plate_guide_with_its_source`; the smoke run (Helpers' plate card shows "guide 42 %" and the source) |
| 3 | The fill level's "add to water" | A second reading of the same bottle offers the drink since the last reading as glasses (C's 250 ml glass), on his tick only; Save posts one `POST /v1/kitchen/water` a glass, keeps the reading with `logged: true`, and the Kept card offers Undo (one `DELETE` a glass) | `tests/browser/test_r9_kitchen_pane.py::test_the_fill_levels_drink_goes_to_the_water_count_on_his_tick_with_undo` |
| 4 | "Jarvis, log my meal" | A safe, small addition: the pane registers `kitchen.meal` with R5's local voice router ("log my meal", "log a meal", "log my food"): it opens Camera → Kitchen as `?do=kitchen` does and focuses Log a meal's Start; the camera starts only from his tap; typed words never reach it (R5 D12) | `test_jarvis_log_my_meal_opens_the_kitchen_and_never_the_camera` |
| 5 | The console harness's 404/501 allowance under `/v1/kitchen` | Removed. Every route answers for real. Narrowed to two 409s that are real answers on the suite's shared server: `GET /v1/kitchen/meals` (no token key there: `not_sealed`; Helpers leaves its R9 sections out) and `GET /v1/kitchen/ask` (its mock brain sees no pictures: `cant_look`; the pane shows the server's words) | `tests/browser/test_console.py` (and every browser file run below) |
| 6 | A smoke run of the real modules | `tests/browser/test_r9_i1_smoke.py`: a server WITH a made-up token key (fresh each test), no stand-in and no mocked kitchen route; photos drawn in the page and handed over by "Choose a photo". Log a meal (A's coach with the real `embed`: "Name this dish", then the same plate again suggests "Rice" first, learned), Plate check (A's coach on C's real `measure`), Scan a label (B's coach with real Tesseract), Fill level set-up and reading (C's real `measure`), Helpers → Kitchen (meals, the plate beside the guide). Phone and laptop, Night and Day | 4 passed; 48 screenshots in `/home/claude/notes/r9/screens-i1/` (outside the repo), every one looked at |
| 7 | I0's stub tests | none of E's (E changed no seam file) | — |

### Mismatches the smoke run found, and their fixes

| # | Between | The mismatch | Fix | Test |
|---|---|---|---|---|
| 9 | B's label rules ↔ I0's route (S7) | A product the rules refuse (here Tesseract dropped a decimal point: 4.8 g read as 48 g, which B's coach had marked "Check this one") answered the generic 422 "That request isn't one JARVIS takes.": he could not tell which number to fix | `ProductRefused` (B's module): the route answers 422 with the rule's own words ("per_serve.protein_g: per serve isn't per 100 x the serve"); any other bad body keeps the generic words. I1's contract line on S7 | `test_a_label_the_rules_refuse_says_which_number_to_fix`; the smoke run (refused, one Edit, kept) |
| 10 | C's fill tally ↔ E's pane | C's `FillTally.level` is a whole per cent (the registry's `Share`); the pane read it as a fraction, so every reading said "100 % left". E's stand-in had `level: 0.6`, which the registry would have dropped | The pane reads the whole per cent; with his typed amount the level follows it; the stand-in says 60 | the smoke run (53 % left beside 395 of 750 ml); the browser measure test |
| 11 | A's dish library ↔ E's pane | The pane read the library once a coach session, so a dish he had just confirmed was never suggested for the next photo in that session | After a confirmed meal (and its tally) the pane reads the pages again | the smoke run ("Rice" suggested first on the second photo) |
| 12 | A's dish coach ↔ R13's guard | R13's `test_l2_no_console_module_subscribes_to_the_wardrobe_tasks` forbids any use case the `embed` task; R9's plan (row 241) and I0's registry give `dish` exactly that. Missed in step 1 (the file was not on the list) | The guard allows `console-coach-dish.js` `embed` only (`TASK_USERS`), with the reason | `tests/test_r13_d_scan.py` |

### Decisions and limits (step 2)

- The door's `kitchen` is placed before `wardrobe` in its frozen list so R13.1's pins on the list's tail hold; the door keeps its 165-line budget.
- The smoke server is fresh for each test (its memory store starts empty), so each run is his first day; the learning check logs the same plate twice.
- Words the screens showed that are not fixed here: A's dish coach line says "Looked at on this phone" on a laptop too (the pane's own line above it says "device"); B's refusal names the field key (`per_serve.protein_g`); two panels opened on the laptop sit on top of each other and the glass shows the one beneath (the console's, not R9's); "Your 5-minute clock isn't running" is the test server's (no Scheduler).
- Still the Book's: the restamped pages and cards C96–C99 (not touched, per the brief).

### Runs (step 2, once each unless said)

- **Unit**, the files the merge and the fixes reach (every `tests/test_r9_*.py`, R13/R13.1/R7's door and guard files, R8's console and not-medical files, the assets file): 2,000 run, 3 failed (E's allow-list lacked `water`; R13.1's door pin on the list's tail; R13's `embed` guard, item 12), all fixed; the three re-run with the global JS scanners (`test_console_integrations`, `test_r14_seams`, `test_r2_seams`, `test_r52_v5_console`, `test_r5_seams`, `test_r7_b_console`, `test_r8_i_dock`) and the join file: **473 passed**.
- **Browser**: E's file, `test_console.py`, `test_r11_d_kitchen.py`, `test_r81_workout_pane.py`, `test_r131_d_seeme.py`, `test_r11_i1_paused.py`: **154 passed** (13 min). After the library fix (item 11), E's five meal tests again: 5 passed; `test_r9_e_pane.py`: 39 passed. The smoke file: **4 passed** (its development runs were one combination at a time).
- ruff and ruff format clean on every changed Python file; mypy clean on `src/jarvis/meals` and the wiring but for R2's `redis_store.py:67`.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.0.2 | 1 Dec 2026, 16:45 IST | R9 | Step 2: E merged; E's seven open points closed (the door counts the paid photo, the plate guide served, the water count with Undo, "Jarvis, log my meal", the console allowance narrowed to two real 409s, the smoke run of the real modules); four more mismatches the smoke run found, fixed with tests; runs and screenshots | 🛠 Mark XXVII |
| v9.0.1 | 1 Dec 2026, 15:25 IST | R9 | Step 1: A–D merged; the three contract lines accepted and I1's own on S7; every port wired on the app; eight mismatches fixed or settled with tests; decisions, open points and the runs' counts | 🛠 Mark XXVII |
