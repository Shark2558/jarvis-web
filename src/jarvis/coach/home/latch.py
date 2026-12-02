# src/jarvis/coach/home/latch.py
"""R9.1 row 259 (docs/plans/r9-1-kitchen-camera.md v9.1.2 section 4.6; builder G): the tiffin
lid-latch check, on the kitchen camera, read on the home laptop.

A check on his tap (the session's `once`: 3 looks, its tally, the end) on a box slot whose clips
he marked on the laptop's own page: each clip on a still with every clip shut, then (optional) on
one with them open, so each has a shut look and an open look (reference numbers, never pixels).

- **Each clip, each look:** its mean Lab (`mean`) and its edges (`edges`: strength and an 8-bin
  direction histogram: a shut lever lies flat, an open one stands up with a shadow). Its distance
  to a look = ΔE / 6 + half of |strength change| / a quarter of the clip's stronger look + half
  of the histograms' difference (half the summed gaps) / 0.15. The colour counts most: blur,
  steam on the lens and sensor noise move the edges far more than a mean.
- **Shut** when d(shut) <= 0.6 x d(open) AND d(shut) <= 0.8 (close to its shut look: a half-shut
  clip is near neither); **open** when d(open) <= 0.6 x d(shut) and d(open) <= 2; without an open
  look, open when d(shut) >= 2.5; **else unsure** ("Please look at clip 3."; his answer is the
  cloud's). The majority of the 3 looks; never a guess.
- **What changed since he marked them:** the light (lightness scaled, a colour cast) and the
  edges' common strength (blur or a fogged lens dims them all), taken as the change that
  explains the most clips (each clip's shut or open look against it now), when it explains at
  least two and more than no change does; a lone clip is never explained away.
- **What it says and keeps:** one `checklist` widget per clip ({item: `k1`..`k6`, state: "ok"
  shut, "warn" open, "wait" unsure}, builder E's reading; the clips that need him first), then "3
  of 4 shut", "Clip 2 looks open.". Tally {clips, open, unsure, asked}: `asked` is
  True when he was asked about a clip (the human verification rate). Nothing of a region.

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

from jarvis.coach.home import MeasureAsk, Summary
from jarvis.coach.home.kitchen_words import LOOK_AT_CLIP
from jarvis.coach.home.report import CHECK_LOOKS
from jarvis.coach.home.tiffin import (
    NOT_SET_UP,
    PLAIN,
    UNSURE,
    Light,
    box_of,
    lab_of,
    places_view,
    ref_of,
)

ID = "latch"
TASKS: tuple[str, ...] = ("measure",)
SHUT, OPEN = "shut", "open"
STATE = {SHUT: "ok", OPEN: "warn", UNSURE: "wait"}  # a clip's state in the console's widget
RATIO = 0.6  # the plan's rule: one look at most 0.6 x as far as the other
NEAR = 0.8  # shut only this close to its shut look
OPEN_NEAR = 2.0  # open only this close to its open look
FAR = 2.5  # without an open look: this far from shut is open
LAB_UNIT = 6.0  # ΔE that counts as one
HIST_UNIT = 0.15  # half the summed histogram gaps that count as one
STRENGTH_SHARE, STRENGTH_FLOOR = 0.25, 2.0  # a quarter of the clip's stronger look (at least 2)
EDGE_WEIGHT = 0.5  # the edges' two terms count half as much as the colour
SCALE = (0.3, 3.0)  # the edges' common strength may have changed this much (blur, steam)
MIN_FIT = 2  # a light change must explain at least this many clips
BINS = 8
CHECKING = "Checking the clips."
NO_CLIPS = "No clips are marked for this box yet."
CLIP_OPEN = "Clip {n} looks open."


@dataclass(frozen=True)
class Seen:
    """One clip on one look: its mean Lab, and its edges (when measured)."""

    lab: tuple[float, float, float]
    strength: float | None
    hist: tuple[float, ...]


@dataclass(frozen=True)
class Clip:
    """One clip's two looks from his set-up (the open one may be missing)."""

    shut: Mapping[str, Any]
    open: Mapping[str, Any] | None
    unit: float  # its strength unit


def _num(v: object) -> float | None:
    ok = isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v)
    return float(v) if ok else None  # type: ignore[arg-type]


