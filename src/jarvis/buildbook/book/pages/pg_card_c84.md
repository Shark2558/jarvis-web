---
page: pg_card_c84
written_by: Workshop · Mark XXVII
written_on: 2026-12-01
sources:
  ".github/workflows/vision-models.yml": "95fbbc8eb8b7b379"
  "evals/r8/engine.py": "4d1ee9d30b983681"
  "scripts/vision_assets.py": "e8420e012b066755"
  "src/jarvis/api/static/console-vision-check.js": "65dcccea6f5e593b"
  "src/jarvis/api/static/console-vision-r8.js": "66d8f3495c14112e"
  "src/jarvis/api/static/console-vision.js": "32fc798d5529118e"
  "src/jarvis/api/static/vendor/vision/r8-1/MANIFEST.json": "1afccf0959b0d8ed"
  "src/jarvis/api/vision.py": "2ba23f44bee2d67d"
  "src/jarvis/vision/assets.py": "6e5e2226c55b0fb9"
  "src/jarvis/vision/results.py": "b93a7ec6fd48ae4d"
  "tests/test_r8_a_assets.py": "17e15144251134e9"
  "tests/test_r8_a_engine.py": "8f1dca597a6c53c4"
  "tests/test_r8_console_seams.py": "a653760799daf4fc"
  "tests/test_r8_i1_engine.py": "95c44b9ed41c5d1e"
---
## In plain words
This is the second version of JARVIS's eyes on your own devices, the engine every camera coach uses. It now follows up to {{fact:src/jarvis/vision/results.py:BODIES_MAX}} people in view at once, sees hands, and reads the numbers on a blood-pressure monitor's screen (`src/jarvis/vision/results.py`). The looking still happens in your browser, and a coach is handed only plain results, numbers and short labels, never a picture (`src/jarvis/api/static/console-vision.js`). The model files it needs are free downloads, pinned by GitHub's machines from two downloads that agreed, so the people and hands tasks are installed; the engine uses a file only while its bytes match that pin (`src/jarvis/api/static/vendor/vision/r8-1/MANIFEST.json`).

## Example (made up)
You open Camera, Cameras on your laptop and tap Run the setup test. For 20 seconds the engine looks for a body through the webcam and then says: 11 frames a second, 38 ms a look, 42 % of one core. That is under 15 frames a second, so the laptop keeps the lighter pose model. Later your sister sits beside you during a breathing session: the engine gives her body its own number, so her breaths are counted apart from yours, and neither of you is named on the laptop.

## How it works
The live driver runs only during a look you started with a tap: it takes frames from the camera's one door and hands each result, one body at a time, only to the coaches that look named (`src/jarvis/api/static/console-vision.js`). It picks the bodies by the tracking target, everyone, only you or one person, and on a device no face is matched, so a body counts as "me" only while it is alone in view (`src/jarvis/api/static/console-vision.js`). A coach gets frozen plain data and draws its view from fixed widgets; it can't start the camera, run a task or touch the page (`src/jarvis/api/static/console-vision.js`). Pose gives each body a track number that follows its torso from frame to frame, and hands gives each hand its side and {{fact:src/jarvis/vision/results.py:HAND_POINTS}} points (`src/jarvis/api/static/console-vision-r8.js`). Digits reads up to {{fact:src/jarvis/vision/results.py:DIGIT_LINES_MAX}} lines from one frame with plain segment arithmetic and no model, and a line read with any doubt scores too low to be proposed (`src/jarvis/api/static/console-vision-r8.js`). Before its first use, digits reads a known display through this device's own canvas, so a browser that changes pixels is found, never trusted (`src/jarvis/api/static/console-vision-r8.js`). Every result carries the frame's shape, so angles stay true on an upright phone (`src/jarvis/vision/results.py:Result`). While the object model's licence is unread, R13's smaller one answers the objects task (`src/jarvis/api/static/console-vision.js`). The setup test measures frames a second, one look's time and the share of one core, and keeps the full pose model only where pose keeps its full rate (`src/jarvis/api/static/console-vision-check.js`). CI's workflow fetches each model twice, fails if the two differ, and pinned the agreeing files with their size and SHA-256 (`.github/workflows/vision-models.yml`). The browser's own list holds the same SHA-256 sums as the manifests (`src/jarvis/api/static/console-vision-r8.js`). A file is served only when its bytes match its manifest, and the browser checks them again before use (`src/jarvis/vision/assets.py`). `GET /v1/vision` says which tasks are installed and which pose model this device may use (`pose_model`). Since R9 a one-photo driver runs each named task once on a photo you took and tells only the kitchen coaches it names; a new task, measure, gives numbers only (`src/jarvis/api/static/console-vision.js`, `src/jarvis/vision/results.py:MeasureData`).

## What it costs
Nothing: every task runs in your own browser, with no cloud vision service and no AI call (`src/jarvis/api/static/console-vision.js`). The model files are free downloads under Apache's open-source licence (`src/jarvis/api/static/vendor/vision/r8-1/MANIFEST.json`). The workflow that fetches them runs on GitHub's own machines; whether that stays inside GitHub's free minutes is Unverified.

## When it fails
A model file whose bytes differ from its pin, or that has no pin, is never served or loaded (`src/jarvis/api/static/console-vision-r8.js`). Its task then says "not installed" and the coaches that need it can't start, while the other tasks still work (`installed`). A result outside its task's shape is dropped, never repaired (`parse_result`). A device that can't keep pose at its full rate with the full model stays on the lighter one (`src/jarvis/api/static/console-vision-check.js`). When the camera stops, a live look ends with "The camera was stopped." (`src/jarvis/api/static/console-vision.js`).
