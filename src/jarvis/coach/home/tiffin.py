# src/jarvis/coach/home/tiffin.py
"""R9.1 row 243 (docs/plans/r9-1-kitchen-camera.md v9.1.2 section 4.6, D10; builder G): the tiffin
or lunchbox packing check, on the kitchen camera, read on the home laptop.

A check on his tap (the session's `once`: 3 looks about 0.7 s apart, then its tally and the end),
with a list tied to a box slot he marked on the laptop's own page (the box empty and open on its
spot: its outline, up to 8 compartments and 4 spots beside it, each with its empty look).

- **Is the box on its spot?** The box's own ring (the strips of its outline outside the
  compartments) is measured on every look. Off its spot, the ring shows counter on one side and
  food or steel on another, so its strips disagree: "Put the box on its spot." and no verdict
  (every place kept as unsure, so a check that couldn't judge is never a complete box).
- **The light since he marked it.** The ring's look then is worked out from the outline's and the
  compartments' empty looks (`ring_ref`: a mean is an area-weighted mean); the change from it to
  the ring now is the light's change (`Light`: lightness scaled, colour shifted), taken out of
  every place before it is compared. A change no kitchen light makes is the box moved.
- **Each place on his list** (a compartment, a spot beside the box): fill score = ΔE(its mean
  Lab, its empty look) + 0.5 x |its grey spread - the empty one's|; **filled >= 12, empty <= 6,
  unsure between**; a washed-out (or very dark) place is judged by its grain alone, else unsure;
  the majority of the 3 looks. A spoon, fork, bottle or fruit beside the box (the session's
  `things`) counts when `objects` finds it inside that spot with a score >= 0.5 in 2 of the 3
  looks, else by its fill score. D10: it checks that each place holds something, never what.
- **What it says and keeps.** One `checklist` widget per place by number ({item: `c1`..`c8` or
  `b1`..`b4`, state: "ok" seen, "warn" looks empty, "wait" unsure}: builder E's cards name them
  from his list; the places that need him first, at most 8 widgets in a view), then "3 of 4
  seen", "Compartment 2 looks empty.", "Please look at compartment 2." while there is room.
  Tally {items, missing, unsure, confirmed}: `confirmed` is his Confirm in the console, so the
  laptop keeps it False. Nothing of a region, a box or a frame.

`Light`, `fill_score`, `fill_verdict` and `majority` are shared with `prep` (row 244).

Kit-safe: the standard library and Pydantic only (NumPy only inside `measure.py`).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

from jarvis.coach.home import MeasureAsk, Summary
from jarvis.coach.home.kitchen_words import (
    LOOK_AT_COMPARTMENT,
    LOOK_AT_SPOT,
    LOOKS_EMPTY,
    PUT_THE_BOX,
)
from jarvis.coach.home.report import CHECK_LOOKS

ID = "tiffin"
TASKS: tuple[str, ...] = ("objects", "measure")
SEEN, EMPTY, UNSURE = "seen", "empty", "unsure"
STATE = {SEEN: "ok", EMPTY: "warn", UNSURE: "wait"}  # a place's state in the console's widget
MAX_VIEW = 8  # jarvis.home.ports.MAX_VIEW: widgets in one view
FILLED_AT = 12.0  # a fill score this high: the place holds something
EMPTY_AT = 6.0  # this low: it looks empty; between the two: unsure, he is asked
SPREAD_WEIGHT = 0.5
GLARE_L = 96.0  # a place this light is washed out: only its grain can tell (or it is unsure)
DARK_L = 6.0  # a place this dark: the same
GRAIN_AT = 6.0  # the grain's change that says "something is there" in a washed-out place
OBJECT_SCORE = 0.5  # objects: a thing found with at least this score...
OBJECT_LOOKS = 2  # ...in at least 2 of the check's 3 looks
STRIP_DE = 10.0  # the ring's strips this far apart (ΔE): the box is off its spot
LIGHT_K = (0.6, 1.5)  # lightness (L + 16) scaled by more than this: no kitchen light, the box
LIGHT_AB = 20.0  # moved; nor a colour cast this strong
RING_MIN = 0.08  # the ring's share of the outline needed to work out its empty look
STRIP_PX = 3.0  # a ring strip thinner than this (pixels, after its margin) is not asked
MARGIN_PX = 1.5  # each ring strip keeps this far from the outline's edge and the compartments
FRAME = (640, 360)
CHECKING = "Checking the tiffin."
NOT_SET_UP = "This box isn't set up on the home laptop yet."
SPOT_EMPTY = "Spot {n} beside the box looks empty."
CHECKING_LINE: dict[str, Any] = {"kind": "line", "text": CHECKING}
Box = tuple[float, float, float, float]
Lab = tuple[float, float, float]


# ---- shared with prep: the light, the fill score, the votes --------------------------------------
@dataclass(frozen=True)
class Light:
    """The light's change since he marked his set-up: lightness (L + 16) scaled by `k`, then a
    colour cast (`da`, `db`). `undo` takes it out of a mean measured now."""

    k: float = 1.0
    da: float = 0.0
    db: float = 0.0

    @classmethod
    def of(cls, now: Lab, then: Lab) -> Light | None:
        """The change that turns `then` into `now`; None when no kitchen light changes that much."""
        if then[0] + 16.0 <= 1.0 or now[0] + 16.0 <= 1.0:
            return None
        k = (now[0] + 16.0) / (then[0] + 16.0)
        da, db = now[1] / k - then[1], now[2] / k - then[2]
        if not LIGHT_K[0] <= k <= LIGHT_K[1] or abs(da) > LIGHT_AB or abs(db) > LIGHT_AB:
            return None
        return cls(k, da, db)

    def undo(self, lab: Lab) -> Lab:
        return (
            (lab[0] + 16.0) / self.k - 16.0,
            lab[1] / self.k - self.da,
            lab[2] / self.k - self.db,
        )


PLAIN = Light()


def _num(v: object) -> float | None:
    ok = isinstance(v, int | float) and not isinstance(v, bool) and math.isfinite(v)
    return float(v) if ok else None  # type: ignore[arg-type]


def lab_of(mean: object) -> tuple[Lab, float] | None:
    """A `mean` region's numbers (l, a, b, spread), else None."""
    if not isinstance(mean, Mapping):
        return None
    got = [_num(mean.get(k)) for k in ("l", "a", "b", "spread")]
    if any(v is None for v in got):
        return None
    lit, a, b, spread = (float(v) for v in got)  # type: ignore[arg-type]
    return (lit, a, b), spread


