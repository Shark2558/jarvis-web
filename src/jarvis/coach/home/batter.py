# src/jarvis/coach/home/batter.py
"""R9.1 row 257 (docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 4.6, D9, D14; builder H): the
dosa or idli batter fermentation check, on the kitchen camera, read on the home laptop. A rise is
a measure, never a verdict on the food (never "fermented enough", "spoiled" or "safe").

A check every 5 minutes (the session's `every_s`, D9): 3 looks 1 s apart, then the stream closes,
for up to 16 hours. Inside his jar only (`jarvis.coach.home.setups.JarSetup`: its box and his
three marks, the bottom, the batter's level when he marked it and the top, in image y):

- **The top line** (`level`, between his top and bottom marks): a look with `sure` under
  `SURE_MIN` is skipped, never guessed. A check's reading is the median of its sure looks.
- **The rise** = (start - top) / (bottom - start), as a whole per cent 0..300, where `start` is the
  batter's top at the session's first sure reading (the batter as it was when he started the
  watch; a jar filled to another height tonight than when he marked it still reads right).
- **Bubble events** (`blobs`) in a band just under the top line, hung from the last full check's
  line (fixed for a check's 3 looks, so they compare like with like): small spots appearing or
  vanishing from one look to the next (`appeared` + `vanished`, at least `EVENT_MIN` a look).
- **The trend:** the rise per hour, least squares over the last 2 hours of readings (`trend`).
  The same frames always give the same trend, to the last digit (no randomness, no clock but the
  looks' own).
- "Your batter has doubled." (Voice on) once the rise reaches his target when it is 100 %, else
  "Your batter is up N %: your target." (never "doubled" for another target). Lightness only, so
  the camera's grey night picture works.

Tally `{rise, bubbles, hours, per_hour}` every hour (`tally_every_s`) and at the end; the morning
brief's kitchen line reads the newest one (`batter_line`, `jarvis.helpers.kitchen.brief`, D14).

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

from jarvis.coach.home import MeasureAsk, Summary
from jarvis.coach.home.kitchen_words import BATTER_DOUBLED, NOT_IN_VIEW

ID = "batter"
TASKS: tuple[str, ...] = ("measure",)
SURE_MIN = 0.5  # a look less sure of the line than this is skipped (plan 4.6)
RISE_MAX = 300  # per cent (the tally's 0..300)
TREND_S = 7200  # the trend: least squares over the last 2 hours
CHECK_SPLIT_S = 30  # looks further apart than this are another check
CHECK_LOOKS = 3
BAND = 0.05  # the bubble band: this much of the frame's height under the top line
BAND_GAP = 0.008  # ... starting this far under it (the line itself is no bubble)
BAND_SIDE = 0.15  # ... and this share in from each side of the jar (its glass is no bubble)
EVENT_MIN = 2  # spots appearing or vanishing in one look that make a bubble event (1: noise)
CHECKING = "Checking the batter every 5 minutes."
NOT_SET_UP = "This jar isn't marked on the home laptop yet."
TARGET = "Your batter is up {n} %: your target."
Box = tuple[float, float, float, float]


@dataclass(frozen=True)
class JarState:
    """One night's watch: numbers only, on the laptop (never a box in a report)."""

    first: int = 0
    last: int = 0
    start: float | None = None  # image y of the batter's top at the first sure reading
    bottom: float | None = None  # his bottom mark
    target: int = 100
    readings: tuple[tuple[int, float], ...] = ()  # (the check's time, the rise %) per check
    check_at: int = 0
    in_check: int = 0  # looks so far in this check
    tops: tuple[float, ...] = ()  # this check's sure top lines
    band: float | None = None  # where the bubble band hangs (the last full check's line)
    top: float | None = None  # the latest sure top line
    fresh: bool = False  # this look gave a sure top line
    seen: bool = True  # this check has given a sure top line
    bubbles: int = 0
    events: int = 0  # bubble events at this look
    set_up: bool = True


