# src/jarvis/coach/home/boil_over.py
"""R9.1 row 249 (docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 4.6, 4.7, D7, D8; builder H):
the boil-over early warning on the kitchen camera, read on the home laptop. **An extra warning
only, never a fire or gas detector. JARVIS never controls the stove** (no kitchen module reaches a
home device: `tests/test_r91_h_boil.py`).

Two looks a second, **inside his rim box only** (the pot's rim band he marked with the pot on the
burner, `jarvis.coach.home.setups.PotSetup`):

- **The foam line.** The rim box is cut into `SLICES` bands from its bottom (inside the pot) to
  the rim. Each band's lightness (`mean`'s L) is compared with its own baseline (the first
  `BASELINE_S` seconds of the session, a median). Whatever lifts the whole picture at once (steam's
  soft haze, a light switched on, the camera's exposure) lifts every band, so the band that rose
  least is taken off all of them; a band is foamy when it still rose `RISE_L` or more. The foam
  line is how many bands are foamy one after another from the bottom (0 .. 1): foam climbs from
  inside the pot to its rim; steam, a hand, a ladle or a lid change the bands in other orders. A
  line that jumps `JUMP` bands or more in one look is a changed scene (the lid lifted, the camera
  knocked): a new baseline is taken, and nothing is warned meanwhile.
- **Warn when** the foam line is at least `WARN_LINE` and rose over the last 3 looks, **or** the
  white share of the rim box (`bands`' white and cream) is at least its baseline + `WHITE_RISE`,
  rose over the last 3 looks, with motion there (`motion`) and sharp edges (`edges`: at least
  `SHARP` of the baseline's strength, so steam's soft haze doesn't count) and foam at the bottom.
  Then the view holds the safety line `BOIL_OVER` ("Your pot may boil over. Check the stove.",
  `kitchen_words.SAFETY_LINES`): the runtime sends it at once as urgent (at most one in 10 s), the
  open screen says it even with Voice off and the cloud pushes it to his phone (`coach.kitchen.
  boil_alert`, one alert per warning number). It stays until the pot has been clear for `CLEAR_S`;
  only then can a new warning come.
- **Lid on.** When his set-up has a lid-on look (`PotSetup.lid`) and the rim box matches it, the
  view is paused with "Lid on: I can't see inside the pot." (said with Voice on only) and nothing
  is read; looks with the lid on never make the baseline.
- **Every view** carries the fixed words "This is an extra warning only. It is not a fire or gas
  detector." (the first view of every session included).

Tuned on the made-up pots (`tests/fixtures/r9_1/pot_scenes.py`, `evals/r9_1/boil_over.py`): the
plan's `level` line is not used for the foam line, because on a pot seen from above the measure's
strongest line is the pot's own dark wall, which it keeps reporting until the foam is past it (a
builder H decision, in docs/plans/r9-1-integration/BUILDER-H.md). Tally `{warnings, minutes,
dismissed}`: `dismissed` (his "Not boiling over" taps) is counted in the cloud (`coach.kitchen.
sessions`), the laptop keeps 0. The view refreshes every `view_every_s` = 4 s (the open screen's
10 s lost-camera watchdog; 15 of the runtime's 20 views a minute, so cooking steps keep room).

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

from jarvis.coach.home import MeasureAsk, Summary
from jarvis.coach.home.kitchen_words import BOIL_OVER, EXTRA_WARNING, LID_ON, NOT_IN_VIEW

ID = "boil-over"
TASKS: tuple[str, ...] = ("measure",)
SLICES = 6  # bands across the rim box, bottom (inside the pot) to top (the rim)
BASELINE_S = 20  # the first 20 s are the baseline (plan 4.6)
BASELINE_MIN = 5  # looks a baseline needs
RISE_L = 4.0  # L* a band must rise over its baseline (less the least-risen band's) to be foamy
RISE_LOW = 2.0  # ... or this much, under a foamy band (a bright light leaves little to rise)
JUMP = 3  # bands the line may not climb in one look: more is a changed scene, not foam
WARN_LINE = 4 / SLICES  # tuned from the plan's 0.85: fast pots still get >= 2 s (see the eval)
CLEAR_BANDS = 2  # the pot is clear when fewer bottom bands than this are lifted
CLEAR_S = 30  # a new warning only after 30 s clear (plan 4.6)
WHITE_BANDS = (10, 11)  # `bands`' white and cream (MEASURE_BANDS' order)
WHITE_RISE = 0.25
MOTION_MIN = 1.5  # grey levels of mean change since the last look
SHARP = 0.9  # the rim's edge strength at least this share of its baseline's
LID_SPREAD = 10.0  # the rim box's grey spread within this of his lid-on look's (a lid is smooth)
LID_AB = 8.0  # its colour (a, b) within this; its lightness within LID_L (the light may change)
LID_L = 25.0
HISTORY = 3  # "rose over the last 3 looks"
BASELINE = "Learning how your pot looks: about 20 seconds."
WATCHING = "Watching the pot's rim."
CALM = "Calm: no foam rising."
NOT_SET_UP = "This pot isn't marked on the home laptop yet."
REGIONS = tuple(f"f{i + 1}" for i in range(SLICES))
Box = tuple[float, float, float, float]


@dataclass(frozen=True)
class PotState:
    """One watch: its baseline, the last few looks and the warnings (numbers only, never a box)."""

    first: int = 0
    last: int = 0
    since: int = 0  # when the current baseline began
    samples: tuple[tuple[float, ...], ...] = ()  # each band's lightness while the baseline is made
    base: tuple[float, ...] = ()  # each band's baseline lightness (empty: not made yet)
    base_white: float = 0.0
    base_strength: float = 0.0
    base_rim: tuple[float, float, float, float] | None = None  # the rim box's L, a, b, spread
    lines: tuple[int, ...] = ()  # the foam line (bands) of the last looks
    whites: tuple[float, ...] = ()  # the rim's white share: the last looks (the baseline's, then)
    strengths: tuple[float, ...] = ()  # the rim's edge strength while the baseline is made
    warnings: int = 0
    active: bool = False  # a warning is on (its view holds the safety line)
    clear_since: int | None = None
    lid: bool = False
    seen: bool = True
    set_up: bool = True


def _box(slot: Mapping[str, Any] | None) -> Box | None:
    rim = slot.get("rim") if isinstance(slot, Mapping) else None
    box = rim.get("box") if isinstance(rim, Mapping) else None
    if not isinstance(box, Mapping):
        return None
    try:
        out = (float(box["x"]), float(box["y"]), float(box["w"]), float(box["h"]))
    except (KeyError, TypeError, ValueError):
        return None
    return out if all(math.isfinite(v) for v in out) and out[2] > 0 and out[3] > 0 else None


def _slot(setup: Mapping[str, Any] | None) -> Mapping[str, Any] | None:
    slot = setup.get("slot") if isinstance(setup, Mapping) else None
    return slot if isinstance(slot, Mapping) else None


def _lid(setup: Mapping[str, Any] | None) -> tuple[float, float, float, float] | None:
    """His lid-on look of the rim box: (L, a, b, grey spread), or None."""
    slot = _slot(setup)
    lid = slot.get("lid") if slot is not None else None
    lab = lid.get("lab") if isinstance(lid, Mapping) else None
    spread = lid.get("spread", 0.0) if isinstance(lid, Mapping) else None
    if not isinstance(lab, list | tuple) or len(lab) != 3 or not isinstance(spread, int | float):
        return None
    return (float(lab[0]), float(lab[1]), float(lab[2]), float(spread))


def _num(regions: Mapping[str, Any], region: str, key: str) -> float | None:
    v = regions.get(region, {}).get(key) if isinstance(regions.get(region), Mapping) else None
    if not isinstance(v, int | float) or isinstance(v, bool) or not math.isfinite(v):
        return None
    return float(v)


def _look(regions: Mapping[str, Any]) -> tuple[float, float, float, float] | None:
    """The rim box's (L, a, b, grey spread), or None."""
    got = tuple(_num(regions, "rimc", k) for k in ("l", "a", "b", "spread"))
    return None if None in got else tuple(float(v) for v in got if v is not None)  # type: ignore[return-value]


