---
page: pg_card_c94
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "evals/r8_1/dynamic.py": "51e1d648c44b4167"
  "src/jarvis/api/static/console-coach-agility.js": "1dd4908560ec15ef"
  "src/jarvis/api/static/console-coach-boxing.js": "177f315a3567357b"
  "src/jarvis/api/static/console-coach-geom.js": "423d52f537ce5e85"
  "src/jarvis/api/static/console-coach-handstand.js": "41aae7364c08f661"
  "src/jarvis/api/static/console-coach-jump.js": "578b43d1fe4c9c1d"
  "src/jarvis/api/static/console-coach-kettlebell.js": "d55944f77ddbaad0"
  "src/jarvis/coach/usecases.py": "44eb2ae727b8e21a"
  "tests/fixtures/r8/dynamic_sequences.mjs": "1b99ab396ec5efe2"
  "tests/test_r81_g_coaches.py": "3252b1807fa16d68"
---
## In plain words
These are the fast coaches of the Workout pane, for a phone on a tripod. Shadowboxing counts your punches and tells jabs, crosses, hooks and uppercuts apart (`src/jarvis/api/static/console-coach-boxing.js`). Agility times your runs between marks you tap on the screen. Jumps work out your height from how long you were in the air and check how softly you landed. The kettlebell coach counts your swings and tells a hip hinge from a squat. The handstand coach comes with a firm rule: it times nothing until you say there is a wall behind you or a spotter with you, and it tells you to come down when your hips drift too far or it loses sight of you (`src/jarvis/api/static/console-coach-handstand.js`). Every screen says "Stop if anything hurts."

## Example (made up)
You box for 2 minutes facing the phone: the big number reaches 64 punches, and the line reads "Last combination: jab, cross, hook." For agility you tap 4 marks on the picture, stand on the first, and run: the splits are 2.1, 1.8 and 2.4 seconds, 6.3 in all. Your best jump is 38 cm, and on the third a card says "Land softly: bend your knees as you land." With the kettlebell, 20 swings, 17 of them hinges, and one tip: "Push your hips back and keep your shins nearly upright." Then you pick Handstand, tap A wall behind me and kick up; at 14 seconds your hips drift, the voice says "Hips drifting. Push tall through your shoulders.", and when they keep going the voice says "Come down now."

## How it works
Each coach is a use case of the engine: it gets the body's points from each frame and gives back a view of fixed widgets and a tally, importing only the shared geometry (`tests/test_r81_g_coaches.py`, `src/jarvis/api/static/console-coach-geom.js`).
Shadowboxing learns where each wrist rests in your guard; a punch is the wrist leaving it far and returning quickly, a straight one is a jab or a cross by which hand leads, else an uppercut or a hook by its path (`src/jarvis/api/static/console-coach-boxing.js`).
The lead hand is the shoulder nearer the camera, then the front foot you picked, and at a slow frame rate the punch types are marked as about right (`src/jarvis/api/static/console-coach-boxing.js`).
Agility turns each mark you tapped into a small gate; standing in the first makes you ready, the clock starts as your feet leave it and each split ends as they reach the next, worked out between frames (`src/jarvis/api/static/console-coach-agility.js`).
A skipped mark spoils that run, and a run with no next mark for a long while is dropped (`src/jarvis/api/static/console-coach-agility.js`).
Jumps take the height from the flight time alone, the lower foot leaving and meeting the floor, so no scale is needed, and judge the landing just after it as stiff or knees-in (`src/jarvis/api/static/console-coach-jump.js`).
The handstand reads its support from the pane's setup on every Result; without a wall or a spotter it times nothing, and upside down anyway it says to come down (`src/jarvis/api/static/console-coach-handstand.js`).
During a hold it sets where your hips stack over your hands, warns as they drift, and past the limit shows "Come down now.", which the pane also says aloud, and counts it; a spotter in view is another body that never holds (`src/jarvis/api/static/console-coach-handstand.js`).
The kettlebell coach follows the middle of your wrists as the bell's path, counts a swing only from low to chest height, and at its bottom compares the hip's bend with the knee's to tell a hinge from a squat (`src/jarvis/api/static/console-coach-kettlebell.js`).
Each kept tally must fit its coach's model in `src/jarvis/coach/usecases.py` (`parse_tally`).
`evals/r8_1/dynamic.py` replays made-up sessions through the real modules, and its negative controls must make it fail.

## What it costs
Nothing: the coaches run on the phone with fixed rules and no AI call (`src/jarvis/api/static/console-coach-boxing.js`). Each session keeps one small tally a body (`src/jarvis/coach/usecases.py`).

## When it fails
Without a wall or a spotter picked, no handstand is timed or kept (`src/jarvis/api/static/console-coach-handstand.js`). Without the marks, agility times nothing and asks for them (`src/jarvis/api/static/console-coach-agility.js`). The phone looks at its usual frame rate, so punch types and jump heights are shown as about right. Upside-down tracking on a real phone is still to be tried; when the model loses you mid-hold, the hold ends and you are told to come down safely. The phone may stand upright: the points come in the frame's height units, so a drift, a hinge and an agility gate read the same as in a square frame (`src/jarvis/api/static/console-coach-geom.js`). A pose model file whose bytes differ from its pin is never loaded, and then none of them starts.
