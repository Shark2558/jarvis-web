---
page: pg_card_c96
written_by: Workshop · Mark XXVII
written_on: 2026-12-01
sources:
  "evals/r9/meals.py": "b9b1a9a68af30609"
  "src/jarvis/api/kitchen_vision.py": "1621f66602ee73a4"
  "src/jarvis/api/r9_wiring.py": "71142f57ae24bcaf"
  "src/jarvis/api/static/console-coach-dish.js": "53b9352f987d5b0b"
  "src/jarvis/api/static/console-coach-plate.js": "26544018f76a55ed"
  "src/jarvis/meals/__init__.py": "bf7e77039273e15d"
  "src/jarvis/meals/ask.py": "f9fe2956feb89ddc"
  "src/jarvis/meals/data/plate_table.json": "5dec181c23618060"
  "src/jarvis/meals/data/starter_dishes.json": "9e4f6f50d6d01428"
  "src/jarvis/meals/dishes.py": "1b6f909f577f137a"
  "src/jarvis/meals/groups.py": "6ceb254f2d420245"
  "src/jarvis/meals/models.py": "3c655ae1d66ce190"
  "src/jarvis/meals/plate.py": "4e83832b8b11f6bb"
  "src/jarvis/meals/ports.py": "f9cdc15c06461bff"
  "src/jarvis/meals/privacy.py": "a95feca9f32c092c"
  "src/jarvis/meals/products.py": "fe085efcce98a2d2"
  "src/jarvis/meals/service.py": "dc0b13d52df234dc"
  "src/jarvis/meals/store.py": "ef0b72182c2654da"
  "src/jarvis/meals/tools.py": "07d4feb0b9995096"
  "src/jarvis/meals/words.py": "2703143920e6620c"
  "tests/test_r9_a_ask.py": "10810da092ca8f51"
  "tests/test_r9_a_meals.py": "a924a686e638e039"
---
## In plain words
This is how JARVIS keeps a log of what you eat, from a photo you take with your phone. You photograph your plate; the phone turns the photo into a fingerprint, a list of numbers that can't show the picture, and compares it with the dishes you confirmed before, so it suggests your own dishes, the most likely first (`src/jarvis/api/static/console-coach-dish.js`). Nothing is kept until you press Confirm, and your correction always wins and teaches the next suggestion (`src/jarvis/meals/service.py`). A plate check sets your plate's food groups beside the "My Plate for the Day" guide of India's National Institute of Nutrition, as a picture of your plate, never advice (`src/jarvis/api/static/console-coach-plate.js`). Only when you tap "Ask Claude about this dish" does one photo leave the phone, after its price (`src/jarvis/meals/ask.py`).

## Example (made up)
At 13:20 Arjun photographs his lunch. The phone suggests "Rice, dal and cabbage thoran" first, from the 4 times he logged it, and "Curd rice" second. He picks the first, sets the portion to 1.5 and presses Confirm: the meal is kept at about 640 kcal, 21 g protein and 15 g fat, and the photo's fingerprint joins that dish. He taps Plate check and takes one more photo: cereals 48 % and vegetables and fruit 25 %, against the guide's 21 % and 42 %, so the card says "More cereals and millets and less vegetables and fruit than the guide's day." On Sunday a new sweet puzzles it, so he reads the price card, about ₹0.03, and taps Send once; Claude suggests "Ada pradhaman", which he confirms.

## How it works
On the phone the dish coach scores each dish you confirmed by its nearest fingerprint to the photo's and suggests the best few above a fixed bar; a photo that matches nothing says "Name this dish" with the starter list, and one too dark, too bright or blurred says so, never a guess (`src/jarvis/api/static/console-coach-dish.js`). Your library reaches the phone through `GET /v1/kitchen/dishes`, and a confirmed photo's fingerprint joins its dish through `PUT /v1/kitchen/dishes`; each dish keeps its newest {{fact:src/jarvis/meals/models.py:PRINTS_MAX}}, in pages of {{fact:src/jarvis/meals/models.py:PAGE_SIZE}}, at most {{fact:src/jarvis/meals/models.py:DISHES_MAX}} dishes (`DishStore`). `MealService` keeps a meal only when the pane sends it confirmed, and works out its numbers itself, never the phone's: your saved recipe first, then a scanned packet's label, then the starter list's recipe; a dish it knows nothing about, or a recipe whose known share of raw weight is under {{fact:src/jarvis/meals/service.py:MATCHED_MIN}}, keeps no values (`src/jarvis/meals/service.py`). `StarterList` reads the bundled dishes of India's regional kitchens, each with its groups and a starter recipe, and reads a name made of dishes as its parts only when each is listed (`src/jarvis/meals/dishes.py`). A meal cooked from a saved recipe then takes its ingredients down in your pantry once (`MealService`). `MealStore` seals each day's meals with JARVIS's own key for health data, at most {{fact:src/jarvis/meals/models.py:MEALS_PER_DAY}} a day, and the morning sweep removes days older than `coach_keep_days` (`src/jarvis/api/r9_wiring.py:MealSweep`). The plate coach takes each dish's groups from the starter list or your answer, shares the photo's colour bands among the dishes whose colours they are, and compares the five groups with the guide's shares in `src/jarvis/meals/data/plate_table.json`; your drag always wins and only Save keeps it (`src/jarvis/api/static/console-coach-plate.js`); `GET /v1/kitchen/meals` hands Helpers the guide's shares and source (`PlateFile`). For the paid check, `DishAsk` refuses with No-AI on or no brain that sees, asks your monthly limit, prices one look of {{fact:src/jarvis/meals/ask.py:IN_TOKENS}} tokens in and at most {{fact:src/jarvis/meals/ask.py:OUT_TOKENS}} out, rounded up to the paise, and gives a token good once for {{fact:src/jarvis/meals/ask.py:CARD_TTL_S}} seconds, bound to the brain it priced (`GET /v1/kitchen/ask`). `POST /v1/kitchen/ask` sends that one photo with fixed words through R11.1's picture path and keeps at most {{fact:src/jarvis/meals/ask.py:NAMES_MAX}} names from a fixed reply form (`answer_of`). The brain reads meals only through the read-only meals tool, names fenced as data (`src/jarvis/meals/tools.py`).

## What it costs
Nothing for the meal log, the dish suggestions and the plate: they run on your phone and on fixed rules, with no AI call (`src/jarvis/api/static/console-coach-dish.js`). The paid dish check is the one exception: a few paise a tap on the fast brain, priced before each tap and counted in your monthly limit like any reply (`src/jarvis/meals/ask.py`). The meals and dishes are small sealed documents in Firestore (`src/jarvis/meals/store.py`).

## When it fails
Without the server's token key nothing is kept, never in clear, and a day or a page that won't open is never overwritten (`src/jarvis/meals/store.py`). A full day or a full library is refused in plain words (`MealDayFull`, `LibraryFull`). A pantry that won't change after a cooked meal leaves the meal kept (`src/jarvis/meals/service.py`). The paid check answers in R11.1's own words and sends nothing when No-AI is on, your limit is reached or no brain sees pictures; a used or old card, or one priced for another brain than the one that would look now, shows the price again, and a reply outside the fixed form is "I couldn't tell." (`src/jarvis/meals/ask.py`). Your answer for an unlisted dish's group isn't remembered, and two dishes of one colour share it by portion until your drag fixes it (`src/jarvis/api/static/console-coach-plate.js`).
