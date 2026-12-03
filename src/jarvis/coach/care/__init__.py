# src/jarvis/coach/care/__init__.py
"""R10, Care & health assist (docs/plans/r10-care.md v10.0.1 sections 4.4 to 4.6, 6; skill: Health
& Wellbeing, ADR-20's 11th; ADR-75 to ADR-79): the cloud half of the six care checks that run on
the phone in his hand (rows 260, 261, 264, 265, 273, 278).

I0 (seam S2) built the frozen parts: the models (`models`: the people he looks after and their
yes, his settings, a confirmed reading, a skin result), the sealed store (`store`: `care_people`,
`care_readings` and `care_skin` under the keyring's own `care` purpose, never `coach`), each
person's yes (`consent`), the ports the builders implement (`ports`), Privacy's three rows
(`privacy`) and the fixed lines with the care scan (`words`). Builders fill their own modules: A
`people`, `readings`, `thermo` (the NHS's own band lines); B `falls` (the CDC's checklist, word
for word) and `setups` (the sleep-study and bed rules, his clinician's range); C `nebuliser` (the
references, `MASK_LIVE`) and `skin` (the strictest: the view token and its audit).

Care is on the console only: never the AI's tools, Telegram, the brief, a push or a nudge. Never
a picture, a point or a box is kept: numbers he confirmed, fixed labels and when.
"""
