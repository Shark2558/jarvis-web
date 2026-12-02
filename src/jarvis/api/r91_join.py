# src/jarvis/api/r91_join.py
"""R9.1 I1 join (docs/plans/r9-1-integration/I1-NOTES.md): the kitchen camera's parts joined to the
app, after R8's and R9's joins (`r91_wiring.join_r91` calls `join`).

- **The ports** on `app.state.kitchen_camera` (`KitchenCameraApp`): builder G's lists and prep plans
  and builder H's step tags (`wire_r91`), each change pushed to the laptop at once; H's sessions
  (`JoinedSessions`: H's `Sessions` with the join's gate and push, and his tiffin answer kept with
  its check); `camera` (builder F's `kitchen_view` in builder E's shape) and `live` (HomeLive's
  newest kitchen view per coach, `{use, at, view}`).
- **The coach part** (`KitchenJoin.extend` on R8's `CoachSwitches.kitchen`): his sessions,
  `allowed` and Privacy's `forget_rev`, laid over the desk coaches, so every heartbeat reply and
  every push carries them. A kitchen document that can't be read keeps the last one read (a
  running boil-over watch never stops on a blip).
- **The coach reports** (R8's `CoachReports.amend` / `.after`): H's `Sessions.amend` (his "Not
  boiling over" taps, prep's ticks through G's `fold_answers`), a tiffin check that asks him held
  until his answer (`coach.kitchen.held`), then the boil-over warning pushed as one urgent alert
  (H's `BoilAlerts` over the policy's alert sink: Web Push and Telegram's urgent bucket).
- **Privacy's set-ups row**: the heartbeat's counts and Forget (`KitchenForget`: a `forget_rev`
  that only grows, pushed at once). **Vitals** (`KitchenCameras`): the kitchen camera's line
  from F's view ("Seen 2 min ago, 2 frames a second").

Nothing here makes a network call of its own, reads a picture or reaches a stove or any home
device; his list words and recipe steps never go to the laptop.
"""

from __future__ import annotations

import dataclasses
import time
from collections.abc import Awaitable, Callable, Mapping, Sequence
from datetime import UTC, datetime
from typing import Any

from fastapi import FastAPI

from jarvis.api import r91_wiring as W
from jarvis.api.kitchen_camera import KitchenCameraApp
from jarvis.api.r8_wiring import LateCameras
from jarvis.camera.kitchen_seen import camera_view
from jarvis.camera.spots import Spots
from jarvis.coach.kitchen.boil_alert import BoilAlerts
from jarvis.coach.kitchen.held import HeldChecks
from jarvis.coach.kitchen.lists import ListService
from jarvis.coach.kitchen.models import KitchenCamera, PrepPlan, StepTag, TiffinList
from jarvis.coach.kitchen.prep_plan import PrepPlanService
from jarvis.coach.kitchen.sessions import Gate, Push, Sessions
from jarvis.coach.kitchen.steps import StepTagsService
from jarvis.coach.kitchen.store import KitchenCameraStore
from jarvis.coach.live import Wanted
from jarvis.coach.usecases import KITCHEN_HOME_USES
from jarvis.config import Settings
from jarvis.home.ports import MAX_REV, CoachReport, SetupCount
from jarvis.keyring import Keyring
from jarvis.logging import get_logger
from jarvis.storage.docs import Docs

log = get_logger(__name__)

Counts = Callable[[str], Awaitable[tuple[SetupCount, ...]]]


async def _pushed(push: Push, uid: str) -> None:
    try:
        await push(uid)
    except Exception as exc:  # noqa: BLE001 - saved; the laptop catches up at its next heartbeat
        log.warning("the kitchen camera's part was not pushed", extra={"error": type(exc).__name__})


# ---- the ports, each change pushed ---------------------------------------------------------------
class PushedLists(ListService):
    def __init__(self, store: KitchenCameraStore, push: Push) -> None:
        super().__init__(store)
        self._push = push

    async def put(self, uid: str, n: int, raw: Mapping[str, Any]) -> TiffinList:
        got = await super().put(uid, n, raw)
        await _pushed(self._push, uid)
        return got

    async def delete(self, uid: str, n: int) -> bool:
        gone = await super().delete(uid, n)
        await _pushed(self._push, uid)
        return gone


