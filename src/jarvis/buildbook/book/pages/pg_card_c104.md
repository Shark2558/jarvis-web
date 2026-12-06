---
page: pg_card_c104
written_by: Workshop · Mark XXVIII
written_on: 2026-12-03
sources:
  "src/jarvis/api/care.py": "08bfc0781439b762"
  "src/jarvis/api/personal.py": "6ed38a31a76425eb"
  "src/jarvis/api/r10_wiring.py": "40f774886df0a82f"
  "src/jarvis/api/tick_wiring.py": "05b48f3996c3afa7"
  "src/jarvis/coach/care/consent.py": "05a3d8fca9ede345"
  "src/jarvis/coach/care/models.py": "6443ae536d13b1e0"
  "src/jarvis/coach/care/people.py": "8ebe14db6eb3d94c"
  "src/jarvis/coach/care/ports.py": "68b986b09d6d4a09"
  "src/jarvis/coach/care/privacy.py": "b19e32a115b0f610"
  "src/jarvis/coach/care/store.py": "736a11ee43d1b142"
  "src/jarvis/coach/care/words.py": "20c29c81bbecd972"
  "src/jarvis/coach/store.py": "6a986b2769b8dd7a"
  "src/jarvis/coach/tools.py": "ab1d4a8d75feb48f"
  "src/jarvis/config_coach.py": "2ded7a84615bfdcd"
  "tests/test_r10_a_people.py": "a9046bb0f5400232"
  "tests/test_r10_care.py": "dc4593886ffc9dd7"
  "tests/test_r10_i1_join.py": "89d6fccdbaed94b8"
  "tests/test_r10_routes.py": "ea303f30449dc23a"
  "tests/test_r10_seams.py": "a34a587f18a63021"
---
## In plain words
Care is for you, and for the people you look after at home once each has given their own yes (`src/jarvis/coach/care/consent.py`). An adult ticks the statement for themselves; for a child or a baby a parent or legal guardian ticks it, and a yes to face recognition is never a yes to Care (`check`). Until you add someone, every check is yours (`src/jarvis/coach/care/models.py`). What Care keeps is numbers you confirmed and fixed labels, sealed with a key of its own, and seen only on the console: never by the AI, Telegram, the brief or a push (`src/jarvis/coach/care/store.py`, `is_care`). Removing a person removes everything of theirs (`src/jarvis/coach/care/people.py`).

## Example (made up)
Ravi adds his father as "Appa": relation family, age group adult. Ravi reads the statement aloud, Appa agrees and ticks it, and Ravi taps Save. Over a week he keeps three temperatures for Appa and one fall survey of the hall. In Settings he sets readings to 30 days. A year later the Care home shows that Appa's yearly yes is due; Ravi asks him again and taps the renewal. When Appa moves away, Ravi taps Remove, touches his passkey, and Appa's readings, then Appa himself, are gone.

## How it works
`CarePeopleService` adds a person only after `check` accepts the statement: an adult's given by themselves, a child's by a parent or guardian, at most {{fact:src/jarvis/coach/care/models.py:MAX_PEOPLE}} people, each name once and at most {{fact:src/jarvis/coach/care/models.py:NAME_MAX}} characters of your own words (`src/jarvis/coach/care/people.py`). A link to someone in Faces only fills in a name you didn't type, and only when Faces is wired (`FacesNames`). Moving a person between adult and child needs the other statement's yes in the same change; `renewal_due` raises the yearly question, which stops nothing. `may_keep` refuses a reading for anyone but you without a current yes (`NoConsent`). `MeCare` holds your own nebuliser numbers and your clinician's bed range, with no name and no yes (`src/jarvis/coach/care/models.py`). `CareStore` seals `care_people`, `care_readings` and `care_skin` under the keyring's own care key, each blob bound to its collection and owner, at most {{fact:src/jarvis/coach/care/store.py:PER_DAY_MAX}} readings a day; without the token key it writes nothing (`src/jarvis/coach/care/store.py`). Removing a person deletes their readings, their skin results and then the person last, so a retry finishes a delete cut short (`CareStore`). It opens your own Care record first, and then a day of readings that won't open goes whole, since nobody can tell whose readings it holds (`src/jarvis/coach/care/store.py`). The routes under `GET /v1/care` are owner only, take bodies of at most {{fact:src/jarvis/api/care.py:BODY_MAX}} bytes and {{fact:src/jarvis/api/care.py:WRITES_PER_MINUTE}} writes a minute, and answer status 404 while `care_enabled` is off (`src/jarvis/api/care.py`). `DELETE /v1/care/people/{pid}` needs the console and your passkey (`care_remove`). The coach store refuses every care check and the AI's coach tool never names one (`is_care`, `src/jarvis/coach/tools.py`). `care_privacy` gives Privacy Care's rows, each exported and deleted behind your passkey, and `CareSweep` deletes, each morning, readings and skin results past your keep days (`src/jarvis/api/r10_wiring.py`).

## What it costs
Nothing: Care keeps a few small sealed documents in the database you already use, with no AI call and no outside service (`src/jarvis/coach/care/store.py`). Readings stay {{fact:src/jarvis/coach/care/models.py:READINGS_KEEP_DAYS}} days and skin results {{fact:src/jarvis/coach/care/models.py:SKIN_KEEP_DAYS}} days unless you change them in Care's settings (`src/jarvis/coach/care/models.py`).

## When it fails
Without the token key Care keeps nothing and says so, never storing in clear (`CareStore`). A record that won't open is never overwritten, and a day of readings that won't open never hides the others; only removing a person deletes such a day, and only when its seal won't open at all; a day that opens but holds something this version doesn't read stays, and if your own Care record won't open, nothing is removed (`src/jarvis/coach/care/store.py`). A statement not ticked, ticked by the wrong person, a name twice or one person too many is refused in plain words (`src/jarvis/coach/care/people.py`). A Faces link with Faces switched off is refused (`FacesNames`). Privacy's People row counts people, so your own set-up alone shows no one there, with export and delete still offered (`care_privacy`).
