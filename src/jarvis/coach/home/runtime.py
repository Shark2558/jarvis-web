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
per-body bookkeeping moved to `report.py` unchanged; their names are re-exported here. Then the
kitchen camera's needs (one runtime per home camera; the kitchen's has no pose and no faces):
- **Engines by need.** It waits only for the engines the wanted use cases need: pose for a pose
  coach, `measure` (`MeasureEngine`, builder F) for a measure coach; `objects` is never waited for.
- **His sessions only.** A kitchen coach runs only with its session (`CoachState.kitchen`, D6) and
  until the session's `until`; its Results carry `setup` (the session and the laptop's set-up for
  its slot, `setup_of`) and, without pose, `who` "me" (so are its tallies: never a guest).
- **Regions.** Before a look a measure coach's `measure_asks(state, setup)` (checked, at most
  `MAX_ASKS`) go to the measure engine with the frame; the coach gets {"regions": numbers}; an
  object outside its asked regions is dropped in the same step; the regions' boxes are needles.
- **Checks.** `once`: `CHECK_LOOKS` looks `CHECK_GAP_S` apart, then its tally and the end;
  `every_s`: a check that often, the stream closed between when nothing else looks (views and
  tallies still kept up from the state); `tally_every_s` and `view_every_s` are the coach's own.
- **Urgent views.** A view holding a safety line (`kitchen_words.SAFETY_LINES`) goes up at once,
  outside the view pacing, at most one in `URGENT_EVERY_S`.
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

from jarvis.coach.home import (
    HOME_USE_CASES,
    KITCHEN_HOME_USES,
    MAX_ASKS,
    REGISTRY,
    HomeUseCase,
    MeasureAsk,
    MeasureEngine,
)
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
from jarvis.coach.home.kitchen_words import is_safety

# R9.1 I0 (S3): moved to report.py unchanged; re-exported here so every import keeps working
from jarvis.coach.home.report import (
    CHECK_GAP_S,
    CHECK_LOOKS,
    GEOMETRY,
    LOST_S,
    TRACK_MAX,
    Look,
    Tracker,
    _Body,
    _Checks,
    _floats,
    _Use,
    _Window,
    clean_tally,
    clean_view,
    inside,
    measured,
    needles,
)
from jarvis.coach.usecases import BY_ID
from jarvis.home.ports import CoachReport, CoachState, HomeVisionPart, KitchenPart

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
URGENT_EVERY_S = 10.0  # R9.1: at most one urgent view (a safety line) in this long, per body
OPEN_WAIT_S = 10.0  # R9.1: a check further off than this: the stream is closed until it is due
NO_MEASURE = "the laptop's measure is not installed: update the home kit"
NO_POSE = "this camera has no pose model"
Sink = Callable[[CoachReport], Awaitable[bool]]
SetupOf = Callable[[KitchenPart], Mapping[str, Any] | None]  # the laptop's set-up for a slot


def _num(case: object, name: str, default: float) -> float:
    """A use case's optional numeric hook (a positive finite number), else `default`."""
    v = getattr(case, name, None)
    ok = isinstance(v, int | float) and not isinstance(v, bool) and 0 < v < float("inf")
    return float(v) if ok else default  # type: ignore[arg-type]


def _urgent(view: tuple[dict[str, Any], ...]) -> bool:
    return any(is_safety(v) for w in view for v in w.values())


def _checks(case: object, part: KitchenPart | None, now: float) -> _Checks | None:
    """How a use case looks: live (None), one check, or a check every `every_s` (its session's
    `once` and `every_s` win over the case's own)."""
    once = bool(part.once) if part is not None and part.once else bool(getattr(case, "once", 0))
    every = float(part.every_s) if part is not None and part.every_s else _num(case, "every_s", 0)
    if not once and every <= 0:
        return None
    gap = _num(case, "check_gap_s", CHECK_GAP_S)
    return _Checks(every_s=0.0 if once else every, gap_s=gap, next_at=now)


def _restarts(old: KitchenPart | None, new: KitchenPart | None) -> bool:
    """A new session for a running kitchen coach: another slot, or a new check."""
    if old is None or new is None or old == new:
        return False
    return old.slot != new.slot or new.once


