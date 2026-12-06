Version v8.2.1 · 7 Dec 2026, 03:30 IST · Release R8.2 (provisional) · Status: Draft, awaiting the owner's approval · Owner: 🛠 Mark XXVIII

# R8.2 — Gesture control: the build prompt

**Release:** R8.2 "Gesture control" (`v8.2.0`, provisional): workbook row 376, "Gesture control module: control JARVIS with hand gestures" (Free, Pending, not placed in a release). His ask of 14 Nov 2026 was **a detailed build prompt first: research and drafting only; nothing is built without his check and approval.** This plan is that build prompt. It builds on R8's `hands` task (live since 1 Dec 2026) and changes nothing in JARVIS until he approves it.

**Order and approval:** nothing is placed. This plan, its research and three mockups go to him at the approval stop with five questions (section 13). Nothing is built before his answer; "go with the defaults" is an answer, and every decision below has one. Once approved, the Workshop places R8.2 among the other free builds in the order he chooses.

**Layers:** 1 (a Gestures card in Camera → Cameras, a gesture chip beside the "Camera on" chip, a Volume choice in Voice → On this device, a Gestures button in the Book's player and short tour), 2 (R8's `hands` task, unchanged; a pure recogniser on its 21 hand points: still hand shapes, swipes and the two-step wake), 3 (a closed list of commands a gesture may reach, each only where it can act), 8 (the command's own words, a short tone, the chip's words). Cross-cutting: privacy (nothing kept but counts on the device), safety (no approval, passkey, send, pay or delete can ever be reached by a gesture), accessibility (WCAG 2.2 success criterion 2.5.4), evals on held-out made-up hand-point sequences. **Skill:** none of its own: gestures are a way in, like voice (layers 1 and 2), and only call commands that other parts own. **Phase:** 5 (smart home and camera, the workbook's phase for row 376), on R8's vision core.

**Sources read for this plan (7 Dec 2026):** the workbook extract for row 376 and the "Vision use cases" sheet's hand rows (224, 247, 268); the Architecture Design Document (kept privately; chapters 02, 03, 08, 11 and 12: L2's vision core, ADR-47 to ADR-54, the roadmap's "Not placed yet" table and chapter 12's module table); `docs/plans/r8-vision.md` v8.0.4, `docs/plans/r10-care.md` v10.0.3 (format), `docs/plans/r7-mobile.md` (the phone app is a Trusted Web Activity: Chrome); the code in `src/jarvis/api/static/console-vision.js` (`live`, `use`, `tally`, `reset`, the view kinds), `console-vision-r8.js` (`loadHands`, `handsOf`, `runHands`, `SUMS8`), `console-vision-check.js` (the setup test), `console-camera.js` (the tap-only start, `OWN`, the chip, `stop`, the 10-minute idle, `allOff`, `keepWhile`, the off-switch reads), `console-camera-panel.js` (its tabs, and `stopLive` when the panel closes), `console-camera-setup.js`, `console-coach-geom.js`, `console-coach-handrehab.js` (a finger's bend), `console-voice-commands.js` (`PHRASES`, `register`, `handle` refusing anything but `source: 'voice'`, `ask`, `pending`), `console-voice-speech.js` (`duck`, `tone`, `volume`), `console-voice.js` (Voice → On this device), `console-voice-mic.js` (`jarvis:voice-loop`, `jarvis:barge`), `console-coach-kitchen-camera.js` (`kitchen.next`, `kitchen.back`), `console-book-chapter.js` and `console-book-show.js` (their keys and `JarvisBookChapter`, `JarvisBookShow`), `console-media.js`, `console-approvals.js`, `console-r7.js` (its 99 lines), `console-r7-links.js`; `src/jarvis/mobile/ports.py` (`LAUNCH_WORDS`); `src/jarvis/api/static/vendor/vision/r7-1/MANIFEST.json` and `r8-1/MANIFEST.json`, and the vendored runtime `vision_bundle.mjs` (`@mediapipe/tasks-vision` 1.2.3); `src/jarvis/tools/gateway.py` (R1, R2 and R3 cards); `tests/test_r13_seams.py` (`PANELS`, `ENGINE`), `tests/test_r64_b_static.py` (the Book's 400-line rule), `tests/test_book_gen_plans.py`.

**Public sources (read 7 Dec 2026):**

| # | Source | What it gives this plan |
|---|---|---|
| S1 | Google AI Edge, "Gesture recognition task guide" (MediaPipe), last updated 3 Dec 2026: https://developers.google.com/edge/mediapipe/solutions/vision/gesture_recognizer | The Gesture Recognizer's seven ready-made gestures (Closed_Fist, Open_Palm, Pointing_Up, Thumb_Down, Thumb_Up, Victory, ILoveYou), its options (hands, three confidence floors at 0.5, an allow-list of gestures), its bundle (the hand landmarker plus a small gesture classifier), float16 input 192 or 224, and **16.76 ms on a Pixel 6's CPU** (20.87 ms on its GPU) |
| S2 | The model card, `litert-community/MediaPipe-GestureRecognizer` on Hugging Face: https://huggingface.co/litert-community/MediaPipe-GestureRecognizer | **Apache-2.0**; `gesture_recognizer.task` is **8,373,440 bytes** and holds the same 7.82 MB hand landmarker plus a 554 KB gesture head; out of scope: identity, life-critical decisions, two-hand and **moving gestures**; fairness: F1 95.5 % on average across Monk skin tones 1–10 (94.3–97.8 %) |
| S3 | Google AI Edge, "Hand landmarks detection guide", last updated 3 Dec 2026: https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker | Palm detection plus 21 hand points, trained on about 30,000 real photos and rendered hands; float16; **17.12 ms on a Pixel 6's CPU** (12.27 ms GPU); one hand and 0.5 floors by default |
| S4 | Google AI Edge, "Gesture recognition guide for Web", last updated 29 Oct 2026: https://developers.google.com/edge/mediapipe/solutions/vision/gesture_recognizer/web_js | The web API (`@mediapipe/tasks-vision`, `recognizeForVideo`, VIDEO mode, a model from a path or a buffer): the same runtime JARVIS already pins |
| S5 | The npm registry, `@mediapipe/tasks-vision` (latest 1.3.0, Apache-2.0): https://registry.npmjs.org/@mediapipe/tasks-vision/latest | JARVIS pins 1.2.3; its vendored bundle already contains `GestureRecognizer` (checked in the file), so no runtime change is needed either way |
| S6 | W3C, "Understanding SC 2.5.4: Motion Actuation" (WCAG 2.2): https://www.w3.org/WAI/WCAG22/Understanding/motion-actuation | Covers "hand gestures to a camera": everything a gesture does must also work from a button, and responding to motion must be able to be switched off to prevent accidental triggering |
| S7 | Eddy, Campbell, Bateman and Scheme, "On-Demand Myoelectric Control Using Wake Gestures to Eliminate False Activations During Activities of Daily Living", arXiv:2402.10050 (2024): https://arxiv.org/abs/2402.10050 | The "Midas touch" problem (every movement, meant or not, reads as a command) and a **wake gesture** that gates control: more than 99.9 % of unintended inputs ignored in daily activities, at the cost of some missed commands |
| S8 | Liu, Nancel and Vogel, "Gunslinger: Subtle Arms-down Mid-air Interaction", UIST 2015: https://www.lri.fr/~anab/teaching/evaluation/papers/gunslinger.pdf | Relaxed hand shapes (a loose fist, an open hand) are everyday, so they must not be commands on their own; an explicit delimiter; a short hold (about 250 ms) cuts false triggers further; shapes that take longer to form suit rarer commands |

