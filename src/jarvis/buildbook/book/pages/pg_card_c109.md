---
page: pg_card_c109
written_by: Workshop · Mark XXVIII
written_on: 2026-12-03
sources:
  "src/jarvis/api/console.py": "5b958ca2aac91562"
  "src/jarvis/api/console_r10_assets.py": "ecdd54a6417cd41d"
  "src/jarvis/api/static/console-camera-panel.js": "2a9faa12c8264a2e"
  "src/jarvis/api/static/console-care.css": "cc158703aa7a36d0"
  "src/jarvis/api/static/console-coach-care-checks.js": "37b86838eb2e2402"
  "src/jarvis/api/static/console-coach-care-people.js": "b844d2e5a638359d"
  "src/jarvis/api/static/console-coach-care.js": "bb2780b55e81257a"
  "src/jarvis/api/static/console-r7-links.js": "5099439219ed4ee0"
  "src/jarvis/api/static/console-r7.js": "3c8649a18d6b1ff7"
  "src/jarvis/api/static/console-voice-safety.js": "ec13f12bb4808333"
  "src/jarvis/mobile/ports.py": "407913c8d8d7224a"
  "tests/browser/test_r10_care_pane.py": "d6906efeb5e57a43"
  "tests/browser/test_r10_i1_smoke.py": "5d11fa378acbacb6"
  "tests/test_r10_console_seams.py": "438d26171ae0b83d"
  "tests/test_r10_d_pane.py": "b0d70224acb2cf0d"
---
## In plain words
Care is the Camera panel's own tab for looking after yourself and the people at home (`src/jarvis/api/static/console-camera-panel.js`). You pick whose check it is, add a person with their yes, start a check, and see your readings and settings (`src/jarvis/api/static/console-coach-care.js`). Every screen says that pictures stay on the device, that only the numbers you confirm are kept, and that it is not medical advice, and the home screen alone names India's emergency number with its source (`src/jarvis/api/static/console-coach-care.js`). It uses only the console's own buttons, colours and fonts, Night and Day (`src/jarvis/api/static/console-care.css`).

## Example (made up)
On his phone Sanjay opens Camera and taps Care, the last of the eight tabs. "Me" is chosen. He taps Add a person, types "Nani", picks family and adult, and Nani ticks the statement herself. Back on the home screen he picks Nani and taps Start beside Fall hazards. The camera starts only now; he takes the photo from the doorway, and the screen shows it with Nani's face and a handbag blurred. After he saves, Readings lists the survey under today.

## How it works
The Camera panel's tabs are laid in rows of equal length, and Care is a picture pane that runs alone, opened by its tab or by a launch address that names Care, which opens the pane and never the camera (`src/jarvis/api/static/console-camera-panel.js`, `src/jarvis/api/static/console-r7-links.js`, `src/jarvis/mobile/ports.py`). `src/jarvis/api/static/console-r7.js` loads the pane, and its files are on the console's exact allow-list (`src/jarvis/api/console_r10_assets.py`). The home screen shows whose care as the console's own segmented control, the checks in their groups, each row naming whose check it is, Readings and Settings (`src/jarvis/api/static/console-coach-care.js`). Add a person, Edit, Remove with your passkey, Readings for the last month, where deleting a reading or a check asks first, and Settings live in `src/jarvis/api/static/console-coach-care-people.js`, and each check's screen in `src/jarvis/api/static/console-coach-care-checks.js`. A check starts the camera only from your tap, copies one frame into the pane's own canvas, stops the camera, and empties the photo on Confirm, Retake or Back (`src/jarvis/api/static/console-coach-care.js`). Before a photo is shown the pane runs the face and object tasks on it itself and draws a copy with every face and personal thing pixelated; if that can't run, the photo is not shown at all, and the boxes are never kept or sent (`src/jarvis/api/static/console-coach-care.js`). The bed's side photo is blurred the same way before you tap on it, and your taps measure the photo itself (`src/jarvis/api/static/console-coach-care-checks.js`). Every request goes only to Care's routes or to the Faces names it may link, and its body may hold numbers, fixed labels and your short words, never a picture, a point or a box (`src/jarvis/api/static/console-coach-care.js`). With your device's Speak replies set to Always, a result is read aloud through the one speak helper, and no Care line joins the lines it says with Voice off (`src/jarvis/api/static/console-coach-care.js`, `src/jarvis/api/static/console-voice-safety.js`). The bed incline listens to the phone's motion only while Zero or Measure runs (`src/jarvis/api/static/console-coach-care-checks.js`).

## What it costs
Nothing: the pane, its checks and the browser's own voice run on your phone, and only the numbers you confirm are sent (`src/jarvis/api/static/console-coach-care.js`).

## When it fails
If the browser blocks the camera, the pane says how to allow it, or you choose a photo instead (`src/jarvis/api/static/console-coach-care.js`). A check whose tool can't load on this device says so, and a blur that can't run shows no photo; on the bed's photo way it offers the phone on the bed instead (`src/jarvis/api/static/console-coach-care.js`, `src/jarvis/api/static/console-coach-care-checks.js`). Without the server's key the pane says Care can't keep anything here (`src/jarvis/api/static/console-coach-care.js`). A phone with no motion sensor offers the bed's photo way only (`src/jarvis/api/static/console-coach-care-checks.js`). The screens were smoke-run on made-up photos and scenes; your own phone is the live check (`tests/browser/test_r10_i1_smoke.py`).