def ref_of(ref: object) -> tuple[Lab, float] | None:
    """A set-up reference (`setups.Ref` as plain data): its Lab and spread, else None."""
    if not isinstance(ref, Mapping):
        return None
    lab = ref.get("lab")
    if not isinstance(lab, list | tuple) or len(lab) != 3:
        return None
    got = [_num(v) for v in (*lab, ref.get("spread", 0.0))]
    if any(v is None for v in got):
        return None
    lit, a, b, spread = (float(v) for v in got)  # type: ignore[arg-type]
    return (lit, a, b), spread


def fill_score(mean: object, ref: object, light: Light = PLAIN) -> float | None:
    """ΔE(the mean now, the light taken out; the empty look) + 0.5 x the spread's change."""
    now, then = lab_of(mean), ref_of(ref)
    if now is None or then is None:
        return None
    lab, spread = light.undo(now[0]), now[1] / light.k
    return math.dist(lab, then[0]) + SPREAD_WEIGHT * abs(spread - then[1])


def fill_verdict(mean: object, ref: object, light: Light = PLAIN, *,
                 filled_at: float = FILLED_AT) -> str:  # fmt: skip
    """SEEN, EMPTY or UNSURE for one place on one look (never a guess)."""
    now, then = lab_of(mean), ref_of(ref)
    if now is None or then is None:
        return UNSURE
    if now[0][0] >= GLARE_L or now[0][0] <= DARK_L:  # washed out or dark: its grain alone
        return SEEN if abs(now[1] / light.k - then[1]) >= GRAIN_AT else UNSURE
    score = fill_score(mean, ref, light)
    if score is None:
        return UNSURE
    return SEEN if score >= filled_at else EMPTY if score <= EMPTY_AT else UNSURE


def majority(votes: Sequence[str]) -> str:
    """The verdict more than half the looks gave, else UNSURE."""
    for v in (SEEN, EMPTY):
        if votes and votes.count(v) * 2 > len(votes):
            return v
    return UNSURE


def box_of(raw: object) -> Box | None:
    """A set-up box ({x, y, w, h} in 0..1 of the frame), else None."""
    if not isinstance(raw, Mapping):
        return None
    got = [_num(raw.get(k)) for k in ("x", "y", "w", "h")]
    if any(v is None for v in got):
        return None
    x, y, w, h = (float(v) for v in got)  # type: ignore[arg-type]
    return (x, y, w, h) if w > 0 and h > 0 else None


