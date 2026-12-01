---
page: pg_card_c92
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "evals/r8_1/strength.py": "52b46c8c03563896"
  "src/jarvis/api/static/console-coach-band.js": "bc22d3fd6bfb710c"
  "src/jarvis/api/static/console-coach-form.js": "e9380243c6b283f0"
  "src/jarvis/api/static/console-coach-geom.js": "423d52f537ce5e85"
  "src/jarvis/api/static/console-coach-plank.js": "b0205670da1a87fd"
  "src/jarvis/api/static/console-coach-reps.js": "479b94108e8ef5ab"
  "src/jarvis/api/static/console-coach-space.js": "adb3caf42ff1325b"
  "src/jarvis/api/static/console-coach-warmup.js": "e02a2c7ab3f825cf"
  "src/jarvis/coach/usecases.py": "bb44e03acaf6e8f4"
  "tests/fixtures/r8/strength_sequences.mjs": "059acb6347ebefa6"
  "tests/test_r81_e_coaches.py": "aa57441752524a0b"
---
## In plain words
These are the strength coaches of the Workout pane, for a phone on a tripod. One counts your reps and their tempo, and finds out by itself whether you are doing squats, lunges, push-ups, curls, shoulder presses or jumping jacks (`src/jarvis/api/static/console-coach-reps.js`). Others tick off a warm-up checklist, count band work and say when the band's hand leaves the picture, give one fixed form tip a rep for squats and push-ups, and time your plank and keep it straight. Before you start, a space check names anything on the floor you might trip on, and keeps nothing (`src/jarvis/api/static/console-coach-space.js`). Every tip is a fixed rule worked out on the phone, never an AI, and every screen ends with "Stop if anything hurts."

## Example (made up)
You warm up first: the checklist ticks Reach overhead 5 of 5, then the knee lifts, until it says the warm-up is done. Then 3 sets of squats with a short rest between: the big number counts 10 a set, and the line under it reads "Tempo: down 1.6 s, up 1.0 s". Side on for push-ups, your hips dip on rep 6 and the card says "Lift your hips into a straight line."; rep 7 is clean and says "Good rep." A plank held 48 seconds with one sag is kept as your best. Before all that, the space check said "Not clear: move the bottle." until you picked it up.

## How it works
Each coach is a use case of the engine: it gets the body's points from each frame and gives back a view of fixed widgets and a tally, with no page, network, storage or camera of its own (`tests/test_r81_e_coaches.py`).
Each imports only the shared geometry, the angle and distance helpers and the rep counter (`src/jarvis/api/static/console-coach-geom.js`).
The rep counter finds the exercise from the body's shape, the torso's tilt, the stance and the arms, and counts each on one joint angle: a dip below its low line and a rise above its high line, so a half rep never counts (`src/jarvis/api/static/console-coach-reps.js`).
Its tempo is how long each rep moved down and up, read from the angle's speed, so a pause at the top or bottom isn't counted as moving, and a long rest starts a new set (`src/jarvis/api/static/console-coach-reps.js`).
The warm-up gives each of its moves its own counter and a check of the body's shape, so one move never ticks another (`src/jarvis/api/static/console-coach-warmup.js`).
Band work counts the working elbow's reps and prompts the moment the hand holding the band is unseen or at the picture's edge for a moment (`src/jarvis/api/static/console-coach-band.js`).
Form judges each rep once, at its end, by fixed rules for depth, chest, knees, hips and elbows, and shows the first one broken, at most one tip a rep (`src/jarvis/api/static/console-coach-form.js`).
The plank runs from the first plank frame to the last, and a sag or pike held a moment is said once as a fixed tip (`src/jarvis/api/static/console-coach-plank.js`).
The space check marks your width plus half your height on each side, from your knees to the floor, and names a thing from its fixed list only when it was fairly sure and the last few looks mostly agree (`src/jarvis/api/static/console-coach-space.js`).
Each kept tally must fit its coach's model in `src/jarvis/coach/usecases.py`, and the space check has none (`parse_tally`).
`evals/r8_1/strength.py` replays made-up sessions through the real modules, and its negative controls, such as a counter that takes half reps, must make it fail.

## What it costs
Nothing: every coach runs on the phone with fixed rules and no AI call (`src/jarvis/api/static/console-coach-reps.js`). A session keeps one small tally a body, and the space check keeps nothing (`src/jarvis/coach/usecases.py`).

## When it fails
A point the model isn't sure of is left out, so a body half out of view counts nothing until it is seen again (`src/jarvis/api/static/console-coach-reps.js`). A move none of the rules recognises isn't counted. Before you stand in view, the space check says "Stand where you will exercise, all of you in view." A tally that doesn't fit its model is dropped, never repaired (`parse_tally`). The phone may stand upright: the coaches take their points in the frame's height units, so squat depth, the form tips and the space check's width read the same as in a square frame (`src/jarvis/api/static/console-coach-geom.js`); `tests/test_r81_review_aspect.py` runs the same made-up scene through both. A pose model file whose bytes differ from its pin is never loaded, and then none of them starts.
