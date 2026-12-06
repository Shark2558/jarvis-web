# R12 part 1 mockups: Home modes & home-camera watch

Version v12.0.1 · 7 Dec 2026, 05:20 IST · Release R12 (part 1) · Status: Draft · Owner: 🛠 Mark XXVIII

Mockups only, for the owner's approval stop (the R12 plan's D25 and Q1, `docs/plans/r12-home-modes.md` v12.0.1 on
`r12-plan`). No product code. This branch is never merged. Every screen is drawn with the console's own stylesheets
(copied verbatim) and its existing components; the only new styling is `tools/r12-common.css`, which places them using
the console's tokens. Night and Day; phone 390 × 844 and desktop 1440 × 900. Made-up people, pets and devices (Amma,
Achan, Anu; Bruno the dog, Coco the cat; "Laptop", "Phone", "Living-room laptop", "Anu's phone"). No photo, no person,
no brand: the room on the home laptop's page is a drawing.

**Contact sheet:** [`contact-sheet.png`](contact-sheet.png): every shot (62 phone, 18 desktop), small, on one page.

## The screens (one plain sentence each)

| # | Screen | Where it lives | States | What it shows | Pictures |
|---|---|---|---|---|---|
| 1 | Modes | Integrations → **Modes** (a new card, first); the mode pill in the top bar | nothing on · do not disturb · inside quiet hours · Alerts after R12 | One card to turn on do-not-disturb for a time, set the one quiet-hours window, start guest mode or a child's mode on this device, and see what still reaches you; the Alerts card now points to it. | `png/1-modes-phone-{night,day}.png`, `png/1-modes-desktop-dnd-{night,day}.png` |
| 2 | Your devices | Integrations → **Your devices** (a new card after Phone app); the chat | the list · rename · sign out one device · a new device · Continue here | Every device signed in, with its name, last use and mode, to rename it or sign one out; a new device asks whose it is; the chat offers to continue a conversation from another device. | `png/2-devices-phone-{night,day}.png`, `png/2-devices-desktop-list-{night,day}.png` |
| 3 | The restricted console | `/guest`: what a guest's or a child's device shows | start guest mode · the guest's console · leave (passkey) · a child's console · switched off and blocked · outside hours · the caring line | A simple JARVIS with chat and voice only, where a guest gets general answers and nothing personal, a child gets only what the parent allowed, and leaving needs the owner's passkey. | `png/3-restricted-phone-{night,day}.png`, `png/3-restricted-desktop-{guest,child}-{night,day}.png` |
| 4 | Children | Approvals → Permissions → **Whose permissions: You · Anu · Add a child** | add a child · what Anu may do · topics and sites · Anu's log | The parent adds a child with their yes, chooses Allowed or Never for each skill (sending, money, cameras and personal things locked Never), picks the topics to keep away from, and reads the child's log. | `png/4-children-phone-{night,day}.png`, `png/4-children-desktop-rows-{night,day}.png` |
| 5 | Pets | Home → **Pets** (under the alarm); the home laptop's page `localhost:8098/areas` | the card · a keep-out alert · set-up · the laptop's areas page | Where each pet was last seen and when, today's hours, food, water and walks with Fed ticks, a keep-out alert, and the areas marked once on the home laptop. | `png/5-pets-phone-{night,day}.png`, `png/5-pets-desktop-{card,areas}-{night,day}.png` |
| 6 | Fall watch | Home → **Fall watch** (under Pets) | built but off · set-up with each yes · on, watching a room | Fall watch stays off until it passes its safety test, then is set up for one person in their room with their own yes and the yes of others who use the room; always "an extra alert only". | `png/6-fall-watch-phone-{night,day}.png`, `png/6-fall-watch-desktop-setup-{night,day}.png` |
| 7 | The fall alert | A banner above every panel of every open console; his phone | the console asks aloud · his phone rings · his phone, the app · they said they're fine · no answer, SOS | The console in the room asks "Are you okay? Say 'I'm fine' or tap.", his phone rings with an urgent alert, and he is told whether they answered or that nobody did, with SOS one tap away. | `png/7-fall-alert-phone-{night,day}.png`, `png/7-fall-alert-desktop-ask-{night,day}.png` |

## Files

