---
page: pg_screen_camera
written_by: Workshop · Mark XXVII
written_on: 2026-12-01
sources:
  "src/jarvis/api/camera_spots.py": "ffa4ad3b50de504e"
  "src/jarvis/api/static/console-camera-panel.js": "2a9faa12c8264a2e"
  "src/jarvis/api/static/console-camera-setup.js": "1109f69e892eb543"
  "src/jarvis/api/static/console-camera.js": "246204617846e6f1"
  "src/jarvis/api/static/console.html": "6bf7eb0ad6bc821c"
---
## In plain words
Camera lets JARVIS look through this device's camera, or at a photo you choose, and tell you what it sees: it reads text, reads a QR code or barcode, or checks the light and sharpness. The looking happens on the device itself; a picture leaves it only when you press a button that says so. Results you want to keep are saved as words and numbers, never the picture. Since R8 the panel is also where you set up all your cameras, give each a spot and a room, switch any of them off, and check a home camera works with no cloud service before you rely on it (`src/jarvis/api/static/console-camera-setup.js`). The desk coaches have their own Desk pane here, the workout coaches for a phone on a tripod their Workout pane, since R9 the kitchen coaches a Kitchen tab and since R10 Care one. The home burglar alarm is separate and lives in the Home panel (`src/jarvis/api/static/console-camera-panel.js`).

## Example (made up)
At the chemist you open Camera, choose "Read text" and press Start the camera. JARVIS reads "Batch B2391, Exp 08/2027" and you press Keep. That evening, in Cameras, you add the laptop's webcam as "Desk webcam" at the spot Desk in the room Study, and run its 20-second setup test: 14 frames a second. You mark the bedroom "Never use cameras here". On Saturday you say "Jarvis, cameras off" while the alarm is armed; every camera stops looking, and JARVIS reminds you the alarm is still on.

## How it works
The panel's tabs are Look, Results, Cameras, Wardrobe, Desk, Workout, since R9 Kitchen and since R10 Care, four and four, and only one picture pane runs at a time (`src/jarvis/api/static/console-camera-panel.js`). In Look you pick what to look for, then press Choose a photo or Start the camera, and JARVIS looks on this device; Keep saves only the result, and Results lists what you kept, each with Delete (`src/jarvis/api/static/console-camera-panel.js`). A picture leaves the device only through a button that says so: Ask the AI, Add to my vault or Attach (`src/jarvis/api/static/console-camera-panel.js`). Only `src/jarvis/api/static/console-camera.js` asks the browser for a camera, only inside a tap, and while it is on a "Camera on" chip with Stop stays on screen. In Cameras each camera has its spot, room, health and a switch; Add this camera, Forget and Run the setup test sit beside it, and each room has a switch and a Never box; since R9.1 the home kit's kitchen camera is offered there for the Kitchen spot, its coaches waiting for your Allow the kitchen coaches (`src/jarvis/api/static/console-camera-setup.js`). Every change goes to `PUT /v1/camera/spots` with the version it was read at, so a change made meanwhile on another device wins and is shown (`camera_spots_put`). All cameras off, like "Jarvis, cameras off", goes to `POST /v1/camera/off`, whose answer says whether the alarm is still armed and never disarms it; since R10 it also ends every running kitchen session (`camera_off`). Check a camera lists what a camera needs, then asks `POST /v1/camera/check` to run the home laptop's check on an address on your own network, a second time after you block its internet (`camera_check`). Only a tap switches a camera back on; no voice does (`src/jarvis/api/static/console-camera-setup.js`).

## What it costs
Looking, the setup test and the camera check cost nothing: they run on your own device and home laptop (`src/jarvis/api/static/console-camera-setup.js`). "Ask the AI about this photo" is a paid reply, and its button shows the rough price in rupees before you press it (`src/jarvis/api/static/console-camera-panel.js`).

## When it fails
If the browser blocks the camera, the panel says "The camera wasn't allowed" and how to allow it. With no camera at all, it says "No camera was found on this device." Without the server's token key, camera setup is off, nothing is kept, and the pane says it isn't switched on on this server yet (`_do`). A change another device made first is shown as it is now (`camera_spots_put`). A list read before your own change was saved, but arriving after it, is dropped, so the pane never goes back to an older list and your next tap still counts (`src/jarvis/api/static/console-camera-setup.js`). With the home laptop not linked or not answering, the camera check says so in plain words (`camera_check`). An answer from the laptop holding anything more than which checks passed is refused (`CheckView`).
