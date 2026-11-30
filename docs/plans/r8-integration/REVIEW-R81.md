Version v8.1.1 · 30 Nov 2026, 19:25 IST · Release R8.1 · Status: Current · Owner: 🛠 Mark XXVI

# R8.1 "Fitness coach at your workout spot": the combined security and code review

Branch `r8-1-review`, from `f6f77040a` (R8.1's join `r8-1-i1` + its Book + R8's final branch
`r8-review`). One reviewer with a fresh context read R8.1's own diff (`git diff
origin/r8-review...HEAD`: the twenty coach modules `console-coach-{reps,warmup,band,form,plank,
space,yoga,balance,pilates,taichi,dance,boxing,agility,jump,handstand,kettlebell,partner,walk,
sitstand,meal}.js`, the Workout pane `console-coach-workout.js`, `console-coach.css`, the four
fixtures and evals, the Book generator's `plans.own_label`, the pages and the guide) against the
plan `docs/plans/r8-vision.md` (section 7.4, D1–D13), `R81-I1-NOTES.md` and the Workshop's notes.
R8 was reviewed already (`REVIEW.md`, PR #47). Security and safety first, then correctness, then
quality. Every finding fixed here has a test written red first; then the one final check pass
(section 4).

## 1. Findings

No CRITICAL. Counts: **4 HIGH** (4 fixed), **2 MEDIUM** (2 fixed), **7 LOW** (3 fixed, 4 left
with the reason). The brief's four must-fix items: 1 `aspect` → row 1; 2 the recordings' privacy
→ row 2; 3 safety → rows 3, 4, 5 and "checked and sound" below; 4 the five-minute limit → row 8.

| # | Severity | Where (base `f6f77040a`) | What | Fix | Test |
|---|---|---|---|---|---|
| 1 | HIGH | all twenty R8.1 coach modules (`pointsOf` in each; `console-coach-band.js:26`, `-agility.js:57`, `-space.js:27`, `-kettlebell.js:40`, `-walk.js:70`, `-sitstand.js:65`, `-meal.js:43`) | **`aspect` (must-fix 1).** None used the Result's `aspect`, so on the tripod phone standing upright (about 9/16) every angle, length and direction that mixes x and y was wrong. Measured through an upright frame: a hip drift of 0.12 m called "Come down now." (a square frame only warns), the space check's space shrank to 0.56 of its width and said "Clear" with a chair in it, and rep tempo, form tips, yoga poses, balance sway, Pilates steps, tai-chi recordings, agility gates, partner ranges, sit-to-stand times and meal bites all moved | Geometry's new `scaled(points, aspect)` (S20 contract line): the points in the frame's height units, x and z times the aspect. Most coaches take their points through `scaled(..., aspectOf(r))`; the band's elbow and the agility gates pass the aspect to `angle` / `dist`; the band's edge check, the agility marks and the kettlebell's drawn path stay in the picture's own units; the space check scales the boxes too | `test_r81_review_aspect.py` (51; 38 red before): the SAME synthetic scene through a square and an upright frame (`tests/fixtures/r8/aspect.mjs`, `withAspect` in the four fixtures) gives the same tally; a tai-chi or dance recording made square is followed upright |
| 2 | HIGH | `coach/store.py:297` (`RoutineStore`), `coach/privacy.py`, `api/r8_wiring.py:373` | **The recordings' privacy (must-fix 2).** His tai-chi and dance recordings (and his posture calibration) in `coach_routines` had no delete and no Privacy row; recording again was the only way out | `RoutineStore.listing`, `ids` (nothing opened, so a routine that won't open still counts and can be deleted), `export` (the angles, his own data; an unreadable one named, never failing the rest), `delete_all`; Privacy's fourth "Health and fitness" row `coach_routines`, "Your recorded routines": count, export and delete with the passkey, off without the token key like the others. They were already sealed at rest under `coach` (now tested). The guide (C89, C93, 6.6, the data table, section 10) and the Book name the row | `test_r81_review_routines.py` (11), `test_r8_seams.py`, `test_r8_i1_wiring.py` |
| 3 | HIGH | `console-coach-workout.js:590` (`paint`) | **Safety (must-fix 3): "Come down now." was never said.** The pane spoke counts and tips but not a pause reason, so the handstand's "Come down now." and "I cannot see you. Come down safely." (and the meal's "Someone else is in view") were only on screen: upside down he can't read it | A new pause reason is said aloud, after any count or tip in the same paint, so it is the one heard; once, not every paint; the band's own anchor prompt is not said twice | browser `test_review_come_down_now_is_said_aloud_not_only_shown` (red before) |
| 4 | HIGH | `console-coach-workout.js:593` (`paint`: `V.tally(id)`) | **Safety: the screen showed the FIRST body only.** `JarvisVision.tally(id)` without a track is the first state; with a spotter seen first (a supported mode), his hold, the drift warning and "Come down now." never reached the screen or the voice; with D6's "everyone in view", the first body seen hid the one exercising | `pickBody`: the body with something to keep, else the one alone in view, else the first (`viewOf`) | browser `test_review_the_screen_shows_the_body_with_something_to_keep_...` (red before) |
| 5 | MEDIUM | `console-coach-workout.js:656` (`keep`) | **The partner kept as him.** A partner-stretch session posted every non-null tally as `me`; a second body taken alone inside the 20 s consent window (the partner, after he stepped out of view) would be kept as his stretch | `hisOnly`: one tally, the body taken as his first (the earliest start) | the same browser test (red before) |
| 6 | MEDIUM | `console-coach-workout.js:650` (`keepRoutine` via `keep`) | **A passer-by's recording as his routine.** Everyone in view is followed (D6), so in a tai-chi or dance recording a body seen first also "recorded", and the pane kept the first track's recording as his reference | `longestRecord`: the body recorded longest, never simply the first track | browser `test_review_a_recording_keeps_the_body_recorded_longest_only` (red before) |
| 7 | LOW | `coach/store.py:312` (`RoutineStore.put`) | A routine of one kind was kept under another kind's id (a dance under `tai-chi-2`, anything under `posture`) | Kept only under an id of its own kind (`_kind_fits`) | `test_r81_review_routines.py` (3 refusals) |
| 8 | LOW | `console-coach-taichi.js:19`, `-dance.js:20` | **The five-minute limit (must-fix 4): checked.** The pane's card says "A recording stops at 5 minutes." before Record it now (tested for tai chi at I1); while recording, the screen said only "move through it once, then press Stop" | The recording line also says "It stops at 5 minutes."; the card is now tested for dance too | `test_r81_review_safety.py`, browser `test_review_dance_says_a_recording_stops_at_5_minutes_...` |
| 9 | LOW | `console-coach-workout.js:255` (`spotsAllow`) | The phone's switches read "unknown = allowed" when `GET /v1/camera/spots` fails | **Left**: the same rule as R8's reviewed desk pane; a session starts only from his tap and nothing leaves the phone; a refused read keeps a running session going until the next minute's read | — |
| 10 | LOW | `console-coach-partner.js:166` | The phone matches no face, so the body alone in view first, within 20 s of the consent tap, is taken as him: a partner who steps in alone first is measured as him | **Left by design** (owner step 2 of R81-I1-NOTES: stand alone in view first); row 5 keeps only the first body taken | — |
| 11 | LOW | Privacy row `coach_routines` | One tap deletes every recording at once; there is no per-recording delete | **Left**: recording again replaces one, and a per-recording delete would be a route without the passkey; one small item if he wants it | — |
| 12 | LOW | `console-coach-workout.js` | 784 lines, under the 800-line ceiling but near it | **Left**: one pane, cohesive; the next change should split the setups (`ask*`) into their own module | — |
| 13 | LOW | `evals/r6_3/facts.py:163` (`module_map`) | The final pass's whole mock run failed one gated case on the joined tree (a base failure, not a fix's): R8.1's Book step added C91–C95 but r6_3's module map still asked for 90 cards, so CI's mock-eval job would be red | The pin moves to 95 (C91–C95, the Workout pane and its coaches) | `evals/r6_3/run.py`: 30 of 30, its negative control still fails it |

**Checked and sound (no finding):**
the handstand never starts without "a wall behind me" or "a spotter with me": the pane's card
starts nothing until one is tapped (browser test), the module times nothing without `r.setup.support`
and says "Come down now. Confirm a wall or a spotter first." if he is upside down anyway (G's tests,
the real driver's `test_r81_i1_join.py`), and a spotter's own body never holds. "Come down now"
comes within a second of the hips passing the limit (G's test), at the same moment upright (row 1)
and now aloud (row 3). "Stop if anything hurts." is on every R8.1 exercise coach before and during
a session and on every pane screen (`test_r81_review_safety.py`, 43); the walk and sit to stand say
"Practice, not a clinical test." The partner is never tracked, kept or shown: every other body is
the frozen `NOT_YOU` state with no number (H's tests through the real `live()`), the partner
session draws no body lines, and only his one tally is kept (row 5). Another person in view pauses
the meal count, for the target `all` and `me` (H's tests). Nothing visual leaves the phone: the body
lines keep the newest points in the page's memory only, and the browser test finds no coordinate in
any request, beacon, socket or storage (kept, passing); the twenty modules stay inside the R7 guard
(no network, storage, page or camera; geometry the only import). The pane writes text only (no
`innerHTML`); a recording is PUT as `{kind, angles}` only and the server takes joint angles only
(at most 3,000 rows of 16), sealed. Every coach route is behind `require_auth` and the per-owner
write limit. No new secret, key, vendor SDK or outside call.

## 2. Contract lines

`I0-SEAMS.md` v8.1.1: S20 `scaled(points, aspect)`; S7 and S8 `RoutineStore.listing`, `ids`,
`export`, `delete_all` and Privacy's fourth row `coach_routines`.

## 3. The guide and the Book

The guide v8.1.4: C89, C91 to C95, 6.6, the data table and section 10 follow rows 1 to 7 (no more
"the angles skew on an upright phone" or "a recording has no delete"). The Book: 11 pages and 2
narrations cited code the fixes changed; each was read against the change and its untrue sentences
fixed (C89, C91, C92, C93, C94, C95, the coach module, the planned chapter; narrations
`module_coach`, `story_planned`) before stamping; C02, C87 and the Firestore page still read true
and were restamped as they are. No stamp was refused.

## 4. The one final check pass (head after the fixes)

Run once, on Python 3.12, after the fixes (head `8fe3c53c9` for the suite).

| Check | Result |
|---|---|
| Unit suite, whole, with coverage (`/tmp/venv-12`, under the heavy lock, head `8fe3c53c9`: the fixes plus R8's three approved test fixes and its two restamped pages, `r8-review` @ `41fc2774e`) | **22,303 passed, 0 failed, 174 skipped** (39 min 34 s) |
| Coverage (`--cov=jarvis`) | **95.14 %** of 112,993 statements; `scripts/coverage_floor.py`: floor 95 %, passes; ECC target 80 % |
| `ruff check src tests evals` | clean; `ruff format --check` on every changed Python file: clean |
| `mypy src` | 1 error, the baseline (`memory/redis_store.py:67`), nothing new |
| Mock evals (`evals/run_all_mock.py`) | First run: one gated case red, r6_3's card pin (row 13, fixed). Again at `138795f25`: **ALL MOCK EVALS: PASS**, 52 suites; R8.1's four gated: strength 9 of 9, flow 7 of 7, dynamic 8 of 8, care 9 of 9, each suite's negative controls failing it as they must; r8 41 of 41; r6_3 30 of 30 |
| Book (`pages --check`, `--narration-check`, strict) | **183 pages, 28 narrations, 0 problems**; `python -m jarvis.buildbook.gen --check`: R8.1, two builds byte-identical |
| `scripts/arch_coverage.py`, `scripts/check_doc_versions.py` | OK (73 packages and modules, 172 console modules, 142 collections); all 36 documents versioned |
| R8.1 browser file (`JARVIS_BROWSER_TESTS=1`, `/tmp/venv-c`, `tests/browser/test_r81_workout_pane.py`, the visual gate with `JARVIS_SHOTS_DIR` set) | **27 passed** (1 min 34 s), the review's four `test_review_*` among them |
| Screens | the gate's 14 screens (390 × 844 and 1920 × 1080, Night and Day) looked at: the picker, a session with body lines, paused, the warm-up, the walk's course, tai chi's record card with "A recording stops at 5 minutes." before Record it now. The fixes change no layout, so `screens/r81-i1/` stand as committed |

## 5. Left for the owner and the Workshop

1. **On the real tripod phone**, upright: Check my position, then one squat set, one plank and one
   handstand with a wall; the coaches now read the frame's shape, and a real upright phone is the
   last proof (the synthetic tests draw the same scene through both frames).
2. **Recordings**: Privacy → Health and fitness → Your recorded routines lists, downloads and
   deletes them (the passkey); recording again replaces one.
3. **Partner stretch**: stand (or lie) alone in view first, within 20 seconds of the tap; your
   partner comes in after (row 10).

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v8.1.1 | 30 Nov 2026, 19:25 IST | R8.1 | First edition: 13 findings (4 HIGH, 2 MEDIUM, 7 LOW; 9 fixed, each with a test), the four must-fix items, the contract lines, the guide and Book restamps, the final check pass | 🛠 Mark XXVI |
