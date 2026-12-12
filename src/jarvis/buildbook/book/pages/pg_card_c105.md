---
page: pg_card_c105
written_by: Workshop · Mark XXVIII
written_on: 2026-12-03
sources:
  "evals/r10/thermometer.py": "91a1ecb0555f2791"
  "src/jarvis/api/static/console-coach-bp.js": "545462724ed4b70f"
  "src/jarvis/api/static/console-coach-thermo.js": "cc8fc6e5fc9dbc48"
  "src/jarvis/api/static/console-vision-r8.js": "7ea12c5e23cd3849"
  "src/jarvis/api/static/console-vision.js": "5b109274c027a455"
  "src/jarvis/coach/bp.py": "5ac5fefa869f10f1"
  "src/jarvis/coach/care/readings.py": "05e3a3d10825ceeb"
  "src/jarvis/coach/care/thermo.py": "9edd727cc7fa8715"
  "src/jarvis/coach/usecases.py": "b69cffe4fb9e585b"
  "src/jarvis/vision/results.py": "1ccc70da6e4ae0be"
  "tests/test_r10_a_digits.py": "164bec1214fca59e"
  "tests/test_r10_a_readings.py": "e2eb4633845d58ce"
  "tests/test_r10_a_thermo.py": "de1647ad38418bed"
---
## In plain words
You photograph a digital thermometer's screen, and your phone reads the number with plain arithmetic, no AI (`src/jarvis/api/static/console-coach-thermo.js`). You confirm it, correct it or retake it; nothing is kept before you confirm (`src/jarvis/coach/care/readings.py`). The card shows the reading, the person's recent trend and, from a high temperature up, the NHS's own line with the page named and "Talk to your doctor about this reading." (`src/jarvis/coach/care/thermo.py`). JARVIS never gives a diagnosis, a medicine or a dose of its own, and it never guesses a number it isn't sure of (`src/jarvis/coach/care/thermo.py`).

## Example (made up)
Meera's son has a warm forehead. She picks him in Care, starts Thermometer, fits the screen inside the corners and takes the photo. The card asks "Is this right?" with 38.4 °C. She taps Confirm. Below the number it says "38 °C or more: a high temperature (by NHS, High temperature (fever) in children, 2024)." and "Talk to your doctor about this reading." The next morning a reading of 37.2 °C shows no line, and the small chart shows the two readings.

## How it works
The digits task reads a seven-segment screen with no model; since {{fact:release.label}} each line also carries a decimal point, up to {{fact:src/jarvis/vision/results.py:DIGIT_DP_MAX}} digits after it, and a C or F at its end, and a number up to {{fact:src/jarvis/vision/results.py:DIGIT_MAX}} (`src/jarvis/vision/results.py`). A screen of letters, such as Lo or Err, comes back as one empty line, and a blood-pressure screen read surely is never read again, so it reads as before (`src/jarvis/api/static/console-vision-r8.js`). The blood-pressure reading refuses any line with a point or a unit (`proposal_from_digits`). The thermometer check runs the digits and quality tasks on one photo inside the corners you fit (`src/jarvis/coach/usecases.py`). Its rule takes the one line read with a score of at least {{fact:src/jarvis/coach/care/thermo.py:READ_MIN}} and exactly {{fact:src/jarvis/coach/care/thermo.py:DECIMALS}} digit after its point; the unit is the screen's own C or F, else the one you set; and only a body temperature's range is accepted, kept as tenths of a degree Celsius and shown your way (`read`). The console and the server use the same rule, and tests hold them equal (`tests/test_r10_a_thermo.py`). The band lines are the NHS fever pages' own numbers and words with each page named, the adults' page for an adult and the children's page for a child or a baby; a baby's urgent row comes first, and below a high temperature there is no line (`lines`). The console takes those lines from the server's rows, never from a copy of its own (`NhsBands`). `ReadingsService` keeps a reading only after you confirm it, only for you or a person with their yes, and `check_kept` keeps a camera reading only as the reader proposed it, with a score of at least {{fact:src/jarvis/coach/care/thermo.py:CAMERA_SCORE_MIN}}, and a typed one as typed (`src/jarvis/coach/care/readings.py`).

## What it costs
Nothing: the screen is read by arithmetic in your phone's browser, and a reading is one small sealed write (`src/jarvis/api/static/console-vision-r8.js`, `src/jarvis/coach/care/readings.py`).

## When it fails
A glary, tilted or cut-off screen, or a line read with any doubt, is refused in plain words, never guessed, and you type the number instead, counted as corrected (`read`). A screen with no point is never a reading (`src/jarvis/coach/care/thermo.py`). Letters on the screen ask you to measure again (`read`). A number outside a body temperature's range is refused as not a body temperature (`c10_of`). The reader was proved on made-up screens only; your own thermometer is the live check (`evals/r10/thermometer.py`).