def batter_line(rise: int, hours: float) -> str:
    """The plain line: "Batter: up 85 % in 9 hours." (the brief's, D14)."""
    if hours < 1.0:
        return f"Batter: up {rise} % in {max(1, int(hours * 60 + 0.5))} minutes."
    whole = int(hours + 0.5)
    return f"Batter: up {rise} % in {whole} hour{'s' if whole != 1 else ''}."


def trend(readings: Sequence[tuple[int, float]], now: int) -> float:
    """The rise per hour, least squares over the readings of the last `TREND_S` seconds."""
    pts = [(at / 3600.0, rise) for at, rise in readings if at >= now - TREND_S]
    if len(pts) < 2:
        return 0.0
    mx = sum(x for x, _ in pts) / len(pts)
    my = sum(y for _, y in pts) / len(pts)
    sxx = sum((x - mx) ** 2 for x, _ in pts)
    if sxx <= 0:
        return 0.0
    slope = sum((x - mx) * (y - my) for x, y in pts) / sxx
    return round(max(-float(RISE_MAX), min(float(RISE_MAX), slope)), 1)


def _with_reading(s: JarState, at: int, rise: float) -> JarState:
    """The state with one more check's reading (or this check's, made newer)."""
    readings = s.readings
    if readings and readings[-1][0] == s.check_at and at - s.check_at <= CHECK_SPLIT_S:
        readings = readings[:-1]
        at = s.check_at
    return replace(s, readings=(*readings, (at, rise)), last=max(s.last, at), check_at=at)


def _marks(setup: Mapping[str, Any] | None) -> tuple[Box, float, float, float] | None:
    """His jar: (its box, top mark, bottom mark, the level he marked), or None."""
    slot = setup.get("slot") if isinstance(setup, Mapping) else None
    box = slot.get("box") if isinstance(slot, Mapping) else None
    if not isinstance(slot, Mapping) or not isinstance(box, Mapping):
        return None
    try:
        b = (float(box["x"]), float(box["y"]), float(box["w"]), float(box["h"]))
        top, bottom, level = float(slot["top"]), float(slot["bottom"]), float(slot["level"])
    except (KeyError, TypeError, ValueError):
        return None
    if not all(math.isfinite(v) for v in (*b, top, bottom, level)) or not top < bottom:
        return None
    return b, max(top, b[1]), min(bottom, b[1] + b[3]), level


def _target(setup: Mapping[str, Any] | None) -> int:
    session = setup.get("session") if isinstance(setup, Mapping) else None
    t = session.get("target") if isinstance(session, Mapping) else None
    return int(t) if isinstance(t, int) and not isinstance(t, bool) and 50 <= t <= 200 else 100


def _number(regions: Mapping[str, Any], region: str, key: str) -> float | None:
    got = regions.get(region)
    v = got.get(key) if isinstance(got, Mapping) else None
    if not isinstance(v, int | float) or isinstance(v, bool) or not math.isfinite(v):
        return None
    return float(v)