class PushedPlans(PrepPlanService):
    def __init__(self, base: PrepPlanService, push: Push) -> None:
        super().__init__(base._store, base._recipes)  # noqa: SLF001 - G's, rebuilt with a push
        self._push = push

    async def put(self, uid: str, recipe: str, raw: Mapping[str, Any]) -> PrepPlan:
        got = await super().put(uid, recipe, raw)
        await _pushed(self._push, uid)
        return got


class PushedSteps(StepTagsService):
    def __init__(self, store: KitchenCameraStore, push: Push) -> None:
        super().__init__(store)
        self._push = push

    async def put(self, uid: str, recipe: str, raw: Mapping[str, Any]) -> StepTag:
        got = await super().put(uid, recipe, raw)
        await _pushed(self._push, uid)
        return got


class JoinedSessions(Sessions):
    """H's sessions; his answer to a tiffin check is also kept with that check (`held`)."""

    def __init__(self, store: KitchenCameraStore, *, gate: Gate, push: Push, held: HeldChecks,
                 now: Callable[[], float] = time.time) -> None:  # fmt: skip
        super().__init__(store, gate=gate, push=push, now=now)
        self._held = held

    async def answer(self, uid: str, raw: Mapping[str, Any]) -> dict[str, Any]:
        got = await super().answer(uid, raw)
        if raw.get("use") == "tiffin":
            part = raw.get("part")
            place = f"c{part}" if isinstance(part, int) else str(part)
            await self._held.answer(uid, place, str(raw.get("answer")))
        return got


# ---- Privacy's Forget ----------------------------------------------------------------------------
class KitchenForget:
    """Privacy's "Forget" of the laptop's set-ups: `forget_rev` (centiseconds, only growing, even
    after his lists were deleted) kept in the sealed document, then pushed; the laptop deletes its
    file once (builder F's `SetupStore.apply_forget`). Returns how many set-ups it held."""

    def __init__(self, store: KitchenCameraStore, counts: Counts, push: Push, *,
                 clock: Callable[[], float] = time.time) -> None:  # fmt: skip
        self._store, self._counts, self._push, self._clock = store, counts, push, clock

    async def forget(self, uid: str) -> int:
        held = len(await self._counts(uid))
        now = self._clock()

        def change(cur: KitchenCamera) -> tuple[KitchenCamera, int]:
            rev = min(MAX_REV, max(cur.forget_rev + 1, int(now * 100)))
            return cur.model_copy(update={"forget_rev": rev}), rev

        await self._store.change(uid, change)
        await _pushed(self._push, uid)
        return held


