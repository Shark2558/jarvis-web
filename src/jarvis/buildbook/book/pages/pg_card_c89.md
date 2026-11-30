---
page: pg_card_c89
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "src/jarvis/api/coach.py": "32b204731fbaebf8"
  "src/jarvis/api/r8_wiring.py": "e9c1fbe4c499f75a"
  "src/jarvis/api/static/console-coach-desk.js": "dd3ade755f4a2858"
  "src/jarvis/coach/people.py": "637a362539ea50ee"
  "src/jarvis/coach/privacy.py": "ae7e6a373c63d475"
  "src/jarvis/coach/store.py": "529c927229f94ecf"
  "src/jarvis/coach/target.py": "3f80609880634f1c"
  "src/jarvis/coach/tools.py": "7a093fc91fa0231b"
  "src/jarvis/config_coach.py": "ec5e56683a0abf3a"
  "src/jarvis/keyring.py": "e8889b6e959bdfc3"
  "tests/test_r8_i1_track.py": "06a257317f9c9b71"
  "tests/test_r8_i1_wiring.py": "5564213cd371874a"
  "tests/test_r8_seams.py": "097963d4d0088a16"
---
## In plain words
When a camera coach counts or times something, it has to know whom to watch. By default it follows everyone in view and keeps everyone's results: yours, those of people you enrolled with consent in Faces, and those of anyone it didn't know, kept as that session's numbered guests. Say "track me" and it follows only you; say "track" and a name and it follows that one enrolled person, on the home camera. There "you" are your own enrolled face, which you pick once in Camera, Desk, Your face; until you do, the person alone in view. Only counts, times, scores and fixed labels are kept, never a picture, sealed with JARVIS's own key. The Privacy panel's Health and fitness section counts, exports and deletes them.

## Example (made up)
At 16:00 a neighbour sits at your desk for a while. JARVIS doesn't know him, so his desk tally is kept as Guest 1 of that session, and in Camera, Results, People you rename Guest 1 to Neighbour. At 16:40 you say "Jarvis, track me" and the Desk pane answers "Only you are followed now, Sir." That evening you say "track grandma"; nobody by that name is enrolled, so JARVIS says "I don't know Grandma yet: enrol their face first." and keeps following only you. "Track my parcel" goes to the chat as usual.

## How it works
`TrackTarget` holds who is followed: everyone in view, the default, only you, or one person enrolled in Faces, kept in `coach_target` as a kind and a Faces id, never a name (`src/jarvis/coach/target.py`).
`phrase_target` knows "track me", "track everyone" and "track" with a name of one or two words; a first word such as "my" or "parcel" leaves the message for the chat (`src/jarvis/coach/target.py`).
The console hears the same phrases with no AI, as it hears "cameras off" (`src/jarvis/api/static/console-coach-desk.js`), and `tests/test_r8_i1_track.py` keeps both lists equal.
`resolve_name` makes a name a person only through the Faces consent registry, and `FacesLookup` answers only when exactly one enrolled person who agreed to be named has that name (`src/jarvis/api/r8_wiring.py`).
Following a named person works only on the home camera, where the face library is; on a laptop or phone camera the Desk pane says it follows everyone or you (`src/jarvis/api/static/console-coach-desk.js`).
`PushedTarget` saves each change and pushes it to the home laptop, and a push that fails is caught up by the next heartbeat (`src/jarvis/api/r8_wiring.py`).
It keeps your face's id too, set by name at `PUT /v1/coach/me` (`TargetStore`).
`PeopleStore` gives a body JARVIS didn't know a guest id when its first tally is kept, at most {{fact:src/jarvis/coach/people.py:GUESTS_MAX}} guests; you rename a guest in letters only, or merge it into yourself, an enrolled person or another guest, and later tallies follow the merge (`src/jarvis/coach/people.py`).
`CoachStore` keeps a tally only if it fits its coach's model, at most {{fact:src/jarvis/coach/store.py:PER_DAY_MAX}} a day in `coach_results`, sealed with JARVIS's own key (`src/jarvis/coach/store.py`).
`coach_keep_days` ({{fact:src/jarvis/config_coach.py:COACH_KEEP_DAYS}} days by default) sets how long they stay, and `CoachSweep` deletes older days on the morning tick (`src/jarvis/api/r8_wiring.py`).
`coach_privacy` adds three Privacy rows, your results, people you enrolled and guests, each counted, exported and deleted with your passkey (`src/jarvis/coach/privacy.py`).
The brain's `results_tool` reads kept tallies only when you ask, by coach, days and whose, {{fact:src/jarvis/coach/tools.py:DEFAULT_DAYS}} days unless you say, and answers with the numbers, a blood-pressure reading with category and source (`src/jarvis/coach/tools.py`).
The routes under `GET /v1/coach/results` and its neighbours are yours only, writes capped per owner, and answer status 404 with `coach_enabled` off (`src/jarvis/api/coach.py`).

## What it costs
Nothing in rupees: no AI and no outside service, only a few small writes to the document store, at most {{fact:src/jarvis/coach/store.py:PER_DAY_MAX}} kept tallies a day (`src/jarvis/coach/store.py`).

## When it fails
Without the token key nothing is kept and you hear that coach results are off, never stored in clear (`CoachOff`). A tally that doesn't fit its coach is dropped, never repaired (`Dropped`), and a full day is refused (`DayFull`). A day that won't open never blocks the others (`src/jarvis/coach/store.py`). A name nobody enrolled is said, and the target stays as it was (`resolve_name`). Deleting one person's or one guest's whole record from Camera, Results isn't wired: `DELETE /v1/coach/people/{who}` answers status 501, and Privacy's three rows delete them instead.
