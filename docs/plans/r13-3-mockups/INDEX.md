# R13.3 mockups: Wardrobe extras

Version v13.3.1 · 7 Dec 2026 · Release R13.3 · Status: Draft, for the owner's approval stop · Owner: 🛠 Mark XXVIII

Mockups only, for the approval stop of the R13.3 plan (`docs/plans/r13-3-wardrobe-extras.md` v13.3.1 on `r13-3-plan`,
its D19 and Q1). No product code; this branch is never merged. They show where the nine wardrobe extras live, what they
say and how they look, in the console's own look (Workshop theme), Night and Day, on the phone (390 × 844) and the
laptop (1440 × 900). Every screen is built only from the console's existing stylesheets, classes and tokens (Helpers →
Wardrobe's own builders; the console's segmented control, ticks, statement box and confirm dialog); the only new styling
is `tools/r133-common.css`, which places things and uses the console's tokens. The people (Meera, an adult; Kiran, a
child), the pieces, the shop, the trips and every number are made up. The two drawn "photos" (a belt on a shop counter,
a folded school shirt) are drawings, with no person and no brand.

**Contact sheet:** [`contact-sheet.png`](contact-sheet.png): every phone shot, Night and Day, small, on one page.
**Every shot:** `png/<n>-<screen>-<state>-<phone|laptop>-<night|day>.png` (128 pictures: 32 states × 2 sizes × 2 themes).

## The screens (one plain sentence each)

