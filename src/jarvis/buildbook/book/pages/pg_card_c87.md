---
page: pg_card_c87
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "evals/r8/coaches.py": "b0f0131b88cd04a2"
  "evals/r8/run.py": "4ea9797c47b94ad8"
  "src/jarvis/api/console_r8_assets.py": "63096d1917294523"
  "src/jarvis/api/static/console-coach-agility.js": "2930170485f0fd83"
  "src/jarvis/api/static/console-coach-balance.js": "abd94a6499f29899"
  "src/jarvis/api/static/console-coach-band.js": "74b6a0e137bb497b"
  "src/jarvis/api/static/console-coach-boxing.js": "910fb8f5911ebc4b"
  "src/jarvis/api/static/console-coach-bp.js": "2ad5e965dc231739"
  "src/jarvis/api/static/console-coach-bpcard.js": "b792ef66b4e456dc"
  "src/jarvis/api/static/console-coach-breath.js": "9877d92fc81a5c1e"
  "src/jarvis/api/static/console-coach-dance.js": "dc7b6f088dba7b98"
  "src/jarvis/api/static/console-coach-form.js": "d28b37ab7a8aa2f6"
  "src/jarvis/api/static/console-coach-geom.js": "e746713af0eb7c7b"
  "src/jarvis/api/static/console-coach-handrehab.js": "4254d87afca9d912"
  "src/jarvis/api/static/console-coach-handstand.js": "9a258fe18013135c"
  "src/jarvis/api/static/console-coach-jump.js": "59a107439ea46179"
  "src/jarvis/api/static/console-coach-kettlebell.js": "dcc142781012e507"
  "src/jarvis/api/static/console-coach-meal.js": "b377f977974ae3e3"
  "src/jarvis/api/static/console-coach-partner.js": "3e0d6f0d1cc0ddca"
  "src/jarvis/api/static/console-coach-pilates.js": "dcb43ac3400bb39b"
  "src/jarvis/api/static/console-coach-plank.js": "d13bc158c10fe34e"
  "src/jarvis/api/static/console-coach-reach.js": "169a174a617e6947"
  "src/jarvis/api/static/console-coach-reaction.js": "5977c64621bae836"
  "src/jarvis/api/static/console-coach-reps.js": "858111e3b313f496"
  "src/jarvis/api/static/console-coach-sitstand.js": "c4ec296351af6736"
  "src/jarvis/api/static/console-coach-space.js": "b943145fd1607333"
  "src/jarvis/api/static/console-coach-taichi.js": "07e12aa33c2b91b3"
  "src/jarvis/api/static/console-coach-view.js": "574c885abc7d52bc"
  "src/jarvis/api/static/console-coach-walk.js": "4841ce81e35322a6"
  "src/jarvis/api/static/console-coach-warmup.js": "60b28a362790f4b9"
  "src/jarvis/api/static/console-coach-water.js": "46fd79492f94422b"
  "src/jarvis/api/static/console-coach-workout.js": "020c3b3a974a2279"
  "src/jarvis/api/static/console-coach-yoga.js": "58ef65110d1015d6"
  "src/jarvis/coach/__init__.py": "1f6ef7e76d970bf2"
  "src/jarvis/coach/bp.py": "c3d01242c12c1db2"
  "src/jarvis/coach/brief.py": "c3336362ef72420e"
  "src/jarvis/coach/day.py": "c4dcbf968fa06436"
  "src/jarvis/coach/home/__init__.py": "9cf6c9c6cf5db79c"
  "src/jarvis/coach/home/activity.py": "d967b398a9425c9f"
  "src/jarvis/coach/home/bp_posture.py": "e598d26f644b8fec"
  "src/jarvis/coach/home/engines.py": "1f9188e136e88705"
  "src/jarvis/coach/home/identify.py": "ba145afe1f5ed7db"
  "src/jarvis/coach/home/posture.py": "ad2b212edb141370"
  "src/jarvis/coach/home/runtime.py": "039788443682bc9f"
  "src/jarvis/coach/home/seated.py": "98e880de0901cc15"
  "src/jarvis/coach/live.py": "5dd2afb51348be8a"
  "src/jarvis/coach/people.py": "637a362539ea50ee"
  "src/jarvis/coach/ports.py": "48cc91fce35963ee"
  "src/jarvis/coach/privacy.py": "ae7e6a373c63d475"
  "src/jarvis/coach/screentime.py": "cdeedb416c018e26"
  "src/jarvis/coach/sources.py": "997176c9d5e8cd10"
  "src/jarvis/coach/store.py": "529c927229f94ecf"
  "src/jarvis/coach/target.py": "3f80609880634f1c"
  "src/jarvis/coach/tools.py": "7a093fc91fa0231b"
  "src/jarvis/coach/usecases.py": "b73a3758958f9086"
  "src/jarvis/coach/water.py": "3d42d214227d41cf"
  "src/jarvis/coach/words.py": "8731876f6c2b45c6"
  "tests/test_r8_d_coaches.py": "13b03e5125ee0c84"
  "tests/test_r8_i1_safety.py": "b3edf58b510f1dc0"
  "tests/test_r8_k_bp_card.py": "f3ecb1a5e24ff2b9"
  "tests/test_r8_not_medical.py": "a2a835f59bf105ff"
  "tests/test_r8_review_aspect.py": "86252a3b9642bd58"
