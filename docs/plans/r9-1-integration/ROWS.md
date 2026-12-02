Version v9.1.1 · 2 Dec 2026, 04:15 IST · Release R9.1 · Status: Current · Owner: 🛠 Mark XXVIII

# R9.1 — the rows' exit checks, from the workbook

The plan (`docs/plans/r9-1-kitchen-camera.md` v9.1.1, section 2) writes each row's acceptance test; this page copies the workbook's own words for the same six rows, **verbatim**, so the builders and the review see both. Source: the owner's requirements workbook `JARVIS_Requirements_Complete_v13.1.14.xlsx` (kept outside the repository; read 2 Dec 2026), sheet **Requirements** (columns Feature, Status, Release, "Your one check", Remarks) and sheet **Vision use cases** (columns "Success check (your sheet's KPIs)" and "Privacy safeguards (your sheet)"). **Where the workbook is stricter than the plan, the workbook wins** (the last section).

## R9.1 `v9.1.0` (6 rows: the kitchen camera, read on the home laptop)

| Row | Feature (workbook) | Status | Release | Your one check (verbatim) | Success check, the Vision use cases sheet (verbatim) | Sheet id | Use case |
|---|---|---|---|---|---|---|---|
| 243 | Tiffin / lunchbox packing check (from meal-kit packout) | Next up | R9.1 | Exit check: Missing-item recall; false rejection rate | Missing-item recall; false rejection rate | DN-29 | `tiffin` |
| 244 | Visual Ingredient Preparation Checklist | Next up | R9.1 | Exit check: Visible ingredient recall; checklist correction rate; completion time | Visible ingredient recall; checklist correction rate; completion time | DN-16 | `prep` |
| 246 | Visual cooking-step guidance (research-grade; built last) | Next up | R9.1 | Exit check: Step event F1; prompt timing; safety misclassification rate | Step event F1; prompt timing; safety misclassification rate | DN-13 | `cook-steps` |
| 249 | Boil-over early warning (an extra warning only — never a fire or gas detector) | Next up | R9.1 | Exit check: Pre-overflow warning recall; false alerts/meal | Pre-overflow warning recall; false alerts/meal | DN-27 | `boil-over` |
| 257 | Dosa / idli batter fermentation check (from fermentation starter) | Next up | R9.1 | Exit check: Bubble-event precision; trend repeatability | Bubble-event precision; trend repeatability | DN-84 | `batter` |
| 259 | Tiffin lid-latch check (from food-container lid latch) | Next up | R9.1 | Exit check: Unlatched-clip recall; human verification rate | Unlatched-clip recall; human verification rate | DN-118 | `latch` |

## The workbook's remarks that bind the build (verbatim)

| Row | Remarks (workbook, sheet Requirements) |
|---|---|
| 243 | Your sheet DN-29 · Must · Wave 1 - MVP · Low difficulty. Runs on: Kitchen camera, through the home laptop. Built by default. On the device only; only results are kept. Your answer at R9's approval stop (1 Dec 2026): a fixed kitchen camera you buy (about ₹2,000, your purchase), through the home laptop, that passes the no-cloud check. Built in R9.1 (v9.1.0) after R9; proven live once the camera is installed. |
| 244 | Your sheet DN-16 · Must · Wave 2 - Pilot · Medium difficulty. Runs on: Kitchen camera, through the home laptop. Built by default. On the device only; only results are kept. Your answer at R9's approval stop (1 Dec 2026): a fixed kitchen camera you buy (about ₹2,000, your purchase), through the home laptop, that passes the no-cloud check. Built in R9.1 (v9.1.0) after R9; proven live once the camera is installed. |
| 246 | Your sheet DN-13 · Must · Wave 3 - Validation · High difficulty. Runs on: Kitchen camera, through the home laptop. Built by default. On the device only; only results are kept. If it isn't reliable, cooking stays voice-guided ("next"). Your answer at R9's approval stop (1 Dec 2026): a fixed kitchen camera you buy (about ₹2,000, your purchase), through the home laptop, that passes the no-cloud check. Built in R9.1 (v9.1.0) after R9; proven live once the camera is installed. |
| 249 | Your sheet DN-27 · Should · Wave 2 - Pilot · Medium difficulty. Runs on: Kitchen camera, through the home laptop. Built by default. On the device only; only results are kept. Your answer at R9's approval stop (1 Dec 2026): a fixed kitchen camera you buy (about ₹2,000, your purchase), through the home laptop, that passes the no-cloud check. Built in R9.1 (v9.1.0) after R9; proven live once the camera is installed. The boil-over warning is always spoken, even with Voice off (your answer of 1 Dec, row 400). |
| 257 | Your sheet DN-84 · Should · Wave 2 - Pilot · Medium difficulty. Runs on: Kitchen camera, through the home laptop. Built by default. On the device only; only results are kept. Your answer at R9's approval stop (1 Dec 2026): a fixed kitchen camera you buy (about ₹2,000, your purchase), through the home laptop, that passes the no-cloud check. Built in R9.1 (v9.1.0) after R9; proven live once the camera is installed. |
| 259 | Your sheet DN-118 · Should · Wave 2 - Pilot · Medium difficulty. Runs on: Kitchen camera, through the home laptop. Built by default. On the device only; only results are kept. Your answer at R9's approval stop (1 Dec 2026): a fixed kitchen camera you buy (about ₹2,000, your purchase), through the home laptop, that passes the no-cloud check. Built in R9.1 (v9.1.0) after R9; proven live once the camera is installed. |

