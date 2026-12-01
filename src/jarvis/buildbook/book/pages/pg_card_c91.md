---
page: pg_card_c91
written_by: Workshop · Mark XXVII
written_on: 2026-12-01
sources:
  "src/jarvis/api/coach.py": "32b204731fbaebf8"
  "src/jarvis/api/static/console-camera-panel.js": "ca00df1682bdb8f4"
  "src/jarvis/api/static/console-coach-workout.js": "62f49504baf60309"
  "src/jarvis/api/static/console-coach.css": "a47a3436bdecc4a2"
  "src/jarvis/api/static/console-vision.js": "32fc798d5529118e"
  "tests/browser/test_r81_workout_pane.py": "257080aaac45f9dd"
  "tests/fixtures/r8/driver.mjs": "05b6d1364da07b75"
  "tests/test_r81_i1_join.py": "161d7a034f07faab"
---
## In plain words
The Workout pane turns a phone on a tripod into a quiet personal trainer. In Camera, Workout you first check that the phone sees all of you and that the floor around you is clear, then pick a session: strength, flow, dynamic moves, or a partner stretch, a walk, sit to stand or your meal pace (`src/jarvis/api/static/console-coach-workout.js`). While you exercise, the phone's screen is your scoreboard: big counts and times you read from across the room, a tip when your form slips, and lines that draw your body instead of showing the picture. Only the numbers are kept; the picture never leaves the phone. Every screen says "Stop if anything hurts.", and a handstand is never timed without a wall or a spotter.

## Example (made up)
On Saturday at 7:00 you stand the phone on its tripod about 2.5 metres away and open Camera, Workout. Check my position says "All of you is in view." and Check the space says "Clear: nothing in your space to trip on or hit." You start Squats: the screen fills, lines trace your body, and the phone's voice says each rep. On rep 9 a card says "Go a little lower: hips to knee height." At 15 you pause for water; the camera goes off, and Resume carries on from 15. When you press Stop, one tally is kept: 2 sets, 24 reps, 1.4 seconds down and 1.1 up. Later you pick Handstand, and nothing starts until you tap A wall behind me.

## How it works
`src/jarvis/api/static/console-coach-workout.js` joins the Camera panel through its mode hook, so it runs only in Camera, Workout (`src/jarvis/api/static/console-camera-panel.js`).
Check my position and Check the space each take a short look with the space check and keep nothing (`src/jarvis/api/static/console-coach-workout.js`).
A handstand, shadowboxing, agility, a partner stretch, the walk, tai chi and dance first ask for their setup, and nothing starts until you pick it (`src/jarvis/api/static/console-coach-workout.js`).
A session starts only from your tap: the front camera, this phone's switches in Cameras, then `GET /v1/coach/usecases` to confirm each coach is a phone coach (`coach_usecases`).
The engine then runs the session's coaches with its setup on every Result, so a choice reaches only them (`src/jarvis/api/static/console-vision.js`).
The view is drawn from fixed widgets only, big tiles, a meter, a tip card and a checklist, and the browser's own voice says each new count, tip and pause; with Voice off only the handstand's safety lines, "Come down now." among them, are still said (`src/jarvis/api/static/console-coach-workout.js`).
The body lines are the pane's own reader: it keeps each followed body's newest points in the page's memory, draws them scaled to the frame and mirrored for the front camera, and drops them when the look pauses or ends (`src/jarvis/api/static/console-coach-workout.js`).
`tests/browser/test_r81_workout_pane.py` checks that no point is in any request, beacon, socket or browser storage.
For band work you tap the band's anchor once; the pane compares that small patch's brightness with how it looked, in memory only, and says at once when the anchor is out of sight (`src/jarvis/api/static/console-coach-workout.js`).
Pause stops the camera and keeps the counts, and only a tap resumes; a camera stopped under it pauses it (`src/jarvis/api/static/console-coach-workout.js`).
Stop sends each body's tally with `POST /v1/coach/results`, counts, times and scores only; a partner stretch keeps only yours (`coach_results`).
A recording, the body recorded longest, is saved with `PUT /v1/coach/routines/{rid}` as joint angles only (`coach_routine_put`).
`tests/test_r81_i1_join.py` runs a handstand through the real engine: it times nothing without a wall or a spotter.
The coach routes take at most {{fact:src/jarvis/api/coach.py:WRITES_PER_MINUTE}} writes a minute per owner (`write_limit`).

## What it costs
Nothing: the counting runs on the phone with fixed rules and no AI call, and the counts are spoken by the browser's own voice (`src/jarvis/api/static/console-coach-workout.js`). Each kept tally or recording is one small sealed write (`coach_results`, `coach_routines`).

## When it fails
If the browser blocks the camera, the pane says how to allow it, then Try again (`src/jarvis/api/static/console-coach-workout.js`). With this phone's camera or its room switched off in Cameras nothing starts, and a session running when that happens ends and says so. While the coaches follow one named person the phone starts nothing, because that needs the home camera. A tally the server refuses is dropped, never repaired, and a recording that wasn't kept is said at the end and must be recorded again. A low battery that isn't charging is said on screen. A pose model file whose bytes differ from its pin is never loaded, and then no session looks at all. The phone may stand upright: the coaches take their points in the frame's height units, so an angle reads the same as in a square frame (`src/jarvis/api/static/console-coach-geom.js`).
