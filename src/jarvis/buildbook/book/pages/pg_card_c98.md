---
page: pg_card_c98
written_by: Workshop · Mark XXVII
written_on: 2026-12-01
sources:
  "evals/r9/measures.py": "a9461a705e24ded2"
  "src/jarvis/api/kitchen_vision.py": "1621f66602ee73a4"
  "src/jarvis/api/static/console-coach-browning.js": "52407ef2846619c0"
  "src/jarvis/api/static/console-coach-fill.js": "cd01ab664d43296e"
  "src/jarvis/api/static/console-coach-gasket.js": "d6f344bd7a9952e2"
  "src/jarvis/api/static/console-coach-ripe.js": "1ad665e1bd17e0a6"
  "src/jarvis/api/static/console-coach-trim.js": "bb1796674f3c2f21"
  "src/jarvis/api/static/console-vision-r9.js": "9b32ba2bfcc968ff"
  "src/jarvis/api/static/console-vision.js": "32fc798d5529118e"
  "src/jarvis/coach/usecases.py": "bb44e03acaf6e8f4"
  "src/jarvis/coach/water.py": "3d42d214227d41cf"
  "src/jarvis/config_coach.py": "3269ee226f00e646"
  "src/jarvis/vision/results.py": "b93a7ec6fd48ae4d"
  "tests/test_r9_c_coaches.py": "f6fcdfd5df69d865"
  "tests/test_r9_c_measure.py": "4b45fafeeb0e1b93"
---
## In plain words
These are the kitchen measures: plain arithmetic on a photo you take with your phone, with no AI and no model file (`src/jarvis/api/static/console-vision-r9.js`). Set up a bottle once and a later photo tells you about how much is left; a drink you confirm joins your water count, with Undo (`src/jarvis/api/static/console-coach-fill.js`). Ripeness reads a fruit's skin colour and its dark spots, trim yield compares a bunch of greens before and after trimming, and browning scores how far a cut fruit has browned since it was cut (`src/jarvis/api/static/console-coach-ripe.js`). The door seal check is a guided paper test you do by hand (`src/jarvis/api/static/console-coach-gasket.js`). Behind them is a one-photo way of looking that tells only the coach you chose, then lets the photo go (`src/jarvis/api/static/console-vision.js`).

## Example (made up)
Ravi photographs his glass bottle empty, then full, and types 750 ml. At 11:00 a photo reads about 450 ml of 750, give or take 50 ml, so he confirms one glass for his water count. His bananas read ripe, with 8 % of the skin spotted, and "Colour only: taste may differ." His spinach keeps 68 % of its leaf area after trimming. An apple cut at 16:00 scores 2 of 10 for browning at 16:25. On Sunday the paper test finds the hinge side and the bottom loose, so the card says a technician should look at the door seal.

## How it works
The one-photo driver runs each task the pane names once on one photo, tells only the coaches it names, one result each, with the pane's setup on it, and then holds no frame; a task that can't run is reported, never told (`src/jarvis/api/static/console-vision.js`). The measure task does plain arithmetic on the photo inside the engine and returns numbers only, exactly one shape of `MeasureData`: the shares of fixed colour bands, at most {{fact:src/jarvis/vision/results.py:SHARES_MAX}}, a region's mean colour, a liquid line and how sure it is, or the leaves' share of a board (`src/jarvis/api/static/console-vision-r9.js`). A white reference you tap, a plate or a sheet of paper, corrects the light (`src/jarvis/api/static/console-vision-r9.js`). The registry lists each kitchen coach with its tasks, whether it takes a photo or a live look, and the one tally model its kept numbers must fit; a tally that doesn't fit is dropped (`parse_tally`). The use cases for a camera fixed in the kitchen are listed with a note that they wait for that camera, and are never offered (`src/jarvis/coach/usecases.py`). The fill level reads the line between the empty and full marks of a container you set up once, kept with `PUT /v1/kitchen/containers/{slot}`, as about so many millilitres; a dark, blurred or tilted photo, or a line it isn't sure of, is refused, never guessed (`src/jarvis/api/static/console-coach-fill.js`). A drink you confirm goes to your water log through `POST /v1/kitchen/water`, and `DELETE /v1/kitchen/water/{undo}` takes it off again within {{fact:src/jarvis/coach/water.py:UNDO_S}} seconds (`CoachWaterLog`). Ripeness weighs the skin's colour bands from unripe to ripe for banana, mango, tomato, papaya or guava, adds the dark-spot share, and always says it judges colour only (`src/jarvis/api/static/console-coach-ripe.js`). Trim yield divides the leaf area after by the area before on the same board, and keeps your two weights beside it when you type them (`src/jarvis/api/static/console-coach-trim.js`). Browning measures the standard colour distance, Delta E, of the cut side from your first photo and turns it into a score with the minutes since cutting; the same two photos always give the same score (`src/jarvis/api/static/console-coach-browning.js`). The door seal check records firm, loose or falls for each side, keeps a dated result and a trend, and asks for a technician when more than one side fails (`src/jarvis/api/static/console-coach-gasket.js`).

## What it costs
Nothing: every measure is arithmetic in your phone's browser, with no model file and no AI call (`src/jarvis/api/static/console-vision-r9.js`). A kept result is one small sealed write, and a glass is one more line in your water log (`src/jarvis/coach/water.py`).

## When it fails
A photo too dark or blurred is not measured, and a liquid line the task isn't sure of is refused with "I can't read the level." (`src/jarvis/api/static/console-coach-fill.js`). The amount is worked out in a straight line between the empty and full marks, so a tapered bottle reads its line's height, not its volume (`src/jarvis/api/static/console-coach-fill.js`). Without a white reference ripeness and browning say "about" (`src/jarvis/api/static/console-coach-ripe.js`). No bruise, mould or cut is looked for, and no tear in the door seal: only colours and your paper test (`src/jarvis/api/static/console-coach-ripe.js`, `src/jarvis/api/static/console-coach-gasket.js`). The water routes refuse when the helpers are off or the token key is missing, and an Undo after its time, or after a restart, is refused too (`src/jarvis/api/kitchen_vision.py`).