---
## In plain words
These are the short exercises JARVIS runs at your desk, and the way it takes your blood-pressure reading. On the laptop's webcam, in Camera, Desk, there is a reaction game, a breathing pacer, a water counter, hand exercises and a reach-and-grasp practice; on the home camera, seated movement and a checklist for sitting right before a reading (`src/jarvis/coach/usecases.py`). For your blood pressure you hold your monitor up to the webcam: JARVIS reads its top, bottom and pulse numbers and asks "Is this right?", and you confirm, correct or retake. Nothing is kept until you press Confirm (`src/jarvis/coach/bp.py:BpConfirm`). Every coach says only fixed sentences, practice only, never a diagnosis or a dose (`src/jarvis/coach/words.py`).

## Example (made up)
At 8:10 you have rested 5 minutes at the desk and taken your reading. You tap Read my monitor and hold it up to the webcam; two reads in a row agree, the camera stops, and the card shows 128, 82 and 72 with "Is this right?". The pulse was really 74, so you tap Correct, type 74 and press Confirm; only now is it sent and kept. The card names its category from the American Heart Association's 2025 chart, says your last 5 readings averaged 131/84, and draws your last 30 days. Had it shown 186/104, the Association's steps would have come first: wait 5 minutes and measure again, contact your doctor right away if it is still that high, and with chest pain or the other warning signs call 112.

## How it works
`src/jarvis/coach/usecases.py` lists every coach with its camera, its engine tasks and rate, whether its results are health data, and the one model its kept numbers must fit; a tally that doesn't fit is dropped, never repaired (`parse_tally`). The reaction game times each touch of a lit circle (`src/jarvis/api/static/console-coach-reaction.js`), and Breathe paces a rhythm and estimates breaths a minute from your shoulders, as practice only (`src/jarvis/api/static/console-coach-breath.js`). Water counts a sip when a cup, bottle or glass reaches your lips and comes down (`src/jarvis/api/static/console-coach-water.js`). Hand exercises count open-and-close, finger taps and thumb-to-finger touches with their range of movement (`src/jarvis/api/static/console-coach-handrehab.js`), and reach and grasp times each reach to a cup, the same moves always scoring the same (`src/jarvis/api/static/console-coach-reach.js`). Each scales across by the frame's shape, so a wide webcam measures true (`console-coach-geom.js`). Their views are drawn only from fixed widgets, never as markup (`src/jarvis/api/static/console-coach-view.js`). Seated movement counts seated moves side-on; a set's target starts at {{fact:src/jarvis/coach/home/seated.py:TARGET0}}, drops after an unfinished set and rises after easy sets in a row (`SeatedCoach`). The checklist marks your back, feet, legs, arm at heart level, stillness and {{fact:src/jarvis/coach/home/bp_posture.py:REST_S}} seconds of rest, with a score (`BpPostureCoach`). For a reading, `proposal_from_digits` makes the monitor's lines a proposal only when each was read with a score of at least {{fact:src/jarvis/coach/bp.py:READ_MIN_SCORE}} and the top number is the larger, never a guess, and the console uses the same rule (`src/jarvis/api/static/console-coach-bp.js`). The reading card the Desk pane loads (`src/jarvis/api/console_r8_assets.py`) sends nothing before Confirm, then only the numbers, when they were taken and whether read or typed (`BpConfirm`). The server keeps only that confirmed reading, sealed (`src/jarvis/coach/store.py`). `reading_view` answers with the category, its source named, the trend and the practice note; above {{fact:src/jarvis/coach/bp.py:SEVERE_SYSTOLIC}}/{{fact:src/jarvis/coach/bp.py:SEVERE_DIASTOLIC}} the Association's own steps come first, with India's emergency number (`src/jarvis/coach/bp.py`). `trend_of` averages your last {{fact:src/jarvis/coach/bp.py:TREND_N}} readings and how far that moved, in numbers only (`trend_line`). `tests/test_r8_not_medical.py` scans every coach's words and the category lines for diagnosis, medicine or dose words.

## What it costs
Nothing: every coach runs on your laptop or the home laptop with fixed rules and no AI call (`src/jarvis/coach/usecases.py`), and the monitor is read in your browser (`src/jarvis/api/static/console-coach-bp.js`). A kept reading is one small sealed write, within the limit of {{fact:src/jarvis/coach/store.py:PER_DAY_MAX}} kept results a day (`src/jarvis/coach/store.py`).

## When it fails
A screen the reader isn't sure of is never guessed: the card says so and asks you to type the numbers, or hold the monitor up and retake (`src/jarvis/coach/bp.py`). Numbers outside the monitor's ranges, or a bottom number that isn't below the top, are refused (`BpReading`). Without the server's token key nothing is kept, never in clear (`src/jarvis/coach/store.py`). A tally that doesn't fit its coach is dropped (`parse_tally`). A pose or hands model whose bytes differ from its pin is never loaded, so the coaches that need it don't start; the monitor reading uses only the digits task (`src/jarvis/api/static/console-coach-bp.js`). A glass the water coach counts stays in its tally and doesn't reach the Helpers water log, which no route joins (`src/jarvis/coach/water.py`).
Planned: the workout coaches for a phone on a tripod, stubs today (`src/jarvis/api/static/console-coach-workout.js`).
