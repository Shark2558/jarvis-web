---
page: pg_card_c108
written_by: Workshop · Mark XXVIII
written_on: 2026-12-03
sources:
  "evals/r10/skin.py": "a3709fbea9c2dd4c"
  "src/jarvis/api/care.py": "08bfc0781439b762"
  "src/jarvis/api/static/console-coach-skin.js": "3f6bdfaf788c610d"
  "src/jarvis/api/static/console-permissions.js": "93bca6a5d8fed9ce"
  "src/jarvis/coach/care/skin.py": "09e0014e78bbe270"
  "src/jarvis/coach/care/store.py": "7037825952ad86ef"
  "src/jarvis/coach/usecases.py": "7d55822b998bb0ae"
  "src/jarvis/permissions/models.py": "ef0f471966a4e0c7"
  "src/jarvis/permissions/service.py": "347ea2e7cabd4f8f"
  "tests/fixtures/r10/skin.mjs": "6887544753239794"
  "tests/test_r10_c_skin.py": "49a8caf0f5db375a"
---
## In plain words
Skin tracking measures the colour of the skin around a stoma from one photo, as numbers, so the person and their nurse can see whether a change grows or fades (`src/jarvis/api/static/console-coach-skin.js`). It is the most private part of Care: it opens only with your passkey, every time, and only with the person's agreement, for you or someone in Care (`src/jarvis/coach/care/skin.py`). The photo is gone once it is measured; what is kept is how far the change reaches and how strong it is, with the reviewer's answer (`src/jarvis/api/static/console-coach-skin.js`). It measures colour only and never says why the skin changed (`src/jarvis/api/static/console-coach-skin.js`).

## Example (made up)
Farah helps her uncle with his stoma. She opens Skin tracking, touches her passkey and confirms that he agrees. A plain white paper lies beside the area; she taps the paper, the stoma's centre and its edge. After about a second the card shows a ring and "Colour change 6.4", with the change reaching 1.6 times the stoma's radius at the bottom and less elsewhere. His nurse looks and answers "Matches what I see", and Farah saves it. Five minutes later the door closes by itself.

## How it works
`care_skin_open` checks that the request comes from the console and asks for a fresh passkey proof bound to whose skin it is, you or one person in Care (`src/jarvis/api/care.py`, `purpose_binding`). `SkinService` writes the opening to the append-only audit first, with when, and whose only as a reference that Care's key alone can tell, never a name, an id or a number, and opens no door if that write fails (`src/jarvis/coach/care/skin.py`). The door is a random key kept only as its hash in this server's memory, bound to you and that person, for a few minutes; opening again closes the last one, and at most {{fact:src/jarvis/coach/care/skin.py:DOORS_MAX}} are held (`SkinService`). The pane measures small areas on {{fact:src/jarvis/coach/usecases.py:DIRECTIONS}} directions around the stoma, from just outside its edge to well beyond it, each for its mean colour, with the white paper correcting the light (`src/jarvis/api/static/console-coach-skin.js`). The reference is the person's own skin further out, never a fixed colour, so the same rule works on every skin tone (`src/jarvis/api/static/console-coach-skin.js`). Counting outward along each direction, an area is changed when it differs clearly from that reference and is redder; the reach and the mean colour change come from those areas (`src/jarvis/api/static/console-coach-skin.js`). `care_skin_keep` keeps a result only through the open door, after asking for the person's yes again, and only with the reviewer's answer; anything more, such as a point or a picture, is refused whole (`src/jarvis/coach/care/skin.py`). `CareStore` seals the results in `care_skin`, one document a person, at most {{fact:src/jarvis/coach/care/store.py:SKIN_MAX}}, filed under that same keyed reference, so nobody without Care's key can tell whose results exist; an older record that still names the person moves there the first time it is touched (`src/jarvis/coach/care/store.py`). `care_skin_forget` deletes one result through the same door, audited (`src/jarvis/api/care.py`).

## What it costs
Nothing: the measures are plain arithmetic in your phone's browser, about a second, and a result is one small sealed write (`src/jarvis/api/static/console-coach-skin.js`, `src/jarvis/coach/care/store.py`).

## When it fails
A browser that can't use passkeys can't open skin tracking (`src/jarvis/api/static/console-permissions.js`). If the audit can't be written, the door stays shut (`SkinService`). After the door's minutes, or after a server restart, a request is refused until you open it again with your passkey (`src/jarvis/coach/care/skin.py`). A dark or blurred photo, taps too close together or an area outside the photo keeps nothing (`src/jarvis/api/static/console-coach-skin.js`). Redness shows less on darker skin in a photo, so the reviewer's eye wins; the rule was proved on made-up skin of several tones only (`evals/r10/skin.py`).
