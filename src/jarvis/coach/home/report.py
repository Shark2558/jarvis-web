# src/jarvis/coach/home/report.py
"""R9.1 I0 seam S3 (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 4.3): the home runtime's
bookkeeping and its report checks, split out of `runtime.py` (746 lines) unchanged, so the runtime
can grow for the kitchen camera without passing 800 lines. `runtime.py` re-exports every moved
name, so `from jarvis.coach.home.runtime import Tracker, clean_view, needles, ...` keeps working.

- **Tracks:** `Tracker` gives each body a number that follows its torso centre (R8 J).
- **What leaves the laptop:** `clean_view` (the fixed widget kinds, scalar values only),
  `clean_tally` (the use case's own tally model), `GEOMETRY` (keys never sent) and `needles` (the
  coordinates just seen, which a report may never copy).
- **One use case's bodies:** `_Use` (its states per body; `feed`), `_Body`, `Look` (what one frame
  gave: points, boxes and labels, never pixels) and `_Window` (a per-minute budget).

Kit-safe: the standard library and Pydantic only (the home kit's rule, `jarvis.home.kit`).
"""

from __future__ import annotations

import logging
import math
from collections import deque
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from jarvis.coach.home import HomeUseCase
from jarvis.coach.home.engines import BODIES_MAX
from jarvis.coach.usecases import VIEW_KINDS, parse_tally
from jarvis.home.ports import MAX_TALLY_KEYS, MAX_VIEW

log = logging.getLogger(__name__)

LOST_S = 10.0  # a body not seen (or not picked) this long has left: its session ends
REUSE_S = 60.0  # a track number is not given to another body for this long
TRACK_MATCH = 0.25  # of the frame: how far a torso centre may move between two looks
TRACK_MAX = 63
WORD_MAX = 120
KEY_MAX = 32
TORSO = (11, 12, 23, 24)
GEOMETRY = frozenset(
    {
        *("x", "y", "z", "w", "h", "width", "height", "left", "top", "right", "bottom"),
        *("point", "points", "landmark", "landmarks", "keypoints", "box", "boxes", "bbox"),
        *("visibility", "frame", "image", "picture", "pixels", "jpeg", "crop", "embedding"),
    }
)


# ---- tracks ------------------------------------------------------------------------------------


def _centre(points: Sequence[Mapping[str, float]]) -> tuple[float, float]:
    seen = [points[i] for i in TORSO if points[i]["visibility"] > 0.3] or list(points)
    return (sum(p["x"] for p in seen) / len(seen), sum(p["y"] for p in seen) / len(seen))


class Tracker:
    """A number per body that follows its torso centre from look to look (`track`, 0..63)."""

    def __init__(self, lost_s: float = LOST_S, reuse_s: float = REUSE_S) -> None:
        self._lost = lost_s
        self._reuse = reuse_s
        self._live: dict[int, tuple[float, float, float]] = {}  # track -> (x, y, last seen)
        self._retired: dict[int, float] = {}

    def assign(self, bodies: Sequence[Sequence[Mapping[str, float]]], now: float) -> list[int]:
        for track, (_, _, seen) in list(self._live.items()):
            if now - seen > self._lost:
                del self._live[track]
                self._retired[track] = now
        centres = [_centre(b) for b in bodies]
        pairs = sorted(
            (math.dist(c, (x, y)), i, t)
            for i, c in enumerate(centres)
            for t, (x, y, _) in self._live.items()
        )
        given: dict[int, int] = {}
        for d, i, t in pairs:
            if d <= TRACK_MATCH and i not in given and t not in given.values():
                given[i] = t
        for i in range(len(bodies)):
            if i not in given:
                given[i] = self._free(now, set(given.values()))
        for i, c in enumerate(centres):
            self._live[given[i]] = (c[0], c[1], now)
            self._retired.pop(given[i], None)
        return [given[i] for i in range(len(bodies))]

    def live(self) -> frozenset[int]:
        """The tracks still followed (seen within `lost_s` of the last look)."""
        return frozenset(self._live)

    def _free(self, now: float, taken: set[int]) -> int:
        busy = set(self._live) | taken
        cool = {t for t, at in self._retired.items() if now - at < self._reuse}
        for t in range(TRACK_MAX + 1):
            if t not in busy and t not in cool:
                return t
        spare = [t for t in range(TRACK_MAX + 1) if t not in busy]
        return min(spare, key=lambda t: self._retired.get(t, 0.0))


# ---- what leaves the laptop ---------------------------------------------------------------------


def _scalar(v: object) -> bool:
    if isinstance(v, bool):
        return True
    if isinstance(v, int):
        return abs(v) <= 10**9
    if isinstance(v, float):
        return math.isfinite(v)
    return isinstance(v, str) and len(v) <= WORD_MAX


def _geometric(obj: object) -> bool:
    if isinstance(obj, Mapping):
        return any(str(k).lower() in GEOMETRY or _geometric(v) for k, v in obj.items())
    if isinstance(obj, list | tuple):
        return any(_geometric(v) for v in obj)
    return False