def new_session() -> str:
    return "cs_" + secrets.token_hex(6)


# ---- the loop ------------------------------------------------------------------------------------


class HomeRuntime:
    def __init__(
        self,
        camera: str,
        source: FrameSource,
        pose: PoseEngine | None,
        sink: Sink,
        *,
        objects: ObjectEngine | None = None,
        measure: MeasureEngine | None = None,  # R9.1 (S3): the laptop's measure (builder F)
        setup_of: SetupOf | None = None,  # R9.1 (S3): the laptop's set-ups (builder F's store)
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
        self._measure = measure
        self._setup_of = setup_of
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
            and (u not in KITCHEN_HOME_USES or self._session_of(u) is not None)
        )  # fmt: skip

    def _session_of(self, use: str) -> KitchenPart | None:
        """R9.1: his running session of a kitchen coach (D6), until its end; else None."""
        coach = self._coach
        part = next((k for k in coach.kitchen if k.use == use), None) if coach else None
        return part if part is not None and self._wall() < part.until else None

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
            return HomeVisionPart(running=False, uses=self.wanted()[:4], camera=self.camera)
        return HomeVisionPart(
            running=True,
            model=self._pose.model if self._pose is not None else None,
            fps=round(min(60.0, len(self._looks) / 60.0), 2),
            uses=self.wanted()[:4],
            camera=self.camera,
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
        wait = self._wait_s(self._mono())
        if wait is None or wait > OPEN_WAIT_S:  # R9.1: a check done, or the next one far off
            await self._close_stream()
            await self._keep_up(self._wall())
            await self._pause(self._idle_s if wait is None else min(wait, self._idle_s))
            return
        if not await self._ready():
            await self._close_stream()
            await self._pause(self._retry_s)
            return
        self._stop.clear()
        if not self.wanted():  # "cameras off" came while the models were made ready
            return
        try:
            frame = await self._call(self._source.read, self._mono() + wait, self._stop)
        except Exception as exc:  # noqa: BLE001 - SourceDown, or the decoder's own fault
            down = str(exc) if isinstance(exc, SourceDown) else "unreadable"
            self.why = f"the home camera's stream: {down}"
            log.warning("the home camera's stream is down", extra={"why": down})
            await self._close_stream()
            await self._pause(self._retry_s)
            return
        if frame is None or not self.wanted():
            return  # stopped, or switched off while the frame was read: it is not looked at
        due = self._due(self._mono())
        asks = self._asks(due)
        try:
            look = await self._call(self._look, frame, asks, due)
        except Exception as exc:  # noqa: BLE001 - one frame the models couldn't look at
            log.info("a frame could not be looked at", extra={"error": type(exc).__name__})
            return
        finally:
            del frame  # the only picture: gone before anything is reported
        await self._use(look, due, asks)
        await self._after(due, look)

    # ---- R9.1: live coaches and checks ---------------------------------------------------------

    def _live(self) -> list[_Use]:
        return [u for u in self._uses.values() if u.checks is None and not u.done]

    def _wait_s(self, now: float) -> float | None:
        """Seconds until the next look any coach wants (0: now); None when none wants one."""
        times = [self._next_at] if self._live() else []
        times += [u.checks.next_at for u in self._uses.values() if u.checks and not u.done]
        return max(0.0, min(times) - now) if times else None

    def _due(self, now: float) -> list[_Use]:
        """The coaches that take this look: the live ones at their rate, a check at its turn."""
        live = self._live() if self._next_at <= now + 1e-6 else []
        return live + [
            u for u in self._uses.values()
            if u.checks is not None and not u.done and u.checks.next_at <= now + 1e-6
        ]  # fmt: skip

    def _setup(self, use: _Use) -> dict[str, Any] | None:
        """A kitchen session's `setup`: the session (numbers), the laptop's set-up for its slot."""
        if use.part is None:
            return None
        slot: Mapping[str, Any] | None = None
        if self._setup_of is not None:
            try:
                slot = self._setup_of(use.part)
            except Exception as exc:  # noqa: BLE001 - no set-up is "not set up", never a crash
                log.info("a kitchen set-up could not be read", extra={"error": type(exc).__name__})
        return {"session": use.part.model_dump(mode="json"), "slot": slot}

    def _asks(self, due: list[_Use]) -> dict[str, tuple[MeasureAsk, ...]]:
        """Each due measure coach's regions for this look (`measure_asks(state, setup)`)."""
        out: dict[str, tuple[MeasureAsk, ...]] = {}
        for use in due:
            ask = getattr(use.case, "measure_asks", None)
            if "measure" not in use.tasks or "pose" in use.tasks or not callable(ask):
                continue
            body = use.states.get(ONE)
            try:
                raw = list(ask(body.state if body else None, self._setup(use)))
            except Exception as exc:  # noqa: BLE001
                log.info("a home use case failed", extra={"use": use.id,
                         "error": type(exc).__name__})  # fmt: skip
                raw = []
            out[use.id] = tuple(a for a in raw if isinstance(a, MeasureAsk) and a.ok())[:MAX_ASKS]
        return out

    async def _after(self, due: list[_Use], look: Look) -> None:
        now = self._mono()
        if any(u.checks is None for u in due):
            gap = max(1.0 / self._rate(), 2.0 * look.ms / 1000.0)
            self._next_at = now + gap
        for use in due:
            if use.checks is not None and use.checks.looked(now) and use.checks.every_s <= 0:
                await self._end_all(use)  # one check: its tally, and the end
                use.done = True
                self._forget(use.id)

    async def _keep_up(self, now: float) -> None:
        """Views and tallies kept up from the coaches' states while the stream is closed."""
        for use in self._uses.values():
            for key, body in list(use.states.items()):
                await self._report(use, key, body, now)

    def _forget(self, use: str) -> None:
        if self._measure is not None:
            try:
                self._measure.forget(use)
            except Exception:  # noqa: BLE001
                log.info("measure could not forget a session", extra={"use": use})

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
        """R9.1: only the engines the wanted coaches need (a kitchen camera has no pose)."""
        needs = {t for u in self._uses.values() if not u.done for t in u.tasks}
        engines = (("pose", self._pose, NO_POSE), ("measure", self._measure, NO_MEASURE))
        for task, engine, missing in engines:
            if task not in needs:
                continue
            why = missing if engine is None else await self._call(engine.status)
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
            for engine in (self._pose, self._objects, self._measure):
                if engine is not None:
                    engine.close()  # measure: every signature dropped (plan 4.4)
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
            self._forget(uid)
        for uid in wanted:
            part = self._session_of(uid) if uid in KITCHEN_HOME_USES else None
            use = self._uses.get(uid)
            if use is not None and _restarts(use.part, part):
                await self._end_all(self._uses.pop(uid))  # R9.1: a new check, or another slot
                self._forget(uid)
                use = None
            if use is not None:
                use.part = part  # R9.1: "Keep watching" moves `until` on, the state goes on
                continue
            try:
                case = self._registry[uid]()
                checks = _checks(case, part, self._mono())
                self._uses[uid] = _Use(uid, case, part=part, checks=checks)
            except Exception as exc:  # noqa: BLE001
                log.info("a home use case could not start", extra={"use": uid,
                         "error": type(exc).__name__})  # fmt: skip

    def _rate(self) -> float:
        rates = [BY_ID[u.id].rate for u in self._live()]
        for use in self._live():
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

    def _look(
        self,
        frame: Frame,
        asks: Mapping[str, tuple[MeasureAsk, ...]] | None = None,
        due: Sequence[_Use] | None = None,
    ) -> Look:
        """On the worker thread: the only code that touches the frame (R9.1: and `measure`, in
        the asked regions only)."""
        start = time.perf_counter()
        wants = {t for u in (self._uses.values() if due is None else due) for t in u.tasks}
        pose = self._pose if "pose" in wants else None
        raw = pose.bodies(frame) if pose is not None else []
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
        measures: dict[str, dict[str, dict[str, Any]]] = {}
        for uid, regions in (asks or {}).items():
            if regions and self._measure is not None:
                try:
                    measures[uid] = measured(self._measure.measure(frame, regions, uid), regions)
                except Exception as exc:  # noqa: BLE001 - one coach's regions, not the look
                    log.info("measure failed", extra={"use": uid, "error": type(exc).__name__})
        quality = quality_of(frame)
        ms = int((time.perf_counter() - start) * 1000)
        aspect = frame.width / frame.height if frame.width > 0 and frame.height > 0 else None
        return Look(frame.at, ms, quality, bodies, things, aspect, measures)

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

    async def _use(self, look: Look, due: Sequence[_Use] | None = None,
                   asks: Mapping[str, tuple[MeasureAsk, ...]] | None = None) -> None:  # fmt: skip
        now = look.at
        asks = asks or {}
        self._looks.append(self._mono())
        regions = [a.box for r in asks.values() for a in r]
        self._needles = needles([pts for _, _, pts in look.bodies], look.objects or (), regions)
        base = {"at": int(now), "ms": look.ms, "device": "home", "ok": True,
                "quality": look.quality, "aspect": look.aspect}  # fmt: skip
        picked = [(t, w, p) for t, w, p in look.bodies if self._picks(w)]
        for use in self._uses.values() if due is None else due:
            if "pose" in use.tasks:
                for track, who, points in picked:
                    pose = {**base, "task": "pose", "v": 2, "data": {"points": list(points)},
                            "track": track, "who": who}  # fmt: skip
                    use.feed(track, pose, who, now)
            self._feed_rest(use, look, base, asks.get(use.id, ()))
        for use in self._uses.values():
            for key, body in list(use.states.items()):
                away = "pose" in use.tasks and now - body.seen > LOST_S
                if away and not self._parks(use, body, now):
                    await self._end(use, key)
                    continue
                await self._report(use, key, body, now, quiet=away)

    def _feed_rest(self, use: _Use, look: Look, base: Mapping[str, Any],
                   asks: Sequence[MeasureAsk]) -> None:  # fmt: skip
        """Objects (R8) and the regions' numbers (R9.1) into a use case's states. R9.1: without
        pose a coach follows no one, so its Results are his ("me"), in its one state; a kitchen
        session's carry `setup`, and only the objects inside its asked regions (dropped here)."""
        now, posed = look.at, "pose" in use.tasks
        extra: dict[str, Any] = {} if posed else {"who": "me"}
        if use.part is not None:
            extra["setup"] = self._setup(use)
        if look.objects is not None and "objects" in use.tasks:
            found = [t for t in look.objects if use.part is None or inside(t, asks)]
            things = {**base, "task": "objects", "v": 1, "data": {"objects": found}, **extra}
            for key in list(use.states) if posed else [ONE]:
                body = use.states.get(key)
                use.feed(key, things, body.who if body else ("" if posed else "me"), now,
                         seen=not posed)  # fmt: skip
        if "measure" in use.tasks and not posed:
            regions = dict(look.measures.get(use.id, {}))
            got = {**base, "task": "measure", "v": 1, "data": {"regions": regions}, **extra}
            use.feed(ONE, got, "me", now)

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
        """Its 15-minute tally (an all-day coach; R9.1: or its own `tally_every_s`) and its view;
        `quiet`: out of view (parked), so no view goes up but its tally's, which says so. R9.1: an
        urgent view (a safety line) goes up at once, at most one in `URGENT_EVERY_S`; a coach's
        own `view_every_s` refreshes its view."""
        out = self._summary(use, body)
        if quiet:
            out = {**out, "view": [dict(AWAY_VIEW)]}
        every = TALLY_EVERY_S if use.id in ALL_DAY else _num(use.case, "tally_every_s", 0.0)
        if every > 0 and now - body.tally_at >= every:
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
        if view is not None and _urgent(view):
            if now - body.urgent_at >= URGENT_EVERY_S:
                body.urgent_at = now
                await self._send(use, key, body, out, now, with_tally=False)
            return
        changed = view is not None and view != body.view
        refresh = max(VIEW_EVERY_S, _num(use.case, "view_every_s", VIEW_REFRESH_S))
        due = now - body.view_at >= (VIEW_EVERY_S if changed else refresh)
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
    "CHECK_GAP_S",
    "CHECK_LOOKS",
    "NO_MEASURE",
    "URGENT_EVERY_S",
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
