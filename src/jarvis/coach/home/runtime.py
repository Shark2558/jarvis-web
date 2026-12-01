# src/jarvis/coach/home/runtime.py
"""R8 row 216's home leg (docs/plans/r8-vision.md v8.0.4 section 4.5a; the owner's D3, D4, D6;
ADR-49; builder J): the home camera's coach loop on the home laptop. Ships in the home kit.

    the RTSP sub-stream -> one frame -> pose (and objects) -> tracks -> who -> one body's Result
      -> each switched-on home use case's state for that body -> summary(state) -> a CoachReport
      (views and tallies ONLY) -> the bridge's signed event channel

- **Frames never leave a step.** A frame is decoded, looked at (pose, objects, the face of a body
  not yet named) inside one call on a worker thread and dropped; what comes back is a `Look`:
  points, boxes and labels for the use cases on this laptop, never pixels. Points and boxes go to
  the home use cases (`jarvis.coach.home.REGISTRY`) and nowhere else.
- **One body at a time**, as the console's driver (`console-vision.js live()`): each body has a
  `track` that follows its torso centre from frame to frame; each use case keeps one state per
  body; a pose Result reaches it as `{..., data: {points}, track, who}`, an objects Result reaches
  every body's state. `who` is "me" for HIS enrolled face (`CoachState.me`, R8 review G36), else a
  consented person's id from R3's face library (`identify`), else (only while he has not said
  which enrolled face is his) "me" for a body that was alone in view and is not anyone else (as on
  his own devices; sticky for as long as its track lasts), else "" (a guest: the cloud saves it as
  "Guest N", D6 final). The tracking target (`CoachState.target`) picks the bodies: everyone, "me"
  or one person (his own face's id is "me").
- **Only views and tallies leave**, and only after three checks: a view is the fixed widget kinds
  with scalar values (`clean_view`), a tally must fit its use case's model (`usecases.
  parse_tally`, dropped never repaired), and neither may hold a geometry key (`GEOMETRY`) or a copy
  of a coordinate of the bodies just seen (`needles`). The `CoachReport` model checks once more.
  A refused report is counted and dropped; nothing about it is logged but its use case's id.
- **Pacing.** A body's view goes up when it changed, at most every `VIEW_EVERY_S`, and at least
  every `VIEW_REFRESH_S`; at most `VIEWS_PER_MIN` views a minute in all (the cloud takes 60 signed
  messages a minute from a home). A tally goes up when a body's session ends (it left, its use
  case was switched off, "cameras off") and, for the all-day desk coaches, every 15 minutes.
- **Rate (D4, plan 4.8).** The highest rate the switched-on use cases ask for (posture 1 a second,
  seated 15, ...), at most 15; a slow laptop slows itself (the gap is at least twice a look's time).
- **Off.** No use case switched on for this camera, or "cameras off" (`all_off`, D11): the stream
  and the models are closed at once (a waiting read returns within one frame). The alarm and
  Frigate are never touched: this loop reads its own copy of the sub-stream.

Optional hooks a home use case may have, besides the I0 protocol (`jarvis.coach.home`):
`wanted_rate(state) -> float | None` (posture asks for 2 a second while a slouch is suspected;
R8 I1: C's name, the one the runtime reads) and `kept(state) -> state` (called after a 15-minute
tally of an all-day coach, to start a new window).

R8 I1 (the join, C's and the coordinator's asks):
- **The frame's aspect** (width / height) rides on every Result (`aspect`): the points are 0..1 of
  each side, so the rules scale x by it before any angle (`jarvis.coach.home.aspect_of`).
- **A body's state is kept while it is out of view** for the all-day desk coaches (posture,
  activity) when the laptop knows who it is ("me" or an enrolled `fp_` id): it is parked, not
  ended, for up to `AWAY_KEEP_S` (activity then counts those minutes as away, posture keeps his
  calibration); its views stop while it is away; when he comes back under a new track the same
  state goes on. A guest's (`who` "") and the session coaches' states end after `LOST_S` as
  before; a parked state that stays away longer ends with its tally.

R9.1 I0 (S3, docs/plans/r9-1-kitchen-camera.md 4.3): the tracks, the report checks and the
per-body bookkeeping moved to `report.py` unchanged; their names are re-exported here.
"""

from __future__ import annotations

