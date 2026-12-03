Version v10.0.1 · 3 Dec 2026, 09:40 IST · Release R10 · Status: Current · Owner: 🛠 Mark XXVIII

# R10 builder C — the nebuliser (278) and the skin (265): notes for D and I1

Branch `r10-c` from `r10-i0` @ `9065acdc`. Plan `docs/plans/r10-care.md` v10.0.1 (4.6, D5, D10, D11); seams `I0-SEAMS.md`.

## What C built

| File | What |
|---|---|
| `src/jarvis/coach/care/skin.py` | `SkinService`, the `Skin` port: the door (a random key held hashed in this instance's memory, bound to the owner and whose skin, 5 minutes; a new open closes the last), every open audited first (no audit, no door), keep asks the yes again and keeps one `SkinTally` (a picture, a point or no reviewer's answer: refused whole) |
| `src/jarvis/coach/care/nebuliser.py` | `MASK_LIVE` (False: the eval's recorded held-out answer), `MaskGateService` (the `MaskGate` port; `allows(tally)` refuses a live result while the gate is shut), the parts' and joins' names |
| `console-coach-skin.js`, `console-coach-nebuliser.js` | the two use cases (fixed rules; the guard holds) |
| `tests/fixtures/r10/skin.mjs`, `faces.mjs`, `parts.mjs` | made-up photos; `skin.mjs`'s `engine()` is the REAL core in a vm with a pose stand-in |
| `evals/r10/skin.py`, `evals/r10/nebuliser.py` | the bars on held-out seeds, four controls each |
| `tests/test_r10_c_skin.py`, `tests/test_r10_c_nebuliser.py` | red first |

**Contract line** (S2, S4, S5): skin works for "me" too (`SKIN_WHO`, `CARE_OPEN_TARGET` `^(me|cp_[0-9a-f]{12})$`).

## For D: skin (screen 7)

1. Door: `POST /v1/care/skin/open {who, proof}` with `JarvisPasskey.prove('care_open', who)`, `who` "me" or a `cp_` id; then `X-Care-View: <token>` on every skin request for 5 minutes; a 422 whose detail names the passkey means the door closed.
2. After the photo and his taps (paper, centre, edge), 80 calls: `JarvisVision.still(['measure'], photo, {uses: ['skin'], setup: {mode: 'mean', taps: {centre, edge}, white_box, cell: {d, k}, box}})`, d 0..7 (0 top, clockwise), k 0..9. The box (0..1, `a` the photo's width / height): `r = hypot((edge.x - centre.x) a, edge.y - centre.y)`, `t = (45 d - 90)°`, `rho = 1.1 + 0.2 k`, `s = 0.15 r`; `x = centre.x + rho r cos t / a`, `y = centre.y + rho r sin t`; box `{x: x - s / a / 2, y: y - s / 2, w: s / a, h: s}`. A wrong box is not counted (the view stays "Measuring…").
3. Drop the photo when the 80 are measured ("Numbers only: the photo is gone." is in the view). Draw the ring from `tally.reach_d10` (tenths of the radius).
4. Save: `POST /v1/care/skin {who, tally: {...tally, reviewer: 'person' | 'nurse' | 'owner', matches}}`. The module never fills the reviewer's answer; the server refuses a tally without it.

## For D: nebuliser (screen 6)

1. The engine tells a pose use case a photo's Result only while it holds a body (R8's rule), so **the session opens on the person's face**: a few `still(['pose'], frame, {uses: ['nebuliser'], setup: {step: 'open', ...}})` or the live look; never `reset('nebuliser')` until the session ends. Without it a part's photo reaches nothing.
2. Every setup: `{gate: mask_live ? 'live' : 'checklist', refs: person.references, ticks: {parts, joins}, who, name}`.
3. A part: two `still(['measure'], photo, {setup: {...base, step: 'part', part, mode: 'bands' | 'mean', box: corners, white_box: the plain light surface}})`; the view's checklist says seen / not sure.
4. The mask (gate live only): `live(['pose'], {uses: ['nebuliser'], rate: 5, setup: {...base, step: 'mask', oval}})`; when the view's line is exactly "Hold still: taking the photo." take one frame and run four `still(['measure'], frame, {setup: {...base, step: 'mask', oval, band, mode: 'mean', box}})`, band boxes in the oval's units (u, v from -1): forehead (-0.35, -0.85, 0.7, 0.3), eyes (-0.6, -0.4, 1.2, 0.3), nose_mouth (-0.25, -0.05, 0.5, 0.4), chin (-0.3, 0.6, 0.6, 0.25) → `{x: cx + u rx, y: cy + v ry, w: w rx, h: h ry}`.
5. Ticks after the camera's last call (always in checklist mode): set `parts_ticked` (ticked and not seen) and `joins` on the tally before Confirm; with no photo at all, the tally is all his ticks.

## For I1

- Wire `SkinService(store, audit=<the app's audit trail>, now=<the app's clock>)` and `MaskGateService()`; call `MaskGateService.allows` where nebuliser readings are kept (A's `Readings.keep`).
- Add both suites to `evals/run_all_mock.py` as "(gated)" (about 100 s and 150 s).
- Gaps: "me" has no `References` in the models, so the nebuliser for "me" has nowhere to keep its signatures (Q3); doors live per instance (another Cloud Run instance asks for the passkey again).

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v10.0.1 | 3 Dec 2026, 09:40 IST | R10 | First edition: what C built, the "me" contract line, D's call shapes for skin and the nebuliser, what I1 wires, the gaps | 🛠 Mark XXVIII |
