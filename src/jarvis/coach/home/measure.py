# src/jarvis/coach/home/measure.py
"""R9.1 I0 seam S4 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.4, D2; ADR-72; builder F): the
`measure` task on the home laptop, a NumPy port of the browser's (`console-vision-r9.js`) with the
laptop's own modes. It implements `jarvis.coach.home.MeasureEngine`.

I0 shell: the final API, the modes and the numbers each gives, and the signature rule, with an
honest body: `status()` says it is not installed, so the runtime never sends it a frame (a
measure coach waits, and says why), and `measure()` gives nothing. Builder F fills the body.

    measure(frame, asks, key) -> {region: {name: number | [numbers]}}

- **Numbers only, inside his regions only.** Each `MeasureAsk` names a region (0..1 of the frame)
  and a mode; the answer for that region holds only the numbers of `MODE_NUMBERS[mode]` (finite
  floats, or a few: `bands`' 13 shares, `edges`' 8 bins). Never a pixel, a crop or a point; never
  a key the report checks refuse (`GEOMETRY`: x, y, w, h, box ...). The browser's four (`mean`,
  `level`, `area`, `bands`) give the same numbers as `console-vision-r9.js` on the same arrays
  (builder F's parity test runs both in Node and Python).
- **The laptop's four:** `fill` (ΔE of the region's mean Lab and the grey spread against the
  empty reference in `ask.ref`: (L, a, b, spread)), `motion` (mean change against the region's
  signature from the last look), `blobs` (small spots 2 to 12 px across appearing or vanishing
  since the last look) and `edges` (edge strength and an 8-bin direction histogram, for clips).
- **The signature rule:** `motion` and `blobs` need the last look. Per `key` (a use case's id:
  one session per coach) and region, ONE grey copy of at most `SIGNATURE_SIDE` x `SIGNATURE_SIDE`
  numbers is kept until the next look and at most `SIGNATURE_KEEP_S`; in memory only, never
  reported, written or logged; dropped by `forget(key)` (the session's end) and `close()`
  ("cameras off", the stream closed). Builder F's test proves it is never in a report, a log
  line or the data folder.

NumPy is imported here only (the bridge image's hash-locked copy); the rest of `jarvis.coach.home`
stays standard library and Pydantic.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from jarvis.coach.home import MeasureAsk

NOT_INSTALLED = "the laptop's measure is not built yet: it comes with the next home kit"
SIGNATURE_SIDE = 32
SIGNATURE_KEEP_S = 10.0
BLOB_MIN_PX, BLOB_MAX_PX = 2, 12
EDGE_BINS = 8
# the numbers each mode gives (its keys are jarvis.coach.home.MEASURE_MODES, a test holds them)
MODE_NUMBERS: dict[str, tuple[str, ...]] = {
    "mean": ("l", "a", "b", "spread"),  # mean Lab (L 0..100) and the grey spread
    "level": ("level", "sure"),  # a surface line 0 (the box's bottom) .. 1 (its top); 0..1
    "area": ("area",),  # the share of the region that differs from its surround, 0..1
    "bands": ("shares",),  # the 13 colour bands' shares (MEASURE_BANDS' order)
    "fill": ("de", "spread", "score"),  # against the empty reference: ΔE, |spread - empty|, score
    "motion": ("change",),  # mean grey change since the last look, 0..255
    "blobs": ("appeared", "vanished", "count"),  # small spots since the last look
    "edges": ("strength", "hist"),  # edge strength, and the 8-bin direction histogram (sum 1)
}


class LaptopMeasure:
    """The laptop's `MeasureEngine`. I0: not installed (builder F fills it)."""

    def __init__(self) -> None:
        # (key, region) -> (when, the grey copy): until the next look only (the signature rule)
        self._signatures: dict[tuple[str, str], tuple[float, Any]] = {}

    def status(self) -> str:
        return NOT_INSTALLED

    def measure(
        self, frame: Any, asks: Sequence[MeasureAsk], key: str
    ) -> dict[str, dict[str, Any]]:
        """Numbers per asked region (`MODE_NUMBERS`). I0: nothing (it is not installed)."""
        return {}

    def forget(self, key: str) -> None:
        """A session ended: its signatures are dropped."""
        self._signatures = {k: v for k, v in self._signatures.items() if k[0] != key}

    def close(self) -> None:
        """'Cameras off' or the stream closed: every signature is dropped."""
        self._signatures.clear()


__all__ = [
    "BLOB_MAX_PX",
    "BLOB_MIN_PX",
    "EDGE_BINS",
    "MODE_NUMBERS",
    "NOT_INSTALLED",
    "SIGNATURE_KEEP_S",
    "SIGNATURE_SIDE",
    "LaptopMeasure",
]
