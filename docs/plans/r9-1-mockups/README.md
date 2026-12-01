# R9.1 mockups: Your kitchen camera, the four screens

Version v9.1.1 · 2 Dec 2026, 03:25 IST · Release R9.1 · Status: Draft · Owner: 🛠 Mark XXVIII

Mockups only, for the owner's approval stop (the R9.1 plan's D13). No product code. They show where each new screen
lives, what it says and how it looks in every key state, in the console's own look (Workshop theme), Night and Day,
laptop 1920 × 1080 first (the kitchen camera is read on the home laptop) and phone 390 × 844 (results and the warning
reach the phone too). They follow the R9.1 plan as drafted (`docs/plans/r9-1-kitchen-camera.md` v9.1.1 on
`r9-1-plan`): each coach its own session (D6), the spots marked on the home laptop's own page (D3, its default), the
tiffin lists in Helpers → Kitchen (4.9), the warning spoken by the open screen and pushed to the phone (D7).
The kitchen camera's pictures never leave the home laptop; the phone gets only words and numbers, and no screen here
shows a live picture: results are words, numbers and drawn maps.

**Contact sheet:** [`contact-sheet.png`](contact-sheet.png): every shot of the four screens, small, on one page.
**Key shots:** `png/1-kitchen-camera-laptop-live-night.png`, `png/2-setup-taps-laptop-tiffin-day.png`,
`png/3-live-results-phone-night.png`, `png/4-boil-over-laptop-warn-day.png`.

## Where they live (no new dock tab, ADR-35)

| Screen | Where | Opens from |
|---|---|---|
| 1. Kitchen camera | Camera panel → **Kitchen** tab (R9's) → a new two-way choice at its top: **Kitchen camera** (first) · Photo coaches (R9's pane, unchanged) | Camera tab; "Jarvis, check the tiffin", "Jarvis, watch the pot" (each opens this view first) |
| 2. Marking the spots | The **home laptop's own page**, `localhost:8098/kitchen` (the bridge's local app, the Faces page's sign-in), in the console's look; the packing list in the console's **Helpers → Kitchen → Tiffin lists** | The link in screen 1's "Set-ups on the home laptop"; Helpers tab → Kitchen |
| 3. What they found | Camera → Kitchen → Kitchen camera, under the six coaches ("What they found") | Screen 1; the phone's alert opens it |
| 4. Boil-over warning, cooking steps | The warning: a banner above every panel, on whichever screen is open (laptop or phone); cooking steps: a card in screen 3's list | Boil-over watch; Cooking steps' Start |

## Files

| File | What it is |
|---|---|
| `kitchen-camera.html` | Screen 1. `?v=laptop\|phone&s=night\|day&st=none\|ready\|live` |
| `setup-taps.html` | Screen 2, laptop. `?v=laptop&s=…&st=tiffin\|list\|lid\|batter\|pot` |
| `live-results.html` | Screen 3. `?v=laptop\|phone&s=…&st=packing\|cooking\|unsure` (laptop) and `tiffin\|latch\|prep\|batter\|unsure` (phone) |
| `boil-over.html` | Screen 4. `?v=laptop\|phone&s=…&st=warn\|steps` |
| `png/<n>-<page>-phone-{night,day}.png` | the phone states of a screen side by side (screens 1, 3 and 4) |
| `png/<n>-<page>-laptop-{night,day}.png` | the laptop states of a screen side by side: each state's front panel (with the banner when shown), cut from its 1920 × 1080 shot at full size |
| `png/1-kitchen-camera-laptop-live-*.png`, `png/2-setup-taps-laptop-tiffin-*.png`, `png/4-boil-over-laptop-warn-*.png` | one whole 1920 × 1080 frame per screen and theme, for the context (screen 3's laptop states are all in its strip) |
| `contact-sheet.png` | all 44 shots, small |
| `kit/kit.css`, `kit/kit.js` | made by `tools/kit.py`, linked by every page (R9 copied its kit into each page; one shared copy keeps the branch small): the console's own CSS and OFL fonts, then the scripts below |
| `tools/kit.py` | copies the console's own stylesheets verbatim from `src/jarvis/api/static` (`console.css`, `console-deck.css`, `console-memory.css`, `console-voice.css`, `console-vitals.css`, `console-helpers.css`, `console-camera.css`, `console-coach.css`, `console-camera-setup.css`, and R9's built `console-kitchen.css`), comments stripped, fonts inlined |
| `tools/r91-common.css` | the only new styling: the pieces these screens add, in the console's tokens only |
| `tools/deck.js` | R9's deck stand-in (top bar, ruler, rails, Core, dock or tab bar), with this morning's time, the Core's own alert state, a page-level banner slot, the Helpers frame, and the home laptop's own page (`localPage`) |
| `tools/pics.js` | the drawn stand-ins for what the kitchen camera sees (the tiffin box empty and packed, its lid and clips, the batter jar, the stove and pot); no photo, no person, no brand |
| `tools/kcam.js` | the screens' shared pieces: the Kitchen camera view, the six coaches, the cards, the maps, the chart, the banner, the set-up page and the tiffin list |
| `tools/shoot.py` | takes every shot with Playwright, checks each one, builds the strips, the laptop cuts and the contact sheet |
| `tools/squash.py` | R8's: shrinks the PNGs in place (a 256-colour palette, dithered); R9.1 adds `--flat` (no dithering) for the contact sheet only |
| `.gitignore` | keeps `shots/` (the 44 single shots and their cuts) and `tools/check-report.json` out of git |