import asyncio
import logging
import secrets
import threading
import time
from collections import deque
from collections.abc import Awaitable, Callable, Mapping, Sequence
from typing import Any

from pydantic import ValidationError

from jarvis.coach.home import HOME_USE_CASES, REGISTRY, HomeUseCase
from jarvis.coach.home.engines import (
    READY,
    Frame,
    FrameSource,
    ObjectEngine,
    PoseEngine,
    SourceDown,
    quality_of,
)
from jarvis.coach.home.identify import Identifier, NoOne

# R9.1 I0 (S3): moved to report.py unchanged; re-exported here so every import keeps working
from jarvis.coach.home.report import (
    GEOMETRY,
    LOST_S,
    TRACK_MAX,
    Look,
    Tracker,
    _Body,
    _floats,
    _Use,
    _Window,
    clean_tally,
    clean_view,
    needles,
)
from jarvis.coach.usecases import BY_ID
from jarvis.home.ports import CoachReport, CoachState, HomeVisionPart

log = logging.getLogger(__name__)

LIVE_MAX_FPS = 15.0  # R7 D13's cap, kept (D4)
IDLE_S = 5.0
RETRY_S = 15.0
VIEW_EVERY_S = 2.0
VIEW_REFRESH_S = 30.0
TALLY_EVERY_S = 900.0  # plan 4.4: the all-day desk coaches keep a tally every 15 minutes
ALL_DAY = frozenset({"posture", "activity"})
VIEWS_PER_MIN = 20
TALLIES_PER_MIN = 20
AWAY_KEEP_S = 3600.0  # R8 I1: an all-day coach keeps a known body's state this long out of view
AWAY_VIEW: dict[str, Any] = {"kind": "paused", "why": "Not in view."}  # a parked body's tally view
WHO_RETRY_S = 5.0  # an unknown body's face is looked at again this often
WHO_RECHECK_S = 60.0  # a named body's, this often
ONE = 0  # the state key of a use case that asked for no pose (none of R8's home ones)
Sink = Callable[[CoachReport], Awaitable[bool]]


def new_session() -> str:
    return "cs_" + secrets.token_hex(6)


# ---- the loop ------------------------------------------------------------------------------------


