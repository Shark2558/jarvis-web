Version v8.1.1 · 30 Nov 2026, 11:55 IST · Release R8.1 · Status: Current · Owner: 🛠 Mark XXVI

# R8.1 — the I1 join (branch `r8-1-i1`)

The four R8.1 builders joined into one release on `r8-1-i1`, built on R8's joined branch `r8-i1` @ `9451fcd4` (R8's pull request goes first; R8.1's names it as a prerequisite), against the plan `docs/plans/r8-vision.md` v8.0.4 (section 7.4, D1–D13), the seams `I0-SEAMS.md` v8.0.3, `ROWS.md` and R8's `I1-NOTES.md`. Every item in the builders' notes for the join was done; this page says what was joined, what was fixed, what is still open, the owner's steps after deploy and the Book's list. The version is 8.1.0.

## What was joined

| Branch | Head | Builder | What it brought |
|---|---|---|---|
| `r8-1-e` | `97faac63` | E | rows 132, 218, 219, 220, 222, 223: reps and tempo, warm-up, band, form, plank, space check; the Workout pane on the tripod phone; `evals/r8_1/strength.py` |
| `r8-1-f` | `b6566c7d` | F | rows 221, 226, 231, 232, 236: yoga, balance, Pilates, tai-chi and dance against his recorded routine; `evals/r8_1/flow.py` |
| `r8-1-g` | `6cd59e61` | G | rows 228, 230, 235, 237, 239: boxing, agility, jump, handstand, kettlebell; `evals/r8_1/dynamic.py` |
| `r8-1-h` | `a16618a6` | H | rows 240, 263, 269, 247: partner stretch, six-minute walk, sit to stand, eating pace; `evals/r8_1/care.py` |

Merges: four, in that order, each a `--no-ff` merge commit. **No textual conflict** (each builder owned its own files after I0).

## The builders' notes, item by item

