Version v8.0.0 · 28 Nov 2026, 10:30 IST · Release R8 · Status: Current · Owner: 🛠 Mark XXVI

# R8 "Vision core & your desk camera": the Build Book's list after the catalogue

Branch `r8-book`, from `r8-i1` (9451fcd); the guide at f1af61f, the catalogue at 12b9f89, the
module page at f7fa811. For the page writers: what the Book now catalogues for R8,
every page and narration that needs writing or refreshing, and the three writer batches. The lists
below are the output of `PYTHONPATH=src python -m jarvis.buildbook.gen pages --list`,
`pages --check --allow-missing` and `pages --narration-check` on this branch after the catalogue
(their exit codes: 0, 1 and 1). The Book is written by the Workshop at build time; JARVIS never
calls an AI for it. Pages are public: every page passes the scrubber, the owner-address check and
the private-word guard, and none cites or quotes the private design document.

## 1. What the catalogue now has

- **Guide v8.0.1** (`docs/architecture/JARVIS-Architecture.md`): cards **C84** Vision engine v2 and
  its models (L2); **C85** Camera setup and the no-cloud check (L6); **C86** Posture, your day and
  screen time (L5); **C87** The desk coaches and the blood-pressure reading (L5); **C88** Home vision
  on the laptop (L6); **C89** Tracking everyone or one person (L3); **C90** Your bar, your way (L1).
  They name the `coach` package (C87), `config_coach.py` (C89), the 35 new console modules (R8.1's
  Workout pane and its 20 coaches as stubs, C87) and the collections `camera_spots`,
  `camera_health` (C85), `coach_results`, `coach_people`, `coach_target` (C89) and
  `coach_routines` (C87). Also: the opening, the layers table, 2.1, C51 and 6.4 (the `coach`
  purpose), 5.2, 6.2, 6.5, the roadmap (R8's row removed as built; R8.1 named "Fitness coach at
  your workout spot"), the glossary, and one R8 sentence each in C01, C39, C53, C55 and C63.
  `scripts/arch_coverage.py`: OK (73 packages/modules, 171 console modules, 2 Scheduler jobs, 36
  outside services, 142 Firestore collections).
- **Module** `coach` "Camera coaches and vision" (`src/jarvis/buildbook/gen/modules.py`, last of
  20: C84 to C89) → page `pg_module_coach` (**written and stamped here**, with its flowchart),
  cards' pages `pg_card_c84` … `pg_card_c89`, chapter `module_coach` (its narration
  `src/jarvis/buildbook/book/narration/module_coach.md` is the slot: not written). **C90** joins
  the `console` module (the bar is the console's), so `module_console`'s narration must tell it.
- **Layers** (`gen/layers.py`): `coach` L5 and `config_coach` X were placed at I0; no other new
  package.
- **Service** (code-driven, `scripts/arch_coverage.json`): `storage.googleapis.com` (MediaPipe's
  model files, `src/jarvis/coach/home/engines.py`) is **Google Cloud Storage** →
  `pg_service_google_cloud_storage` (35 → 36 services), told in `module_coach`
  (`src/jarvis/buildbook/book/chapters.py` `HOMES`). The tour's chapter names
  (`console-book-tour.js` `CHAPTER_NAMES`) have `pg_module_coach`: this staled `pg_screen_book`,
  `pg_screen_show` and, with `modules.py`, `pg_module_book`.
- **No new screen page.** Screens are the dock's panels (`gen/facts_guide.py` `screens`), and R8
  adds no dock tab (plan 4.9): the Desk, Workout and Cameras panes are told on `pg_screen_camera`
  (W1) and on the cards that cite them (C85, C86, C87); the bar's editor is told on `pg_card_c90`
  (W2) and `pg_card_c01`.
- **Pins moved** (the tests and evals that count the catalogue): 20 modules (13 not highlights,
  `coach` last), 90 cards, 36 services, 24 screens, 178 pages, 28 chapters, the no-module fixture
  card C91, the tour's roadmap facts (next "R8.1, Fitness coach at your workout spot", after it
  "R9, Kitchen"), the real book's release label R8, the r6_3 eval's 90 cards, 36 services, 206
  settings (CoachConfig's two) and its T14 list of 13.

## 2. The lists

**178 pages: 91 ok, 78 stale, 1 failing, 8 missing.**
`--check --allow-missing`: 224 problems (the stale and failing pages and the narrations
below). The 76 pages and 1 narration I1 found are all here; the catalogue added the 8 missing pages,
3 stale pages (`pg_module_book`, `pg_screen_book`, `pg_screen_show`) and 2 narrations
(`module_console` failing, `module_coach` missing).

**Missing (8):** `pg_card_c84`, `pg_card_c85`, `pg_card_c86`, `pg_card_c87`, `pg_card_c88`,
`pg_card_c89`, `pg_card_c90`, `pg_service_google_cloud_storage`.

**Failing (1):** `pg_chapter_planned`: a typed number in How it works, and its flow's nodes
`built` and `left` name `docs/plans/r5-2-voice.md`, no longer one of its refs (the chapter's refs
are the guide and this release's plan, now `docs/plans/r8-vision.md`). Rewrite the page and
`flows/pg_chapter_planned.json` (its node "R8 Home cameras" is built now; the roadmap's first rows
are R8.1 and R9) and restamp.

**Stale (78):** every `stale` page of the appendix; each batch below names its own.

**Narrations** (`--narration-check`): 28 narrations: 25 ok, 0 stale, **2 failing**
(`story_planned`: a typed number on line 43; `module_console`: C90 is now in the chapter, so its
cues must tell `pg_card_c90` in the chapter's order, after `pg_card_c41`) and **1 missing**
(`module_coach`).

## 3. The writer batches (no file in two batches)

Each batch owns its pages' files under `src/jarvis/buildbook/book/`: `pages/<id>.md`, and for a
chapter or module page also `flows/<id>.json`; a narration batch owns `narration/<id>.md`. Follow
`src/jarvis/buildbook/book/AUTHORING.md`: `pages --pack`, read the real code, write, `--check`,
`--stamp`, `--check` again, then commit and push every few pages (`docs(book): ...`, the release's
trailers). The batches are balanced by work, not only by count: a new card page weighs about five
restamps of a service page whose only change is `config.py`.

| Batch | Pages | New | Stale | Failing | Narrations | Files |
|---|---|---|---|---|---|---|
| W1 Vision, cameras, the home laptop, voice and the Book's tour | 24 | 5 | 19 | 0 | none | 27 |
| W2 Console, the bar, tracking, helpers, Vitals, alerts, approvals, brain | 27 | 2 | 25 | 0 | `module_console` | 34 |
| W3 The story chapters, delivery, Android, wardrobe, calls and the other services | 35 | 0 | 34 | 1 | `story_planned` | 48 |
| H Held for `r8-k` (the blood-pressure reading card) | 1 | 1 | 0 | 0 | `module_coach` | 2 |

**W1** (24 pages): `pg_card_c84` (new), `pg_card_c85` (new), `pg_card_c86` (new), `pg_card_c88` (new), `pg_service_google_cloud_storage` (new), `pg_card_c63`, `pg_screen_camera`, `pg_card_c38`, `pg_card_c39`, `pg_card_c40`, `pg_module_home`, `pg_service_frigate`, `pg_service_home_assistant`, `pg_service_mosquitto`, `pg_service_tailscale`, `pg_card_c05`, `pg_card_c80`, `pg_module_voice`, `pg_service_google_cloud_speech_to_text`, `pg_service_google_cloud_text_to_speech`, `pg_card_c57`, `pg_module_book`, `pg_screen_book`, `pg_screen_show`.

**W2** (27 pages and the narration `module_console`): `pg_card_c89` (new), `pg_card_c90` (new), `pg_card_c01`, `pg_card_c02`, `pg_card_c04`, `pg_module_console`, `pg_service_firestore`, `pg_service_google_sign_in`, `pg_service_redis`, `pg_card_c60`, `pg_card_c61`, `pg_module_helpers`, `pg_card_c55`, `pg_card_c56`, `pg_card_c67`, `pg_module_vitals`, `pg_service_frankfurter`, `pg_card_c45`, `pg_card_c46`, `pg_card_c47`, `pg_module_alerts`, `pg_service_web_push`, `pg_card_c28`, `pg_card_c51`, `pg_card_c68`, `pg_module_approvals`, `pg_module_brain`. Write `pg_card_c90` before
the narration; `pg_service_firestore`, `pg_service_google_sign_in` and `pg_service_redis` are told
in the same chapter.

**W3** (35 pages and the narration `story_planned`): `pg_chapter_what`, `pg_chapter_example`, `pg_chapter_data`, `pg_chapter_answers`, `pg_chapter_setup`, `pg_chapter_technology`, `pg_chapter_costs`, `pg_chapter_planned` (failing), `pg_module_delivery`, `pg_card_c49`, `pg_card_c59`, `pg_module_android`, `pg_card_c62`, `pg_card_c72`, `pg_module_wardrobe`, `pg_module_calls`, `pg_card_c74`, `pg_service_anthropic`, `pg_service_bhashini`, `pg_service_cloud_run`, `pg_service_cloud_scheduler`, `pg_service_gemini`, `pg_service_gmail`, `pg_service_google_calendar`, `pg_service_google_drive`, `pg_service_google_maps_platform`, `pg_service_google_photos_picker`, `pg_service_google_tasks`, `pg_service_microsoft_azure_speech`, `pg_service_ollama`, `pg_service_openai_compatible`, `pg_service_sarvam`, `pg_service_tavily`, `pg_service_telegram`, `pg_service_youtube_data_api`.

**H, held** (wait for builder K's branch `r8-k`, which is still building the Desk pane's card for
the camera's blood-pressure reading, confirm and result): `pg_card_c87` (new) and the narration
`module_coach` (written last: it tells `pg_module_coach`, C84 to C89 and
`pg_service_google_cloud_storage`, so after W1's and W2's coach cards and H's C87). When `r8-k`
merges, also re-check the pages that cite the Desk pane or the reading's files
(`console-coach-desk.js`, `console-coach-bp.js`, `coach/bp.py`): `pg_module_coach` (written here),
`pg_card_c86` (W1) and `pg_card_c89` (W2); restamp them if K changed those files.

## 4. Notes for the writers

1. The model files are not pinned (I1-NOTES, "Model pins"): today `pose`, `hands` and
   EfficientDet say "not installed", so the coaches that need them can't start. Say so where a page
   tells a coach; never describe a coach running on a model it can't load.
2. The laptop's `objects` is not installed (no pinned model with a read licence), so the home
   camera's activity strip has no phone or eating minutes yet (C86, C88).
3. The water coach's glass is kept as its tally, but `coach/water.py` is joined by no route: it
   is not added to the Helpers water log (C87).
4. `DELETE /v1/coach/people/{who}` still answers 501; Privacy's three coach rows delete (C89).
5. Never name the camera's make or a person: the code doesn't, and the private-word guard is the
   last line, not the first.

## 5. Checks run (once, on this branch)

- `scripts/arch_coverage.py`: OK. `scripts/check_doc_versions.py`: all documents pass.
- `tests/test_arch_coverage.py` passes, with the Book's suites (every `test_r63*`, `test_r64*`,
  `test_r631*`, `test_book*`, `test_r6_*`, `test_r62*`, `test_r61*`, `test_arch*`).
- `python -m jarvis.buildbook.gen --check`: passes (R8, two builds byte-identical).
- `pages --check pg_module_coach`: ok (stamped, 110 sources).
- `pages --check --allow-missing`: exit 1, the stale and failing pages and narrations above (the
  writers' work).
- `evals/r6_3/run.py --mock`: its catalogue pins pass; it still fails `authored:checkout`
  (`pg_chapter_planned`) and `narration:checkout` (`story_planned`, `module_console`,
  `module_coach`) until the batches land.
- `ruff check` and `ruff format --check` on every Python file changed: clean.

## Appendix: `pages --check --allow-missing`, every problem line

```
pg_chapter_what: stale: `src/jarvis/__init__.py` changed since the page was stamped
pg_chapter_what: stale: `src/jarvis/api/console.py` changed since the page was stamped
pg_chapter_what: stale: `src/jarvis/api/static/console-book-tour.js` changed since the page was stamped
pg_chapter_what: stale: `src/jarvis/api/static/console-dock.js` changed since the page was stamped
pg_chapter_what: stale: `src/jarvis/buildbook/gen/modules.py` changed since the page was stamped
pg_chapter_example: stale: `src/jarvis/tools/setup.py` changed since the page was stamped
pg_chapter_example: stale: `src/jarvis/voice/commands.py` changed since the page was stamped
pg_chapter_data: stale: `src/jarvis/config.py` changed since the page was stamped
pg_chapter_data: stale: `src/jarvis/keyring.py` changed since the page was stamped
pg_chapter_answers: stale: `src/jarvis/skills/catalogue.json` changed since the page was stamped
pg_chapter_setup: stale: `src/jarvis/api/app.py` changed since the page was stamped
pg_chapter_setup: stale: `src/jarvis/api/console.py` changed since the page was stamped
pg_chapter_setup: stale: `src/jarvis/api/personal.py` changed since the page was stamped
pg_chapter_setup: stale: `src/jarvis/api/r11_wiring.py` changed since the page was stamped
pg_chapter_setup: stale: `src/jarvis/api/selfcheck_wiring.py` changed since the page was stamped
pg_chapter_setup: stale: `src/jarvis/api/static/console-dock.js` changed since the page was stamped
pg_chapter_setup: stale: `src/jarvis/config.py` changed since the page was stamped
pg_chapter_technology: stale: `deploy/home/bridge-requirements.txt` changed since the page was stamped
pg_chapter_technology: stale: `deploy/home/docker-compose.yml` changed since the page was stamped
pg_chapter_costs: stale: `src/jarvis/__init__.py` changed since the page was stamped
pg_chapter_planned: numbers: a typed number in How it works (write {{fact:<key>}}, or keep the number in the made-up example)
pg_chapter_planned: flow: node built: `docs/plans/r5-2-voice.md` is not one of the page's refs
pg_chapter_planned: flow: node left: `docs/plans/r5-2-voice.md` is not one of the page's refs
pg_chapter_planned: stale: `docs/architecture/JARVIS-Architecture.md` changed since the page was stamped
pg_chapter_planned: stale: `docs/plans/r8-vision.md` is new to this page
pg_chapter_planned: stale: `docs/plans/r5-2-voice.md` is no longer one of the page's refs
pg_module_console: stale: `src/jarvis/api/app.py` changed since the page was stamped
pg_module_console: stale: `src/jarvis/api/console.py` changed since the page was stamped
pg_module_console: stale: `src/jarvis/api/personal.py` changed since the page was stamped
pg_module_console: stale: `src/jarvis/api/r11_wiring.py` changed since the page was stamped
pg_module_console: stale: `src/jarvis/api/selfcheck_wiring.py` changed since the page was stamped
pg_module_console: stale: `src/jarvis/api/static/console-dock-edit.css` is new to this page
pg_module_console: stale: `src/jarvis/api/static/console-dock-edit.js` is new to this page
pg_module_console: stale: `src/jarvis/api/static/console-dock-layout.js` is new to this page
pg_module_console: stale: `src/jarvis/api/static/console-dock.js` changed since the page was stamped
pg_module_console: stale: `tests/browser/test_dock_fit.py` is new to this page
pg_module_console: stale: and 2 more refs
pg_module_brain: stale: `src/jarvis/skills/catalogue.json` changed since the page was stamped
pg_module_voice: stale: `src/jarvis/vitals/own.py` changed since the page was stamped
pg_module_voice: stale: `src/jarvis/vitals/words.py` changed since the page was stamped
pg_module_voice: stale: `src/jarvis/voice/commands.py` changed since the page was stamped
pg_module_home: stale: `evals/r7/vision.py` changed since the page was stamped
pg_module_home: stale: `scripts/vision_assets.py` changed since the page was stamped
pg_module_home: stale: `src/jarvis/api/console.py` changed since the page was stamped
pg_module_home: stale: `src/jarvis/api/static/console-camera-panel.js` changed since the page was stamped
pg_module_home: stale: `src/jarvis/api/static/console-camera.css` changed since the page was stamped
pg_module_home: stale: `src/jarvis/api/static/console-camera.js` changed since the page was stamped
pg_module_home: stale: `src/jarvis/api/static/console-vision.js` changed since the page was stamped
pg_module_home: stale: `src/jarvis/api/vision.py` changed since the page was stamped
pg_module_home: stale: `src/jarvis/home/heartbeat.py` changed since the page was stamped
pg_module_home: stale: `src/jarvis/home/kit.py` changed since the page was stamped
pg_module_home: stale: and 3 more refs
pg_module_alerts: stale: `src/jarvis/alerts.py` changed since the page was stamped
pg_module_alerts: stale: `src/jarvis/api/static/console-alerts.js` changed since the page was stamped
pg_module_vitals: stale: `src/jarvis/__init__.py` changed since the page was stamped
pg_module_vitals: stale: `src/jarvis/api/selfcheck_wiring.py` changed since the page was stamped
pg_module_vitals: stale: `src/jarvis/api/tick_wiring.py` changed since the page was stamped
pg_module_vitals: stale: `src/jarvis/home/heartbeat.py` changed since the page was stamped
pg_module_vitals: stale: `src/jarvis/notify/storm.py` changed since the page was stamped
pg_module_approvals: stale: `src/jarvis/keyring.py` changed since the page was stamped
pg_module_approvals: stale: `src/jarvis/tools/setup.py` changed since the page was stamped
pg_module_android: stale: `src/jarvis/api/static/console-r7-links.js` changed since the page was stamped
pg_module_android: stale: `src/jarvis/api/static/console-r7.js` changed since the page was stamped
pg_module_android: stale: `src/jarvis/mobile/ports.py` changed since the page was stamped
pg_module_android: stale: `src/jarvis/webpush/service.py` changed since the page was stamped
pg_module_helpers: stale: `src/jarvis/api/r11_wiring.py` changed since the page was stamped
pg_module_helpers: stale: `src/jarvis/helpers/gate.py` changed since the page was stamped
pg_module_helpers: stale: `src/jarvis/helpers/kinds.py` changed since the page was stamped
pg_module_delivery: stale: `evals/run_all_mock.py` changed since the page was stamped
pg_module_delivery: stale: `src/jarvis/config.py` changed since the page was stamped
pg_module_book: stale: `src/jarvis/api/static/console-book-tour.js` changed since the page was stamped
pg_module_book: stale: `src/jarvis/buildbook/gen/modules.py` changed since the page was stamped
pg_module_wardrobe: stale: `src/jarvis/api/static/console-r7.js` changed since the page was stamped
pg_module_calls: stale: `src/jarvis/api/static/console-r7.js` changed since the page was stamped
pg_card_c01: stale: `src/jarvis/api/console.py` changed since the page was stamped
pg_card_c01: stale: `src/jarvis/api/static/console-dock.js` changed since the page was stamped
pg_card_c02: stale: `src/jarvis/api/app.py` changed since the page was stamped
pg_card_c02: stale: `src/jarvis/api/camera_spots.py` is new to this page
pg_card_c02: stale: `src/jarvis/api/coach.py` is new to this page
pg_card_c02: stale: `src/jarvis/api/coach_day.py` is new to this page
pg_card_c02: stale: `src/jarvis/api/console.py` changed since the page was stamped
pg_card_c02: stale: `src/jarvis/api/console_r8_assets.py` is new to this page
pg_card_c02: stale: `src/jarvis/api/personal.py` changed since the page was stamped
pg_card_c02: stale: `src/jarvis/api/r11_wiring.py` changed since the page was stamped
pg_card_c02: stale: `src/jarvis/api/r8_wiring.py` is new to this page
pg_card_c02: stale: `src/jarvis/api/selfcheck_wiring.py` changed since the page was stamped
pg_card_c02: stale: and 49 more refs
pg_card_c68: stale: `src/jarvis/skills/catalogue.json` changed since the page was stamped
pg_card_c05: stale: `src/jarvis/voice/commands.py` changed since the page was stamped
pg_card_c80: stale: `src/jarvis/vitals/own.py` changed since the page was stamped
pg_card_c80: stale: `src/jarvis/vitals/words.py` changed since the page was stamped
pg_card_c38: stale: `src/jarvis/home/heartbeat.py` changed since the page was stamped
pg_card_c38: stale: `src/jarvis/home/kit.py` changed since the page was stamped
pg_card_c38: stale: `src/jarvis/home/ports.py` changed since the page was stamped
pg_card_c38: stale: `src/jarvis/home/webhook.py` changed since the page was stamped
pg_card_c39: stale: `deploy/home/bridge-requirements.txt` changed since the page was stamped
pg_card_c39: stale: `deploy/home/bridge.Dockerfile` changed since the page was stamped
pg_card_c39: stale: `deploy/home/docker-compose.yml` changed since the page was stamped
pg_card_c39: stale: `deploy/home/models/MODELS.txt` changed since the page was stamped
pg_card_c39: stale: `deploy/home/setup-windows.ps1` changed since the page was stamped
pg_card_c39: stale: `deploy/home/setup-wsl.sh` changed since the page was stamped
pg_card_c39: stale: `src/jarvis/homebridge/activitywatch.py` is new to this page
pg_card_c39: stale: `src/jarvis/homebridge/camcheck.py` is new to this page
pg_card_c39: stale: `src/jarvis/homebridge/cloud.py` changed since the page was stamped
pg_card_c39: stale: `src/jarvis/homebridge/config.py` changed since the page was stamped
pg_card_c39: stale: and 5 more refs
pg_card_c40: stale: `src/jarvis/camera/health.py` is new to this page
pg_card_c40: stale: `src/jarvis/camera/spots.py` is new to this page
pg_card_c63: stale: `evals/r7/vision.py` changed since the page was stamped
pg_card_c63: stale: `scripts/vision_assets.py` changed since the page was stamped
pg_card_c63: stale: `src/jarvis/api/console.py` changed since the page was stamped
pg_card_c63: stale: `src/jarvis/api/static/console-camera-panel.js` changed since the page was stamped
pg_card_c63: stale: `src/jarvis/api/static/console-camera.css` changed since the page was stamped
pg_card_c63: stale: `src/jarvis/api/static/console-camera.js` changed since the page was stamped
pg_card_c63: stale: `src/jarvis/api/static/console-vision.js` changed since the page was stamped
pg_card_c63: stale: `src/jarvis/api/vision.py` changed since the page was stamped
pg_card_c63: stale: `src/jarvis/vision/assets.py` changed since the page was stamped
pg_card_c63: stale: `src/jarvis/vision/results.py` changed since the page was stamped
pg_card_c45: stale: `src/jarvis/alerts.py` changed since the page was stamped
pg_card_c46: stale: `src/jarvis/api/static/console-alerts.js` changed since the page was stamped
pg_card_c46: stale: `src/jarvis/notify/policy.py` changed since the page was stamped
pg_card_c46: stale: `src/jarvis/notify/ports.py` changed since the page was stamped
pg_card_c46: stale: `src/jarvis/notify/storm.py` changed since the page was stamped
pg_card_c47: stale: `src/jarvis/webpush/service.py` changed since the page was stamped
pg_card_c04: stale: `src/jarvis/telegram/rules.py` changed since the page was stamped
pg_card_c55: stale: `src/jarvis/__init__.py` changed since the page was stamped
pg_card_c55: stale: `src/jarvis/vitals/own.py` changed since the page was stamped
pg_card_c55: stale: `src/jarvis/vitals/service.py` changed since the page was stamped
pg_card_c55: stale: `src/jarvis/vitals/words.py` changed since the page was stamped
pg_card_c56: stale: `src/jarvis/api/selfcheck_wiring.py` changed since the page was stamped
pg_card_c67: stale: `src/jarvis/api/tick_wiring.py` changed since the page was stamped
pg_card_c67: stale: `src/jarvis/home/heartbeat.py` changed since the page was stamped
pg_card_c67: stale: `src/jarvis/notify/storm.py` changed since the page was stamped
pg_card_c28: stale: `src/jarvis/tools/setup.py` changed since the page was stamped
pg_card_c51: stale: `src/jarvis/keyring.py` changed since the page was stamped
pg_card_c62: stale: `src/jarvis/api/static/console-r7-links.js` changed since the page was stamped
pg_card_c62: stale: `src/jarvis/api/static/console-r7.js` changed since the page was stamped
pg_card_c62: stale: `src/jarvis/mobile/ports.py` changed since the page was stamped
pg_card_c62: stale: `src/jarvis/webpush/service.py` changed since the page was stamped
pg_card_c60: stale: `src/jarvis/api/r11_wiring.py` changed since the page was stamped
pg_card_c60: stale: `src/jarvis/helpers/gate.py` changed since the page was stamped
pg_card_c60: stale: `src/jarvis/helpers/kinds.py` changed since the page was stamped
pg_card_c60: stale: `src/jarvis/helpers/nudges/models.py` changed since the page was stamped
pg_card_c60: stale: `src/jarvis/helpers/nudges/posture.py` is new to this page
pg_card_c60: stale: `src/jarvis/helpers/nudges/tools.py` changed since the page was stamped
pg_card_c60: stale: `src/jarvis/helpers/nudges/words.py` changed since the page was stamped
pg_card_c61: stale: `src/jarvis/homebridge/activitywatch.py` is new to this page
pg_card_c61: stale: `src/jarvis/homebridge/camcheck.py` is new to this page
pg_card_c61: stale: `src/jarvis/homebridge/cloud.py` changed since the page was stamped
pg_card_c61: stale: `src/jarvis/homebridge/config.py` changed since the page was stamped
pg_card_c61: stale: `src/jarvis/homebridge/homevision.py` is new to this page
pg_card_c61: stale: `src/jarvis/homebridge/plugins.py` changed since the page was stamped
pg_card_c61: stale: `src/jarvis/homebridge/r8_stub.py` is new to this page
pg_card_c61: stale: `src/jarvis/homebridge/registry.py` changed since the page was stamped
pg_card_c61: stale: `src/jarvis/homebridge/state.py` changed since the page was stamped
pg_card_c49: stale: `src/jarvis/config.py` changed since the page was stamped
pg_card_c59: stale: `evals/run_all_mock.py` changed since the page was stamped
pg_card_c57: stale: `src/jarvis/api/static/console-book-tour.js` changed since the page was stamped
pg_card_c57: stale: `src/jarvis/buildbook/gen/layers.py` changed since the page was stamped
pg_card_c57: stale: `src/jarvis/buildbook/gen/modules.py` changed since the page was stamped
pg_card_c57: stale: `src/jarvis/buildbook/plain.py` changed since the page was stamped
pg_card_c72: stale: `src/jarvis/api/static/console-r7.js` changed since the page was stamped
pg_card_c74: stale: `src/jarvis/api/static/console-r7.js` changed since the page was stamped
pg_screen_book: stale: `src/jarvis/api/static/console-book-tour.js` changed since the page was stamped
pg_screen_camera: stale: `src/jarvis/api/camera_spots.py` is new to this page
pg_screen_camera: stale: `src/jarvis/api/static/console-camera-panel.js` changed since the page was stamped
pg_screen_camera: stale: `src/jarvis/api/static/console-camera-setup.js` is new to this page
pg_screen_camera: stale: `src/jarvis/api/static/console-camera.js` changed since the page was stamped
pg_screen_show: stale: `src/jarvis/api/static/console-book-tour.js` changed since the page was stamped
pg_service_anthropic: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_anthropic: stale: `src/jarvis/vitals/own.py` changed since the page was stamped
pg_service_bhashini: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_cloud_run: stale: `src/jarvis/api/app.py` changed since the page was stamped
pg_service_cloud_run: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_cloud_scheduler: stale: `src/jarvis/api/app.py` changed since the page was stamped
pg_service_cloud_scheduler: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_firestore: stale: `src/jarvis/api/app.py` changed since the page was stamped
pg_service_firestore: stale: `src/jarvis/api/personal.py` changed since the page was stamped
pg_service_firestore: stale: `src/jarvis/api/r11_wiring.py` changed since the page was stamped
pg_service_firestore: stale: `src/jarvis/api/r8_wiring.py` is new to this page
pg_service_firestore: stale: `src/jarvis/api/selfcheck_wiring.py` changed since the page was stamped
pg_service_firestore: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_firestore: stale: `src/jarvis/mobile/ports.py` changed since the page was stamped
pg_service_frankfurter: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_frigate: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_gemini: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_gemini: stale: `src/jarvis/vitals/own.py` changed since the page was stamped
pg_service_gmail: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_google_calendar: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_google_cloud_speech_to_text: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_google_cloud_text_to_speech: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_google_drive: stale: `src/jarvis/api/app.py` changed since the page was stamped
pg_service_google_drive: stale: `src/jarvis/api/personal.py` changed since the page was stamped
pg_service_google_drive: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_google_drive: stale: `src/jarvis/tools/setup.py` changed since the page was stamped
pg_service_google_maps_platform: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_google_photos_picker: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_google_tasks: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_google_sign_in: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_home_assistant: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_microsoft_azure_speech: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_mosquitto: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_ollama: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_openai_compatible: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_redis: stale: `src/jarvis/api/selfcheck_wiring.py` changed since the page was stamped
pg_service_redis: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_sarvam: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_tailscale: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_tavily: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_telegram: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_telegram: stale: `src/jarvis/vitals/own.py` changed since the page was stamped
pg_service_web_push: stale: `src/jarvis/config.py` changed since the page was stamped
pg_service_youtube_data_api: stale: `src/jarvis/config.py` changed since the page was stamped
story_planned: numbers: line 43: a typed number (write {{fact:<key>}})
module_console: cues: line 95: pages are told in the chapter's order; the next is pg_card_c90
module_console: cues: line 98: pages are told in the chapter's order; the next is pg_card_c90
module_console: cues: line 109: pages are told in the chapter's order; the next is pg_card_c90
module_console: cues: line 113: pages are told in the chapter's order; the next is pg_card_c90
module_console: pages: pg_card_c90 has no written page to tell (write it first)
module_console: pages: pg_card_c90 has no line (every page is told at least once)
module_console: pages: pg_screen_construct has no line (every page is told at least once)
module_console: pages: pg_service_firestore has no line (every page is told at least once)
module_console: pages: pg_service_google_sign_in has no line (every page is told at least once)
module_console: pages: pg_service_redis has no line (every page is told at least once)
```

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v8.0.0 | 28 Nov 2026, 10:30 IST | R8 | First edition: the catalogue for R8 (cards C84–C90, the Camera coaches and vision module, Google Cloud Storage, the chapters' homes, the pins), the lists of missing, failing and stale pages and narrations, the three writer batches and the held batch, notes for the writers, the checks run | 🛠 Mark XXVI |
