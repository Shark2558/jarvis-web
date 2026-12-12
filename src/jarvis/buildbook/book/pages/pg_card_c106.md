---
page: pg_card_c106
written_by: Workshop · Mark XXVIII
written_on: 2026-12-03
sources:
  "evals/r10/falls.py": "d0a1fbafbb0d1562"
  "src/jarvis/api/static/console-coach-fallsurvey.js": "68a5a1792623af00"
  "src/jarvis/coach/care/falls.py": "af1070a3a19116a2"
  "src/jarvis/coach/usecases.py": "b69cffe4fb9e585b"
  "tests/fixtures/r10/rooms.mjs": "ef2368ba2cb4f908"
  "tests/test_r10_b_falls.py": "804ce9e0952ab615"
---
## In plain words
You photograph a room from its doorway, and JARVIS points out what the camera can see that might trip someone: furniture in the way, things on the floor, a pet on the path, or a photo that looks dim (`src/jarvis/api/static/console-coach-fallsurvey.js`). It can't see rugs, cords, wet floors, loose steps or handrails, so you tick those from the US CDC's home checklist, its questions and tips word for word with the source named (`src/jarvis/coach/care/falls.py`). Every screen says it is not a safety inspection: it points things out, and you decide what to change (`src/jarvis/api/static/console-coach-fallsurvey.js`).

## Example (made up)
Arjun surveys his mother's bedroom. From the doorway his first photo shows a chair half across the path and a bag on the floor. He answers "Yes, a hazard" for the chair and "Not a hazard" for the bag, which he is about to pick up. The photo looks dim, and he answers that the room is this dark at night. He ticks the CDC's question about the path from the bed to the bathroom being dark and reads its tip. He saves the survey: one room, three findings, one tick.

## How it works
The survey runs the objects and quality tasks on a few photos of one room (`src/jarvis/coach/usecases.py`). The floor is the photo below a line you can drag and the path is the floor's middle third, also yours to move (`src/jarvis/api/static/console-coach-fallsurvey.js`). Furniture counts as in the way when it stands on the floor across part of the path; a book, bag, bottle, cup, ball, toy or umbrella counts as on the floor when its box ends there and it is low; a cat or a dog on the path is a pet in the way (`src/jarvis/api/static/console-coach-fallsurvey.js`). A dim photo is asked as a question, never called a finding, because phones brighten dark rooms (`src/jarvis/api/static/console-coach-fallsurvey.js`). Each finding needs your "Yes, a hazard" or "Not a hazard", and the survey is offered for saving only when every one is answered (`src/jarvis/api/static/console-coach-fallsurvey.js`). The brochure's questions and tips are held word for word, each by a short id, and each room gets the floor questions and its own section's (`src/jarvis/coach/care/falls.py`). The console shows them from the server through `FallChecklist`, never a copy of its own (`src/jarvis/coach/care/falls.py`). What is kept is the room, how many of each finding, your "Not a hazard" answers, the ticked question ids and how many photos, up to {{fact:src/jarvis/coach/usecases.py:TICKS_MAX}} ticks (`FallSeen`, `parse_tally`). `refusal` turns down a tick not on that room's list, more "Not a hazard" answers than findings, or a survey with no photo (`src/jarvis/coach/care/falls.py`).

## What it costs
Nothing: the object model runs in your phone's browser with fixed rules and no AI call, and a survey is one small sealed write (`src/jarvis/api/static/console-coach-fallsurvey.js`).

## When it fails
The camera sees few hazards, so rugs, cords, wet floors, steps and handrails are always your ticks (`src/jarvis/coach/care/falls.py`). A chair against the wall or a bag on a shelf is left out by the floor line and the path (`src/jarvis/api/static/console-coach-fallsurvey.js`). A survey with an unanswered finding can't be saved, and the card asks you to answer each one (`src/jarvis/api/static/console-coach-fallsurvey.js`). The rule was proved on made-up rooms only, so findings on your own rooms are the live check (`evals/r10/falls.py`).
