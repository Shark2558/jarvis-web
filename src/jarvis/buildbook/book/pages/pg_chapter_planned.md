---
page: pg_chapter_planned
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "docs/architecture/JARVIS-Architecture.md": "72d50f86ae58822d"
  "docs/plans/r8-vision.md": "8c9bdf946441a11a"
---
## In plain words
This chapter lists what isn't part of JARVIS yet, so you know which parts you use today and which exist only on paper; every other page describes the code as it runs now. This release, {{fact:release.label}}, "Fitness coach at your workout spot", is built and has left the list: the Workout pane on a phone on a tripod, with strength and form, flow and balance, dynamic moves, a partner stretch, a walk, sit to stand and your meal pace. It follows R8, "Vision core and your desk camera", built just before it.
Planned: next the kitchen vision uses, R9. Later: care, smart-home extras, subscription releases, a Health and Wellbeing skill, a trading desk and deeper tracing. Waiting from R8 and this release: the model files' pins, the object model's licence, and a try on the real home camera and a real upright phone. None of it is built, and plans change.

## Example (made up)
Priya opens the Book on her phone one evening and wonders whether JARVIS counts her squats yet. She opens this chapter and finds the workout coach is no longer on the list: it was built in this release, and the kitchen is now at the top. So she turns to the Camera coaches chapter, which tells her how to set the phone up on its tripod and what each session counts, presses Play to hear it, and makes a note to look here again after the next release.

## How it works
The architecture guide, `docs/architecture/JARVIS-Architecture.md`, gives every part of JARVIS a card and marks in capitals any part that isn't built yet, so a reader never mistakes a plan for a feature. Its roadmap section lists the next releases in the order the owner set, with what each one holds, and says plainly that nothing in it is built (`docs/architecture/JARVIS-Architecture.md`). The short tour reads its "next" and "after that" lines from the first two rows of that table (`docs/architecture/JARVIS-Architecture.md`). Each release has a plan saying what it holds and what it leaves for later; {{fact:release.label}} has none of its own, as its parent's plan, `docs/plans/r8-vision.md`, holds both: the desk camera's coaches, camera setup with its off switches and the no-cloud check, the home laptop's vision, tracking and your own bar, then the workout coaches on the tripod phone. The guide's cards C84 to C95 call these parts built and joined, not yet deployed, so the pages that tell them describe them as built (`docs/architecture/JARVIS-Architecture.md`). The plan's known limits record what is still open: the model pins are trusted on first use, the object model's licence may not be permissive, and the desk rows are proved on the real home camera only after it arrives (`docs/plans/r8-vision.md`). The guide's known limits add that the workout coaches' angles skew on an upright phone, that your recordings have no delete yet, that the speaker check's model slot is empty, and that a launch needs your own wake-word model (`docs/architecture/JARVIS-Architecture.md`).
Planned: right after {{fact:release.label}}, R9, the kitchen vision uses on the on-device engine. Later: R10 the care uses and the fitness coach, R12 smart-home extras, subscription releases, the Health and Wellbeing skill, R19 a trading desk with the decision left for later, and tracing with OpenTelemetry (`docs/architecture/JARVIS-Architecture.md`). From R6.4's "Not in R6.4", only when you ask: a Simple or Technical toggle, an interactive architecture map, print views and a guest-safe full book.

## What it costs
Reading this list costs nothing. What a release on it would cost is worked out in that release's own plan, before any work starts, and is not guessed here (`docs/architecture/JARVIS-Architecture.md`). This release and the one before it did exactly that: their plan priced them at ₹0 a month, with all the looking on your own devices, fixed rules instead of AI calls, counts spoken in the browser's own voice, and no new account or key (`docs/plans/r8-vision.md`).

## When it fails
A roadmap row goes out of date when plans change; the guide is updated with each release, and its change log at the end says what moved (`docs/architecture/JARVIS-Architecture.md`). A plan's own change log says what changed in it after approval, as the plan for R8 and {{fact:release.label}} records the owner's answers that changed its decisions (`docs/plans/r8-vision.md`). The roadmap's rows follow the order the Workshop relayed from your release plan, which itself is not in this repository, so a change there reaches this page only when the guide is updated (`docs/architecture/JARVIS-Architecture.md`).