| From | Item | Done |
|---|---|---|
| E | the approved mockup's **body lines** instead of the status box | the pane names its own reader, `body-lines`, in each look; the driver hands it the bodies the tracking target picks, and it keeps only the newest points of each **in the page's memory** to draw them as SVG strokes (the mockup's bones, joints and head; x scaled by the Result's `aspect`; mirrored for the front camera); its summary is empty (no view, no tally), and the points go when the look pauses or ends. Caption: "Body lines only · the picture stays on this phone". None for the partner stretch (two people by design). Test: a session draws them, and no coordinate is in any request, beacon, socket, `localStorage` or `sessionStorage` (`test_the_body_lines_are_drawn_here_and_no_point_leaves_the_page`) |
| E | `workout_pane.css` into `console-coach.css` | appended under `.r8-wo` with the body lines' and the setups' places; the staged file is gone and the browser test now holds the console's own CSS to it |
| E, G | `evals/r8_1/*.py` in `evals/run_all_mock.py` | strength, flow, dynamic and care, each gated (`test_the_four_r81_evals_are_gated_in_the_mock_run`) |
| G | `console-coach-band.js`'s `p[a.sh]` | already `p.at(a.sh)` on `r8-1-e`; the fail-closed guard passes all 25 use-case modules: nothing to change |
| F, G, H | the setup channel | R8's join built it as `r.setup` on every Result; **G's modules read a first state `{setup}`** instead, so on a phone a handstand could never start and the marks and stance never arrived. G's three modules now read `r.setup`; G's fixture hands it on each Result the way the driver does; `tests/fixtures/r8/driver.mjs` runs any R8.1 use case through the real port core (a handstand there times nothing without a wall or a spotter and holds within 1 s with one); H's `partnerDriver` passes the consent through the real `live()` |
| G, H | the pane passes each use case's setup | handstand `{support: 'wall' \| 'spotter'}` (never starts without it); boxing `{stance}` (optional: left foot, right foot, or Skip); agility `{marks: [{x, y}]}` (2 to 12 taps on the picture, Undo, Done; the picture shows only while he marks); partner stretch `{consent: true, consent_at}` with the target **all** for that session and only his non-null tallies posted, as `me`; walk test `{course_m}` (typed, 1 to 100 m); tai-chi and dance `{routine: 1, record: true}` or `{routine: 1, chunks}` (his recording, rows in chunks of 100) |
| F | a recording comes back as `tally.record` | its chunks are joined and PUT to `/v1/coach/routines/{rid}` as `{kind, angles}` (the store's ids only, never `posture`); never posted as a result; the end line says whether it was kept |
| F, A | aspect on the Result | R8's join (the engine and `geom`); see "Known limits" for R8.1's modules |
| H | owner notes | in the owner's steps below |

## Other fixes at the join

| Where | The mismatch | Fixed |
|---|---|---|
| the pane | a tap on the picture (band anchor) was read against the element's box, not the picture inside it (`object-fit: contain` can leave bars) | `tapAt` maps a tap to the frame; a tap on a bar waits for one on the picture (the anchor and the marks) |
| the Book | at 8.1.0 the release is "R8.1" and no plan carries that label, so R18's plan (the highest number) came first and the tour lost its "new" fact | `plans.own_label`: a follow-up release with no plan of its own is told by its parent's ("R8.1" → "R8": one plan, two pull requests); a test holds it with and without a plan of its own |
| the browser harness | no recorded routine yet answers 404 | filtered as by design in `tests/browser/test_console.py` (the pane then offers to record) |
| the version | — | `jarvis.__version__` 8.1.0, the way R8 set 8.0.0: every pin moves (the tour's `release.label` R8.1 and `release.version` v8.1.0), the guide's version line moves to R8.1 |

## Checks (once, on the joined tree)

- **Unit**, the 23 new and touched files (the four builders' coach tests, `tests/test_r81_i1_join.py`, the version pins, the Book's plans and facts, the console and not-medical guards, the port core's pin): **1,920 passed**, 1 skipped. Six of them had comment and formatting fixes for ruff afterwards (collected again, no test changed meaning).
- **Browser** (`JARVIS_BROWSER_TESTS=1`): `tests/browser/test_r81_workout_pane.py` and `tests/browser/test_console.py`: **42 passed** (23 + 19), the visual gate at 390 × 844 and 1920 × 1080, Night and Day.
- **Evals**: strength 9 of 9, flow 7 of 7, dynamic 8 of 8, care 9 of 9; each suite's 21 negative controls in all made their case fail.
- `ruff check` and `ruff format --check` on every changed Python file: clean. `mypy` on the touched modules (`buildbook/gen/plans.py`, `facts_values.py`, `jarvis/__init__.py`): clean. `PYTHONPATH=$PWD/src python scripts/check_doc_versions.py`: every document passes.
- **Screens** (`docs/plans/r8-integration/screens/r81-i1/`, quantized): the picker, a session with body lines, paused, the warm-up, the walk's course length and tai-chi's record line, 390 × 844, Night and Day, each looked at.

## Known limits

1. **R8.1's twenty modules do not pass `r.aspect`** to `angle` and `dist` (R8's S20 contract line). On a portrait phone (about 0.56) an angle from 0..1 points skews (a 45° limb reads about 29°): squat depth, form rules, holds and swings will misjudge on the real phone. The synthetic sessions draw square frames, so every test and eval passes either way. About 40 calls, one argument each, plus a test on a portrait-drawn body: **the review's to wire before the PR**.
2. **The pose model is still unpinned** (R8's I1 notes: the `vision-models` workflow runs only from `main`): until the Workshop pins it, pose says "not installed" on the phone and no R8.1 row runs on a device.
3. `tests/test_arch_coverage.py::test_the_real_guide_passes` still fails (R8's and R8.1's cards are the Book step's; C90 Workout coach).
4. One recorded routine each: `tai-chi-1` and `dance-1` (the store allows 9 and 20).
5. The body lines have no amber bone for a tip (a tip names no joint) and no upright ghost (the mockup's warning state); the partner stretch draws none.
6. Boxing and jumps stay at 15 frames a second (D4's 30 needs the phone's setup-test figure and ADR-55; not raised).
7. The partner stretch never keeps the partner (H's rule, stricter than the plan's 6.8 "a guest with `all`").
8. A recording that can't be kept is said at the end and must be recorded again (no retry).
9. The first join commit also carries the staged CSS file's removal (its move into `console-coach.css` is the next commit).

## The owner's steps after deploy

1. **Tripod phone**: upright, 2 to 3 metres away at hip height, your whole body in view. Camera → Workout → **Check my position**, then **Check the space**.
2. **Partner stretch**: tap **My partner agrees: start**, then stand (or lie) **alone** in view first, within 20 seconds; your partner comes in after. The phone matches no face: it takes the body alone in view as you.
3. **Six-minute walk**: measure your course end to end, then type its length in metres (1 to 100) and tap **Start the walk**.
4. **Tai-chi and dance**: first **Record it now** and move through it once, then Stop. **A recording stops at 5 minutes**: split a longer form. Next time, **Follow my recording**.
5. **Handstand**: pick **A wall behind me** or **A spotter with me** each time; nothing is timed without it.
6. **Agility**: tap 2 to 12 marks on the picture in the order you will run them, then **Done: start**. Move the phone and you mark them again.
7. **Shadowboxing**: pick your front foot once (or Skip: left is assumed).
8. **Meal pace**: angle the phone at yourself; anyone else in view pauses the count.
9. **Sit to stand**: the five-times test ends at your fifth full stand.

## For the Book step

`PYTHONPATH=src python -m jarvis.buildbook.gen pages --check` on this tree: 169 pages (92 ok, 76 stale, 1 failing) and 27 narrations (27 ok). To refresh: **77 pages**, no narration.

- Failing: `pg_chapter_planned` (its flow's refs: `docs/plans/r5-2-voice.md` gone).
- Stale: `pg_card_c01`, `c02`, `c04`, `c05`, `c28`, `c38`, `c39`, `c40`, `c45`, `c46`, `c47`, `c49`, `c51`, `c55`, `c56`, `c57`, `c59`, `c60`, `c61`, `c62`, `c63`, `c67`, `c68`, `c72`, `c74`, `c80`; `pg_chapter_answers`, `costs`, `data`, `example`, `setup`, `technology`, `what`; `pg_module_alerts`, `android`, `approvals`, `book` (new: `buildbook/gen/facts_values.py`), `brain`, `calls`, `console`, `delivery`, `helpers`, `home`, `vitals`, `voice`, `wardrobe`; `pg_screen_camera`; `pg_service_anthropic`, `bhashini`, `cloud_run`, `cloud_scheduler`, `firestore`, `frankfurter`, `frigate`, `gemini`, `gmail`, `google_calendar`, `google_cloud_speech_to_text`, `google_cloud_text_to_speech`, `google_drive`, `google_maps_platform`, `google_photos_picker`, `google_sign_in`, `google_tasks`, `home_assistant`, `microsoft_azure_speech`, `mosquitto`, `ollama`, `openai_compatible`, `redis`, `sarvam`, `tailscale`, `tavily`, `telegram`, `web_push`, `youtube_data_api`.
- New card to write: C90 Workout coach (the R8.1 use cases and the Workout pane), with R8's C84–C89.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v8.1.1 | 30 Nov 2026, 11:55 IST | R8.1 | First edition: the four merges, every builder's note done, the other fixes, the checks, the known limits, the owner's steps and the Book's list | 🛠 Mark XXVI |
