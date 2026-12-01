# src/jarvis/api/r91_wiring.py
"""R9.1 on the app: I0's skeleton (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 7.1, seam S10),
completed at R9.1's I1 join. The builders' parts stay in their own modules; this one builds them
on `app.state` and joins them to R8's home camera path.

- `install_r91_routes(app)`: the kitchen camera's routes (`api/kitchen_camera.py`,
  `/v1/kitchen/camera`; 404 `kitchen_camera_off` until `wire_r91` runs at I1's join).
- `wire_r91(app, s, docs, keyring, now)`: `app.state.kitchen_camera`, a `KitchenCameraApp` over
  the sealed store (`kitchen_camera` under the keyring's `kitchen` purpose); None when
  `kitchen_camera_enabled` is off. I1 adds every builder's port (G's lists and prep plans, H's
  sessions, step tags and boil-over alert) and the `camera` and `live` readers.
- The coach part (G41, G75; plan 4.3): `kitchen_uses` (each home camera set for the kitchen, its
  own coach switch on and looking allowed, gets the uses of his running kitchen sessions: at most
  `MAX_HOME_USES`, boil-over first), `wanted_of` (R8's desk coaches and these), `kitchen_parts`
  (each running session as the laptop sees it: numbers and fixed labels), `allowed_cameras` (the
  home cameras that may look now: the set-up still) and `coach_part` (R8's `CoachState` with the
  three new fields; "cameras off" sends no session).
- The kitchen camera in Camera -> Cameras and Vitals (it is never in Frigate, so R8's lists, made
  from the alarm's cameras and Frigate's stats, never had it): `vision_cameras` and
  `vision_seen` read the heartbeat's `homevisions`; `home_cameras` and `home_seen` add them to
  R8's readers (I1 hands these to the camera setup in place of R8's).
- `r91_privacy_sources(app)`: Privacy's two rows (Your kitchen camera lists; Kitchen set-ups on
  the home laptop).

Nothing here makes a network call; nothing here ever reaches a stove or any home device.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable, Mapping
from datetime import datetime
from typing import Any

from fastapi import FastAPI
from pydantic import ValidationError

from jarvis.api import r8_wiring as r8
from jarvis.api.kitchen_camera import KitchenCameraApp
from jarvis.api.kitchen_camera import router as kitchen_camera_router
from jarvis.camera.spots import Spots, home_uses, looking_allowed
from jarvis.coach.kitchen.models import KitchenCamera, part_of
from jarvis.coach.kitchen.privacy import Counts, Forget, kitchen_camera_privacy
from jarvis.coach.kitchen.store import KitchenCameraStore
from jarvis.coach.live import Wanted
from jarvis.coach.target import TrackTarget
from jarvis.coach.usecases import KITCHEN_HOME_USES
from jarvis.config import Settings
from jarvis.home.ports import MAX_HOME_USES, CoachState, HomeVisionPart, KitchenPart
from jarvis.keyring import Keyring
from jarvis.logging import get_logger
from jarvis.privacy.sources import CallbackSource
from jarvis.storage.docs import Docs

log = get_logger(__name__)

ROUTERS = (kitchen_camera_router,)
KITCHEN_SPOT = "kitchen"
# which kitchen sessions go to the laptop first when more than four run (safety first)
PRIORITY: tuple[str, ...] = ("boil-over", "cook-steps", "batter", "prep", "tiffin", "latch")
KITCHEN_LABEL, HOME_LABEL = "Kitchen camera", "Home camera"
Labels = Callable[[str], Awaitable[Mapping[str, str]]]
Seen = Callable[[str], Awaitable[Mapping[str, float]]]


def install_r91_routes(app: FastAPI) -> None:
    for router in ROUTERS:
        app.include_router(router)


def wire_r91(
    app: FastAPI,
    s: Settings,
    docs: Docs,
    keyring: Keyring | None,
    now: Callable[[], datetime],
) -> KitchenCameraApp | None:
    if not s.kitchen_camera_enabled:
        app.state.kitchen_camera = None
        return None
    store = KitchenCameraStore(docs, keyring, prefix=s.firestore_prefix, now=now)
    app.state.kitchen_camera = found = KitchenCameraApp(store=store)
    return found


# ---- the coach part: the kitchen's sessions ------------------------------------------------------
def _running(doc: KitchenCamera, now: float) -> list[Any]:
    live = [s for s in doc.sessions if s.until > now]
    return sorted(live, key=lambda s: PRIORITY.index(s.use))


def kitchen_uses(spots: Spots, doc: KitchenCamera, now: float) -> dict[str, tuple[str, ...]]:
    """Each home camera set for the kitchen that may run a coach now (its coach switch on, not
    off, not in a room off or "never", not "cameras off") gets his running sessions' uses."""
    uses = tuple(s.use for s in _running(doc, now))[:MAX_HOME_USES]
    kitchen = {c.id: uses for c in spots.cameras if c.kind == "home" and c.spot == KITCHEN_SPOT}
    return home_uses(spots, kitchen)


