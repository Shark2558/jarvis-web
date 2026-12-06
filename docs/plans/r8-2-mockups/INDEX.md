# R8.2 mockups: Gesture control, screens 1–3

Version v8.2.1 · 7 Dec 2026, 04:20 IST · Release R8.2 (provisional) · Status: Draft, for the owner's approval · Owner: 🛠 Mark XXVIII

Mockups only, for the owner's approval stop (the R8.2 plan's D13 and Q2, `docs/plans/r8-2-gesture-control.md` v8.2.1
on `r8-2-plan`). No product code. They live on the plan's branch under `docs/plans/r8-2-mockups/` and are never merged
with it: the Workshop splits them off. They use only the console's own stylesheets, copied verbatim, and its own
components (the status pill, the "Camera on" chip, `.hp-sec`, `.bopt` with `.bsw`, `.seg.two`, `.tiles`, `.bnote`,
`.btn.sact`, the Kitchen camera's Cooking steps card, the Book player's `.bk-*`); the only new styling is
`tools/r82-common.css` (places only, in the console's tokens). Night and Day; phone 390 × 844 first, laptop 1440 × 900
(one frame a screen for context). The hands are drawings (`tools/hands.js`): no photo, no person.

**Contact sheet:** [`contact-sheet.png`](contact-sheet.png): every shot of the three screens, small, on one page.
**Check pass:** all 56 shots pass the kit's checks (WCAG contrast of every text line, cut text, sideways overflow, a
label wider than its box, phone targets of at least 44 px, no console error).

## The screens

| # | Screen | In one plain sentence | Pictures |
|---|---|---|---|
| 1 | Camera → Cameras → **Gestures** (`gestures-card.html`) | Where you switch gestures on for this device (off until you do), start Gesture mode, practise without anything happening, see the eight gestures, set Hold time and Swap left and right, and see today's counts. | `png/1-gestures-card-phone-night.png`, `png/1-gestures-card-phone-day.png` (states: off, on, settings and counts, practice with a thumb up seen, practice with no hand), `png/1-gestures-card-laptop-on-night.png`, `png/1-gestures-card-laptop-on-day.png` |
| 2 | **Gesture mode** over the console (`gesture-mode.html`) | The small chip that tells you what JARVIS sees while Gesture mode runs: ready, the two-step wake, listening, "Stop" while JARVIS talks, "Next" on the cooking steps, "not now", paused while you type, and stopped by "cameras off". | `png/2-gesture-mode-phone-night.png`, `png/2-gesture-mode-phone-day.png` (nine states), `png/2-gesture-mode-laptop-next-night.png`, `png/2-gesture-mode-laptop-next-day.png` |
| 3 | The Book's chapter player with **Gestures** (`book-player.html`, Q3) | The Book's narrated chapters with a Gestures button in their own control bar, so an open hand pauses the narration and a swipe turns the page. | `png/3-book-player-phone-night.png`, `png/3-book-player-phone-day.png` (states: the button, Gesture mode on, paused by an open hand), `png/3-book-player-laptop-running-night.png`, `png/3-book-player-laptop-running-day.png` |

Voice → On this device → **Volume** (D9, Q4) is one more row in that section's existing select style: no mockup.

## What each state shows

| Screen | State (`?st=`) | What it shows |
|---|---|---|
| 1 | `off` | The default: the promise ("Off by default…"), **Gestures on this device** switched off, the eight gestures for reading, and "A gesture never approves, pays, sends or deletes anything." |
| 1 | `on` | Switched on: **Start gesture mode** and **Practice**, when it stops, the eight gestures with their drawn hands and what each does |
| 1 | `settings` | Hold time (Normal or Longer), Swap left and right, the volume note, **Today on this device** (Worked, Not now, That was wrong) with **Clear** |
| 1 | `practice` | Practice: "nothing happens"; the 21 hand points drawn as lines; "Yes · thumb up, seen for 0.6 s" |
| 1 | `practice-none` | Practice with no hand seen: "Come closer, about an arm's length from the camera." |
| 2 | `ready` | The chip under "Camera on": "Show an open hand to wake gestures" (on the phone it sits above the tab bar, so the panel's top stays readable) |
| 2 | `waking`, `fist` | The wake's ring filling ("Hold still…"), then "Now make a fist" |
| 2 | `listening` | "Listening for a gesture · 6 s" |
| 2 | `stop` | JARVIS was answering in Chat; an open hand stopped him: "JARVIS stopped talking." with **That was wrong** |
| 2 | `next` | Camera → Kitchen's Cooking steps (R9.1's card), step 4 of 6 after a swipe left: "Next step." |
| 2 | `notnow` | A thumb up with no question open: "Nothing to say yes to now." |
| 2 | `typing` | "Paused while you type" |
| 2 | `stopped` | "Jarvis, cameras off": "Camera on" is gone and the chip says "Gestures stopped: cameras off." |
| 3 | `button` | The player as today, with the Gestures button in its control bar (owner opens only) |
| 3 | `running` | Gesture mode on the Book: "Camera on" and the chip over the stage, "Open hand: pause. Swipe left: next page. Swipe right: back." |
| 3 | `paused` | An open hand paused the narration: "The narration is paused." with **That was wrong** |

## Files and how to shoot them again

| File | What it is |
|---|---|
| `gestures-card.html`, `gesture-mode.html`, `book-player.html` | The three screens: `?v=phone\|laptop&s=night\|day&st=<state>` |
| `png/<n>-<page>-phone-{night,day}.png` | Every phone state of a screen side by side (shot at 2x, drawn at 1.5x) |
| `png/<n>-<page>-laptop-<state>-{night,day}.png` | The one whole 1440 × 900 frame per screen and theme |
| `contact-sheet.png` | All 56 shots, small |
| `kit/kit.css`, `kit/book.css`, `kit/kit.js` | Made by `tools/kit.py`: the console's own CSS (and the Book page's) with its OFL fonts, then the tools below |
| `tools/kit.py`, `tools/shoot.py`, `tools/squash.py` | R10's tools, adapted: build the kit; take, check and arrange every shot (Playwright 1.63, Chromium); shrink the PNGs |
| `tools/deck.js` | R10's deck stand-in (7 Dec 2026, 19:40; the laptop at 1440 px, its dock's More as the console draws it there) |
| `tools/hands.js`, `tools/gesture.js`, `tools/r82-common.css` | The drawn hands, the screens' pieces and the only new styling |

From `docs/plans/r8-2-mockups/`: `python3 -I tools/kit.py`, then `python -I tools/shoot.py` with Playwright's venv,
then `python3 -I tools/squash.py png/*-phone-*.png png/*-laptop-*-day.png` and
`python3 -I tools/squash.py --flat png/*-laptop-*-night.png contact-sheet.png` (Pillow).

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v8.2.1 | 7 Dec 2026, 04:20 IST | R8.2 | First edition: screens 1–3 (Gestures card, Gesture mode's chip, the Book's player with Gestures), Night and Day, phone and laptop, for the approval stop | 🛠 Mark XXVIII |
