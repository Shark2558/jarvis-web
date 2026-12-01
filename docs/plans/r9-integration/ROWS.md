Version v9.0.3 · 1 Dec 2026, 18:45 IST · Release R9 · Status: Current · Owner: 🛠 Mark XXVII

# R9 and R9.1 — the rows' success checks, from the workbook

The plan (`docs/plans/r9-kitchen.md` v9.0.1, section 2) writes each row's acceptance test; this page copies the workbook's own words for the same 18 rows, **verbatim**, so the builders and the review see both. Source: the owner's requirements workbook `JARVIS_Requirements_Complete_v13.1.12.xlsx` (kept outside the repository; read 1 Dec 2026), sheet **Requirements** (columns Feature, Release, "Your one check", Remarks) and sheet **Vision use cases** (column "Success check (your sheet's KPIs)"). **Where the workbook is stricter than the plan, the workbook wins** (section "Where the workbook asks more"). The workbook's Release column says R9 for all 18 rows; the plan splits them into R9 (the phone in his hand) and R9.1 (the kitchen camera, D1).

## R9 `v9.0.0` (13 rows: 12 with the phone in his hand, and row 400)

| Row | Feature (workbook) | Workbook release | Runs on (workbook) | Your one check (verbatim) | Success check, the Vision use cases sheet (verbatim) | Sheet id | Use case |
|---|---|---|---|---|---|---|---|
| 175 | Kitchen inventory from photos, the camera and grocery receipts | R9 | Kitchen camera, through the home laptop (the sheet); the plan: his phone now, the camera half in R9.1 | A fridge photo lists the items. | Item precision/recall; stock-count error; manual correction rate | DN-05 | `fridge` |
| 176 | Running-low and expiry warnings | R9 | — (the pantry's rule) | Cook a dish; its items go down. | — (not a vision use case row) | — | — (`R9_RULE_ROWS`) |
| 241 | AI Food Recognition & Meal Logging | R9 | Your phone, photo | Exit check: Dish recognition top-1/top-5; edit rate; logging time | Dish recognition top-1/top-5; edit rate; logging time | DN-01 | `dish` |
| 242 | Packaged Food Nutrition-Label Scanner | R9 | Your phone, photo | Exit check: OCR field accuracy; unit extraction accuracy; correction time | OCR field accuracy; unit extraction accuracy; correction time | DN-07 | `label` |
| 245 | Balanced-Plate Composition Coach | R9 | Your phone, photo | Exit check: Food-group recall; editable area-share error; user comprehension | Food-group recall; editable area-share error; user comprehension | DN-10 | `plate` |
| 250 | Known-Container Beverage Fill-Level Tracker | R9 | Your phone, photo | Exit check: Fill-level volume MAE; unreadable-image rate; user correction | Fill-level volume MAE; unreadable-image rate; user correction | DN-23 | `fill` |
| 251 | Grocery Basket Food-Group Mix Visual Summary | R9 | Your phone, photo | Exit check: Food-group category accuracy; user correction rate | Food-group category accuracy; user correction rate | DN-30 | `basket` |
| 252 | Ripeness & visible defects — Indian fruit and vegetables | R9 | Your phone, photo | Exit check: Ripeness stage F1; visible defect recall; waste reduction | Ripeness stage F1; visible defect recall; waste reduction | DN-09 | `ripeness` |
| 253 | Spoken "what's in this jar?" kitchen helper | R9 | Your phone, live camera | Exit check: Object location success; wrong-object rate; accessibility usability | Object location success; wrong-object rate; accessibility usability | DN-24 | `jar` |
| 255 | Refrigerator Door-Gasket Visual Deterioration Check | R9 | Your phone, photo | Exit check: Visible tear recall; technician agreement | Visible tear recall; technician agreement | DN-55 | `gasket` |
| 256 | Leafy Vegetable Trimming Yield Estimator | R9 | Your phone, photo | Exit check: Visible trim-area error; weight correlation | Visible trim-area error; weight correlation | DN-87 | `trim` |
| 258 | Cut-fruit browning score (from cut avocado) | R9 | Your phone, photo | Exit check: Color-change error; analyst agreement | Color-change error; analyst agreement | DN-89 | `browning` |

### Row 400 (added at the approval stop, 1 Dec 2026, in R9)

The owner answered **yes** to G58 at R9's approval stop (1 Dec 2026, about 14:00 IST), and the Workshop adds it to the workbook as row 400, in R9. The words below are the answer as relayed to I0, **not** the workbook's own text: copy its Feature and "Your one check" here, verbatim, when the workbook version that holds row 400 is read (I1 or the review).

| Row | Feature (the owner's answer, as relayed) | Release | Runs on | The check this build holds | Seam |
|---|---|---|---|---|---|
| 400 | Safety lines are always spoken, even with Voice off: R8.1's handstand "Come down now." now, R9.1's boil-over warning later | R9 | the panes' browser voice (phone or laptop) | With Voice off, the Workout pane says "Come down now." (and its two siblings) and nothing else; with Voice on, every line as before; only lines in the one safety list are spoken over Voice off (E's red-first test, `tests/test_r9_console_seams.py`) | S16, `console-voice-safety.js` |

**The workbook's own words (v13.1.13, sheet Requirements, row 400; copied verbatim by the review):**

| Row | Feature (workbook) | Workbook release | Your one check (verbatim) | Where it is proved |
|---|---|---|---|---|
| 400 | Safety lines are always spoken, even with Voice off (the handstand's "Come down now" now; R9.1's boil-over warning later); counts and tips still follow Voice off | R9 | Switch Voice off, start a handstand with a wall, drift: JARVIS still says "Come down now" aloud. | E's red-first browser test (`tests/browser/test_r9_kitchen_pane.py::test_row_400_voice_off_still_says_come_down_now_and_never_a_count_or_a_tip`) and `tests/test_r9_console_seams.py::test_only_the_listed_safety_lines_are_spoken_with_voice_off`; the owner's own handstand is the live check |

## R9.1 `v9.1.0` (6 rows: the kitchen camera, read on the home laptop; its own pull request after R9)

The owner's D1 (1 Dec 2026): option (b), a fixed RTSP/ONVIF camera over the counter that he buys, read on the home laptop after R8's no-cloud check.

| Row | Feature (workbook) | Workbook release | Runs on (workbook) | Your one check (verbatim) | Success check, the Vision use cases sheet (verbatim) | Sheet id | Use case |
|---|---|---|---|---|---|---|---|
| 243 | Tiffin / lunchbox packing check (from meal-kit packout) | R9 | Kitchen camera, through the home laptop | Exit check: Missing-item recall; false rejection rate | Missing-item recall; false rejection rate | DN-29 | `tiffin` |
| 244 | Visual Ingredient Preparation Checklist | R9 | Kitchen camera, through the home laptop | Exit check: Visible ingredient recall; checklist correction rate; completion time | Visible ingredient recall; checklist correction rate; completion time | DN-16 | `prep` |
| 246 | Visual cooking-step guidance (research-grade; built last) | R9 | Kitchen camera, through the home laptop | Exit check: Step event F1; prompt timing; safety misclassification rate | Step event F1; prompt timing; safety misclassification rate | DN-13 | `cook-steps` |
| 249 | Boil-over early warning (an extra warning only — never a fire or gas detector) | R9 | Kitchen camera, through the home laptop | Exit check: Pre-overflow warning recall; false alerts/meal | Pre-overflow warning recall; false alerts/meal | DN-27 | `boil-over` |
| 257 | Dosa / idli batter fermentation check (from fermentation starter) | R9 | Kitchen camera, through the home laptop | Exit check: Bubble-event precision; trend repeatability | Bubble-event precision; trend repeatability | DN-84 | `batter` |
| 259 | Tiffin lid-latch check (from food-container lid latch) | R9 | Kitchen camera, through the home laptop | Exit check: Unlatched-clip recall; human verification rate | Unlatched-clip recall; human verification rate | DN-118 | `latch` |

## The workbook's remarks that bind the build (verbatim)

| Row | Remarks (workbook) |
|---|---|
| 175 | Receipts read from email like parcels. Needs the kitchen camera (R9). Merged with your sheet's DN-05 (Must). |
| 176 | Inventory updates when you cook. Needs the kitchen camera (R9). |
| 241 | Your sheet DN-01 · Must · Wave 2 - Pilot · Medium difficulty. Runs on: Your phone, photo. Built by default. On the device only; only results are kept. Indian mixed dishes are hard from a photo: you correct the guess, or use the optional paid check (a normal AI reply, shown in ₹ first). |
| 246 | Your sheet DN-13 · Must · Wave 3 - Validation · High difficulty. Runs on: Kitchen camera, through the home laptop. Built by default. On the device only; only results are kept. If it isn't reliable, cooking stays voice-guided ("next"). |
| 256 | Your Yes of 14 Nov. Your sheet DN-87 · Should · Wave 2 - Pilot · Medium difficulty. Runs on: Your phone, photo. Waits for your Yes (only if you want it). On the device only; only results are kept. |

Every other R9 row's remark reads "Your sheet DN-xx · Must/Should · Wave … · … difficulty. Runs on: … Built by default. On the device only; only results are kept." The sheet's privacy safeguards for the rows (verbatim, Vision use cases sheet) include: row 241 "Editable entries; user deletion; avoid moralizing food or offering unvalidated diet advice."; row 242 "On-device OCR; user verification before decisions; no inferred sensitive profiles by default."; row 245 "Non-judgmental optional advice; do not label users or diagnose nutritional deficiencies."; row 250 "User-initiated captures; no monitoring of drinking behavior; avoid medical hydration recommendations."; row 252 "No personal data needed; label output 'visual condition only'; do not guarantee food safety."; row 253 "Explicit user control; no dangerous hot-surface guidance; protect home imagery and voice logs."

## Where the workbook asks more than the plan (the workbook wins)

| Row | The plan's test (section 2) | What the workbook adds | What the builder does |
|---|---|---|---|
| 175 | Every findable item proposed, nothing it can't; nothing added before his tick | **Item precision and recall; stock-count error; manual correction rate** (DN-05) | B reports precision and recall on the fixtures, the correction rate in `FridgeTally` (`proposed`, `ticked`), and a stock-count error once stock exists (B's eval, `evals/r9/pantry.py`) |
| 241 | Top-1 ≥ 70 %, top-5 ≥ 90 %; corrections learned; ≤ 3 taps | **Edit rate** and **logging time** as measured numbers | A's tally keeps `corrected`, `taps` and the session's start and end; the eval reports the edit rate and the logging time |
| 245 | Food-group recall 100 % on starter dishes; split within 10 points; plain words | **User comprehension** | A's card passes the not-medical scan and names its source; the owner's own check (section 10) is the comprehension check: the review records it as owner-verified |
| 250 | Volume within 10 % of the container's size | **Fill-level volume MAE** (a mean absolute error, reported) and **unreadable-image rate** | C's eval reports the MAE in ml and the share of refused photos (`FillTally.refused`) |
| 252 | Stage F1 ≥ 0.9; spot share within 5 points; "eat soon" from the stage | **Waste reduction** | Not measurable in CI: the card's "eat soon" is the mechanism; the review records waste reduction as owner-verified (his own use) |
| 253 | Main words spoken within 2 s; "I can't read it" below a score; works with the screen read aloud | **Object location success; accessibility usability** | D's eval reports location success on fixture results; usability is the owner's check with the browser voice and the big Stop |
| 255 | A guided paper test; no automatic tear detection is claimed | **Visible tear recall; technician agreement** | **A conflict for the review:** no permissive model detects tears, so recall cannot be measured; the plan's guided test plus the optional paid look (D4) stands, and the review records it (as R8 recorded rows 184 and 217) |
| 256 | Kept share within 5 points; both yields shown | **Weight correlation** | C keeps his typed weights beside the camera's figure (`TrimTally.before_g`, `after_g`) so the correlation can be computed over his sessions |
| 258 | ΔE within ±2; the same pair gives the same score | **Analyst agreement** | C's eval: the same pair always gives the same score (repeatability stands in for an analyst) |
| 176 | The plan's five-part test | — (the one check: "Cook a dish; its items go down.") | B's test is the one check, word for word |

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.0.3 | 1 Dec 2026, 18:45 IST | R9 | The review: row 400's Feature and "Your one check" copied verbatim from the workbook v13.1.13 (it holds the row), with where the check is proved | 🛠 Mark XXVII |
| v9.0.2 | 1 Dec 2026, 16:10 IST | R9 | Row 400 (G58, the owner's yes at the approval stop) in R9, with the check this build holds and a note that its workbook words are still to be copied; R9.1's rows run on the home laptop (D1 option b) | 🛠 Mark XXVII |
| v9.0.1 | 1 Dec 2026, 15:10 IST | R9 | First edition: the 18 rows' features, "Your one check" and the Vision use cases sheet's success checks copied verbatim from the workbook v13.1.12; the binding remarks; where the workbook asks more than the plan, and what each builder does about it (row 255's conflict left for the review) | 🛠 Mark XXVII |