| File | What it is |
|---|---|
| `modes.html` | Screen 1. `?v=phone\|desktop&s=night\|day&st=off\|dnd\|quiet\|alerts` |
| `devices.html` | Screen 2. `?…&st=list\|rename\|signout\|trust\|continue` |
| `restricted.html` | Screen 3. `?…&st=start\|guest\|leave\|child\|blocked\|hours\|caring` |
| `children.html` | Screen 4. `?…&st=add\|rows\|topics\|log` |
| `pets.html` | Screen 5. `?…&st=card\|keepout\|setup\|areas` (`areas` is the home laptop's own page: desktop only) |
| `fall-watch.html` | Screen 6. `?…&st=gate\|setup\|on` |
| `fall-alert.html` | Screen 7. `?…&st=ask\|push\|owner\|fine\|noanswer` |
| `png/<n>-<page>-phone-{night,day}.png` | every phone state of a screen side by side (shot at 2x, drawn at 1.5x) |
| `png/<n>-<page>-desktop-<state>-{night,day}.png` | the desktop frames, 1440 × 900, as shot |
| `kit/kit.css`, `kit/kit.js` | made by `tools/kit.py`: the console's own CSS and OFL fonts, then the tools' scripts |
| `tools/kit.py` | copies the console's stylesheets verbatim from `src/jarvis/api/static` (19 sheets, in the console's load order) |
| `tools/r12-common.css` | the only new styling (builder E's `console-household.css` and `console-guest.css`), in the console's tokens |
| `tools/deck.js` | R10's deck stand-in, with a settable clock, the mode pill, the restricted console's one-tab dock, the Home panel's frame and R9.1's home-laptop page |
| `tools/pics.js` | the drawn living room for the areas page |
| `tools/r12.js` | the seven screens' pieces and the plan's fixed lines (section 6.2), word for word |
| `tools/shoot.py` | takes every shot with Playwright, checks each one, builds the strips and the contact sheet |
| `tools/squash.py` | R8's: shrinks the PNGs in place (`--flat` for the night desktop frames and the contact sheet) |

## How they were made, and how to shoot them again

From `docs/plans/r12-mockups/`: `python3 -I tools/kit.py`; then `python -I tools/shoot.py` with Playwright 1.63 and its
Chromium (`--only <page>` for one screen; `--sheet-only` rebuilds the strips and the sheet from `shots/`, unsquashed);
then `python3 -I tools/squash.py png/*-phone-*.png png/*-desktop-*-day.png` and
`python3 -I tools/squash.py --flat png/*-desktop-*-night.png contact-sheet.png` (Pillow).

## Design rules followed

- **The console's look, unchanged:** its stylesheets copied verbatim; new places use only its tokens, fonts and
  components. Modes wears the Alerts card's look (`.integ.alerts`), Your devices the Phone app card's (`.integ.phonelink`),
  the child's sheet is the Permissions rows themselves (`.pgrp`, `.seg`, `.never`), the cards are the coach cards
  (`.vt-card.r8-card`), the alert banner is R9.1's boil-over banner, the new device's page is the sign-in gate's card,
  the statements are R10's (Faces' 3 px rule), and the confirm dialogs are the console's `.bdialog`.
- **ui-ux-pro-max** (nextlevelbuilder/ui-ux-pro-max-skill) for checks only: text contrast 4.5:1 computed on every shot
  (lowest 4.70, Night and Day apart); never colour alone (every state is a word: "Guest mode", "Answered", "Blocked:
  violence and weapons", "Never for children"); 44 px phone targets on every shot; destructive actions (sign out a device,
  delete a log) behind a confirm or a passkey; the hours strip has words beside it; shots at the console's Motion Off
  with reduced motion, and nothing new moves.
- **Plain words; not medical, not a safety device:** "An extra alert only. Never the only safety. Not a medical device."
  on every fall-watch state; the caring line names only public helplines with their ministry; JARVIS never says someone
  "is fine", only "They said they're fine".

## Check results

`tools/shoot.py`, 80 shots (62 phone, 18 desktop): no text below 4.5:1 (lowest 4.70), no cut text or label, no mark
outside the still, no icon past 24 px, no phone target under 44 px, no sideways overflow, no script errors. Every strip
and frame was also looked at. Committed pictures after squashing: 32 PNGs and the contact sheet, about 9 MB.

## Where the console lacks a piece (UI invented here, in its tokens and components)

1. **The mode pill.** On the desktop it sits in the top bar's right-hand tools, before the brain picker (the console's
   `.status` pill: `.busy` for quiet and do-not-disturb, `.alert` for guest and child). On a phone the top bar has no
   room, so while a mode is on the pill **takes the place of Online and AI on** (an offline state would still show
   first). A floating chip like "Camera on" was tried and covered the panel's title.
2. **The restricted console's dock** has one tab, Chat; its top bar has no brain picker and a "Leave" button instead.
3. **The hours strip** on a pet's card (24 small cells, words beside it) is new; it uses the well and accent tokens.
4. **"Last seen"** is the R10 thermometer reading's tile look, in words.
5. **The phone's lock screen** in screen 7 is a drawn stand-in for Android's own notification, not the console.
6. **Button words** the plan doesn't give: "Do not disturb now", "Turn it off", "Do not disturb instead", "On another
   device", "Leave Anu's mode", "Grown-up: leave", "Save with passkey", "Seen it", "Not a keep-out area", "Fed: evening
   feed", "Walk done", "I'm with them", "Pause until tomorrow".

## Where the plan was unclear (for the Workshop and the owner)

1. **Two words the not-medical scan would refuse:** a child's device called a "tablet" (the scan's list has it, for
   medicine tablets), so the example device is "Anu's phone"; and the topic name "Drugs, alcohol and smoking" holds
   "drug". The R12 scan must let the topic names pass as fixed labels, as R10's CDC lines pass as their source's words.
2. **The Fall watch card's "test you did"** counts the owner's own lying-down test (section 10, step 8); the plan does
   not say whether a test is kept apart from real alerts. Drawn as kept apart.
3. **"I'm with them"** on his phone stops the second alert as "I'm fine" does; the plan's D22 names only the console's
   answer. Builder D: treat his tap as an answer, recorded as "answered by you".
4. **The pill on the phone** replaces two status chips (above); the plan's D1 says only "a mode pill in the top bar".

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v12.0.1 | 7 Dec 2026, 05:20 IST | R12 part 1 | First draft: seven screens, 31 phone states and 9 desktop frames, Night and Day; R10's tools adapted (19 console sheets, a settable clock, the mode pill, the restricted console's dock, the Home frame, R9.1's home-laptop page, desktop at 1440 × 900) | 🛠 Mark XXVIII |
