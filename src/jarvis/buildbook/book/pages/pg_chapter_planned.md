---
page: pg_chapter_planned
written_by: Workshop · Mark XXVI
written_on: 2026-11-30
sources:
  "docs/architecture/JARVIS-Architecture.md": "f27a4e48972138d1"
  "docs/plans/r8-vision.md": "8c9bdf946441a11a"
---
## In plain words
This chapter lists what isn't part of JARVIS yet, so you know which parts you use today and which exist only on paper; every other page describes the code as it runs now. This release, {{fact:release.label}}, "Vision core and your desk camera", is built and has left the list: the vision engine on your devices, camera setup and the no-cloud check, posture and your day, the desk coaches, home vision on the laptop, tracking everyone or one person, and a bar you arrange yourself.
Planned: next the fitness coach at your workout spot, then the kitchen vision uses. Later: care, smart-home extras, subscription releases, a Health and Wellbeing skill, a trading desk and deeper tracing. Waiting from this release: the model files' pins, the object model's licence and a try on the real home camera. None of it is built, and plans change.

## Example (made up)
Priya opens the Book on her phone one evening and wonders whether JARVIS can already count her squats. She opens this chapter and finds the workout coach at the top of the list, now that the desk camera release is built. So she doesn't hunt for it in the console. She turns instead to the Camera coaches chapter, which tells her what the desk coaches need from her today, presses Play to hear it, and makes a note to look again after the next release.

## How it works
The architecture guide, `docs/architecture/JARVIS-Architecture.md`, gives every part of JARVIS a card and marks in capitals any part that isn't built yet, so a reader never mistakes a plan for a feature. Its roadmap section lists the next releases in the order the owner set, with what each one holds, and says plainly that nothing in it is built (`docs/architecture/JARVIS-Architecture.md`). The short tour reads its "next" and "after that" lines from the first two rows of that table (`docs/architecture/JARVIS-Architecture.md`). Each release has its own plan, saying what it holds and what it leaves for later: the plan for {{fact:release.label}}, `docs/plans/r8-vision.md`, holds the desk camera's coaches, camera setup with its off switches and the no-cloud check, the home laptop's vision, tracking and your own bar, and also the workout coaches of the release after it. The guide's cards C84 to C90 call this release's parts built and joined, not yet deployed, so the pages that tell them describe them as built (`docs/architecture/JARVIS-Architecture.md`). The plan's known limits record what is still open: the model pins are trusted on first use, the object model's licence may not be permissive, and the desk rows are proved on the real home camera only after it arrives (`docs/plans/r8-vision.md`). The guide's known limits add that the speaker check's model slot is empty and that a launch needs your own wake-word model and a freely licensed source for the feature models it reads (`docs/architecture/JARVIS-Architecture.md`).
Planned: right after {{fact:release.label}}, the fitness coach at your workout spot, with the tripod phone counting reps and timing holds from fixed rules; then R9, the kitchen vision uses on the on-device engine. Later: R10 the care uses and the fitness coach, R12 smart-home extras, subscription releases, the Health and Wellbeing skill, R19 a trading desk with the decision left for later, and tracing with OpenTelemetry (`docs/architecture/JARVIS-Architecture.md`). From R6.4's "Not in R6.4", only when you ask: a Simple or Technical toggle, an interactive architecture map, print views and a guest-safe full book.

## What it costs
Reading this list costs nothing. What a release on it would cost is worked out in that release's own plan, before any work starts, and is not guessed here (`docs/architecture/JARVIS-Architecture.md`). This release did exactly that: its plan priced it at ₹0 a month, with all the looking on your own devices, fixed rules instead of AI calls, and no new account or key (`docs/plans/r8-vision.md`).

## When it fails
A roadmap row goes out of date when plans change; the guide is updated with each release, and its change log at the end says what moved (`docs/architecture/JARVIS-Architecture.md`). A plan's own change log says what changed in it after approval, as {{fact:release.label}}'s records the owner's answers that changed its decisions (`docs/plans/r8-vision.md`). The roadmap's rows follow the order the Workshop relayed from your release plan, which itself is not in this repository, so a change there reaches this page only when the guide is updated (`docs/architecture/JARVIS-Architecture.md`).
