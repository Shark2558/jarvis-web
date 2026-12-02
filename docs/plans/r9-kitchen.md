Version v9.0.3 · 2 Dec 2026, 03:40 IST · Release R9 · Status: Approved · Owner: 🛠 Mark XXVII

# R9 and R9.1 — Kitchen & nutrition vision: the plan

**Releases:** R9 "Kitchen & nutrition vision" (`v9.0.0`, the 12 rows that need only the phone in his hand, and row 400: safety lines spoken even with Voice off) and R9.1 "Your kitchen camera" (`v9.1.0`, the 6 rows that need a camera fixed in the kitchen). One plan. R9 is built now. R9.1 is planned here and is its own pull request after R9: the owner is buying a fixed kitchen camera read on the home laptop (D1, option b).

**Order and approval:** the owner's order (17 Nov 2026, reaffirmed 27 Nov) is calls → R5.2 → R8 → R8.1 → **R9**. R8 and R8.1 went live together as `v8.1.0` on 1 Dec 2026 (01:55 IST), and their hotfix `v8.1.1` at 11:21 IST. His rule "each vision release starts only after he confirms its cameras" is met for R9: every R9 row runs on his own phone (the R7 app or Chrome), which he confirmed on 14 Nov. **The owner's answers at the approval stop (1 Dec 2026, about 14:00 IST):** D1 option (b), he buys a fixed RTSP/ONVIF camera over the counter (about ₹2,000), read on the home laptop after R8's no-cloud check, so R9.1 follows R9 as its own pull request; D2 all four mockups approved (`r9-mockups` @ `c2684ef`); D4 build "Ask Claude about this dish"; and G58 yes: safety lines are always spoken, even with Voice off (R8.1's handstand "Come down now." now, R9.1's boil-over later), a new workbook row 400 in R9.

**Layers:** 1 (the Camera panel's new Kitchen pane; Helpers → Kitchen gains meals, the plate and the warnings), 2 (the vision engine: a one-photo driver `still` and a new arithmetic task `measure`; the `embed`, `text`, `code`, `objects` and `colour` tasks reused), 3 (the use-case registry gains the kitchen spot), 5 (meals, dish learning, the plate, labels, the pantry's stock, the kitchen coaches), 6 (the e-mailed grocery receipts' item lines, R11's reader), 7 (the meal log and dish fingerprints, sealed), 8 (the brief's kitchen line, a spoken jar answer, an optional expiry nudge). Cross-cutting: privacy, security (a photo leaves the phone only on a paid tap he makes), evals. **Skill:** Health & Wellbeing (meals, the plate, the kitchen coaches; ADR-20's 11th skill). **Phase:** 5 (home and camera) with Phase 3's memory of his dishes and Phase 4's brief and nudge.

**Sources read for this plan (1 Dec 2026):** the workbook `JARVIS_Requirements_Complete_v13.1.12.xlsx` (rows 175, 176, 241–246, 249–253, 255–259: features, remarks, exit checks); the Architecture Design Document v8.1.0 (kept privately; chapters 03, 04, 05, 08, 10, 11 and 12, through a private summary); `docs/plans/r8-vision.md` (format, the live driver, the registry, the sealed stores); `docs/plans/r7-mobile.md` appendix A (the tasks each use case needs); `docs/plans/r11-free-helpers.md` (the kitchen helper, D15); `docs/plans/r11-1-observations.md` D10 (pictures reach only a seeing, non-training brain); the code in `src/jarvis/coach/usecases.py`, `src/jarvis/coach/store.py`, `src/jarvis/coach/water.py`, `src/jarvis/vision/results.py`, `src/jarvis/api/static/console-vision.js`, `console-vision-r13.js`, `console-camera-panel.js`, `console-helpers-kitchen.js`, `src/jarvis/helpers/kitchen/*` (models, pantry, recipes, nutrition, receipts), `src/jarvis/groceries/*`, `src/jarvis/picture/eyes.py`, `src/jarvis/llm/pricing.py`, `src/jarvis/keyring.py`, `tests/test_r8_not_medical.py`, `tests/test_r13_seams.py`.

---

## 1. What you get (in plain words)

**In your kitchen, with your phone (R9).** A new **Kitchen** pane in the Camera panel turns your phone into a kitchen helper. You point the phone, take a photo, and JARVIS reads it on the phone. You always see what it found and tap **Confirm**, **Correct** or **Retake** before anything is kept.

