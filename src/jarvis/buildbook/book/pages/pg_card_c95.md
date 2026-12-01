---
page: pg_card_c95
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "evals/r8_1/care.py": "e21b5f0c8a837d65"
  "src/jarvis/api/static/console-coach-geom.js": "423d52f537ce5e85"
  "src/jarvis/api/static/console-coach-meal.js": "38eaea7693bb37ff"
  "src/jarvis/api/static/console-coach-partner.js": "75355d6f522db887"
  "src/jarvis/api/static/console-coach-sitstand.js": "4ce1e5f5727ec986"
  "src/jarvis/api/static/console-coach-walk.js": "0bbdd9b5b50af5e0"
  "src/jarvis/coach/usecases.py": "bb44e03acaf6e8f4"
  "tests/fixtures/r8/tests_sequences.mjs": "c1df63e3ca2c8ab7"
  "tests/test_r81_h_coaches.py": "6b64f5c74562b90b"
---
## In plain words
These four coaches of the Workout pane are gentler practice measures, for a phone on a tripod or propped on the table. The partner stretch measures only your stretch while someone helps you, and never tracks your partner at all (`src/jarvis/api/static/console-coach-partner.js`). The six-minute walk counts your laps and turns along a course whose length you type. Sit to stand counts your full stands from a chair against the clock, and times how long a set of stands takes. Meal pace counts your bites and how long your meal took, and pauses whenever someone else is in view (`src/jarvis/api/static/console-coach-meal.js`). Each says plainly that it is practice, not a clinical test or medical advice, and none of them judges your numbers.

## Example (made up)
Your partner agrees, you tap My partner agrees: start and lie alone in view; the pane says "Got you. Your partner can join now." Your partner lifts your leg three times: 3 stretches, 42 seconds held in all, best range 71 degrees, and nothing about your partner is kept. In the corridor you type 15 metres and walk for six minutes: 24 laps, 23 turns, 360 metres. At the chair you do 13 full stands in 30 seconds, and your fifth came at 11.2 seconds. At dinner the phone counts 46 bites over 19 minutes, and pauses twice when a friend leans into view.

## How it works
Each coach is a use case of the engine: it gets the body's points from each frame and gives back a view of fixed widgets and a tally, importing only the shared geometry (`tests/test_r81_h_coaches.py`, `src/jarvis/api/static/console-coach-geom.js`).
The partner stretch starts nothing before your consent tap reaches it with each Result, and the phone matches no face, so a body is taken as you only when it comes alone in view first, shortly after your tap (`src/jarvis/api/static/console-coach-partner.js`).
Every other body gets a frozen "not you" state for the whole session: no point, count, time or angle, and nothing kept (`src/jarvis/api/static/console-coach-partner.js`).
Your stretch is the joint your partner moves most, hip, knee or shoulder; a stretch is held while near its deepest and still, and counts once held long enough (`src/jarvis/api/static/console-coach-partner.js`).
If your body suddenly jumps across the picture, as when the engine swaps the two people, your session ends there and keeps only what came before (`src/jarvis/api/static/console-coach-partner.js`).
The walk counts nothing until the course length you typed arrives with each Result; it watches your hips across the picture and your size from one end, and a turn is a reversal after a real length (`src/jarvis/api/static/console-coach-walk.js`).
The walk's clock starts with your first step, and the distance is your finished lengths times the course (`src/jarvis/api/static/console-coach-walk.js`).
Sit to stand waits until you sit still, counts in to Go, and starts again if you rise early; a stand counts only when you are fully up, and one more than halfway up when time runs out counts too (`src/jarvis/api/static/console-coach-sitstand.js`).
Meal pace counts a bite when your hand reaches your lips and goes away again, so a hand resting at your chin or reaching across the table isn't one (`src/jarvis/api/static/console-coach-meal.js`).
While anyone else is in view the meal count pauses and says so, and a bite while paused is never counted (`src/jarvis/api/static/console-coach-meal.js`).
Each kept tally must fit its coach's model in `src/jarvis/coach/usecases.py` (`parse_tally`).
`evals/r8_1/care.py` replays made-up sessions through the real modules, and its negative controls must make it fail.

## What it costs
Nothing: the coaches run on the phone with fixed rules and no AI call (`src/jarvis/api/static/console-coach-walk.js`). Each session keeps one small tally of yours (`src/jarvis/coach/usecases.py`).

## When it fails
Without the consent tap, every body stays frozen and nothing is kept; if you aren't alone in view shortly after it, no body is taken as you (`src/jarvis/api/static/console-coach-partner.js`). Without a course length the walk counts nothing (`src/jarvis/api/static/console-coach-walk.js`). If the fifth stand doesn't come in time, the screen says so. At the table, anyone else in view pauses the count until you angle the phone at yourself. The phone may stand upright: the coaches take their points in the frame's height units, so an angle reads the same as in a square frame (`src/jarvis/api/static/console-coach-geom.js`). A pose model file whose bytes differ from its pin is never loaded, and then none of them starts.
