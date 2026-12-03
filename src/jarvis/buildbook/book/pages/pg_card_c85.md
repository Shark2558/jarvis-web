---
page: pg_card_c85
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "evals/r8/cameras.py": "89d86ddd03bd79c5"
  "src/jarvis/api/camera_spots.py": "ffa4ad3b50de504e"
  "src/jarvis/api/static/console-camera-setup.css": "a183498223c4ac9c"
  "src/jarvis/api/static/console-camera-setup.js": "1109f69e892eb543"
  "src/jarvis/camera/health.py": "2035c9f7e47e44f3"
  "src/jarvis/camera/spots.py": "3fdf22d3c5c4488d"
  "src/jarvis/home/ports.py": "7b0c481bdadaa43f"
  "src/jarvis/homebridge/camcheck.py": "8c35b69b066b91ff"
  "src/jarvis/vitals/own.py": "332e4fc25a6b0532"
  "tests/browser/test_r8_camera_setup.py": "70bbbf977eeb9cd0"
  "tests/test_r8_b_camcheck.py": "e8a703b7d1265002"
  "tests/test_r8_b_health.py": "948477c04a1d7972"
  "tests/test_r8_b_spots.py": "1a0c23488c2aa559"
---
## In plain words
This part is where you tell JARVIS about your cameras and keep them in check. In Camera, Cameras you name each camera, give it a spot such as the desk and a room, and switch it off or allow it; a room can be switched off, or marked never to be watched (`src/jarvis/api/static/console-camera-setup.js`). "All cameras off", the same as saying "Jarvis, cameras off", stops every camera's looking on every device and on the home laptop, and it never disarms the burglar alarm (`src/jarvis/camera/spots.py`). Before you rely on a home camera, the home laptop checks that it works on your own Wi-Fi with its internet blocked, so no camera company's cloud is needed (`src/jarvis/homebridge/camcheck.py`). Only names, switches and a few health numbers are kept, sealed; never a picture (`src/jarvis/camera/health.py`).

## Example (made up)
Your new home camera arrives. Its own app shows its address on your Wi-Fi, which you type into Check a camera. The laptop finds it, sees a main and a smaller stream, both in H.264, and says "Works on your Wi-Fi". You block its internet in the router, restart it, tick the box and check again; two minutes and five rounds later it says "Works". You press Add as a home camera, set for the Desk. A week later you mark the bedroom "Never use cameras here", and no coach can be chosen there.

## How it works
`SpotsStore` keeps your cameras, rooms and switches in one sealed document, at most {{fact:src/jarvis/camera/spots.py:CAMERAS_MAX}} cameras and {{fact:src/jarvis/camera/spots.py:ROOMS_MAX}} rooms (`src/jarvis/camera/spots.py`). `why_off` is the one rule every device and the home laptop apply: every camera off, that camera off, its room off or marked never, or a camera that isn't yours (`looking_allowed`). Since R9.1 a camera new to the Kitchen spot is saved with its coaches off until you tap Allow the kitchen coaches (`kitchen_waits`). Every change goes to `PUT /v1/camera/spots` whole, with the version it was read at; a change made meanwhile on another device wins and is shown instead (`camera_spots_put`). A looking device reads the switches when it starts and every {{fact:src/jarvis/camera/spots.py:RECHECK_S}} seconds, and the home laptop hears them only as the coaches' part of the state, which never carries the alarm (`home_uses`). `POST /v1/camera/off` sets every camera off and answers whether the alarm is still armed, reading it without changing it (`camera_off`). A looking device posts its frames a second and look time every few minutes, only for your own registered device cameras; a home camera's line comes from the bridge's heartbeat (`HealthStore`). `camera_item` gives Vitals one line per camera: ok, amber when a switched-on camera hasn't been seen for a day, or switched off; the line never sends an alert (`src/jarvis/vitals/own.py`). `POST /v1/camera/check` takes only an address in your home network's private ranges and asks the laptop to check it (`camera_check`). Each owner's changes here are limited to {{fact:src/jarvis/api/camera_spots.py:CHANGES_PER_MINUTE}} a minute and checks to {{fact:src/jarvis/api/camera_spots.py:CHECKS_PER_MINUTE}}, past which the answer is status 429 with a wait (`write_limit`). The laptop talks to that address alone: ONVIF must answer, give a main and a smaller stream, and RTSP must play both in the video format the laptop reads (`src/jarvis/homebridge/camcheck.py`). The second stage, after you block its internet, passes only when every piece answers in all {{fact:src/jarvis/homebridge/camcheck.py:ROUNDS}} rounds, {{fact:src/jarvis/homebridge/camcheck.py:GAP_S}} seconds apart, and the first stage passed in the last day (`CamCheck`); since R9.1 the laptop keeps each address that passed, and the kitchen camera is read only then (`PassBook`). The camera's login stays on the laptop, and `CheckView` lets through only which pieces answered and the missing one in plain words, never a stream address, a password or the camera's make. Privacy's row, Camera setup and health, exports or deletes all of it and never touches the alarm (`camera_setup_privacy`).

## What it costs
Nothing: the switches and health are a few small sealed writes, and the check runs on your home laptop and talks only to the camera on your own network (`src/jarvis/homebridge/camcheck.py`). No outside service is used (`src/jarvis/api/camera_spots.py`).

## When it fails
A change read at an old version is refused and the other device's change is shown (`StaleSpots`). Without the server's token key the routes answer that camera setup is off, and nothing is ever kept in clear (`build_camera_setup`). A stored setup that can't be opened is never overwritten (`src/jarvis/camera/spots.py`). A device's own clock is trusted only within {{fact:src/jarvis/camera/health.py:SKEW_S}} seconds (`HealthStore`). With the laptop off or not linked, the check says so (`camera_check`). A camera that drops a piece in any round of the second stage fails, with the piece named (`CamCheck`). The laptop can't see your router, so blocking the internet and restarting the camera are your steps (`src/jarvis/homebridge/camcheck.py`). The laptop's own page has no login form, so the check uses the login in the home or kitchen camera's address (`LoginBook`); since R10 a camera wanting its login is told to run its set-up step.