class Batter:
    """The `batter` use case (row 257): the rise, the bubbles and the trend; a measure only."""

    id = ID
    tasks = TASKS
    every_s = 300.0  # a check every 5 minutes; the stream is closed between (D9)
    check_gap_s = 1.0  # its 3 looks 1 s apart (bubbles appear and vanish between them)
    tally_every_s = 3600.0  # a tally every hour, and at the end

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        marks = _marks(setup)
        if marks is None:
            return ()
        (x, _, w, _), top, bottom, level = marks
        asks = [MeasureAsk("jar", "level", (x, top, w, bottom - top))]
        hang = state.band if isinstance(state, JarState) and state.band is not None else level
        y0 = min(max(hang + BAND_GAP, top), bottom)
        y1 = min(y0 + BAND, bottom - BAND_GAP)
        if y1 - y0 >= BAND / 2:
            asks.append(MeasureAsk("bub", "blobs", (x + w * BAND_SIDE, y0, w * (1 - 2 * BAND_SIDE),
                                                    y1 - y0)))  # fmt: skip
        return tuple(asks)

    def on_result(self, result: Mapping[str, Any], state: JarState | None) -> JarState:
        if result.get("task") != "measure":
            return state if isinstance(state, JarState) else JarState()
        at = int(result.get("at") or 0)
        s = state if isinstance(state, JarState) else JarState(first=at, last=at, check_at=at)
        setup = result.get("setup")
        marks = _marks(setup if isinstance(setup, Mapping) else None)
        if marks is None:
            return replace(s, last=max(s.last, at), set_up=False)
        (_, _, _, _), top_mark, bottom, _ = marks
        data = result.get("data")
        regions = data.get("regions") if isinstance(data, Mapping) else None
        regions = regions if isinstance(regions, Mapping) else {}
        new = s.in_check == 0 or at - s.last > CHECK_SPLIT_S
        events = 0
        if not new:
            appeared = _number(regions, "bub", "appeared") or 0.0
            vanished = _number(regions, "bub", "vanished") or 0.0
            events = int(appeared + vanished) if appeared + vanished >= EVENT_MIN else 0
        level, sure = _number(regions, "jar", "level"), _number(regions, "jar", "sure")
        fresh = level is not None and sure is not None and sure >= SURE_MIN
        top = (
            top_mark + (bottom - top_mark) * (1.0 - level) if fresh and level is not None else None
        )
        tops = (*(() if new else s.tops), *((top,) if top is not None else ()))
        s = replace(
            s,
            last=max(s.last, at),
            check_at=at if new else s.check_at,
            in_check=1 if new else s.in_check + 1,
            tops=tops,
            fresh=fresh,
            top=top if top is not None else s.top,
            bubbles=min(10_000, s.bubbles + events),
            events=events,
            bottom=bottom,
            target=_target(setup if isinstance(setup, Mapping) else None),
            set_up=True,
            seen=bool(tops),
        )
        if not tops:
            return s
        line = statistics.median(tops)
        start = s.start if s.start is not None else line
        span = bottom - start
        rise = (start - line) / span * 100.0 if span > 1e-6 else 0.0
        s = replace(s, start=start)
        s = _with_reading(s, at, max(0.0, min(float(RISE_MAX), rise)))
        return replace(s, band=line) if s.in_check >= CHECK_LOOKS else s

    def summary(self, state: JarState | None) -> Summary:
        s = state if isinstance(state, JarState) else None
        if s is None:
            return {"view": [{"kind": "line", "text": CHECKING}], "tally": None}
        if not s.set_up:
            return {"view": [{"kind": "paused", "why": NOT_SET_UP}], "tally": None}
        if not s.readings:
            view: list[dict[str, Any]] = [{"kind": "line", "text": CHECKING}]
            if not s.seen:
                view.insert(0, {"kind": "paused", "why": NOT_IN_VIEW})
            return {"view": view, "tally": None}
        tally = self._tally(s)
        rise, hours = tally["rise"], tally["hours"]
        view = [
            {"kind": "big", "n": rise, "word": "% rise"},
            {"kind": "line", "text": batter_line(rise, hours)},
            {"kind": "big", "n": tally["per_hour"], "word": "% an hour"},
            {"kind": "big", "n": tally["bubbles"], "word": "bubbles"},
        ]
        if not s.seen:
            view.insert(0, {"kind": "paused", "why": NOT_IN_VIEW})
        if rise >= s.target:
            done = BATTER_DOUBLED if s.target == 100 else TARGET.format(n=s.target)
            view.append({"kind": "line", "text": done})
        return {"view": view, "tally": tally}

    @staticmethod
    def _tally(s: JarState) -> dict[str, Any]:
        last = max(s.last, s.readings[-1][0])
        return {
            "started_at": s.first,
            "ended_at": last,
            "rise": int(round(s.readings[-1][1])),
            "bubbles": s.bubbles,
            "hours": round(min(72.0, (last - s.first) / 3600.0), 2),
            "per_hour": trend(s.readings, s.readings[-1][0]),
        }


def make() -> Batter:
    """The registry's factory (`jarvis.coach.home.REGISTRY["batter"]`)."""
    return Batter()


__all__ = [
    "CHECKING",
    "ID",
    "NOT_SET_UP",
    "TARGET",
    "TASKS",
    "Batter",
    "JarState",
    "batter_line",
    "make",
    "trend",
]