# ---- the join ------------------------------------------------------------------------------------
class KitchenJoin:
    """The join's readers and hooks for one app (see the module's words)."""

    def __init__(self, app: FastAPI, k: KitchenCameraApp, *, alerts: BoilAlerts | None,
                 clock: Callable[[], float] = time.time) -> None:  # fmt: skip
        self._app, self.k, self.store, self.alerts = app, k, k.store, alerts
        self._clock = clock
        self._docs: dict[str, KitchenCamera] = {}
        self.held = HeldChecks(self._keep, clock=clock)
        self._view = camera_view(self._spots_of, self._status_of, now=clock)
        self._forget = KitchenForget(self.store, self.counts, self.push, clock=clock)

    # -- what the app knows: his camera setup, the heartbeat, his kitchen document
    async def _spots_of(self, uid: str) -> Spots | None:
        setup = getattr(self._app.state, "camera_setup", None)
        return await setup.spots.get(uid) if setup is not None else None

    async def _status_of(self, uid: str) -> Any:
        return await W.home_status(self._app, uid)

    async def _doc(self, uid: str) -> KitchenCamera:
        if not self.store.sealed:
            return KitchenCamera()
        try:
            doc = await self.store.get(uid)
        except Exception:
            last = self._docs.get(uid)
            if last is None:
                raise  # the switches keep HomeLive's last push
            log.warning("the kitchen camera record is unreadable: its last read is used")
            return last
        self._docs[uid] = doc
        return doc

    # -- the readers
    async def view(self, uid: str) -> dict[str, Any]:
        return await self._view(uid)

    async def camera(self, uid: str) -> dict[str, Any] | None:
        return W.screen_camera(await self.view(uid))

    async def gate(self, uid: str, use: str, slot: int) -> str | None:
        return W.gate_words(await self.view(uid), use, slot)

    async def live(self, uid: str) -> list[dict[str, Any]]:
        await self.held.flush_due(uid)
        coach = getattr(self._app.state, "coach", None)
        home = getattr(coach, "home", None)
        if home is None:
            return []
        out: list[dict[str, Any]] = []
        for use in KITCHEN_HOME_USES:
            bodies: Sequence[Mapping[str, Any]] = home.live(uid, use)
            if bodies:
                newest = max(bodies, key=lambda b: float(b.get("at", 0.0)))
                out.append({"use": use, "at": newest["at"], "view": list(newest["view"])})
        return out

    async def counts(self, uid: str) -> tuple[SetupCount, ...]:
        part = W.kitchen_part(await self._status_of(uid))
        return tuple(part.setups) if part is not None else ()

    async def forget(self, uid: str) -> int:
        return await self._forget.forget(uid)

    # -- the hooks on R8's switches and reports
    async def push(self, uid: str) -> None:
        sw = getattr(self._app.state, "coach_switches", None)
        if sw is not None:
            await _pushed(sw.push, uid)

    async def extend(self, uid: str, spots: Spots, desk: Wanted) -> Wanted:
        doc = await self._doc(uid)
        status = await self._status_of(uid)
        return W.kitchen_wanted(desk, spots, doc, status, self._clock())

    async def amend(self, uid: str, report: CoachReport) -> CoachReport:
        await self.held.flush_due(uid)
        if report.use not in KITCHEN_HOME_USES:
            return report
        sessions = self.k.sessions
        if isinstance(sessions, Sessions):
            report = sessions.amend(uid, report)
        return await self.held.take(uid, report)

    async def after(self, uid: str, report: CoachReport) -> None:
        if self.alerts is not None:
            await self.alerts.warn(uid, report)

    async def _keep(self, uid: str, report: CoachReport) -> None:
        coach = getattr(self._app.state, "coach", None)
        if coach is None or report.tally is None:
            return
        await coach.store.keep(uid, report.use, report.who or "me", report.session,
                               dict(report.tally))  # fmt: skip

    async def aclose(self) -> None:
        await self.held.aclose()


class KitchenCameras(LateCameras):
    """Vitals' camera lines (R8's), the kitchen camera's from builder F's view: seen when the kit
    last reported it, and its frames a second while a coach looks."""

    async def lines(self, uid: str) -> Sequence[Any]:
        lines = list(await super().lines(uid))
        join = getattr(self._app.state, "kitchen_join", None)
        if not isinstance(join, KitchenJoin) or not lines:
            return lines
        try:
            view = await join.view(uid)
        except Exception as exc:  # noqa: BLE001 - R8's lines still answer
            log.warning("kitchen camera health unreadable", extra={"error": type(exc).__name__})
            return lines
        cam = view.get("camera") or {}
        seen, fps = view.get("seen_at"), view.get("fps")
        return [
            dataclasses.replace(x, last_seen=seen, fps=fps) if x.camera == cam.get("id") else x
            for x in lines
        ]


def join(app: FastAPI, s: Settings, docs: Docs) -> KitchenCameraApp | None:
    st = app.state
    found = getattr(st, "helpers_now", None)
    now: Callable[[], datetime] = found if callable(found) else (lambda: datetime.now(UTC))
    st.kitchen_join = None
    k = W.wire_r91(app, s, docs, Keyring.from_settings(s), now)
    if k is None:
        return None
    sink = getattr(st, "alerts", None)
    j = KitchenJoin(app, k, alerts=BoilAlerts(sink) if sink is not None else None)
    k.camera, k.live = j.camera, j.live
    k.lists = PushedLists(k.store, j.push)
    if isinstance(k.plans, PrepPlanService):
        k.plans = PushedPlans(k.plans, j.push)
    k.steps = PushedSteps(k.store, j.push)
    k.sessions = JoinedSessions(k.store, gate=j.gate, push=j.push, held=j.held)
    sw = getattr(st, "coach_switches", None)
    if sw is not None:
        sw.kitchen = j.extend
    reports = getattr(st, "coach_reports", None)
    if reports is not None:
        reports.amend, reports.after = j.amend, j.after
    st.kitchen_join = j
    return k


__all__ = [
    "JoinedSessions",
    "KitchenCameras",
    "KitchenForget",
    "KitchenJoin",
    "PushedLists",
    "PushedPlans",
    "PushedSteps",
    "join",
]
