---
page: pg_card_c100
written_by: Workshop · Mark XXVIII
written_on: 2026-12-02
sources:
  "deploy/home/bridge-requirements.txt": "65711d922348383f"
  "deploy/home/bridge.env.example": "0ad5a61a1dac4b8f"
  "deploy/home/models/MODELS.txt": "bd28ec68f04db05e"
  "deploy/home/setup-windows.ps1": "32d8cc442874828b"
  "deploy/home/setup-wsl.sh": "8aeee5fb2389914f"
  "evals/r9_1/kitchen_camera.py": "613bbe4cfe4ff95d"
  "src/jarvis/api/r91_join.py": "efba204e9b3f26c4"
  "src/jarvis/api/r91_wiring.py": "146845e90dcaf589"
  "src/jarvis/camera/kitchen_seen.py": "513e1ccca7759a29"
  "src/jarvis/camera/spots.py": "3fdf22d3c5c4488d"
  "src/jarvis/coach/home/__init__.py": "3d03e65eca314916"
  "src/jarvis/coach/home/kitchen_words.py": "4de803078020d258"
  "src/jarvis/coach/home/measure.py": "112ead83c5754ca0"
  "src/jarvis/coach/home/objects_onnx.py": "de31aec5087ec6bc"
  "src/jarvis/coach/home/report.py": "fb494a581609a415"
  "src/jarvis/coach/home/runtime.py": "fc8c5d4c03368d47"
  "src/jarvis/coach/home/setups.py": "2a69d8ce43caffb1"
  "src/jarvis/coach/kitchen/__init__.py": "b651884dc0fac6f4"
  "src/jarvis/coach/kitchen/models.py": "7365bba26c94f2cf"
  "src/jarvis/coach/kitchen/ports.py": "de1c0ed18525e2f2"
  "src/jarvis/coach/kitchen/privacy.py": "c82717088817f172"
  "src/jarvis/coach/kitchen/store.py": "dc48a886984237e5"
  "src/jarvis/coach/live.py": "9d2b183c305776e6"
  "src/jarvis/config_coach.py": "2ded7a84615bfdcd"
  "src/jarvis/home/ports.py": "7b0c481bdadaa43f"
  "src/jarvis/homebridge/camcheck.py": "8c35b69b066b91ff"
  "src/jarvis/homebridge/config.py": "d3012b66aee60046"
  "src/jarvis/homebridge/homevision.py": "047e850cadf10c8c"
  "src/jarvis/homebridge/plugins.py": "1c4ee5b0b5bf58bc"
  "tests/browser/test_r91_camera_setup.py": "783e08e085b2071c"
  "tests/test_r91_f_measure.py": "25cf940163690385"
  "tests/test_r91_f_objects.py": "4609cd9f2971cad0"
  "tests/test_r91_f_seen.py": "9411938a79d0adac"
  "tests/test_r91_f_streams.py": "b34c0dd6c89d163a"
  "tests/test_r91_i1_join.py": "d1de1073824d1c38"
  "tests/test_r91_i1_parts.py": "cce26ce2e7503538"
  "tests/test_r91_runtime.py": "dfb38483999ca7e2"
---
## In plain words
This is the kitchen camera's half on your home laptop: a camera fixed over the counter whose pictures are looked at only on that laptop, as the home camera's are (`src/jarvis/homebridge/homevision.py`). It serves the kitchen coaches alone: it is never in the camera watcher, raises no alarm, records nothing, and looks only while a coach you started is running (`KitchenCamera`). Nobody in the kitchen is followed or named, and what it keeps is yours, as counts and fixed words (`src/jarvis/coach/home/runtime.py`). It reads a camera only after "Check a camera" passed, and the spots you mark stay on the laptop (`src/jarvis/coach/home/setups.py`).
Since R10 the kit asks for the kitchen camera's set-up step first and Check a camera second, because the check reads the login that step keeps (`deploy/home/setup-windows.ps1`).

