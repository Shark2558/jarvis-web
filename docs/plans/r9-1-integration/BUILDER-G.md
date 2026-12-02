Version v9.1.1 · 2 Dec 2026, 08:05 IST · Release R9.1 · Status: Current · Owner: 🛠 Mark XXVIII

# R9.1 — builder G's notes: packing and prep (rows 243, 259, 244)

Branch `r9-1-g` (from `r9-1-i0` @ `84b8f41`). Plan: `docs/plans/r9-1-kitchen-camera.md` v9.1.2 (4.6, 4.8, 7.2 row G, 8); seams: `I0-SEAMS.md` (S3 the three stubs, S8 `Lists` and `PrepPlans`); exit checks: `ROWS.md`.

## What G built

| Part | File | What it does |
|---|---|---|
| Tiffin check (243) | `src/jarvis/coach/home/tiffin.py` | A check on his tap (3 looks, its tally, the end) against his list on a box slot. The box's **ring** (its outline outside the compartments, four strips) says whether the box is on its spot (strips that disagree: counter on one side) and how the **light changed since he marked it** (the ring's look then is worked out from the outline's and compartments' empty looks: a mean Lab is an area-weighted mean). Each listed place: fill score = ΔE(mean Lab now, the light taken out; its empty look) + 0.5 × the spread's change: **filled ≥ 12, empty ≤ 6, unsure between**; a washed-out or very dark place by its grain alone, else unsure; majority of 3 looks. A spoon, fork, bottle or fruit beside the box by `objects` (score ≥ 0.5) inside its spot on 2 of 3 looks, else by fill. Off its spot or not set up: "Put the box on its spot." (or not set up), every place kept as unsure. Tally `{items, missing, unsure, confirmed}` (`confirmed` False: his Confirm is the cloud's). Shared helpers for prep: `Light`, `fill_score`, `fill_verdict`, `majority`, `places_view` |
| Lid-latch check (259) | `src/jarvis/coach/home/latch.py` | Each marked clip on each of 3 looks: `mean` and `edges`; distance to its shut and open looks = ΔE/6 + ½ × strength change / (¼ of its stronger look, ≥ 2) + ½ × histogram gap / 0.15. **Shut** when d(shut) ≤ 0.6 × d(open) and d(shut) ≤ 0.8; **open** when d(open) ≤ 0.6 × d(shut) and ≤ 2 (no open look marked: d(shut) ≥ 2.5); else **unsure**: "Please look at clip 3." Majority of 3. What changed since he marked them (the light, the edges' common strength: blur, steam on the lens) = the change that explains the most clips, when it explains at least 2 and more than none does (a lone clip is never explained away). Tally `{clips, open, unsure, asked}` |
| Prep checklist (244) | `src/jarvis/coach/home/prep.py` | Live, 1 look a second. Each spot on his plan (the whole spot he marked, as F's page measures it) against its empty bowl, **filled at 8**; it must also have changed since the session's first look (four numbers per spot, in memory only); 3 filled looks in a row tick; a tick stays (the bowl may go into the pot); a ticked spot is not measured again; a whole carrot, banana, apple, orange or broccoli by `objects` in its spot on 2 of the last 3 looks. The light: the change (one spot's own) that makes the most unticked bowls look empty (≥ 2, and more than the last one). The view changes only on a tick. Tally `{needed, seen, corrected: 0, minutes}` (to the last tick, or the end); `fold_answers(tally, ticks, unticks)` for the cloud |
| Tiffin lists (the `Lists` port) | `src/jarvis/coach/kitchen/lists.py` | `ListService(store)`: a list put whole (the route's number wins), fixed names in their fixed form, his own words kept as data; refused in plain words: an empty list, two items in one place; `delete` |
| Prep plans (the `PrepPlans` port) | `src/jarvis/coach/kitchen/prep_plan.py` | `PrepPlanService(store, recipes)`: the saved recipe's first 8 ingredients get spots 1..8 in order unless he gives `spots` (0 = he ticks); `things` = COCO labels for whole fruit and vegetables by name (`object_of`: plurals, gajar, kela, seb, santra; never a juice, paste, powder …); refused: a recipe not saved, two on one spot; a 51st plan is `KitchenCameraFull`. `recipe_names(kitchen_store)`: the reader over R11's sealed `KitchenStore` |
| Fixtures | `tests/fixtures/r9_1/tiffin_scenes.py`, `prep_scenes.py` | Beside I0's `scenes.py` (never edited): complete and incomplete boxes, the box off its spot, clips shut/open/half, prep bowls (steel katoris, 30 % white ceramic) filling at their own second, whole fruit, a hand passing, a bowl tipped into the pot; set-ups measured on stills of the same scenes as the page keeps them; `objects` fakes with seeded misses; `LabMeasure`, a stand-in `measure` with the browser's Lab maths (used by G's tests; the evals use F's when it is built) |
| Evals | `evals/r9_1/packing.py`, `evals/r9_1/prep.py` | Through the REAL runtime on a fake clock (I0's `SceneSource`), every variation, with broken-on-purpose controls |

**The views (builder E's reading):** each place is its own `checklist` widget `{kind, item, state}`: `item` `c1`..`c8`, `b1`..`b4`, `k1`..`k6`, `s1`..`s8`; `state` `ok` (seen / shut), `warn` (looks empty / open), `wait` (unsure / not yet). The places that need him come first; then a `big` ("3 of 4 seen", "of 4 shut") and the lines ("Compartment 2 looks empty.", "Please look at clip 3.") while the view has room (`MAX_VIEW` 8). "Put the box on its spot." is a `paused` widget. Nothing of a region, a box or a frame; a view never names a food.

## Tests (run once at the end, `/tmp/venv-b`, behind the lock)

`tests/test_r91_g_tiffin.py` (40), `tests/test_r91_g_latch.py` (21), `tests/test_r91_g_prep.py` (53) with the existing files covering what G changed (`test_r91_runtime`, `test_r8_not_medical`, `test_r91_seams`, `test_r91_fixtures`, `test_r8_i1_wiring`): **299 passed, 0 failed, 0 skipped**. Tests first: each rule's tests were written before its body; prep's were run red against I0's stub (9 failed), and the two prep tests added after F's eval run failed on the previous rule (2 failed) before the start-look fix; the tiffin and latch files were not run separately against the stubs before their bodies (their imports could not have passed). `ruff check`, `ruff format --check` on every G file; `mypy` (strict) clean on G's five `src` files. Largest file 493 lines (`tiffin.py`).

## Eval results (2 Dec 2026, 07:40–08:00 IST)

Run twice: in G's branch (G's stand-in `measure`) and **against F's real `measure`** (`LaptopMeasure`, `origin/r9-1-f` @ `be92779`) in a scratch copy (`/tmp/g-scratch`, F merged with `--no-commit`, never committed). Same pass/fail on both; the numbers below are the real measure's (the stand-in's differ only in the clips' verification rate with the light changed, 0.292).

| Suite · case | Bar | Result (real `measure`) |
|---|---|---|
| packing · recall (243) | ≥ 90 % on clear pictures; never "seen" | **1.0** (120 left out); every picture 0.867 (washed out: asks); caught 1.0; missed 0 — PASS |
| packing · false_rejection | ≤ 5 % | **0.0** (120 complete boxes) — PASS |
| packing · unsure | ≤ 10 % clean; always asks | **0.0** clean, 0.089 all; never unasked — PASS |
| packing · off_spot | no verdict, 100 % | 30 of 30 — PASS |
| packing · asks | unsure asked and counted | PASS |
| packing · clips (259) | unlatched recall ≥ 95 %; half never shut | **1.0**; verification rate 0.25 of checks (6.2 % of clips: the half-shut ones); shut called open 0 — PASS |
| packing · light_changed | (reported) missed ≤ 5 %, rejection ≤ 5 %, open never shut | recall 0.771, missed 0, rejection 0, unsure 0.105; clips 1.0, verification 0.271 — PASS |
| packing · tallies, not_medical | fit, his, no geometry or region number; scans | 100 checks; 42 words — PASS |
| packing · controls | each must fail | all_filled → recall, never_unsure → asks, box_in_tally → tallies, clip_guessed → clips: all failed — PASS |
| prep · recall (244) | ≥ 90 % on clear pictures | **0.939** (148 bowls; median 2.0 s after it fills); every picture 0.878; whole fruit 32/32; white bowls 35/44 — PASS |
| prep · early | 0 | **0** — PASS |
| prep · corrections | counted | rate 0.292 (his ticks of the bowls left waiting, mostly the empty bowl each fixture has) — PASS |
| prep · time | minutes to the last tick | PASS |
| prep · light_changed | 0 early | recall 0.885, early 0 — PASS |
| prep · tallies, not_medical | | 48 sessions; 13 words — PASS |
| prep · controls | each must fail | tick_before_fill → early, corrections_lost → corrections — PASS |

**What F's real measure found:** the first real run failed `prep:light_changed` (7 bowls ticked at the start under the 1.4 × cool light with the set-up marked under the plain one: steel and white bowls wash out differently, so no single change explains them). Fixed in `prep.py` (a bowl must also change since the session's first look); the rerun above is clean. G's rules use only `mean` (`l`, `a`, `b`, `spread`) and `edges` (`strength`, `hist`): never `FakeMeasure`'s `light`. F's `edges` (Sobel, signed directions, its own strength scale) differs from the stand-in's; the latch distance is scale-free (each term against the clip's own looks), and the results match.

## Decisions G took

1. **`mean`, not `fill`,** for tiffin and prep: the light since he marked the set-up has to come out before a place is compared, and `fill` compares with the reference as it is. The score is the plan's (ΔE + 0.5 × spread), on the same numbers.
2. **The box's ring** is both the on-spot check and the light's anchor (the plan's "outline ΔE ≤ 12" can't work on a packed box: its food changes the outline's mean).
3. **A check that couldn't judge** (off its spot, not set up) keeps a tally with every place unsure, so it is never read as a complete box; an unfinished check keeps nothing.
4. **Recall is gated on clear pictures** (in colour and not washed out) and reported on every picture: on I0's 1.4 × cool light steel and smooth white food both read pure white, so the tiffin check asks him ("Please look at compartment 4.") and never says "seen" for a left-out item; pale prep food (grated coconut, rava, onion) on a washed-out or grey night picture, or white coconut in a white bowl, can't be told from its bowl, so he ticks it. **The review may prefer the strict all-picture number** (0.867 tiffin, 0.878 prep).
5. **Prep fixtures use steel katoris** (70 %) and white bowls (30 %); white-bowl recall is reported.
6. **Prep is filled at 8** (tiffin's compartments at 12): a bowl's rim and the counter's corners are part of the spot he marks.
7. **A prep bowl already filled when he starts** waits for his tick (it must change while the coach watches).
8. **His answers are the cloud's:** tiffin `confirmed` and prep `corrected` are False / 0 from the laptop; `prep.fold_answers` folds his ticks and unticks into the kept tally.
9. **Lists:** two items in one place are refused (the camera checks that a place holds something); an empty list is refused.
10. **`PrepPlanService` needs a recipe reader** (`recipe_names`): ingredient names are R11's, never taken from the request.

## Known limits

- The thresholds are tuned on made-up footage; his first week may need one tuning pass (a fixed-number change with its eval).
- A box whose compartments fill its whole outline has no ring: no on-spot check and no light correction. A box missing altogether can read as on its spot under a dim light ("everything looks empty").
- A one-clip box gets no light correction: after a light change its clip is usually unsure (he is asked).
- Prep `needed` counts the spots on his plan; ingredients he ticks himself (spot 0) are the cloud's to add.
- G's unit tests use the stand-in `measure`; the evals ran on both.

## What the join must wire

1. `KitchenCameraApp.lists = ListService(store)`; `.plans = PrepPlanService(store, recipe_names(kitchen_store))` with R11's `KitchenStore` (`r9_wiring`'s `kitchen`: `part.store` or a new `KitchenStore(docs, keyring, prefix=, now=)`).
2. `evals/run_all_mock.py`: add `r9_1 packing (gated)` and `r9_1 prep (gated)` (`[sys.executable, str(HERE / "r9_1" / "packing.py")]`, `… "prep.py"`). Each takes 2–3 CPU minutes on this machine.
3. `waits` off for `tiffin`, `latch`, `prep` (S1).
4. His answers: H's `Sessions.answer` for prep ("there" = his tick, "missing" = his untick) counted, then `prep.fold_answers(tally, ticks, unticks)` where the tally is kept; tiffin's Confirm into `confirmed` the same way (or left as the laptop's False).
5. `tests/test_r8_not_medical.py`: G's line and F's line both stay (G's sits after `coach/kitchen/ports.py`, so the merge is clean); `tests/test_r91_runtime.py`'s stub test: G's version below (H may change the same test: keep one).

## Contract lines

| Seam | The change | Test |
|---|---|---|
| S3 (I0's runtime test) | `tests/test_r91_runtime.py::test_the_six_kitchen_rules_are_registered_stubs_that_say_not_built_yet`: every kitchen rule still keeps nothing before a look (`summary(None)["tally"] is None`) and asks nothing without a set-up; only a rule whose view is still "Not built yet." is held to the stub's `on_result` | that test |
| S14 (the not-medical scan) | `R91_PY` + `coach/kitchen/lists.py`, `coach/kitchen/prep_plan.py` (one line, as I0's notes ask) | `tests/test_r8_not_medical.py::test_the_kitchen_camera_words_pass_the_kitchen_scan_and_never_give_a_verdict` |

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.1.1 | 2 Dec 2026, 08:05 IST | R9.1 | First edition: the tiffin, latch and prep rules, the lists and prep-plan services, fixtures, evals on G's stand-in and F's real measure, decisions, limits, the join's wiring, two contract lines | 🛠 Mark XXVIII |
