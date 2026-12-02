---
page: pg_card_c88
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "deploy/home/bridge-requirements.txt": "65711d922348383f"
  "deploy/home/models/MODELS.txt": "bd28ec68f04db05e"
  "evals/r8/home.py": "e8cbb3a6e93d73ff"
  "src/jarvis/coach/home/__init__.py": "3d03e65eca314916"
  "src/jarvis/coach/home/engines.py": "1f9188e136e88705"
  "src/jarvis/coach/home/identify.py": "ba145afe1f5ed7db"
  "src/jarvis/coach/home/runtime.py": "fc8c5d4c03368d47"
  "src/jarvis/coach/live.py": "9d2b183c305776e6"
  "src/jarvis/home/ports.py": "7b0c481bdadaa43f"
  "src/jarvis/homebridge/config.py": "d3012b66aee60046"
  "src/jarvis/homebridge/homevision.py": "047e850cadf10c8c"
  "src/jarvis/homebridge/r8_stub.py": "795d7293410a3c0c"
  "tests/test_r8_j_homevision.py": "8cc93f536009a1b0"
---
## In plain words
This part lets the home camera at your desk coach you while its pictures stay on your home laptop. A plugin in the home bridge reads the camera's smaller video stream, looks at one frame at a time and throws each frame away at once (`src/jarvis/homebridge/homevision.py`). It runs the home coaches, posture, your day, seated movement and the blood-pressure checklist, on one person at a time (`src/jarvis/coach/home/runtime.py`). Only short views and tallies, words and numbers, go up to JARVIS, never a frame, a face or a body's points (`src/jarvis/coach/home/runtime.py`). Who a person is comes only from faces you enrolled with their consent; anyone else is a guest (`src/jarvis/coach/home/identify.py`). The pose models are pinned, the same files as the browser's, and the laptop loads one only when its bytes match its pin (`src/jarvis/coach/home/engines.py`).

## Example (made up)
Your camera is set for the desk and posture is on. At 10:00 the laptop reads about one frame a second, knows your face, the one you picked as yours in the Desk pane, and calls you "me". At 10:20 your brother pulls up a chair; his face isn't enrolled, so his body is a guest of that session. You go out for 25 minutes; the laptop remembers you, so your upright is kept and the minutes count as away. Every 15 minutes a tally of counts and times goes up, and the Desk pane shows your newest view.

## How it works
`HomeVisionPlugin` runs only when the bridge's settings give a camera id and an address that is an rtsp address on your home network; the address and the camera's login stay in the bridge's settings on the laptop and are never logged (`src/jarvis/homebridge/homevision.py`). `OpenCvSource` reads the stream, and between looks every frame is grabbed and dropped undecoded, so a look always gets the newest picture (`src/jarvis/coach/home/engines.py`). `MediaPipePose` follows up to {{fact:src/jarvis/coach/home/engines.py:BODIES_MAX}} bodies with the same pinned files as the browser, and loads the full model only while the laptop keeps {{fact:src/jarvis/coach/home/engines.py:FULL_FPS}} frames a second with it (`src/jarvis/coach/home/engines.py`). `HomeRuntime` gives each body a track, asks who it is, and hands it to each switched-on home coach, one body at a time (`src/jarvis/coach/home/runtime.py`). Your own enrolled face is "me"; until you pick it, a body that came into view alone is "me" (`CoachState`). `LaptopFaces` crops the head in memory and compares it only with the named groups of people enrolled with consent, read only; the crop lives inside one call (`src/jarvis/coach/home/identify.py`). A view or tally leaves only after three checks: fixed widget kinds, the coach's own tally shape, and no point, box or copy of a coordinate (`needles`). A view goes up at most every {{fact:src/jarvis/coach/home/runtime.py:VIEW_EVERY_S}} seconds, and an all-day coach's tally every {{fact:src/jarvis/coach/home/runtime.py:TALLY_EVERY_S}} seconds (`src/jarvis/coach/home/runtime.py`). A known body keeps its state for up to {{fact:src/jarvis/coach/home/runtime.py:AWAY_KEEP_S}} seconds out of view (`HomeRuntime`). In the cloud, `HomeLive` holds each body's newest view in memory for {{fact:src/jarvis/coach/live.py:LIVE_TTL_S}} seconds, never stored, and keeps a tally only when its coach is switched on for that camera and "cameras off" isn't set (`src/jarvis/coach/live.py`). The coach part of the state tells the laptop which coaches run, whom to follow, which face is yours and "cameras off", and never carries the alarm (`CoachState`). A report the laptop sent with your face's id before it knew is kept as yours too (`src/jarvis/coach/live.py`). "Cameras off" closes the stream and the models at once, and the plugin never touches Frigate, reading its own copy of the stream (`src/jarvis/coach/home/runtime.py`). Since R9.1 a second loop reads the kitchen camera (`src/jarvis/homebridge/homevision.py`).

## What it costs
Nothing: it runs on your home laptop with free software, MediaPipe and OpenCV, and makes no AI call (`deploy/home/bridge-requirements.txt`). Its reports travel over the bridge's existing signed link (`src/jarvis/home/ports.py`).

## When it fails
Not set up, or set up wrong: no coach runs, the heartbeat says so, and the bridge keeps running (`settings_problem`). Until the kit's setup has fetched the pose files, or with a file that isn't the one its pin names, no pose model loads and the coaches don't run (`deploy/home/models/MODELS.txt`, `MediaPipePose`). Since R9.1 the laptop's object model is the browser's pinned one, run by the kit; without it, on an older kit, the coaches get poses only and your day has no phone or eating minutes (`src/jarvis/homebridge/homevision.py`). A stream that gives nothing for a while counts as down (`SourceDown`). A report that fails a check is counted and dropped (`HomeRuntime`). With the cloud's store down the event is handed back and the bridge sends it again (`HomeLive`). The laptop off: no home coach runs.