## Example (made up)
Anil fixes a camera over his stove and runs Check a camera twice; the second check passes. In Camera, Cameras the new "Kitchen camera" waits until he taps Allow the kitchen coaches. On the laptop he marks one tiffin box with 3 compartments and 2 clips, and one pot. At 7:40 he starts a boil-over watch: the laptop opens the camera's stream, looks twice a second inside the pot's rim only, and sends up a few words and numbers. At 8:05 he says "Jarvis, cameras off" and both cameras on the laptop stop within a frame.

## How it works
`KitchenCamera` runs a second loop beside the home camera's, at most {{fact:src/jarvis/home/ports.py:MAX_RUNTIMES}} in all, each with its own stop; `kitchen_problem` refuses an address off your home network or the home camera's own id, never echoing the address (`src/jarvis/homebridge/homevision.py`). That loop has no pose model and no face matching, so its results are yours, "me"; it waits only for the engines its coaches need and runs a coach only while its session lasts, a check being {{fact:src/jarvis/coach/home/report.py:CHECK_LOOKS}} looks (`HomeRuntime`). `PassGate` keeps the stream shut until `PassBook`, the laptop's record of addresses that passed both stages of the no-cloud check, holds the camera's (`src/jarvis/homebridge/camcheck.py`). `LaptopMeasure` is the browser's measure task on the laptop, with the same numbers for its four modes, plus fill, motion, small spots {{fact:src/jarvis/coach/home/measure.py:BLOB_MIN_PX}} to {{fact:src/jarvis/coach/home/measure.py:BLOB_MAX_PX}} pixels across and edges in {{fact:src/jarvis/coach/home/measure.py:EDGE_BINS}} directions: numbers only, in at most {{fact:src/jarvis/coach/home/__init__.py:MAX_ASKS}} regions a look; for motion it keeps one grey copy of at most {{fact:src/jarvis/coach/home/measure.py:SIGNATURE_SIDE}} by {{fact:src/jarvis/coach/home/measure.py:SIGNATURE_SIDE}} numbers a region, in memory, for {{fact:src/jarvis/coach/home/measure.py:SIGNATURE_KEEP_S}} seconds at most (`src/jarvis/coach/home/measure.py`). `OnnxObjects` runs the browser's pinned object model, loaded only when its hash matches; anything found outside the asked spots is dropped (`src/jarvis/coach/home/objects_onnx.py`). `SetupStore` keeps your boxes, pots and jars as boxes and reference numbers, never pixels, and the heartbeat carries only `SetupCount` (`src/jarvis/coach/home/setups.py`). `kitchen_waits` saves a camera new to the Kitchen spot with its coaches off until your tap (`src/jarvis/camera/spots.py`), and `kitchen_view` turns the heartbeat into the camera's state in words (`src/jarvis/camera/kitchen_seen.py`). In the cloud `KitchenCameraStore` seals your lists, plans and sessions in one document, and `KitchenJoin` lays your running sessions, as `KitchenPart` numbers, over the coach part every push carries (`src/jarvis/api/r91_join.py`).

## What it costs
Nothing a month: the looking is arithmetic and a small object model on your own laptop, with no AI call (`src/jarvis/coach/home/measure.py`). The model's runtime comes with the home kit, hash-locked (`deploy/home/bridge-requirements.txt`). The cloud keeps one small sealed document and receives only views and tallies (`src/jarvis/coach/kitchen/store.py`).

## When it fails
A missing or wrong address or id means no kitchen loop, and the heartbeat says so; the bridge keeps running (`kitchen_problem`). Before the no-cloud check passes the stream is never opened, and the screen says the camera hasn't passed it (`PassGate`). Without the model file or its runtime, objects is "not installed" and every coach works on your spots alone (`OnnxObjects`). A laptop not heard from for {{fact:src/jarvis/camera/kitchen_seen.py:STALE_S}} seconds shows as offline, and no coach can look (`kitchen_view`). Without the token key no kitchen document is kept (`KitchenCameraOff`). It is proved on made-up footage only; your own kitchen is the live check (`evals/r9_1/kitchen_camera.py`).
