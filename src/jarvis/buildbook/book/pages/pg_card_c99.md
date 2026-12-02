---
page: pg_card_c99
written_by: Workshop · Mark XXVII
written_on: 2026-12-01
sources:
  "src/jarvis/api/console_r9_assets.py": "b474befdd16dbe3c"
  "src/jarvis/api/static/console-camera-panel.js": "ca00df1682bdb8f4"
  "src/jarvis/api/static/console-camera.css": "61a6fa2762e9256d"
  "src/jarvis/api/static/console-coach-kitchen-meal.js": "fbfcacd208032e5b"
  "src/jarvis/api/static/console-coach-kitchen-measure.js": "389d07709746f7c8"
  "src/jarvis/api/static/console-coach-kitchen.js": "3591f2763e569138"
  "src/jarvis/api/static/console-helpers-kitchen.js": "5631426a0e6cc48d"
  "src/jarvis/api/static/console-kitchen.css": "1c02933d8ee00710"
  "src/jarvis/api/static/console-r7-links.js": "55c23635e6606f3d"
  "src/jarvis/api/static/console-r7-send.js": "d03443958b331426"
  "src/jarvis/api/static/console-voice-safety.js": "ec13f12bb4808333"
  "tests/browser/test_r9_i1_smoke.py": "f104915d91867177"
  "tests/browser/test_r9_kitchen_pane.py": "ffc398928a93db88"
  "tests/test_r9_e_pane.py": "60d43046db11f1af"
---
## In plain words
Camera, Kitchen is where your phone becomes a kitchen helper: eleven coaches for meals, labels, your pantry, your shopping and kitchen measures, each with its own Start (`src/jarvis/api/static/console-coach-kitchen.js`). A coach fills the phone's screen; the camera starts only from your tap, one photo is taken and looked at on the phone, then dropped. You see what it found and press Confirm, Correct or Retake: nothing is kept before Confirm, and a photo it can't read keeps nothing (`src/jarvis/api/static/console-coach-kitchen-meal.js`). Helpers, Kitchen shows today's meals, your plate beside the guide and what is running low (`src/jarvis/api/static/console-helpers-kitchen.js`). A coach's safety line is spoken even with Voice off (`src/jarvis/api/static/console-voice-safety.js`).

## Example (made up)
At 19:45 Nisha opens Camera, Kitchen on her phone and taps Start on Log a meal. The camera comes on; she fits her plate inside the corners and takes the photo, and the camera stops. The card offers Dosa first and Idli second; she keeps Dosa, picks Large and taps Confirm. Next she holds up a jar and hears "The label says: Garam Masala." On Sunday a sweet puzzles it, so the button reads "Ask Claude about this dish, about ₹0.03"; she taps it, reads the amber card and taps Send once. In Helpers, Kitchen she sees 3 meals today, about 1,450 kcal, and "No targets".

## How it works
The pane joins the Camera panel as its Kitchen tab, the tabs laid in two rows, asks the server nothing until its tab is shown, and lists the coaches in three groups (`src/jarvis/api/static/console-coach-kitchen.js`, `src/jarvis/api/static/console-camera-panel.js`, `src/jarvis/api/static/console-camera.css`). Since R9.1 it opens on the kitchen camera's section, these photo coaches a tap away, and its amber chips show amber (`src/jarvis/api/static/console-coach-kitchen.js`). The Kitchen deep link opens the pane, never the camera, and "Jarvis, log my meal" opens it with Log a meal's Start in focus (`src/jarvis/api/static/console-r7-links.js`). Take the photo copies one frame into the pane's own canvas and stops the camera; the photo is looked at through the vision engine's one-photo driver, held in memory until Confirm, Retake or Back, then emptied (`src/jarvis/api/static/console-coach-kitchen.js`). The first part draws Log a meal, Plate check, Scan a label, the fridge photo, the basket and the jar, and keeps a meal, a product or your ticks only in its Confirm, Save or Add step (`src/jarvis/api/static/console-coach-kitchen-meal.js`). The second part draws the fill level, ripeness, trim yield, browning and the door seal; a fill reading offers the drink since your last one as glasses for your water count, added on your tick, with Undo (`src/jarvis/api/static/console-coach-kitchen-measure.js`). The paid check reads its price first and shows it on the button and on an amber confirm card; only Send once sends the photo, redrawn as a JPEG, through the picture door that counts every picture sent (`src/jarvis/api/static/console-r7-send.js`). Helpers, Kitchen adds Meals today, Plate balance and the pantry's markers, and leaves a section out when its route is off (`src/jarvis/api/static/console-helpers-kitchen.js`). Words from a packet, a jar or the server are shown as plain text, never run (`src/jarvis/api/static/console-coach-kitchen.js`). The pane and the Workout pane speak only through one helper: a line in its safety list is said even with Voice off, any other only with Voice on (`src/jarvis/api/static/console-voice-safety.js`). The stylesheet holds only places, in the console's own classes and colours (`src/jarvis/api/static/console-kitchen.css`), and the console serves each new file from its allow-list (`src/jarvis/api/console_r9_assets.py`).

## What it costs
Nothing: the pane, its coaches and the browser's own voice run on your phone (`src/jarvis/api/static/console-coach-kitchen.js`). Only Ask Claude about this dish costs, a few paise a tap, shown on its button and its confirm card before anything is sent (`src/jarvis/api/static/console-coach-kitchen.js`).

## When it fails
A blocked camera says how to allow it, or to choose a photo instead, and a coach whose tool can't load on this device says so (`src/jarvis/api/static/console-coach-kitchen.js`). A photo a coach can't read shows its words, numbered fixes and "Nothing was kept from this photo." (`src/jarvis/api/static/console-coach-kitchen.js`). With No-AI on, your limit reached or no brain that sees pictures, the paid check shows the server's words and offers nothing; a refused or old card fetches a fresh one (`src/jarvis/api/static/console-coach-kitchen.js`). With the kitchen's routes off, Helpers, Kitchen reads as before (`src/jarvis/api/static/console-helpers-kitchen.js`). Earlier readings and your usual figures aren't shown, as no history is read (`src/jarvis/api/static/console-coach-kitchen-measure.js`).