The sheet's privacy safeguards for the rows (verbatim, sheet Vision use cases): row 243 "Crop to food/worktop; avoid recording diners and staff where possible; minimize image retention; protect business recipes."; row 244 "Keep home kitchen images local; users confirm missing items; avoid nutrition claims."; row 246 "Local-only kitchen feed preferred; no home surveillance; explicit pause control."; row 249 "Crop to food/worktop; avoid recording diners and staff where possible; minimize image retention; protect business recipes."; row 257 "Focus product-only views where possible; minimize staff/customer imagery; retain QC measures rather than video; avoid unsupported food-safety claims."; row 259 "Use region-of-interest image processing, minimize identifiable customer footage, document retention, and permit human quality-control verification."

Row 400 (R9, Done) is the shared helper these rows speak through; its Feature in v13.1.14 now reads (verbatim): "Safety lines are always spoken, even with Voice off (the handstand's "Come down now" now; R9.1's boil-over warning later); counts and tips still follow Voice off". I0 put the boil-over line and the lost-pot line in its one list (seam S12).

## Where the workbook asks more than the plan (the workbook wins)

The six "Your one check" lines ask nothing the plan's section 2 does not already measure (each KPI there has a threshold). What the safeguards add, and where the build holds it:

| Row | What the workbook adds | Where it is held |
|---|---|---|
| 243, 249 | "Crop to food/worktop" | Region-only looking (plan 6.2): the rules read only his marked regions; the runtime drops any object outside the asked regions in the same step (`jarvis.coach.home.report.inside`; `tests/test_r91_runtime.py::test_each_result_carries_its_session_and_the_laptops_setup_and_is_his`) |
| 244 | "users confirm missing items; avoid nutrition claims" | His ticks win (G); the not-medical and kitchen scan with the cooking verdicts (S14, `tests/test_r8_not_medical.py`) |
| 246 | "explicit pause control" | Stop on every running session (`DELETE /v1/kitchen/camera/sessions/{use}`), "Jarvis, cameras off" (within one frame: `tests/test_r91_runtime.py::test_cameras_off_ends_every_kitchen_session_within_one_frame`); E draws the Stop |
| 257 | "retain QC measures rather than video; avoid unsupported food-safety claims" | Tallies keep numbers only (S1); `kitchen_words.VERDICTS` (never "safe", "spoiled", "fermented enough": S14) |
| 259 | "permit human quality-control verification" | "Please look at clip 3." and his answer (`POST /v1/kitchen/camera/answer`, H's `Sessions.answer`); the asked rate is the tally's `asked` / `unsure` (S1) |

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v9.1.1 | 2 Dec 2026, 04:15 IST | R9.1 | First edition: the six rows' Feature, Status, Release, "Your one check" and remarks (sheet Requirements) and the Vision use cases sheet's success checks and privacy safeguards, copied verbatim from the workbook v13.1.14; row 400's words; where the safeguards ask more and where the build holds them | 🛠 Mark XXVIII |