| # | Screen (file) | States (`?st=`) | In one sentence |
|---|---|---|---|
| 1 | Helpers → Wardrobe, the new places (`wardrobe-home.html`) | `plan`, `review`, `household`, `member` | The Wardrobe tab gains Plan ahead, Repair and care and Wear and review in their places, and a "whose wardrobe" picker at the top once someone else at home has a wardrobe. |
| 2 | Trips, row 367 (`trips.html`) | `new`, `place`, `calendar`, `list`, `packing`, `far` | You name a trip, pick the town and the dates (or a multi-day event from your outfits calendar), and get a look for each day with its forecast and one packing list that counts reused pieces once. |
| 3 | Capsules, row 368 (`capsule.html`) | `pick`, `result`, `after` | You pick a handful of pieces and see how many looks they make for each occasion, which pieces carry the most, and which one piece you already own would add the most looks. |
| 4 | Kits, row 369 (`kits.html`) | `list`, `fill`, `edit` | You keep kits such as Gym or Swim (copied from starters), and filling one lists a ready piece for each line or says what must be washed first. |
| 5 | Before you buy, row 370 (`before-you-buy.html`) | `typed`, `camera`, `camera-result` | Before buying, you type or photograph the thing and see what you already own that is similar, where it is and how often you wear it; the photo never leaves the phone. |
| 6 | Repeated gaps, row 371 (`gaps.html`) | `gaps` | When an outfit keeps missing something, JARVIS says so and tells apart "you don't own one" from "yours is at the cobbler or in the laundry". |
| 7 | Repair and care, row 372 (`repair.html`) | `new`, `queue`, `fixed` | You note what is wrong with a piece and what you will do; if it can't be worn it is left out of every outfit, kit and trip until you tap Back and fixed. |
| 8 | Wear and cost, row 373 (`wear.html`) | `wear`, `price` | You can type what you paid for a piece and see how often you wear it and the cost per wear (₹2,000 over 10 wears is ₹200 a wear). |
| 9 | Unused pieces, row 374 (`unused.html`) | `unused`, `donate` | Pieces you haven't worn for months are listed with Wear it this week, Store for the season, Review for donation or Keep, festive and seasonal pieces judged by their own seasons, and nothing archived unless you choose it. |
| 10 | Household wardrobes, row 375 (`household.html`) | `add`, `child`, `refused`, `whose`, `transfer` | Someone at home gets a wardrobe only with their own ticked yes (a parent's for a child), their pieces are added with Whose?, and moving a piece to another wardrobe asks first. |

## Every state

| Screen | State | What it shows |
|---|---|---|
| 1 | `plan` | Plan ahead with a trip (Munnar, packed 5 of 14), a capsule (Weekend) and two kits (Gym, Swim), each with Open or Fill, and New trip, New capsule, New kit. |
| 1 | `review` | Repair and care (black dress shoes at the cobbler with a due date, a brown belt with a broken buckle, a blazer's loose button marked still wearable) and Wear and review's four rows. |
| 1 | `household` | The top of the tab with the Helpers tabs, the whose-wardrobe picker (Me, Meera, Kiran; Me chosen) and "Meera's and Kiran's wardrobes are seen only here, on your console." |
| 1 | `member` | Kiran chosen: "Kiran's wardrobe is seen only here, on your console: never by the AI, Telegram or an alert.", plans made by hand, Try it on as a checklist, Kiran's own kit. |
| 2 | `new` | The New trip form: name, town with Find the town, dates, From your calendar, each day's occasion (Sunday festive for a wedding), spare basics, laundry on the trip, kits, your own lines, Make the list; "A trip list changes nothing in your wardrobe until you tap Move packed pieces." |
| 2 | `place` | The town search's results to pick from (and Home), with "The town's name is sent to Open-Meteo to find it; nothing else is sent." |
| 2 | `calendar` | Multi-day all-day events from your outfits calendar, each with Use these dates; the title is shown while you look and never kept. |
| 2 | `list` | The trip: each day's forecast (with "Weather data by Open-Meteo.com (CC BY 4.0)") and each day's look with its reasons; rain on the wedding day brings rain-ok sandals and a rain jacket. |
| 2 | `packing` | The packing list: each piece once with its days, "wash first" on a piece in the basket, private basics as counts only, your own lines, Packed 5 of 9, Move packed pieces to Travel bag. |
| 2 | `far` | A trip 17 days away: "The forecast isn't out yet: pick the weather you expect.", the weather and rain choices, and each day marked as assumed. |
| 3 | `pick` | Picking the capsule's pieces and occasions; "Base layers, underwear and socks come from your drawers and aren't counted." |
| 3 | `result` | Casual not covered (needs casual shoes), smart and business casual counted with "ready now", and What would help: White sneakers adds the most looks. |
| 3 | `after` | After adding the white sneakers: "Adding White sneakers unlocked 14 casual looks." and the new counts (the workbook's check). |
| 4 | `list` | Your kits with Fill and Change, and the starters (Yoga, Cricket, Overnight bag, Office bag) with Copy. |
| 4 | `fill` | The gym kit filled: a ready T-shirt, socks and sneakers, "Shorts: wash first" (one in the basket, the other needs a repair), your own lines, Wearing these. |
| 4 | `edit` | Changing a kit: each line's kind, how many and the occasion it prefers, Add a line, your own lines, Save. |
| 5 | `typed` | Before you buy, typed (a black belt): "You own 2 black belts." with place, state, wears, last worn and cost per wear; other belts below; "JARVIS compares with what you own; it never looks up shops or prices." |
| 5 | `camera` | Camera → Wardrobe's sixth step, Before you buy, chosen: a drawn photo of a belt, the kind chips (Belt), the suggested colour, Check what I own; "The photo stays on this phone and is gone when you leave this step." |
| 5 | `camera-result` | The same, with your pieces ordered by how much they look like the photo (compared on the phone). |
| 6 | `gaps` | Repeated gaps of the last 30 days: dress shoes "temporary" (yours are at the cobbler: nothing to buy), a rain layer "absent" (Before you buy), a belt "temporary" (both need a repair). |
| 7 | `new` | A piece's Needs repair or care form: what's wrong, a note, "Can it still be worn?" (No, leave it out), next step, where, dates, and where to take an optional photo of the problem. |
| 7 | `queue` | The Repair and care queue, as in screen 1's `review`. |
| 7 | `fixed` | Back and fixed for the dress shoes: where they go back to, and "It will be Ready again and in your outfits." |
| 8 | `wear` | Wear and cost sorted by cost per wear: price, wears, last worn and ₹ a wear (₹2,000 over 10 wears is ₹200), "not worn yet" for a new piece. |
| 8 | `price` | A piece's Price paid form, with "₹200 a wear: ₹2,000 over 10 wears." |
| 9 | `unused` | Unused pieces: a shirt not worn for 7 months, a winter piece not worn last winter, a festive kurta with Keep for festivals first; "Nothing is archived unless you choose it." |
| 9 | `donate` | After Review for donation: "That needs your OK: the card is waiting in the chat." (R13's archive card). |
| 10 | `add` | Add someone: name, relation, age group (never a birth date), the statement to read aloud, "Meera agrees · Ticked by Meera", an optional photos tick, Save; "Nothing is kept for Meera until this is ticked and saved." |
| 10 | `child` | A child: the parent's or guardian's statement and "I confirm this · Parent or legal guardian". |
| 10 | `refused` | Not ticked: the tick's red rule and "Tick the statement first: JARVIS keeps nothing for Meera without Meera's yes.", with the rule in words. |
| 10 | `whose` | Camera → Wardrobe → Add pieces with a Whose? row (Me, Meera, Kiran, Shared; Kiran chosen) for a school shirt; "Shared pieces appear in everyone's outfits; private basics are never shared." |
| 10 | `transfer` | Moving a hoodie to Kiran's wardrobe asks first in the console's confirm dialog: Keep it mine, or Move to Kiran. |

Privacy's two new rows and the settings use existing patterns (no mockup).

## Files

| File | What it is |
|---|---|
| `<screen>.html` | One page per screen; `?v=phone\|laptop&s=night\|day&st=<state>` |
| `png/…` | Every shot (phone shot at 2x; laptop at 1x; squashed to a 256-colour palette, the laptop's Night frames without dithering) |
| `contact-sheet.png` | Every phone shot, small |
| `kit/kit.css`, `kit/kit.js` | Made by `tools/kit.py`, linked by every page: the console's own CSS and OFL fonts, then the scripts below |
| `tools/kit.py` | Copies the console's own stylesheets verbatim from `src/jarvis/api/static` (console, deck, memory, voice, vitals, faces, helpers, camera, wardrobe, try-on and coach sheets), comments stripped, fonts inlined |
| `tools/r133-common.css` | The only new styling: where the new sections place things, in the console's tokens |
| `tools/deck.js` | R10's deck stand-in, with this evening's time (Mon 7 Dec 2026, 18:40) and a 1440 × 900 laptop frame |
| `tools/wardrobe.js` | The Wardrobe tab's sections as R13 and R13.1 built them (short) and the new places, with the plan's fixed lines |
| `tools/shoot.py` | Takes every shot with Playwright and checks each one (console errors, cut text, sideways overflow, phone targets under 44 px, WCAG contrast of every text line) |
| `tools/squash.py` | Shrinks the PNGs in place (Pillow) |

## How to shoot them again

From `docs/plans/r13-3-mockups/`: `python3 -I tools/kit.py`; then `python -I tools/shoot.py` with Playwright 1.63 and its
Chromium (`--only <screen>` for one screen); then `python3 -I tools/squash.py png/*-phone-*.png png/*-laptop-day.png`
and `python3 -I tools/squash.py --flat png/*-laptop-night.png contact-sheet.png`.

**The checks of the committed shots (7 Dec 2026):** 128 shots, 0 with findings: no console error, no cut label, no
sideways overflow, every phone target at least 44 px, and every text line inside the panels and the confirm dialog at
WCAG AA contrast or better (the lowest is 4.7:1, on the forms' small print; the page dimmed behind the dialog is not
checked).