## How they were made, and how to shoot them again

R9's method (itself R8's). Each page is plain HTML that opens on its own in a browser from this folder. From
`docs/plans/r9-1-mockups/`:

1. `python3 -I tools/kit.py` (standard library; writes `kit/kit.css` and `kit/kit.js` from the console's files at `main` @ `50a268a` and the tools)
2. `python -I tools/shoot.py` with Playwright 1.63 and its Chromium; `--only <page>` for one screen, `--sheet-only` to rebuild the strips and the sheet from `shots/`
3. `python3 -I tools/squash.py png/*.png` and `python3 -I tools/squash.py --flat contact-sheet.png` (Pillow)

The markup uses the console's own classes: the panel chrome, `.hp-tabs` / `.hp-pane` / `.hp-sec` / `.hp-row`, the
Cameras pane's camera row (`.r8-cam`, `.r8-health`, a dot AND words), `.r8-progs`, the Desk pane's session rows
(`.hp-row.r8-sess`), `.vt-card.r8-card` (amber `.r8-warn` as R8 and R9 use it), `.vt-chip` with `data-status`,
`.tiles`, `.r8-big`, `.mbar`, `.r8-checks` (a mark AND a word on every line), `.r9-steps`, `.r9-say`, `.vopt`,
`.seg`, `.btn.sact`, `.bnote`, `.r8-promise`, the BP card's urgent box (`.bnote.bad.r8-bp-steps`) and its chart and
key (`.r8-bp-chart`, `.r8-bp-key`, `.r8-bp-every`).

## What each screen shows (each state in Night and Day)

### 1. Camera → Kitchen → Kitchen camera (laptop and phone)

| # | State | What it shows |
|---|---|---|
| 1 | No kitchen camera yet (phone) | The two-way choice, Kitchen camera first. The promise: the kitchen camera's pictures stay on the home laptop; this phone gets only words and numbers. "No kitchen camera yet" (about ₹2,000, his to buy) and three steps: check it in Camera → Cameras → Check a camera (it must pass with its internet blocked); add it, spot Kitchen, tap Allow the kitchen coaches; mark the spots on the home laptop. **Open Cameras.** The six coaches listed, each "Waits" with what it does. |
| 2 | Ready (laptop and phone) | The camera's row: **Kitchen camera · Not looking**, through the home kit, Kitchen spot, kitchen coaches allowed, "seen 07:20, its stream is closed until a coach starts", **Switch off**. **Set-ups on the home laptop**: tiffin box 1 (4 compartments, 1 beside, 4 clips), 6 prep bowls, pot 1's rim, batter jar 1's 3 marks, and where they were marked. The six coaches, each its chip, one-line state and its own **Check** (tiffin, lid clips) or **Start**: the tiffin list "School tiffin", the clips, prep (pick a recipe), the batter (says when it has doubled; last +45 %), Boil-over watch (up to 2 hours) with the fixed line **"This is an extra warning only. It is not a fire or gas detector."** under it, Cooking steps (voice-guided, runs with Boil-over watch). |
| 3 | A session on (laptop and phone) | The camera's row says **Camera on**, "watching for 4 coaches · 2 frames a second". Each coach's state: Missing 1 (compartment 4, curd, looks empty), 3 of 4 (clip 2 open), 5 of 7 (until 08:36), +38 % (a check every 5 minutes), Calm (until 09:28), Step 3 of 6; **Stop** on each running one; "Jarvis, cameras off" ends them all. |

### 2. Marking the spots on a still (laptop)

The home laptop's own page, `localhost:8098/kitchen`, "This laptop only", in the console's look: one wide panel, a tab
per kind (Tiffin box, Clips, Prep bowls, Pot, Batter jar), the still on the left with his marks in the accent
colours, the steps and what is marked on the right. Over every kind: **"This still stays on this laptop.** It is held
in memory while you mark it, never saved or sent anywhere, and dropped when you save. Only your marks are kept here,
as numbers." Under every still: the keyboard way (Tab to a mark, arrows move it, Shift and the arrows resize it).

| # | State | What it shows |
|---|---|---|
| 1 | Tiffin box | The empty, open box on its taped spot: the box's outline (B), compartments 1–4 (dashed, numbered) and beside spot S1; the three steps; Box outline, Compartments 1 to 4, Beside spot 1: Marked; "What goes where is your packing list, in JARVIS → Helpers → Kitchen → Tiffin lists. This page never sees its words." **Save box 1**, Take a new still. |
| 2 | The packing list (Helpers → Kitchen) | **Tiffin lists** in the console: the list's name ("School tiffin"), its box, the items to tick, each with where it goes: rice (1), dal (2), cabbage thoran (3, his own words), curd (4), spoon (beside 1); pickle and water bottle not packed; add an item; **Save list**, Check the tiffin now; "Your words stay sealed in JARVIS. The home laptop gets only the numbers." |
| 3 | Clips | The closed box, every clip shut: four 44-point marks on the clips (top, right, bottom, left), clip 4 just placed; next: open every clip and take a second still, so it knows open from shut on his box; **Take the open still**. |
| 4 | Batter jar | The jar against the wall tiles: Top, Start · today (35 % of the jar), Bottom, each a line with its word; "Tell me when it has risen" +50 / **+100** / +150 / +200 %; checked every 5 minutes; **Save jar 1**. |
| 5 | Pot | The stove from above, the pot on its burner: the rim inside four corners ("Rim · pot 1"); an optional lid-on still ("so I say 'Lid on' instead of guessing"); the fixed extra-warning line; "Keep the camera at least a metre from the flame. I never control the stove." **Save pot 1**. |

### 3. What the coaches found (laptop and phone)

Under the coaches, "What they found", one card each (laptop: tiffin and clips; prep and batter; not sure).

| # | Card | What it shows |
|---|---|---|
| 1 | Tiffin check | **Missing: curd.** Checked 07:31 against "School tiffin": compartment 4 looks empty; it checks that each place holds something, not what it is. A map of the box: Rice ✓ Seen, Dal ✓ Seen, Cabbage thoran ✓ Seen, Curd ◆ Looks empty, Spoon beside ✓ Seen. **Confirm** / It's there. |
| 2 | Lid clips | **3 of 4 clips latched. Clip 2, on the right, is open.** A map of the lid: each clip its number, side and word (✓ Shut, ◆ Open). **Check again** / It's shut. |
| 3 | Prep checklist | Vegetable upma: **5 of 7 seen** and a bar; each ingredient its bowl and word (Seen; mustard seeds "You ticked"; curry leaves "Not yet", bowl 6 still empty); 5 seen, 1 you ticked, 6 min so far; Tick curry leaves, **Done**; "Your ticks always win. The minutes it took are kept." |
| 4 | Batter rise | **+38 % since 21:40**, slower since 05:00 (about 1 % an hour); the rise over 10 hours as a line (every half hour, checked every 5 minutes), its key, Every reading; +38 % rise, 46 bubbles, 1 % an hour now; "Your last batter rose 45 % (28 Nov). The same checks always give the same trend." |
| 5 | Not sure: please look | **Please look at clip 3.** Steam on the lid hides the bottom clip; the map says "? Not sure" on clip 3; **It's shut** / It's open; "Asked because I wasn't sure: I never guess a clip." |

### 4. The boil-over warning and cooking steps (laptop and phone)

| # | State | What it shows |
|---|---|---|
| 1 | The warning | A banner above every panel, fixed under the top bar, in the console's red (`--bad`) tokens with a 2 px border and a halo, role=alert, never closing by itself: **BOIL-OVER WARNING · 07:44**, the spoken line big, **"Your pot may boil over. Check the stove."**, "Said aloud now, even with Voice off, and sent to your phone · pot 1" (the phone: "Said aloud on this phone, even with Voice off"), **Dismiss** (64 px), Not boiling over (counted as a false alert), and **"This is an extra warning only. It is not a fire or gas detector."** JARVIS never controls the stove. The Core turns to its own alert state; in the pane the Boil-over watch card moves first and says the same. |
| 2 | Cooking steps, by voice | **Voice-guided**: "Watching the pot isn't reliable enough yet, so I go step by step when you say 'Jarvis, next'." **Step 3 of 6 · say "Jarvis, next"**, the step's words big, **Back** and **Next** (64 px), Repeat the step, the recipe's six steps (two done, the third now), and that Boil-over watch runs with it on the same pot. |

## Where the console lacks a piece (UI invented here, in its tokens and components)

1. **The two-way choice at the top of Camera → Kitchen** (Kitchen camera · Photo coaches), the console's `.seg.two`:
   R9's Kitchen pane has no second view.
2. **The page-level boil-over banner.** The console's only page-level banner is the amber privacy notice, and amber
   is kept for privacy and approvals; this one is the BP card's urgent box (`.bnote.bad.r8-bp-steps`) placed above
   every panel, with the console's `--bad` tokens, a halo in the `.dot.bad` way, and the spoken line at 28 px.
3. **The home laptop's own set-up page in the console's look** (the plan's D3): the bridge's only page today, Faces,
   has its own plain look. Here: the console's background, a bare top bar ("This laptop only", the address, Sign out),
   one wide panel with no move or close, the still beside the steps; his marks are new pieces (dashed boxes, numbered
   badges, lines with words, the rim's corners from R9's `.r9-corners`).
4. **Drawn maps instead of pictures:** the tiffin box's compartments and the lid's clips, words in every cell.
5. **Cooking steps' 64 px Back and Next:** the Workout session's `.r8-ctl` sizes, which live under `.r8-wo` only.
6. **No global "Camera on" chip for the kitchen camera:** the console's chip belongs to this device's camera, and a
   batter session runs all night; the camera's row says "Camera on" while any coach looks (the plan's 6.3).

## Design rules followed

- **The console's look, unchanged:** its stylesheets copied verbatim; the new pieces use only its tokens, fonts
  (Orbitron, Rajdhani, Share Tech Mono, the system sans) and components. Nothing in the console's own files changes.
- **ui-ux-pro-max** (nextlevelbuilder/ui-ux-pro-max-skill), used for checks only, not a new style: text contrast
  4.5:1 computed on every shot (lowest 4.70); never colour alone (every clip, compartment, ingredient and state is a
  word; the warning is words, an icon and a border); 44 px targets on the phone (checked on every shot) and the
  warning's Dismiss at 64 px; the drag set-up has a keyboard way ("dragging-alternative"); the warning is persistent,
  not a toast (its "Toast Notifications" rule: toasts are for non-critical messages); the trend chart has a time axis,
  a key, a summary in words and "Every reading" (its "Trend Over Time" chart rule); visible focus is the console's own
  `:focus-visible`; shots at the console's Motion Off with reduced motion, and nothing new moves.
- **Plain words** for a non-technical owner; not medical, not food safety (nothing says food is done or safe; the
  batter's rise is a measure); boil-over is an extra warning only, said wherever it shows.

## Check results

`tools/shoot.py`, 44 shots (20 phone, 24 laptop): no text below 4.5:1 (lowest 4.70), no cut text or label, no mark
outside its still, no icon past 24 px, no phone target under 44 px, no sideways overflow, no script errors. Every PNG
was also looked at, single shots and strips. Committed pictures, after squashing: 21 files, about 7.4 MB; the whole
folder about 7.8 MB.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.1.1 | 2 Dec 2026, 03:25 IST | R9.1 | First draft: four screens, 17 states (laptop and phone, Night and Day), drawn stills, the kit as one shared copy, laptop strips cut from the full frames, the checks (phone targets, marks inside the stills), `squash.py --flat` for the contact sheet; aligned with the R9.1 plan v9.1.1 (D3, D6, D7, 4.9) | 🛠 Mark XXVIII |