def _hist(raw: object) -> tuple[float, ...]:
    if not isinstance(raw, list | tuple) or len(raw) != BINS:
        return ()
    got = [_num(v) for v in raw]
    return tuple(float(v) for v in got) if all(v is not None for v in got) else ()  # type: ignore[arg-type]


def seen_of(mean: object, edges: object) -> Seen | None:
    m = lab_of(mean)
    if m is None:
        return None
    e = edges if isinstance(edges, Mapping) else {}
    return Seen(m[0], _num(e.get("strength")), _hist(e.get("hist")))


@dataclass(frozen=True)
class Change:
    """What changed since he marked the clips: the light, and the edges' common strength."""

    light: Light = PLAIN
    scale: float = 1.0


SAME = Change()


def distance(now: Seen, ref: Mapping[str, Any], unit: float, change: Change = SAME) -> float | None:
    """How far a clip now is from one of its looks (0: the same), the change taken out."""
    then = ref_of(ref)
    if then is None:
        return None
    d = math.dist(change.light.undo(now.lab), then[0]) / LAB_UNIT
    strength = _num(ref.get("strength"))
    if now.strength is not None and strength is not None:
        d += EDGE_WEIGHT * abs(now.strength / change.scale - strength) / unit
    hist = _hist(ref.get("hist"))
    if now.hist and hist:
        gap = sum(abs(a - b) for a, b in zip(now.hist, hist, strict=True)) / 2
        d += EDGE_WEIGHT * gap / HIST_UNIT
    return d


def change_of(now: Seen, ref: Mapping[str, Any]) -> Change | None:
    """The change that makes `ref` look like `now`, or None (no kitchen light does that)."""
    then = ref_of(ref)
    light = Light.of(now.lab, then[0]) if then is not None else None
    if light is None:
        return None
    strength = _num(ref.get("strength"))
    if now.strength is None or not strength or now.strength <= 0:
        return Change(light)
    scale = now.strength / strength
    return Change(light, scale) if SCALE[0] <= scale <= SCALE[1] else None


def clip_verdict(d_shut: float | None, d_open: float | None) -> str:
    """SHUT, OPEN or UNSURE from the distances to the clip's shut and open looks."""
    if d_shut is None:
        return UNSURE
    if d_open is None:
        return SHUT if d_shut <= NEAR else OPEN if d_shut >= FAR else UNSURE
    if d_shut <= NEAR and d_shut <= RATIO * d_open:
        return SHUT
    if d_open <= OPEN_NEAR and d_open <= RATIO * d_shut:
        return OPEN
    return UNSURE


def _clips(slot: Mapping[str, Any]) -> list[Clip | None]:
    out: list[Clip | None] = []
    for c in slot.get("clips") or ():
        shut = c.get("shut") if isinstance(c, Mapping) else None
        if not isinstance(shut, Mapping) or ref_of(shut) is None:
            out.append(None)
            continue
        opened = c.get("open") if isinstance(c.get("open"), Mapping) else None
        strongest = max(
            _num(shut.get("strength")) or 0.0, _num((opened or {}).get("strength")) or 0.0
        )
        out.append(Clip(shut, opened, max(STRENGTH_SHARE * strongest, STRENGTH_FLOOR)))
    return out


def _d(now: Seen, clip: Clip, change: Change) -> tuple[float | None, float | None]:
    return (
        distance(now, clip.shut, clip.unit, change),
        distance(now, clip.open, clip.unit, change) if clip.open is not None else None,
    )


def best_change(pairs: Sequence[tuple[Seen, Clip]]) -> Change:
    """The change that explains the most clips (one of their looks within NEAR), when it
    explains at least MIN_FIT and more than no change does; else no change."""

    def fits(change: Change) -> int:
        return sum(
            any(d is not None and d <= NEAR for d in _d(now, clip, change)) for now, clip in pairs
        )

    best, score = SAME, fits(SAME)
    for now, clip in pairs:
        for ref in (clip.shut, clip.open):
            change = change_of(now, ref) if ref is not None else None
            if change is None:
                continue
            n = fits(change)
            if n >= MIN_FIT and n > score:
                best, score = change, n
    return best


@dataclass(frozen=True)
class State:
    started: int
    last: int
    clips: int  # how many clips this box has marked (-1: the box isn't set up)
    looks: tuple[tuple[str, ...], ...] = ()  # each look: each clip's verdict


def _setup(result: Mapping[str, Any]) -> Mapping[str, Any] | None:
    setup = result.get("setup")
    slot = setup.get("slot") if isinstance(setup, Mapping) else None
    return slot if isinstance(slot, Mapping) and slot.get("kind") == "box" else None