def _white(regions: Mapping[str, Any]) -> float | None:
    shares = (
        regions.get("rim", {}).get("shares") if isinstance(regions.get("rim"), Mapping) else None
    )
    if not isinstance(shares, list | tuple) or len(shares) <= max(WHITE_BANDS):
        return None
    return float(sum(float(shares[i]) for i in WHITE_BANDS))


def _rose(values: Sequence[float]) -> bool:
    """Rose over the last 3 looks: never fell, and is higher than 3 looks ago."""
    if len(values) < HISTORY:
        return False
    last = list(values[-HISTORY:])
    return all(b >= a for a, b in zip(last, last[1:], strict=False)) and last[-1] > last[0]


def _line(levels: Sequence[float], base: Sequence[float]) -> tuple[int, int]:
    """(the foam line in bands, how many bottom bands are lifted at all). The line is the bottom
    bands that rose `RISE_LOW` or more one after another (less the least-risen band's rise), up to
    the highest of them that rose `RISE_L` (a foamy band's front)."""
    rises = [lv - b for lv, b in zip(levels, base, strict=True)]
    floor = min(rises)
    line = 0
    for n, r in enumerate(rises):
        if r - floor < RISE_LOW:
            break
        if r - floor >= RISE_L:
            line = n + 1
    raw = 0
    for r in rises:
        if r < RISE_L:
            break
        raw += 1
    return line, raw


