Version v9.1.3 · 2 Dec 2026, 10:45 IST · Release R9.1 · Status: Approved · Owner: 🛠 Mark XXVIII

# R9.1 — Your kitchen camera: the plan

**Release:** R9.1 "Your kitchen camera" (`v9.1.0`): the six rows that need a camera fixed over the kitchen counter, read on the home laptop like the home camera (ADR-49). Its own pull request, after R9 (live since 2 Dec 2026, 01:26 IST, `v9.0.0`, PR #51).

**Order and approval:** the owner's order (17 Nov 2026, reaffirmed 27 Nov) is calls → R5.2 → R8 → R8.1 → R9 → **R9.1**. At R9's approval stop (1 Dec 2026, about 14:00 IST) he chose D1 option (b): a fixed RTSP/ONVIF camera over the counter, about ₹2,000, his purchase (not bought yet), read on the home laptop after R8's no-cloud check. **On 2 Dec 2026 (02:45 IST) he said: build now, proven on made-up footage, live proof after the camera is installed**, the way R8 proved the home camera before it arrived. This plan goes to him with four mockups and two questions (section 9); the build does not wait for his answers.

**Layers:** 1 (Camera → Kitchen gains a "Kitchen camera" section; the boil-over banner; Helpers → Kitchen gains tiffin lists and what the camera looks for in a recipe's steps), 2 (on the home laptop: `measure` ported to Python, `objects` installed there), 3 (the registry's six kitchen use cases offered; sessions), 5 (the six kitchen coaches, fixed rules), 6 (the home bridge: a second camera stream, the kitchen set-up page on the laptop, the no-cloud gate), 7 (lists and step tags sealed; tallies in `coach_results`; set-ups on the laptop only), 8 (the boil-over warning spoken and pushed; the batter's brief line). Cross-cutting: privacy, safety, evals on made-up footage. **Skill:** Health & Wellbeing (ADR-20's 11th skill). **Phase:** 5 (home and camera).

**Sources read for this plan (2 Dec 2026):** the workbook `JARVIS_Requirements_Complete_v13.1.14.xlsx` (sheet Requirements rows 243, 244, 246, 249, 257, 259 and 400; sheets "Vision use cases" and "Cameras"); the Architecture Design Document v9.0.1 (kept privately; chapters 02, 03, 08, 11 and 12); `docs/plans/r9-kitchen.md` v9.0.2 (sections 2.2, 3, 4.2, 4.3, 6, 7.4, 8), `docs/plans/r8-vision.md` v8.0.4 (4.5, 4.5a, 4.6, 4.8), `docs/plans/r9-integration/` (I0-SEAMS, ROWS, BOOK-LIST, I1-NOTES), `docs/plans/r8-integration/I1-NOTES.md`; the code in `src/jarvis/homebridge/homevision.py`, `camcheck.py`, `local_page.py`, `registry.py`, `src/jarvis/coach/home/*.py` (`__init__`, `engines`, `runtime`, `identify`, `posture`, `seated`), `src/jarvis/camera/spots.py`, `health.py`, `src/jarvis/coach/usecases.py`, `live.py`, `store.py`, `privacy.py`, `sources.py`, `src/jarvis/home/ports.py`, `kit.py`, `src/jarvis/api/r8_wiring.py`, `src/jarvis/api/static/console-vision-r9.js`, `console-voice-safety.js`, `console-coach-kitchen.js`, `console-coach-desk.js`, `console-camera-setup.js`, `src/jarvis/helpers/kitchen/models.py`, `src/jarvis/voice/commands.py`, `src/jarvis/alerts.py`, `src/jarvis/notify/ports.py`, `src/jarvis/webpush/service.py`, `src/jarvis/buildbook/**` (card ids), `deploy/home/*`, `tests/test_r8_j_homevision.py`, `tests/test_r8_not_medical.py`, `evals/r9/*.py`, `evals/r8_1/*.py`.

---

## 1. What you get (in plain words)

**A kitchen camera that helps, on your home laptop.** The camera you are buying watches your counter and stove. Its pictures are looked at on the home laptop only, and only inside the spots you mark once (your tiffin box, its clips, your prep bowls, the batter jar, the pot's rim). It never follows people, never records, and is not an alarm camera. It looks only while a kitchen coach you started is running.

- **Tiffin check (row 243).** You keep a packing list (rice, dal, curd, a spoon …). Put the packed box on its spot and say "Jarvis, check the tiffin": JARVIS says which compartment or spot looks empty. It checks that each place holds something, not what it is; when it isn't sure, it asks you to look.
- **Lid clips (row 259).** After you close the box, it checks each clip you marked: shut, open, or "please look at clip 3".
- **Prep checklist (row 244).** Pick a saved recipe; its ingredients appear as a list. As each prepped bowl fills on its spot, its ingredient ticks. Your ticks always win; the time it took is kept.
- **Boil-over watch (row 249).** While the pot boils, JARVIS watches its rim for rising foam and says **"Your pot may boil over. Check the stove."** aloud, **even with Voice off**, on the screen you started it from, and sends the same line to your phone. **This is an extra warning only. It is not a fire or gas detector.** JARVIS never touches the stove.
- **Batter rise (row 257).** Overnight, it checks the dosa or idli batter's jar every 5 minutes: how much it rose since you set it, the bubbles, and the trend. "Batter: up 85 % in 9 hours" is in your morning brief.
- **Cooking steps (row 246, research-grade, built last).** A saved recipe's steps one at a time. If watching the pot is reliable enough on the tests, the next step comes when the camera sees the last one done; if not, it goes step by step when you say "Jarvis, next", and says so.

**Privacy.** No picture leaves the laptop. You mark your spots once on a still picture shown only on the laptop's own screen; the picture is never saved. What is kept: counts, times, shares and fixed labels (compartment 2: missing; clip 3: open; rise 85 %). Your lists are sealed; your marks stay on the laptop. Privacy lists them all, with export and delete.

**What it costs.** ₹0 a month: everything runs on your laptop with fixed rules, no AI call, no new account or key. The camera is your one-time purchase (about ₹2,000).

**What you do.** Buy and fix the camera, run "Check a camera", mark your spots once on the laptop, then start a coach from Camera → Kitchen (section 10).

---

## 2. The rows and their acceptance tests

From the plan of record (`docs/plans/r9-kitchen.md` 2.2) and the workbook's exit checks (v13.1.14, copied verbatim into `docs/plans/r9-1-integration/ROWS.md` at I0); where the workbook asks more, it wins. CI proves each on made-up footage (section 8); the owner's kitchen is the live proof, after the camera is installed (section 10).

| Row | Feature | Use case (mode) | Tasks on the laptop | Acceptance test |
|---|---|---|---|---|
| 243 | Tiffin or lunchbox packing check | `tiffin` (a check on his tap) | `measure` (fill in each compartment and beside spot), `objects` (a spoon, fork, bottle or fruit beside the box) | **Missing-item recall** ≥ 90 % against the packing list he sets; **false rejection** ≤ 5 % on complete fixtures (a complete box called incomplete); "unsure" ≤ 10 % on clean fixtures and always asks him; a box off its spot gives no verdict |
| 244 | Visual ingredient preparation checklist | `prep` (live, 1 a second) | `measure` (his prep spots), `objects` (the few foods the model knows) | **Visible ingredient recall** ≥ 90 % of a saved recipe's ingredients given a prep spot or an object name; **checklist correction rate** counted (his ticks and unticks); **completion time** kept |
| 246 | Visual cooking-step guidance (research-grade; built last) | `cook-steps` (live, 2 a second) | `measure` (the pot box, prep spots) | **Step event F1** ≥ 0.8 on fixtures; **prompt timing** ≤ 5 s from the event to the step on screen; **safety misclassification** 0 on fixtures (a boil-over never read as a step; no prompt says food is done or safe); else it ships voice-guided ("Jarvis, next") and says so (D11) |
| 249 | Boil-over early warning (an extra warning only, never a fire or gas detector) | `boil-over` (live, 2 a second) | `measure` (the rim box: foam line, white share, motion) | **Pre-overflow warning recall** ≥ 90 % on synthetic pots (warned ≥ 2 s before the foam reaches the rim); **false alerts** ≤ 1 per 30-minute synthetic meal (steam, rolling boil, stirring, lid on and off, light flicker); **always spoken**, even with Voice off (its line in ADR-70's list); "This is an extra warning only. It is not a fire or gas detector." in every session's first view and start card |
| 257 | Dosa or idli batter fermentation check | `batter` (a check every 5 minutes) | `measure` (level in the jar, bubble spots) | **Rise** within 10 % of the marked jar's height; **bubble-event precision** ≥ 0.8; **trend repeatability:** the same frames give the same trend, to the last digit |
| 259 | Tiffin lid-latch check | `latch` (a check on his tap) | `measure` (each marked clip spot against his shut and open references) | **Unlatched-clip recall** ≥ 95 %; **human verification** asked whenever unsure, and the asked rate reported |

No row is added, moved or declined. Row 175's camera half stays with R9's phone (the fridge photo); R10's medicine-station rows (279, 280) may reuse this camera path later.

---

## 3. Decisions (safe defaults: each applies unless the owner answers otherwise)

| # | Question | Default |
|---|---|---|
| D1 | Where the kitchen camera's pictures are looked at | **On the home laptop, in the home kit's bridge** (Python: OpenCV's FFmpeg reader, NumPy, MediaPipe), as a **second runtime** of R8's home vision plugin beside the home camera's (one runtime per camera, at most two). The kitchen camera is **coach-only**: never added to Frigate (no alarm, no recording, no detection), and the bridge is its only reader |
| D2 | The tasks on the laptop | **`measure`** is ported to Python (`src/jarvis/coach/home/measure.py`, NumPy, the same numbers as `console-vision-r9.js` on the same arrays) and gains four laptop modes (`fill`, `motion`, `blobs`, `edges`); **`objects`** runs there on R13's already-licensed SSD-MobileNet v1 through `onnxruntime` (MIT, hash-locked in the bridge image), the same pinned file as the browser's (amends ADR-57; R8's activity and BP-posture coaches gain it too); **`text` is not ported** (a camera over the counter can't read a packet; prep uses spots and objects). Every kitchen coach still works without `objects` |
| D3 | **Where he marks the spots** (**answered 2 Dec 2026: on the home laptop only**) | **The laptop's own page**, `http://localhost:8098/kitchen` (the Faces page's server and sign-in code): "Take a still" shows one frame from the kitchen camera on the laptop's screen only, held in memory, never written or sent; his taps are kept on the laptop as numbers. The console shows each set-up as counts ("Tiffin box 1: 3 compartments, 2 clips"). **Alternative (b):** the same page from his phone on the home Wi-Fi (the page also listens on the home network, same sign-in); the picture still never leaves the home, but the bridge's page is reachable by every device on his Wi-Fi |
| D4 | The no-cloud gate | The kitchen camera's coaches start only after "Check a camera" passed **both** stages for its address; the pass is now kept on the laptop (`camcheck` writes it), and the plugin says "the kitchen camera hasn't passed the no-cloud check yet" until then |
| D5 | Which stream | The **sub-stream** (set to 10 frames a second once in the camera's app); a clip spot smaller than 24 × 24 pixels is refused at set-up with "too small in the picture: bring the box closer or use the main stream" (`KITCHEN_RTSP_URL` may then name the main stream) |
| D6 | When it looks | **Only in a session he starts** (Camera → Kitchen → Kitchen camera, or a local phrase: "Jarvis, check the tiffin", "Jarvis, watch the pot"), each with an end: tiffin and lid clips one check (3 looks, about 2 s); prep 1 hour; boil-over 2 hours ("Keep watching" adds an hour); batter 16 hours; cooking steps 2 hours. No session: the stream is closed. "Jarvis, cameras off" ends every session at once |
| D7 | **Where the boil-over warning is spoken** | **Both:** (1) the open Kitchen camera screen (his phone in the kitchen, or the laptop's console) says it aloud through `console-voice-safety.js` even with Voice off, repeating every 20 s while it lasts (at most 3 times), with a red banner and Dismiss; and (2) **every warning is also pushed to his phone** as an urgent alert (Web Push to the R7 app or Chrome; Telegram's urgent bucket when paired). **Why:** the laptop that reads the camera is usually not in the kitchen and has no voice of its own; a phone screen can lock and a tab can be closed, so the push needs no open screen; both cost ₹0. Never silent; never the stove |
| D8 | A boil-over session needs a speaking screen | "Watch the pot" starts only from an open screen, which keeps itself awake (Screen Wake Lock) and polls every 2 s; if the laptop's views stop for 10 s it says "I can't see the pot now. Please watch it yourself." (a safety line, even with Voice off); the push still goes with every warning |
| D9 | Rates and CPU | Boil-over and cooking steps 2 looks a second; prep 1; tiffin, clips and batter 3 looks per check (batter every 5 minutes, the stream closed between). The kitchen's share ≤ 15 % of one laptop core while a session runs (section 4.10) |
| D10 | What the tiffin check claims | That each compartment or spot **holds something**, never what it is ("compartment 2 looks empty", never "the dal is missing" unless his list names compartment 2 dal); unsure asks him |
| D11 | Cooking steps: the gate | The join runs `evals/r9_1/cook_steps.py`: visual step-watching ships only if step-event F1 ≥ 0.8, every prompt ≤ 5 s and 0 safety misclassifications on the fixtures (`src/jarvis/coach/home/cook_steps.py:VISUAL`, held equal to the eval by a test). Otherwise, and always when he picks it, the steps are voice-guided and the screen says "Watching the pot isn't reliable enough yet, so I go step by step when you say 'Jarvis, next'." Cooking steps always run with boil-over watch on the same pot |
| D12 | What is kept, and whose | Tallies go to `coach_results` as **his** ("me": the kitchen camera follows no one; no pose, no face matching on it), 90 days like every coach result. Tiffin lists, prep plans and step tags are sealed under `kitchen` (`kitchen_camera/{uid}`); set-ups stay on the laptop until he forgets them |
| D13 | **Mockups** (**answered 2 Dec 2026: all four approved**) | The four screens of section 9, on `r9-1-mockups` @ `a89e52f`; E builds exactly from them |
| D14 | The brief and nudges | One line in the morning brief's kitchen line when a batter session ran in the last 12 hours; no new nudge |
| D15 | **R9's amber chips** (found by the mockup work; **answered 2 Dec 2026: fix it in R9.1**) | `console-coach-kitchen.js` builds its amber chips with a CSS class instead of `data-status`, so they show uncoloured in the live R9 Kitchen pane; builder E fixes it with a test, in this pull request |

---

## 4. Architecture

### 4.1 Where it fits

```
 L1  Camera → Kitchen: + "Kitchen camera" section (sessions, six coaches, results, boil-over banner)   no new tab
      │ Helpers → Kitchen: + Tiffin lists, + "What the camera looks for" per recipe step
 L3  registry: tiffin prep cook-steps boil-over batter latch offered (source home, spot kitchen)
      │ cloud: kitchen_camera/{uid} (lists, plans, tags, sessions) → CoachState.kitchen (numbers only)
 L6  home laptop: homevision plugin ── runtime 1: home camera (pose, objects) · runtime 2: KITCHEN camera
      │   RTSP sub-stream → one frame → measure in his marked regions (+ objects) → kitchen rules → views, tallies
      │   localhost:8098/kitchen: a still on the laptop's screen only → his marks (kept on the laptop)
 L7  coach_results (sealed `coach`, who "me") · kitchen_camera (sealed `kitchen`) · /data/kitchen_setups.json (laptop)
 L8  boil-over: the open screen speaks (ADR-70 list) + urgent push (Web Push, Telegram) · batter line in the brief
```

### 4.2 How home vision works today (read from the code)

- **Where frames are read:** in the home kit's bridge container on the laptop (WSL), by `src/jarvis/homebridge/homevision.py`, which builds **one** `HomeRuntime` (`src/jarvis/coach/home/runtime.py`) from `HOMEVISION_RTSP_URL` and `HOMEVISION_CAMERA` in `bridge.env`. **Python, not the console's JS engine:** `OpenCvSource` (OpenCV's FFmpeg reader; `rtsp://` to a private-range IP only; frames between looks grabbed and dropped; one RGB frame per look), `MediaPipePose` (Python MediaPipe, the pinned lite/full files), `MediaPipeObjects` (loads nothing: EfficientDet-Lite0's licence is unread, ADR-57), all in `engines.py`; `quality_of` with OpenCV.
- **One step:** frame → `_look` on a worker thread (pose and objects only; the only code that touches the frame) → a `Look` of points, boxes and labels → each switched-on home use case's `on_result`/`summary` per body (`jarvis.coach.home.REGISTRY`: posture, activity, seated, bp-posture) → `CoachReport` (views and tallies only, checked by `clean_view`, `clean_tally`, `GEOMETRY` and `needles`) → the bridge's signed event channel → the cloud's `HomeLive` (`src/jarvis/coach/live.py`): views in memory for 120 s (`GET /v1/coach/live?use=`, the Desk pane polls every 5 s), tallies kept through `CoachStore.keep` (a body with `who` "" becomes a "Guest N").
- **Switches:** the cloud pushes `CoachState` (`src/jarvis/home/ports.py`): `uses` per home camera, the target, `all_off`, `me`. `wanted_of` (`src/jarvis/api/r8_wiring.py`) gives every home camera whose spot is `desk` all four desk coaches, filtered by `home_uses` (camera off, room off or "never" → none). "Cameras off" sets `all_off`: the runtime's stop event ends a waiting read within one frame and closes the stream and models. It never touches Frigate or the alarm.
- **The no-cloud check** (`camcheck.py`, row 377) is an owner step; its first-stage pass is kept in memory only, and nothing stops a camera that never passed from being read.
- **A second camera stream (G41):** there is none. One runtime, one `HeartbeatParts.homevision`; home cameras appear in Camera → Cameras only from R3's camera settings (the alarm's cameras, `_home_cameras`) and their health from Frigate's stats in the heartbeat (`_home_seen`).

### 4.3 The second stream and the kitchen spot (G41, G75; builder F)

- **Two runtimes:** `homevision.py` builds the home camera's runtime as today and, when `KITCHEN_RTSP_URL` and `KITCHEN_CAMERA` are set, a second `HomeRuntime` with its own `OpenCvSource`, **no pose engine and no face matching**, the laptop's `measure` and `objects` engines, and the kitchen rules. Each has its own stop event, so "cameras off" stops both within one frame. The kitchen camera is not in Frigate, so G41's "one stream for two readers" does not arise for it (its only reader is the bridge); G41 stays open for the home camera.
- **Heartbeat:** `HomeVisionPart` gains `camera` and `setups` (numbers only: kind, slot, how many parts, too-small flags); `HeartbeatParts.homevisions` (at most 2) beside the old `homevision` (an older kit still reports). The cloud lists the kitchen camera in Camera → Cameras from it (`_home_cameras` + the homevision cameras) and Vitals' health line from it ("Kitchen camera: seen 2 min ago, 2 frames a second").
- **The kitchen spot (G75):** `src/jarvis/camera/spots.py`: `Spot` and `COACH_SPOTS` gain `kitchen`; `Camera` gains `coach: bool = True` (old documents read unchanged; R8's desk cameras keep running), and a camera set to `kitchen` is saved with `coach` False until he taps **Allow the kitchen coaches** in Camera → Cameras (its own coach switch). `why_off`, rooms and "never" apply unchanged: a kitchen camera in a room marked never can't run a coach, and its set-up still is refused too.
- **What runs:** `wanted_of` gains the kitchen: each kitchen camera that may look, with `coach` on, gets the uses of his running kitchen sessions (at most 4, `MAX_HOME_USES`). `CoachState` gains `allowed` (home cameras that may look now, for the set-up still) and `kitchen` (each session: use, slot 1..5, the expected compartment and spot numbers, the COCO labels expected beside the box, the step events, `once`, `until`; numbers and fixed labels only; **his words never go to the laptop**), and `forget_rev` (Privacy's delete).
- **The runtime (I0, S3):** split first (it is 746 lines: `Tracker`, the cleaners and `needles` move to `report.py`, re-exported); then: `_ready` waits only for the engines the wanted use cases need (today it waits for pose, so a kitchen camera would never look); a use case may ask for measure regions (`measure_asks(state, setup)`: as built the regions come from his set-up, which rides on the Results; with `state` alone a check's first look would measure nothing), checks (`once`: 3 looks 0.7 s apart, then its tally and the end), interval looks (`every_s`, the stream closed between), a tally interval (`tally_every_s`) and a view refresh (`view_every_s`); a view a use case marks urgent (its line in the safety list) goes up at once, outside the view pacing, at most one in 10 s; a use case with no `pose` reports `who` "me" (today it would be kept as a guest); each Result carries its session's part and the laptop's set-up for its slot as `setup` (ADR-56's channel, in Python).

### 4.4 The tasks on the laptop (D2; builder F)

| Task | Today on the laptop | R9.1 | File |
|---|---|---|---|
| `measure` | none (the browser's is JS, `console-vision-r9.js`) | Python port of `mean`, `level`, `area` (`bands` too, for parity), plus `fill` (ΔE of the mean and the grey spread against an empty reference), `motion` (mean change against the last look's signature), `blobs` (small spots, 2–12 px across, appearing or vanishing between looks), `edges` (edge strength and an 8-bin direction histogram, for clips). Numbers only; regions in 0..1 of the frame | `src/jarvis/coach/home/measure.py` (new) |
| `objects` | "not installed" (ADR-57) | SSD-MobileNet v1 int8 (`r13-1`, MIT and Apache-2.0, SHA-256 pinned) through `onnxruntime` (MIT, hash-locked), COCO ids mapped to `OBJECT_LABELS` as the browser does; R8's home rules get it too | `src/jarvis/coach/home/objects_onnx.py` (new); `engines.py` unchanged; `deploy/home/bridge-requirements.txt`, `deploy/home/models/MODELS.txt` |
| `text` | none | not ported (D2) | — |

**The signature rule:** `motion` and `blobs` need the last look. The measure engine keeps, per session and region, one grey copy of at most 32 × 32 numbers until the next look (at most 10 s), in memory only, never reported, written or logged, dropped at a session's end or "cameras off". A test proves it is never in a report, a log line or the data folder.

### 4.5 Set-ups on the laptop (D3; builder F)

- **The page:** `src/jarvis/homebridge/kitchen_page.py` (new) adds `/kitchen` to the laptop's local app (`local_page.py`: 127.0.0.1:8098, the Faces sign-in code, the CSRF token, the Host check, no remote anything, never cached). It reuses the console's colours and fonts (Night and Day) in its own `static/kitchen.{html,js,css}`.
- **The still:** "Take a still" asks the kitchen runtime for one frame (refused when "cameras off", the camera is off, its room is off or never, or the no-cloud gate isn't passed), sends it to this page as one JPEG held in memory, and drops it after Save, Cancel or 10 minutes. Never written, logged, sent to the cloud or put in an event (a test scans the outbox, the logs and the data folder).
- **What he marks** (drags and taps, in 0..1 of the frame): a **tiffin box** (its outline on its counter spot, up to 8 compartments, up to 4 beside spots: taken with the box empty and open), its **clips** (up to 6, on a still with every clip shut, then one with them open), up to 8 **prep spots**, a **pot** (its rim box, with the pot on the burner; optional lid-on still), a **batter jar** (its box; taps on its bottom, the batter's level now and its top). Up to 5 boxes, 3 pots, 3 jars, each a numbered slot.
- **What is kept:** `/data/kitchen_setups.json` (mode 0600, like `camcheck`'s login book): each region's box and its reference numbers (mean Lab, grey spread, edge histogram); never pixels. The heartbeat carries only the counts. Privacy's "Forget" bumps `forget_rev`, and the laptop deletes the file.

### 4.6 The six coaches (fixed rules, no AI call; builders G and H)

Each is a `HomeUseCase` in `src/jarvis/coach/home/<id>.py` (kit-safe: standard library and Pydantic; NumPy only inside `measure.py`), with fixed thresholds tuned on the fixtures. Views use the fixed widgets (`checklist`, `big`, `line`, `bar`, `paused`, `tip`) with slot numbers (`c1`…`c8`, `b1`…`b4`, `k1`…`k6`, `s1`…`s8`); the pane names them from his list. Tallies: counts, scores, shares and fixed labels only.

- **`tiffin` (243, G):** a check on his tap with a list tied to a box slot. First: is the box on its spot (**as built** there is no outline ΔE ≤ 12 test, which can't work on a packed box whose food changes the outline's mean: the box's **ring**, the strips of its outline outside the compartments, measured with `mean`, says so when its strips disagree by ΔE 10 or more, and also gives the light's change since he marked it, taken out of every place; off its spot: "Put the box on its spot.", no verdict, every place kept as unsure). Each expected compartment or beside spot: fill score = ΔE(mean, empty) + 0.5 × |spread − empty spread|, worked out by the rule from `mean`'s l, a, b and spread (**not** the laptop's `fill` mode, which can't take the light out); **filled ≥ 12, empty ≤ 6, unsure between**; majority of 3 looks. A beside item with an object name (spoon, fork, bottle; fruit = banana, apple or orange) counts when `objects` finds it inside that spot (score ≥ 0.5 in 2 of 3 looks), else by its fill score. Unsure → "Please look at compartment 2." (It's there / It's missing), counted. Tally `{items, missing, unsure, confirmed}` (`unsure` new).
- **`latch` (259, G):** a check on a box slot with clips. Each clip's look against its two references (shut, open) by a distance over mean Lab, edge strength and direction histogram: **shut when d(shut) ≤ 0.6 × d(open), open when d(open) ≤ 0.6 × d(shut), else unsure** (as built, from `mean` and `edges`: shut also needs d(shut) ≤ 0.8, open d(open) ≤ 2, and with no open look marked a clip is open at d(shut) ≥ 2.5; a light, blur or steam change that explains at least two clips is taken out first) → "Please look at clip 3." (It's shut / It's open). Tally `{clips, open, unsure, asked}` (`unsure` new).
- **`prep` (244, G):** he picks a saved recipe (R11's `helpers.kitchen` recipes); the console gives its first 8 ingredients prep spots 1–8 in order (he can change them); an ingredient named banana, apple, orange, broccoli or carrot also ticks when `objects` finds it inside any of his prep spots; the rest he ticks. 1 look a second; a spot filled (as built: the tiffin's score from `mean` against its empty bowl, **filled at 8**, and changed since the session's first look, so a bowl full before he starts waits for his tick) for 3 looks in a row ticks its ingredient (a tick stays: the bowl may go into the pot). His ticks and unticks win and count as corrections; done when all are ticked or he taps Done. Tally `{needed, seen, corrected, minutes}`. Registry: `prep`'s tasks become `objects measure`.
- **`boil-over` (249, H):** a pot slot; 2 looks a second **inside the rim box only**: the foam line, the white share in the rim band (**with sharp edges**, so steam's soft haze doesn't count) and motion there. The first 20 s are the baseline. **As built** (`level` keeps reading the pot's own dark wall, the strongest line in the rim box, until the foam is past it): the rim box is cut into **six lightness bands** (`mean`) from inside the pot to the rim, each against its own baseline less the least-risen band (steam, a light switched on and the camera's exposure lift every band), and the foam line is the bands lifted one after another from the bottom; the white share is `bands`' white and cream. **Warn when** the foam line reaches **4 of the 6 bands** (not `level ≥ 0.85`, which left a fast pot about 1 s) and rose over the last 3 looks, **or** the white share is ≥ baseline + 0.25 and rose over 3 looks with motion, sharp edges (`edges`) and foam at the bottom. Then: an urgent view with the safety line "Your pot may boil over. Check the stove." (S12); a new warning only after 30 s clear. The lid-on reference matched → "Lid on: I can't see inside the pot." (paused; said with Voice on only). "This is an extra warning only. It is not a fire or gas detector." is in **every** view (as built; so the first view of every session always has it). Views refresh every **4 s** (as built; 3 s would use the runtime's 20 views a minute alone and leave cooking steps no room; still inside the screen's 10 s lost-camera watchdog). Tally `{warnings, minutes, dismissed}` (`dismissed` new: his "Not boiling over" taps, the live false-alert count). **No kitchen module may call a home device's service** (a test: the stove is never controlled).
- **`batter` (257, H):** a jar slot; a check every 5 minutes (3 looks 1 s apart, then the stream closes) for up to 16 hours. The batter's top line (`level` between his bottom and top marks; a look with `sure` < 0.5 is skipped), **rise = (level − start) / (start − bottom), 0–300 %** (as built, `start` is the session's first sure reading, not his set-up mark, so a jar filled to another height tonight reads right); bubble events = `blobs` appearing or vanishing between the 3 looks in the band just under the top line; trend = rise per hour (least squares over the last 2 hours). "Your batter has doubled." with Voice on when the rise reaches his target (100 % by default, 50–200). Lightness only, so the camera's grey night picture works. Tally every hour and at the end: `{rise, bubbles, hours, per_hour}` (`rise` widened to 0–300, `per_hour` new). The brief's kitchen line reads the newest one (D14).
- **`cook-steps` (246, H, last):** a saved recipe whose steps he tagged once (Helpers → Kitchen → the recipe → "What the camera looks for"): each step one event from a fixed list: `added` (as built **without the prep spots**: a cooking-steps session gets only its pot's set-up, so the pot's mean colour moves ΔE ≥ 4 from the step's start and settles, ≤ 1.5 look to look, for 1 s), `stirring` (motion in the pot box for ≥ 5 s, in at most 2 of its quarters: a ladle is in one place), `boiling` (rim-band motion for ≥ 10 s with the pot moving in 3 or more quarters, **with no boil-over warning**; while the rim band brightens with foam no step is taken), `lid_on`, `lid_off`, `none` (voice only). It always runs with boil-over watch on the same pot. When step k's event is seen, step k + 1 is shown (and said with Voice on); "Jarvis, next", "back" and "repeat the step" always work (local phrases). Its words are his recipe's own and a fixed list that never says food is done or safe, or tells him to leave the stove. Gate and fallback: D11. Tally `{steps, done, prompts, voice_only}`.

### 4.7 The boil-over warning's path (D7, D8; builder H, screens by E)

```
laptop: boil_over rule → urgent view (safety line) ─signed event─▶ cloud HomeLive (view in memory)
   ├─▶ BoilAlert (src/jarvis/coach/kitchen/boil_alert.py): one urgent alert per event, kind `kitchen_boil_over`
   │     → NotifyService → Web Push (R7 app / Chrome, opens Camera → Kitchen) + Telegram's urgent bucket
   └─▶ open Kitchen camera screen polls GET /v1/kitchen/camera/live every 2 s → banner + speak() (even Voice off)
        no boil-over view for 10 s → "I can't see the pot now. Please watch it yourself." (also a safety line)
```

Expected delay: about 1 s on the laptop (2 looks a second), under 1 s for the signed event, up to 2 s for the poll; the push in a few seconds. If the home internet, the laptop or the bridge is down, no warning can come: the screen's watchdog says so within 10 s.

### 4.8 The cloud: lists, sessions, routes (I0; services by G and H)

- **Store:** `{prefix}kitchen_camera/{uid}`, sealed under R11's **`kitchen`** purpose, AAD `kitchen_camera/{uid}/v1`: up to 5 tiffin lists (up to 12 items: a name from the fixed list (rice, chapati, dal, sabzi, curry, curd, salad, fruit, sweet, snack, pickle, spoon, fork, water bottle, napkin) or his words, ≤ 40 characters, each tied to compartment 1–8 or beside spot 1–4, the list tied to a box slot), prep plans (recipe id → spot numbers), step tags (recipe id → up to 10 events), and the running sessions (`rev`). His words are data, never instructions.
- **Routes** (`src/jarvis/api/kitchen_camera.py`, new): `GET /v1/kitchen/camera` (the camera, its switches and health, the set-ups' counts from the heartbeat, lists, sessions); `GET /v1/kitchen/camera/live` (every running kitchen session's newest view, one call); `POST /v1/kitchen/camera/sessions` (start: use, slot, list or recipe), `DELETE /v1/kitchen/camera/sessions/{use}` (stop); `PUT /v1/kitchen/camera/lists/{n}`, `DELETE …/lists/{n}`; `PUT /v1/kitchen/camera/steps/{recipe}`; `POST /v1/kitchen/camera/answer` (his answer to "unsure"); `POST /v1/kitchen/camera/dismiss` (boil-over). Every change pushes the coach part at once (`HomeLive.push`).
- **Voice:** local phrases (no AI, work with the AI off): "check the tiffin", "check the clips", "watch the pot", "stop watching the pot", "next step", "go back a step", "repeat the step" (`src/jarvis/voice/commands.py` hints, `console-voice-commands.js` table). The single word "next" is understood after "Jarvis", never a hint. No phrase starts a look the console can't see stop: each opens the Kitchen camera section first.

### 4.9 Where he sees it (builder E, after the mockups)

- **Camera → Kitchen → Kitchen camera** (`console-coach-kitchen-camera.js`, new part loaded by `console-coach-kitchen.js`; split into `…-camera-run.js` if it nears 800 lines): the camera's state (watching, off and why, no-cloud not passed, laptop offline), "Set up on the home laptop: open localhost:8098/kitchen" with each set-up's counts, the six coaches each with Start or Check and a one-line state, the running sessions with Stop, results (the tiffin checklist with "Please look", the clips, the prep ticks, the batter's rise and trend as a small line chart from the session's views), the **boil-over banner** (red, full width, the line, Dismiss, the extra-warning words), and **Cooking steps** ("Step 3 of 6", the step's words, Back, Next, Repeat, "say 'Jarvis, next'"). Only the console's existing components, colours and fonts.
- **Helpers → Kitchen** (`console-helpers-kitchen.js`, new sections only): **Tiffin lists** (items from the fixed list or his words, each to a compartment or beside spot) and, under each saved recipe, **What the camera looks for** (one event per step).
- **Privacy:** "Your kitchen camera lists" (lists, plans, tags: count, export as JSON, delete with the passkey) and "Kitchen set-ups on the home laptop" (the counts; Forget). Kitchen tallies are in "Your coach results" (`coach_me`).
- **Brief:** "Batter: up 85 % in 9 hours." (D14).

### 4.10 CPU and cost budget

| Session | Looks | Work per look on the laptop (i7-10750H) | Share of one core |
|---|---|---|---|
| none | stream closed | — | 0 |
| tiffin, lid clips | 3 looks once | measure in ≤ 14 regions (< 10 ms), objects once (about 40 ms) | a moment |
| prep | 1 a second | 8 spots (< 10 ms), objects (about 40 ms) | ≤ 8 % |
| boil-over (+ cooking steps) | 2 a second | rim box and pot box (< 10 ms) | ≤ 5 %, plus decoding the 10 fps sub-stream (about 3 %) |
| batter | 3 looks every 5 minutes | < 10 ms | about 0 (stream closed between) |

The kitchen stays ≤ 15 % of one core while sessions run, beside the home camera's posture (≤ 10 %) and Frigate; each runtime's frames a second go to Vitals. Cloud: the 2-second poll is about 1,800 requests an hour while a live session's screen is open, inside Cloud Run's free tier; Firestore writes a few a session. **₹0 a month.**

---

## 5. ADRs and the ADD chapters R9.1 updates

**ADR-69** (the kitchen spot on the home laptop) becomes **Accepted** when the pull request merges. New ADRs in the Architecture Design Document's chapter 08 (kept privately), from the next free number (ADR-70 is the last):

| ADR | Decision | Status when the PR merges |
|---|---|---|
| ADR-71 | Kitchen set-ups are marked on the laptop's own page on a still shown only there, held in memory and never written or sent; the marks are kept on the laptop as numbers; the cloud sees counts (D3) | Accepted (or amended by his D3 answer) |
| ADR-72 | `measure` and `objects` also run on the home laptop (a Python port with parity tests; SSD-MobileNet v1 through `onnxruntime`); a ≤ 32 × 32 grey signature per region lives only until the next look (amends ADR-57) | Accepted |
| ADR-73 | The boil-over warning is spoken by the open screen even with Voice off and pushed to his phone as urgent with every warning; a lost camera is said aloud; a session needs a speaking screen; JARVIS never controls the stove (extends ADR-70) | Accepted |
| ADR-74 | One runtime per home camera (at most two); the kitchen camera is coach-only (never in Frigate), runs only in his sessions, and only after its no-cloud check passed (kept on the laptop); a no-pose use case's results are his ("me") | Accepted |

**Chapters updated by R9.1 (its ADD step, kept privately):** 02 (the kitchen camera, the second runtime, `onnxruntime` and the SSD file in the kit, the kitchen page on 8098), 03 (L1 the Kitchen camera section; L2 the laptop's `measure` and `objects`; L5 the six coaches; L6 the plugin and page; L8 the warning's path; components **C100** Kitchen camera on the home laptop, **C101** Tiffin, lid clips and prep, **C102** Boil-over, batter and cooking steps, **C103** The Kitchen camera section and the set-up page), 04 (`kitchen_camera`; set-ups on the laptop; two Privacy rows), 05 (the page's still; the push; untrusted list words), 06 (section 4.10, measured), 07 (`evals/r9_1`), 08 (ADR-69 accepted; ADR-71 to ADR-74; ADR-57 and ADR-70 amended), 10 (regenerated from the release's workbook), 11 (R9.1 built), 12 (G75 closed; G41's kitchen half; new gaps), 13.

---

## 6. Privacy and safety

1. **No picture leaves the laptop** (ADR-19, ADR-49): frames live inside one step; the set-up still only on the laptop's screen, in memory; R8's report checks (`clean_view`, `clean_tally`, `GEOMETRY`, `needles`) run on every kitchen report, and a test proves no frame, signature, region or box is in any report.
2. **Region-only looking** (the workbook's "crop to food/worktop", "region-of-interest image processing"): the rules use only what is inside his marked regions (the object model looks at the whole frame, and anything it finds outside them is dropped in the same step); the kitchen runtime runs no pose and no face matching, so no one in the kitchen is followed, named or kept.
3. **The camera door:** a look starts only from his session or his set-up; each camera and room has its off switch; a "never" room can't be used; "Jarvis, cameras off" ends every kitchen session within one frame and never disarms the alarm (ADR-54); the section shows "Kitchen camera: watching" while it looks.
4. **No-cloud first** (D4): the kitchen camera is read only after both stages of "Check a camera" passed; its password stays in `bridge.env` on the laptop.
5. **Sealed and deletable:** tallies under `coach` (his own results row), lists and tags under `kitchen`, set-ups on the laptop; Privacy counts, exports and deletes them (the passkey); 90 days for tallies.
6. **Boil-over is an extra warning only**, never a fire or gas detector (the words in every session); always spoken; pushed; JARVIS never controls the stove or any home device from a kitchen coach (a test).
7. **Not medical, not food safety:** the not-medical scan covers every new string (the kitchen words, the new console part, the laptop's page); nothing says food is safe, done or spoiled; the batter's rise is a measure, not a verdict.
8. **Untrusted words:** his list words and recipe steps are data, shown with `textContent`, never sent to the laptop, never instructions.

---

## 7. Build: one plan, one pull request

Branches from `main` (`50a268a`, `v9.0.0`). Every branch is pushed as soon as it has a commit. After I0, no two builders own the same file; a seam file changes only with a contract line in `docs/plans/r9-1-integration/I0-SEAMS.md`.

### 7.1 I0 seams (`r9-1-i0`)

| # | Seam | File(s) | Owner after I0 |
|---|---|---|---|
| S1 | Registry: the six entries final (prep `objects measure`; rates), the tally changes (tiffin and latch `unsure`, boil-over `dismissed`, batter `rise` 0–300 and `per_hour`), `KITCHEN_HOME_USES`; `waits` stays until I1 | `src/jarvis/coach/usecases.py` | I0 (frozen) |
| S2 | Home ports: `CoachState.allowed`, `.kitchen` (`KitchenPart`, numbers only), `.forget_rev`; `HomeVisionPart.camera`, `.setups`; `HeartbeatParts.homevisions` | `src/jarvis/home/ports.py` | I0 (frozen) |
| S3 | The runtime: the split (`report.py`), engines by need, `measure_asks(state, setup)`, `once`, `every_s`, `tally_every_s`, `view_every_s`, urgent views, `who` "me" without pose, `setup` on each Result; `HOME_USE_CASES` + the six; `REGISTRY` entries for six stub rules ("not built yet") | `src/jarvis/coach/home/runtime.py`, `report.py` (new), `src/jarvis/coach/home/__init__.py`; the stubs `tiffin.py`, `latch.py`, `prep.py`, `boil_over.py`, `batter.py`, `cook_steps.py` | I0 (frozen); the stubs G and H |
| S4 | Laptop measure (shell: the API, modes, the signature rule; "not installed" bodies) | `src/jarvis/coach/home/measure.py` (new) | F |
| S5 | Set-ups: the model, the 0600 store, the heartbeat summary | `src/jarvis/coach/home/setups.py` (new) | I0 model / F store |
| S6 | The kitchen page's routes (sign-in, CSRF, Host check reused; 501 bodies) and its one include line | `src/jarvis/homebridge/kitchen_page.py` (new), `src/jarvis/homebridge/local_page.py` | I0 / F |
| S7 | Camera spots: `kitchen` in `Spot` and `COACH_SPOTS`; `Camera.coach` | `src/jarvis/camera/spots.py` | I0 (frozen) |
| S8 | The cloud package: models, sealed store, ports (`Lists`, `PrepPlans`, `StepTags`, `Sessions`, `BoilAlert`), Privacy rows | `src/jarvis/coach/kitchen/__init__.py`, `models.py`, `store.py`, `ports.py`, `privacy.py` (new) | I0 (G and H fill services) |
| S9 | Routes of 4.8 | `src/jarvis/api/kitchen_camera.py` (new) | I0 |
| S10 | Wiring: `wanted_of` with the kitchen, the kitchen cameras in `_home_cameras` and `_home_seen`, the coach part's new fields, settings, version | `src/jarvis/api/r91_wiring.py` (new), `src/jarvis/config_coach.py` (as built: `KitchenCameraConfig`, `kitchen_camera_enabled`, a base of R9's `KitchenVisionConfig`; `config.py` is at its size guard), `src/jarvis/__init__.py` | I0, then I1 |
| S11 | Alert kind `kitchen_boil_over` (urgent; push opens Camera) | `src/jarvis/alerts.py`, `src/jarvis/notify/ports.py`, `src/jarvis/webpush/service.py` | I0 |
| S12 | The two safety lines in `SAFETY_LINES` (a contract line: "Your pot may boil over. Check the stove." and "I can't see the pot now. Please watch it yourself."); the kitchen words in Python, held equal to the JS list by a test | `src/jarvis/api/static/console-voice-safety.js`, `src/jarvis/coach/home/kitchen_words.py` (new) | I0 (frozen) |
| S13 | Console hooks: the Kitchen camera part's load line, `APP_ASSETS`, the local phrases | `src/jarvis/api/static/console-coach-kitchen.js`, `src/jarvis/api/console.py`, `src/jarvis/voice/commands.py`, `src/jarvis/api/static/console-voice-commands.js` | I0 |
| S14 | The not-medical scan widened (R9.1's words, the new part, the laptop's page; the R9 coach count) | `tests/test_r8_not_medical.py` | I0 |
| S15 | **Version 9.0.0 → 9.1.0**, every pin first (`grep -rnE '__version__ ==\|"version"\] ==\|release\.version' tests`, 12 places; as built **26**: the 12 below and 14 more, I0-SEAMS.md lists them): `tests/test_about.py:27`, `test_r7_seams.py:111`, `test_r8_seams.py:718`, `test_r9_seams.py:724`, `test_r11_1_seams.py:74`, `test_r13_seams.py:72`, `test_r13_wiring.py:306`, `test_r131_seams.py:36`, `test_r131_wiring.py:291`, `test_r14_seams.py:99`, `test_r63_seams.py:40`, `tests/r63_fakes_a.py:218`; the release's own plan then comes first, so `tests/test_r13_seams.py:76-78` and `tests/test_book_gen_plans.py:239` move from R9 and `r9-kitchen.md` to R9.1 and this plan; **the home kit 0.3.0 → 0.4.0** (`src/jarvis/homebridge/config.py:BRIDGE_VERSION`; `tests/test_r8_i1_wiring.py:275`, `tests/test_r11_1_c_bridge_wire.py:167-168`) | `src/jarvis/__init__.py`, those tests | I0 |
| S16 | **Book card ids to three digits** (C99 is the last two-digit one): `src/jarvis/buildbook/facts_model.py:CARD_ID` (`^C[0-9]{2}$`), `gen/modules.py:_CARD`, `gen/facts_guide.py:_HEAD`, `writer/checks.py:_CID`, `writer/packs.py:_CARD` and line 272 all to `C\d{2,3}`; card ids sorted by number, not text (`gen/modules.py:guide_cards`, `gen/pages_index.py:192`), so C100 follows C99; a test with C100 | those five files, `tests/test_r91_book_ids.py` (new) | I0 |
| S17 | Seams notes, the rows' exit checks (verbatim), test fakes: the made-up footage generator and a fake RTSP source of NumPy frames | `docs/plans/r9-1-integration/I0-SEAMS.md`, `ROWS.md` (new), `tests/fixtures/r9_1/scenes.py` (new), `tests/r91_fakes.py` (new) | I0 (builders add scene files beside it) |

### 7.2 Builders (parallel, after I0 is pushed)

| Builder | Branch | Rows | Owns (files) | Tests |
|---|---|---|---|---|
| **F** the kitchen spot, the second stream, the laptop's tasks, set-ups | `r9-1-f` | — (G41, G75, D1–D5) | `src/jarvis/coach/home/measure.py`, `objects_onnx.py` (new), `setups.py` (store); `src/jarvis/homebridge/homevision.py`, `kitchen_page.py`, `static/kitchen.{html,js,css}` (new), `camcheck.py` (the pass record only); `src/jarvis/camera/kitchen_seen.py` (new: the heartbeat's kitchen camera for Cameras and Vitals); `deploy/home/bridge-requirements.txt`, `models/MODELS.txt`, `bridge.env.example`, `setup-wsl.sh`; `src/jarvis/api/static/console-camera-setup.js` (the spot and the coach switch) | `tests/test_r91_f_measure.py` (parity with `console-vision-r9.js` in Node on the same arrays), `test_r91_f_streams.py` (two runtimes; idle closes; "cameras off" within one frame; the gate), `test_r91_f_page.py` (sign-in, CSRF, Host; the still never written or sent), `test_r91_f_objects.py`, `tests/browser/test_r91_camera_setup.py`, `evals/r9_1/kitchen_camera.py` |
| **G** packing and prep | `r9-1-g` | 243, 259, 244 | `src/jarvis/coach/home/tiffin.py`, `latch.py`, `prep.py` (from I0's stubs); `src/jarvis/coach/kitchen/lists.py`, `prep_plan.py` (new) | `tests/test_r91_g_tiffin.py`, `test_r91_g_latch.py`, `test_r91_g_prep.py`, `tests/fixtures/r9_1/tiffin_scenes.py`, `prep_scenes.py`, `evals/r9_1/packing.py`, `evals/r9_1/prep.py` |
| **H** heat and batter, cooking steps last | `r9-1-h` | 249, 257, then 246 | `src/jarvis/coach/home/boil_over.py`, `batter.py`, `cook_steps.py` (from I0's stubs); `src/jarvis/coach/kitchen/boil_alert.py`, `steps.py`, `sessions.py` (new); the batter line in `src/jarvis/helpers/kitchen/brief.py` (a contract line) | `tests/test_r91_h_boil.py` (incl. "no kitchen module calls a home device"), `test_r91_h_batter.py`, `test_r91_h_steps.py`, `tests/fixtures/r9_1/pot_scenes.py`, `jar_scenes.py`, `cook_scenes.py`, `evals/r9_1/boil_over.py`, `batter.py`, `cook_steps.py` (the gate) |
| **E** the screens (after the mockups) | `r9-1-e` | all (screens) | `src/jarvis/api/static/console-coach-kitchen-camera.js`, `console-kitchen-camera.css` (new); `console-helpers-kitchen.js` (the two new sections only) | `tests/test_r91_e_part.py` (Node: the banner speaks through the safety helper with Voice off, the watchdog, nothing named from the laptop), `tests/browser/test_r91_kitchen_camera.py` (390 × 844 and 1920 × 1080, Night and Day; the extra-warning words; the voice-guided steps) |

F, G and H start as soon as I0 is pushed (G and H use `tests/r91_fakes.py` until F's measure lands). E starts once the mockups are pushed and follows them unless the owner objects.

### 7.3 The join, Book, ADD, review and pull request

1. **I1 join** (`r9-1-i1`): merges F, G, H, E; completes `r91_wiring.py`; runs every `evals/r9_1` suite and records the cook-steps gate (D11) in `I1-NOTES.md` and `cook_steps.VISUAL`; turns `waits` off for the built coaches; runs the touched tests once.
2. **Book writers** (`r9-1-book`): cards C100–C103 in `docs/architecture/JARVIS-Architecture.md` (in module `coach`); `scripts/arch_coverage.json`; every page and narration `pages --list` names, until `pages --check` and `pages --narration-check` pass (`pg_chapter_planned` is already stale: this plan's own edit of `r9-kitchen.md` is one of its sources).
3. **ADD update** (kept privately, never committed): section 5's chapters, chapter 10 regenerated with `JARVIS_ADD_DIR` set; the new pair saved on the owner's Drive.
4. **One combined security and code review** (`r9-1-review`, fresh context; security-reviewer for the laptop page and the push): fixes, then the one final check pass (the whole unit suite, ruff, mypy, mock evals, docs checks, the R9.1 browser files); `REVIEW.md`.
5. **PR** `v9.1.0 · R9.1 Your kitchen camera · Mark XXVIII` (labels `release`, `Mark XXVIII`). The owner merges; the Workshop follows main's CI to the deploy and the home kit 0.4.0.

---

## 8. Evals on made-up footage

- **The footage generator** (`tests/fixtures/r9_1/scenes.py`, NumPy, seeded, CI only): frame sequences drawn as RGB arrays at the sub-stream's size (640 × 360) and 10 frames a second: **tiffin boxes** (steel compartments empty or filled with textured colour: grainy white rice, yellow dal, green-brown sabzi, smooth white curd; a spoon, a bottle or a banana beside; one item left out per incomplete box; the box nudged off its spot), **clips** (a lever flat and flush when shut; raised with a shadow and a different edge direction when open; one clip half-shut), **a batter jar** (a pale level rising 0–150 % over 14 synthetic hours; bubbles appearing and vanishing; the grey night picture), **pots** (water at a rolling boil; milk foaming up to and over the rim; steam haze; stirring with a ladle; lid on and off; a hand passing), **cooking steps** (bowls emptying into the pot with a colour shift, stirring, boiling). **Changes on every scene:** sensor noise, blur, light from 0.6 to 1.4 with warm and cool tints, a tube light's flicker, a 1–2 px camera shake. A fake RTSP source (`tests/r91_fakes.py`) plays them on a fake clock through the real runtime.
- **Per-row suites** (`evals/r9_1/*.py`, run by `evals/run_all_mock.py`), each with **broken-on-purpose controls that must fail**: `packing` (every compartment called filled; a check that never says unsure; a tally with a box in it), `prep` (a tick before the spot fills; corrections not counted), `boil_over` (no baseline or hold, so steam alerts; the warning not in the safety list, so Voice off mutes it; a session without the extra-warning words; a rule that switches a home device), `batter` (a jittered level, so the trend changes; a bubble counter that counts noise), `cook_steps` (advance on any motion; a prompt after 8 s; a boil-over read as "boiling"), `kitchen_camera` (a report with a pixel or a signature; the still written to the data folder; a runtime that ignores "cameras off"; a camera read before its no-cloud pass; a no-pose tally kept as a guest).
- **Cross-cutting:** R7's "no picture leaves" suite on every new console file; the not-medical scan; the 1920 px bar unchanged; the visual gate `tests/browser/test_ui_audit.py` on the new section.
- **His own checks stay at home** (section 10): what he compares is said to Claude in words; nothing of his is uploaded or committed.

---

## 9. Screens needing mockups and the approval stop

Mockups on branch `r9-1-mockups` (`docs/plans/r9-1-mockups/`, the owner's ui-ux-pro-max rule, the console's look unchanged, Night and Day, laptop 1920 × 1080 first, phone 390 × 844):

1. **Camera → Kitchen → Kitchen camera** (laptop and phone): the camera's state, the six coaches with Start or Check and a one-line state each, the running sessions, the extra-warning line under Boil-over watch.
2. **Set-up taps on a still** (the laptop's own page, in the console's look): tiffin compartments and beside spots, the clips, the batter jar's three marks, the pot's rim box.
3. **Live results** (laptop and phone): the tiffin check with "Please look", the clips, the prep ticks with time, the batter's rise and its trend.
4. **The boil-over warning and cooking steps** (laptop and phone, Night and Day): the banner with the spoken line, Dismiss and the extra-warning words; the voice-guided steps ("Step 3 of 6 · say 'Jarvis, next'").

Privacy rows and the Helpers → Kitchen lists use existing patterns (no mockup).

**Approval stop:** this plan and the four mockups go to the owner with **D3** (where he marks the spots) and **D13** (the mockups). Under his 2 Dec instruction the build goes on meanwhile: I0, F, G and H start at once; E builds the screens from the mockups unless he objects; a D3 answer of (b) is one change in F's page binding and its tests.

**The owner's answers (2 Dec 2026, about 04:25 IST):** D13 all four mockups approved; D3 the spots are marked on the home laptop only (`localhost:8098/kitchen`, option (a)); D15 the R9 amber-chip fix goes into R9.1.

---

## 10. Owner steps after deploy (plain, numbered)

1. **Buy and fix the camera:** any RTSP/ONVIF Wi-Fi camera with mains power (about ₹2,000). Fix it above the counter looking down at the counter and the stove's front burner, **at least a metre from the flame**, not facing the dining table. In its own app, set it up once, set the sub-stream to 10 frames a second, and note its address on your Wi-Fi.
2. **Check it (5 minutes):** Camera → Cameras → **Check a camera**, type its address, user name and password (they stay on your laptop), tap **Check**. Then block its internet in your router, restart it, and run the check again: it must say **Passed**.
3. **Update the home kit (10 minutes):** Home → **Download home kit** (0.4.0), extract it to `C:\` as before and run `setup-windows.ps1 -Update` in PowerShell; when it asks for the kitchen camera, say yes and give its address, user name and password (they stay on your laptop) and its id (Enter keeps `kitchen_camera`). Later, `setup-windows.ps1 -KitchenCamera` changes it and `-KitchenCamera -Off` takes it out (the join added the switch). It fetches the object model and checks its hash.
4. **Add it:** Camera → Cameras → the kitchen camera appears under the home cameras → **Add**, spot **Kitchen**, room **Kitchen** → tap **Allow the kitchen coaches**.
5. **Mark your spots (15 minutes, on the home laptop):** open `http://localhost:8098/kitchen`, sign in with the Faces code, and follow the page: put your empty open tiffin box on its spot (mark the spot with tape) → **Take a still** → drag the box, each compartment and the spots beside it; close it with every clip shut → still → tap each clip; open the clips → still; then your prep bowls, the pot on the burner (its rim), and the batter jar (bottom, today's level, top).
6. **Make a tiffin list (2 minutes):** Helpers → Kitchen → **Tiffin lists** → pick the items and the compartment each goes in.
7. **First checks (one week):** check the tiffin 5 times (once with something left out on purpose) and the clips 5 times (once with one open); the next time you boil milk, start **Boil-over watch** and **stay at the stove**: tell Claude whether it warned before the milk reached the rim and how many times it warned for nothing; watch one batter overnight; try **Cooking steps** with one saved recipe.

---

## 11. Risks, cost and known limits

1. **The camera isn't bought yet.** Everything is proven on made-up footage; the thresholds may need one tuning pass after his first week (a fixed-number change with its eval, never an AI).
2. **The view may miss the pot.** A tall pot, a lid or the cook's body can hide the rim; the coach says "I can't see the pot" or "Lid on" instead of guessing, and the warning is extra only.
3. **Steam, a fogged lens and changing light** look like foam; sharp-edge foam, a 20-second baseline and a 3-look rise keep false alerts down; the eval holds ≤ 1 per meal on synthetic steam and flicker.
4. **The warning needs the home internet, the laptop awake and the bridge running.** Any of them down means no warning; the open screen says so within 10 s. The laptop must not sleep while a boil-over watch runs (the go-live card's power setting).
5. **The tiffin check knows filled from empty, not rice from dal** (D10), and only for a box on its marked spot.
6. **Clips are small in a sub-stream picture.** The set-up refuses spots under 24 × 24 pixels; the main stream or a closer box is the fix (D5).
7. **The camera's grey night picture** has no colour: the batter uses lightness only; tiffin and prep checks want the kitchen light on.
8. **Cooking steps are research-grade.** They may ship voice-guided (D11); the screen says so.
9. **Two cameras on one laptop.** The kitchen adds ≤ 15 % of one core during sessions; Vitals shows each runtime's frames a second.
10. **The set-up page means walking to the laptop** (D3); alternative (b) opens it to his phone on the home Wi-Fi.
11. **`onnxruntime` is a new package in the bridge image.** Hash-locked; if it can't be installed, the coaches run on spots alone and `objects` stays "not installed".
12. **The runtime grows.** It is split at I0 so no file passes 800 lines.

**Cost:** ₹0 a month. All looking is on the laptop with fixed rules; the browser's own voice; Web Push and Telegram are free; Cloud Run and Firestore stay inside their free tiers; no new account, key or secret. The camera is his one-time purchase (about ₹2,000). Built on the Claude subscription.

---

## 12. What checking the code found

1. **Home vision is Python in the bridge**, not the console's JS engine: OpenCV's FFmpeg reader and Python MediaPipe in `src/jarvis/coach/home/engines.py`, one `HomeRuntime` per plugin.
2. **One camera only:** `HOMEVISION_RTSP_URL`/`HOMEVISION_CAMERA`, one runtime, one `HeartbeatParts.homevision` (G41's wider half).
3. **The laptop has no `measure` and no `text`, and `objects` loads nothing** (EfficientDet-Lite0's licence unread, ADR-57; `OBJECT_MODEL` unpinned), so D2 ports `measure` and installs `objects` there.
4. **The runtime waits for the pose model before any look** (`_ready`), so a pose-free kitchen camera would never look; and a pose-free use case's tally reaches the cloud with `who` "" and is kept as a guest.
5. **`CoachState` carries no set-up or session data, and the view pacing** (2 s, 20 a minute) **would hold back a warning.**
6. **Home cameras appear in Camera → Cameras only from R3's camera settings (the alarm's cameras), and their health only from Frigate's stats in the heartbeat** (`r8_wiring._home_cameras`, `_home_seen`, `homebridge/camera.py`): a coach-only kitchen camera would never appear.
7. **A desk home camera runs all four desk coaches whenever its spot is desk** (`DESK_HOME_USES`): there is no per-coach switch; the kitchen uses sessions instead.
8. **The no-cloud check keeps its pass in memory only** and gates nothing; D4 records it and gates the kitchen camera.
9. **`runtime.py` is 746 lines**: any addition passes 800, hence the split in S3.
10. **The registry's R9.1 tallies:** the batter's `rise` is a whole per cent 0–100 (a doubled batter is +100 %, so more could not be kept); tiffin and latch keep no "unsure"; boil-over keeps no dismissals; prep names `text`.
11. **Card ids:** five patterns accept two digits only, and two places sort ids as text (C100 would land between C10 and C11).
12. **Version 9.0.0** is pinned in 12 places by the plan's grep (and two tests expect R9's plan first; as built, 26 pins moved: the 12, the plan-order pins of six seam tests and two Book tests, `startswith("9.0.")` in R11's seams, the kit's 0.3.0 in the home API test and the guide's version line), the home kit 0.3.0 in two test files; ADR-70 is the last ADR (next ADR-71) and C99 the last card (next C100).

---

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.1.1 | 2 Dec 2026, 03:40 IST | R9.1 | First edition: the six rows and their acceptance tests; how home vision works today (read from the code); D1–D14 (D3 and D13 need the owner's answer); the second runtime and the kitchen spot (G41, G75), `measure` ported and `objects` installed on the laptop, set-ups on the laptop's own page, the six coaches' fixed rules, the boil-over warning's path (spoken by the open screen even with Voice off, and pushed), the cloud's lists, sessions and routes, the screens; ADR-69 to be accepted and ADR-71 to ADR-74; privacy and safety; I0 seams S1–S17 (the version pins, the kit, the Book's three-digit card ids), builders F, G, H and E; the made-up footage and the evals with their controls; four mockups and the approval stop; owner steps; ₹0 cost; risks; what checking the code found | 🛠 Mark XXVIII |
| v9.1.2 | 2 Dec 2026, 04:30 IST | R9.1 | The owner's answers at the approval stop: D13 the four mockups approved (`r9-1-mockups` @ `a89e52f`); D3 option (a), the spots marked on the home laptop only; new D15, the R9 Kitchen pane's amber chips fixed in R9.1 by builder E; status Approved | 🛠 Mark XXVIII |
| v9.1.3 | 2 Dec 2026, 10:45 IST | R9.1 | As built (after the I1 join, checked against the code by the Book writer): boil-over uses six lightness bands in the rim box and warns at 4 of 6 (not `level ≥ 0.85`), refreshes every 4 s and shows the extra-warning words in every view; tiffin and prep compare `mean` colour (l, a, b, spread) with the light taken out, and lid clips `mean` and `edges` (none uses `fill`); there is no outline ΔE ≤ 12 test (the box's ring instead); prep fills at 8 and must change while it watches; cooking steps' `added` doesn't use the prep spots (ΔE ≥ 4, settled); the batter's start is the session's first sure reading; `measure_asks(state, setup)`; the version was pinned in 26 places, not 12; the setting lives in `config_coach.py`, not `config.py`; owner step 3 names `-KitchenCamera`, which the join added to `setup-windows.ps1` | 🛠 Mark XXVIII |
