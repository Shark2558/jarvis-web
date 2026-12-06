---
page: pg_card_c101
written_by: Workshop · Mark XXVIII
written_on: 2026-12-02
sources:
  "evals/r9_1/packing.py": "19a39ac89bb50d58"
  "evals/r9_1/prep.py": "2f9eae026b0f3233"
  "src/jarvis/coach/home/latch.py": "f8f512d515fd0f9e"
  "src/jarvis/coach/home/prep.py": "85aa532b980aeb4f"
  "src/jarvis/coach/home/tiffin.py": "546231aae98ed186"
  "src/jarvis/coach/kitchen/held.py": "84ec517cfca2aa6b"
  "src/jarvis/coach/kitchen/lists.py": "0ffc5ee3b9857e9d"
  "src/jarvis/coach/kitchen/prep_plan.py": "58447a1ae06fe5b6"
  "src/jarvis/coach/usecases.py": "b69cffe4fb9e585b"
  "tests/fixtures/r9_1/prep_scenes.py": "f25ffd11d5c969e0"
  "tests/fixtures/r9_1/tiffin_scenes.py": "25f2d8c8d0f19d6b"
  "tests/test_r91_g_latch.py": "3afb37b0dd89c2a8"
  "tests/test_r91_g_prep.py": "2c3af7679a00df09"
  "tests/test_r91_g_tiffin.py": "3f548d67afe25c69"
---
## In plain words
Three kitchen camera coaches for packing and getting ready to cook, each looking only inside the spots you marked on the home laptop (`src/jarvis/coach/home/tiffin.py`). The tiffin check tells you which place in your packed box looks empty against your packing list; it checks that a place holds something, never what it is, and asks you when it isn't sure (`Tiffin`). The lid check says which clip still looks open (`src/jarvis/coach/home/latch.py`). The prep checklist ticks a saved recipe's ingredients as their bowls fill, and your own ticks always win (`src/jarvis/coach/home/prep.py`).

## Example (made up)
Sunita's school tiffin list puts rice in compartment 1, dal in 2, curd in 3 and a spoon beside the box. At 7:15 she puts the packed box on its taped spot and says "Jarvis, check the tiffin". About two seconds later the screen shows compartments 1 and 3 and the spoon seen, and "Compartment 2 looks empty."; she adds the dal. She closes the box and checks the clips: clip 4 looks open. That evening she starts the prep checklist for her rajma recipe: 5 of 6 bowls tick as she fills them, and she ticks the oil herself.

## How it works
A tiffin check takes a few looks on your tap; first the box's own ring, the strips of its outline outside the compartments, shows whether it sits on its spot: strips more than {{fact:src/jarvis/coach/home/tiffin.py:STRIP_DE}} apart mean it doesn't, so it says to put the box on its spot and gives no verdict (`ring_strips`). The ring also shows how the light changed since you marked the box, and that change is taken out of every place before it is compared (`Light`). Each place's score is its colour's distance from its empty look plus {{fact:src/jarvis/coach/home/tiffin.py:SPREAD_WEIGHT}} times the change in its grain: {{fact:src/jarvis/coach/home/tiffin.py:FILLED_AT}} or more is filled, {{fact:src/jarvis/coach/home/tiffin.py:EMPTY_AT}} or less empty, between them unsure, and the majority of the looks wins (`fill_score`). A spoon, fork, bottle or fruit beside the box counts when the object model finds it inside its spot with a score of {{fact:src/jarvis/coach/home/tiffin.py:OBJECT_SCORE}} or more on {{fact:src/jarvis/coach/home/tiffin.py:OBJECT_LOOKS}} looks (`src/jarvis/coach/home/tiffin.py`). Each clip's colour and edges are compared with its shut and open looks: shut when its distance from shut is at most {{fact:src/jarvis/coach/home/latch.py:RATIO}} times that from open, open the other way round, else it asks you; a light or blur change that explains at least {{fact:src/jarvis/coach/home/latch.py:MIN_FIT}} clips is taken out first (`clip_verdict`). Prep looks all through the session: a bowl scoring {{fact:src/jarvis/coach/home/prep.py:FILLED_AT}} or more that changed since the session began, for {{fact:src/jarvis/coach/home/prep.py:RUN}} looks in a row, ticks its ingredient, and a tick stays (`src/jarvis/coach/home/prep.py`). `ListService` keeps your lists, a fixed name or your own words in one place each (`src/jarvis/coach/kitchen/lists.py`); `PrepPlanService` gives a recipe's first ingredients their spots (`src/jarvis/coach/kitchen/prep_plan.py`). A check that asks you is held up to {{fact:src/jarvis/coach/kitchen/held.py:HOLD_S}} seconds for your answer (`src/jarvis/coach/kitchen/held.py`).

## What it costs
Nothing: the rules are fixed arithmetic on the home laptop, with no AI call (`src/jarvis/coach/home/tiffin.py`). Each check or session keeps one small tally, sealed, in your coach results (`parse_tally`).

## When it fails
A box off its spot, or not marked yet, gets no verdict and every place is kept as unsure, so it is never taken for a complete box (`_no_verdict`). A washed-out or very dark place is judged by its grain alone, else you are asked (`src/jarvis/coach/home/tiffin.py`). Pale food in a steel or white bowl can look empty to prep, so you tick it (`src/jarvis/coach/home/prep.py`). Two items in one place, an empty list or an unsaved recipe are refused in plain words (`src/jarvis/coach/kitchen/lists.py`, `src/jarvis/coach/kitchen/prep_plan.py`). The thresholds were tuned on made-up footage and may need one pass after your first week (`evals/r9_1/packing.py`).
