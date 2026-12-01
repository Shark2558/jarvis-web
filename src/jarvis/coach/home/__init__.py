# src/jarvis/coach/home/__init__.py
"""R8 I0 seam S24 (docs/plans/r8-vision.md v8.0.3 section 4.5a, the owner's D3): the home camera's
use cases, run on the home laptop by the home vision plugin (`jarvis.homebridge.homevision`).

Kit-safe: the standard library and Pydantic only (the bridge's image installs nothing of the
cloud's). The browser's use-case contract (console-vision.js `JarvisVision.use`), in Python:

    class HomeUseCase(Protocol):
        id: str                      # one of jarvis.coach.usecases.USE_CASES with source "home"
        tasks: tuple[str, ...]       # what the runtime must run on each frame ("pose", "objects")
        def on_result(self, result: Mapping, state: S | None) -> S       # one body's Result
        def summary(self, state: S | None) -> Summary                    # {view, tally}

The runtime (builder J, `jarvis.coach.home.runtime`) gives each use case one body at a time, as
the console's driver does (`track`, `who`), keeps a state per body, and sends only `Summary`s up
in `CoachReport`s (`jarvis.home.ports`). The rules themselves are builders C's and D's:
`posture.py`, `activity.py` (C), `seated.py`, `bp_posture.py` (D). `REGISTRY` maps each home use
case's id to its factory (I0 left it empty; the I1 join fills it with the four rules).

R9.1 I0 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.3, 4.6, seam S3; frozen: a change needs a
contract line in docs/plans/r9-1-integration/I0-SEAMS.md): the kitchen camera's six use cases
(`KITCHEN_HOME_USES`, stubs that say "not built yet" until builders G and H fill them), the laptop's
`measure` task (`MeasureAsk`, `MeasureEngine`, `MEASURE_MODES`; builder F's `measure.py`) and the
optional hooks a home use case may have beside R8's `wanted_rate(state)` and `kept(state)`:

    measure_asks(state, setup) -> Sequence[MeasureAsk]   the regions to measure on its next look
    once: bool                    a check: CHECK_LOOKS looks, then its tally and the end
    every_s: float                a check this often (the stream is closed between when idle)
    check_gap_s: float            seconds between a check's looks (default 0.7)
    tally_every_s: float          a tally this often while it runs (the batter: every hour)
    view_every_s: float           its view refreshed this often (boil-over: 3 s), else 30 s

A kitchen session's `once` and `every_s` (`jarvis.home.ports.KitchenPart`) win over the class's.
A Result to a use case without `pose` has `who` "me" (the kitchen camera follows no one); a kitchen
session's Results carry `setup` = {"session": its KitchenPart as plain data, "slot": the laptop's
set-up for its slot (`jarvis.coach.home.setups`) or None}; a `measure` Result's `data` is
{"regions": {region: numbers}}. A view holding a line of the safety list (`kitchen_words.
SAFETY_LINES`) is urgent: it goes up at once, outside the view pacing, at most one in 10 s.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any, Protocol, TypedDict


class Summary(TypedDict):
    view: list[dict[str, Any]]  # the fixed widget kinds (jarvis.coach.usecases.VIEW_KINDS)
    tally: dict[str, Any] | None  # the use case's Tally model's fields, or None


class HomeUseCase(Protocol):
    id: str
    tasks: tuple[str, ...]

    def on_result(self, result: Mapping[str, Any], state: Any) -> Any: ...

    def summary(self, state: Any) -> Summary: ...


# R9.1 I0 (S3): the kitchen camera's six (jarvis.coach.usecases.KITCHEN_HOME_USES, row order)
KITCHEN_HOME_USES: tuple[str, ...] = (
    *("tiffin", "prep", "cook-steps", "boil-over", "batter", "latch"),
)
HOME_USE_CASES: tuple[str, ...] = (
    *("posture", "activity", "seated", "bp-posture"),
    *KITCHEN_HOME_USES,
)
ASPECT_MIN, ASPECT_MAX = 0.2, 5.0
NOT_BUILT = "Not built yet."  # what a stub rule's view says until its builder fills it
MEASURE_MODES: tuple[str, ...] = (
    *("mean", "level", "area", "bands"),  # the browser's (console-vision-r9.js), for parity
    *("fill", "motion", "blobs", "edges"),  # R9.1: the laptop's own (plan 4.4)
)
MAX_ASKS = 24  # regions one use case may ask for on one look (a tiffin box: 8 + 4 + its outline)
REGION = r"^[a-z][a-z0-9_]{0,11}$"  # "c2", "b1", "k3", "s8", "rim", "pot", "jar", "box"
MAX_REF = 16  # numbers in an ask's reference (an empty compartment's Lab and spread, ...)


@dataclass(frozen=True)
class MeasureAsk:
    """One region a use case wants measured on its next look: a name of its own, a mode, and its
    box in 0..1 of the frame (x, y, w, h), with reference numbers from his set-up (`ref`). It never
    leaves the laptop: the rule reads the numbers `measure` gives back, never the pixels."""

    region: str
    mode: str
    box: tuple[float, float, float, float]
    ref: tuple[float, ...] = ()

    def ok(self) -> bool:
        x, y, w, h = self.box if len(self.box) == 4 else (math.nan,) * 4
        inside = all(math.isfinite(v) for v in (x, y, w, h)) and w > 0 and h > 0
        return (
            re.fullmatch(REGION, self.region) is not None
            and self.mode in MEASURE_MODES
            and inside
            and 0 <= x <= 1
            and 0 <= y <= 1
            and x + w <= 1.0001
            and y + h <= 1.0001
            and len(self.ref) <= MAX_REF
            and all(isinstance(v, int | float) and math.isfinite(v) for v in self.ref)
        )


class MeasureEngine(Protocol):
    """The laptop's `measure` (builder F, `jarvis.coach.home.measure`): numbers per region, kept
    signatures (`motion`, `blobs`) per `key` (a use case's id) until its next look only."""

    def status(self) -> str: ...

    def measure(
        self, frame: Any, asks: Sequence[MeasureAsk], key: str
    ) -> dict[str, dict[str, Any]]: ...

    def forget(self, key: str) -> None: ...

    def close(self) -> None: ...


def aspect_of(result: Mapping[str, Any], default: float = 1.0) -> float:
    """R8 I1: the Result's frame width / height (`aspect`; the runtime sets it from the frame),
    else `default`. Points are 0..1 of each side: x times this puts both in the frame's height."""
    v = result.get("aspect") if isinstance(result, Mapping) else None
    if isinstance(v, int | float) and not isinstance(v, bool) and ASPECT_MIN <= v <= ASPECT_MAX:
        return float(v)
    return default


def _registry() -> dict[str, Callable[[], HomeUseCase]]:
    """R8 I1: the four home rules' factories (C's posture and activity, D's seated and
    bp-posture), imported here so the kit carries them (all kit-safe: stdlib and Pydantic). R9.1
    I0: the kitchen camera's six (stubs until G and H; each module's `make`)."""
    from jarvis.coach.home import (
        activity,
        batter,
        boil_over,
        bp_posture,
        cook_steps,
        latch,
        posture,
        prep,
        seated,
        tiffin,
    )

    return {
        "posture": posture.create,
        "activity": activity.create,
        "seated": seated.make,
        "bp-posture": bp_posture.make,
        "tiffin": tiffin.make,
        "prep": prep.make,
        "cook-steps": cook_steps.make,
        "boil-over": boil_over.make,
        "batter": batter.make,
        "latch": latch.make,
    }


REGISTRY: dict[str, Callable[[], HomeUseCase]] = _registry()

__all__ = [
    "HOME_USE_CASES",
    "KITCHEN_HOME_USES",
    "MAX_ASKS",
    "MEASURE_MODES",
    "NOT_BUILT",
    "REGISTRY",
    "HomeUseCase",
    "MeasureAsk",
    "MeasureEngine",
    "Summary",
    "aspect_of",
]
