Version v9.0.1 · 1 Dec 2026, 14:35 IST · Release R9 · Status: Current · Owner: 🛠 Mark XXVII

# R9 builder A — meals, the balanced plate and the paid dish check

Branch `r9-a` (from `r9-i0` @ `c27bddc`). Rows **241** (AI food recognition and meal logging) and **245** (balanced-plate composition coach), and D4's **"Ask Claude about this dish"** as the owner answered it on 1 Dec 2026 (~14:00 IST). Plan `docs/plans/r9-kitchen.md` v9.0.1 sections 2.1, 4.4, 6, 7.2, 8; seams `I0-SEAMS.md`; the workbook's checks `ROWS.md`.

## What was built, per row

| Row | Built | Files |
|---|---|---|
| 241 | The phone's dish coach: the photo's fingerprint (`embed`) against his library's (each dish scored by its nearest print, cosine), the five best at or above `MATCH_MIN` 0.6 suggested, the first marked; no match says "Name this dish" with the starter list (never a guess); a dark, glaring or blurred photo says why and suggests nothing; a `DishTally` only after his Confirm. The server: the starter list (80 dishes of India's regional kitchens, every ingredient in R11's USDA subset), the library's server half (a one-part starter name gets its `starter:<id>` link) and logging a confirmed meal (values worked out on the server, never the phone's; a cooked recipe takes the pantry down once) | `console-coach-dish.js`; `src/jarvis/meals/dishes.py` (`StarterList`, `DishLibrary`, `split_name`, `name_key`), `service.py` (`MealService`), `data/starter_dishes.json` |
| 245 | The phone's plate coach: each confirmed dish's groups from the starter list (a name of dishes read as its parts) or his answer; the photo's colour bands (`measure`, `bands` mode) shared out among the dishes whose usual colours they are; no colours of his dishes (or no `measure`) → by his dishes and portions; the five groups beside ICMR-NIN's "My Plate for the Day" (source and pages named), "more" or "less" at 10 points; his drag wins; a `PlateTally` only after Save. The server: the plate table (the guide's grams of a 2,000 kcal day and the five shares 42 / 21 / 7 / 25 / 5, from DGI 2024 Guideline 1, Figure 1.3 p. 6 and Table 1.2a p. 7) and `PlateFile` | `console-coach-plate.js`; `src/jarvis/meals/plate.py`, `data/plate_table.json` |
| D4 | `DishAsk` (`PaidLook`): the ₹ card first (No-AI and "no seeing brain" refuse; his monthly limit asked, fail closed without billing; the price of one look on the brain that would answer, from `jarvis.llm.pricing`, rounded up to the paise: **₹0.03** on Claude Haiku 5.5; "Up to" at the dearest price for an unpriced model; a one-use token for this uid and kind, 5 minutes). The look: only with that token, one JPEG ≤ 1 MB, through R11.1's `Eyes.look` with fixed instructions and nothing else of his; the reply's fixed JSON form → at most 3 cleaned names (a starter's own name where it is one), or for the seal one word of a fixed list; anything else "I couldn't tell." The photo is written nowhere and logged nowhere | `src/jarvis/meals/ask.py` |

## Acceptance tests and where each is proved

| Check (plan 2.1 / ROWS.md) | Proved in |
|---|---|
| 241 top-1 ≥ 70 %, top-5 ≥ 90 % on 30 synthetic dishes with 3 confirmed photos, mixed light | `tests/test_r9_a_meals.py::test_three_confirmed_photos_put_the_right_dish_first_and_in_the_five` (two seeds); eval `meals:dish_top` (rates printed: 1.00 / 1.00) |
| 241 edit rate: every correction becomes the kept dish and the next suggestion learns from it | `test_his_correction_is_learned_and_the_next_photo_suggests_it_first`; `test_the_library_learns_a_confirmed_photo_with_its_starter_link`; eval `meals:dish_learns` (control `ignores_corrections`) |
| 241 logging time and ≤ 3 taps when the first suggestion is right | `test_nothing_is_kept_before_confirm_and_the_tally_counts_his_edits`, `test_a_right_first_suggestion_takes_at_most_three_taps_and_the_panes_count_wins`; eval `meals:dish_confirm` |
| 241 no match says "Name this dish", never guesses | `test_a_dish_he_never_logged_says_name_this_dish_and_never_guesses`; eval `meals:dish_unknown` (control `guesses`) |
| 241 nothing kept before Confirm | the coach: `test_nothing_is_kept_before_confirm...`; the server: `test_a_meal_is_kept_only_once_he_confirmed_it`, `test_the_route_keeps_a_confirmed_meal_through_the_service`; evals `meals:dish_confirm`, `meals:meal_confirm` (controls `kept_unconfirmed`, `server_unconfirmed`) |
| 245 food-group recall: the starter dishes' groups from the plate table (100 %), an unlisted dish asks | `test_each_starter_dish_takes_its_groups_from_the_table_and_an_unlisted_one_asks`; eval `meals:plate_groups` |
| 245 editable area-share error ≤ 10 points; his drag always wins | `test_the_plates_colour_split_is_within_ten_points_of_the_truth` (40 plates; max error 2); `test_his_drag_always_wins_and_only_a_saved_plate_is_kept`; evals `meals:plate_split`, `meals:plate_drag` (control `drag_ignored`) |
| 245 comprehension: plain words, the source named, the not-medical scan | `test_the_plate_card_names_its_source_and_says_nothing_medical`; eval `meals:not_medical` (control `medical_view`); **owner-verified** (ROWS.md) |
| D4 the ₹ card first; the limit asked first; one photo, no other data; never stored or logged | `tests/test_r9_a_ask.py` (all); eval `meals:ask_card` (control `no_card`) |
| Tallies fit their models, no fingerprint, point or box | every tally through `parse_tally` in both files; eval `meals:tallies` (control `pixel_in_tally`) |

**Runs (once each):** `tests/test_r9_a_meals.py` + `tests/test_r9_a_ask.py`: **54 passed**. `evals/r9/meals.py`: **12 of 12 cases pass; 8 of 8 controls fail their case**. ruff, ruff format and mypy clean on the new modules (mypy's one error is R2's `memory/redis_store.py:67`, already on `r9-i0`).

## Decisions taken

1. **Contract line S4 (in I0-SEAMS.md):** `plate`'s tasks `colour` → `measure quality`. `colour` names ONE colour of a box; the plate needs the colour SHARES the plan asks for ("colour (shares)"), which only `measure`'s `bands` mode gives. `quality` lets the plate answer from his dishes and portions when `measure` can't run.
2. **One fingerprint a photo names the plate:** a suggestion is what he named the plate ("Rice, dal and cabbage thoran", as in the mockup); nutrition and groups read such a name as its starter parts, and only when EVERY part is a starter dish.
3. **The starter list's data reaches the phone inside the modules** (`STARTER_NAMES`, `STARTERS`, `GUIDE`, between `/*…-BEGIN*/` markers, kept equal to the JSON by `test_the_phones_copies_equal_the_data_files`): a use case may ask no server, and no route serves the list.
4. **Confirm and Save come through `setup`:** the pane re-runs `still(['quality'], …)` with `setup.picks` (dish) or `setup.saved` (plate); a tally exists only then. `MealService` also refuses a body without `confirmed: true`.
5. **Values are the server's:** the phone's `values` and `source` are ignored; his saved recipe (per `servings`, default 1) first, then a scanned product's label (per serve, else per 100 × serve; FSSAI prints no fibre: 0), then the starter recipe; a recipe less than 90 % of whose raw weight the data knows keeps `values` None.
6. **The pantry goes down after the meal is kept,** the saved recipe as one batch (`BATCH` 1.0); a pantry that can't change (B's stub, no key, a read failure) leaves the meal kept and is logged by class.
7. **The ₹ card is an upper estimate:** 1,700 tokens in (a 1,024 px photo and the instructions), the reply capped at 150; at ₹95.24 that is ₹0.0233 → **₹0.03**. The mockup's "about ₹2" is replaced by the computed figure. Cards live in memory (64 at most; a restart means he sees the card again).

## Known limits

- The bars (`MATCH_MIN` 0.6, light 0.12–0.95, sharpness 0.05) are first settings, unmeasured on real MobileNet v2 food photos; the synthetic bench separates easily (1.00). His 10 meals (plan section 10) are the live check.
- Two dishes of the same colour (rice and curd, both white) share that colour by mass, not by what the photo shows: their split can be off by more than 10 points, and his drag fixes it. The synthetic plates use dishes of distinct colours. The split is by area; the guide counts a day's raw weight (the card says so).
- His answer for an unlisted dish's group (`setup.groups`) is not remembered: no route or model field keeps it (a field on `Dish` would need a contract line). `PlateFile.groups_of_recipe` needs D's `GroupKey`.
- Nutrition is "about": common home recipes on USDA values.

## What the join (I1) and the pane (E) must wire

- **I1, `wire_r9`** (one `StarterList()` shared): `k.log = MealService(k.meals, nutrition=Nutrition.load(), starters=starters, products=k.products, kitchen=<R11's KitchenStore>, stock=<B's PantryStock>)`; `k.suggestions = DishLibrary(k.dishes, starters)`; `k.ask = DishAsk(BrainEyes(brains=…, billing=…, mode=…), brains=lambda: app.state.brains, billing=lambda: app.state.billing, starters=starters, rate=s.usd_inr_rate)` (the same late reads as R11.1's `picture/part.py`). `PlateFile(starters=starters, foods=<D's GroupKey>)` is ready; no R9 route reads it yet.
- **I1, three I0 stub tests now fail by design** and change at the join: `tests/test_r9_seams.py::test_every_builders_stub_exists_with_its_signature_and_says_not_built` (drop `StarterList().all()`, `PlateFile().reference()`, `MealService(...).log`, `DishLibrary(...).pages`, `DishAsk(None).price`); `::test_a_wired_stub_still_answers_501_never_a_made_up_answer` (A's `MealService` answers 422 to I0's unconfirmed `meal()`: keep `/v1/kitchen/stock` only); `tests/test_r9_console_seams.py::test_each_r9_use_case_registers_its_registry_id_and_tasks_and_is_not_built` (dish and plate now answer "Nothing is kept until you confirm." / "Confirm your dishes first…"; their tally from a Result alone is still None).
- **E, the meal:** `still(['embed', 'quality'], photo, {uses: ['dish'], setup: {library}})`, `library` = `GET /v1/kitchen/dishes` pages' dishes as `[{name, prints}]` (once a session). The view: a `line` and a `checklist` of up to five `{text, ok, prints}` (the first `ok: true`), or a `tip` "Name this dish" and a `checklist` of the starter names, or a `tip` with the reason and two `line`s. On Confirm: `still(['quality'], photo, {uses: ['dish'], setup: {picks, taps?, asked?}})`, then `tally('dish').tally` to `/v1/coach/results`; `POST /v1/kitchen/meals` with `confirmed: true` (and `recipe`/`servings`/`product` per dish when he picked one); learn with `JarvisVision.run('embed', photo)` → `PUT /v1/kitchen/dishes {name, print: {v, model}}` (the fingerprint never rides on a view or a tally); then `reset('dish')`.
- **E, the plate:** `still(['measure', 'quality'], photo, {uses: ['plate'], setup: {mode: 'bands', box, dishes: [{name, portion}], groups?, edits?, saved?}})`; the view: a `line` (the comparison) or `tip` (a dish to ask about), five `bar {n, word, group, guide}`, the source `line` and the "about" `line` (at most 8). A drag re-runs it with `edits`; Save with `saved: true` → `tally('plate').tally`. The meal's own `plate` field is filled only when the pane posts the meal after the plate check.
- **E, the paid check:** `GET /v1/kitchen/ask?kind=dish` → `{words, rupees, token}` (409 `cant_look`: show its words, offer nothing); "Send once" → `POST /v1/kitchen/ask?kind=dish&token=…`, body the JPEG (`image/jpeg`, ≤ 1 MB, 1,024 px) → `{names, words}`: suggestions he confirms (`asked: true` in the dish's Confirm); a 422 after a used or old card → show the card again. The seal (C's) uses `kind=gasket`; its answer is one of `SEAL_WORDS` or "I couldn't tell."

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.0.1 | 1 Dec 2026, 14:35 IST | R9 | First edition: rows 241 and 245 and the paid dish check built; their acceptance tests and where each is proved; the S4 contract line; decisions, limits and what I1 and E must wire | 🛠 Mark XXVII |