def inside(thing: Mapping[str, Any], box: Box) -> bool:
    """An object's box centre is inside `box`."""
    b = box_of(thing.get("box"))
    if b is None:
        return False
    cx, cy = b[0] + b[2] / 2, b[1] + b[3] / 2
    return box[0] <= cx <= box[0] + box[2] and box[1] <= cy <= box[1] + box[3]


# ---- the box's ring: on its spot, and the light -------------------------------------------------
def _frame(slot: Mapping[str, Any]) -> tuple[float, float]:
    f = slot.get("frame")
    ok = isinstance(f, list | tuple) and len(f) == 2 and all(_num(v) for v in f)
    return (float(f[0]), float(f[1])) if ok else FRAME  # type: ignore[index]


def _parts(slot: Mapping[str, Any], key: str) -> list[Mapping[str, Any]]:
    got = slot.get(key)
    return [p for p in got if isinstance(p, Mapping)] if isinstance(got, list | tuple) else []


def ring_strips(slot: Mapping[str, Any]) -> list[tuple[str, Box]]:
    """The box's ring as up to four strips (r1 top, r2 right, r3 bottom, r4 left): the outline
    outside its compartments, a margin in from each edge, each thick enough to measure."""
    outline = box_of((slot.get("outline") or {}).get("box"))
    comps = [b for p in _parts(slot, "compartments") if (b := box_of(p.get("box")))]
    if outline is None or not comps:
        return []
    fw, fh = _frame(slot)
    mx, my = MARGIN_PX / fw, MARGIN_PX / fh
    x, y, w, h = outline
    left = min(c[0] for c in comps) - x
    top = min(c[1] for c in comps) - y
    right = x + w - max(c[0] + c[2] for c in comps)
    bottom = y + h - max(c[1] + c[3] for c in comps)
    mid_y, mid_h = y + top + my, h - top - bottom - 2 * my
    strips = [
        ("r1", (x + mx, y + my, w - 2 * mx, top - 2 * my)),
        ("r2", (x + w - right + mx, mid_y, right - 2 * mx, mid_h)),
        ("r3", (x + mx, y + h - bottom + my, w - 2 * mx, bottom - 2 * my)),
        ("r4", (x + mx, mid_y, left - 2 * mx, mid_h)),
    ]
    return [
        (name, (round(bx, 6), round(by, 6), round(bw, 6), round(bh, 6)))
        for name, (bx, by, bw, bh) in strips
        if bw * fw >= STRIP_PX and bh * fh >= STRIP_PX and bx >= 0 and by >= 0
        and bx + bw <= 1 and by + bh <= 1
    ]  # fmt: skip


def ring_ref(slot: Mapping[str, Any]) -> Lab | None:
    """The ring's look when he marked the box: the outline's empty look without its compartments'
    (a region's mean Lab is the area-weighted mean of its parts'), or None."""
    outline = slot.get("outline") or {}
    box, empty = box_of(outline.get("box")), ref_of(outline.get("empty"))
    areas: list[float] = []
    labs: list[Lab] = []
    for p in _parts(slot, "compartments"):
        b, r = box_of(p.get("box")), ref_of(p.get("empty"))
        if b is None or r is None:
            return None  # a compartment without its empty look: the ring can't be worked out
        areas.append(b[2] * b[3])
        labs.append(r[0])
    if box is None or empty is None or not labs:
        return None
    whole = box[2] * box[3]
    ring = whole - sum(areas)
    if ring < RING_MIN * whole:
        return None
    lab = [
        (whole * empty[0][i] - sum(a * c[i] for a, c in zip(areas, labs, strict=True))) / ring
        for i in range(3)
    ]
    return (lab[0], lab[1], lab[2]) if 0.0 <= lab[0] <= 100.0 else None


def where(regions: Mapping[str, Any], slot: Mapping[str, Any]) -> tuple[bool | None, Light]:
    """(on its spot? None when the ring wasn't measured; the light's change)."""
    strips = [(lab_of(regions.get(n)), b[2] * b[3]) for n, b in ring_strips(slot)]
    seen = [(m[0], a) for m, a in strips if m is not None]
    if not seen:
        return None, PLAIN
    total = sum(a for _, a in seen)
    now = tuple(sum(lab[i] * a for lab, a in seen) / total for i in range(3))
    ring_now = (now[0], now[1], now[2])
    if max(math.dist(lab, ring_now) for lab, _ in seen) > STRIP_DE:
        return False, PLAIN  # the strips disagree: counter on one side, food on another
    then = ring_ref(slot)
    if then is None:
        return True, PLAIN
    light = Light.of(ring_now, then)
    return (False, PLAIN) if light is None else (True, light)