def _look(regions: Mapping[str, Any], slot: Mapping[str, Any]) -> tuple[str, ...]:
    clips = _clips(slot)
    now = [seen_of(regions.get(f"k{i}"), regions.get(f"k{i}e")) for i in range(1, len(clips) + 1)]
    pairs = [(s, c) for s, c in zip(now, clips, strict=True) if s is not None and c is not None]
    change = best_change(pairs)
    return tuple(
        UNSURE if s is None or c is None else clip_verdict(*_d(s, c, change))
        for s, c in zip(now, clips, strict=True)
    )


def _majority(votes: Sequence[str]) -> str:
    for v in (SHUT, OPEN):
        if votes and votes.count(v) * 2 > len(votes):
            return v
    return UNSURE


class Latch:
    """The `latch` use case (row 259): a check of the box's marked clips on his tap."""

    id = ID
    tasks = TASKS
    once = True  # a check on his tap: 3 looks, its tally, the end (D6)

    def on_result(self, result: Mapping[str, Any], state: Any) -> Any:
        at = int(_num(result.get("at")) or 0)
        slot = _setup(result)
        if not isinstance(state, State):
            state = State(at, at, len(_clips(slot)) if slot is not None else -1)
        if slot is None or result.get("task") != "measure":
            return replace(state, last=at)
        data = result.get("data") if isinstance(result.get("data"), Mapping) else {}
        regions = (data or {}).get("regions")
        look = _look(regions if isinstance(regions, Mapping) else {}, slot)
        return replace(state, looks=(*state.looks, look), last=at)

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        slot = _setup({"setup": setup}) if isinstance(setup, Mapping) else None
        if slot is None:
            return ()
        asks: list[MeasureAsk] = []
        for i, c in enumerate(slot.get("clips") or (), start=1):
            box = box_of(c.get("box")) if isinstance(c, Mapping) else None
            if box is not None:
                asks += [MeasureAsk(f"k{i}", "mean", box), MeasureAsk(f"k{i}e", "edges", box)]
        return tuple(asks)

    def summary(self, state: Any) -> Summary:
        if isinstance(state, State) and state.clips < 0:
            return {"view": [{"kind": "paused", "why": NOT_SET_UP}], "tally": _tally(state, [])}
        if isinstance(state, State) and state.clips == 0:
            return {"view": [{"kind": "paused", "why": NO_CLIPS}], "tally": _tally(state, [])}
        if not isinstance(state, State) or len(state.looks) < CHECK_LOOKS:
            return {"view": [{"kind": "line", "text": CHECKING}], "tally": None}
        marks = [_majority([look[i] for look in state.looks]) for i in range(state.clips)]
        return {"view": _view(marks), "tally": _tally(state, marks)}


def _view(marks: Sequence[str]) -> list[dict[str, Any]]:
    extra: list[dict[str, Any]] = [
        {"kind": "big", "n": marks.count(SHUT), "word": f"of {len(marks)} shut"}
    ]
    for i, m in enumerate(marks, start=1):
        if m == OPEN:
            extra.append({"kind": "line", "text": CLIP_OPEN.format(n=i)})
        elif m == UNSURE:
            extra.append({"kind": "line", "text": LOOK_AT_CLIP.format(n=i)})
    states = {f"k{i}": STATE[m] for i, m in enumerate(marks, start=1)}
    return places_view(states, extra)


def _tally(state: State, marks: Sequence[str]) -> dict[str, Any]:
    unsure = list(marks).count(UNSURE)
    return {
        "started_at": state.started,
        "ended_at": max(state.started, state.last),
        "clips": max(0, state.clips),
        "open": list(marks).count(OPEN),
        "unsure": unsure,
        "asked": unsure > 0,
    }


def make() -> Latch:
    """The registry's factory (`jarvis.coach.home.REGISTRY["latch"]`)."""
    return Latch()


__all__ = [
    "CHECKING",
    "CLIP_OPEN",
    "FAR",
    "ID",
    "NEAR",
    "NO_CLIPS",
    "OPEN",
    "RATIO",
    "SHUT",
    "TASKS",
    "UNSURE",
    "SAME",
    "Change",
    "Latch",
    "State",
    "best_change",
    "change_of",
    "clip_verdict",
    "distance",
    "make",
    "seen_of",
]
