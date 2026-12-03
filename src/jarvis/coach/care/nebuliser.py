# src/jarvis/coach/care/nebuliser.py
"""R10 builder C, row 278 (docs/plans/r10-care.md v10.0.1 2, 4.6, D10; ROWS.md): the nebuliser's
server twin. "The cup", never "medicine"; "session", never "treatment"; never a dose.

**D10's gate.** The live mask check (the face in the Care pane's oval, then four bands of it
measured against the person's own "mask on, right" and "mask off" looks) ships only if
`evals/r10/nebuliser.py` passes its bar on HELD-OUT faces: the mask's place right in at least 90 %
on each of the six made-up skin tones, and never "covers" when it doesn't. `MASK_LIVE` is that
eval's recorded answer (`RECORDED_MASK_LIVE`), held equal to it by
tests/test_r10_c_nebuliser.py; it is never set by hand. While it is False the mask is a checklist
he ticks ("Checking the mask live isn't reliable enough yet, so this is a checklist you tick."),
and a result that says it was checked live is refused (`MaskGateService.allows`).

`MaskGateService` is the `MaskGate` port (`GET /v1/care`'s `mask_live`). The parts and the joins
are fixed lists; their names are the words the Care pane shows. The parts' colour signatures and
the person's two mask looks are numbers in `models.References` (never a picture).
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Final

from jarvis.coach.usecases import NebuliserTally, parse_tally

# D10: the answer evals/r10/nebuliser.py recorded from its held-out run (3 Dec 2026): the live
# mask check missed its bar (most masks are clear plastic: the camera can't tell where one sits),
# so the mask is a checklist he ticks. Never edited by hand: re-run the eval and copy its answer.
MASK_LIVE: Final[bool] = False

PARTS: Final = ("cup", "mask", "tubing", "compressor")
PART_NAMES: Final[Mapping[str, str]] = {
    "cup": "The cup",
    "mask": "The mask (or mouthpiece)",
    "tubing": "The tubing",
    "compressor": "The compressor",
}
JOINS: Final = ("cup_to_mask", "tubing_to_cup", "tubing_to_compressor")
JOIN_NAMES: Final[Mapping[str, str]] = {
    "cup_to_mask": "The cup to the mask",
    "tubing_to_cup": "The tubing to the cup",
    "tubing_to_compressor": "The tubing to the compressor",
}


class MaskGateService:
    """The `MaskGate` port: whether the live mask check ships (D10)."""

    def __init__(self, *, live: bool = MASK_LIVE) -> None:
        self._live = bool(live)

    def live(self) -> bool:
        return self._live

    def allows(self, raw: object) -> bool:
        """A nebuliser tally fits its model and, while the gate is shut, was a checklist."""
        found = parse_tally("nebuliser", raw)
        if not isinstance(found, NebuliserTally):
            return False
        return self._live or found.mode == "checklist"


__all__ = [
    "JOINS",
    "JOIN_NAMES",
    "MASK_LIVE",
    "PARTS",
    "PART_NAMES",
    "MaskGateService",
]
