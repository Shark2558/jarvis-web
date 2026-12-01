---
page: pg_card_c93
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "evals/r8_1/flow.py": "c064c15510754260"
  "src/jarvis/api/static/console-coach-balance.js": "244d897c68fa3f77"
  "src/jarvis/api/static/console-coach-dance.js": "e04d72a0090d43b8"
  "src/jarvis/api/static/console-coach-geom.js": "423d52f537ce5e85"
  "src/jarvis/api/static/console-coach-pilates.js": "5692d7b120d3630e"
  "src/jarvis/api/static/console-coach-taichi.js": "645c5612ac8d2b4a"
  "src/jarvis/api/static/console-coach-yoga.js": "e86bc1b4aeadfc67"
  "src/jarvis/coach/store.py": "57fe6103c2cb1f35"
  "src/jarvis/coach/usecases.py": "bb44e03acaf6e8f4"
  "tests/fixtures/r8/flow_sequences.mjs": "340073ef4ed72e3e"
  "tests/test_r81_f_coaches.py": "d6544fc040430ffd"
---
## In plain words
These are the slower coaches of the Workout pane, for a phone on a tripod. Yoga recognises the poses on its list and times how long you hold each still (`src/jarvis/api/static/console-coach-yoga.js`). Single-leg balance times how long one foot stays off the floor and scores how steady you were. Pilates follows the classical mat sequence step by step and says when a step comes out of order. For tai chi and dance there is no ready-made routine: you record your own once, and from then on the phone compares you with it, the form's steps for tai chi and your timing for dance (`src/jarvis/api/static/console-coach-taichi.js`). Your recording is kept as joint angles only, never a picture.

## Example (made up)
On Sunday you hold Tree for 24 seconds and Warrior II for 31; the pane shows 2 holds and "Best: Warrior II, 31 s". On one leg you last 18 seconds on your right leg with a steadiness of 82 %. In Pilates you do the roll up before the hundred, and a card says the roll up is out of order. Then you tap Record it now for tai chi, move through your form for 3 minutes and press Stop; the pane says your recording is kept. Next Sunday you tap Follow my recording: the big number shows 7 steps of 9, and "Keep it slow and even." flashes once when you rush a turn.

## How it works
Each coach is a use case of the engine: it gets the body's points from each frame and gives back a view of fixed widgets and a tally, importing only the shared geometry (`tests/test_r81_f_coaches.py`, `src/jarvis/api/static/console-coach-geom.js`).
Yoga tests each frame against a fixed rule for every pose on the registry's list, side on or facing the phone, and a hold is that pose seen while the body is nearly still; a very short hold doesn't count (`src/jarvis/api/static/console-coach-yoga.js`).
Balance finds the standing leg from the body, starts the hold when the other ankle rises clear of the floor, and scores the sway of your centre left and right after the hold settles (`src/jarvis/api/static/console-coach-balance.js`).
Pilates finds each step of the mat order by its own rule; a step held steady for a moment is done, and one done after a later step is said by name, marked in the checklist and counted (`src/jarvis/api/static/console-coach-pilates.js`).
To record, tai chi and dance keep the directions of the torso, upper arms, forearms, thighs and shins on a fixed grid of rows, up to a set length, angles only, and hand them to the pane in chunks to save (`src/jarvis/api/static/console-coach-dance.js`).
Following, tai chi takes the pauses in your recording as the form's steps, marks a step done when your posture comes close to it in order, and costs smoothness points for a sudden flick (`src/jarvis/api/static/console-coach-taichi.js`).
Dance compares each moment with your routine a little behind and ahead; its sync score falls with your timing error and with your shape's difference past a margin, and the hint says behind or ahead (`src/jarvis/api/static/console-coach-dance.js`).
`RoutineStore` seals each recording under an id of its own kind in `coach_routines`, at most {{fact:src/jarvis/coach/store.py:ANGLES_MAX}} rows of up to {{fact:src/jarvis/coach/store.py:JOINTS_MAX}} angles (`Routine`).
Each other kept tally must fit its coach's model in `src/jarvis/coach/usecases.py` (`parse_tally`).
`evals/r8_1/flow.py` replays made-up sessions through the real modules, and its negative controls must make it fail.

## What it costs
Nothing: the coaches run on the phone with fixed rules and no AI call (`src/jarvis/api/static/console-coach-yoga.js`). A recording is one sealed document of numbers, and each session one small tally (`RoutineStore`).

## When it fails
With no recording yet, tai chi and dance offer to record one first (`src/jarvis/api/static/console-coach-taichi.js`). A recording that is too short gives nothing to keep, and one stops at its time limit, so split a longer form. One that couldn't be saved is said at the end and must be recorded again. Recording again replaces one, and the Privacy panel's Your recorded routines row downloads them or deletes them all with your passkey (`routines_row`). The phone may stand upright: the points come in the frame's height units, so a recording made with the phone one way is followed with it the other (`src/jarvis/api/static/console-coach-geom.js`). A pose model file whose bytes differ from its pin is never loaded, and then none of them starts.
