Version v9.0.1 · 1 Dec 2026, 14:30 IST · Release R9 · Status: Current · Owner: 🛠 Mark XXVII

# R9 builder D — the basket's food-group mix (row 251) and the spoken jar helper (row 253)

Branch `r9-d` (from `r9-i0` @ `c27bddc`). Plan `docs/plans/r9-kitchen.md` v9.0.1 sections 2.1, 4.7, 6, 7.2 and 8; the rows' own checks in `ROWS.md`. No frozen seam was changed: no contract line.

## What was built

| File | What it is |
|---|---|
| `src/jarvis/meals/groups.py` | `GroupKey` (port `FoodGroups`): an item to its food group. `KEY` (405 phrases, 392 once the groceries key joins its synonyms, in the five plate groups plus a listed `other`), `LABELS` (the mockups' group names), `GROUP_IDS`, `match`, `tokens`, `phrase_key`. Read: letters only, the first 24 words; the LONGEST key phrase (up to 3 words), the LAST among equals (the head word: "milk bread" is bread, "coconut oil" is oil), each phrase through the groceries key (`norm_key`: plurals, curd = yogurt, atta = wheat flour). `group_of` answers a group or None ("Other"); `known` tells a listed Other (sugar, tea: no question) from an item nothing names (asked). Pure |
| `src/jarvis/api/static/console-coach-basket.js` | Use case `basket` (row 251): the same table and the same reading as the server's, between the `GROUPKEY`, `SYNONYMS` and `LABELS` markers (a test holds them equal, and holds the answers equal line by line). Items **seen** (a COCO food at 0.5 or more), **read** (a line on a pack holding a key phrase; small print and comma lists skipped), **barcode** (a product he scanned, `setup.products`), **receipt** (`setup.items`, known or not) and **added** (his edit with a name). An unknown item counts as Other and asks him. His ticks, group changes, grams and additions always win and are counted. Shares by count, or by weight when every ticked item says its grams; whole per cents adding up to 100 (largest remainders). `BasketTally` only; null when nothing is ticked |
| `src/jarvis/api/static/console-coach-jar.js` | Use case `jar` (row 253, live at 2 a second): the label's main words on the first read scoring 0.6 or more (the read's confidence times its clean share), "The label says: Toor Dal." (what is written, never what is inside); with no label read, a sure thing in view (0.7 or more) only as a look, "I can't read a label. It looks like a bottle."; after 3 unclear reads "I can't read it." and the old words forgotten. At most 6 words, small print skipped, never the wake word "Jarvis". Keeps nothing |
| `tests/test_r9_d_coaches.py` | 144 tests (the key, the console's copy, both coaches, the guard and the house rules, the eval's registration) |
| `tests/r9_fakes_d.py`, `tests/fixtures/r9/basket_jar.mjs` | The synthetic fixtures (made-up grocery lines and brands, a basket photo's Results, label reads and noise) and the Node harness that runs the REAL modules with deep-frozen Results and the port core's view rule |
| `evals/r9/basket_jar.py` | 9 cases, 6 negative controls; registered in `evals/run_all_mock.py` (gated) |

## Each row's acceptance test and where it is proved

| Row | Test (plan 2.1 and ROWS.md) | Proved by | Result |
|---|---|---|---|
| 251 | **Category accuracy:** every fixture item maps to its group from the group table | `test_every_grocery_line_maps_to_its_food_group` (62 lines), `test_a_longer_phrase_wins_…` (30 hard cases), `test_plurals_case_and_the_groceries_synonyms_…`, `test_the_console_groups_every_line_as_the_server_does` (every key phrase, its plural, upper case with a quantity, the fixtures); eval `groups` | accuracy **1.0** on 66 lines, console = server |
| 251 | An unknown item goes to "Other" and asks him | `test_an_unknown_item_is_other_and_asks`, `test_an_unknown_receipt_line_goes_to_other_and_asks_him`; eval `groups` (control `unknown_guessed` fails it) | pass |
| 251 | **User correction rate:** his ticks and group changes always win and are counted | `test_his_ticks_and_group_changes_always_win_and_are_counted`, `test_a_later_photo_adds_without_counting_twice_and_his_last_edits_stand`; eval `corrections` (control `ticks_ignored` fails it) | pass; rate 4 of 7 proposed on the fixture |
| 251 | Shares by count, or by weight when a product says it | `test_a_basket_photo_proposes_…`, `test_shares_are_by_weight_…`; evals `basket`, `weights` | pass |
| 253 | **Location success:** a label's main words said within 2 s of being read | `test_a_label_is_said_within_2_s_of_its_first_clear_read` (6 labels); eval `location` | **1.0**; said on the first clear read (0 s added) |
| 253 | **Wrong-object rate:** a low score says "I can't read it" and never names a guess as fact | `test_a_low_score_says_i_cant_read_it_…` (5 noise reads), `test_a_new_unreadable_jar_never_keeps_the_old_words`, `test_what_it_sees_is_named_only_as_a_look_…`; evals `wrong`, `look` (controls `jar_guesses`, `old_words_kept` fail it) | **0.0** |
| 253 | Usability: works with the screen read aloud and a big Stop; nothing kept | `test_the_jar_keeps_nothing_and_shows_its_stop` (every view says how to stop and that nothing is kept; no tally ever) | pass; the voice and the Stop are E's; the owner verifies usability (ROWS.md) |
| both | Tallies fit their models; no point, box or name; views hold only the fixed widgets (at most 8); not medical | `test_the_basket_tally_holds_no_name_or_free_text`, `test_basket_views_hold_only_…`, `test_both_modules_pass_the_guard_and_the_house_rules` (`tests/r7_jsguard.py`, ASCII, the kitchen scan on every string); evals `tallies`, `not_medical` (controls `point_in_tally`, `medical_view` fail them) | pass |

Runs (once each, as the brief asks): `pytest tests/test_r9_d_coaches.py` **144 passed**; `evals/r9/basket_jar.py` **9 of 9 cases pass, 6 of 6 controls fail their case**. `ruff check` and `ruff format --check` clean on every D file; `mypy src/jarvis/meals/groups.py` clean with `--follow-imports=silent` (the full run reports one error in `src/jarvis/memory/redis_store.py:67`, reached through I0's `jarvis.meals.models` import chain: the same error appears for `mypy src/jarvis/meals/models.py`; not D's).

## Decisions taken

1. **An item is a kind of food** (its normalised key phrase): the same food seen, read and on the receipt is one item; two packs of the same dal are one item. Unknown lines are keyed by their own words without units, so the same line is one item.
2. **Proposals start ticked** so the mix shows at once; nothing is kept here; E keeps the tally only after Confirm. An unknown item starts ticked as Other with `ask` set (the checklist's `ok` is null). Receipt lines arrive only because he opened that receipt (they are never kept: only counts and shares are).
3. **`corrected`** = the items whose final tick or group differs from the proposal, plus the items he added (answering an "ask" counts: the key missed it). An edit that changes nothing, names no item, or gives a group outside the list is ignored and not counted.
4. **By weight only when every ticked item has grams**, else by count (never a mix of the two). Products carry no pack weight today, so grams come from `setup.products[].grams` if E has one, or from his edit.
5. **A pack's other words are not proposed** from a basket photo: only key phrases; small print and comma lists (ingredients) are skipped; an unknown barcode is no item.
6. **The jar's score** is the read's confidence times its clean share (words and numbers); a read with no confidence counts as 0.5, never enough alone. The words are forgotten after 3 unclear reads, so a new jar never gets the last jar's name. The jar names things only as a look, from a short list of foods and containers, and never anything about heat.
7. **The wake word is never spoken** (found in review): a label printed "Jarvis, …" would otherwise be said aloud by the browser voice to JARVIS's own microphone.
8. **The jar's view** is `line {text, say, n}` (what to say, its number), `bar {n, word}` (how clearly), `tip` (how to hold it), `line` (nothing is kept), `tip` (how to stop). The I0 stub's comment named `big {n, word}`; it is not used.
9. **The key table lives in Python** (`groups.py`) with a copy in the console module between markers; one test compares the tables, another the answers. Regional names are broad (Kerala: aval, puttu podi, idiyappam, matta rice; East: chuda, muri, posto, kasundi, sattu; West and North: jowar, bajra, besan, kulcha); nothing personal.

## Known limits

- The key names about 400 phrases; anything else is asked (and his choice wins for the session). A brand word that is a food word can mislead (an "Orange" brand); his change wins.
- The COCO model knows few foods and a basket photo's text is rough: words and barcodes carry most of the basket, as the plan's risk 2 says.
- Counting kinds, not quantities (decision 1).
- **A receipt alone, with no photo, cannot reach the basket:** `still()` needs a photo (S2, frozen). A receipt's lines ride with a basket photo or a photo of a paper receipt (its lines are read as text). See "For the join".
- The jar has no font size from the `text` task, so "main words" are the first worded lines (a brand line may come first: "Spice Hut, Turmeric Powder"). The 2 s is counted from the read, as the row says; how often the phone reads (OCR takes 1–3 s a frame, plan 4.9) is the engine's.

## For the join (I1) and builder E

1. **Two I0 stub tests now fail by design** (as they will for A, B and C): `tests/test_r9_console_seams.py::test_each_r9_use_case_registers_its_registry_id_and_tasks_and_is_not_built` (basket and jar are built) and `tests/test_r9_seams.py::test_every_builders_stub_exists_with_its_signature_and_says_not_built` (`GroupKey().group_of("banana")` answers `veg_fruit`). Narrow them to what is still a stub. `tests/test_r8_not_medical.py` (the kitchen scan of every R9 coach) was not run here; D's test runs the same scan on both modules' strings.
2. **`GroupKey` has no route:** `KitchenVisionApp` (S7, frozen) holds no `FoodGroups` port, and the phone carries its own copy of the key, so row 251 needs nothing wired. If the owner wants an e-mailed receipt's mix without a photo, the join can add it by a contract line: `/v1/kitchen/proposals` answering each line's group through `GroupKey`, or a basket route. Until then the receipt's lines join a photo.
3. **E, the basket:** `reset('basket')`, then `still(['objects', 'text', 'code'], photo, {uses: ['basket'], setup: {items?, products?}})` and read `tally('basket')`. On each change he makes, call `still()` again on the same photo (held until Confirm, as the mockups say) with the same setup plus `edits: [{key, ticked?, group?, grams?} | {name, group?, grams?}]` (a call that carries `edits` replaces the earlier ones; `[]` undoes them). The checklist's items carry `key`, `name`, `group`, `label`, `why`, `ask`, `ticked`, `grams` (and R8's `text`, `ok`); show names with `textContent` (pack and receipt words are data). Confirm: keep the tally (`POST /v1/coach/results`). Retake: `reset` first. Group names are the mockups' (`LABELS`).
4. **E, the jar:** `live(['text', 'objects'], {uses: ['jar'], rate: 2})`; speak the first `line` whose `say` is true each time its `n` changes (the browser voice); the other widgets are for the screen. No safety line, so G58's always-spoken seam is not needed here. "Jarvis, stop looking" and the big Stop end the look (E and the voice router).
5. **`evals/run_all_mock.py`:** one entry added after R8.1's care; the other builders add theirs beside it.
6. **The Book** (not D's): the `meals` package's `groups.py` and the two coaches for cards C97/C98 as the Book writers place them.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.0.1 | 1 Dec 2026, 14:30 IST | R9 | First edition: rows 251 and 253 built (the key, the basket, the jar), their tests (144) and eval (9 cases, 6 controls), the decisions, limits and the join's items | 🛠 Mark XXVII |
