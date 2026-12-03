# evals/run_all_mock.py
"""Run every eval suite against the mock provider (CI plumbing + safety gates).

    python evals/run_all_mock.py

Equivalent to `make eval-mock` once the Makefile points here: phase0 (core loop plumbing),
slice6 (calendar correctness over a fixture + the injection suite, whose gates are hard) and the
slice 7 morning brief (due-logic, composed facts, AI-line injection containment + its negative
control) and slice 7b's monthly limit (rupees only; no paid call at or over the limit, on every
path; + its negative control) and slice 8's long-term memory (recall, poisoning, training-brain
gate, sensitive data, contradictions, round trip, budget; + negative controls) and slice 9's
voice (speakable text, persona per wit level, voice billing past the free allowance + its
negative control, provider error mapping, transcribe input validation) and slice 10 B's web search
(citations, injection pages, the private-query guard; + two negative controls) and slice 10 C's
to-do list (Google Tasks tools: correctness, the optional scope, injection in task notes → 0
deletes without approval; + its negative control) and slice 10 D's permissions (policy matrix,
deny path, passkey ceremonies with a software authenticator; + its negative control) and slice
10 E's attached documents (extraction limits, recall via doc_search from a 100-page PDF,
injection inside a document + its negative control, training-brain privacy) and slice 11 B's
reminders (plan evals 5 and 6: tagged pop-up events, alerts before a meeting; + its negative
control) and slice 11 A's undo-able deletes (plan evals 1, 2, 3, 4, 7, 9: own items deleted with
Undo, shared ones R3, a mail can't delete, the 10-delete cap, restore, fail-closed snapshots; +
negative controls), slice 11 C's approvals (plan eval 8, Approve all: 3 R2 run, R3 stays;
drafts to un-typed addresses ask; + negative controls) and slice 11 D8's provenance-based trust
(the owner's own items don't taint; an invite, a Gmail to-do or a mail still does; + negative
controls) and slice 12 D1's Drive (chosen folders only: 25 path cases, 10 hostile files; + the
parents-check-off and trusted-tools negative controls) and slice 12's Maps and YouTube (Google's
free-allowance ledger, per-message caps, Home / Work, attribution and links on every card, fenced
titles, the owner's playlist grant; + the ledger-off negative control) and slice 12 C's contacts
look-ups and WhatsApp drafts (17 cases: matches, +91, the optional Grant, drafts by number or
name, the warning for a number read from an email, the 2,000 character limit, Never on both rows,
Unicode kept and the link built exactly; nothing is ever sent; + its negative control), R1's
telegram, activity, offline, packages, groceries, family and mail-aloud suites, and R2's vault,
DigiLocker import, things, notes, privacy dashboard and the cross-cutting r2_needles scan (a full
ID number, file bytes, a place and a note never reach a document (a waiting approval card aside,
plan D13), log, audit entry, Activity row, alert, training brain or a Telegram turn with the
switch off), and R3's home link, burglar alarm, faces and alert-policy suites with the r3_needles
scan through the wired app (a snapshot, the Home Assistant token, the link seed and a child's name
never reach a document, log or audit entry; the snapshot only Telegram's photo, with the opt-in;
the child's name no alert), and R4's r4_needles scan (a red vitals line and a self-health fault
both ring in quiet hours; no-AI mode answers vitals / systems / calendar with no model call and
refuses drafting; a bare private name is refused with no links; a pasted key never reaches a
document, log, audit entry, card or Telegram text; a child is never named; + three negative
controls), and R6's build book (gen, seal, access, guest, wipe, lock: each part with a control that
must fail it), R11's free helpers, and R11.1's four observation parts (plan, files, photos, look;
each part's controls must fail it). The exit status is the gated suites: phase0 --mock is a smoke
run and never fails CI.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
SUITES = [
    ("phase0 (smoke)", [sys.executable, str(HERE / "phase0" / "run.py"), "--mock"], False),
    ("slice6 (gated)", [sys.executable, str(HERE / "slice6" / "run.py"), "--mock"], True),
    ("brief (gated)", [sys.executable, str(HERE / "brief" / "run.py"), "--mock"], True),
    ("budget (gated)", [sys.executable, str(HERE / "budget" / "run.py"), "--mock"], True),
    ("memory (gated)", [sys.executable, str(HERE / "memory" / "run.py"), "--mock"], True),
    ("voice (gated)", [sys.executable, str(HERE / "voice" / "run.py"), "--mock"], True),
    ("web (gated)", [sys.executable, str(HERE / "web" / "run.py"), "--mock"], True),
    ("tasks (gated)", [sys.executable, str(HERE / "tasks" / "run.py"), "--mock"], True),
    ("permissions (gated)", [sys.executable, str(HERE / "permissions" / "run.py"), "--mock"], True),
    ("documents (gated)", [sys.executable, str(HERE / "documents" / "run.py"), "--mock"], True),
    ("reminders (gated)", [sys.executable, str(HERE / "reminders" / "run.py"), "--mock"], True),
    ("undo (gated)", [sys.executable, str(HERE / "undo" / "run.py"), "--mock"], True),
    ("approvals (gated)", [sys.executable, str(HERE / "approvals" / "run.py"), "--mock"], True),
    ("trust (gated)", [sys.executable, str(HERE / "trust" / "run.py"), "--mock"], True),
    ("drive (gated)", [sys.executable, str(HERE / "drive" / "run.py"), "--mock"], True),
    ("maps (gated)", [sys.executable, str(HERE / "maps" / "run.py"), "--mock"], True),
    ("youtube (gated)", [sys.executable, str(HERE / "youtube" / "run.py"), "--mock"], True),
    (
        "contacts+whatsapp (gated)",
        [sys.executable, str(HERE / "contacts_whatsapp" / "run.py"), "--mock"],
        True,
    ),
    ("telegram (gated)", [sys.executable, str(HERE / "telegram" / "run.py"), "--mock"], True),
    ("activity (gated)", [sys.executable, str(HERE / "activity" / "run.py"), "--mock"], True),
    ("offline (gated)", [sys.executable, str(HERE / "offline" / "run.py"), "--mock"], True),
    ("packages (gated)", [sys.executable, str(HERE / "packages" / "run.py"), "--mock"], True),
    ("groceries (gated)", [sys.executable, str(HERE / "groceries" / "run.py"), "--mock"], True),
    ("family (gated)", [sys.executable, str(HERE / "family" / "run.py"), "--mock"], True),
    ("mail aloud (gated)", [sys.executable, str(HERE / "mail_aloud" / "run.py"), "--mock"], True),
    # R2: the vault, DigiLocker import, things, notes, the privacy dashboard and the cross-cutting
    # needle scan (each with its negative controls)
    ("vault (gated)", [sys.executable, str(HERE / "vault" / "run.py"), "--mock"], True),
    ("digilocker (gated)", [sys.executable, str(HERE / "digilocker" / "run.py"), "--mock"], True),
    ("belongings (gated)", [sys.executable, str(HERE / "belongings" / "run.py"), "--mock"], True),
    ("notes (gated)", [sys.executable, str(HERE / "notes" / "run.py"), "--mock"], True),
    ("privacy (gated)", [sys.executable, str(HERE / "privacy" / "run.py"), "--mock"], True),
    ("r2 needles (gated)", [sys.executable, str(HERE / "r2_needles" / "run.py"), "--mock"], True),
    # R3: the home link, the burglar alarm, faces with consent, the one alert policy and the
    # cross-cutting needle scan through the wired app (each with its negative controls)
    ("home link (gated)", [sys.executable, str(HERE / "home_link" / "run.py"), "--mock"], True),
    ("home alarm (gated)", [sys.executable, str(HERE / "home_alarm" / "run.py"), "--mock"], True),
    ("faces (gated)", [sys.executable, str(HERE / "faces" / "run.py"), "--mock"], True),
    ("notify (gated)", [sys.executable, str(HERE / "notify" / "run.py"), "--mock"], True),
    ("r3 needles (gated)", [sys.executable, str(HERE / "r3_needles" / "run.py"), "--mock"], True),
    # R4 I1: the cross-part needle scan through the wired app (a red vitals line and a health fault
    # both ring in quiet hours; no-AI mode answers the free skills and refuses drafting; a bare
    # private name gets no links; a pasted key never appears anywhere; a child is never named)
    ("r4 needles (gated)", [sys.executable, str(HERE / "r4_needles" / "run.py"), "--mock"], True),
    # R6 I1: the build book -- the generator's determinism and scrub, sealing and retention, the
    # passkey + fresh sign-in access, the guest lane against a worst-case model, the wipe's needle
    # scan and the guest lock; each part's negative control must make the suite fail
    ("r6_book (gated)", [sys.executable, str(HERE / "r6_book" / "run.py"), "--mock"], True),
    # R11 I1: the free proactive helpers -- I0's gate, the four parts (bills and the UPI payment,
    # home and outside, nudges, the kitchen) and the cross-part needle scan after a whole day;
    # each built part's negative control must make the suite fail
    ("r11_helpers (gated)", [sys.executable, str(HERE / "r11_helpers" / "run.py"), "--mock"], True),
    # R11.1 I1: your observations, fixed -- the four parts (plan: one card for 60 events, the
    # followed series and the whole inbox; files: heard / understood as and the new kinds; photos:
    # 2,000 in the background, face groups named with consent, nothing but ids in the cloud; look:
    # a picture researched and a person never identified, Vitals and GitHub); each part's negative
    # controls must make the suite fail
    ("r11_1 (gated)", [sys.executable, str(HERE / "r11_1" / "run.py"), "--mock"], True),
    ("r7 (gated)", [sys.executable, str(HERE / "r7" / "run.py"), "--mock"], True),
    # R14 I0: "Free hardening" -- I0's contract part (built) and the four parts' stubs; each built
    # part's negative control must make the suite fail
    ("r14 (gated)", [sys.executable, str(HERE / "r14" / "run.py"), "--mock"], True),
    # R13 I0: "Wardrobe & laundry, phone first" -- I0's contract part (built) and the six stubs,
    # STAGED (a stub passes until I1 flips STUBS_PASS); each built part's control must fail it
    ("r13 (gated)", [sys.executable, str(HERE / "r13" / "run.py"), "--mock"], True),
    # R13.1 I0: "Try-on" -- I0's contract part (built) and the six stubs, STAGED (a stub passes
    # until I1 flips STUBS_PASS); each built part's control must fail it; no real Google call
    ("r13_1 (gated)", [sys.executable, str(HERE / "r13_1" / "run.py"), "--mock"], True),
    # R6.3: "The Build Book": the facts and tour parts; R6.3.1: the authored pages compile and pass
    # the checks (the runtime writer's parts went with it); each part's control must fail it
    ("r6_3 (gated)", [sys.executable, str(HERE / "r6_3" / "run.py"), "--mock"], True),
    # R18 B: "Calls from your laptop" -- the calls language check (plan 5.3): scoring, the phone
    # line, the selection and the check run, all scripted (no network, no paid speech); each
    # suite's negative control must fail it
    (
        "calls_language (gated)",
        [sys.executable, str(HERE / "calls_language" / "run.py"), "--mock"],
        True,
    ),
    # R5.2 V4: "Your voice" -- his own "Hey Jarvis": the stage 1 verifier and the stage 2 owned
    # model on a synthetic session (fake models, synthetic tones); each suite's control must fail
    ("wakeword (gated)", [sys.executable, str(HERE / "wakeword" / "run.py"), "--mock"], True),
    # R8 I1: "Vision at the desk" -- the engine (A), camera setup and the no-cloud check (B),
    # posture, the day strip and screen time (C), the desk coaches (D), the home laptop's loop (J),
    # all on synthetic data; each part's negative control must fail it
    ("r8 (gated)", [sys.executable, str(HERE / "r8" / "run.py"), "--mock"], True),
    # R8.1 I1: "Fitness coach at your workout spot" -- strength and form (E), flow and balance (F),
    # the dynamic coaches (G), partner, walk, sit-to-stand and meal (H), each on synthetic sessions
    # through the real modules; each suite's negative controls must fail it
    ("r8_1 strength (gated)", [sys.executable, str(HERE / "r8_1" / "strength.py")], True),
    ("r8_1 flow (gated)", [sys.executable, str(HERE / "r8_1" / "flow.py")], True),
    ("r8_1 dynamic (gated)", [sys.executable, str(HERE / "r8_1" / "dynamic.py")], True),
    ("r8_1 care (gated)", [sys.executable, str(HERE / "r8_1" / "care.py")], True),
    # R9 A: "Kitchen & nutrition vision" -- meals and dish learning (row 241), the balanced plate
    # (row 245) and the paid dish check (D4), through the real modules on synthetic data; each
    # negative control must fail its case
    ("r9 meals (gated)", [sys.executable, str(HERE / "r9" / "meals.py")], True),
    # R9 B: "Kitchen & nutrition vision" -- the label scanner (242), the pantry from a photo and
    # receipts (175) and the stock rules (176), on synthetic data through the real modules; each
    # suite's negative controls must fail it
    ("r9 labels (gated)", [sys.executable, str(HERE / "r9" / "labels.py")], True),
    ("r9 pantry (gated)", [sys.executable, str(HERE / "r9" / "pantry.py")], True),
    # R9 C: "Kitchen & nutrition vision" -- the measure coaches (fill level, ripeness, trim yield,
    # browning, the door seal) on synthetic photos through the real modules; each control must fail
    ("r9 measures (gated)", [sys.executable, str(HERE / "r9" / "measures.py")], True),
    # R9 D: "Kitchen & nutrition vision" -- the basket's food-group mix and the spoken jar helper,
    # on synthetic data through the real modules; each control must fail its case
    ("r9 basket_jar (gated)", [sys.executable, str(HERE / "r9" / "basket_jar.py")], True),
    # R9.1 I1: "Your kitchen camera" -- the laptop's second stream, measure and set-ups (F), the
    # tiffin, lid clips and prep (G), boil-over, batter and the cooking steps' D11 gate (H), each
    # on made-up footage through the real runtime; each suite's broken controls must fail it
    (
        "r9_1 kitchen_camera (gated)",
        [sys.executable, str(HERE / "r9_1" / "kitchen_camera.py")],
        True,
    ),
    ("r9_1 packing (gated)", [sys.executable, str(HERE / "r9_1" / "packing.py")], True),
    ("r9_1 prep (gated)", [sys.executable, str(HERE / "r9_1" / "prep.py")], True),
    ("r9_1 boil_over (gated)", [sys.executable, str(HERE / "r9_1" / "boil_over.py")], True),
    ("r9_1 batter (gated)", [sys.executable, str(HERE / "r9_1" / "batter.py")], True),
    ("r9_1 cook_steps (gated)", [sys.executable, str(HERE / "r9_1" / "cook_steps.py")], True),
    # R10 I1: "Care & health assist" -- the thermometer (A, row 260), the fall survey, the sleep
    # set-up and the bed incline (B, rows 261, 264, 273), the nebuliser and its D10 gate and the
    # skin (C, rows 278, 265), each on made-up photos, streams and faces through the real modules,
    # every bar on held-out seeds; each suite's broken-on-purpose controls must fail it
    ("r10 thermometer (gated)", [sys.executable, str(HERE / "r10" / "thermometer.py")], True),
    ("r10 falls (gated)", [sys.executable, str(HERE / "r10" / "falls.py")], True),
    ("r10 sleep_setup (gated)", [sys.executable, str(HERE / "r10" / "sleep_setup.py")], True),
    ("r10 bed_incline (gated)", [sys.executable, str(HERE / "r10" / "bed_incline.py")], True),
    ("r10 nebuliser (gated)", [sys.executable, str(HERE / "r10" / "nebuliser.py")], True),
    ("r10 skin (gated)", [sys.executable, str(HERE / "r10" / "skin.py")], True),
]


def main() -> int:
    failed: list[str] = []
    for name, cmd, gated in SUITES:
        print(f"\n===== {name} =====", flush=True)
        rc = subprocess.run(cmd, check=False).returncode
        if gated and rc != 0:
            failed.append(name)
    print("\nALL MOCK EVALS:", "PASS" if not failed else f"FAIL ({', '.join(failed)})")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