def _floats(obj: object) -> list[float]:
    if isinstance(obj, float):
        return [obj]
    if isinstance(obj, Mapping):
        return [f for v in obj.values() for f in _floats(v)]
    if isinstance(obj, list | tuple):
        return [f for v in obj for f in _floats(v)]
    return []


def needles(
    bodies: Sequence[Sequence[Mapping[str, float]]], things: Sequence[Mapping[str, Any]] = ()
) -> frozenset[float]:
    """The bodies' x and y coordinates and the things' boxes that could only be copied, never
    computed by chance (more than three decimals)."""
    found = [v for b in bodies for p in b for v in (p["x"], p["y"])]
    found += [float(v) for t in things for v in dict(t.get("box") or {}).values()]
    return frozenset(v for v in found if isinstance(v, float) and round(v, 3) != v)


def clean_view(raw: object) -> tuple[dict[str, Any], ...] | None:
    """The fixed widget kinds with scalar values only (a widget that isn't one is left out, as
    the console's `tally()` does); None when any widget holds geometry (the report is refused)."""
    if not isinstance(raw, list | tuple):
        return ()
    out: list[dict[str, Any]] = []
    for widget in raw:
        if not isinstance(widget, Mapping) or widget.get("kind") not in VIEW_KINDS:
            continue
        if _geometric(widget):
            return None
        if len(widget) > MAX_TALLY_KEYS or not all(
            isinstance(k, str) and len(k) <= KEY_MAX and _scalar(v) for k, v in widget.items()
        ):
            continue
        out.append(dict(widget))
        if len(out) == MAX_VIEW:
            break
    return tuple(out)


def clean_tally(use: str, raw: object) -> dict[str, Any] | None:
    """The use case's tally as its model keeps it, else None."""
    if raw is None or _geometric(raw):
        return None
    model = parse_tally(use, raw)
    return None if model is None else model.model_dump(mode="json")


# ---- one body of one use case --------------------------------------------------------------------


@dataclass
class _Body:
    state: Any
    who: str
    started: float
    seen: float
    tally_at: float
    view: tuple[dict[str, Any], ...] | None = None
    view_at: float = -math.inf


@dataclass
class _Use:
    id: str
    case: HomeUseCase
    states: dict[int, _Body] = field(default_factory=dict)

    @property
    def tasks(self) -> tuple[str, ...]:
        return tuple(getattr(self.case, "tasks", ()) or ())

    def feed(self, key: int, result: dict[str, Any], who: str, now: float, *,
             seen: bool = True) -> None:  # fmt: skip
        """One Result into one body's state. Only a pose of that body counts as seeing it (a
        thing in view does not make a body that left seen). R8 I1: a known body back in view under
        a new track takes up its parked state."""
        body = self.states.get(key)
        if body is None and seen and who:
            body = self._resume(key, who, now)
        if body is None:
            if len(self.states) > BODIES_MAX:
                return
            body = self.states[key] = _Body(None, who, now, now, now)
        try:
            body.state = self.case.on_result(_copy(result), body.state)
        except Exception as exc:  # noqa: BLE001 - one use case's fault never stops the loop
            log.info("a home use case failed", extra={"use": self.id, "error": type(exc).__name__})
        body.who = who
        if seen:
            body.seen = now

    def _resume(self, key: int, who: str, now: float) -> _Body | None:
        """The newest state of the same known person that was not seen in this frame, moved to
        `key` (his new track), or None."""
        old = [k for k, b in self.states.items() if k != key and b.who == who and b.seen < now]
        if not old:
            return None
        last = max(old, key=lambda k: self.states[k].seen)
        body = self.states.pop(last)
        self.states[key] = body
        return body


def _copy(obj: Any) -> Any:
    if isinstance(obj, Mapping):
        return {k: _copy(v) for k, v in obj.items()}
    if isinstance(obj, list | tuple):
        return [_copy(v) for v in obj]
    return obj


@dataclass(frozen=True)
class Look:
    """What one frame gave. Never pixels: points and boxes, for this laptop's use cases only."""

    at: float
    ms: int
    quality: dict[str, float]
    bodies: tuple[tuple[int, str, tuple[dict[str, float], ...]], ...]  # (track, who, points)
    objects: tuple[dict[str, Any], ...] | None
    aspect: float | None = None  # R8 I1: the frame's width / height (never the frame)


class _Window:
    def __init__(self, per_min: int) -> None:
        self._per = per_min
        self._times: deque[float] = deque()

    def take(self, now: float) -> bool:
        while self._times and now - self._times[0] >= 60.0:
            self._times.popleft()
        if len(self._times) >= self._per:
            return False
        self._times.append(now)
        return True

    def count(self, now: float) -> int:
        while self._times and now - self._times[0] >= 60.0:
            self._times.popleft()
        return len(self._times)


__all__ = [
    "GEOMETRY",
    "KEY_MAX",
    "LOST_S",
    "REUSE_S",
    "TORSO",
    "TRACK_MATCH",
    "TRACK_MAX",
    "WORD_MAX",
    "Look",
    "Tracker",
    "clean_tally",
    "clean_view",
    "needles",
]