def _rebase(s: PotState, at: int) -> PotState:
    return replace(
        s, since=at, samples=(), base=(), lines=(), whites=(), strengths=(), base_rim=None
    )


class BoilOver:
    """The `boil-over` use case (row 249): an extra warning only, never a fire or gas detector."""

    id = ID
    tasks = TASKS
    view_every_s = 4.0  # the screen's 10 s lost-camera watchdog; cooking steps keep room

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        box = _box(_slot(setup))
        if box is None:
            return ()
        x, y, w, h = box
        band = h / SLICES
        slices = [
            MeasureAsk(REGIONS[i], "mean", (x, y + h - band * (i + 1), w, band))
            for i in range(SLICES)
        ]
        return (
            *slices,
            MeasureAsk("rim", "bands", box),
            MeasureAsk("rimm", "motion", box),
            MeasureAsk("rime", "edges", box),
            MeasureAsk("rimc", "mean", box),
        )

    def on_result(self, result: Mapping[str, Any], state: PotState | None) -> PotState:
        if result.get("task") != "measure":
            return state if isinstance(state, PotState) else PotState()
        at = int(result.get("at") or 0)
        s = state if isinstance(state, PotState) else PotState(first=at, last=at, since=at)
        s = replace(s, last=at, set_up=_box(_slot(result.get("setup"))) is not None)
        data = result.get("data")
        regions = data.get("regions") if isinstance(data, Mapping) else None
        regions = regions if isinstance(regions, Mapping) else {}
        levels = [_num(regions, r, "l") for r in REGIONS]
        if any(v is None for v in levels):
            return replace(s, seen=False)
        lit = [float(v) for v in levels if v is not None]
        s = replace(s, seen=True)
        rim = _look(regions)
        lid = _lid(result.get("setup"))
        if lid is not None and rim is not None and self._lid_on(s, lid, rim, lit):
            return replace(s, lid=True, lines=())  # nothing is read with the lid on
        s = replace(s, lid=False)
        if not s.base:
            return self._learn(s, at, lit, regions, rim)
        return self._watch(s, at, lit, regions)

    @staticmethod
    def _lid_on(s: PotState, lid: tuple[float, ...], rim: tuple[float, ...],
                lit: list[float]) -> bool:  # fmt: skip
        """His lid-on look matches (smooth, its colour; the light may differ), and never while a
        warning is on or foam climbs from the bottom (a lid can't hide a boil-over)."""
        if s.active or (s.base and _line(lit, s.base)[0] > 0):
            return False
        near = (
            abs(rim[3] - lid[3]) <= LID_SPREAD
            and math.dist(rim[1:3], lid[1:3]) <= LID_AB
            and abs(rim[0] - lid[0]) <= LID_L
        )
        if not near or s.base_rim is None:
            return near
        return abs(rim[3] - lid[3]) < abs(rim[3] - s.base_rim[3])

    @staticmethod
    def _learn(s: PotState, at: int, lit: list[float], regions: Mapping[str, Any],
               rim: tuple[float, float, float, float] | None) -> PotState:  # fmt: skip
        s = replace(
            s,
            samples=(*s.samples, tuple(lit)),
            whites=(*s.whites, _white(regions) or 0.0),
            strengths=(*s.strengths, _num(regions, "rime", "strength") or 0.0),
        )
        if at - s.since < BASELINE_S or len(s.samples) < BASELINE_MIN:
            return s
        return replace(
            s,
            samples=(),
            base=tuple(statistics.median(col) for col in zip(*s.samples, strict=True)),
            base_white=statistics.median(s.whites),
            base_strength=statistics.median(s.strengths),
            base_rim=rim,
            lines=(),
            whites=(),
            strengths=(),
        )

    def _watch(self, s: PotState, at: int, lit: list[float],
               regions: Mapping[str, Any]) -> PotState:  # fmt: skip
        line, raw = _line(lit, s.base)
        if line - (s.lines[-1] if s.lines else 0) >= JUMP:
            return _rebase(s, at)  # a changed scene: the lid lifted, the camera knocked
        white = _white(regions)
        lines = (*s.lines, line)[-HISTORY:]
        whites = (*s.whites, white if white is not None else s.base_white)[-HISTORY:]
        s = replace(s, lines=lines, whites=whites)
        by_line = line >= WARN_LINE * SLICES - 1e-9 and _rose(lines)
        change = _num(regions, "rimm", "change") or 0.0
        strength = _num(regions, "rime", "strength") or 0.0
        by_white = (
            white is not None
            and white >= s.base_white + WHITE_RISE
            and _rose(whites)
            and change >= MOTION_MIN
            and strength >= SHARP * s.base_strength
            and line >= 1
        )
        if by_line or by_white:
            if not s.active:
                return replace(s, active=True, warnings=s.warnings + 1, clear_since=None)
            return replace(s, clear_since=None)
        if raw >= CLEAR_BANDS or line >= CLEAR_BANDS:
            return replace(s, clear_since=None)
        since = s.clear_since if s.clear_since is not None else at
        if s.active and at - since >= CLEAR_S:
            return replace(s, active=False, clear_since=since)
        return replace(s, clear_since=since)

    def summary(self, state: PotState | None) -> Summary:
        s = state if isinstance(state, PotState) else None
        extra = {"kind": "tip", "text": EXTRA_WARNING}
        count = {"kind": "big", "n": s.warnings if s else 0, "word": "warnings"}
        if s is None:
            view: list[dict[str, Any]] = [{"kind": "line", "text": BASELINE}, extra, count]
        elif not s.set_up:
            view = [{"kind": "paused", "why": NOT_SET_UP}, extra, count]
        elif s.active:
            view = [{"kind": "line", "text": BOIL_OVER}, extra, count]
        elif not s.seen:
            view = [{"kind": "paused", "why": NOT_IN_VIEW}, extra, count]
        elif s.lid:
            view = [{"kind": "paused", "why": LID_ON}, extra, count]
        elif not s.base:
            view = [{"kind": "line", "text": BASELINE}, extra, count]
        else:
            view = [{"kind": "line", "text": CALM}, {"kind": "tip", "text": WATCHING}, extra,
                    count]  # fmt: skip
        return {"view": view, "tally": self._tally(s)}

    @staticmethod
    def _tally(s: PotState | None) -> dict[str, Any] | None:
        if s is None or s.last < s.first:
            return None
        return {
            "started_at": s.first,
            "ended_at": s.last,
            "warnings": min(500, s.warnings),
            "minutes": round((s.last - s.first) / 60.0, 2),
            "dismissed": 0,  # his "Not boiling over" taps are counted in the cloud (sessions.py)
        }


def make() -> BoilOver:
    """The registry's factory (`jarvis.coach.home.REGISTRY["boil-over"]`)."""
    return BoilOver()


__all__ = [
    "BASELINE",
    "CALM",
    "ID",
    "NOT_SET_UP",
    "SLICES",
    "TASKS",
    "WARN_LINE",
    "WATCHING",
    "BoilOver",
    "PotState",
    "make",
]
