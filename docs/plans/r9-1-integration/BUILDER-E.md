Version v9.1.1 · 2 Dec 2026, 06:55 IST · Release R9.1 · Status: Current · Owner: 🛠 Mark XXVIII

# R9.1 — builder E's notes: the screens and the R9 amber-chip fix

Branch `r9-1-e` (from `r9-1-i0` @ `84b8f41`). Built from the plan `docs/plans/r9-1-kitchen-camera.md` v9.1.2 (4.7, 4.9, 6, D6–D8, D10–D12, D15), `I0-SEAMS.md` (S12, S13) and the approved mockups on `r9-1-mockups` @ `a89e52f` (README, `kitchen-camera.html`, `live-results.html`, `boil-over.html`, `tools/kcam.js`, `tools/r91-common.css`, the `1-*`, `3-*` and `4-*` PNGs).

## What I built

1. **D15, R9's amber chips** (`console-coach-kitchen.js` `chip()`): the console's `data-status`, so an amber chip shows amber. The same bug was in Helpers → Kitchen's pantry markers ("Running low", "Use soon": R9's `stockMarks`), fixed the same way (one line). Browser tests check the attribute **and** that the chip's colour is the `--amber-ink` token, red first, then green.
2. **Camera → Kitchen → Kitchen camera** (`console-coach-kitchen-camera.js`, 695 lines; `console-kitchen-camera.css`, 130 lines), screens 1, 3 and 4 of the mockups:
   - the promise (laptop and phone wording); the camera's row (a chip, a dot **and** words: watching N coaches and frames a second, seen when, switched off, the no-cloud check not passed, coaches not allowed) with **Switch off** (`PUT /v1/camera/spots`, the camera's own switch) or **Open Cameras**; "No kitchen camera yet" with its three steps;
   - **Set-ups on the home laptop**: the heartbeat's counts only (compartments, beside, clips, prep spots, the pot's rim and lid-on still, the jar's 3 marks, any too-small parts);
   - **six coaches**, each with its chip, one line and its own **Check** (tiffin, lid clips), **Start** or **Stop** (D6); prep and cooking steps ask which saved recipe when he has more than one; a first prep start writes the recipe's default prep spots 1–8 (`PUT …/plans/{recipe}`, plan 4.6); the fixed line "This is an extra warning only. It is not a fire or gas detector." under Boil-over watch, always;
   - **What they found**: the tiffin as a drawn map named from **his list** (Confirm / It's there, or It's there / It's missing when unsure), the lid's clips as a drawn map (Check again / It's shut, or It's shut / It's open; `role=alert` when unsure), the prep ticks (bar, Seen / You ticked / minutes, Tick … , Done), the batter's rise with its trend chart (the BP card's chart, its key, "Every reading"), Boil-over watch (Calm / Lid on / Can't see / Warning, Keep watching · 1 hour more, Stop), **Cooking steps** voice-guided (Step k of n · say "Jarvis, next", Back, Next, Repeat the step, the recipe's steps with done/now);
   - **the boil-over banner** above every panel (`role=alert`, never closes by itself; Dismiss 64 px, Not boiling over, the extra-warning words, "JARVIS never controls the stove."), the Core's own alert state while it shows; the Boil-over card moves first;
   - **speech** only through `console-voice-safety.js`: the warning and the lost-pot line are said even with **Voice off**, at once and again every 20 s while they last, **at most 3 times**; Dismiss quiets one warning, a new warning (after a calm view) speaks again; **the watchdog** says "I can't see the pot now. Please watch it yourself." when no new boil-over view came for 10 s (a 10 s grace first, for the laptop to open its stream); "Lid on", "Your batter has doubled." and the steps follow Voice on/off (a **Voice on / Voice off** button at the coaches' foot);
   - the screen stays awake (Screen Wake Lock) while a boil-over or cooking-steps session runs and the section is open; it polls `/live` every 2 s only while it is open and a coach runs (and at once after the doc loads);
   - **the local phrases** (`kitchen.tiffin`, `.clips`, `.watch`, `.unwatch`, `.next`, `.back`, `.repeat`) registered with `exact(id)`; each opens Camera → Kitchen → Kitchen camera **first**, then acts; "next" alone only when addressed ("Jarvis, next").
3. **The Kitchen pane's two-way choice** (mockup screen 1): "Kitchen camera" (first, the default) · "Photo coaches" (R9's picker and coaches, unchanged). A meal's ways in ("Jarvis, log my meal"; Helpers' Log a meal, Take a pantry photo, Check a plate) open Photo coaches; the phrases and Helpers' "Check the tiffin now" open the Kitchen camera. When the server has no kitchen camera (`404 kitchen_camera_off`, `409 not_sealed`), the section hands over to Photo coaches unless he chose a view himself (R9's tests and pre-I1 servers see R9's pane as before).
4. **Helpers → Kitchen, two new sections** (`console-helpers-kitchen.js`): **Tiffin lists** (the list's name, its box, each item ticked with where it goes: compartment or beside spot, "From the list" / "Your words" / "found by name too", Add an item with the fixed list as suggestions, Save list, Check the tiffin now, New list; "Your words stay sealed in JARVIS…") and **What the camera looks for** (each saved recipe, each step one event: Nothing to watch / A bowl goes into the pot / Stirring / Boiling / The lid goes on / The lid comes off; Save). Both are left out when `GET /v1/kitchen/camera` fails.

## Files

`src/jarvis/api/static/console-coach-kitchen-camera.js`, `console-kitchen-camera.css` (from I0's stubs); `console-helpers-kitchen.js` (the two sections; see the contract lines for the R9 lines touched); `console-coach-kitchen.js` (D15 and the two-way choice: contract line); `tests/test_r91_e_part.py` (new), `tests/browser/test_r91_kitchen_camera.py` (new), `tests/browser/test_console.py` (contract line). No new console file (no `-run.js` split was needed: 695 lines), so `R91_ASSETS`, `NOT_IN_PAGE`, `COACH_PANES` and the not-medical scan's coach count are unchanged.

## Tests (run once at the end, the failing ones again after each fix)

| File | Result |
|---|---|
| `tests/test_r91_e_part.py` (Node + static, 14) | 14 passed |
| `tests/browser/test_r91_kitchen_camera.py` (38: D15 ×2, behaviour ×8, the visual gate 7 screens × 2 sizes × Night/Day) | 38 passed |
| Existing files covering what I changed: `tests/browser/test_r9_kitchen_pane.py`, `test_r9_i1_smoke.py`, `test_r11_d_kitchen.py`, `test_console.py` | 115 passed |
| `tests/test_r91_console_seams.py`, `test_r8_not_medical.py`, `test_r9_e_pane.py`, `test_r51_console_assets_linked.py`, `test_r9_console_seams.py`, `test_r8_console_seams.py`, `test_r13_seams.py::test_only_the_two_named_panels_take_pixels` | all passed (833 in the final run, my 14 among them; `test_r8_console_seams.py` in the run before, 844 with it) |
| `ruff check` / `ruff format --check` on my Python test files | clean (no `src` Python changed, so no mypy run) |

Red first: D15's two browser tests failed on `data-status` (None) before the fix; the Node part tests found two bugs of mine (the watchdog kept its start grace after the first view; place numbers past the box's range were named) before green. **R7's "no picture leaves" rules on the new files:** the part names no camera or vision door and no pixel API (static), creates no element that can hold a picture, and no request in any browser test carries image bytes or anything over 64 KB. The 28 screenshots are in `/home/claude/notes/r9-1/screens-e/` (looked at beside the mockups: screens 1, 3, 4 and the list match; differences below).

**Evals:** none of builder E's (the evals are F's, G's and H's).

## Decisions (and where the build differs from the mockups)

1. **"Say “Jarvis, next” when a step is done" → "… for the next step"**: "is done" is in `kitchen_words.VERDICTS`, so the scan refuses the mockup's line.
2. **The calm Boil-over card**: "Foam at the rim: none." → "Keep this screen open while the pot is on." (the screen can't know the foam; D8 needs the screen open).
3. **A Voice on / Voice off button** at the coaches' foot (the mockups show none; "even with Voice off" needs a Voice switch on this screen, as the Workout pane has).
4. **Tiffin lists**: rows are his list's items (unticked rows stay until Save drops them) plus what he adds; "Your lists" appears with two or more lists, and "New list" while he has 1–4. **What the camera looks for** is its own section after R11's Saved recipes (R11's section is untouched).
5. **The batter's chart** is titled "The rise so far" (the session's length varies), from today's hourly tallies (`/v1/coach/results`) plus the live views; "The trend shows after two checks." before that.
6. **A clip's side** (top, right, bottom, left) is said only for a box with exactly 4 clips (the mockup's marking order); else the clips are a checklist.
7. **The Camera panel's header meta** stays the console's own ("Off" is this device's camera); the mockup's "Kitchen camera on" there belongs to `console-camera-panel.js`, not E's files (the mockup README's item 6: no global chip; the camera's row says "Camera on").
8. **Nothing from the laptop is named**: a laptop line is shown only when it is one of `kitchen_words.KITCHEN_WORDS` (`LAPTOP_WORDS` in the part, held equal by a test; `{n}` lines bounded to 1–8); every place is named from his list or recipe, else "Compartment n", "Beside spot n", "Clip n", "Bowl n".

## Known limits

- The section speaks only while it is open (D7, D8): if he leaves Camera → Kitchen, polling stops and the warning reaches him by the push alone; the card says "Keep this screen open while the pot is on."
- Cooking steps' Back / Next / Repeat are kept on the screen (the step number is not sent to the laptop); a visual step from the laptop (a `big` widget whose word holds "step") moves it.
- Held check results (the tiffin's and the lid's maps) live in the screen's memory until a new check; after a reload the rows show today's tally counts only.

## What the join (I1) must wire — the shapes the screen reads

1. **`GET /v1/kitchen/camera`'s `camera`** (I0 left it to I1): `null` (no kitchen camera) or `{id, on, passed, coach, looking, seen_at (epoch s), fps, why?, visual?, setups: [SetupCount…]}` — `on` the camera's switch, `passed` the no-cloud check, `coach` "Allow the kitchen coaches", `looking` any coach looks now, `visual` = `cook_steps.VISUAL` (D11), `why` plain words when it can't look (room off or never). Missing fields read as allowed/unknown.
2. **`GET /v1/kitchen/camera/live`**: `{views: [{use, at (epoch s, the laptop's report), view: [...]}, …]}` (HomeLive's bodies plus `use`); the newest per use is read.
3. **Widgets the cards read (G and H)**: places as `checklist` widgets `{kind: "checklist", item: "c1".."c8" | "b1".."b4" | "k1".."k6" | "s1".."s8", state: "ok" | "warn" | "wait"}` (R8's bp-posture shape; tiffin ok = holds something, warn = looks empty, wait = unsure; clips ok = shut, warn = open, wait = unsure; prep ok = seen); the boil-over warning as a `line` holding `BOIL_OVER` (urgent), `LID_ON`; the batter's `big` widgets: the first is the rise %, others by word ("bubbles", "per hour"); `PUT_THE_BOX` on a box off its spot; cooking steps' visual step as a `big` whose word holds "step". Any `n` or `value`.
4. **`POST …/answer`** body: `{use, part, answer}` with `part` the place's id string (`"c4"`, `"b1"`, `"k3"`, a prep spot `"s6"`, or a prep ingredient without a spot `"i6"`, 1-based) and `answer` there | missing | shut | open (H's `Sessions.answer`); a prep tick is `there`.
5. **`POST …/dismiss`** body `{use: "boil-over"}`. **Keep watching** is `POST …/sessions` again for a running boil-over (H's Sessions extends it); **Done** on prep is `DELETE …/sessions/prep`.
6. **Helpers' "Check the tiffin now"** dispatches `jarvis:kitchen-camera` then `jarvis:kitchen-camera-do` `{list_no}`; the part starts the tiffin check with that list once its doc is read.

## Contract lines (S13 hooks and shared test files)

| Seam / file | The change | Test |
|---|---|---|
| S13 `console-coach-kitchen.js` | the two-way choice at the pane's top (`segTwo`, `view(which, chosen)`), `CAMERA` mounted into `.r91-camhost` with `kit(null)` + `signedIn` + `photos()`, R9's picker and coach moved into `.r91-photos`; `openMeal()` opens Photo coaches; listens for `jarvis:kitchen-camera` / `jarvis:kitchen-photos`; `stop()` stops the part too; D15's `chip()` | `tests/test_r91_e_part.py::test_the_kitchen_pane_opens_on_the_kitchen_camera…`, `::test_d15_…`; `tests/browser/test_r9_kitchen_pane.py` (all, unchanged, green) |
| `console-helpers-kitchen.js` (R9's and R11's lines) | `openKitchen()` dispatches `jarvis:kitchen-photos`; `UI.kc`, `UI.listNo`; `load()` reads `GET /v1/kitchen/camera`; `draw()` places the two sections; D15's pantry chip | `tests/browser/test_r91_kitchen_camera.py::test_helpers_…`, `::test_d15_the_pantrys…`; `tests/browser/test_r9_kitchen_pane.py`, `test_r11_d_kitchen.py` (green) |
| `tests/browser/test_console.py` | allow-lists the section's by-design 404 `kitchen_camera_off`, 409 `not_sealed`, 501 `not_built` from `/v1/kitchen/camera` and `/live` (after I1, a test server with no token key answers 409) | `tests/browser/test_console.py`, `test_r9_kitchen_pane.py` (green) |

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.1.1 | 2 Dec 2026, 06:55 IST | R9.1 | First edition: D15 (and the pantry's chips), the Kitchen camera section, the pane's two-way choice, Helpers' Tiffin lists and What the camera looks for; tests and counts; decisions and differences from the mockups; known limits; the shapes the join must wire; contract lines | 🛠 Mark XXVIII |