---

## 1. What you get (in plain words)

**Control JARVIS with your hand, in front of the laptop's camera or your phone's front camera, without touching anything.** It is off until you switch it on for a device, and it looks only while you have started **Gesture mode** with a tap. The pictures are looked at on the device and thrown away at once; JARVIS keeps only counts.

- **Wake it first (two steps):** show your open hand, fingers up, and hold it still for a second (a ring fills on the chip), then close it into a fist. JARVIS says "Listening for a gesture" on the chip for 8 seconds. Each gesture you make in that time gives you another 8 seconds.
- **Open hand = stop.** JARVIS stops talking. This one works **without waking it** while JARVIS is talking, because stopping him is always safe; in the Book it pauses the narration.
- **Thumbs up = yes, thumbs down = no,** only when JARVIS has asked you one of his own yes-or-no questions (for example "Shall I use your earphones?"). It **never** approves anything: no approval card, passkey, payment, message, call or deletion can ever be done by a gesture.
- **Swipe your hand to the left = next, to the right = back:** the next or previous cooking step in Camera → Kitchen, and the next or previous page in the Book's narrated chapters or the next or previous scene in the short tour (if you say yes to Q3). You can swap the two directions in the settings.
- **Point up = JARVIS's voice louder, point down = softer,** one step at a time on this device (keep pointing to keep going). It changes only JARVIS's own voice, never the laptop's or the phone's own volume (a web page can't). The same choice is in Voice → On this device → Volume.
- **What you see and hear:** a small chip next to "Camera on" says what JARVIS sees ("Show an open hand to wake gestures", "Hold still…", "Listening for a gesture · 8 s", "Next ✓", "Nothing to say yes to now"). With Voice on, a short tone plays when it wakes and when a gesture works, and a command says its usual words ("Next step."). Nothing is said for a hand that does nothing.
- **Practice:** Camera → Cameras → Gestures → **Practice** shows which gesture it sees, without doing anything, so you can learn them and check them.

**It stops by itself** when you tap Stop on its chip or on "Camera on", say "Jarvis, cameras off" (on any device), switch to another app or tab, start a camera coach (the coach takes the camera), or show no hand for 10 minutes. No voice command can switch it on: only a tap.

**Privacy.** Pictures and hand points never leave the device and are never kept. What is kept: how many times each gesture worked, was refused or was marked "That was wrong", by day, in this browser only, for 30 days. Nothing goes to the server.

**What it costs.** ₹0 a month: everything runs on your laptop and phone with the hand model JARVIS already has, fixed rules, no AI call, no new account or key. Nothing to buy.

**What you do (after it is built).** Camera → Cameras → Gestures → switch on **Gestures on this device** → **Practice** for a minute → **Start gesture mode** (section 10).

---

## 2. The row and its acceptance tests

Row 376 has no exit check in the workbook (it was never placed), so the checks below are written here; the release's workbook copies them. CI proves each on made-up hand-point sequences (section 8); his laptop and phone are the live proof (section 10). **Every bar is measured on held-out sequences the thresholds were never tuned on** (R9.1's lesson).