# ---- the rule ------------------------------------------------------------------------------------
@dataclass(frozen=True)
class _Look:
    on_spot: bool | None
    marks: tuple[tuple[str, str], ...]  # (place, verdict)
    found: frozenset[str]  # the beside spots ("b2") whose thing `objects` found on this look


@dataclass(frozen=True)
class State:
    started: int
    last: int
    places: tuple[str, ...]  # his list's places on this box, "c1".."c8" then "b1".."b4"
    set_up: bool
    looks: tuple[_Look, ...] = ()
    pending: frozenset[str] = frozenset()  # found by `objects` on the look not yet measured


def _places(session: Mapping[str, Any]) -> tuple[str, ...]:
    comps = [f"c{n}" for n in session.get("compartments") or () if isinstance(n, int)]
    return (*comps, *(f"b{n}" for n in session.get("beside") or () if isinstance(n, int)))


def _part(slot: Mapping[str, Any], place: str) -> Mapping[str, Any] | None:
    parts = _parts(slot, "compartments" if place[0] == "c" else "beside")
    n = int(place[1:])
    return parts[n - 1] if 1 <= n <= len(parts) else None


def _setup(result: Mapping[str, Any]) -> tuple[Mapping[str, Any], Mapping[str, Any] | None]:
    setup = result.get("setup")
    setup = setup if isinstance(setup, Mapping) else {}
    session = setup.get("session") if isinstance(setup.get("session"), Mapping) else {}
    slot = setup.get("slot")
    box = slot if isinstance(slot, Mapping) and slot.get("kind") == "box" else None
    return session, box  # type: ignore[return-value]


def _found(result: Mapping[str, Any], session: Mapping[str, Any],
           slot: Mapping[str, Any]) -> frozenset[str]:  # fmt: skip
    data = result.get("data") if isinstance(result.get("data"), Mapping) else {}
    things = [t for t in (data or {}).get("objects") or () if isinstance(t, Mapping)]
    out: set[str] = set()
    for want in session.get("things") or ():
        spot = want.get("spot") if isinstance(want, Mapping) else None
        part = _part(slot, f"b{spot}") if isinstance(spot, int) else None
        box = box_of(part.get("box")) if part else None
        if box is None:
            continue
        for t in things:
            score = _num(t.get("score"))
            if (
                t.get("label") == want.get("label")
                and (score or 0) >= OBJECT_SCORE
                and inside(t, box)
            ):
                out.add(f"b{spot}")
    return frozenset(out)


def _look(regions: Mapping[str, Any], st: State, slot: Mapping[str, Any]) -> _Look:
    on_spot, light = where(regions, slot)
    if on_spot is False:
        return _Look(False, (), st.pending)
    marks = []
    for place in st.places:
        part = _part(slot, place)
        mark = fill_verdict(regions.get(place), part.get("empty"), light) if part else UNSURE
        marks.append((place, mark))
    return _Look(on_spot, tuple(marks), st.pending)


class Tiffin:
    """The `tiffin` use case (row 243): a check on his tap, against his list."""

    id = ID
    tasks = TASKS
    once = True  # a check on his tap: 3 looks, its tally, the end (D6)

    def on_result(self, result: Mapping[str, Any], state: Any) -> Any:
        at = int(_num(result.get("at")) or 0)
        session, slot = _setup(result)
        st = (
            state if isinstance(state, State) else State(at, at, _places(session), slot is not None)
        )
        if slot is None:
            return replace(st, last=at)
        if result.get("task") == "objects":
            return replace(st, pending=st.pending | _found(result, session, slot), last=at)
        if result.get("task") != "measure":
            return st
        data = result.get("data") if isinstance(result.get("data"), Mapping) else {}
        regions = (data or {}).get("regions")
        look = _look(regions if isinstance(regions, Mapping) else {}, st, slot)
        return replace(st, looks=(*st.looks, look), pending=frozenset(), last=at)

    def measure_asks(self, state: Any, setup: Mapping[str, Any] | None) -> Sequence[MeasureAsk]:
        session, slot = _setup({"setup": setup}) if isinstance(setup, Mapping) else ({}, None)
        if slot is None:
            return ()
        asks = [MeasureAsk(name, "mean", box) for name, box in ring_strips(slot)]
        for place in _places(session):
            part = _part(slot, place)
            box = box_of(part.get("box")) if part else None
            if box is not None:
                asks.append(MeasureAsk(place, "mean", box))
        return tuple(asks)

    def summary(self, state: Any) -> Summary:
        """While it looks: "Checking the tiffin." (or "Put the box on its spot." as soon as a look
        finds it off). After the check: its verdicts and tally. A box off its spot, or not set up,
        gives no verdict: every place on his list is kept as unsure, and the view says why."""
        if not isinstance(state, State):
            return {"view": [{"kind": "line", "text": CHECKING}], "tally": None}
        if not state.set_up:
            return {"view": [{"kind": "paused", "why": NOT_SET_UP}], "tally": _no_verdict(state)}
        off = sum(look.on_spot is False for look in state.looks)
        if len(state.looks) < CHECK_LOOKS:
            words = {"kind": "paused", "why": PUT_THE_BOX} if off else CHECKING_LINE
            return {"view": [words], "tally": None}
        if off * 2 > len(state.looks):
            return {"view": [{"kind": "paused", "why": PUT_THE_BOX}], "tally": _no_verdict(state)}
        marks = verdicts(state)
        return {"view": _view(marks), "tally": _tally(state, marks)}


