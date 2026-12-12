---
page: pg_card_c107
written_by: Workshop · Mark XXVIII
written_on: 2026-12-03
sources:
  "evals/r10/bed_incline.py": "64694867858fab35"
  "evals/r10/nebuliser.py": "c51e21746382e8a7"
  "evals/r10/sleep_setup.py": "41333ff0408f88f9"
  "src/jarvis/api/static/console-coach-incline.js": "d673de1052d16af3"
  "src/jarvis/api/static/console-coach-nebuliser.js": "b1726af20ea364ab"
  "src/jarvis/api/static/console-coach-sleepcam.js": "2fd473d0b561fba3"
  "src/jarvis/api/static/console-coach-tilt.js": "1221cdf28f20febc"
  "src/jarvis/coach/care/nebuliser.py": "e941a98f7ff2a962"
  "src/jarvis/coach/care/setups.py": "0a9d0737c6eab851"
  "src/jarvis/coach/usecases.py": "b69cffe4fb9e585b"
  "tests/test_r10_b_incline.py": "c033ac629032b7bf"
  "tests/test_r10_b_sleep.py": "532707d8c91a62cf"
  "tests/test_r10_c_nebuliser.py": "18b6e816ba78e803"
---
## In plain words
Set-up checks for someone at home who uses the equipment, each saying whose word comes first (`src/jarvis/coach/care/setups.py`). The sleep-study check looks at photos from where a sleep-study camera will stand and says whether the whole bed and the person on it are in view, lit by day, visible at night and steady, or what to fix (`src/jarvis/api/static/console-coach-sleepcam.js`). The bed incline measures the backrest's angle with your phone's tilt sensor, or from a side photo, and compares it only with the range the person's clinician set (`src/jarvis/api/static/console-coach-tilt.js`). The nebuliser check recognises the parts you show and has you tick the joins and the mask (`src/jarvis/api/static/console-coach-nebuliser.js`). They never give an angle or a dose of their own (`src/jarvis/coach/care/setups.py`, `src/jarvis/coach/care/nebuliser.py`).

## Example (made up)
Lakshmi's mother sleeps with the head of her bed raised, and her doctor wrote 30 to 45 degrees. Lakshmi types that range once in Settings. She lays her phone flat on the mattress and taps Zero, then flat along the backrest and taps Measure: "Backrest: about 38°. Inside the 30–45° your clinician set." Next week she checks the sleep-study camera's spot: the night photo is too dark to tell the bed from the room, so the card says to turn on a dim night light and retake it.

## How it works
The sleep-study check runs the objects, quality and measure tasks on a day photo, a second day photo taken a little later and a night photo, and the pane hands it the lying person's points from its own pose run, which are never kept (`src/jarvis/coach/usecases.py`, `src/jarvis/api/static/console-coach-sleepcam.js`). The bed must sit clear of every edge, the person's head, hips and ankles must be in the photo, the day photo must be bright and sharp enough, the bed at night must stand out from the room around it, and few cells may change between the day photos (`src/jarvis/api/static/console-coach-sleepcam.js`). Each failure is a fixed reason with its fix, and `sleep_refusal` never keeps a set-up as usable without its night photo (`src/jarvis/coach/care/setups.py`). For the bed, the pane reads the motion sensor only after your tap, and the pure rule turns a still reading of gravity flat on the mattress and another flat along the backrest into the angle between them, so the mattress's own tilt is taken out (`src/jarvis/api/static/console-coach-tilt.js`). The photo way takes your taps on the backrest and the bed, with the phone held upright (`src/jarvis/api/static/console-coach-incline.js`). `inside_of` says inside, below or above your clinician's range, and with none set the card says JARVIS never suggests one; `incline_refusal` turns down a verdict that no longer matches the range (`src/jarvis/coach/care/setups.py`). For the nebuliser, each part is set up once as colour numbers and later counts as seen only when its colours sit near its own signature and nearer than any other part's; otherwise you tick it, and your tick wins (`src/jarvis/api/static/console-coach-nebuliser.js`). While the live mask check is off, the check measures still photos only, so a part's photo needs nobody in it (`src/jarvis/coach/usecases.py`). `MaskGateService` keeps that gate shut because the live mask check missed its bar on made-up faces, so the mask is a checklist you tick and a live result is refused (`src/jarvis/coach/care/nebuliser.py`).

## What it costs
Nothing: every rule is fixed arithmetic on your phone with no AI call, and each check kept is one small sealed write (`src/jarvis/coach/care/setups.py`).

## When it fails
A phone with no motion sensor offers the photo way only, and a wobble is "Hold still.", never an angle (`src/jarvis/api/static/console-coach-tilt.js`). A sleep set-up with the bed cut off, too dark, unseen at night, moved or blurred names its fix (`sleep_lines`). A part the colours can't tell is "not sure" and waits for your tick (`src/jarvis/api/static/console-coach-nebuliser.js`). Each was proved on made-up photos, motion streams and faces only; your own home is the live check (`evals/r10/sleep_setup.py`, `evals/r10/bed_incline.py`, `evals/r10/nebuliser.py`).
