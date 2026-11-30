---
page: pg_card_c86
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "deploy/home/bridge.env.example": "98a3d831c0edc8fc"
  "evals/r8/desk.py": "68de99d5a59e127c"
  "src/jarvis/api/coach_day.py": "33854fe0b4f1094e"
  "src/jarvis/api/static/console-coach-desk.js": "dd3ade755f4a2858"
  "src/jarvis/api/static/console-coach.css": "a9aae4eb24e2cab1"
  "src/jarvis/coach/brief.py": "c3336362ef72420e"
  "src/jarvis/coach/day.py": "c4dcbf968fa06436"
  "src/jarvis/coach/home/activity.py": "d967b398a9425c9f"
  "src/jarvis/coach/home/posture.py": "ad2b212edb141370"
  "src/jarvis/coach/screentime.py": "cdeedb416c018e26"
  "src/jarvis/helpers/nudges/posture.py": "3507e8a14e5e4df6"
  "src/jarvis/homebridge/activitywatch.py": "6cd61a3184c89ecf"
  "src/jarvis/vitals/own.py": "332e4fc25a6b0532"
  "tests/browser/test_r8_desk_pane.py": "25c040b7e5f7b2c5"
  "tests/test_r8_c_activitywatch.py": "6cf950a0405c6797"
  "tests/test_r8_c_day.py": "b117fdc737d31f19"
  "tests/test_r8_c_posture.py": "3dca034851faeb70"
---
## In plain words
These are three quiet helpers for long days at your desk, shown in Camera, Desk (`src/jarvis/api/static/console-coach-desk.js`). Posture learns how you sit upright and notices when you lean towards the screen for a whole minute; if you switch its nudge on, one short line asks you to sit back (`src/jarvis/helpers/nudges/posture.py`). Your day is a strip of your hours: at the desk, away, on the phone or eating, with your longest sitting stretch (`src/jarvis/coach/day.py`). Screen time comes from ActivityWatch, a free program you install on your laptop, as minutes per program; window titles never leave the laptop (`src/jarvis/homebridge/activitywatch.py`). The pictures are looked at only on the home laptop, and only kinds, times and counts are kept. Today the pose model isn't pinned yet, so posture and your day can't look until it is (`src/jarvis/coach/home/posture.py`).

## Example (made up)
On Monday you sit down at 9:30 and the first 10 seconds teach the coach your upright. At 11:05 you lean in for a whole minute; your nudge is on, so one line asks you to sit back. You step out for 40 minutes at lunch and the strip shows them as away. At 3:00 you get up for two minutes for water, which doesn't break your sitting stretch. On Tuesday the brief says: "Yesterday at your desk: 6 h 10 min; longest sitting stretch 2 h 05 min; screen time 5 h 30 min."

## How it works
`PostureCoach` runs on the home laptop, one body at a time, about once a second and twice while a slouch is suspected (`src/jarvis/coach/home/posture.py`). Its first {{fact:src/jarvis/coach/home/posture.py:CALIB_S}} seconds set your upright, capped so a slouch can't become it; a slouch is the torso leaning or the head pushed forward past that, and it ends only after some good posture (`PostureCoach`). Held {{fact:src/jarvis/coach/home/posture.py:HOLD_S}} seconds it is one slouch span and asks for one nudge, at most {{fact:src/jarvis/coach/home/posture.py:PER_HOUR}} an hour; a frame where your shoulder, ear and hip aren't clear is not judged (`src/jarvis/coach/home/posture.py`). The nudge is off until you switch it on in Helpers, Nudges; then it sends one fixed sentence once a span, inside its window, days and its own caps, and only about you: on the home camera that is your own enrolled face once you pick it in Your face, and the person alone in view until you do (`src/jarvis/api/r8_wiring.py`). A guest's or an enrolled person's slouch nudges nobody, and no count, angle or time goes into a message or a log line (`src/jarvis/helpers/nudges/posture.py`). `ActivityCoach` labels each minute desk, phone, eating or away from your pose and what is within your reach, and keeps only each segment's kind, start and end (`src/jarvis/coach/home/activity.py`). `strip` joins a day's segments, marks the stretches nobody covered as off, and finds the longest sitting stretch, broken only by {{fact:src/jarvis/coach/day.py:BREAK_S}} seconds or more away (`src/jarvis/coach/day.py`). `GET /v1/coach/day` gives the strip with its totals and screen time (`coach_day`). The bridge's screen-time plugin reads ActivityWatch on the laptop, counts each program's minutes while you were at the keyboard and drops every window title as it reads it (`ActivityWatchPlugin`). `BridgeScreenTime` asks the laptop for a single day and keeps the answer {{fact:src/jarvis/coach/screentime.py:CACHE_S}} seconds, so the strip and Vitals ask once (`src/jarvis/coach/screentime.py`). `CoachDayBrief` adds one line about yesterday to the brief's Helpers section: desk time, the longest stretch and screen time, never posture, a program's name or a time of day (`src/jarvis/coach/brief.py`). The Desk pane shows posture's newest view while it is open, and the strip and its tiles (`src/jarvis/api/static/console-coach-desk.js`).

## What it costs
Nothing: posture and the day strip run on your home laptop with no AI call, and ActivityWatch is free software you install yourself (`src/jarvis/homebridge/activitywatch.py`). The kept tallies are small sealed records of kinds and times only, read back with no AI (`src/jarvis/coach/day.py`).

## When it fails
With no home camera set for the desk, the pane says the coach starts once the camera is checked and set (`src/jarvis/api/static/console-coach-desk.js`). Nobody in view: "Not in view of the home camera right now." The laptop's object model isn't installed, so your day has no phone or eating minutes yet (`src/jarvis/coach/home/activity.py`). The laptop asleep or off: those hours show as off (`strip`). No ActivityWatch: Vitals says screen time is off until it is installed; the laptop not answering shows amber (`src/jarvis/vitals/own.py`). Under {{fact:src/jarvis/coach/brief.py:MIN_DESK_S}} seconds at the desk, the brief gets no line (`CoachDayBrief`).