| Row | Feature | Use case (mode: tasks) | Acceptance test |
|---|---|---|---|
| 376 | Gesture control module: control JARVIS with hand gestures | `gesture` (live: `hands`, 5 a second with no hand in view, 12 a second with one) | **Each gesture** (wake, stop, yes, no, next, back, louder, softer) recognised in **≥ 95 %** of held-out performances, and **another command fired in ≤ 1 %**, on each slice separately (left and right hand; near and far; slow and fast; 8, 12 and 15 frames a second; tilted ±30°; jittery points; 10 % of frames missing); the command within **1.0 s** of the gesture's end in ≥ 95 %. **False triggers** on held-out ordinary movement (typing, reaching for a cup, touching the face, talking with the hands, waving on a video call, using a phone, eating, stretching, clapping, pointing at the screen, a second person passing) with Gesture mode on: **≤ 1 false wake an hour, ≤ 1 false command in 10 hours**, and ≤ 1 false stop in 2 hours of JARVIS talking. **Gates, 100 %:** no command outside the allow-list can be reached; yes and no only while JARVIS's own question is open; next and back only while steps are open; never an approval, passkey, send, pay or delete; "cameras off" ends Gesture mode within 2 s on this device and 60 s on others; a hidden page ends it. **CPU:** on the laptop, ≤ 10 % of one core with no hand in view and ≤ 30 % with a hand in view (the setup test's figure) |

**Release exit checks:** the false-trigger bar on 20 held-out hours of ordinary movement; the "never an approval" scan (section 6.3) over every R8.2 file; his own check on his laptop and phone (section 10), told to Claude in words.

**Not in this plan:** gestures on the tripod phone at the workout spot (a hand 2–3 m away is too small for the hand model: R8.1 stays with its tap and voice controls); two-hand gestures; sign language (both out of the model's scope, S2); gestures on the home camera (it is looked at on the home laptop, ADR-49, and the house's camera never takes commands); a YouTube player pause (the Media panel's player has no control channel; Stop removes it).

---

## 3. Decisions (safe defaults: each applies unless the owner answers otherwise)

| # | Question | Default |
|---|---|---|
| D1 | What this plan is (Q1) | **The build prompt he asked for on 14 Nov 2026.** Research and drafting only; nothing is built before his approval. Once approved, R8.2 (`v8.2.0`, provisional: R8's line, as R8.1 was) is placed by the Workshop in the order he chooses |
| D2 | How hands are read | **R8's `hands` task, unchanged** (MediaPipe's hand landmarker, pinned in `r8-1`, hash-checked, Apache-2.0) **plus fixed rules** in a pure module on its 21 points: no new model file, no new download, no network at run time. MediaPipe's Gesture Recognizer (S1, S2) was weighed and is **not** used now: it reads the same hand model plus a 554 KB head, but it knows no swipe, no "point down" and no motion at all (its card puts moving gestures out of scope), and CI can't run it on made-up hand points, so its part of every bar would go unmeasured. It stays the named upgrade (section 4.3) if his live check shows the rules missing still shapes: same runtime, one 8.37 MB file pinned through R8's fetch-and-hash workflow |
| D3 | The gesture set | **Eight, small and distinct** (section 4.4): wake (open hand held still 1 s, then a fist), stop (open hand), yes (thumb up), no (thumb down), next (swipe left), back (swipe right), louder (point up), softer (point down). Either hand. Victory and the ASL "I love you" sign are left out (rarely formed by accident, but nothing needs them) |
| D4 | **The wake** | **Two steps before any command:** the open hand held still for 1 s, then closed to a fist within 1.5 s; then 8 s to make a gesture, each command giving 8 s more. A relaxed open hand or fist alone never commands (S8), and the gate is the wake-gesture design of S7. **One exception:** while JARVIS is talking, or the Book's player is playing, an open hand held 0.5 s stops or pauses him without the wake (stopping is always safe, as the spoken "stop" works without his name) |
| D5 | **Never an approval** | A **closed list** of five commands (section 4.7), each local and reversible. Thumbs up and down answer **only JARVIS's own spoken yes-or-no questions** (`JarvisVoiceCommands.ask`: today the sound-device switch and "keep listening?"); never an approval card of any tier (R1, R2 or R3), Approve all, a passkey, a ₹ or paid prompt, the photo-asking door, SOS, a send, a payment, a call, a delete or a camera switching on. This matches the Architecture Design Document's roadmap, which already records that gestures approve nothing |
| D6 | **When it looks** | **Off by default, switched on per device** (this browser's storage). It looks **only in Gesture mode**, started by a tap on **Start gesture mode** (Camera → Cameras → Gestures; on the Book's pages, its Gestures button), with the front camera. It keeps looking **while he moves between the console's panels**, as long as the page is visible (new: R7 stops the camera when the Camera panel closes; Gesture mode alone is held across panels, ADR-G2), with "Camera on" and the gesture chip always shown. It ends on: Stop on either chip; "cameras off" on any device; the page hidden; **another look starting** (a coach, Look, Care: the coach takes the camera, and Gesture mode is not resumed by itself); the camera switched off for this device or room; **10 minutes with no hand seen**. It does **not** ride along on another look: every look on the desk webcam today is a hand or body exercise (reaction game, water, rehab, reach, breath), whose own movements would read as gestures |
| D7 | Where commands act | **Stop:** JARVIS's voice (the existing `speech.stop`) and the Book's player (pause). **Yes / No:** JARVIS's own open question. **Next / Back:** Camera → Kitchen's cooking steps (the existing `kitchen.next`, `kitchen.back`), the Book's chapter player (a page) and the short tour (a scene) (Q3). **Louder / Softer:** JARVIS's voice volume on this device (Q4). Anywhere else a gesture does nothing and the chip says so ("Nothing to go next to here.") |
| D8 | Feedback | **On screen:** the gesture chip (the console's plain `status` pill, green as "Online", amber only once stopped; under "Camera on" on the laptop, above the tab bar on a phone so the panel's top stays readable, over the stage on the Book's pages) with a one-line caption (`aria-live="polite"`): the states of section 6.2. **By sound:** with Voice on (his "Speak replies" on this device), a short tone from the speaker's existing `tone()` on wake (660 Hz) and on each command (880 Hz); the command's own words where it has them ("Next step.", "Back a step."); nothing is said for a hand that does nothing, and refusals ("Not now") are on screen only |
| D9 | **Volume** (Q4) | A **Volume** choice in Voice → On this device (Full, 80 %, 60 %, 40 %, 20 %), saved on this device; point up or down moves one step (again every 0.8 s while held, stopping at either end). It scales **only JARVIS's voice**: the cloud voice's gain (ducking stays 20 % of it) and the browser voice's own volume. A web page cannot change the device's volume; the card says so |
| D10 | What is kept | **Counts only, on this device:** per day and per gesture, how many worked, were refused ("Not now") or were marked **That was wrong** (a link on the chip for 5 s after each command), kept 30 days in this browser's storage (`jarvis_gesture_v1`), shown on the card with **Clear**. Never a hand point, a picture, a time finer than the day or what a command did; nothing is sent; no new Firestore collection, keyring purpose or Privacy row (the bar layout, R8 D13, is the precedent for per-device settings) |
| D11 | Accessibility | WCAG 2.2's 2.5.4 (S6): **every gesture has a button** that does the same (Stop, the question's Yes and No, the cooking steps' Next and Back, the Book's controls, the Volume choice), and gestures are **off by default and off in one tap**. Either hand; seated is fine; **Hold time** Normal (0.6 s) or Longer (1.0 s) for a slower or shakier hand; **Swap left and right**; Practice; the chip's words for screen readers, never colour alone; reduced motion respected (the ring fills without animation) |
| D12 | People in view | A device camera names nobody (R8 D6: no face matching in a browser), so **anyone near the device can gesture**; the wake, the nearness rule (a hand at least 8 % of the picture's height: about 1.5 m from a laptop's webcam) and the harmless command list are the safeguards. On the Book's pages, Gestures is offered only on his own opens, never on a guest's show |
| D13 | **Mockups** (Q2) | Three screens (section 9) on this plan's branch under `docs/plans/r8-2-mockups/`; the builders build exactly from them once approved |
| D14 | **The Book** (Q3) | **Yes, in R8.2:** the narrated chapter player (`/book/read`) and the short tour (`/book/show`), each with a Gestures button in its own control bar (existing control style), owner opens only. The Book's pages are separate pages without the camera or the vision engine today, so I0 first proves that they can read the camera's off switches (section 4.10); if that check fails, the Book part moves to a follow-up and he is told |
| D15 | **Which way is next** (Q5) | **Move your hand to the left for Next**, as on a phone's screen and in the mirrored picture he sees; **Swap left and right** in the settings |

---

## 4. Architecture

### 4.1 Where it fits

```
 L1  Camera → Cameras: Gestures card (switch, Start, Practice, settings, counts)   ?do=gestures (opens, never acts)
      │ the gesture chip beside "Camera on" (every panel)   Voice → On this device → Volume   Book: a Gestures button
 L2  JarvisCamera.hold('gesture')  ── the front camera, tap-started, held across panels while the page is visible
      │ JarvisVision.live(['hands'], {uses: ['gesture'], rate: 5 | 12})     R8's hands task, unchanged (r8-1 pin)
      │ console-gesture-use.js (use case) → console-gesture-rules.js (pure: shapes, swipes, wake, holds)
 L3  console-gesture-act.js: the closed list → JarvisVoiceCommands.gesture(id) │ JarvisVoiceVolume │ the Book's players
 L8  the command's own words · a tone · the chip's words                       nothing kept but counts (this browser)
```

### 4.2 What exists today (read from the code)

- **Hands (R8, row 216):** `console-vision-r8.js` runs MediaPipe's hand landmarker in VIDEO mode, up to 2 hands, floors 0.5, from `r8-1/hand_landmarker.task` (7,819,105 bytes, SHA-256 checked against `SUMS8` before use; a file that differs is "not installed"). Data `{hands: [{side, score, points: 21 × {x, y, z}}]}`; `side` is the person's own hand on the raw frame, swapped with `opts.mirrored`. Runtime `@mediapipe/tasks-vision` 1.2.3 (`r7-1`), which also contains `GestureRecognizer`.
- **The live driver (R8, ADR-47):** `JarvisVision.live(taskIds, {uses, rate})` pulls frames from `JarvisCamera` during a tap-started look and tells only the named use cases; a use case that asks for no `pose` keeps one state. A use case returns `{view, tally}` through `summary`; it may not touch the page, the network or storage (`tests/r7_jsguard.py`). The panes read `JarvisVision.tally(id)`.
- **The hand coaches (R8):** the reaction game (224), water (248), hand rehab (268) and reach (276) use `hands` on the desk webcam; `console-coach-handrehab.js` measures a finger's bend (the knuckle bone against the knuckle-to-tip line, in 3D: about 0° straight, 125° in a fist).
- **The camera's door (R7, R8):** `console-camera.js` starts the camera only inside a real tap on `#p-camera` or the chip (`OWN`, `navigator.userActivation`); "Camera on · Stop" shows while a track is live; it stops when the page is hidden, after 10 minutes with no frame used, on the lock ("cameras off", across tabs through `localStorage`) and on the server's switches (read every 60 s). **The Camera panel stops the camera whenever it closes** (`console-camera-panel.js:stopLive` calls `stop('panel')`), so no look survives a move to another panel today.
- **The local command router (R5):** `console-voice-commands.js` matches spoken words only (`handle` refuses anything but `ctx.source === 'voice'`); `ask(question)` holds one yes-or-no question (its users: the sound-device switch and the "keep listening?" check-in); `kitchen.next`, `kitchen.back` and `kitchen.repeat` are registered by `console-coach-kitchen-camera.js`; `speech.stop` belongs to the listening loop. `jarvis:voice-loop` says when JARVIS is speaking; `jarvis:barge` records a tap interruption.
- **The voice's loudness:** `console-voice-speech.js` has `duck` (the cloud voice to 20 %), `volume()` (read only) and `tone()`; **no volume setting exists**, and the browser voice is always at full volume.
- **Approvals:** `console-approvals.js` decides R1, R2 and R3 cards through `/v1/approvals/{id}/approve` (R3 with a passkey). Nothing in this plan calls it.
- **The Book:** `/book/read` (`console-book-chapter.js`, 336 lines) and `/book/show` (`console-book-show.js`, 350 lines) are their own pages, opened in place of the console, with keys (Space, the arrows, Page Up and Down) and contracts `JarvisBookChapter` and `JarvisBookShow`; neither page loads the camera or the vision engine; each file is held to 400 lines (`tests/test_r64_b_static.py`).
- **Slides:** JARVIS has none of its own; the Book's short tour is its slide show.

### 4.3 Research: two ways to read a gesture

| | **A · R8's hand landmarker + fixed rules (chosen)** | B · MediaPipe Gesture Recognizer (the upgrade) |
|---|---|---|
| Model | `hand_landmarker.task`, already pinned (`r8-1`, 7.8 MB) | `gesture_recognizer.task`, 8,373,440 bytes: the same hand landmarker plus a 554 KB gesture head (S2) |
| Licence | Apache-2.0 (recorded in `r8-1`) | Apache-2.0 (S2) |
| Gestures | Whatever the rules define: still shapes **and** swipes, point down, the two-step wake | Seven still shapes (S1); **no motion, no point down** (S2 puts moving gestures out of scope): swipes and the wake need rules anyway |
| Speed (vendor's figure) | 17.12 ms a frame on a Pixel 6's CPU (S3); the rules add well under 1 ms | 16.76 ms on a Pixel 6's CPU (S1) |
| Speed on his devices | Measured by R8's setup test (`console-vision-check.js`: frames a second, the share of a core) on the laptop and the OnePlus phone; Google publishes no browser figure | The same |
| Pinning, network | Nothing new; no network at run time | A new `r8-2` release through `scripts/vision_assets.py fetch` and `vision-models.yml` (ADR-50: hashed twice); no network at run time |
| CI evals | **Every bar** runs on made-up hand points (the rules are pure) | The classifier needs pictures, so its accuracy can't be measured on hand-point fixtures |
| Fairness | The hand model's own (S3 gives no per-group figure); the rules use geometry only | F1 94.3–97.8 % across Monk skin tones 1–10 (S2) |

**Chosen: A.** It needs nothing new, every bar is measurable in CI, and B would need the same rules for half the set. **The upgrade path:** if his live check (section 10) finds a still shape (thumbs, point) recognised in fewer than 9 of 10 tries while the rules pass on the fixtures, a follow-up swaps the still-shape part to B's classifier (an allow-list of Open_Palm, Closed_Fist, Thumb_Up, Thumb_Down, Pointing_Up, score ≥ 0.7), keeping the rules for swipes, point down and the wake.

### 4.4 The gesture set (D3, D4)

| Gesture | What he does | Does | Wake first? |
|---|---|---|---|
| **Wake** | An open hand, fingers up, palm to the camera, held still **1.0 s** (a ring fills), then closed to a fist within **1.5 s** | 8 s of "Listening for a gesture"; each command gives 8 s more | — |
| **Stop** | An open hand held still **0.5 s** | JARVIS stops talking (`speech.stop`); the Book pauses | **No** while JARVIS talks or the Book plays; otherwise there is nothing to stop |
| **Yes** | Thumb up, the other fingers closed, held **0.6 s** | Answers JARVIS's own open question "yes" | Yes |
| **No** | Thumb down, held **0.6 s** | Answers it "no" | Yes |
| **Next** | A flat hand swept to his left (D15) | The next cooking step; the Book's next page or scene | Yes |
| **Back** | A flat hand swept to his right | The previous one | Yes |
| **Louder** | The index finger pointing up, held **0.6 s** (again every 0.8 s while held) | JARVIS's voice one step louder | Yes |
| **Softer** | The index finger pointing down, held 0.6 s | One step softer | Yes |

Hold times are "Normal"; "Longer" (D11) makes each 1.0 s and the wake's palm 1.5 s.

### 4.5 The recogniser (pure; builder A)

`console-gesture-rules.js` (new, pure like `console-coach-geom.js`: numbers in, a new state out; no page, network, storage, camera or engine) and the use case `console-gesture-use.js` (`JarvisVision.use({id: 'gesture', tasks: ['hands'], onResult, summary})`, held to the use-case guard). First settings, tuned on the tuning seeds only:

- **The hand read:** the nearest hand only (the larger palm), if its palm length (wrist 0 to the middle knuckle 9, x scaled by the frame's aspect, R8's `aspectOf`) is **≥ 0.08 of the frame's height**; two near hands, or none, read as "no hand". Directions are the person's own: on a front camera his leftward move is a rising x on the raw frame (`side` and direction both follow `mirrored`).
- **Fingers:** each finger's bend as `console-coach-handrehab.js` measures it (index, middle, ring, little): **straight below 35°, closed above 70°**, in between "unsure"; the thumb **out** when its tip is further from the index knuckle (5) than 0.6 palm lengths and its last two bones are straight (below 35°), else **in**.
- **Shapes:** *open* = four fingers straight and the thumb out, the hand upright (wrist to middle knuckle within 35° of up), the palm to the camera (the sign of the palm's normal from points 0, 5 and 17, by side); *fist* = four fingers closed, thumb in; *thumb up / down* = four fingers closed, thumb out, its direction (2 to 4) within 35° of up or down; *point up / down* = the index straight, the other three closed, its direction (5 to 8) within 30° of up or down; anything else *none*. A frame with any "unsure" finger is *none*.
- **Holds:** a shape counts when **≥ 80 % of the frames** in its hold time agree (the rest *none*, never another shape) and the wrist moved **less than 0.15 palm lengths**; the command fires once, then the shape must change before it fires again (volume repeats aside).
- **Swipes:** a hand with at least three straight fingers, near-still for 0.2 s, then moving **≥ 1.5 palm lengths** sideways within **0.15–0.7 s**, mostly sideways (vertical travel ≤ half the sideways), with ≥ 3 frames; the opposite direction is refused for **0.8 s** after (the hand coming back is not "back").
- **The wake's state machine:** `idle` → (*open* held 1.0 s) `waking` → (*fist* within 1.5 s) `armed` (8 s; each command resets it) → `idle`. While JARVIS speaks or the Book plays (the driver tells the state through `setup`), *open* held 0.5 s gives `stop` from any state.
- **Quiet times:** after any command 0.8 s with no other; a key press on this device in the last 1.5 s (typing) or a pointer press pauses recognition (the driver tells it); frames older than 0.3 s are dropped.
- **Its output:** `summary(state)` gives `view` (a `line` for Practice: the shape seen; the chip's words come from the driver) and the plain tally `{seq, fired: 'wake' | 'stop' | 'yes' | 'no' | 'next' | 'back' | 'up' | 'down' | '', phase, armed_s, hand: 'none' | 'far' | 'near'}`. `seq` rises with each fired gesture so the driver acts once. The tally is never posted (no server model; a test holds it).

### 4.6 The driver: Gesture mode (builder B)

`console-gesture.js` (new; a pixel pane in `tests/test_r13_seams.py:PANELS`, since it starts the camera and the engine) owns Gesture mode:

- **Start:** only from his tap on Start gesture mode (inside `#p-camera`, so today's `OWN` applies; on the Book's pages the `.gst-start` button, added to `OWN` by I0); `JarvisCamera.useFacing('user')`, `start()`, then **`JarvisCamera.hold('gesture')`** (S1: a held look survives the Camera panel's `stop('panel')`; every other stop still stops it), then `JarvisVision.live(['hands'], {uses: ['gesture'], rate, setup})`.
- **Rate:** 5 frames a second with no hand in view for 2 s, 12 with a near hand, so a waiting camera costs little; the setup test's figure decides a slower device's rates (if one look takes over 40 ms, both halve and the card says gestures may be slower).
- **Reading:** every 80 ms it reads `JarvisVision.tally('gesture')`; on a new `seq` it hands the fired gesture to the dispatcher, and it draws the chip.
- **Pauses:** typing (a `keydown` or `pointerdown` on this page; their content is never read), the voice loop's state (`jarvis:voice-loop`), and any coach or Look starting (`jarvis:camera` with another owner: Gesture mode ends and says "Gestures stopped: the camera is used by Workout.").
- **Ends:** the chip's Stop; the "Camera on" chip (stops the camera); "cameras off" (the lock, on this device at once, others within 60 s through the server's switch); the page hidden (`console-camera.js` stops the camera, as today); the device's or room's switch off; 10 minutes with no hand seen; Gesture mode switched off on the card. Each end releases the hold, calls `live().end()` and `JarvisVision.reset('gesture')`, and the chip says why.
- **A voice phrase to end it:** "gestures off" and "stop gestures" join the `camera.off` family's rule (they end, never start); no phrase starts it.

### 4.7 The dispatcher: a closed list (builder B; D5, D7)

`console-gesture-act.js` (new) maps a fired gesture to at most one action, **only from this frozen table**, and only where the action can act:

| Gesture | Action | Only when | Otherwise (on the chip only) |
|---|---|---|---|
| stop | `JarvisVoiceCommands.gesture('speech.stop')`; on a Book page `JarvisBookChapter.pause()` or `JarvisBookShow.pause()` | JARVIS is talking or thinking, or the Book is playing | "Nothing to stop now." |
| yes, no | `JarvisVoiceCommands.gesture('answer.yes' / 'answer.no')` | `JarvisVoiceCommands.pending()` is a question | "Nothing to say yes to now." / "…no to…" |
| next, back | `gesture('kitchen.next' / 'kitchen.back')`; on a Book page `JarvisBookChapter.page(±1)` or `JarvisBookShow.step(±1)` | Cooking steps are running, or the Book is open | "Nothing to go next to here." |
| up, down | `JarvisVoiceVolume.step(+1 / -1)` | always (stops at Full and at 20 %) | "Already at full volume." |
| wake | the chip only | — | — |

`JarvisVoiceCommands.gesture(id, ctx)` (S2) runs a **registered** command by id only if the id is in `GESTURE_IDS` (`speech.stop`, `answer.yes`, `answer.no`, `kitchen.next`, `kitchen.back`), with `ctx.source = 'gesture'`, the command's own state rules, and `answer.*` only while a question is pending (a thumbs up answers a strict question too: it is deliberate, unlike a TV's "okay"); it emits `jarvis:voice-command` with `via: 'gesture'`, and a stop is recorded as `jarvis:barge` `{how: 'gesture'}`. **Nothing else is reachable:** the gesture files may not name the approvals, the passkey, the send door, SOS, the photo-asking door, `fetch` or any `/v1/` path (the scan of 6.3).

### 4.8 Feedback (builder B; D8)

The chip is the console's plain `status` pill (a button: Stop) with a one-line caption under it; on the laptop it sits under "Camera on", on a phone above the tab bar (near the thumb, clear of the panel's top), on the Book's pages over the stage (a new class only places it); it shows one line at a time (section 6.2), with a ring drawn for the wake's hold (a CSS conic fill on the existing accent token; no animation with reduced motion). After a command, **That was wrong** shows for 5 s (counts only, D10). Tones go through the existing speaker `tone()` only when this device speaks replies; JARVIS's spoken words for a command are the command's own.

### 4.9 Volume (builder B; D9, Q4)

`console-voice-volume.js` (new, small): `JarvisVoiceVolume.get()`, `set(v)`, `step(±1)` over `[1, 0.8, 0.6, 0.4, 0.2]`, saved in `jarvis_voice_volume_v1`, firing `jarvis:voice-volume`. `console-voice-speech.js` (S3) reads it: the cloud voice's master gain is the volume (ducking becomes 20 % of it), the browser voice's utterance volume is the volume, and `tone()` scales with it. Voice → On this device gains one **Volume** select (the panel's existing `select` row), so the volume has its button (D11).

### 4.10 The Book's pages (builder C; D14, Q3)

- **What the pages need:** `book-read.html` and `book.html` gain the camera door, the vision core, the hands task and the gesture files, loaded **only after his tap on Gestures** (a dynamic import from `console-gesture-page.js`), so a guest's show and a reader who never taps load nothing more.
- **The off switches there (I0's check first):** `console-camera.js` reads the server's switches through `window.JarvisConsole.api` and `ready`, which the Book's pages lack; `console-gesture-page.js` gives them the console's own transport (the session cookie and `X-Requested-With`, the console's routes only, never the Book token). I0 proves in a browser test that "cameras off" from another device stops Gesture mode on `/book/read` within 60 s and the lock on this device within 2 s. If it can't, D14's fallback applies.
- **The players:** `JarvisBookChapter` gains `page(n)` and `pause()`, `JarvisBookShow` gains `step(n)` (its `pause` exists): contract lines in R6.4's `I0-NOTES.md`, each file staying under 400 lines. A Gestures button sits in each player's own control bar, in its existing style, shown only on an owner open and only when Gestures is on for this device.

### 4.11 Settings and counts (builder B; D10, D11)

`jarvis_gesture_v1` in this browser's `localStorage`: `{v: 1, on: false, hold: 'normal' | 'longer', swap: false, days: {yyyymmdd: {gesture: {done, refused, wrong}}}}`, at most 30 days, read and written only by `console-gesture-card.js` and the driver; anything unreadable is the defaults. The card shows today's counts and the last 7 days' totals, and **Clear**.

### 4.12 Cost, CPU and battery

| Where | Rate | Budget (the setup test and each session's `ms`) |
|---|---|---|
| Laptop browser (i7-10750H) | 5 a second, no hand | ≤ 10 % of one core |
| Laptop browser | 12 a second, a hand in view | ≤ 30 % of one core, only while a hand is there |
| Phone (Chrome or the app) | the same | the same shares; the screen kept awake only while Gesture mode runs (as every look); a warning at 20 % battery; 10 minutes with no hand ends it |

No server call, no Firestore write, no AI call. **₹0 a month.**

---

## 5. ADRs and the ADD chapters R8.2 updates

New ADRs in the Architecture Design Document's chapter 08 (kept privately). ADR-79 is the last today, and two other plans are being written at the same time, so **the numbers are given at the join** (G1–G3 here):

| ADR | Decision | Status when the PR merges |
|---|---|---|
| ADR-G1 | Gestures are read on the device from R8's `hands` task by fixed rules; a two-step wake gates every command but "stop"; a closed list of five local, reversible commands; **a gesture never approves, pays, sends, deletes, calls or switches a camera on** | Accepted |
| ADR-G2 | Gesture mode may hold the device's camera across the console's panels while the page is visible, with both chips shown; every other stop (hidden, lock, switches, idle, the chips) still applies (amends R7 D11's "stops when the Camera panel closes", for Gesture mode only) | Accepted |
| ADR-G3 | JARVIS's voice volume is a per-device setting of his own voice only (the cloud voice's gain, the browser voice's volume); the device's volume is never touched | Accepted |

**Chapters updated (its ADD step, kept privately):** 02 (nothing new to deploy), 03 (L1 the card, the chip, Volume, the Book's buttons; L2 the recogniser and the held look; L3 the closed list; components C110 Gesture recogniser, C111 Gesture mode and its chip, C112 Voice volume: numbers given at the join), 04 (the per-device keys; nothing on the server), 05 (threats: a gesture reaching an approval, someone else gesturing, a held camera left on, a forged event), 06 (₹0; the CPU figures), 07 (`evals/r8_2`), 08 (the ADRs), 10, 11 (row 376 placed), 12 (gaps found; chapter 12's gesture row closed), 13.

---

## 6. Privacy, safety and accessibility

### 6.1 Rules

1. **Never an approval** (D5, ADR-G1): the closed list; the static scan (6.3); the gate tests (section 8).
2. **No picture and no hand point is kept or sent** (ADR-19): frames live in the camera's one canvas and the engine; points stay inside the use case; R7's "no picture leaves" suite runs on every new file; the gesture files make no request at all.
3. **Off by default, per device, tap-only start;** "cameras off", the page hidden and the chips always end it.
4. **People in view:** anyone near can gesture (D12); only harmless commands.
5. **A person decides:** every gesture's action also has its button; "That was wrong" is counted.
6. **Untrusted input:** a gesture is a request, never an instruction to the brain: no gesture reaches the chat, the AI or a tool.

### 6.2 The fixed lines (builders copy them)

| Where | Lines |
|---|---|
| The card | "Gestures on this device" · "Off by default. JARVIS looks only while Gesture mode is on, and only on this device." · "Pictures and hand points stay on this device and are never kept. Only counts are kept, in this browser." · "A gesture never approves, pays, sends or deletes anything." · "Volume changes JARVIS's voice only, not your device's." |
| The chip | "Show an open hand to wake gestures" · "Hold still…" · "Now make a fist" · "Listening for a gesture · 8 s" · "Next ✓" (each command's word) · "Nothing to say yes to now." · "Nothing to go next to here." · "Nothing to stop now." · "Paused while you type" · "Gestures stopped: the camera is used by {coach}." · "Gestures stopped: cameras off." · "Gestures stopped: no hand seen for 10 minutes." · "That was wrong" |
| Practice | "Practice: nothing happens, JARVIS only shows what it sees." · "No hand seen. Come closer, about an arm's length from the camera." |
| The Book | "Gestures" (the button) · "Open hand: pause. Swipe left: next page. Swipe right: back." |

### 6.3 The approval scan

`tests/test_r8_2_never_approves.py` (I0): every R8.2 console file may not name `JarvisDecisions`, `JarvisPasskey`, `/v1/approvals`, `parts.send`, `parts.sos`, `fetch(`, `XMLHttpRequest`, `sendBeacon` or any `/v1/` path (`console-gesture-page.js` excepted only for the camera's own three routes, `/v1/camera/spots`, `/v1/camera/off` and `/v1/camera/health`, the only ones its transport lets through); `GESTURE_IDS` equals the frozen five; `JarvisVoiceCommands.gesture` refuses every other registered id (`camera.off`, `sos.open`, `systems.check`, `device.switch`, `coach.track`, `kitchen.watch`, `kitchen.tiffin`, …). Negative controls that must be caught: a dispatcher mapping thumbs up to an approval card's Approve; `gesture('sos.open')` accepted; a gesture file calling `fetch`.

### 6.4 Accessibility (D11)

WCAG 2.2's 2.5.4 Motion Actuation (S6): every gesture's action has a button, and gestures are off by default and off in one tap. Either hand, seated or standing. Hold time Longer for a slower or shakier hand. Swap left and right. Practice to learn without effect. The chip's words are announced politely to screen readers and never depend on colour. No flashing; reduced motion respected.

---

## 7. Build: one plan, one pull request

Branches from `main` once he has answered at the approval stop. Every branch is pushed as soon as it has a commit. After I0, no two builders own the same file; a seam file changes only with a contract line in `docs/plans/r8-2-integration/I0-SEAMS.md`.

### 7.1 I0 seams (`r8-2-i0`)

| # | Seam | File(s) | Owner after I0 |
|---|---|---|---|
| S1 | The held look: `JarvisCamera.hold(owner) → release()` (a held look survives `stop('panel')` only); `OWN` gains `.gst-start`; R7's pins (`getUserMedia` only in this file) still hold | `src/jarvis/api/static/console-camera.js`, `tests/test_r7_b_console.py` | I0 (frozen) |
| S2 | `JarvisVoiceCommands.gesture(id, ctx)` and `GESTURE_IDS`; "gestures off" and "stop gestures" end it (phrases beside `camera.off`'s rule) | `console-voice-commands.js`, `src/jarvis/voice/commands.py`, `tests/test_r5_seams.py` | I0 (frozen) |
| S3 | The volume contract: `JarvisVoiceVolume` (stub), the speaker reading it | `console-voice-volume.js` (new), `console-voice-speech.js` | I0, then B |
| S4 | The Book players' contract lines: `JarvisBookChapter.page`, `.pause`; `JarvisBookShow.step` | `console-book-chapter.js`, `console-book-show.js`, R6.4's `I0-NOTES.md` | I0, then C |
| S5 | The guards: `PANELS` += `console-gesture.js`, `console-gesture-card.js`, `console-gesture-page.js`; the use-case guard on `console-gesture-use.js`; the pure guard on `console-gesture-rules.js` | `tests/test_r13_seams.py`, `tests/r7_fakes_b.py`, `tests/test_r8_console_seams.py` | I0 |
| S6 | Loading: one entry in `console-r7.js`'s `MODULES` (its 99 lines kept); `R82_ASSETS` joined into `APP_ASSETS` | `console-r7.js`, `src/jarvis/api/console_r82_assets.py` (new), `src/jarvis/api/console.py` | I0 |
| S7 | `?do=gestures` (opens Camera → Cameras at Gestures, never the camera): `LAUNCH_WORDS` + `gestures` and its pins | `src/jarvis/mobile/ports.py`, `console-r7-links.js`, `tests/test_r9_console_seams.py`, `tests/test_r7_a_push.py` | I0 (frozen) |
| S8 | The never-approves scan (6.3) | `tests/test_r8_2_never_approves.py` (new) | I0 |
| S9 | Fixtures: hand-point sequences in Node, from R8's `tests/fixtures/r8/hands.mjs`, tuning and held-out seeds apart; the rows' checks written here | `tests/fixtures/r8_2/gestures.mjs`, `tests/r8_2_fakes.py`, `docs/plans/r8-2-integration/I0-SEAMS.md`, `ROWS.md` (new) | I0 (builders add scene files) |
| S10 | The Book pages' camera check (4.10): a browser test that "cameras off" reaches `/book/read`; D14's fallback decided here | `tests/browser/test_r8_2_book_switches.py` (new) | I0 |
| S11 | **Version 10.0.x → 8.2.0**, every pin first (`grep -rnE '__version__ ==\|"version"\] ==\|release\.version' tests`), the plan-order pins that name R10's plan | `src/jarvis/__init__.py`, those tests | I0 |

No server route, model, Firestore collection, keyring purpose or Privacy row is added (D10).

### 7.2 Builders (parallel, after I0 is pushed)

| Builder | Branch | Owns (files) | Tests |
|---|---|---|---|
| **A** the recogniser and its evals | `r8-2-a` | `console-gesture-rules.js`, `console-gesture-use.js` (new) | `tests/test_r8_2_a_rules.py` (Node: each shape, swipe, hold, the wake, quiet times, mirrored and side), `tests/fixtures/r8_2/ordinary.mjs`, `evals/r8_2/gestures.py` |
| **B** Gesture mode, the closed list, the chip, the card, Volume (after the mockups) | `r8-2-b` | `console-gesture.js`, `console-gesture-act.js`, `console-gesture-card.js`, `console-gesture.css` (new); the Gestures card's one mount line in `console-camera-setup.js`; `console-voice-volume.js`; the Volume row in `console-voice.js` | `tests/test_r8_2_b_driver.py` (Node: rates, holds, every end, the pauses, the 10 minutes), `test_r8_2_b_act.py` (the table, the gates, nothing else reachable), `test_r8_2_b_volume.py`, `tests/browser/test_r8_2_gestures.py` (a fake camera and a fed hand stream: every chip state, "cameras off", a hidden page, a coach taking the camera; 390 × 844 and 1440 × 900, Night and Day; the visual gate `tests/browser/test_ui_audit.py`) |
| **C** the Book (Q3; after the mockups) | `r8-2-c` | `console-gesture-page.js` (new); the players' `page`, `pause`, `step` and their Gestures buttons; `book.html`, `book-read.html` | `tests/test_r8_2_c_book.py`, `tests/browser/test_r8_2_book.py` (pause, next and back by a fed stream; a guest's show offers no button; nothing loads before the tap) |

### 7.3 The join, Book, ADD, review and pull request

1. **I1 join** (`r8-2-i1`): merges A, B and C; runs `evals/r8_2` (its line in `evals/run_all_mock.py`, held by a test); a smoke run through the real driver with a fake camera and fed hand streams, its screenshots compared with the approved mockups; the touched tests once.
2. **Book writers** (`r8-2-book`): the guide's cards (C110–C112, numbers at the join), `scripts/arch_coverage.json`, every page and narration `pages --list` names, until `pages --check` and the narration check pass.
3. **ADD update** (kept privately, never committed): section 5's chapters; chapter 10 regenerated; the new pair on his Drive.
4. **One combined security and code review** (`r8-2-review`, fresh context; security-reviewer for the held look, the closed list, the Book pages' transport and the scan), then the one final check pass; `docs/plans/r8-2-integration/REVIEW.md`.
5. **PR** `v8.2.0 · R8.2 Gesture control · Mark <the building Workshop's>` (labels `release` and the Mark). R8.2 needs nothing more on GitHub's runners than R10 did.

---

## 8. Evals on held-out made-up hand points

- **The fixtures** (`tests/fixtures/r8_2/*.mjs`, Node, seeded, CI only; tuning and **held-out** seeds kept apart): R8's 21-point hand animated through each gesture with variation (left and right hand; palm length 0.08–0.30 of the frame; roll ±30°, yaw ±40°; slow and fast; 8, 12 and 15 frames a second; point jitter at three levels; 10 % of frames missing; a hand entering and leaving), and **ordinary movement**: typing pauses, reaching for and drinking from a cup (R8's `waterDay` in `tests/fixtures/r8/desk_sequences.mjs` reused), touching the face and hair, talking with the hands, waving on a video call, holding and tapping a phone, eating, stretching, clapping, pointing at the screen, adjusting glasses, a second near hand passing. At least **20 held-out hours** of ordinary movement and **200 held-out performances of each gesture**.
- **The suite** (`evals/r8_2/gestures.py`, run by `evals/run_all_mock.py`): the bars of section 2 per gesture and per slice, the false-trigger rates, the latency, the CPU figures from R8's setup test on fakes (the real figures are his, section 10). **Broken-on-purpose controls that must fail:** a recogniser with no hold (fires on one frame); one with no wake; a swipe without the 0.8 s refusal (the hand coming back reads as "back"); a thumbs up accepted with no question open; a dispatcher reaching `sos.open`; a tally holding a hand point.
- **Gate tests (deterministic, all must pass):** the closed list (section 4.7); "cameras off", the lock from another tab, a hidden page, the switch, a coach starting and 10 minutes with no hand each end Gesture mode; the camera never starts without a tap; nothing is requested from the server by any gesture file; the counts hold numbers only.
- **What CI can't prove:** the hand model's detection in his light, on his skin and at his distance (S3 gives no per-group figure; S2's figures are the classifier's). That is his live check (section 10); nothing of his is uploaded or committed.

---

## 9. Screens needing mockups

Three screens on this branch under `docs/plans/r8-2-mockups/` (never merged with the plan; the Workshop splits them), in the console's own CSS and components, Night and Day, phone 390 × 844 and laptop 1440 × 900, with an `INDEX.md`:

1. **Camera → Cameras → Gestures card:** off (the default, with the promise lines); on (Start gesture mode, the eight gestures with drawn hands, Hold time, Swap left and right, today's counts, Clear); Practice (the shape it sees, "No hand seen").
2. **Gesture mode over the console:** the chip beside "Camera on" in each state: waiting for a hand, the wake's ring ("Hold still…", "Now make a fist"), "Listening for a gesture · 8 s", "Stop ✓" while JARVIS was talking in Chat, "Next ✓" on Camera → Kitchen's cooking steps, "Nothing to say yes to now.", "Paused while you type", "Gestures stopped: cameras off."
3. **The Book's chapter player with Gestures** (Q3): the Gestures button in its control bar, the chip while it runs, "Pause ✓" after an open hand.

Voice → On this device → Volume uses the panel's existing select row (no mockup).

**As drawn** (this branch, `docs/plans/r8-2-mockups/INDEX.md`): `png/1-gestures-card-phone-{night,day}.png` and `png/1-gestures-card-laptop-on-{night,day}.png`; `png/2-gesture-mode-phone-{night,day}.png` and `png/2-gesture-mode-laptop-next-{night,day}.png`; `png/3-book-player-phone-{night,day}.png` and `png/3-book-player-laptop-running-{night,day}.png`; every shot on `contact-sheet.png`. All 56 shots pass the kit's checks (contrast, cut text, overflow, 44 px phone targets).

---

## 10. Owner steps after deploy (plain, numbered)

1. **Switch it on (1 minute):** on the laptop, open JARVIS in Chrome → **Camera** → **Cameras** → **Gestures** → switch on **Gestures on this device**.
2. **Practice (3 minutes):** tap **Practice**, allow the camera if Chrome asks, sit as you normally do and try each gesture: the screen shows what it sees. Nothing happens in Practice.
3. **Try it (5 minutes):** tap **Start gesture mode**. Ask JARVIS something by voice; while he answers, show an open hand: he stops. Wake gestures (open hand, hold, fist), then point up twice and down twice. Do each of the eight gestures 10 times and count how many worked.
4. **Ordinary work (one hour):** leave Gesture mode on while you work normally; tap **That was wrong** whenever something happened you didn't mean.
5. **On the phone (5 minutes):** the same in the JARVIS app: Camera → Cameras → Gestures → on → Start, the phone propped up in front of you (for example beside the stove, with Cooking steps running: wake, then swipe left for the next step).
6. **Tell Claude** how many of the 10 worked for each gesture, and how many "That was wrong" taps the card shows for the hour. Nothing of yours is uploaded.

---

## 11. Risks, cost and known limits

1. **Accidental commands (the "Midas touch", S7):** the two-step wake, holds, nearness, quiet times after a command and while typing, and harmless commands only; the false-trigger bar on 20 held-out hours; his hour of ordinary work is the live proof.
2. **Missed gestures in poor light, at a distance or at an angle:** the hand model needs a hand near the camera (about an arm's length to 1.5 m); Practice shows what it sees; Hold time Longer; the Gesture Recognizer is the named upgrade for still shapes (4.3).
3. **Fairness:** the rules use geometry only, but the hand model's detection may differ by skin tone and light; Google gives no per-group figure for the hand model (S3), only for the classifier (S2); his live check, and the upgrade path, cover it.
4. **Anyone in front of the camera can gesture** (no face matching on a device): harmless commands only; the wake and nearness.
5. **A held camera left on:** both chips always visible, 10 minutes with no hand, a hidden page, "cameras off" from any device; the hold is a seam with its own security review.
6. **CPU and battery:** 5 a second with no hand; the setup test decides a slower device's rates; 10 minutes with no hand ends it.
7. **The Book's pages lack the camera's off switches today:** I0 proves the transport first, else the Book part moves to a follow-up (D14).
8. **Directions can confuse** (a mirrored picture): Next is his own leftward move; Swap left and right; Practice shows the direction.
9. **Swipes and the hand coming back:** the 0.8 s refusal; the bar on "another command fired".
10. **Volume is JARVIS's voice only:** a page can't change the device's volume; the card says so.
11. **Nothing ran on his devices:** every bar is on made-up hand points; his steps are the live proof.
12. **Version and numbers:** `v8.2.0`, the ADR and card numbers are provisional while two other plans are being written.

**Cost:** ₹0 a month. Everything on the laptop and the phone with the hand model JARVIS already pins, fixed rules, the browser's tone and JARVIS's existing voice, no server call, no new account, key, secret, model download or paid call, nothing to buy. Built on the Claude subscription.

---

## 12. What checking the code found

1. **R8's `hands` task is everything a gesture needs to see**, already pinned and checked; and the vendored runtime 1.2.3 already holds `GestureRecognizer`, so the upgrade (4.3) needs one model file and no runtime change.
2. **The Camera panel stops the camera whenever it closes** (`console-camera-panel.js:stopLive`), so a gesture look can't follow him to Chat or the Book without a new rule: the held look (S1, ADR-G2).
3. **The command router listens to spoken words only** (`handle` refuses anything but `source: 'voice'`), so gestures need their own door with a closed list (S2) rather than pretending to be speech.
4. **Approval cards are one press away from many places;** a closed list and a static scan, not a deny-list, keep gestures away from them (6.3).
5. **No volume setting exists** (only ducking), and the browser voice is always at full volume: "louder" needs a small new setting (D9, S3).
6. **The Book's player and tour are separate pages** without the camera, the engine or the console's transport; their files sit at 336 and 350 of their 400 lines (S4, S10).
7. **Every live look on the desk webcam is a hand or body exercise,** so gestures can't ride along on them (D6).
8. **The reaction game's and rehab's hand geometry** (`console-coach-handrehab.js`) gives the finger bend the rules reuse.
9. **JARVIS has no slides;** the Book's short tour is its slide show.
10. **The Media panel's YouTube player has no control channel** (Stop removes it), so "pause the video" isn't offered.
11. **The ADD's numbers:** ADR-79, C109 and G122 are the last; R12's and R13.3's plans are being written at the same time, so this plan's numbers are given at the join.

---

## 13. Questions for the approval stop

Each has a safe default; "go with the defaults" answers all five.

- **Q1 · Approve this build prompt?** "This is the detailed build prompt you asked for on 14 Nov: shall the Workshop build it as written?" Default: **yes, as written**; the Workshop places it among the free builds in the order you choose.
- **Q2 · The screens.** "Do the three screens look right?" Default: **approved as drawn**; the builders build exactly from them.
- **Q3 · The Book.** "Should gestures also work in the Book's narrated chapters and its short tour (open hand to pause, swipe for the next or previous page)?" Default: **yes**, for your own opens only (not a guest's show); if the camera's off switches can't reach the Book's pages, that part comes right after and you'll be told.
- **Q4 · Volume by pointing.** "Should pointing up and down make JARVIS's voice louder and softer? It changes only JARVIS's voice, not your phone's or laptop's, and adds a Volume choice to Voice settings." Default: **yes**.
- **Q5 · Which way is "next".** "Should moving your hand to the left mean Next, as on a phone's screen?" Default: **yes**; a setting swaps it.

---

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v8.2.1 | 7 Dec 2026, 03:30 IST | R8.2 | First edition: the build prompt for row 376 (his ask of 14 Nov 2026), research and drafting only: public sources S1–S8 (MediaPipe's Gesture Recognizer and hand landmarker, the web guide, the runtime's version, WCAG 2.2's 2.5.4, wake gestures, Gunslinger); the acceptance tests and bars; decisions D1–D15; R8's `hands` plus fixed rules (the Gesture Recognizer as the upgrade path); the eight gestures and the two-step wake; the closed list of five commands and the never-approves scan; Gesture mode, held across panels; the chip; Volume; the Book's pages; counts on the device only; ADR-G1 to G3; I0 seams S1–S11; builders A–C; evals on held-out made-up hand points; three mockups; owner steps; ₹0; risks; what checking the code found; five questions for the approval stop | 🛠 Mark XXVIII |
