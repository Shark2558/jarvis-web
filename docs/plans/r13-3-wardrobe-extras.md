Version v13.3.1 · 7 Dec 2026, 03:55 IST · Release R13.3 · Status: Draft · Owner: 🛠 Mark XXVIII

# R13.3 — Wardrobe extras: the plan

**Release:** R13.3 "Wardrobe extras" (`v13.3.0`, provisional): the nine free extras rows of the wardrobe workbook,
367–375 (EXT-01 … EXT-09), built on R13's wardrobe (one id a piece, the 10 states, the ordered ledger, the rule-based
outfit engine) and R13.1's try-on. One plan, one pull request. Everything is fixed rules on data JARVIS already keeps:
no AI call, no new paid service, account or key. Rows 364 (AVT-13, fabric behaviour) and 321 (LND-09, washer events)
stay Later (section 2, "Not in R13.3"). The version number is a label: R13.2 (immersive maps) is only proposed, and
nothing in JARVIS compares versions (R13's D21).

**Order and approval:** the owner's words of 7 Dec 2026, 03:10 IST: "please develop the pending free items". The
roadmap had parked the extras until "his use of the wardrobe first"; his words now ask for them, so this plan builds
all nine in one release, with household wardrobes (EXT-09) last because it touches the most. It runs alongside two
other plans written the same morning (R12 part 1 "Home modes & home-camera watch" and R8.2 "Gesture control"), so
the ADR and card numbers below are provisional and are fixed at I0. This plan goes to the owner at the approval stop
with the mockups and five questions (the last section). Nothing is built before his answer; "go with the defaults" is
an answer, and every decision below has one.

**Layers:** 1 (Helpers → Wardrobe: four new sections and a "whose wardrobe" picker; Camera → Wardrobe: a sixth step,
"Before you buy", and a "Whose?" choice when adding pieces), 2 (the phone's existing `colour` and `embed` tasks for
Before you buy: nothing new on the device), 3 (whose wardrobe: the owner, or a household member with their own yes),
5 (the extras rules, pure, on R13's engine), 6 (Open-Meteo's forecast for a trip's town, the free source JARVIS
already uses; the trip's dates optionally from the calendar he already chose for outfits), 7 (two sealed documents
under the existing `wardrobe` key; two Privacy rows), 8 (fixed words on the cards; no new alert, push, nudge or brief
line). **Skills:** Task & Productivity (the `wardrobe` group) and Decision Support (the `outfits` group): R13's.
**Phase:** 3 (memory and profile), with Phase 2's weather tool and Phase 7's evals.

**Sources read for this plan (7 Dec 2026):** the workbook `JARVIS_Requirements_Complete_v13.1.18.xlsx` (sheet
Requirements rows 321, 364, 367–375, 386; the row extract the Workshop gave); the Architecture Design Document v10.0.2
(kept privately; chapters 02, 03, 08, 11); `docs/plans/r13-wardrobe.md` v13.0.3, `docs/plans/r13-1-try-on.md`
v13.1.3, `docs/plans/r10-care.md` v10.0.3 (the house style and the consent pattern), `docs/plans/r11-free-helpers.md`
(weather); the code on `main` @ `880111e`: `src/jarvis/wardrobe/model.py`, `states.py`, `catalog/counts.py`,
`catalog/matching.py`, `catalog/work.py`, `styling/engine.py`, `styling/look.py`, `styling/rules.py`,
`styling/rules.json`, `styling/plans.py`, `styling/wearlog.py`, `tryon/store.py`, `tryon/model.py`,
`src/jarvis/helpers/house/weather.py`, `helpers/house/models.py`, `helpers/sources.py`, `src/jarvis/coach/care/consent.py`,
`src/jarvis/places/google_maps.py`, `src/jarvis/vision/results.py`, `src/jarvis/offline/mode.py`,
`src/jarvis/telegram/rules.py`, `src/jarvis/permissions/groups.py`, `src/jarvis/config.py`, `config_coach.py`,
`src/jarvis/api/static/console-helpers-wardrobe.js`, `console-wardrobe-pieces.js`, `console-wardrobe-scan.js`,
`console-wardrobe.css`, `console-privacy.js`; `tests/test_r91_privacy_cap.py`, `test_r63_seams.py`,
`test_r14_seams.py`. Public sources (read 7 Dec 2026): Open-Meteo's forecast documentation (`forecast_days` 0–16,
default 7), its geocoding documentation (`/v1/search`, no key for non-commercial use, results with latitude,
longitude, country code and time zone) and its licence page (API data under CC BY 4.0, "Weather data by
Open-Meteo.com" shown beside the data).

---

## 1. What you get (in plain words)

**Nine extras in Helpers → Wardrobe, and one more step in Camera → Wardrobe.** All of them work from the pieces you
have already added, by fixed rules that explain themselves. Nothing here is AI, nothing costs money, and nothing
changes a piece unless you tap.

- **Trip packing list (row 367).** Name the trip, pick the town and the dates (or tap a multi-day event from the
  calendar you chose for outfits). JARVIS looks up that town's forecast, plans a look for each day from your own
  pieces, and turns them into one packing list: trousers worn twice are listed once ("days 1 and 3"), underwear
  and socks are counted for each day plus one spare, a rain layer and rain-ok shoes are added when rain is likely,
  and a piece still in the laundry says "wash before you go". You tick pieces as you pack; one tap moves them to your
  travel bag in the wardrobe.
- **Looks from a small capsule (row 368).** Pick a handful of pieces. JARVIS counts every look they make for each
  occasion you choose, shows which pieces cover each occasion and which are in no look, and what one more piece
  would unlock ("Adding your white sneakers adds 6 looks").
- **Activity kits (row 369).** Save a kit once (gym, swim, overnight bag, cricket…) from ready-made starters. Tap
  it any day: it lists a ready piece for each line, or says what must be washed first, or that you have none.
- **Before you buy (row 370).** In a shop, photograph the thing you are about to buy (or type "black belt"). JARVIS
  shows what you already own that is similar, where it is, and how often you wear it. The photo never leaves the
  phone and is never kept.
- **Repeated gaps (row 371).** When an outfit keeps missing something, JARVIS tells you, and tells apart "you don't
  own one" from "yours is in the laundry or at the cobbler".
- **Repair and care queue (row 372).** Note what is wrong with a piece (a broken buckle, a loose button, shoes to
  polish) and what you will do. If you say it can't be worn, it is left out of every outfit, kit and trip until you
  mark it fixed. A photo of the problem is optional.
- **Wear count and cost per wear (row 373).** Type what you paid for a piece if you like; JARVIS shows how often you
  have worn it, when you last did, and the cost per wear (₹2,000 over 10 wears is ₹200 a wear).
- **Unused pieces (row 374).** Pieces you haven't worn for months are listed with a suggestion: wear it this week,
  store it for the season, or review it for donation. Festive, rain and winter pieces are judged by their own
  seasons, and nothing is ever archived unless you choose it.
- **Household wardrobes (row 375).** Keep a wardrobe for someone at home, each with their own yes (a parent's or
  guardian's for a child). Their pieces, outfits, kits and trips are theirs; their private basics never appear in
  anyone else's. A coat everyone uses can be marked "shared". Clothes types such as saree, salwar, dress, skirt and
  school uniform are added for them.

**Privacy.** Everything is kept sealed with the wardrobe's own key, as your pieces are. A household member's
wardrobe is seen only on your signed-in console: never by the AI, Telegram, a push, an alert or the brief. The trip's
town name is sent to Open-Meteo to find it (the free weather service JARVIS already uses for your home); nothing else
about you or the trip is sent. Before-you-buy photos stay on the phone.

**What it costs.** ₹0 a month: fixed rules, the free weather service JARVIS already uses, Firestore inside its free
tier, no new account or key. Nothing to buy.

**What you do.** After the update, open Helpers → Wardrobe and try a kit, then a short trip (section 10).

---

## 2. The rows and their acceptance tests

The workbook's "Your one check" for each row is copied verbatim into `docs/plans/r13-3-integration/ROWS.md` at I0;
where the workbook asks more, it wins. CI proves each on made-up wardrobes, households, trips and clocks (section 8);
his own wardrobe is the live proof (section 10). Every bar is measured on **held-out** made-up data the rules were
never adjusted on (the lesson of R9.1's cooking-steps gate, ADD chapter 12).

| Row | Feature (workbook id) | Where | Acceptance test (the workbook's check, then the numbers) |
|---|---|---|---|
| 367 | Build a trip packing list (EXT-01) | Helpers → Wardrobe → Plan ahead → Trips | "A three-day trip checklist includes relevant basics and counts reused items once in the packing list.": on 40 held-out made-up wardrobes × 3 trip shapes (3 hot days with rain on one; 5 cool days with a wedding; 2 days with half the pieces in the laundry), **100 %** of days have a complete look or a named gap; **0** pieces listed twice; underwear and socks = days + the spare, per traveller; a rain day has rain-ok shoes and an outer layer whenever the wardrobe owns them; no piece in Needs repair, Missing or Archived is ever listed |
| 368 | Find several looks from a small capsule (EXT-02) | Plan ahead → Capsules | "Adding a ready neutral shoe pair unlocks looks that previously lacked suitable footwear.": on 50 held-out capsules the looks counted equal a brute-force count under the same rules in **100 %**; in every planted capsule without suitable footwear, adding a ready neutral pair raises the count and clears "needs footwear" |
| 369 | Create reusable activity kits (EXT-03) | Plan ahead → Kits | "The gym kit lists a ready tee, shorts, socks and shoes or identifies what must be washed.": on 60 held-out kit fills, **100 %** of lines are a Ready piece, or "wash first" naming the piece that is in the laundry, or "at the laundry shop" / "needs a repair", or "you have none"; a pair is never offered by half |
| 370 | Check for similar items before buying (EXT-04) | Wear and review → Before you buy; Camera → Wardrobe → Before you buy | "A photo of a black belt surfaces the existing black belts with locations and usage history.": on 40 held-out wardrobes, **100 %** of owned pieces of the same type and the same or a near colour are listed, each with its place, state, wears and last worn; no other type in that list; the photo's fingerprint never leaves the phone (a static test, R13's) |
| 371 | Identify repeated wardrobe gaps (EXT-05) | Wear and review → Repeated gaps | "An owned pair at the cobbler is shown as a temporary footwear shortage, separate from an unowned style.": on 60 held-out gap scenarios each gap is classed exactly (absent; or temporary: in the laundry, at the laundry shop, in repair, held for a check) in **100 %**; "repeated" only at 3 or more in 30 days |
| 372 | Queue items for repair or care (EXT-06) | Helpers → Wardrobe → Repair and care; a piece's Details | "A belt with a confirmed broken buckle is excluded until repaired and returned.": on 30 held-out timelines a blocking repair keeps the piece out of every suggestion, plan, kit, trip and capsule's "ready now" until "Back and fixed"; a note he marks wearable never excludes it |
| 373 | Track wear frequency and cost per wear (EXT-07) | Wear and review → Wear and cost; a piece's Details | "An item costing ₹2,000 with 10 confirmed wears displays ₹200 per wear.": exact on property tests (any price from ₹1 to ₹10,00,000, 1 to 2,000 wears); no price, no figure; no wear yet, "not worn yet"; only the ledger's confirmed wears count |
| 374 | Review unused pieces for rotation or donation (EXT-08) | Wear and review → Unused pieces | "A seldom-worn festive kurta remains active until the owner chooses to archive it.": on 40 held-out wardrobes with a moving clock, **0** pieces archived without his card; festive pieces judged on 13 months, rain pieces only after a monsoon without a wear, winter pieces only after a winter without a wear |
| 375 | Maintain separate household wardrobes (EXT-09) | The "whose wardrobe" picker; Camera → Wardrobe → Add pieces → Whose? | "A private item in one profile stays out of the other profile's outfit, counts and previews.": on 40 held-out made-up households, **0** leaks of a piece into another profile's suggestions, plans, counts, kits, trips, capsules, Before you buy, gaps, wear lists or try-on look, and **0** member pieces in any AI tool result, alert or Telegram line; each yes refused when it is not the right person's |

**Release exit checks:** the nine checks above pass on held-out made-up data; no private piece appears outside its
own profile and his console (the household scan, section 6.3); ₹0 a month (no new paid call). No row is added or
moved.

**Not in R13.3** (each stays Later in the workbook):
- **Row 364, AVT-13 (fabric behaviour):** it needs a fitted 3D garment mesh per piece and a cloth simulation; R13.1's
  figure draws ready-made shapes marked "Approximate", so there is nothing to simulate yet.
- **Row 321, LND-09 (washer or dryer events):** it needs a connected washing machine through Home Assistant (R12's
  device work), and no device is listed yet.
- Row 386 (a 3D model made from his photo) is a Subscription row, not a free one.

---

## 3. Decisions (safe defaults: each applies unless the owner answers otherwise)

| # | Question | Default |
|---|---|---|
| D1 | Where it lives | **Helpers → Wardrobe**, four new sections built only from the tab's own builders and classes: **Plan ahead** (Trips, Capsules, Kits; after Try it on), **Repair and care** (after Laundry), **Wear and review** (Before you buy, Repeated gaps, Wear and cost, Unused pieces; after Pieces), and the **whose wardrobe** picker at the top (the console's segmented control, shown only once a member exists). **Camera → Wardrobe** gains a sixth step, **Before you buy** (the steps sit 3 + 3 on a laptop and 2 + 2 + 2 on a phone under the tab's own rule), and a **Whose?** row in Add pieces once a member exists. No new tab, dock button or `console.html` line |
| D2 | **Where it is kept** | R13's index is **not changed**: its records refuse unknown fields (`model.py:139`, `extra="forbid"`), so a new field would leave the wardrobe unreadable after a rollback. Two new sealed documents under the existing `wardrobe` key: `wardrobe_extras/{uid}` (trips, capsules, kits, the repair and care queue, prices, review snoozes, gap tallies, a trip's forecast) and `wardrobe_household/{uid}` (members, their yes, which pieces are whose or shared). A change tied to a ledger event (a blocking repair, "Back and fixed", "Packed", a piece added for a member) writes its document **in the same commit** through R13's `transact` contract (`Commit.extra`, D4.4) |
| D3 | No AI | Every extra is fixed rules over R13's pure engine (`styling/engine.py:suggest`) and its rules file; no model call; R13's optional AI tagging is unchanged. The brief's "prefer none" is taken: none |
| D4 | **Trips** (row 367) | A trip: his label (up to 40 letters), the town (D5) or "Home", from and to (at most 14 days), who is going (him and any household members), each day's occasion (casual by default; he can set "Day 2: wedding"), "laundry on the trip" (off), the spare basics (1), kits to add (D8) and up to 12 lines of his own ("charger"). The list (4.4): a look a day from the engine on a **projected** view (Ready pieces, plus pieces in the laundry or at the laundry shop that are due back the day before he leaves, each marked "wash first", "press first" or "collect first"), reusable pieces (R13's list: trousers, jeans, shoes, belts, watches, outer layers…) reused across days and listed once, other pieces once; basics counted; each day's weather and its assumption shown. A trip changes no piece: "Packed" ticks are kept on the trip; **Move packed pieces to Travel bag** writes one `seen` event a piece with his travel place, in one commit. At most 10 trips, each kept until 30 days after it ends |
| D5 | **A trip's weather** (Q2) | **Open-Meteo**, the free source JARVIS already uses for his home (R11): the town found with Open-Meteo's geocoding (his typed name only, up to 60 letters; up to 5 results to pick from; the town's name, country, state and time zone are kept with the trip), the daily forecast for its point rounded to 0.01° (about 1 km), up to 16 days ahead, fetched when he opens the trip and kept 6 hours. Hot at 32 °C or more and cold at 18 °C or less (R13's rules file), rain likely at 50 % or 1 mm. Further than 16 days, or no answer: "The forecast isn't out yet: pick the weather you expect" (hot, warm, cool, cold; rain likely or not) and the list says it assumed it. It runs only while R11's "Weather and alerts" row isn't Never, as R13's outfit weather does (D14 there). "Weather data by Open-Meteo.com (CC BY 4.0)" under every forecast line. Home: R11's own point. Kerala's districts: R11's centres without a lookup |
| D6 | A trip's dates from the calendar | Offered only when he has chosen a calendar for outfits and its row is "Allow": **From your calendar** lists that calendar's multi-day all-day events in the next 60 days through the same governed read (`tools/background.py`, one kind-only audit line); the title is shown while he looks and **never stored**; tapping one fills the dates only |
| D7 | **Capsules** (row 368) | A capsule: his label, 2 to 20 of his pieces (private basics can't be picked: base layers, underwear and socks are "from your drawers" and not counted), the occasions to cover (casual, smart casual and business casual by default; any of R13's seven dress codes). For each occasion, every look the pieces make under the engine's own rules (the code's types and formality, its required visible slots, its colour pairing and leather families, sets worn whole), counted "ready now" and "once the laundry is back"; each piece's share of looks; pieces in no look; the slot that limits most, and the three pieces he already owns that would add the most looks. At most 10 capsules. Nothing changes a piece |
| D8 | **Kits** (row 369) | A kit: his label and up to 12 lines, each a type (or "any top", "any shoes") with a count of 1 to 7 and an occasion it prefers (sport for a gym kit), plus up to 12 lines of his own words ("water bottle"). Six starters he can copy and change: Gym, Swim, Yoga, Cricket, Overnight bag, Office bag. **Fill** (a read): for each line, Ready pieces of his (or shared), the occasion first, then the least recently worn, pairs whole; else the line names why: "wash first: your grey gym T-shirt is in the basket", "at the laundry shop, due Tue", "needs a repair", or "you have none". **Wearing these** starts one wear through R13's `wear_log` (so the counts of row 373 stay true). At most 20 kits |
| D9 | **Before you buy** (row 370) | Two ways in. **Typed:** the kind (R13's type chips), the colour (R13's 18 colours) and, optionally, a feature (sleeve, collar, strap, closure). **Camera:** in Camera → Wardrobe → Before you buy, a photo or a chosen picture; the phone's `colour` task suggests the colour, he taps the kind; the phone's `embed` task compares the item with his saved fingerprints **on the phone** (as Find does) to order the results by look-alike. Either way only the type, colour and feature words reach the server (`wardrobe_similar`). Results: his pieces of the same type in the same or a near colour (a fixed table: black and charcoal; navy and blue; blue and light blue; beige and khaki; maroon and red; olive and green; brown and maroon), then others of the same type, then the same slot; each with place, state, wears, last worn and cost per wear when known. The photo is emptied when he leaves the step; nothing is kept or sent, so no person check is needed for it. Never a shop, a price or a link |
| D10 | **Repeated gaps** (row 371) | Every look the engine makes (a suggestion, a plan, a refresh, a trip day, a kit fill) reports its gaps to the extras part through a new port (I0's S6); the part keeps **a tally, never text**: day, profile, dress code, slot and class. **Classes:** *absent* (no owned piece of the slot's allowed types for that code), or *temporary* with its reason (in the laundry, at the laundry shop, in repair, held for a check), or *not suitable* (owned but filtered by weather, formality or his "never" rule). At most one tally a day for each profile, code and slot; kept 90 days. **Repeated:** 3 or more days in 30 (settings: 2 to 10, 7 to 90). A repeated *absent* gap offers Before you buy for that type; a *temporary* one names the pieces and when they are due back ("your only black dress shoes are at the cobbler since 2 Dec") |
| D11 | **Repair and care** (row 372) | An entry: the piece, the issue (button, seam, zip, hole, stain, buckle, strap, sole, heel, polish, other), a note in his words (up to 80 letters), **"Can it still be worn?"**, the next step (fix at home, tailor, cobbler, dry-clean, watch repair, replace, retire), where (his label for the shop, up to 40 letters, no phone number: R13's laundry-shop rule), when it went and when it is due. **Can't be worn:** R13's own `damaged` event moves the piece to Needs repair (no new state, no new event kind) and the entry is written in the same commit; it stays out of everything until **Back and fixed** (R13's `repaired` event: Ready, with the place he picks). **Still wearable:** the entry is a note; it never changes the piece. **A photo of the problem**, only for a piece that isn't private and only on his press: taken in Camera → Wardrobe with R13's person and face check, kept as the piece's own **Detail** view (one of its three photos), so it needs no new store and is deleted like any piece photo. Replace or retire ends with R13's archive card. Overdue shows on the entry; no alert. At most 100 open entries; closed ones kept 90 days |
| D12 | **Wear and cost** (row 373) | **Price paid:** his typed whole rupees (₹1 to ₹10,00,000) and, if he likes, the month bought; kept sealed in `wardrobe_extras`, shown on his console and in his own chat's answers (`wardrobe_wear`), never in an alert, push or Telegram line. **Wears:** the ledger's confirmed wears and last worn, as R13 keeps them on each piece (`Piece.wears`, `Piece.last_worn`), "counted since you added it on 18 Nov". **Cost per wear** only with a price and at least one wear: the price over the wears, rounded to the rupee ("under ₹1" below a rupee). The list sorts by most worn, least worn and highest cost per wear |
| D13 | **Unused pieces** (row 374) | A piece is listed when it is owned and not archived, not private, added at least 90 days ago, and not worn for **180 days** (settings: 60 to 365). **Festive** (occasion festive, or a festive type) only after **400 days** and with "Keep for festivals" first; **rain** pieces (rain-ok or rainwear) only after a monsoon (June to September in his zone) without a wear; **winter** pieces (cold or cool, thermals, sweaters, coats) only after a winter (December to February) without a wear. Each row says why and offers: **Wear it this week** (a like for 7 days in R13's preferences), **Store for the season** (a move to a place he picks), **Review for donation** (R13's archive card: always a card, never "Approve all") and **Keep** (not listed again for 180 days, 400 for festive). **Nothing is ever archived by itself** |
| D14 | **Household wardrobes** (row 375; Q3, Q4) | **Members:** up to 6, each with a name in his words (up to 40 letters), relation (family, friend, helper, other) and an age group (adult or child; never a birth date). **Their yes** (statement `wd1`, R10's pattern): an adult ticks it themselves; a child's parent or legal guardian ticks it; Faces' yearly question; nothing is kept for a member before it is ticked and saved. The yes covers their pieces, places, laundry, wears, plans, kits and trips; **photos of their pieces** are a second tick of their own, off by default. **Whose:** every piece is the owner's unless `wardrobe_household` says a member's or **shared**; a private piece is never shared. **Profile views:** one pure function (`household.view_for`) gives each profile its own pieces plus shared ones, and every extra, R13's engine, its counts and R13.1's try-on look read through it. **Seen only on his console** (Q4): a tool works on a member's wardrobe only when his console's Wardrobe tab called it with that profile chosen (4.11); the AI's turns, alerts, Telegram, the brief and R13's No-AI sentences see the owner's pieces and shared ones only (a member's piece is at most "1 household piece" in a count); the tab's Laundry and Needs a check show the whole household, because the basket is. **Plans** for members are made by hand (the calendar is the owner's); their preferences are their own. **Transfer** (a hand-me-down) and **sharing** ask first with the console's confirm dialog and are audited; **removing a member** needs his passkey and deletes their wardrobe (pieces, photos, history, plans), shared pieces staying shared. Members count toward R13's 400-piece limit (settings up to 500) |
| D15 | **Clothes types for a household** (Q3) | R13's fixed lists gain, in its existing eight categories: tops **blouse, kurti, dress, frock, jumpsuit**; bottoms **skirt, leggings, salwar, churidar, palazzo**; traditional **saree, lehenga, dupatta**; base **petticoat, camisole, bra** (private by default); footwear **heels, flats, school shoe**; activity **school uniform**. The rules file gains a **whole** slot (saree, lehenga, dress, frock, jumpsuit) that stands for top and bottom together, with formality values and rewear defaults for the new types. A type is a short word R13's records already accept, so an older JARVIS still opens these pieces (it simply leaves them out of outfits) |
| D16 | Members' 3D figure (Q5) | **Later.** R13.1's figure is the owner's, drawn from his measurements on shapes made for his clothes; a member's look in Try it on shows as **the checklist** (R13.1's AVT-15 fallback). Their private pieces never reach anyone else's preview |
| D17 | Tools and sentences | Six new tools under the **existing** permission rows (`wardrobe`, `outfits`), Telegram's personal switch and the skill register's groups: `outfit_trips` (R1: trips, capsules and kits, one list or a fill), `outfit_lists` (R2: save, change or delete a trip, capsule or kit; tick packed; move packed pieces; a delete is a card), `wardrobe_similar` (R1), `wardrobe_care` (R2: open, update, can't be worn, back and fixed, close), `wardrobe_notes` (R2: a price paid, a review's Keep), `wardrobe_wear` (R1: wears and cost, unused pieces, repeated gaps). Every result follows R13's D10 view and the owner's profile only. No-AI sentences: "do I (already) have a black belt", "what do I pack for <trip>", "my gym kit" / "what's ready for the gym", "cost per wear of my <piece>". Household changes are console routes, never a tool. The persona is unchanged (p13.0): the tools' own descriptions carry the rules |
| D18 | Privacy | Two rows in Privacy's "Wardrobe" section: **"Trips, kits, capsules, repairs and prices"** and **"Household wardrobes and their yes"** (delete: every member's wardrobe, with the passkey); export is JSON of words and numbers, never a photo. 77 + 2 = 79 rows. A guest at the console (R12's guest mode, if it ships) never sees prices or members |
| D19 | **Mockups** (Q1) | The screens of section 9 on `r13-3-mockups`; the screen builders build exactly from them |
| D20 | No new alert | Trips, repairs and gaps show in the tab; R13's four alert kinds are unchanged. The morning `wardrobe_review` count is unchanged |

---

## 4. Architecture

### 4.1 Where it fits

```
 L1  Helpers -> Wardrobe:  [Me | Meera | Kiran]  (only once a member exists; D14)
      |  Needs a check · Today and tomorrow · Try it on · PLAN AHEAD (Trips, Capsules, Kits) · Laundry
      |  REPAIR AND CARE · Pieces · WEAR AND REVIEW (Before you buy, Repeated gaps, Wear and cost, Unused) · Labels · Settings
      |  Camera -> Wardrobe: Add pieces (+ Whose?) · To laundry · Back clean · Find · Read a label · BEFORE YOU BUY
 L2  the phone's colour and embed tasks (R13), compared on the phone; nothing new on the device
 L3  whose wardrobe: me | wm_ member with their yes | shared            household.view_for(view, doc, profile)
 L5  jarvis.wardrobe.extras: trips · capsule · kits · similar · gaps · care · wear · unused · household (pure rules)
      |  on R13's engine.suggest(view, Ask, rules), its rules file (+ the whole slot) and R13's ledger events
 L6  Open-Meteo: geocoding (his typed town) + daily forecast (<= 16 days)    calendar: the outfits calendar's read
 L7  wardrobe_extras/{uid} · wardrobe_household/{uid}  (sealed `wardrobe`)    Privacy: two rows
 L8  fixed words on the cards; no new alert, push, nudge or brief line
```

### 4.2 What exists today (read from the code)

- **Records and states (R13).** A piece (`wi_` + 12 hex) carries category, type, colour, occasions (work, formal, casual,
  festive, sport, travel, home), weather tags (hot, warm, cool, cold, rain_ok), `private`, place, state, `wears` and
  `last_worn` (`wardrobe/model.py:170–205`); no price and no owner field. Every stored record refuses unknown fields
  (`_Rec`, `extra="forbid"`, `:139`). The 10 states and the transitions are one table (`states.py`); `damaged` → Needs
  repair and `repaired` → Ready already exist (`:118–119`); With laundry provider is the laundry shop only. Place kinds
  include `travel` (`model.py:131`).
- **The engine (R13 D12).** `styling/engine.py:suggest(view, ask, rules)` is pure: hard exclusions, then ranking, a
  primary look and up to two alternatives, each with reasons and named gaps. `Ask` (`styling/look.py`) already takes
  `excluded`, `likes`, `rain`, `hot`, `cold`, `outdoor` and the day. The rules file (`styling/rules.json`) holds the
  slots, seven dress codes, formality values, colour pairing, leather families, the reusable types and `hot_c` 32,
  `cold_c` 18. A type the rules don't know has no slot (`rules.py:98`, `slot_of` → None), so a custom type is counted
  but never dressed.
- **Plans (R13 C).** `wardrobe_plans/{uid}` records ignore unknown fields (`styling/plans.py:81`), so a profile on a plan
  and a member's preferences can be added safely.
- **Weather (R11, R13).** `helpers/house/weather.py` asks Open-Meteo for **2 days** at his home point
  (`request_params`), reads at most 72 hours, and its daily fields have no minimum temperature; R13's outfit weather
  keeps today and tomorrow (`wardrobe_outlook`). R11 knows the coordinates of Kerala's 14 district centres only
  (`helpers/house/models.py:59`). `helpers/sources.py` names Open-Meteo's forecast address only. Google's Places search
  (`places/google_maps.py`) could find a town too, but it is a metered Google item; Open-Meteo's geocoding is free
  and the same provider.
- **Matching on the phone (R13 D7).** Find computes a fingerprint on the phone and compares it with his saved ones by
  centred cosine (`catalog/matching.py`: at most 3 candidates; the query never leaves the phone). Camera → Wardrobe has
  five steps (`console-wardrobe-scan.js:21`; 596 lines).
- **Helpers → Wardrobe** (`console-helpers-wardrobe.js`, 302 lines) mounts seven sections in order (`:283`) from the
  Helpers frame's builders (`row`, `toggle`, `section`, `note`, `empty`) and loads the Pieces section as its own module.
  `console-wardrobe.css` only places things (no colour of its own, 51 lines; at most 200).
- **Consent (R10, R3).** Care's `consent.py` (statements with a version, `check`, `may_keep`, the yearly question)
  is the pattern for a person's own yes; Faces' refusal codes are reused.
- **Limits.** The wardrobe holds at most 400 active pieces by default (`config.py:630`, 50–500) and a 900 KB sealed index.
  Privacy registers 77 rows under `MAX_CARDS` 120 with 30 kept spare (`tests/test_r91_privacy_cap.py`): 13 rows fit for
  R13.3 and the plans written beside it. `config.py` is pinned at 793 lines and `api/app.py` at 752
  (`tests/test_r63_seams.py:85–88`). No-AI holds at most 64 routers (`offline/mode.py:40`). Telegram's personal switch
  and the permission rows match the `wardrobe_*` and `outfit_*` prefixes, so new tools need no new row.

### 4.3 The two documents (D2; I0's models and store)

| Collection | Holds | Sealed | Kept |
|---|---|---|---|
| `wardrobe_extras/{uid}` | `trips` (≤ 10: id `wt_` + 8 hex, label, town {name, country, admin, tz, lat, lon} or home, from, to, travellers, days {occasion}, laundry, spare, kits, lines, packed ids, forecast {fetched_at, days [{t_max, t_min, rain_mm, rain_pct}]} or his assumed weather); `capsules` (≤ 10: `wc_`, label, pieces, codes); `kits` (≤ 20: `wk_`, label, lines [{what, count, occasion}], own lines); `care` (≤ 100 open: `wr_`, piece, issue, note, blocking, next, where, sent, due, opened, closed, outcome); `prices` {piece: {inr, month}}; `keep` {piece: until}; `gaps` (≤ 2,000 tallies: day, profile, code, slot, class) | `wardrobe`, AAD `wardrobe/extras/{uid}/v1` | trips until 30 days after they end; closed care entries 90 days; gap tallies 90 days; the rest until deleted. ≤ 300 KB sealed, refused in words past it |
| `wardrobe_household/{uid}` | `members` (≤ 6: id `wm_` + 8 hex, name, relation, age group, child, given_by, statement version `wd1`, consent_at, photos_ok); `owners` {piece: `wm_…` or `shared`}; `rev` | `wardrobe`, AAD `wardrobe/household/{uid}/v1` | until a member is removed or the row is deleted |

Both carry a plain `owner` field and `updated_at`, so Privacy finds and deletes them with no key (R13 I1's M1 rule) and
R14's backup drill counts and samples them unchanged. Records **ignore** unknown fields when read, so a later release
can add one safely. No new keyring purpose (still 29).

### 4.4 Trips (D4, D5, D6; builder A)

1. **The projected view.** From his profile's view (4.11): Ready pieces as they are; In use, In laundry, Washing,
   Drying and Needs prep pieces become Ready with the mark "wash first" or "press first" when the trip starts at least
   one day later; With laundry provider pieces whose `expected_back` is before the first day become Ready with
   "collect first"; Needs repair, Missing or in review and Archived are left out.
2. **A look a day.** For each day: `Ask(day, code, rain, hot, cold, outdoor=True, excluded=used)` to `engine.suggest`;
   `used` holds the non-reusable pieces already given to an earlier day (with "laundry on the trip", a non-reusable
   piece may come back after 3 days). Reusable pieces may return. The engine's gaps are the day's gaps.
3. **The list.** Each distinct piece once, with the days it is worn and its mark; basics (underwear, base layer, socks)
   as counts per traveller: days + the spare, listed by name only behind "Show private basics" and as "4 private
   basics" everywhere else; the kits' filled lines (D8) and his own lines. Ticks are kept on the trip.
4. **Move packed pieces.** `outfit_lists(action=packed_move, trip, place)` writes `seen` events (place: his travel place,
   or one he names) for the ticked pieces in one commit; R13's ledger does the rest.
5. **Weather.** `extras/weather.py`: `GET https://geocoding-api.open-meteo.com/v1/search?name=…&count=5&language=en`
   (his typed name only; answers checked and bounded like R11's: a name of at most 60 letters, a latitude and longitude
   in range, a known time zone); `GET https://api.open-meteo.com/v1/forecast` with `daily=temperature_2m_max,
   temperature_2m_min,precipitation_sum,precipitation_probability_max`, the trip's time zone, `start_date` and `end_date`
   inside the 16 days. R11's `Fetcher` (its timeout and response caps) and bounds; the two addresses join
   `helpers/sources.py`. A fetch that fails keeps the last forecast with its time, or asks for his assumption.
6. **Calendar (D6).** `styling/calendar.py`'s governed read, a window of 60 days, all-day events longer than a day
   only; `GET /v1/wardrobe/trips/calendar` returns `{ref, from, to, title}` with the title for the screen only (never
   in a stored document, a log or a tool result).

### 4.5 Capsules (D7; builder A)

`extras/capsule.py` (pure): for each chosen code, the code's **required visible slots** (top, bottom, shoes; belt
and watch where the code requires them; the whole slot stands for top and bottom, D15), each slot's candidates among
the capsule's pieces that pass the engine's hard exclusions for that code (`engine.mate_fails` and the formality and
type steps), then every combination whose top and bottom pass the pairing table (or one of them is neutral) and whose
belt and shoes share a leather family (`rules.same_family`), sets worn whole. A slot with no candidate makes the code
"not covered: needs <slot>". Counted twice: with availability on (ready now) and with the laundry states treated as
Ready (once the laundry is back). The "what would help" list tries each owned piece outside the capsule in the
limiting slot (a what-if count, at most 40 pieces) and names the top three. Bounded: 20 pieces give at most a few
thousand combinations, counted, never listed (≤ 300 ms in a test on CI).

### 4.6 Kits (D8; builder A)

`extras/kits.py` and `extras/kits.json` (the six starters: lines and own lines). A line's candidates: his profile's
(and shared) pieces of its type, or of its slot for "any"; Ready first, the occasion's tag, then the oldest
`last_worn`, ties by id; a pair whole (`states.wearable_pair`). With none Ready, the first owned one names its
state's reason in R13's words (`styling/texts.py`); with none owned, "you have none". **Wearing these** calls
`wear_log(action=start, pieces)`.

### 4.7 Before you buy (D9; builder B)

`extras/similar.py` (pure) ranks his profile's pieces: same type and same colour; same type and a near colour (the
fixed table); same type, other colours; same slot. Each row gets place, state words, wears, last worn and cost per
wear. The Camera step (inside `console-wardrobe-scan.js`, the pixel panel: R13's D9 rules hold) runs `colour` and
`embed` on the photo, fetches his fingerprints as Find does, orders the server's rows by the best centred cosine of each
piece (pieces without a fingerprint keep the server's order), and drops the photo and the query fingerprint when he
leaves the step. The request carries `type`, `colour` and `feature` only.

### 4.8 Gaps (D10; builders B and I0)

I0 adds a port `GapSink.saw(uid, profile, code, slot, cls, day)` that R13's styling service calls once per look it
returns (`styling/service.py`; a sink that raises is logged and ignored: a look never fails for a tally), and the
extras part's trip, kit and capsule runs call too. The class is decided by `extras/gaps.py:classify(view, rules, code,
slot)`: the owned pieces of the slot's types for the code (`counts.py`'s "owned"); none → absent; any whose state is a
laundry state, With laundry provider, Needs repair or Missing or in review → temporary with that reason (the earliest
due back named); else not suitable. The summary groups tallies by profile, code and slot over the window.

### 4.9 Repair and care (D11; builder B)

`extras/care.py`: `open(piece, issue, note, blocking, next, where, due)`; when `blocking`, R13's `damaged` event and the
entry in one `transact` commit; `update` (next step, where, sent, due); `fixed(place)` → R13's `repaired` event and the
entry closed in one commit; `close(outcome)` for a wearable note or after replace or retire (R13's archive card is the
only way to archive). The photo of the problem uses R13's own photo route with `view=detail`; the entry records only
"a Detail photo exists". A private piece gets no photo (R13's rule, refused by the route).

### 4.10 Wear, cost and unused pieces (D12, D13; builder B)

`extras/wear.py`: rows from the profile's view and `prices`; `per_wear = round(inr / wears)` for `wears ≥ 1`.
`extras/unused.py`: the candidate rules of D13 with the clock and his zone from R13's context (never the real clock:
R13's static test covers `wardrobe/`); the monsoon and winter months are data in the module with a setting.

### 4.11 Household wardrobes (D14, D15, D16; builder C)

- **Consent:** `extras/household.py` copies Care's pattern: statements `wd1` (adult: "{name} agreed that JARVIS may
  keep a list of their clothes, where they are, what they wore and their outfit plans on my account; never a photo of
  them; they can ask me to delete it at any time"; child: the Faces child form), `check`, `may_keep`, the yearly
  question; refusals with Faces' codes (`consent_missing`, `child_needs_guardian`) and `no_consent`.
- **Views:** `view_for(view, doc, profile) -> WardrobeView` keeps that profile's pieces and shared non-private ones, and
  the pairs and sets whose pieces are all kept; the profile `all` keeps everything (the tab's Laundry and Needs a
  check). **`call_view(view, doc)`** is what every tool reads: inside a console call it is `view_for` of the profile the
  tab chose; anywhere else (a model's turn, Telegram, a No-AI sentence, a background job) it is the owner's view, and a
  member's piece in a laundry count is "1 household piece". **The console call** is a context variable that R13's
  panel route `POST /v1/wardrobe/tools/{tool}` sets around `gateway.execute`, carrying the profile from the tab (as
  `content_tainted` and `spoken_in_context` are context variables the gateway already reads): every call still passes
  the gateway with its row, card and audit, and no tool gains a `profile` argument the model could fill. I0 routes the
  three places the parts build their tool context (`catalog/tools.py`, `laundry/tools.py`, `styling/tools.py`), R13's
  alerts and No-AI sentences, and the styling service's plan refresh (each plan read in its own profile's view: a plan
  carries its profile, which an older JARVIS ignores) through `call_view`.
- **Adding a member's piece:** Camera → Wardrobe's Whose? row sends `profile` with the add; A's add writes the
  household document in the same commit (`Commit.extra`). A piece added with no profile is the owner's.
- **Console routes:** `/v1/wardrobe/household` (GET; POST a member with the yes; PUT renew or change; DELETE with
  `{proof}` for `privacy_delete` on target `household:<wm_id>`), `/v1/wardrobe/household/owners` (PUT transfer or share,
  `X-Requested-With`, the confirm dialog in the console, `record_change` audit). The tab's reads take `?profile=`.
- **Types and the whole slot (D15):** `model.py` `TYPES` and `PRIVATE_BY_DEFAULT`, `styling/rules.json` (slots, codes'
  types, formality, reusable), `styling/look.py` `FILL_ORDER` and the engine's slot filling (a whole piece fills top
  and bottom), R13.1's `TEMPLATE_OF` mapping (new types draw no shape: the checklist line).
- **Members' preferences:** the styling document gains `member_prefs` {wm_id: Prefs} (ignored by an older JARVIS).

### 4.12 Routes and tools (I0 the contracts; builders the bodies)

`src/jarvis/wardrobe/extras/http.py` (owner-only, `X-Requested-With` on changes, R13's rate limits, plain words):
`GET /v1/wardrobe/extras?profile=` (the four sections' data in one read), `GET /v1/wardrobe/trips/places?q=` (the
town search), `GET /v1/wardrobe/trips/{tid}` (the list, fetching the forecast when stale), `GET
/v1/wardrobe/trips/calendar`, `GET /v1/wardrobe/capsules/{cid}`, `GET /v1/wardrobe/kits/{kid}/fill?profile=`, `GET
/v1/wardrobe/similar?type=&colour=&feature=&profile=`, and the household routes of 4.11. Changes go through
`POST /v1/wardrobe/tools/{tool}` (R13's door to the gateway: its rows, cards and audit) for the six tools of D17; that
route's body gains an optional `profile` (`me`, `all` or a member's id), which only sets the console call of 4.11 and
never reaches the model. Household changes (members, their yes, transfer, share, remove) are console routes only, each
audited with `record_change`. With `wardrobe_extras_enabled` off every extras route answers 404 `extras_off`.

### 4.13 Cost, CPU and storage

Phone: no new model; Before you buy runs R13's `colour` and `embed` (about 0.1–0.3 s). Server: a trip list runs the
engine once a day of the trip (14 at most: milliseconds); a capsule at most a few thousand combinations. Open-Meteo:
one geocoding call per search he types and one forecast call per trip opened, kept 6 hours (a few calls a day against
the free allowance of 10,000). Firestore: two small documents (≈ 20–60 KB sealed each), a few writes a change. **₹0 a
month.**

---

## 5. ADRs and the ADD chapters R13.3 updates

New ADRs in the Architecture Design Document's chapter 08 (kept privately), numbered at I0 from the next free number
(ADR-79 is the last today; R12 and R8.2 are planned beside this):

| ADR | Decision | Status when the PR merges |
|---|---|---|
| ADR-a | The wardrobe's extras live in their own sealed documents; R13's index and event kinds never change for them, because R13's records refuse unknown fields and a rollback must still open the wardrobe (amends ADR for R13's store) | Accepted |
| ADR-b | A trip's weather comes from Open-Meteo's free geocoding and forecast (the town's typed name and a rounded point only), under R11's "Weather and alerts" row | Accepted |
| ADR-c | Household wardrobes: each member's own yes (a parent's or guardian's for a child), one profile view function that every extra, the engine, the counts and the try-on look read through, and members seen only on the owner's console | Accepted |
| ADR-d | The rules file gains the whole slot and household types; a type stays a word R13's records accept, so older code reads them | Accepted |

**Chapters updated (its ADD step, kept privately):** 02 (Open-Meteo's geocoding beside its forecast), 03 (L1 the new
sections and step; L3 whose wardrobe; L5 `jarvis.wardrobe.extras`; L6 the town and forecast; components **C-a** Plan
ahead, **C-b** Repair and care, **C-c** Wear and review, **C-d** Household wardrobes, numbered from C110 at I0), 04 (two
collections; two Privacy rows), 05 (consent; the profile boundary; the town name to an outside service; threats: a
member's private piece in another profile or the AI's view, a child's wardrobe without a guardian's yes, a price in an
alert), 06 (₹0), 07 (`evals/r133`), 08 (ADR-a to ADR-d), 10 (regenerated), 11 (R13.3 built; 364 and 321 left), 12, 13.

---

## 6. Privacy and safety

### 6.1 Rules

1. **Each member's own yes** (ADR-c): nothing is kept for a member without a current yes, a child's from a parent or
   guardian; removing a member deletes their wardrobe.
2. **The profile boundary:** a private piece belongs to one profile and is never shared; a member's pieces reach no AI
   tool, alert, push, Telegram line, brief or No-AI answer.
3. **No new picture:** Before you buy's photo stays on the phone and is emptied when he leaves the step; a repair photo
   is a piece's own Detail photo under R13's check, never for a private piece.
4. **Only words and numbers leave JARVIS:** the town's typed name to Open-Meteo's geocoding and a rounded point and
   dates to its forecast; nothing else (no uid, no trip label, no traveller).
5. **His words are data:** labels, notes, shop names and town names are shown with `textContent`, fenced in tool
   results, never followed; a shop name with a run of 5 or more digits is refused (R13's rule).
6. **Nothing changes by itself:** no extra archives, moves or reserves a piece without his tap; archive stays a card.
7. **Prices are his:** shown on his console and to his own chat, never in an alert, a push or Telegram.

### 6.2 The fixed lines (builders copy them; the household scan holds them)

| Where | Lines |
|---|---|
| Plan ahead → Trips | "A trip list changes nothing in your wardrobe until you tap Move packed pieces." · "The town's name is sent to Open-Meteo to find it; nothing else is sent." · "Weather data by Open-Meteo.com (CC BY 4.0)" · "The forecast isn't out yet: pick the weather you expect." · "Assumed: {weather}, because the forecast isn't out yet." |
| Capsules | "Base layers, underwear and socks come from your drawers and aren't counted." |
| Before you buy | "The photo stays on this phone and is gone when you leave this step." · "JARVIS compares with what you own; it never looks up shops or prices." |
| Repair and care | "If it can't be worn, it is left out of every outfit, kit and trip until you mark it fixed." |
| Unused pieces | "Nothing is archived unless you choose it." |
| Household | "Read this to {name}. {name} ticks it." · "Nothing is kept for {name} until this is ticked and saved." · "{name}'s wardrobe is seen only here, on your console: never by the AI, Telegram or an alert." · "Private basics stay in their own wardrobe: they are never shared." |

### 6.3 The household scan

`tests/test_r133_household_scan.py` (I0): for a made-up household, every sink is called and searched for the member's
piece ids, labels and private words: the six new tools' results, R13's 18 tools' results, the four alert kinds' texts,
Telegram's tool lines, the No-AI answers, the brief's wardrobe line (none), Activity and the audit lines (ids and
hashes only). Negative controls that must be caught: a tool context built from the whole view; the console-call
variable still set after the panel's call returns (so a model's next turn would see a member); a shared private piece;
a member's piece in `laundry_status` on a model's turn; a member's label in an `outfit_changed` text.

---

## 7. Build: one plan, one pull request

Branches from `main` once he has answered at the approval stop (after the hotfix `v10.0.1` merges). Every branch is
pushed as soon as it has a commit. After I0, no two builders own the same file; a seam changes only with a contract
line in `docs/plans/r13-3-integration/I0-SEAMS.md`. No 3D work is in this release (D16), so R13.1's one-builder rule
for the figure doesn't arise.

### 7.1 I0 seams (`r13-3-i0`)

| # | Seam | File(s) | Owner after I0 |
|---|---|---|---|
| S1 | The extras package: models (trip, capsule, kit, care entry, price, keep, gap tally, member, owners; records that ignore unknown fields), the sealed store for both documents (bytes guard, `owner`, `updated_at`), ports (`Trips`, `Capsules`, `Kits`, `Similar`, `Care`, `Wear`, `Unused`, `Gaps`, `GapSink`, `Household`), the words | `src/jarvis/wardrobe/extras/__init__.py`, `models.py`, `store.py`, `ports.py`, `words.py` (new) | I0 (builders fill the services) |
| S2 | The routes of 4.12 with 501 bodies; the tool contracts of D17 registered `planned` in the skill register | `src/jarvis/wardrobe/extras/http.py`, `tools.py` (new), `src/jarvis/skills/catalogue.json` | I0, then the builders |
| S3 | The profile views: `view_for`, `call_view` and the console-call context variable; the panel route setting it from its body's `profile`; the three tool contexts, R13's alerts and No-AI sentences and the plan refresh reading through `call_view` | `src/jarvis/wardrobe/extras/household.py` (those functions only), `wardrobe/http_views.py` (`ToolCall.profile`), the panel route, `catalog/tools.py`, `laundry/tools.py`, `styling/tools.py`, `styling/refresh.py`, the alert texts' view | I0 (frozen) |
| S4 | `transact`'s extra writes for the two documents (A's add with `profile`; B's care; A's packed move) | `src/jarvis/wardrobe/catalog/service.py` (the `profile` pass-through), `wardrobe/http.py` (an optional `profile` on the add request) | I0 (frozen) |
| S5 | Open-Meteo's geocoding address and the forecast's daily fields in `helpers/sources.py`; the fetcher reused | `src/jarvis/helpers/sources.py` | I0 (frozen) |
| S6 | The `GapSink` call in R13's styling service (once per look; never raises) | `src/jarvis/wardrobe/styling/service.py` | I0 (frozen) |
| S7 | The tab's mount points: three sections and the picker in order, the four modules imported, `?profile=` on the tab's reads; the Camera step's id and Whose? hook | `console-helpers-wardrobe.js`, `console-wardrobe.css` (placement only), `console-wardrobe-scan.js` (`FLOWS` + the step's stub) | I0, then the builders' modules |
| S8 | Settings: `WardrobeExtrasConfig` (`wardrobe_extras_enabled`, `wardrobe_trip_days_max` 14, `wardrobe_trip_spare` 1, `wardrobe_trip_cache_h` 6, `wardrobe_unused_days` 180, `wardrobe_unused_festive_days` 400, `wardrobe_gap_repeat` 3, `wardrobe_gap_window_days` 30, `wardrobe_household_max` 6) as a base class in `config_coach.py`, so `config.py` keeps its 793 lines | `src/jarvis/config_coach.py` | I0 (frozen) |
| S9 | Wiring: the extras part in R13's wiring (its routes, the morning sweep: trips, closed entries, tallies, forecasts), the two Privacy rows after R13's; `app.py` unchanged or +1 line with its pin moved | `src/jarvis/api/r13_wiring.py`, `src/jarvis/wardrobe/extras/privacy.py` (new), `api/personal.py` | I0, then I1 |
| S10 | The No-AI router (D17) installed first after R13's | `src/jarvis/offline/phrases_r133.py` (new), `api/r13_wiring.py` | I0 (the patterns), B and A (the answers) |
| S11 | The household scan (6.3) and the rows' checks verbatim | `tests/test_r133_household_scan.py`, `docs/plans/r13-3-integration/ROWS.md`, `I0-SEAMS.md` (new) | I0 |
| S12 | Fakes and fixtures: made-up wardrobes, households, trips, clocks and Open-Meteo answers, seeded, tuning and held-out seeds apart (no NumPy) | `tests/r133_fakes.py`, `tests/fixtures/r133/*.json` (new) | I0 (builders add cases) |
| S13 | **Version 10.0.x → 13.3.0**, every pin first (`grep -rnE '__version__ ==\|"version"\] ==\|release\.version' tests` gives 7 places today, and the plan-order pins R10 moved) | `src/jarvis/__init__.py`, those tests | I0 |

### 7.2 Builders (parallel, after I0 is pushed; the screens after the mockups are approved)

| Builder | Branch | Rows | Owns (files) | Tests |
|---|---|---|---|---|
| **A** plan ahead | `r13-3-a` | 367, 368, 369 | `src/jarvis/wardrobe/extras/trips.py`, `weather.py`, `capsule.py`, `kits.py`, `kits.json` (new); the trips' calendar window in `styling/calendar.py`; `console-wardrobe-plan.js` (new: the Plan ahead section) | `tests/test_r133_a_trips.py` (projection, reuse once, basics, rain, wash first, packed move in one commit), `test_r133_a_weather.py` (bounded answers, 16 days, cache, the row's Never, attribution), `test_r133_a_capsule.py` (brute-force equality, the shoe-pair check), `test_r133_a_kits.py`, `evals/r133/trips.py`, `capsule.py`, `kits.py` |
| **B** care and review | `r13-3-b` | 370, 371, 372, 373, 374 | `src/jarvis/wardrobe/extras/similar.py`, `gaps.py`, `care.py`, `wear.py`, `unused.py` (new); `console-wardrobe-care.js`, `console-wardrobe-review.js` (new); `console-wardrobe-scan.js` (Before you buy, and the Whose? row from C's contract) | `tests/test_r133_b_similar.py`, `test_r133_b_gaps.py` (the cobbler case), `test_r133_b_care.py` (blocking excluded everywhere until fixed; a note never excludes; one commit), `test_r133_b_wear.py`, `test_r133_b_unused.py` (no archive without a card; seasons), `test_r133_b_scan.py` (Node: the photo dropped on leaving; only words in the request), `evals/r133/similar.py`, `gaps.py`, `care.py`, `wear.py`, `unused.py` |
| **C** household | `r13-3-c` | 375 | `src/jarvis/wardrobe/extras/household.py` (the members, the yes, owners, transfer, share, remove; S3's two functions stay frozen); `model.py` `TYPES` and `PRIVATE_BY_DEFAULT`; `styling/rules.json`, `styling/look.py` and `engine.py` (the whole slot); `tryon/model.py` `TEMPLATE_OF` (no shape for new types); `console-wardrobe-household.js` (new) | `tests/test_r133_c_household.py` (the yes rules, a child's guardian, renewal, removing deletes all), `test_r133_c_views.py` (each sink per profile), `test_r133_c_whole.py` (a saree or dress fills top and bottom; R13's engine tests unchanged), `evals/r133/household.py` |
| **D** screens (after the mockups) | `r13-3-d` | all (screens) | the browser tests only; the three builders' console modules are drawn exactly from the mockups | `tests/browser/test_r133_wardrobe_extras.py` (390 × 844 and 1440 × 900, Night and Day; every state of section 9; the visual gate `tests/browser/test_ui_audit.py`) |

### 7.3 The join, Book, ADD, review and pull request

1. **I1 join** (`r13-3-i1`): merges A, B, C and D; completes the wiring; runs every `evals/r133` suite and puts them in
   `evals/run_all_mock.py`; a smoke run through the real tab with made-up wardrobes (its screenshots compared with the
   approved mockups); the touched tests once.
2. **Book writers:** cards C-a to C-d in `docs/architecture/JARVIS-Architecture.md`; `scripts/arch_coverage.json` (the two
   collections, the routes, the settings, the console files); every page and narration the Book's `pages --list` names
   restamped until `pages --check` and the narration check pass.
3. **ADD update** (kept privately, never committed): section 5's chapters; chapter 10 regenerated.
4. **One combined security and code review** (fresh context; the security reviewer for the profile boundary, the yes,
   the outside calls and the household routes), its fixes, then the one final check pass (the whole unit suite, ruff,
   mypy, the mock evals, the docs checks, the R13.3 browser file).
5. **PR** `v13.3.0 · R13.3 Wardrobe extras · Mark XXVIII`. The owner merges.

---

## 8. Evals on made-up wardrobes

- **The fixtures** (`tests/fixtures/r133/*.json`, seeded; tuning and **held-out** seeds kept apart): wardrobes of 40 to
  400 pieces in every state, with pairs, sets, private basics, festive, rain and winter pieces and made-up wear
  histories; households of 1 to 4 members (adults and children, private and shared pieces, the new types); trips of 1
  to 14 days with made-up Open-Meteo answers (hot, cool, rain, missing days, out-of-range values) and a moving clock;
  capsules of 2 to 20 pieces; kit fills; gap timelines (a pair at the cobbler, a shirt in the basket, no dress shoes
  owned); repair timelines.
- **Per-row suites** (`evals/r133/*.py`, run by `evals/run_all_mock.py`), each with **broken-on-purpose controls that
  must fail**: `trips` (a reused trouser counted twice; the spare dropped; rain ignored; a Needs repair piece listed; a
  private basic named in the tool's text), `capsule` (formality ignored; a brown belt with black shoes counted; a set
  part counted alone), `kits` (a basket piece called ready; "you have none" for a piece in the laundry; half a pair),
  `similar` (colour ignored; another type in the same-kind list; a private piece named outside the console), `gaps` (a
  cobbler pair called absent; a laundry shortage called absent), `care` (a wearable note that excludes; a fixed piece
  still excluded; the event and the entry in two commits), `wear` (unconfirmed wears counted; a price shown with no
  wear), `unused` (an automatic archive; festive judged on 180 days; a rain piece listed in May), `household` (a tool
  context from the whole view; a shared private piece; a child's yes ticked as "self").
- **Cross-cutting:** the household scan (6.3); R13's static tests (no real clock under `wardrobe/`, the pixel panels'
  rules, colours only as tokens in `console-wardrobe.css`); the Privacy cap; R13's and R13.1's own suites unchanged.
- **His own checks stay at home** (section 10): he tells Claude in words what he saw; nothing of his is uploaded or
  committed.

---

## 9. Screens needing mockups

Mockups on branch `r13-3-mockups` (`docs/plans/r13-3-mockups/`, never merged; the owner's ui-ux-pro-max rule; the
console's look unchanged, its tokens and components only; Night and Day; phone 390 × 844 and desktop 1440 × 900), each
screen listed with one plain sentence in its `INDEX.md`. **Drawn** on `r13-3-mockups` @ `f9ce343`: 10 screens, 32
states, 128 shots and a contact sheet; the shots' check pass found nothing (no cut label or overflow, every phone
target at least 44 px, every text line at WCAG AA contrast or better).

1. **Helpers → Wardrobe, the new sections:** Plan ahead, Repair and care, Wear and review in their places; with a
   member: the whose-wardrobe picker (Me chosen; a member chosen).
2. **Trips:** a new trip (town search with its results and the Open-Meteo line, dates, from your calendar, who, days'
   occasions, own lines); the packing list (each day's look and weather, the list with reuse marks, basics as counts,
   wash first, packed ticks, Move packed pieces); a trip too far for the forecast (his assumed weather).
3. **Capsules:** picking the pieces; the result per occasion with the pieces' shares, pieces in no look, "needs
   footwear" and the three pieces that would help.
4. **Kits:** the kits with the starters; a filled gym kit (ready lines, wash first, none owned, Wearing these).
5. **Before you buy:** typed (kind, colour) and its result; Camera → Wardrobe's sixth step with a photo, the kind
   chips and the result.
6. **Repeated gaps** with the absent and temporary classes.
7. **Repair and care:** a piece's "Needs repair or care" form; the queue (a blocking entry at the cobbler with its due
   date, a wearable note); Back and fixed.
8. **Wear and cost** with prices, wears and cost per wear; the price form on a piece.
9. **Unused pieces** with their reasons and the four actions.
10. **Household:** add a member with their yes (an adult; a child with a parent's yes; refused); Camera → Wardrobe →
    Add pieces with Whose?; transfer a piece (the confirm dialog).

Privacy's two rows and the settings use existing patterns (no mockup).

---

## 10. Owner steps after deploy (plain, numbered, on the phone)

1. **A kit (2 minutes):** Helpers → **Wardrobe** → **Plan ahead** → **Kits** → **Gym** (from the starters) → **Fill**.
   See that each line is a ready piece, or says what to wash.
2. **A short trip (3 minutes):** **Trips** → **New trip** → type the town and pick it → the dates → **Make the list**.
   Check that trousers worn twice appear once and that socks and underwear are counted.
3. **Before you buy (1 minute, in a shop or at home):** Camera → **Wardrobe** → **Before you buy** → photograph a belt
   or a shirt → tap its kind. See your similar pieces and where they are.
4. **A repair (1 minute):** Pieces → a piece → **Details** → **Needs repair or care** → "Can it still be worn?" **No**
   → Save. Ask "what should I wear tomorrow" and see it is left out; then **Back and fixed**.
5. **Prices (optional):** a piece's **Details** → **Price paid**. Wear and cost shows the cost per wear after a wear.
6. **Household (optional, 3 minutes):** **Settings** → **Household wardrobes** → **Add someone** → read the statement to
   them and let them tick it (for a child, you tick it as the parent or guardian) → **Save**. Then add one of their
   pieces in Camera → Wardrobe with **Whose?**.
7. **Privacy (1 minute):** **Privacy** → **Wardrobe** → the two new rows → **Export** one and see it holds words and
   numbers only.

Tell Claude in words what worked and what didn't; nothing of yours is uploaded or committed.

---

## 11. Risks, cost and known limits

1. **A household shares one wardrobe limit:** 400 pieces by default (up to 500 in settings); a large family may need a
   bigger store, which would be its own small plan.
2. **Forecasts are 16 days at most:** a trip further out uses his assumed weather until he opens it again inside the
   16 days.
3. **The town search sends a name:** only the name he types, to the same free weather provider; he can choose "Home" or
   assume the weather instead.
4. **Colour names are coarse:** R13's 18 colours; "near" is a fixed table, so a navy and a black may not match. The
   photo's look-alike order helps where fingerprints exist.
5. **Wears start when the piece was added:** cost per wear counts only wears JARVIS saw; the screen says so.
6. **The new types draw no 3D shape:** a saree or a dress shows as a checklist line in Try it on (D16).
7. **A rollback after R13.3:** R13's index is untouched; an older JARVIS ignores members' plans' profile and treats them
   as his, and leaves the new types out of outfits.
8. **Privacy rows:** R13.3 adds 2 of the 13 that fit under the cap with its headroom; if R12 and R8.2 together add more
   than 11, `MAX_CARDS` must rise (its test allows up to 200).
9. **Nothing ran on his wardrobe:** every bar is on made-up data; his steps are the live proof.

**Cost:** ₹0 a month. Fixed rules, the free Open-Meteo service JARVIS already uses, Firestore inside its free tier, no
new account, key, secret or paid call, nothing to buy. Built on the Claude subscription.

---

## 12. What checking the code found

1. **R13's records refuse unknown fields** (`wardrobe/model.py:139`): a price or an owner on a piece would make the
   wardrobe unreadable after a rollback, so the extras keep their own documents (D2).
2. **R13's plans ignore unknown fields** (`styling/plans.py:81`): a plan's profile and members' preferences are safe there.
3. **Repair already has its states** (`states.py:118–119`): `damaged` and `repaired` exist, so a repair needs no new
   state or event kind; what is missing is the issue, the next step, where and when (D11).
4. **Wears are already counted** (`Piece.wears`, `Piece.last_worn`); **no price exists anywhere**.
5. **R11's weather is 2 days at home** (`helpers/house/weather.py:request_params`), reads at most 72 hours and has no
   minimum temperature; R11 knows only Kerala's 14 district centres (`helpers/house/models.py:59`). A trip needs its
   own 16-day daily read and a town search (D5).
6. **Google's Places search could find a town** (`places/google_maps.py`) but is a metered Google item; Open-Meteo's
   geocoding is free, keyless for personal use and the provider JARVIS already credits.
7. **The engine is pure and already takes what the extras need** (`engine.suggest`, `Ask.excluded`, `likes`, `rain`,
   `hot`, `cold`): trips, capsules and kits reuse it rather than a second engine.
8. **R13's types are mostly men's and unisex clothes** (`model.py:91–100`), and a type the rules don't know is never
   dressed (`rules.py:98`): household wardrobes need the new types and a whole slot (D15).
9. **The place kind `travel` exists** (`model.py:131`): "Move packed pieces" uses it.
10. **Before you buy can stay on the phone:** Find already compares fingerprints there (`catalog/matching.py`); only
    words go to the server.
11. **New tools need no new permission row or Telegram rule:** both match the `wardrobe_*` and `outfit_*` prefixes
    (`permissions/groups.py:582–600`, `telegram/rules.py:71`).
12. **Privacy has 77 rows** under a cap of 120 with 30 spare: 13 fit for this and the two plans beside it; R13.3 adds 2.
13. **`config.py` is pinned at 793 lines and `app.py` at 752** (`tests/test_r63_seams.py:85–88`): settings go in a base
    class in `config_coach.py`, wiring in `api/r13_wiring.py`.
14. **The version is 10.0.0** (`src/jarvis/__init__.py:3`) with the hotfix 10.0.1 in flight; pins listed at I0.

---

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v13.3.1 | 7 Dec 2026, 03:55 IST | R13.3 | First edition: the nine extras rows 367–375 (EXT-01 … EXT-09) with acceptance tests from the workbook's checks; decisions D1–D20; the extras' own sealed documents (R13's index untouched for rollback); trips with Open-Meteo's free geocoding and 16-day forecast; capsules, kits and Before you buy on R13's engine and the phone's matching; gaps, repair and care, wear and cost, unused pieces; household wardrobes with each member's yes, one profile view and members seen only on the console; household types and a whole slot; six tools under the existing rows; two Privacy rows; I0 seams S1–S13; builders A–D; evals on held-out made-up data; mockups; owner steps; ₹0; risks; what checking the code found; rows 364 and 321 stay Later | 🛠 Mark XXVIII |

---

## Questions for the approval stop

Nothing is built before his answer; "go with the defaults" is an answer.

- **Q1 · The mockups.** "Do these screens look right?" Default: **approved as drawn**; the builders build exactly from
  them.
- **Q2 · A trip's weather.** "To plan a trip's clothes, JARVIS looks up the town's forecast. It sends the town's name to
  Open-Meteo, the free weather service it already uses for your home, and nothing else. Is that all right?" Default:
  **yes**. Otherwise every trip asks you to pick the weather you expect.
- **Q3 · Wardrobes for others at home.** "Will anyone else at home have a wardrobe in JARVIS? And should JARVIS add
  clothes types such as saree, salwar, kurti, dress, skirt and school uniform?" Default: **only you until you add
  someone**, each with their own yes (a parent's or guardian's for a child); **the types are added** (you can ignore
  them).
- **Q4 · Chat and voice for their clothes.** "Should JARVIS's chat and voice also see your family's clothes (for
  example 'where is Kiran's school shoe')?" Default: **no**: their wardrobes are seen only on your console, and their
  laundry is moved by tap there.
- **Q5 · A 3D figure for family members.** "Try it on draws your own figure. Should family members get one too?"
  Default: **later**: their outfits show as a checklist now; a figure for them needs their own measurements and their
  own yes, and shapes for sarees and dresses, which would be its own plan.
