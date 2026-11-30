---
page: pg_service_google_cloud_storage
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "src/jarvis/coach/home/engines.py": "1f9188e136e88705"
---
## In plain words
Google Cloud Storage is Google's file store on the internet, where MediaPipe, Google's free vision toolkit, publishes its model files. For JARVIS it is only the place those files come from: the pose models the home laptop's coaches use to see a body, and an object model (`src/jarvis/coach/home/engines.py`). Nothing of yours ever goes to it: no picture, no result and no account detail. A downloaded file is used only when its size and fingerprint match the ones recorded for it, so a changed file is never loaded (`pinned`). Both pose models' fingerprints are recorded, from two downloads on GitHub's machines that agreed (`src/jarvis/coach/home/engines.py`).

## Example (made up)
The Workshop's check fetches the full pose model twice from Google's address, and both copies give the same fingerprint, so it is recorded. Your home kit's next update brings the file to the laptop. At 9:30 the laptop measures that it keeps 16 frames a second with it, so the full model is used. Had a different file arrived, even one byte changed, the laptop would refuse it and say so, and the coaches would stay off.

## How it works
Each pose model's pin records its file name, size, SHA-256, licence and its address on Google Cloud Storage, for the lite and the full pose landmarker (`src/jarvis/coach/home/engines.py`). The pins are the browser's own: the vision-models check fetched each file twice on GitHub's machines, the two agreed, and the laptop's pins carry the same size and SHA-256 as the browser's manifests (`src/jarvis/coach/home/engines.py`). `pinned` accepts a file only when its size and SHA-256 both match, and an empty pin matches nothing (`src/jarvis/coach/home/engines.py:pinned`). `MediaPipePose` loads the pose model from the laptop's own models folder, never from the internet, and uses the full model only while the laptop keeps {{fact:src/jarvis/coach/home/engines.py:FULL_FPS}} frames a second with it (`MediaPipePose`). The object model's address is recorded too, but `MediaPipeObjects` loads it only with a pinned file whose licence was read as permissive (`src/jarvis/coach/home/engines.py`). The camera's pictures never go near this service: the laptop reads the stream only from an address on your home network (`rtsp_url_ok`).

## What it costs
Nothing: the model files are free downloads, and JARVIS uses no account or key for them (`src/jarvis/coach/home/engines.py`).

## When it fails
Until the kit's setup has fetched the pose files to the laptop, the pose coaches don't start, and the laptop asks you to run the kit's update (`src/jarvis/coach/home/engines.py`). A model file on the laptop that isn't the reviewed one is not loaded, and the laptop asks you to run the kit's update (`MediaPipePose`). The object model is not installed until a file with a read, permissive licence is pinned, so the home coaches get poses only (`MediaPipeObjects`).
