# src/jarvis/coach/home/prep.py
"""R9.1 row 244 (docs/plans/r9-1-kitchen-camera.md v9.1.2 section 4.6; builder G): the visual
ingredient preparation checklist, on the kitchen camera, read on the home laptop.

He picks a saved recipe; the cloud's prep plan (`jarvis.coach.kitchen.prep_plan`) gives its first 8
ingredients prep spots 1..8 (he can change them), and the session the laptop gets carries only
the spot numbers and, for a banana, apple, orange, broccoli or carrot, its COCO label in its spot
(never his recipe's words). Live, 1 look a second, while his session runs.

- **A spot fills:** each prep spot he marked (his bowl) is measured (`mean`) and given the fill
  score of `tiffin` against the empty bowl's look he marked; filled at 8 here (the food is in a
  bowl, so part of the spot is the bowl's rim: semolina in a white bowl scores about 9); a spot
  seen filled on 3 looks in a row ticks (a hand passing over a bowl for a moment does not). A tick
  stays: the bowl may go into the pot. A ticked spot is not measured again.
- **It must have filled while he watched:** each spot's first look in the session (four numbers,
  in memory on the laptop, never sent) is a second empty look: a spot ticks only when it is also
  filled against that one. A light since he marked his spots that no single change explains
  (steel and white bowls washed out differently) then never ticks a bowl; a bowl already filled
  when he starts is his to tick.
- **A whole fruit or vegetable:** its label found by `objects` inside its spot (score >= 0.5) on
  2 of the last 3 looks ticks it too.
- **The light since he marked the spots:** each look, the change that makes the most unticked
  spots look like their empty bowls (at least two, and more than the last one did) is taken out
  before a spot is scored; else the last one is kept. A bowl that just filled is never taken for
  the light.
- **What it says and keeps:** a checklist of the spots by number (`s1`..`s8`: "seen" or
  "waiting"; the console names them from his recipe and shows his own ticks, which always win),
  "5 of 7 seen", and once every spot is seen, "Every prep bowl on your list has been seen.". The
  view changes only when a spot ticks, so it never spends the laptop's view budget on a clock.
  Tally at the session's end: {needed (his spots), seen (ticked by the camera), corrected (0
  here: his ticks and unticks land in the cloud; `fold_answers` adds them), minutes (from the
  first look to the last tick, or to the end when not all were seen)}.

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

from jarvis.coach.home import MeasureAsk, Summary
from jarvis.coach.home.tiffin import (
    EMPTY_AT,
    OBJECT_SCORE,
    PLAIN,
    SEEN,
    Light,
    box_of,
    fill_score,
    fill_verdict,
    inside,
    lab_of,
    ref_of,
)

ID = "prep"
TASKS: tuple[str, ...] = ("objects", "measure")
WAITING = "waiting"
RUN = 3  # a spot seen filled on this many looks in a row ticks
OBJECT_LOOKS, OBJECT_WINDOW = 2, 3  # a thing found on 2 of the last 3 looks ticks
LIGHT_SPOTS = 2  # unticked spots needed to work out the light on a look
FILLED_AT = 8.0  # a spot's fill score this high is a filled bowl (tiffin's compartments: 12)
WATCHING = "Watching your prep bowls."
NOT_SET_UP = "Your prep spots aren't set up on the home laptop yet."
ALL_SEEN = "Every prep bowl on your list has been seen."


@dataclass(frozen=True)
class State:
    started: int
    last: int
    set_up: bool
    spots: tuple[int, ...] = ()  # his spots on this plan (the session's), in order
    ticked: tuple[tuple[int, int], ...] = ()  # (spot, when it ticked)
    runs: tuple[tuple[int, int], ...] = ()  # (spot, looks in a row seen filled)
    found: tuple[frozenset[int], ...] = ()  # the last looks' spots whose thing objects found
    pending: frozenset[int] = frozenset()  # found on the look not yet measured
    light: Light = PLAIN
    done_at: int | None = None
    start: tuple[tuple[int, tuple[float, float, float, float]], ...] = ()  # each spot's first look

    @property
    def seen(self) -> frozenset[int]:
        return frozenset(s for s, _ in self.ticked)


def _num(v: object) -> float | None:
    ok = isinstance(v, int | float) and not isinstance(v, bool)
    return float(v) if ok else None  # type: ignore[arg-type]


def _setup(result: Mapping[str, Any]) -> tuple[Mapping[str, Any], Mapping[str, Any] | None]:
    setup = result.get("setup")
    setup = setup if isinstance(setup, Mapping) else {}
    session = setup.get("session") if isinstance(setup.get("session"), Mapping) else {}
    slot = setup.get("slot")
    prep = slot if isinstance(slot, Mapping) and slot.get("kind") == "prep" else None
    return session, prep  # type: ignore[return-value]


def _spot(slot: Mapping[str, Any], n: int) -> Mapping[str, Any] | None:
    spots = slot.get("spots")
    if not isinstance(spots, list | tuple) or not 1 <= n <= len(spots):
        return None
    got = spots[n - 1]
    return got if isinstance(got, Mapping) else None


def _spots(session: Mapping[str, Any]) -> tuple[int, ...]:
    return tuple(n for n in session.get("spots") or () if isinstance(n, int) and n > 0)


def _found(result: Mapping[str, Any], session: Mapping[str, Any],
           slot: Mapping[str, Any]) -> frozenset[int]:  # fmt: skip
    data = result.get("data") if isinstance(result.get("data"), Mapping) else {}
    things = [t for t in (data or {}).get("objects") or () if isinstance(t, Mapping)]
    out: set[int] = set()
    for want in session.get("things") or ():
        spot = want.get("spot") if isinstance(want, Mapping) else None
        part = _spot(slot, spot) if isinstance(spot, int) else None
        box = box_of(part.get("box")) if part else None
        if box is None:
            continue
        for t in things:
            good = (_num(t.get("score")) or 0.0) >= OBJECT_SCORE
            if good and t.get("label") == want.get("label") and inside(t, box):
                out.add(spot)  # type: ignore[arg-type]
    return frozenset(out)


def light_of(regions: Mapping[str, Any], slot: Mapping[str, Any], spots: Sequence[int],
             last: Light) -> Light:  # fmt: skip
    """The light that makes the most of these spots (the unticked) look like their empty bowls:
    each spot's own change is a candidate; one replaces `last` only when it explains at least two
    spots and more than `last` does (a bowl that just filled never passes as the light)."""
    looks = []
    for n in spots:
        part = _spot(slot, n)
        looks.append((regions.get(f"s{n}"), part.get("empty") if part else None))

    def empties(light: Light) -> int:
        return sum(
            (s := fill_score(mean, empty, light)) is not None and s <= EMPTY_AT
            for mean, empty in looks
        )

    best, score = last, empties(last)
    for mean, empty in looks:
        now, then = lab_of(mean), ref_of(empty)
        light = Light.of(now[0], then[0]) if now is not None and then is not None else None
        if light is not None and (n := empties(light)) >= LIGHT_SPOTS and n > score:
            best, score = light, n
    return best


def _look(st: State, regions: Mapping[str, Any], slot: Mapping[str, Any], at: int) -> State:
    seen = st.seen
    waiting = [n for n in st.spots if n not in seen]
    light = light_of(regions, slot, waiting, st.light)
    runs = dict(st.runs)
    found = (*st.found, st.pending)[-OBJECT_WINDOW:]
    ticked = list(st.ticked)
    start = dict(st.start)
    for n in waiting:
        part = _spot(slot, n)
        mean, empty = regions.get(f"s{n}"), part.get("empty") if part else None
        now = lab_of(mean)
        if now is not None and n not in start:
            start[n] = (*now[0], now[1])  # its first look in this session: four numbers
        first = start.get(n)
        filled = part is not None and fill_verdict(mean, empty, light, filled_at=FILLED_AT) == SEEN
        if filled and first is not None:  # it must also have changed since he started
            then = {"lab": first[:3], "spread": first[3]}
            filled = (fill_score(mean, then) or 0.0) >= FILLED_AT
        runs[n] = runs.get(n, 0) + 1 if filled else 0
        by_objects = sum(n in f for f in found) >= OBJECT_LOOKS
        if runs[n] >= RUN or by_objects:
            ticked.append((n, at))
    done = st.done_at
    if done is None and st.spots and len({s for s, _ in ticked}) == len(set(st.spots)):
        done = at
    return replace(st, light=light, runs=tuple(sorted(runs.items())), found=found,
                   ticked=tuple(ticked), pending=frozenset(), last=at, done_at=done,
                   start=tuple(sorted(start.items())))  # fmt: skip


class Prep:
    """The `prep` use case (row 244): his prep bowls tick as they fill."""

    id = ID
    tasks = TASKS

    def on_result(self, result: Mapping[str, Any], state: Any) -> Any:
        at = int(_num(result.get("at")) or 0)
        session, slot = _setup(result)
        st = state if isinstance(state, State) else State(at, at, slot is not None)
        if slot is None:
            return replace(st, last=at)
        st = replace(st, spots=_spots(session) or st.spots)
        if result.get("task") == "objects":
            return replace(st, pending=st.pending | _found(result, session, slot), last=at)
        if result.get("task") != "measure":
            return st
        data = result.get("data") if isinstance(result.get("data"), Mapping) else {}
        regions = (data or {}).get("regions")
        return _look(st, regions if isinstance(regions, Mapping) else {}, slot, at)

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        session, slot = _setup({"setup": setup}) if isinstance(setup, Mapping) else ({}, None)
        if slot is None:
            return ()
        seen = state.seen if isinstance(state, State) else frozenset()
        asks = []
        for n in _spots(session):
            part = _spot(slot, n)
            box = box_of(part.get("box")) if part else None
            if box is not None and n not in seen:  # a ticked spot is never looked at again
                asks.append(MeasureAsk(f"s{n}", "mean", box))
        return tuple(asks)

    def summary(self, state: Any) -> Summary:
        if not isinstance(state, State):
            return {"view": [{"kind": "line", "text": WATCHING}], "tally": None}
        if not state.set_up:
            return {"view": [{"kind": "paused", "why": NOT_SET_UP}], "tally": None}
        seen = state.seen
        marks = {f"s{n}": SEEN if n in seen else WAITING for n in state.spots}
        view: list[dict[str, Any]] = [
            {"kind": "checklist", **marks},
            {"kind": "big", "n": len(seen), "word": f"of {len(state.spots)} seen"},
        ]
        if state.done_at is not None:
            view.append({"kind": "line", "text": ALL_SEEN})
        return {"view": view, "tally": _tally(state)}


def _tally(state: State) -> dict[str, Any]:
    end = state.done_at if state.done_at is not None else state.last
    end = max(state.started, end)
    return {
        "started_at": state.started,
        "ended_at": end,
        "needed": len(state.spots),
        "seen": len(state.seen),
        "corrected": 0,  # his ticks and unticks land in the cloud (`fold_answers`)
        "minutes": round((end - state.started) / 60.0, 2),
    }


def fold_answers(tally: Mapping[str, Any], ticks: int, unticks: int) -> dict[str, Any]:
    """The kept tally with his own ticks and unticks in the console (the cloud counts them): each
    is a correction, and a bowl he unticked is not one the camera saw."""
    ticks, unticks = max(0, int(ticks)), max(0, int(unticks))
    seen = max(0, int(tally.get("seen", 0)) - unticks)
    return {**tally, "seen": seen, "corrected": int(tally.get("corrected", 0)) + ticks + unticks}


def make() -> Prep:
    """The registry's factory (`jarvis.coach.home.REGISTRY["prep"]`)."""
    return Prep()


__all__ = [
    "ALL_SEEN",
    "FILLED_AT",
    "ID",
    "NOT_SET_UP",
    "RUN",
    "TASKS",
    "WAITING",
    "WATCHING",
    "Prep",
    "State",
    "fold_answers",
    "light_of",
    "make",
]