def wanted_of(
    spots: Spots, target: TrackTarget, me: str | None, doc: KitchenCamera, now: float
) -> Wanted:
    """R8's `wanted_of` (the desk coaches) with the kitchen's sessions beside them."""
    desk = r8.wanted_of(spots, target, me)
    uses = {**dict(desk.uses), **kitchen_uses(spots, doc, now)}
    return Wanted.of(uses, target, spots.all_off, me)


def kitchen_parts(doc: KitchenCamera, now: float) -> tuple[KitchenPart, ...]:
    """His running sessions as the laptop sees them (numbers and fixed labels only)."""
    return tuple(part_of(s, doc) for s in _running(doc, now))


def allowed_cameras(spots: Spots) -> tuple[str, ...]:
    """The home cameras that may look now (the set-up still needs it; D4's no-cloud gate is the
    laptop's own)."""
    return tuple(c.id for c in spots.cameras if c.kind == "home" and looking_allowed(spots, c.id))


def coach_part(
    state: CoachState, spots: Spots, doc: KitchenCamera, now: float, *, forget_rev: int = 0
) -> CoachState:
    """R8's coach part with R9.1's three fields; "cameras off" sends no kitchen session."""
    kitchen = () if state.all_off else kitchen_parts(doc, now)
    return CoachState.model_validate(
        {
            **state.model_dump(),
            "kitchen": kitchen,
            "allowed": allowed_cameras(spots),
            "forget_rev": forget_rev,
        }  # fmt: skip
    )


# ---- the kitchen camera in Camera -> Cameras and Vitals (from the heartbeat) ---------------------
def _vision_parts(parts: Mapping[str, Any] | None) -> list[HomeVisionPart]:
    raw = (parts or {}).get("homevisions") or []
    out = []
    for item in raw if isinstance(raw, list) else []:
        try:
            out.append(HomeVisionPart.model_validate(item))
        except ValidationError:
            continue
    return [p for p in out if p.camera is not None]


def vision_cameras(parts: Mapping[str, Any] | None) -> dict[str, str]:
    """The heartbeat's runtimes' cameras -> a label (the kitchen camera's set-ups or coaches
    name it "Kitchen camera")."""
    out: dict[str, str] = {}
    for p in _vision_parts(parts):
        kitchen = bool(p.setups) or bool(set(p.uses) & set(KITCHEN_HOME_USES))
        out[str(p.camera)] = KITCHEN_LABEL if kitchen else HOME_LABEL
    return out


def vision_seen(parts: Mapping[str, Any] | None, last_seen_at: float | None) -> dict[str, float]:
    """Each runtime that is looking now -> when the kit last said so."""
    if last_seen_at is None:
        return {}
    return {str(p.camera): float(last_seen_at) for p in _vision_parts(parts) if p.running}


async def _status(app: FastAPI, uid: str) -> Any:
    store = getattr(app.state, "home_store", None)
    try:
        return await store.status(uid) if store is not None else None
    except Exception as exc:  # noqa: BLE001 - a list is a convenience: R8's still answers
        log.warning("home status unreadable", extra={"error": type(exc).__name__})
        return None


def home_cameras(app: FastAPI) -> Labels:
    """R8's home camera list (the alarm's cameras) with the heartbeat's runtimes' cameras."""
    r8_cameras = r8._home_cameras(app)  # noqa: SLF001 - R8's reader, extended here

    async def cameras(uid: str) -> Mapping[str, str]:
        status = await _status(app, uid)
        found = vision_cameras(status.parts if status is not None else None)
        return {**found, **(await r8_cameras(uid))}

    return cameras


def home_seen(app: FastAPI) -> Seen:
    """R8's "seen" (Frigate's cameras) with the heartbeat's looking runtimes."""
    r8_seen = r8._home_seen(app)  # noqa: SLF001

    async def seen(uid: str) -> Mapping[str, float]:
        status = await _status(app, uid)
        parts = status.parts if status is not None else None
        found = vision_seen(parts, status.last_seen_at if status is not None else None)
        return {**found, **(await r8_seen(uid))}

    return seen


def r91_privacy_sources(
    app: FastAPI, counts: Counts | None = None, forget: Forget | None = None
) -> tuple[CallbackSource, ...]:
    found = getattr(app.state, "kitchen_camera", None)
    if not isinstance(found, KitchenCameraApp):
        return ()
    return kitchen_camera_privacy(found.store, counts, forget)


__all__ = [
    "PRIORITY",
    "ROUTERS",
    "allowed_cameras",
    "coach_part",
    "home_cameras",
    "home_seen",
    "install_r91_routes",
    "kitchen_parts",
    "kitchen_uses",
    "r91_privacy_sources",
    "vision_cameras",
    "vision_seen",
    "wanted_of",
    "wire_r91",
]
