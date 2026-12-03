---
page: pg_card_c103
written_by: Workshop · Mark XXVIII
written_on: 2026-12-02
sources:
  "src/jarvis/api/camera_spots.py": "ffa4ad3b50de504e"
  "src/jarvis/api/console_r91_assets.py": "89c2fc1ec8bb64b2"
  "src/jarvis/api/kitchen_camera.py": "7345b122bbefb888"
  "src/jarvis/api/static/console-coach-kitchen-camera.js": "64f579b7a6bd9396"
  "src/jarvis/api/static/console-coach-kitchen.js": "3591f2763e569138"
  "src/jarvis/api/static/console-helpers-kitchen.js": "5631426a0e6cc48d"
  "src/jarvis/api/static/console-kitchen-camera.css": "808e64200de95883"
  "src/jarvis/api/static/console-voice-commands.js": "4c8375c421ddf9b2"
  "src/jarvis/api/static/console-voice-safety.js": "ec13f12bb4808333"
  "src/jarvis/helpers/kitchen/service.py": "f5a5cda986e600fe"
  "src/jarvis/homebridge/kitchen_page.py": "abae33c7a0241fc3"
  "src/jarvis/homebridge/local_page.py": "2ec4a20c6fb9d29c"
  "src/jarvis/homebridge/static/fonts/OFL-orbitron.txt": "075b0137b7a19be5"
  "src/jarvis/homebridge/static/fonts/OFL-rajdhani.txt": "078e327eb0052521"
  "src/jarvis/homebridge/static/fonts/OFL-share-tech-mono.txt": "9909bc951ab73dcf"
  "src/jarvis/homebridge/static/kitchen.css": "f5f8368dbb0fdd19"
  "src/jarvis/homebridge/static/kitchen.html": "5da76f439bd7440b"
  "src/jarvis/homebridge/static/kitchen.js": "abc3f34b221d3502"
  "src/jarvis/voice/commands.py": "1b9447e9f5e1a326"
  "tests/browser/test_r91_i1_smoke.py": "5efc226216105a4e"
  "tests/browser/test_r91_kitchen_camera.py": "621701694b4a6828"
  "tests/test_r91_console_seams.py": "451c7c16f8f94dfc"
  "tests/test_r91_e_part.py": "d831a442d4b1bfb6"
  "tests/test_r91_f_page.py": "0a640b8cbe6280e5"
  "tests/test_r91_kitchen.py": "3ee6df692bab7f9f"
---
## In plain words
This is where you use the kitchen camera: Camera, Kitchen, Kitchen camera, beside the photo coaches (`src/jarvis/api/static/console-coach-kitchen.js`). It shows the camera's state, the set-ups you marked, the kitchen coaches with their own Check, Start or Stop, and what each found, named from your own list or recipe; it never shows a picture, and while the kitchen camera looks the Camera panel's header says Kitchen camera on (`src/jarvis/api/static/console-coach-kitchen-camera.js`). A boil-over warning fills a red banner and is said aloud even with Voice off (`src/jarvis/api/static/console-voice-safety.js`). You mark your spots once on the home laptop's own page, on a picture shown only there (`src/jarvis/homebridge/kitchen_page.py`).

## Example (made up)
Meena keeps Camera, Kitchen open on her phone by the stove and starts Boil-over watch. Her Voice switch is off. At 8:12 the banner turns red and the phone says "Your pot may boil over. Check the stove." twice, 20 seconds apart, until she taps Dismiss. Earlier, at the laptop, she opened the kitchen page, signed in with her Faces code, took a still and dragged boxes round her tiffin's 4 compartments; the still was gone when she saved.

## How it works
The section takes no pixels: it reads `GET /v1/kitchen/camera` for the camera, your lists and sessions, and while it is open and a coach runs it polls the newest views every few seconds; a line from the laptop is shown only when it is one of the kitchen camera's fixed words (`src/jarvis/api/static/console-coach-kitchen-camera.js`). Since R10 the batter's row has a small target choice, doubled unless you pick another, sent with Start (`src/jarvis/api/static/console-coach-kitchen-camera.js`). The banner speaks the warning and the lost-pot line through the one safety helper, which says those lines even with Voice off and again while they last; when no boil-over view came for a while it says it can't see the pot and asks you to watch it yourself (`src/jarvis/api/static/console-voice-safety.js`). The routes are yours alone, with bodies of at most {{fact:src/jarvis/api/kitchen_camera.py:BODY_MAX}} bytes and {{fact:src/jarvis/api/kitchen_camera.py:WRITES_PER_MINUTE}} writes a minute; each reaches its builder's part through a port and answers in plain words (`KitchenCameraApp`). Helpers, Kitchen gains Tiffin lists and What the camera looks for, each step one event (`src/jarvis/api/static/console-helpers-kitchen.js`), from your saved recipes' ingredient names and steps (`src/jarvis/helpers/kitchen/service.py`). "Check the tiffin", "watch the pot" and "Jarvis, next" are local phrases that open the section first, with no AI (`src/jarvis/voice/commands.py`). The laptop's page sits beside the Faces page on port {{fact:src/jarvis/homebridge/local_page.py:PORT}}, on the laptop only, behind the Faces code and a token on every write (`src/jarvis/homebridge/local_page.py`). "Take a still" is refused while cameras are off, the camera isn't allowed or hasn't passed its no-cloud check; a still is held in memory for at most {{fact:src/jarvis/homebridge/kitchen_page.py:STILL_KEEP_S}} seconds and dropped on save, never written or sent, and each save turns your marks into reference numbers (`StillHolder`).

## What it costs
Nothing: the section and the laptop's page are plain files with no AI, and the poll runs only while the section is open and a coach runs (`src/jarvis/api/static/console-coach-kitchen-camera.js`).

## When it fails
With no kitchen camera on the server the pane shows the photo coaches (`src/jarvis/api/static/console-coach-kitchen.js`). A camera that is off, not allowed, offline or not passed says which, and Start is refused in its own words (`src/jarvis/api/kitchen_camera.py`). The section speaks only while it is open: if you leave it, the warning reaches you by the push alone (`src/jarvis/api/static/console-coach-kitchen-camera.js`). A still refused says why, and a clip too small in the picture is refused (`StillRefused`).