class HomeRuntime:
    def __init__(
        self,
        camera: str,
        source: FrameSource,
        pose: PoseEngine,
        sink: Sink,
        *,
        objects: ObjectEngine | None = None,
        identifier: Identifier | None = None,
        registry: Mapping[str, Callable[[], HomeUseCase]] | None = None,
        wall: Callable[[], float] = time.time,
        mono: Callable[[], float] = time.monotonic,
        idle_s: float = IDLE_S,
        retry_s: float = RETRY_S,
        away_s: float = AWAY_KEEP_S,
    ) -> None:
        self.camera = camera
        self._away_s = away_s
        self._idle_s = idle_s
        self._retry_s = retry_s
        self._source = source
        self._pose = pose
        self._objects = objects
        self._who_of = identifier or NoOne()
        self._registry = REGISTRY if registry is None else registry
        self._sink = sink
        self._wall = wall
        self._mono = mono
        self._coach: CoachState | None = None
        self._uses: dict[str, _Use] = {}
        self._tracker = Tracker()
        self._who: dict[int, tuple[str, bool, float]] = {}  # track -> (face's id or "", alone, at)
        self._needles: frozenset[float] = frozenset()
        self._session = new_session()
        self._was_wanted = False
        self._looking = False
        self._open = False
        self._next_at = 0.0
        self._looks: deque[float] = deque()
        self._views = _Window(VIEWS_PER_MIN)
        self._tallies = _Window(TALLIES_PER_MIN)
        self._stop = threading.Event()
        self._wake = asyncio.Event()
        self._inflight: asyncio.Future[Any] | None = None
        self.why = ""  # why it isn't looking, plain words (never the address)
        self.refused = 0  # reports refused by the checks above
        self.sent = 0

    # ---- the cloud's coach part ----------------------------------------------------------------

    def apply(self, coach: CoachState) -> None:
        """A newer coach part from the cloud. "Cameras off" or nothing switched on for this
        camera stops a waiting read at once."""
        if self._coach is not None and coach.rev <= self._coach.rev:
            return
        self._coach = coach
        if not self.wanted():
            self._stop.set()
        self._wake.set()

    def wanted(self) -> tuple[str, ...]:
        coach = self._coach
        if coach is None or coach.all_off:
            return ()
        asked = coach.uses.get(self.camera, ())
        return tuple(
            u for u in asked
            if u in HOME_USE_CASES and u in self._registry and BY_ID[u].source == "home"
        )  # fmt: skip

    def _picks(self, who: str) -> bool:
        coach = self._coach
        if coach is None or coach.target == "all":
            return True
        mine = coach.target == "me" or (coach.me is not None and coach.person == coach.me)
        return who == ("me" if mine else coach.person)

    def _as_who(self, face: str, alone: bool) -> str:
        """R8 review (G36): his enrolled face is "me"; the lone-body rule only while he has not
        said which face is his. Read now, so a change of `me` applies from the next look."""
        me = self._coach.me if self._coach is not None else None
        if face:
            return "me" if face == me else face
        return "me" if alone and me is None else ""

    def part(self) -> HomeVisionPart:
        now = self._mono()
        while self._looks and now - self._looks[0] >= 60.0:
            self._looks.popleft()
        if not self._looking:
            return HomeVisionPart(running=False, uses=self.wanted()[:4])
        return HomeVisionPart(
            running=True,
            model=self._pose.model,
            fps=round(min(60.0, len(self._looks) / 60.0), 2),
            uses=self.wanted()[:4],
        )

    # ---- running -------------------------------------------------------------------------------

    async def run(self) -> None:
        try:
            while True:
                await self.step()
        finally:
            await self._wind_down()

    async def step(self) -> None:
        """One turn of the loop: one look, or one pause."""
        wanted = self.wanted()
        await self._sync(wanted)
        if wanted and not self._was_wanted:
            self._session = new_session()  # a look starts: its guests are this session's
        self._was_wanted = bool(wanted)
        if not wanted:
            await self._close_stream()
            await self._pause(self._idle_s)
            return
        if not await self._ready():
            await self._close_stream()
            await self._pause(self._retry_s)
            return
        self._stop.clear()
        if not self.wanted():  # "cameras off" came while the models were made ready
            return
        try:
            frame = await self._call(self._source.read, self._next_at, self._stop)
        except Exception as exc:  # noqa: BLE001 - SourceDown, or the decoder's own fault
            down = str(exc) if isinstance(exc, SourceDown) else "unreadable"
            self.why = f"the home camera's stream: {down}"
            log.warning("the home camera's stream is down", extra={"why": down})
            await self._close_stream()
            await self._pause(self._retry_s)
            return
        if frame is None or not self.wanted():
            return  # stopped, or switched off while the frame was read: it is not looked at
        try:
            look = await self._call(self._look, frame)
        except Exception as exc:  # noqa: BLE001 - one frame the models couldn't look at
            log.info("a frame could not be looked at", extra={"error": type(exc).__name__})
            return
        finally:
            del frame  # the only picture: gone before anything is reported
        await self._use(look)
        gap = max(1.0 / self._rate(), 2.0 * look.ms / 1000.0)
        self._next_at = self._mono() + gap

    async def _call(self, fn: Callable[..., Any], *args: Any) -> Any:
        """Blocking work on a worker thread; on cancel, the thread is told to stop and awaited
        before anything it uses is closed."""
        fut = asyncio.get_running_loop().run_in_executor(None, fn, *args)
        self._inflight = fut
        try:
            return await asyncio.shield(fut)
        finally:
            if fut.done():
                self._inflight = None

    async def _pause(self, seconds: float) -> None:
        self._wake.clear()
        try:
            await asyncio.wait_for(self._wake.wait(), seconds)
        except TimeoutError:
            pass

    async def _ready(self) -> bool:
        why = await self._call(self._pose.status)
        if why != READY:
            self.why = why
            return False
        if not self._open:
            try:
                await self._call(self._source.open)
            except SourceDown as down:
                self.why = f"the home camera's stream: {down}"
                return False
            self._open = True
        self._looking, self.why = True, ""
        return True

    async def _close_stream(self) -> None:
        if self._inflight is not None and not self._inflight.done():
            self._stop.set()
            await asyncio.wait({self._inflight}, timeout=10.0)
        if self._open or self._looking:
            self._source.close()
            self._pose.close()
            if self._objects is not None:
                self._objects.close()
        self._open = self._looking = False

    async def _wind_down(self) -> None:
        for use in list(self._uses.values()):
            await self._end_all(use)
        self._uses.clear()
        await self._close_stream()

    # ---- the use cases -------------------------------------------------------------------------

    async def _sync(self, wanted: tuple[str, ...]) -> None:
        for uid in [u for u in self._uses if u not in wanted]:
            await self._end_all(self._uses.pop(uid))
        for uid in wanted:
            if uid not in self._uses:
                try:
                    self._uses[uid] = _Use(uid, self._registry[uid]())
                except Exception as exc:  # noqa: BLE001
                    log.info("a home use case could not start", extra={"use": uid,
                             "error": type(exc).__name__})  # fmt: skip

    def _rate(self) -> float:
        rates = [BY_ID[u.id].rate for u in self._uses.values()]
        for use in self._uses.values():
            hint = getattr(use.case, "wanted_rate", None)  # R8 I1: C's hook name
            if not callable(hint):
                continue
            for body in use.states.values():
                try:
                    asked = hint(body.state)
                except Exception:  # noqa: BLE001
                    continue
                if isinstance(asked, int | float) and not isinstance(asked, bool) and asked > 0:
                    rates.append(float(asked))
        return max(0.2, min(LIVE_MAX_FPS, max(rates, default=1.0)))

    def _look(self, frame: Frame) -> Look:
        """On the worker thread: the only code that touches the frame."""
        start = time.perf_counter()
        wants = {t for u in self._uses.values() for t in u.tasks}
        raw = self._pose.bodies(frame) if "pose" in wants else []
        tracks = self._tracker.assign(raw, frame.at)
        live = self._tracker.live()
        self._who = {t: v for t, v in self._who.items() if t in live}
        bodies = tuple(
            (t, self._name(frame, t, pts, len(raw)), tuple(pts))
            for t, pts in zip(tracks, raw, strict=True)
        )
        things: tuple[dict[str, Any], ...] | None = None
        if "objects" in wants and self._objects is not None and self._objects.status() == READY:
            things = tuple(self._objects.objects(frame))
        quality = quality_of(frame)
        ms = int((time.perf_counter() - start) * 1000)
        aspect = frame.width / frame.height if frame.width > 0 and frame.height > 0 else None
        return Look(frame.at, ms, quality, bodies, things, aspect)

    def _name(self, frame: Frame, track: int, points: Sequence[Mapping[str, float]],
              n: int) -> str:  # fmt: skip
        """Who a body is (`_as_who`): his face "me", another consented id, the lone-body fallback,
        else "" (a guest). A body's face is looked at when it appears, then every few seconds until
        it is named, then once a minute; a body that came into view alone keeps that mark."""
        entry = self._who.get(track)
        if entry is None:
            face = self._who_of.who(frame, points)
            self._who[track] = (face, n == 1, frame.at)
            return self._as_who(face, n == 1)
        face, alone, at = entry
        due = WHO_RECHECK_S if face else WHO_RETRY_S
        if frame.at - at >= due:
            face = self._who_of.who(frame, points) or face  # a turned head keeps the name
            self._who[track] = (face, alone, frame.at)
        return self._as_who(face, alone)

    async def _use(self, look: Look) -> None:
        now = look.at
        self._looks.append(self._mono())
        self._needles = needles([pts for _, _, pts in look.bodies], look.objects or ())
        base = {"at": int(now), "ms": look.ms, "device": "home", "ok": True,
                "quality": look.quality, "aspect": look.aspect}  # fmt: skip
        picked = [(t, w, p) for t, w, p in look.bodies if self._picks(w)]
        for use in self._uses.values():
            if "pose" in use.tasks:
                for track, who, points in picked:
                    pose = {**base, "task": "pose", "v": 2, "data": {"points": list(points)},
                            "track": track, "who": who}  # fmt: skip
                    use.feed(track, pose, who, now)
            if look.objects is not None and "objects" in use.tasks:
                things = {**base, "task": "objects", "v": 1,
                          "data": {"objects": list(look.objects)}}  # fmt: skip
                keys = list(use.states) if "pose" in use.tasks else [ONE]
                for key in keys:
                    body = use.states.get(key)
                    use.feed(key, things, body.who if body else "", now,
                             seen="pose" not in use.tasks)  # fmt: skip
        for use in self._uses.values():
            for key, body in list(use.states.items()):
                away = now - body.seen > LOST_S
                if away and not self._parks(use, body, now):
                    await self._end(use, key)
                    continue
                await self._report(use, key, body, now, quiet=away)

    def _parks(self, use: _Use, body: _Body, now: float) -> bool:
        """R8 I1: an all-day coach keeps a known body's state while it is out of view."""
        return use.id in ALL_DAY and bool(body.who) and now - body.seen <= self._away_s

    def _summary(self, use: _Use, body: _Body) -> Mapping[str, Any]:
        try:
            out = use.case.summary(body.state)
        except Exception as exc:  # noqa: BLE001
            log.info("a home use case failed", extra={"use": use.id, "error": type(exc).__name__})
            return {}
        return out if isinstance(out, Mapping) else {}

    async def _report(self, use: _Use, key: int, body: _Body, now: float, *,
                      quiet: bool = False) -> None:  # fmt: skip
        """Its 15-minute tally (an all-day coach) and its view; `quiet`: out of view (parked), so
        no view goes up but its tally's, which says so."""
        out = self._summary(use, body)
        if quiet:
            out = {**out, "view": [dict(AWAY_VIEW)]}
        if use.id in ALL_DAY and now - body.tally_at >= TALLY_EVERY_S:
            body.tally_at = now
            if await self._send(use, key, body, out, now, with_tally=True):
                kept = getattr(use.case, "kept", None)
                if callable(kept):
                    try:
                        body.state = kept(body.state)
                    except Exception:  # noqa: BLE001
                        log.info("a home use case failed", extra={"use": use.id})
            return
        if quiet:
            return  # out of view: the pane says "Not in view" once the last view ages out
        view = clean_view(out.get("view"))
        changed = view is not None and view != body.view
        due = now - body.view_at >= (VIEW_EVERY_S if changed else VIEW_REFRESH_S)
        if due and self._views.take(self._mono()):
            await self._send(use, key, body, out, now, with_tally=False)

    async def _end(self, use: _Use, key: int) -> None:
        body = use.states.pop(key, None)
        if body is not None:
            await self._send(use, key, body, self._summary(use, body), self._wall(),
                             with_tally=True)  # fmt: skip

    async def _end_all(self, use: _Use) -> None:
        for key in list(use.states):
            await self._end(use, key)

    async def _send(self, use: _Use, key: int, body: _Body, out: Mapping[str, Any], now: float,
                    *, with_tally: bool) -> bool:  # fmt: skip
        view = clean_view(out.get("view"))
        tally = clean_tally(use.id, out.get("tally")) if with_tally else None
        if with_tally and out.get("tally") is None:
            return False  # nothing to keep yet
        if with_tally and tally is None:
            view = None  # a tally that doesn't fit is dropped, and its report with it
        if view is None or any(f in self._needles for f in _floats([view, tally])):
            self.refused += 1
            log.warning("a home coach report was refused", extra={"use": use.id})
            return False
        if with_tally and tally is not None and not self._tallies.take(self._mono()):
            log.warning("too many home coach tallies: one was dropped", extra={"use": use.id})
            return False
        try:
            event = CoachReport(
                id="cr-" + secrets.token_hex(8),
                type="coach",
                at=float(now),
                camera=self.camera,
                use=use.id,
                session=self._session,
                track=max(0, min(TRACK_MAX, key)),
                who=body.who,
                view=view,
                tally=tally,
            )
        except ValidationError:
            self.refused += 1
            log.warning("a home coach report didn't fit", extra={"use": use.id})
            return False
        body.view, body.view_at = view, now
        try:
            ok = bool(await self._sink(event))
        except Exception as exc:  # noqa: BLE001 - the outbox retries; the loop goes on
            log.info("a home coach report was not sent", extra={"error": type(exc).__name__})
            return False
        self.sent += int(ok)
        return ok


__all__ = [
    "ALL_DAY",
    "GEOMETRY",
    "LIVE_MAX_FPS",
    "AWAY_KEEP_S",
    "LOST_S",
    "TALLY_EVERY_S",
    "VIEWS_PER_MIN",
    "VIEW_EVERY_S",
    "VIEW_REFRESH_S",
    "HomeRuntime",
    "Look",
    "Tracker",
    "clean_tally",
    "clean_view",
    "needles",
    "new_session",
]