- **Log a meal (row 241).** Photograph your plate. The first few times you name each dish yourself (from a starter list of common Indian regional dishes, the cuisines you pick in Helpers → Kitchen first, or in your own words). After that JARVIS suggests the five dishes it thinks most likely, learned only from your own confirmed meals, on the phone. Your correction always wins and teaches it. The meal is kept with its rough nutrition ("about", from the same US reference values R11 uses, or from a recipe you saved). If a dish puzzles it, an optional **Ask Claude about this dish** button shows the price in ₹ first; only then, and only for that one tap, does the photo leave the phone, and it is never stored.
- **The balanced plate (row 245).** From the dishes you confirmed, JARVIS shows how your plate splits into food groups (vegetables and fruit, cereals, pulses and eggs or meat, milk and curd, fats) next to the "My Plate for the Day" proportions published by ICMR-NIN, with the source named. You can drag the split if it looks wrong. It is a picture of your plate, never medical advice.
- **Scan a label (row 242).** Point at a packet's nutrition table. JARVIS reads energy, protein, carbohydrate, sugars, fat and sodium, per 100 g and per serve, and the barcode, on the phone, with no internet lookup. You confirm or correct the numbers, and the product is kept for the next time you eat it.
- **Your pantry from a photo (row 175).** Photograph the fridge or a shelf. JARVIS lists what it can see and read (packets, labels, barcodes and a few fruits and vegetables), and you tick what to add to your pantry. Grocery receipts you already allowed in R11 can also offer their items as ticks.
- **Running low and expiry (row 176).** When you log a dish you cooked from a saved recipe, its ingredients go down in your pantry. Items you marked with a best-before date warn you two days ahead. Warnings show in Helpers → Kitchen and as one line in your morning brief; a nudge is optional.
- **Kitchen measures by photo (rows 250, 252, 256, 258, 255).** How full your water bottle is, after a one-time empty-and-full calibration (it adds to your water count); how ripe a banana, mango, tomato, papaya or guava is and whether it has visible spots; how much of a bunch of greens you kept after trimming; how brown cut fruit has turned since you cut it; and a guided check of your fridge door's seal (the paper test), with a dated result each side.
- **Your grocery mix (row 251).** Photograph your basket or open a receipt: JARVIS shows the share of each food group you bought. Your ticks win.
- **Safety lines are always spoken (row 400, G58).** With Voice off, a coach's safety line is still said aloud: the handstand's "Come down now." today (you can't read the screen upside down), the boil-over warning in R9.1. Counts and tips stay silent with Voice off.
- **"What's in this jar?" (row 253).** Hold the phone up to a jar: JARVIS reads its label aloud, or says what it sees when there is no label, and says "I can't read it" rather than guess.

**With the kitchen camera you are buying (R9.1, its own release after R9; it runs on the home laptop).** A tiffin packing check against the list you set, a prep checklist from a saved recipe's ingredients, cooking-step guidance (research-grade, built last), a boil-over early warning (an **extra** warning only, never a fire or gas detector, and always spoken, even when voice is off), the dosa or idli batter's rise, and whether the tiffin's lid clips are closed.

**Privacy.** Photos are looked at on the phone and thrown away. What is kept: dish names, portions, rough nutrition, label numbers, counts, scores, colour stages and dates; never a picture. Meals are health data: sealed, listed in Privacy with export and delete. The fingerprints JARVIS learns your dishes from are numbers made from a photo (never the photo), sealed, and deletable in one tap. The paid dish check is the only time a photo leaves the phone, and only when you tap it.

**What it costs.** ₹0 a month. Everything runs on your phone, with no AI call. The optional **Ask Claude about this dish** costs about ₹0.03 a tap on the fast brain (up to about ₹1 on a larger one), shown before each tap and counted inside your ₹3,000 limit.

**What you do (after R9 is merged).** Open JARVIS on the phone → Camera → Kitchen, allow the camera, and log one meal, scan one label and take one fridge photo (section 10).

---

## 2. The rows and their acceptance tests

Each test is written from the row's own exit check in the workbook (copied in full into `docs/plans/r9-integration/ROWS.md` at I0); where the workbook gives a figure, it wins. CI proves each test on synthetic data (section 8); the owner's own meals, packets and fridge are the live proof, and they stay on his phone.

### 2.1 R9 `v9.0.0` — the phone in your hand (12 rows) and row 400

| Row | Feature | Use case id (input) | Tasks | Acceptance test (from the exit check) |
|---|---|---|---|---|
| 241 | AI food recognition and meal logging | `dish` (photo) | `embed`, `quality` | **Top-1 and top-5:** on synthetic fingerprint sets (30 dishes, mixed lighting), once a dish has 3 confirmed photos its right name is in the top 5 for ≥ 90 % and first for ≥ 70 %; **edit rate:** every correction becomes the kept dish and the next suggestion learns from it (a test); **logging time:** a meal whose first suggestion is right takes ≤ 3 taps after the photo. A dish with no match says "Name this dish", never guesses. Nothing is kept before Confirm |
| 242 | Packaged food nutrition-label scanner | `label` (photo) | `text`, `code`, `quality` | **OCR field accuracy:** on 30 synthetic Indian label tables (with OCR noise: O for 0, broken lines, two columns), energy, protein, carbohydrate, total sugars, added sugars, total fat, saturated fat, trans fat and sodium are read right in ≥ 95 % of fields; **unit extraction:** per 100 g or 100 ml versus per serve is never swapped (a test), kJ is converted to kcal, mg versus g kept right in 100 % of fixtures; **correction time:** a wrong field is fixed by one tap and typing. Nothing is kept before Confirm |
| 245 | Balanced-plate composition coach | `plate` (photo) | `colour` (shares) | **Food-group recall:** the confirmed dishes' groups come from the plate table for 100 % of the starter dishes, and an unlisted dish asks him; **editable area-share error:** on synthetic plates the colour split is within 10 points of the truth before he edits, and his drag always wins; **comprehension:** the card uses plain words, names its source, and passes the not-medical scan |
| 175 | Kitchen inventory from photos, the camera and grocery receipts | `fridge` (photo) | `objects`, `text`, `code` | On fixture photos' results (objects, words and barcodes), the proposed list names every item a fixture holds that those tasks can find, and nothing it can't; **nothing is added to the pantry before his tick** (a test); receipt item lines are offered as ticks only from R11's authenticated grocery mails. The camera half of this row is R9.1's |
| 176 | Running-low and expiry warnings | — (pantry rule) | — | **"Cook a dish; its items go down":** logging a meal of a saved recipe takes each matched ingredient down by its grams (or one step when the pantry has no amount); an item at or below its low mark is in "Running low"; an item with a best-before date within 2 days is in "Use soon"; the brief's kitchen line names them; the optional nudge comes once a day inside his nudge hours |
| 250 | Known-container beverage fill-level tracker | `fill` (photo) | `measure` (level) | **Volume error:** on synthetic photos of calibrated containers the volume is within 10 % of the container's size; **unreadable-image rate:** a photo too dark, blurred or tilted more than 15° says "I can't read the level" instead of guessing; **user correction:** his typed amount wins; a drink logged here adds to R8's water count with Undo |
| 251 | Grocery basket food-group mix visual summary | `basket` (photo) | `objects`, `text`, `code` | **Category accuracy:** every item on the fixture lists maps to its food group from the group table, an unknown item goes to "Other" and asks him; **user correction rate:** his ticks and group changes always win and are counted in the result |
| 252 | Ripeness and visible defects (Indian fruit and vegetables) | `ripeness` (photo) | `measure` (colour shares) | **Ripeness stage:** on synthetic colour patches for banana, mango, tomato, papaya and guava, the stage (unripe, ripe, very ripe) is right with F1 ≥ 0.9; **defect recall:** dark-spot share within 5 points on synthetic spots; **waste:** the card says "eat soon" from the stage. He picks the fruit; the result says it judges colour only |
| 253 | Spoken "what's in this jar?" kitchen helper | `jar` (live) | `text`, `objects` | **Location success:** on fixture results, a printed label's main words are spoken within 2 s of being read; **wrong-object rate:** when the words score low it says "I can't read it" and never names a guess as fact; **usability:** it works with the screen read aloud by the browser voice and a big Stop; nothing is kept |
| 255 | Refrigerator door-gasket visual deterioration check | `gasket` (guided) | — | A guided paper test (close the door on a sheet of paper at each side and pull: firm, loose or falls) with a dated pass or fail per side and a trend over time; **visible tear recall** and **technician agreement:** no automatic tear detection is claimed (no permissive model exists): the optional paid check (D4) can look at one photo when he taps it; the card says when a technician should look (two loose sides) |
| 256 | Leafy vegetable trimming yield estimator | `trim` (two photos) | `measure` (green area) | **Trim-area error:** on synthetic before and after photos on the same board, the kept share of green area is within 5 points; **weight correlation:** when he types the two weights, both yields are shown side by side and kept, so the camera's figure can be compared with the scale's |
| 400 | Safety lines are always spoken, even with Voice off (G58; added 1 Dec 2026) | — (a console rule: `console-voice-safety.js`) | — | **Voice off:** the Workout pane still says "Come down now." (and its two siblings, the handstand's lines word for word); a count or a tip is not said; only lines in the one safety list are spoken over Voice off (a red-first test); R9.1's boil-over warning joins the list by a contract line |
| 258 | Cut-fruit browning score | `browning` (photos over time) | `measure` (Lab ΔE) | **Colour-change error:** ΔE (CIE76) from the first photo within ±2 on synthetic colours; the score (0–100) rises with ΔE; **analyst agreement:** the same pair of photos always gives the same score; the minutes since the first photo are kept with it |

### 2.2 R9.1 `v9.1.0` — the kitchen camera (6 rows; on the home laptop, D1 option b; its own pull request after R9)

| Row | Feature | Use case id | Tasks | Acceptance test (from the exit check) |
|---|---|---|---|---|
| 243 | Tiffin or lunchbox packing check | `tiffin` | `objects`, `measure` | **Missing-item recall** ≥ 90 % against the packing list he sets; **false rejection** ≤ 5 % on complete fixtures |
| 244 | Visual ingredient preparation checklist | `prep` | `objects`, `text` | **Visible ingredient recall** ≥ 90 % of a saved recipe's ingredients that the tasks can see; **checklist correction rate** counted; **completion time** kept |
| 246 | Visual cooking-step guidance (research-grade; built last) | `cook-steps` | `objects`, `measure` | **Step event F1** ≥ 0.8 on fixtures; **prompt timing** within 5 s; **safety misclassification** 0 on fixtures; if not reliable, the row ships as voice-guided steps ("next") and says so |
| 249 | Boil-over early warning (an extra warning only, never a fire or gas detector) | `boil-over` | `measure` (motion and foam at the rim) | **Pre-overflow warning recall** ≥ 90 % on synthetic pots; **false alerts** ≤ 1 per meal; always spoken, even with voice off; the words "This is an extra warning only. It is not a fire or gas detector." shown every session |
| 257 | Dosa or idli batter fermentation check | `batter` | `measure` (level, bubbles) | **Rise** within 10 % of the marked jar's height; **bubble-event precision** ≥ 0.8; **trend repeatability:** the same photos give the same trend |
| 259 | Tiffin lid-latch check | `latch` | `measure` (marked clip spots) | **Unlatched-clip recall** ≥ 95 %; **human verification** asked when unsure |

**R9.1 has its own plan:** `docs/plans/r9-1-kitchen-camera.md` (v9.1.1, 2 Dec 2026) designs these six rows on the home laptop from the code; where the two differ (prep's tasks are `objects` and `measure`, the batter's rise is kept up to 300 %), that plan wins.

**Row placement:** rows 247 (eating pace) and 248 (water at the desk) were built in R8.1 and R8. Row 254 (milk froth) was declined on 14 Nov and is not built. Row 124 (meal logging by photo, R17) overlaps row 241: R17's AI meal planner builds on R9's meal log; no row moves.

---

## 3. Decisions (safe defaults: each applies unless the owner answers otherwise)

| # | Question | Default |
|---|---|---|
| D1 | **The kitchen camera** (**answered 1 Dec 2026: option (b)**) | **(b):** a fixed RTSP/ONVIF camera over the counter, seen through the home laptop like the Imou, which must pass R8's no-cloud check (about ₹2,000, his purchase), at a safe distance from the stove. R9's rows are built now; R9.1's 6 rows run on the home laptop (the kitchen spot, `jarvis.coach.home` rules) and are their own pull request after R9. (Option (a), the tripod phone, was not chosen) |
| D2 | **Mockups** (**answered: all four approved**, `r9-mockups` @ `c2684ef`) | The screens follow the four mockups, with three notes for E: the paid button shows the computed price (the mockup's "about ₹2" is a placeholder: about ₹0.03 on the fast brain, up to about ₹1), the starter list's wording is "Indian regional cuisines" (his picks set in Helpers → Kitchen), and the Camera panel's seven tabs are laid 4 + 3 |
| D3 | How JARVIS learns your dishes | On the phone, from **your own confirmed meals**: each confirmed photo leaves a fingerprint (1,280 numbers from R13's on-device MobileNetV2, never the photo); a new photo's nearest fingerprints suggest the top 5. A **starter list** of about 60 common Indian regional dishes (the cuisines he picks in Helpers → Kitchen first) names the first ones (dal, rice, chapati, idli, dosa, sambar, upma, poha, puttu, appam, avial, thoran, fish curry, chicken curry, egg curry, curd rice, biryani, paneer dishes …). No ready, permissively licensed model recognises Indian dishes, so none is shipped. Your correction always wins |
| D4 | **"Ask Claude about this dish"** (**answered: build it**) | **Built, used only when you tap it.** The price in ₹ shows first (about ₹0.03 on the fast brain, up to about ₹1 on a larger one); the one photo goes only to a brain that sees and never trains on what it is sent (R11.1's rule), with no other data of yours; its answer is a suggestion you confirm; the photo is not stored anywhere. The same button serves the fridge-seal check (row 255). Alternative: not built (everything stays on the phone) |
| D5 | Where the nutrition numbers come from | R11's US reference values (USDA FoodData Central, public domain) and a starter recipe for each starter dish (ingredients in grams per serving), always shown as "about", with the honest label R11 uses. A packet you scanned uses its own label's numbers. ICMR-NIN's Indian food tables (IFCT 2017) are used only if NIN gives written permission (asked; no reply yet) |
| D6 | Label scans and the internet | **Offline:** the label and barcode are read on the phone; no product database is asked (Open Food Facts stays off). A product you confirmed is found again by its barcode next time |
| D7 | Pantry amounts and dates | Each pantry item may carry a level (full, half, low, out) or grams, and a best-before date; old pantry lists keep working with none. A dish logged as "cooked from my recipe" takes its ingredients down. "Running low" at or below a quarter; "Use soon" 2 days before best-before |
| D8 | Where the warnings reach you | Helpers → Kitchen and one line in the morning brief. The **expiry nudge is off** until you switch it on in Helpers → Nudges |
| D9 | The plate's reference | ICMR-NIN's "My Plate for the Day" (Dietary Guidelines for Indians, 2024), its proportions copied once into a table with the source and page named; the card compares, never advises a diet or a dose (the not-medical scan) |
| D10 | Whose meals | Yours. R9 logs meals for you only; there is no per-person picker (the camera follows no one in a photo) |
| D11 | How long things are kept | Meals: 90 days, the same setting as the coaches' results (7–365). Dish fingerprints, scanned products and the plate table: until you delete them. Measures: like every coach result |
| D12 | Receipt items | R11's authenticated grocery mails (Instamart, Fresh, Minutes and the others it lists) offer their item lines as unticked proposals in the Kitchen pane; nothing from a mail is kept unless you tick it. Every merchant's item format is unverified until a real receipt arrives |
| D13 | Safety cues | **G58 answered yes (row 400, in R9):** one shared helper speaks a coach's safety lines even when Voice is off (R8.1's handstand "Come down now." now; R9.1's boil-over warning later); every other line only with Voice on |

---

## 4. Architecture

### 4.1 Where it fits

```
 L1  Camera panel: Look · Results · Cameras · Wardrobe · Desk · Workout · Kitchen (new)    phone first
      │ pixel panes only (tests/test_r13_seams.py PANELS)          deep link ?do=kitchen (open, never act)
      │ Helpers → Kitchen (R11): + Meals today, the plate, Running low / Use soon
 L2  console-vision.js engine ── still(tasks, photo, {uses, setup}) (new) · live() (R8)
      │   tasks: text code objects quality embed colour (reused) · measure (new, plain arithmetic)
 L3  use-case registry: spot `kitchen`, mode still|live, the 12 R9 use cases (+ 6 R9.1 entries, off)
 L5  Health & Wellbeing: jarvis.meals (meal log, dish library, starter dishes, plate table)
      │ jarvis.helpers.kitchen (R11): + stock levels, best-before, cooked-recipe deductions, receipt item lines
 L7  kitchen_meals (sealed `coach`) · kitchen_dishes, kitchen_products (sealed `kitchen`) · coach_results (measures)
 L8  brief's kitchen line · nudge_expiry (off by default) · browser voice for the jar
```

### 4.2 The one-photo driver `still` and the `measure` task (I0, then builders A and C)

**Why a new driver.** R8's `live()` needs a live camera track and pulls frames at a rate, and R8 made `run()` tell no use case on purpose (ADR-47: a use case gets Results only from a driver that names it). A kitchen coach takes one photo (or two, before and after), and `embed` and `colour` are photo-only tasks. Feeding the coaches from the pane would break ADR-47. So I0 adds:

| API | Who calls it | What it does |
|---|---|---|
| `JarvisVision.still(taskIds, photo, {uses, setup, onError}) → Promise<void>` | the Kitchen pane (a pixel pane) | Runs each named task **once** on one photo (a camera frame taken on his tap, or a photo he picks), tells **only the use cases named in `uses`** one Result each (with `setup` as in R8), then lets the photo go. At most 4 tasks and 4 uses a call. The pane reads the outcome through `tally(id)` as with `live()` |

**`measure` (new task, v1):** plain arithmetic on the pixels, inside the engine (the pixels never leave the task), in `src/jarvis/api/static/console-vision-r9.js` (new; the R13 split pattern), registered before `sealRegistry()`. Data: numbers only: `{shares: [{band, share}]}` (CIE Lab colour bands of a fixed list per mode), `{lab: {l, a, b}}` (the mean of a region, for ΔE against an earlier number), `{level: 0..1, sure: 0..1}` (a liquid line in a calibrated box) and `{area: 0..1}` (green or marked area share). Modes are named by the use case's `setup` (`bands`, `mean`, `level`, `area`) and a region he taps (a box in 0..1 coordinates). `src/jarvis/vision/results.py` gains `measure` in `TASKS` and `MeasureData` (no point, box or pixel; a contract line in `docs/plans/r7-integration/INTEGRATION-B.md` section 3; the port core's byte pin moves with it).

### 4.3 The registry: the kitchen spot

`src/jarvis/coach/usecases.py` (I0 seam, frozen) gains `Spot` `kitchen`, `Release` `R9` and `R9.1`, a `mode` (`live` or `still`; R8's are all `live`) and the 18 entries: the 12 R9 use cases (`dish`, `label`, `plate`, `fridge`, `fill`, `basket`, `ripeness`, `jar`, `gasket`, `trim`, `browning`; row 176 is a pantry rule, not a use case) with their tally models, and R9.1's six (`tiffin`, `prep`, `cook-steps`, `boil-over`, `batter`, `latch`) marked "waits for a kitchen camera" (listed, never offered). Tallies keep counts, scores, shares, ΔE, ml and fixed labels (a fruit's stage from its list, a seal's side and result), never free text. `jar` keeps nothing.

### 4.4 Meals and the dish library (builder A)

- **The meal log:** `{prefix}kitchen_meals/{uid}_{yyyymmdd}`: AES-GCM under the keyring's **`coach`** purpose (health data, ADR-51), AAD `kitchen_meals/{uid}/v1`; at most 30 meals a day, each `{at, slot (breakfast, lunch, snack, dinner), dishes: [{name, portion (0.25..4 servings), source (starter, recipe, label, his own), values (kcal, protein, fat, carbohydrate, fibre, sodium; "about")}], plate shares (if he checked the plate), cooked_from (a recipe id, for row 176)}`. Dish names are his own words: kept as data, never instructions (they reach the brain only through the `meals` tool's quoted output). Swept after `coach_keep_days`.
- **The dish library:** `{prefix}kitchen_dishes/{uid}` (sealed under R11's **`kitchen`** purpose): his dish names, each with up to 12 fingerprints (the newest kept; 1,280 bytes each, the same quantised MobileNetV2 vector R13 keeps for clothes) and its starter or recipe link. At most 150 dishes (about 2.3 MB of fingerprints would break Firestore's 1 MiB limit, so the library is split into pages of 25 dishes: `kitchen_dishes/{uid}_{page}`). The suggestion runs **on the phone**: the pane fetches his library once a session, and a nearest-neighbour vote (cosine) names the top 5.
- **The starter dishes and plate table:** `src/jarvis/meals/data/starter_dishes.json` (name, aliases, food groups with shares, a starter recipe in grams), written by builder A from common recipes and checked against the USDA subset R11 ships; `plate_table.json` (ICMR-NIN "My Plate for the Day" proportions with its source and page, D9).
- **Nutrition:** `jarvis.helpers.kitchen.nutrition.Nutrition.dish` on the dish's recipe (his saved recipe first, else the starter's), times the portion; a scanned product uses its label's per-serve numbers. Always "about" with R11's label.
- **The paid dish check (D4, ADR-66):** `POST /v1/kitchen/ask` with the photo as a JPEG he just took (at most 1 MB, re-encoded on the phone at 1,024 px), a confirmation token from the ₹ card, and the question kind (`dish` or `gasket`). It goes through `jarvis.picture.eyes.Eyes` (R11.1: admitted, metered, the monthly limit first, a seeing and non-training brain only, no tools, no conversation, fixed instructions). The answer is parsed into at most 3 dish names (a fixed reply format; anything else is "I couldn't tell") shown as suggestions. The photo is held only for the call and never written anywhere (a test checks the store, the logs and the audit).
- **The brain's tool:** `meals` (R1, read-only, Health & Wellbeing; private on Telegram): meals and rough totals for a day or a week, the plate's average split. It is the only way meals reach the brain.

### 4.5 Labels, the pantry's stock and running low (builder B)

- **Label rules** (`console-coach-label.js`, pure): the FSSAI labelling rules' nutrition table (Food Safety and Standards (Labelling and Display) Regulations, 2020): rows by name (energy, protein, carbohydrate, total sugars, added sugars, total fat, saturated fat, trans fat, sodium; cholesterol when printed), columns per 100 g or 100 ml and per serve, units (kcal and kJ, g and mg), and the serving size. The barcode (`code`) keys the product. The tally keeps the field count read and corrected; the **product** (name he types or confirms, barcode, values) is kept in `kitchen_products/{uid}` (sealed `kitchen`, at most 300).
- **Pantry from a photo** (`console-coach-fridge.js`, pure): `objects` (the vendored COCO model knows only a few foods: banana, apple, orange, broccoli, carrot and containers), `text` (words on packets, matched to his pantry names, his saved products and the groceries key) and `code` (his saved products) → a proposed list with a reason each ("read on the packet", "barcode of a product you scanned", "looks like bananas"). He ticks; ticked items go through R11's `KitchenService.add`.
- **Stock levels** (D7): `jarvis.helpers.kitchen.models.Kitchen` gains `stock` (per pantry name: `level` or `grams`, `best_before`), with defaults so every existing kitchen document reads unchanged (a test on a stored R11 document). `jarvis.helpers.kitchen.stock` (new, pure): a cooked recipe's deduction, the low mark, "use soon". The brief's kitchen line (`jarvis.helpers.kitchen.brief`) and `nudge_expiry` (new nudge kind, off by default, once a day) read it.
- **Receipt item lines** (D12): `jarvis.helpers.kitchen.receipts` gains `item_lines(text, merchant)` (pure, the same masking and authenticity rules), producing names only, offered as unticked proposals for 7 days and never kept unless ticked.

### 4.6 The measure coaches (builder C)

Each is a use-case module that holds no page, network or storage, on R9's `measure` and R8's helpers (`console-coach-geom.js` for regions and smoothing):

- **Fill level (250):** a container is set up once (an empty photo, a full photo and its volume in ml, kept as numbers in `coach_routines` under its name, sealed); a photo gives the level line in the calibrated box and the ml; tilt and blur refuse. A drink he confirms is logged through R8's `WaterLog` port (`jarvis.coach.water`), with Undo.
- **Ripeness (252):** per fruit (banana, mango, tomato, papaya, guava; the list can grow), fixed Lab colour bands for each stage and a dark-spot band, with a white-reference tap (a plate or paper in the photo) to correct the light. "Colour only: taste may differ."
- **Trim yield (256):** green area before and after on the same board (the board's size from his first photo); optional weights.
- **Browning (258):** the cut fruit's mean Lab colour at the first photo, then ΔE at each later photo, the score and the minutes.
- **Door seal (255):** a guided paper test, side by side (top, bottom, hinge, handle), each firm, loose or falls; a dated result per side and a trend; the optional paid look (D4).

### 4.7 Basket and jar (builder D)

- **Basket (251):** from a basket photo (objects, words, barcodes) or a receipt's item lines, each item mapped to a food group by the plate table's group list and the groceries key; shares by count (or by weight when a scanned product says it); his ticks and changes win and are counted.
- **Jar (253):** a live look (`live(['text', 'objects'], {uses: ['jar'], rate: 2})`) that speaks the label's main words through the browser voice (₹0) and says "I can't read it" below a score; it keeps nothing; a big Stop; "Jarvis, stop looking" ends it.

### 4.8 The Kitchen pane (builder E, after the mockups)

`src/jarvis/api/static/console-coach-kitchen.js` (new pixel pane; split into `console-coach-kitchen-meal.js` and `console-coach-kitchen-measure.js` so no file passes 800 lines): a picker (Meal · Label · Pantry · Measures · Basket · Jar · Seal), the camera tap, the "Is this right?" card (Confirm, Correct, Retake), the ₹ card for the paid check, and the results. Helpers → Kitchen (`console-helpers-kitchen.js`, R11) gains "Meals today", the plate and "Running low / Use soon". It uses only the console's existing components and colours (the owner's rule: never change the aesthetics).

### 4.9 Cost, CPU and storage

- **CPU:** a still photo runs each task once (`embed` about 60 ms, `text` 1–3 s on a phone, `measure` under 50 ms); the jar's live look at 2 a second. No battery concern.
- **Storage:** meals about 5–20 writes a day; the dish library grows by one fingerprint a confirmed photo (capped); well inside Firestore's free tier.
- **Money:** ₹0 a month; the paid check only on his tap (D4).

### 4.10 No new dock tab (ADR-35); ways in

The Camera dock tab → Kitchen; the deep link `?do=kitchen`; Helpers → Kitchen's "Log a meal" opens the pane; "Jarvis, log my meal" opens it (it never takes a photo by voice).

---

## 5. ADRs to add and the ADD chapters each release updates

**New ADRs in the Architecture Design Document, chapter 08 (kept privately), from the next free number (ADR-64 is the last):**

| ADR | Decision | Status when the PR merges |
|---|---|---|
| ADR-65 | A one-photo driver `still()` tells only the named use cases, once; the `measure` task is plain arithmetic that returns numbers only (extends ADR-47) | Accepted (R9) |
| ADR-66 | "Ask Claude about this dish": a photo leaves the phone only on his tap, after the ₹ card, to a seeing and non-training brain through R11.1's picture path, with no other data and never stored (a narrow exception to ADR-19's "no cloud vision") | Accepted (D4: build it) |
| ADR-67 | Meals are health data, sealed under `coach`, with Privacy rows, export and delete, and reach the brain only through the read-only `meals` tool; dish fingerprints are numbers, never pictures, sealed under `kitchen` and deletable in one tap | Accepted |
| ADR-68 | The pantry gains stock levels and best-before dates on R11's kitchen document with defaults (old documents read unchanged); a cooked recipe takes its ingredients down; warnings in the brief, the nudge off by default | Accepted |
| ADR-69 | The kitchen spot (R9.1): a fixed camera through the home laptop (D1 option b); boil-over is an extra warning only, never a fire or gas detector, and is always spoken (row 400's helper) | Proposed (R9.1) |

**Chapters updated by R9 (in the R9 PR's ADD step, kept privately):** 03 (L2 `still` and `measure`; L5 `jarvis.meals`, the stock; new components C96 Meal log and dish learning, C97 Labels and pantry stock, C98 Kitchen measures, C99 the Kitchen pane); 04 (collections `kitchen_meals`, `kitchen_dishes`, `kitchen_products`; the kitchen document's `stock`; Privacy rows; "what never leaves the device"); 05 (the paid photo path, OCR words and dish names as untrusted data, threats); 06 (the paid check's ₹ per tap); 07 (`evals/r9` suites); 08 (ADR-65 to ADR-68, ADR-69 proposed); 09 (refreshed: it is stale since v6.4.2); 10 (regenerated from the new workbook); 11 (R9 built; what R9.1 and R17 inherit); 12 (gaps found, risks of section 11); 13 (verification).

**Chapters updated by R9.1:** 02 (the kitchen spot's deployment), 03, 07, 08 (ADR-69 accepted), 10, 11, 12.

---

## 6. Privacy and safety

1. **No picture is kept.** Photos are looked at on the phone and thrown away (ADR-19). The R7 "no picture leaves" suite runs on every new module; the only exception is the paid check's one photo on his tap (ADR-66), which is never written to the store, a log or the audit (a test).
2. **Meals are health data** (ADR-51, ADR-67): sealed under `coach`, in Privacy's "Health and fitness" section as "Meals you logged" (count, export as JSON, delete with the passkey), kept 90 days by default, never logged, private on Telegram, and read by the brain only through `meals`.
3. **Dish fingerprints** are 1,280 numbers per photo, not pictures; sealed under `kitchen`; Privacy's "Dishes JARVIS learned" row shows the count and deletes them all (or one dish) with the passkey.
4. **Not medical.** The not-medical scan (`tests/test_r8_not_medical.py`) extends to every R9 string: each `console-coach-*.js` module's words, `jarvis.meals`' words, the plate card and the stock warnings. Nothing says a diet is right or wrong for him, names a condition or a medicine, or gives a dose. The plate names its source.
5. **Untrusted words.** Words read from a packet, a jar or a receipt, and a dish name from the paid check, are data: shown for him to confirm, never followed as instructions (the brain sees them only as quoted tool output).
6. **The camera door** stays R7's and R8's: the camera starts only from a tap; the "Camera on" chip while live; "Jarvis, cameras off" stops the jar's look; no voice command takes a photo.
7. **Food safety.** "Use soon" and ripeness are reminders from dates and colour, never a judgement that food is safe to eat; the card says "If in doubt, throw it out."
8. **R9.1's boil-over** is an extra warning only, never a fire or gas detector, always spoken (D13); the stove is never controlled.

---

## 7. Build: one plan, one pull request for R9

Branches from `main` (`v8.1.1`). Every branch is pushed as soon as it has a commit. After I0, no two builders own the same file; a seam file changes only with a contract line in `docs/plans/r9-integration/I0-SEAMS.md`.

### 7.1 I0 seams (`r9-i0`)

| # | Seam | File(s) | Owner after I0 |
|---|---|---|---|
| S1 | Result contract: `measure`, `MeasureData`; the line in R7's INTEGRATION-B | `src/jarvis/vision/results.py`, `docs/plans/r7-integration/INTEGRATION-B.md` | I0 (frozen) |
| S2 | Port core: `still()`; imports and registers the R9 task module before the seal; the byte pin | `src/jarvis/api/static/console-vision.js`, `tests/test_r7_b_console.py` | I0 (frozen) |
| S3 | The R9 task module (stub: `measure` says "not installed") | `src/jarvis/api/static/console-vision-r9.js` (new) | C |
| S4 | Registry: spot `kitchen`, releases R9 and R9.1, `mode`, the 18 entries and their tally models | `src/jarvis/coach/usecases.py` | I0 (frozen) |
| S5 | The meals package: meal and dish models, the sealed stores `kitchen_meals`, `kitchen_dishes`, `kitchen_products` | `src/jarvis/meals/__init__.py`, `models.py`, `store.py` (new) | I0 (A and B fill the services) |
| S6 | The kitchen document's `stock` (defaults; old documents read) | `src/jarvis/helpers/kitchen/models.py` | I0 (B writes `stock.py`) |
| S7 | Routes: `/v1/kitchen/meals` (POST, GET, DELETE), `/v1/kitchen/dishes` (GET, PUT, DELETE), `/v1/kitchen/products` (GET, PUT, DELETE), `/v1/kitchen/stock` (GET, PUT), `/v1/kitchen/proposals` (GET), `/v1/kitchen/ask` (POST, the paid check: a 501 stub) | `src/jarvis/api/kitchen_vision.py` (new) | I0 / A / B |
| S8 | Privacy rows "Meals you logged", "Dishes JARVIS learned", "Products you scanned" | `src/jarvis/meals/privacy.py` (new) | I0 |
| S9 | The brain's tool `meals` (R1) and its register entry | `src/jarvis/meals/tools.py` (new), `src/jarvis/skills/catalogue.json` | I0 |
| S10 | Ports the builders implement: `DishSuggestions` (server half: the library's pages), `PlateTable`, `StarterDishes`, `StockRules`, `ReceiptLines`, `PaidLook` | `src/jarvis/meals/ports.py` (new) | I0 |
| S11 | Camera panel pane `kitchen`; deep link `do=kitchen`; `APP_ASSETS`; the pixel panes widened | `console-camera-panel.js`, `console-r7-links.js`, `src/jarvis/api/console.py`, `tests/test_r13_seams.py`, `tests/r7_fakes_b.py` | I0 (frozen) |
| S12 | The not-medical scan and the R9 words | `tests/test_r8_not_medical.py`, `src/jarvis/meals/words.py` (new) | I0 |
| S13 | Nudge kind `nudge_expiry` (off by default) and the brief line's hook | `src/jarvis/helpers/kinds.py`, `src/jarvis/helpers/kitchen/brief.py` | I0 (B fills the line) |
| S14 | Wiring skeleton, settings, version `9.0.0` (every pin listed first: `grep -rnE '__version__ ==\|"version"\] ==\|release\.version' tests`), seams notes, the rows' exit checks | `src/jarvis/api/r9_wiring.py` (new), `src/jarvis/config.py`, `src/jarvis/__init__.py`, `docs/plans/r9-integration/I0-SEAMS.md`, `ROWS.md` (new) | I0, then I1 |
| S15 | Test fakes: synthetic images (RGBA arrays in Node), fingerprint sets, label texts with OCR noise, fixture result lists | `tests/fixtures/r9/*.mjs`, `tests/r9_fakes.py` (new) | I0 (builders add their own files beside them) |
| S16 | Row 400 (G58): the one shared speak helper; a line in its safety list is spoken even with Voice off (a contract line and a seam test) | `src/jarvis/api/static/console-voice-safety.js` (new) | I0 (frozen; E wires the Workout pane) |

### 7.2 R9 builders (parallel, after I0 is pushed)

| Builder | Branch | Rows | Owns (files) | Tests |
|---|---|---|---|---|
| **A** meals, the plate, the paid check | `r9-a` | 241, 245 | `console-coach-dish.js`, `console-coach-plate.js` (new); `src/jarvis/meals/service.py`, `dishes.py`, `plate.py`, `ask.py` (new); `src/jarvis/meals/data/starter_dishes.json`, `plate_table.json` (new) | `tests/test_r9_a_meals.py`, `tests/test_r9_a_ask.py` (no photo kept anywhere; the ₹ card first; the limit asked first), `tests/fixtures/r9/dishes.mjs`, `evals/r9/meals.py` |
| **B** labels, the pantry, running low | `r9-b` | 242, 175, 176 | `console-coach-label.js`, `console-coach-fridge.js` (new); `src/jarvis/helpers/kitchen/stock.py` (new), `receipts.py` (item lines only), `brief.py` (the line); `src/jarvis/meals/products.py` (new); `src/jarvis/helpers/nudges/expiry.py` (new) | `tests/test_r9_b_label.py`, `tests/test_r9_b_stock.py` (an R11 document reads unchanged), `tests/test_r9_b_receipts.py`, `tests/fixtures/r9/labels.mjs`, `evals/r9/labels.py`, `evals/r9/pantry.py` |
| **C** `measure` and the measure coaches | `r9-c` | 250, 252, 256, 258, 255 | `console-vision-r9.js`; `console-coach-fill.js`, `console-coach-ripe.js`, `console-coach-trim.js`, `console-coach-browning.js`, `console-coach-gasket.js` (new) | `tests/test_r9_c_measure.py` (Node, synthetic images), `tests/test_r9_c_coaches.py`, `tests/fixtures/r9/images.mjs`, `evals/r9/measures.py` |
| **D** basket and jar | `r9-d` | 251, 253 | `console-coach-basket.js`, `console-coach-jar.js` (new); `src/jarvis/meals/groups.py` (new: item to food group) | `tests/test_r9_d_coaches.py`, `evals/r9/basket_jar.py` |
| **E** the Kitchen pane and Helpers → Kitchen (after the mockups) | `r9-e` | all (screens), 400 | `console-coach-kitchen.js`, `console-coach-kitchen-meal.js`, `console-coach-kitchen-measure.js`, `console-kitchen.css` (new); `console-helpers-kitchen.js` (the new sections only); by contract lines, `console-camera.css`'s tab rule (4 + 3) and `console-coach-workout.js`'s `speak()` through S16 | `tests/browser/test_r9_kitchen_pane.py` (390 × 844 and 1920 × 1080, Night and Day; nothing kept before Confirm; the ₹ card with the computed price before the paid check; the tabs 4 + 3), `tests/test_r9_e_pane.py` (with row 400's red-first test: Voice off still says "Come down now.") |

A, B, C and D start as soon as I0 is pushed. E starts once the mockups are pushed and follows them unless the owner objects.

### 7.3 The join, Book, ADD, review and pull request

1. **I1 join** (`r9-i1`): merges A–E, completes `src/jarvis/api/r9_wiring.py`, runs the touched tests once; `docs/plans/r9-integration/I1-NOTES.md`.
2. **Book writers** (`r9-book`): guide cards C96–C99 in `docs/architecture/JARVIS-Architecture.md`; the `meals` package in the Book's module and layer lists; `scripts/arch_coverage.json`; every page and narration `pages --list` names, until `pages --check` and `pages --narration-check` pass.
3. **ADD update** (kept privately, never committed): the chapters in section 5; chapter 10 regenerated from the new workbook with `JARVIS_ADD_DIR` set; the new pair saved on the owner's Drive.
4. **One combined security and code review** (`r9-review`, fresh context): fixes its findings and runs the one final check pass (the whole unit suite with coverage, ruff, mypy, the mock evals, the docs checks, the R9 browser files, screenshots); `docs/plans/r9-integration/REVIEW.md`.
5. **PR** `v9.0.0 · R9 Kitchen & nutrition vision · Mark XXVII` (labels `release`, `Mark XXVII`). GitHub runs Python 3.11, 3.12 and the browser groups. The owner merges; the Workshop follows main's CI to the deploy.

### 7.4 R9.1 builders (after D1)

| Builder | Rows | Owns |
|---|---|---|
| **F** the kitchen spot | — | the kitchen spot in camera setup and the home rules in `src/jarvis/coach/home/` (D1 option b: the fixed camera on the home laptop, after the no-cloud check) |
| **G** packing and prep | 243, 244, 259 | `tiffin`, `prep`, `latch` |
| **H** heat and batter | 249, 257, then 246 last | `boil-over` (always spoken), `batter`, `cook-steps` |

---

## 8. Evals

- **CI uses synthetic data and public data only.** `tests/fixtures/r9/images.mjs` draws RGBA arrays (plates, liquids in containers, fruit colours with spots, green leaves on a board, browning colours), with noise, blur, tilt and warm or cool light; `dishes.mjs` makes fingerprint clusters for 30 dishes with look-alikes; `labels.mjs` writes FSSAI-style tables with OCR mistakes. Any public dataset must be CC BY 4.0 or more permissive, with its licence in the suite's docstring; none is needed for the thresholds.
- **Per-row thresholds** are the acceptance tests in section 2. Each suite (`evals/r9/*.py`, run by `evals/run_all_mock.py`) has broken-on-purpose controls that must fail, as `evals/r8_1/care.py` does: suggestions that ignore his corrections; a label reader that swaps per 100 g and per serve; a pantry that adds before the tick; a cooked recipe that takes nothing down; a level reader that guesses on a blurred photo; a jar helper that names a low-score guess; a tally with a pixel in it; a meal kept before Confirm.
- **Cross-cutting suites:** no picture leaves (R7's suite on every new module); the paid check's photo kept nowhere; tallies outside their models dropped; meals opening only under `coach`; the not-medical scan; the 1920 px bar unchanged; the visual gate `tests/browser/test_ui_audit.py` on the new pane.
- **His own checks stay on his phone** (section 10): 10 meals, 5 packets and one fridge photo, compared by him; nothing of his is uploaded or committed.

---

## 9. Screens needing mockups and the approval stop

Mockups are made in parallel on branch `r9-mockups` (`docs/plans/r9-mockups/`, the owner's ui-ux-pro-max rule, the console's look unchanged, Night and Day, phone 390 × 844 first and laptop 1920 × 1080):

1. **The Kitchen pane:** the picker and a photo coach's "Is this right?" card (Confirm, Correct, Retake), with the ₹ card of the paid check. Camera → Kitchen.
2. **Meals and the plate:** today's meals with rough nutrition, and the plate's food-group split beside "My Plate for the Day" with its source. Camera → Kitchen and Helpers → Kitchen.
3. **The pantry from a fridge photo:** the proposed list to tick, then "Running low" and "Use soon". Camera → Kitchen and Helpers → Kitchen.
4. **The measure coaches:** fill-level calibration, ripeness, trim yield and browning. Camera → Kitchen → Measures.

Privacy rows use the existing pattern (no mockup).

**Approval stop:** the four mockups and this plan went to the owner with D1, D2 and D4. **Answered 1 Dec 2026 (about 14:00 IST):** D1 option (b), D2 all four approved, D4 build it, and G58 yes (row 400). I0 and builders A–D started at once; E builds the screens from the approved mockups.

---

## 10. Owner steps after deploy (plain, numbered)

**After R9 is merged and deployed:**
1. **On the phone:** open JARVIS (the app or Chrome) → **Camera** → **Kitchen**. When the phone asks to use the camera, tap **Allow**.
2. **Log one meal (2 minutes):** tap **Meal**, photograph your plate from above, then name each dish (pick it from the list or type it) and tap **Confirm**. Do this for your next 10 meals: from the third photo of a dish, JARVIS starts suggesting it. Tell Claude how often the first suggestion was right.
3. **Scan one packet (1 minute):** tap **Label**, hold the nutrition table flat and steady, compare the numbers with the packet, then **Confirm** or **Correct**. Try 5 packets.
4. **One fridge photo (2 minutes):** tap **Pantry**, photograph an open shelf, tick what is right, tap **Add to my pantry**. Add a best-before date to one item.
5. **One water bottle (2 minutes, optional):** tap **Measures** → **Fill level** → **Set up a container**: photograph it empty, then full, and type its size in ml.
6. **The expiry nudge (optional):** Helpers → Nudges → switch on **Use soon**.
7. **The paid dish check (only if D4 stands, optional):** on a meal JARVIS can't name, tap **Ask Claude about this dish**, read the ₹ price, and tap **Ask** only if you want to.

**After R9.1 (the kitchen camera you are buying, on the home laptop):** the steps come with R9.1's go-live card.

---

## 11. Risks, cost and known limits

1. **Indian mixed dishes are hard to tell apart from a photo.** A general-purpose fingerprint (MobileNetV2, trained on everyday objects) separates a dosa from a biryani better than two curries; learning from his own meals helps, his correction always wins, and the paid check is there for the puzzles. The live check is his 10 meals (step 2).
2. **The object model knows few foods** (COCO's banana, apple, orange, broccoli, carrot and containers). The pantry and basket lean on words and barcodes, and every proposal waits for his tick.
3. **Kitchen light changes colours.** Ripeness, browning and the plate split ask for a white reference tap (a plate or paper in the photo); without one the card says "about".
4. **Labels on curved or shiny packs read badly.** The reader asks for a flat, steady photo, marks unsure fields, and nothing is kept before Confirm. Only English text is read (the vendored Tesseract model), which is what FSSAI's nutrition table uses.
5. **The dish library could outgrow one Firestore document.** It is paged (25 dishes a page) and each dish keeps only its newest 12 fingerprints.
6. **The receipts' item lines are unverified** (no real grocery mail in the build). They are only ever proposals.
7. **The paid check sends a photo.** Only on his tap, after the ₹ card, to a brain that never trains on it, never stored; inside his ₹3,000 limit; with No-AI mode on it is not offered.
8. **The Kitchen pane could grow past 800 lines.** It is split into three files from the start.
9. **Nutrition is "about".** US reference values and starter recipes differ from home cooking; every card says so. IFCT values only with NIN's permission.
10. **R9.1 waits for a camera.** Nothing in R9 depends on it.

**Cost:** ₹0 a month. All looking is on the phone; the coaches use fixed rules; the jar uses the browser's own voice; the `meals` tool runs only when he asks the brain (an ordinary turn inside his ₹3,000 limit); Firestore stays inside the free tier; no new account, key or secret. The optional paid dish check costs about ₹0.03 a tap on the fast brain (Claude Haiku 5.5: about 1,700 tokens in and 150 out at the price table's $0.10 and $0.50 per million, ₹95.24 to the dollar), up to about ₹1 on a larger brain, shown before each tap. Built on the Claude subscription.

---

## 12. What checking the code found

1. **`run()` tells no use case** (R8, ADR-47), and `live()` needs a live camera, so photo coaches need the `still()` driver (4.2).
2. **R11's pantry is a list of names only** (`Kitchen.pantry: tuple[Name, ...]`): row 176 needs the `stock` field with defaults (S6).
3. **R11's receipt reader keeps only the merchant, the day and the amount**: item lines are new work, under the same masking and authenticity rules (4.5).
4. **A picture path to the brain already exists** (`jarvis.picture.eyes`, R11.1 D10: admitted, metered, a seeing and non-training brain only): the paid check reuses it instead of a new one.
5. **The registry's `Spot` is `desk`, `workout` or `table`**, and its `Release` R8 or R8.1: S4 widens both.
6. **`embed` and `colour` are photo-only tasks today used by the wardrobe panels**: the Kitchen pane joins the pixel panes (S11) to run them.
7. **The version on `main` is 8.1.1**; I0 sets 9.0.0 after listing every pinned test. The next free ADR is 65 and the next component C96.
8. **The workbook's R9 dates are stale** (27–30 Nov) and its "Vision use cases" sheet still lists rows 247 and 248 under R9; both are fixed in the release's workbook version.

---

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.0.3 | 2 Dec 2026, 03:40 IST | R9 | Section 2.2 points to R9.1's own plan, `docs/plans/r9-1-kitchen-camera.md` (v9.1.1), which wins where the two differ | 🛠 Mark XXVIII |
| v9.0.2 | 1 Dec 2026, 16:10 IST | R9 | The owner's answers at the approval stop (1 Dec, about 14:00 IST): D1 option (b), a fixed kitchen camera on the home laptop, R9.1 its own pull request after R9; D2 all four mockups approved (E's notes: the computed price on the paid button, "Indian regional cuisines", the tabs 4 + 3); D4 build it (ADR-66 accepted); G58 yes: row 400 in R9's rows and E's scope, seam S16 (one shared speak helper; safety lines spoken even with Voice off); status Approved | 🛠 Mark XXVII |
| v9.0.1 | 1 Dec 2026, 13:15 IST | R9 | First edition: R9's 12 phone rows and R9.1's 6 kitchen-camera rows with acceptance tests from their exit checks; decisions D1–D13 (D1, D2 and D4 need the owner's answer); the `still()` driver and the `measure` task, the kitchen spot in the registry, the meal log and dish learning, the paid dish check on R11.1's picture path, labels, pantry stock and running low, the measure coaches, basket and jar, the Kitchen pane; ADR-65 to ADR-69; privacy and safety; I0 seams S1–S15, builders A–E (and F–H for R9.1); evals; four mockups and the approval stop; owner steps; ₹0 cost and the paid check's ₹ per tap; risks; what checking the code found | 🛠 Mark XXVII |