def verdicts(state: State) -> dict[str, str]:
    """Each place's verdict over the check's looks (on its spot): objects in 2 of 3, else fill."""
    looks = [look for look in state.looks if look.on_spot is not False]
    out: dict[str, str] = {}
    for place in state.places:
        if place[0] == "b" and sum(place in look.found for look in state.looks) >= OBJECT_LOOKS:
            out[place] = SEEN
            continue
        out[place] = majority([dict(look.marks).get(place, UNSURE) for look in looks])
    return out


def places_view(states: Mapping[str, str], extra: Sequence[dict[str, Any]] = ()
                ) -> list[dict[str, Any]]:  # fmt: skip
    """The console's place widgets (builder E's reading, R8 bp-posture's shape): one `checklist`
    per place, {item: "c2", state: "ok" | "warn" | "wait"}; the places that need him first, then
    `extra` while there is room in a view (`MAX_VIEW`)."""
    order = {"warn": 0, "wait": 1, "ok": 2}
    ranked = sorted(states.items(), key=lambda kv: order.get(kv[1], 1))
    view = [{"kind": "checklist", "item": place, "state": state} for place, state in ranked]
    return [*view, *extra][:MAX_VIEW]


def _view(marks: Mapping[str, str]) -> list[dict[str, Any]]:
    seen = sum(m == SEEN for m in marks.values())
    extra: list[dict[str, Any]] = [{"kind": "big", "n": seen, "word": f"of {len(marks)} seen"}]
    for place, mark in marks.items():
        n, in_box = int(place[1:]), place[0] == "c"
        if mark == EMPTY:
            extra.append(
                {"kind": "line", "text": (LOOKS_EMPTY if in_box else SPOT_EMPTY).format(n=n)}
            )
        elif mark == UNSURE:
            ask = LOOK_AT_COMPARTMENT if in_box else LOOK_AT_SPOT
            extra.append({"kind": "line", "text": ask.format(n=n)})
    return places_view({place: STATE[mark] for place, mark in marks.items()}, extra)


def _no_verdict(state: State) -> dict[str, Any]:
    """A check that could not judge (the box off its spot, or not set up): all unsure."""
    return _tally(state, dict.fromkeys(state.places, UNSURE))


def _tally(state: State, marks: Mapping[str, str]) -> dict[str, Any]:
    values = list(marks.values())
    return {
        "started_at": state.started,
        "ended_at": max(state.started, state.last),
        "items": len(state.places),
        "missing": values.count(EMPTY),
        "unsure": values.count(UNSURE),
        "confirmed": False,  # his Confirm (or his answer to "Please look") is the cloud's
    }


def make() -> Tiffin:
    """The registry's factory (`jarvis.coach.home.REGISTRY["tiffin"]`)."""
    return Tiffin()


__all__ = [
    "CHECKING",
    "MAX_VIEW",
    "STATE",
    "EMPTY",
    "EMPTY_AT",
    "FILLED_AT",
    "ID",
    "NOT_SET_UP",
    "PLAIN",
    "SEEN",
    "SPOT_EMPTY",
    "TASKS",
    "UNSURE",
    "Light",
    "State",
    "Tiffin",
    "box_of",
    "fill_score",
    "fill_verdict",
    "inside",
    "lab_of",
    "majority",
    "make",
    "places_view",
    "ref_of",
    "ring_ref",
    "ring_strips",
    "verdicts",
    "where",
]
