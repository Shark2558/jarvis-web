Version v10.0.1 · 3 Dec 2026, 02:30 IST · Release R10 · Status: Current · Owner: 🛠 Mark XXVIII

# R10 — the rows' exit checks, from the workbook

The plan (`docs/plans/r10-care.md` v10.0.1, section 2) writes each row's acceptance test; this page copies the workbook's own words for the same six rows, **verbatim**, so the builders and the review see both. Source: the owner's requirements workbook `JARVIS_Requirements_Complete_v13.1.16.xlsx` (kept outside the repository; read 3 Dec 2026), sheet **Requirements** (columns Feature, Status, Release, "Your one check", Remarks) and sheet **Vision use cases** (columns "Success check (your sheet's KPIs)" and "Privacy safeguards (your sheet)"). **Where the workbook is stricter than the plan, the workbook wins** (the last section).

## R10 `v10.0.0` (6 rows: care, on the phone in his hand)

| Row | Feature (workbook) | Status | Release | Your one check (verbatim) | Success check, the Vision use cases sheet (verbatim) | Sheet id | Use case |
|---|---|---|---|---|---|---|---|
| 260 | Digital Thermometer Screen OCR Care Logger | Pending | R10 | Exit check: Numeric transcription error; manual correction rate | Numeric transcription error; manual correction rate | HC-94 | `thermo` |
| 261 | Home Fall-Hazard Photo Survey | Pending | R10 | Exit check: Visible-hazard recall; reviewer agreement; correction rate | Visible-hazard recall; reviewer agreement; correction rate | HC-20 | `fall-survey` |
| 264 | Home Sleep-Study Camera Setup Quality Auditor | Pending | R10 | Exit check: Usable coverage recall; retake reduction | Usable coverage recall; retake reduction | HC-117 | `sleep-setup` |
| 265 | Peristomal Skin Appearance Tracking | Pending | R10 | Exit check: Boundary agreement; reviewer concordance | Boundary agreement; reviewer concordance | HC-45 | `skin` |
| 273 | Head-of-Bed Inclination Setup Photo Checker | Pending | R10 | Exit check: Backrest angle MAE; setup-check completion rate | Backrest angle MAE; setup-check completion rate | HC-110 | `bed-incline` |
| 278 | Home Nebulizer Assembly & Mask Position Review | Pending | R10 | Exit check: Component-detection recall; checklist accuracy | Component-detection recall; checklist accuracy | HC-80 | `nebuliser` |

## The workbook's remarks that bind the build (verbatim)

| Row | Remarks (workbook, sheet Requirements) |
|---|---|
| 260 | Your sheet HC-94 · Must · Wave 1 - MVP · Low difficulty. Runs on: Your phone, photo. Built by default. On the device only; only results are kept. Each person's consent; not medical advice. |
| 261 | Your sheet HC-20 · Must · Wave 1 - MVP · Medium difficulty. Runs on: Your phone, photo. Built by default. On the device only; only results are kept. Each person's consent; not medical advice. |
| 264 | Your Yes of 14 Nov. Your sheet HC-117 · Should · Wave 1 - MVP · Low difficulty. Runs on: Your phone, photo. Waits for your Yes (only if someone at home uses it). On the device only; only results are kept. Each person's consent; not medical advice. |
| 265 | Your Yes of 14 Nov. Your sheet HC-45 · Should · Wave 3 - Validation · High difficulty. Runs on: Your phone, photo. Waits for your Yes (only if someone at home uses it). On the device only; only results are kept. Each person's consent; not medical advice. |
| 273 | Your Yes of 14 Nov. Your sheet HC-110 · Should · Wave 2 - Pilot · Medium difficulty. Runs on: Your phone, photo. Waits for your Yes (only if someone at home uses it). On the device only; only results are kept. Each person's consent; not medical advice. |
| 278 | Your Yes of 14 Nov. Your sheet HC-80 · Should · Wave 2 - Pilot · Medium difficulty. Runs on: Your phone, live camera. Waits for your Yes (only if someone at home uses it). On the device only; only results are kept. Each person's consent; not medical advice. |

