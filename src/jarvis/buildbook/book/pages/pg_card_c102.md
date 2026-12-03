---
page: pg_card_c102
written_by: Workshop · Mark XXVIII
written_on: 2026-12-02
sources:
  "evals/r9_1/batter.py": "757c639f051f1c54"
  "evals/r9_1/boil_over.py": "567ff3f317416cf9"
  "evals/r9_1/cook_steps.py": "a32690990be6e2ef"
  "src/jarvis/alerts.py": "b83f7bc58547ae8e"
  "src/jarvis/coach/home/batter.py": "72073e595ff163e4"
  "src/jarvis/coach/home/boil_over.py": "f20661373d417734"
  "src/jarvis/coach/home/cook_steps.py": "b345da5cd205da2a"
  "src/jarvis/coach/kitchen/boil_alert.py": "41da5146b8cb501c"
  "src/jarvis/coach/kitchen/sessions.py": "6e4ccaca05bf3f09"
  "src/jarvis/coach/kitchen/steps.py": "9b1b3644efd5cc70"
  "src/jarvis/helpers/kitchen/brief.py": "2a9e1af5cf49441b"
  "src/jarvis/helpers/kitchen/part.py": "80ae8597bb460a2d"
  "src/jarvis/notify/models.py": "d5af4a7133322492"
  "tests/fixtures/r9_1/cook_scenes.py": "f3e60f9ef065536d"
  "tests/fixtures/r9_1/jar_scenes.py": "0eca99472e3aa133"
  "tests/fixtures/r9_1/pot_scenes.py": "6a58c333def787aa"
  "tests/test_r91_h_batter.py": "be4abeda62d3e021"
  "tests/test_r91_h_boil.py": "983663aad990039f"
  "tests/test_r91_h_sessions.py": "f64891829cf2246d"
  "tests/test_r91_h_steps.py": "5fc1785b449ccba8"
---
## In plain words
Three kitchen camera coaches for the stove and the batter, looking only inside the pot's rim or the jar you marked on the home laptop (`src/jarvis/coach/home/boil_over.py`). Boil-over watch says "Your pot may boil over. Check the stove." aloud, even with Voice off, and sends the same line to your phone; it is an extra warning only, never a fire or gas detector, and JARVIS never touches the stove (`BoilOver`). The batter check follows your dosa or idli batter's rise overnight (`src/jarvis/coach/home/batter.py`). Cooking steps shows a saved recipe one step at a time and moves on when you say "Jarvis, next": watching the pot for each step isn't reliable enough yet, and the screen says so (`src/jarvis/coach/home/cook_steps.py`).

## Example (made up)
At 7:30 Farhan puts milk on and taps Boil-over watch. For 20 seconds the coach learns how the pot looks, then says it is calm. At 7:41 foam climbs the rim box and the warning comes within a second: the open screen says it aloud and his phone buzzes. He turns the flame down and taps Not boiling over the next time steam fools it. That night his batter jar is checked every 5 minutes; at 6:30 the brief says "Batter: up 85 % in 9 hours."

## How it works
Boil-over cuts the rim box into {{fact:src/jarvis/coach/home/boil_over.py:SLICES}} bands from inside the pot to the rim, learns each band's lightness for its first {{fact:src/jarvis/coach/home/boil_over.py:BASELINE_S}} seconds, and finds the foam line as the bands lifted one after another from the bottom, less the band that rose least, so steam or a light switched on, which lift every band, are not foam (`_line`). It warns when that line has climbed most of the bands and rose over the last {{fact:src/jarvis/coach/home/boil_over.py:HISTORY}} looks, or when the white share rose by {{fact:src/jarvis/coach/home/boil_over.py:WHITE_RISE}} with motion and sharp edges; a new warning comes only after {{fact:src/jarvis/coach/home/boil_over.py:CLEAR_S}} seconds clear, and every view says it is an extra warning only (`BoilOver`). `BoilAlerts` pushes each warning once as an urgent alert with the same words (`src/jarvis/coach/kitchen/boil_alert.py`), a kind no switch can silence (`src/jarvis/notify/models.py`). The batter's line is read between your marks, a look less sure than {{fact:src/jarvis/coach/home/batter.py:SURE_MIN}} skipped; the rise runs from the session's first sure reading, up to {{fact:src/jarvis/coach/home/batter.py:RISE_MAX}} per cent, and the trend is the rise an hour over the last {{fact:src/jarvis/coach/home/batter.py:TREND_S}} seconds (`trend`). `BatterLine` gives the brief the newest batter of the last {{fact:src/jarvis/helpers/kitchen/brief.py:BATTER_WITHIN_S}} seconds (`src/jarvis/helpers/kitchen/brief.py`). A cooking step is seen when the pot's colour moves {{fact:src/jarvis/coach/home/cook_steps.py:ADDED_DE}} or more and settles, when the pot is stirred for {{fact:src/jarvis/coach/home/cook_steps.py:STIR_S}} seconds, when it boils for {{fact:src/jarvis/coach/home/cook_steps.py:BOIL_S}} seconds, or when the lid goes on or off; while foam rises no step is taken (`CookSteps`). `Sessions` gives each coach its length, starts boil-over with cooking steps on the same pot, and adds {{fact:src/jarvis/coach/kitchen/sessions.py:KEEP_WATCHING_S}} seconds when you keep watching (`src/jarvis/coach/kitchen/sessions.py`); since R10 "Jarvis, cameras off" ends every running session at once (`end_all`).

## What it costs
Nothing: fixed rules on the home laptop with no AI call, and the push goes through the free Web Push and Telegram alerts (`src/jarvis/coach/kitchen/boil_alert.py`). Each session keeps one small sealed tally (`src/jarvis/coach/home/boil_over.py`).

## When it fails
The warning needs your home internet, the laptop awake and the bridge running; if any is down none can come (`src/jarvis/coach/kitchen/boil_alert.py`). Foam already rising in the first {{fact:src/jarvis/coach/home/boil_over.py:BASELINE_S}} seconds is not warned until after them, and a lid on the pot pauses the watch with "Lid on" (`BoilOver`). Watching for each cooking step scored below its bar on made-up scenes it was never tuned on, so it is off until your own kitchen's footage tunes it again, and you go on with "Jarvis, next" (`evals/r9_1/cook_steps.py`). Your answers and "Not boiling over" counts live in memory, so a restart forgets them (`Sessions`). Everything is tuned on made-up footage (`evals/r9_1/boil_over.py`).