## The sheet's privacy safeguards (verbatim, sheet Vision use cases)

| Row | Privacy safeguards (your sheet) |
|---|---|
| 260 | Explicit patient/caregiver authorization; minimum retention; restricted clinical access; human confirmation for care decisions. |
| 261 | Explicit room-photo uploads; faces and personal items masked; clear 'not a safety inspection' wording. |
| 264 | Obtain informed patient or caregiver authorization; minimize clinical images, encrypt records, and require clinician verification of consequential findings. |
| 265 | Explicit patient/caregiver authorization; process locally; restrict clinical access; human verification; retention and audit policy. Clinical body photographs require heightened access restrictions. |
| 273 | Obtain informed patient or caregiver authorization; minimize clinical images, encrypt records, and require clinician verification of consequential findings. |
| 278 | Explicit patient/caregiver authorization; minimum retention; restricted clinical access; human confirmation for care decisions. |

The release plan's exit check for R10 (as the plan's section 2 quotes it; the release plan is the owner's project document, not this workbook): thermometer readings read correctly 20 out of 20; the fall-hazard survey finds the hazards in 10 test photos; no item ever states a diagnosis or a dose (an automated test). The workbook's sheet **Release Plan** names R10 "Care & health assist" (Free; P5, P3) with 8 rows, its status "Builds 4–6; medicine-station rows wait for that camera": rows 279 and 280 stay Pending (the plan's Q2).

## Where the workbook asks more than the plan (the workbook wins)

The six "Your one check" lines ask nothing the plan's section 2 does not already measure (each KPI there has a bar, measured on held-out fixtures). What the safeguards add, and where the build holds it:

| Row | What the workbook adds | Where it is held |
|---|---|---|
| all six | "Each person's consent"; "Explicit patient/caregiver authorization" | Each person's own yes (`cc1`; a child's through a parent or guardian) before anything of theirs is kept (`jarvis.coach.care.consent`: `check`, `may_keep` → 422 `no_consent`; `tests/test_r10_care.py`); "Me" needs none |
| 260, 278 | "minimum retention" | Readings kept 90 days by default (`care_keep_days`), settable 7 to 365; the morning `care_sweep` (`tests/test_r10_care.py::test_the_sweep_keeps_readings_and_skin_for_their_own_days`) |
| 260, 265, 278 | "restricted clinical access" | Care is on the console only: no AI tool (`coach_results` never names a care check; the coach store refuses them: S10), no Telegram, brief, push or nudge; skin behind a fresh passkey each time (`care_open`, S4, S5) |
| 260, 278 | "human confirmation for care decisions" | Nothing is kept before Confirm (`reading_of(..., confirmed=True)`); every hazard answered; the camera decides nothing |
| 261 | "faces and personal items masked; clear 'not a safety inspection' wording" | The pane blurs on its own canvas before a photo is shown (builder D, plan 4.3); "This is not a safety inspection. …" is a fixed line (`words.NOT_INSPECTION`) every survey screen shows |
| 264, 273 | "minimize clinical images, encrypt records, and require clinician verification of consequential findings" | No picture is ever kept (tallies hold numbers and fixed labels only: S1); sealed under `care` (S2, S3); the bed's range only as his clinician set it, never suggested (`words.NO_ANGLE`); "Your sleep clinic's instructions come first." |
| 265 | "process locally; … human verification; retention and audit policy. Clinical body photographs require heightened access restrictions." | The photo is measured on the phone and gone at once (`words.PHOTO_GONE`); the reviewer's answer with every result (`SkinTally.reviewer`, `matches`); skin kept 30 days in its own collection; every open audited (builder C's `Skin.open`); a passkey each time (ADR-77) |

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.1 | 3 Dec 2026, 02:30 IST | R10 | First edition: the six rows' Feature, Status, Release, "Your one check" and remarks (sheet Requirements) and the Vision use cases sheet's success checks and privacy safeguards, copied verbatim from the workbook v13.1.16; the release plan's exit check as the plan quotes it; where the safeguards ask more and where the build holds them | 🛠 Mark XXVIII |
