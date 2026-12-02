# src/jarvis/api/r91_wiring.py
"""R9.1 on the app: I0's skeleton (docs/plans/r9-1-kitchen-camera.md v9.1.1 section 7.1, seam S10),
completed at R9.1's I1 join (docs/plans/r9-1-integration/I1-NOTES.md). The builders' parts stay in
their own modules; this one builds them on `app.state` and joins them to R8's home camera path.

- `install_r91_routes(app)`: the kitchen camera's routes (`api/kitchen_camera.py`,
  `/v1/kitchen/camera`; 404 `kitchen_camera_off` without `kitchen_camera_enabled`).
- `wire_r91(app, s, docs, keyring, now)`: `app.state.kitchen_camera`, a `KitchenCameraApp` over
  the sealed store (`kitchen_camera` under the keyring's `kitchen` purpose) with builder G's
  lists and prep plans (over R11's saved recipes) and builder H's step tags; None when
  `kitchen_camera_enabled` is off. `join_r91(app, s, docs)` (the app's step, after R8's and R9's
  joins) adds H's sessions, the `camera` and `live` readers and the join's hooks on R8's switches
  and reports (`api/r91_join.py`).
- The coach part (G41, G75; plan 4.3): `kitchen_uses` (each home camera set for the kitchen, its
  own coach switch on and looking allowed, gets the uses of his kitchen sessions: running ones
  first, boil-over first, then one that ended in the last `END_GRACE_S` so its last tally is still
  his; at most `MAX_HOME_USES`), `kitchen_parts` (each RUNNING session as the laptop sees it:
  numbers and fixed labels), `allowed_cameras` (the home cameras that may look now: the set-up
  still), `forget_pending` (Privacy's "Forget", until the laptop's heartbeat shows its set-ups
  gone) and `kitchen_wanted` (R8's desk coaches with all of these: what the laptop is sent).
  I0's `wanted_of` and `coach_part` stay for their tests.
- The kitchen camera in Camera -> Cameras, Vitals and the screen (it is never in Frigate, so
  R8's lists, made from the alarm's cameras and Frigate's stats, never had it): `vision_cameras`
  and `vision_seen` read the heartbeat's `homevisions` (the kitchen's runtime is the one that is
  not the home camera's `homevision`); `home_cameras` and `home_seen` add them to R8's readers;
  `screen_camera` is builder E's shape of builder F's `kitchen_view`; `gate_words` is the
  sessions' gate (the camera's own words, then "mark it on the laptop first").
- `r91_privacy_sources(app)`: Privacy's two rows (Your kitchen camera lists; Kitchen set-ups on
  the home laptop), with the join's counts and Forget.

Nothing here makes a network call; nothing here ever reaches a stove or any home device.
"""

from __future__ import annotations

import dataclasses
from collections.abc import Awaitable, Callable, Mapping
from datetime import datetime
from typing import Any

from fastapi import FastAPI
from pydantic import ValidationError

from jarvis.api import r8_wiring as r8
from jarvis.api.kitchen_camera import KitchenCameraApp
from jarvis.api.kitchen_camera import router as kitchen_camera_router
from jarvis.camera.spots import Spots, home_uses, looking_allowed
from jarvis.coach.home import cook_steps
from jarvis.coach.kitchen.lists import ListService
from jarvis.coach.kitchen.models import KitchenCamera, Session, part_of
from jarvis.coach.kitchen.prep_plan import PrepPlanService, recipe_names
from jarvis.coach.kitchen.privacy import LISTS_ID, Counts, Forget, kitchen_camera_privacy
from jarvis.coach.kitchen.steps import StepTagsService
from jarvis.coach.kitchen.store import KitchenCameraStore
from jarvis.coach.live import Wanted
from jarvis.coach.target import TrackTarget
from jarvis.coach.usecases import KITCHEN_HOME_USES
from jarvis.config import Settings
from jarvis.helpers.kitchen.part import SERVICE as KITCHEN_SERVICE
from jarvis.helpers.kitchen.service import KitchenService
from jarvis.helpers.kitchen.store import KitchenStore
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
END_GRACE_S = 120.0  # a stopped or ended session's last tally is still his this long
FORGET_PENDING_S = 7 * 86400.0  # Privacy's Forget is sent at most this long (a laptop away)
# the set-up kind each coach needs (builder F's `setups.USE_KIND`), and what the gate says
USE_KIND: dict[str, str] = {
    "tiffin": "box", "latch": "box", "prep": "prep",
    "boil-over": "pot", "cook-steps": "pot", "batter": "jar",
}  # fmt: skip
NOT_SET_UP: dict[str, str] = {
    "box": "Mark that tiffin box on the home laptop first, at localhost:8098/kitchen.",
    "clips": "Mark the box's lid clips on the home laptop first, at localhost:8098/kitchen.",
    "prep": "Mark your prep bowls on the home laptop first, at localhost:8098/kitchen.",
    "pot": "Mark that pot's rim on the home laptop first, at localhost:8098/kitchen.",
    "jar": "Mark that batter jar on the home laptop first, at localhost:8098/kitchen.",
}
# the camera states in which a session may start (F's `kitchen_seen.STATES`): "no_stream" tries
# again (the screen's watchdog says so if it still can't see); the rest say their own words
MAY_START = frozenset({"ready", "watching", "no_stream"})  # of `kitchen_seen.STATES`
Labels = Callable[[str], Awaitable[Mapping[str, str]]]
Seen = Callable[[str], Awaitable[Mapping[str, float]]]


def install_r91_routes(app: FastAPI) -> None:
    for router in ROUTERS:
        app.include_router(router)


def _kitchen_store(app: FastAPI, docs: Docs, keyring: Keyring | None, s: Settings,
                   now: Callable[[], datetime]) -> KitchenStore:  # fmt: skip
    """R11's kitchen document (his saved recipes): the part's own, else one over the same docs."""
    parts = getattr(app.state, "r11_parts", None) or {}
    found = parts.get("kitchen")
    svc = found.services.get(KITCHEN_SERVICE) if found is not None else None
    if isinstance(svc, KitchenService):
        return svc.store
    return KitchenStore(docs, keyring, prefix=s.firestore_prefix, now=now)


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
    recipes = recipe_names(_kitchen_store(app, docs, keyring, s, now))
    app.state.kitchen_camera = found = KitchenCameraApp(
        store=store,
        lists=ListService(store),
        plans=PrepPlanService(store, recipes),
        steps=StepTagsService(store),
    )
    return found


def join_r91(app: FastAPI, s: Settings, docs: Docs) -> KitchenCameraApp | None:
    """The app's step (after R8's and R9's joins): `wire_r91`, then the join's sessions, readers
    and hooks (`api/r91_join.py`, a late import: it builds on this module)."""
    from jarvis.api.r91_join import join

    return join(app, s, docs)


# ---- the coach part: the kitchen's sessions ------------------------------------------------------
def _order(s: Session) -> int:
    return PRIORITY.index(s.use)


def _running(doc: KitchenCamera, now: float) -> list[Session]:
    return sorted((s for s in doc.sessions if s.until > now), key=_order)


def _recent(doc: KitchenCamera, now: float) -> list[Session]:
    """Running sessions first, then those that ended in the last `END_GRACE_S` (their last
    tally: prep's Done, the batter's end, a stopped watch's minutes)."""
    ended = sorted((s for s in doc.sessions if now - END_GRACE_S < s.until <= now), key=_order)
    return [*_running(doc, now), *ended]


def kitchen_uses(spots: Spots, doc: KitchenCamera, now: float) -> dict[str, tuple[str, ...]]:
    """Each home camera set for the kitchen that may run a coach now (its coach switch on, not
    off, not in a room off or "never", not "cameras off") gets his sessions' uses."""
    uses = tuple(dict.fromkeys(s.use for s in _recent(doc, now)))[:MAX_HOME_USES]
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


def kitchen_part(status: Any) -> HomeVisionPart | None:
    """The kitchen camera's runtime in a heartbeat (`HomeStatus`), else None."""
    parts = _vision_parts(getattr(status, "parts", None))
    home = _home_camera(getattr(status, "parts", None))
    found = [p for p in parts if _is_kitchen(p, home)]
    return found[0] if found else None


def forget_pending(doc: KitchenCamera, status: Any, now: float) -> int:
    """Privacy's "Forget" (`doc.forget_rev`, centiseconds) while the laptop may not have obeyed
    it yet: until a heartbeat after it shows no set-up, and never longer than a week. Never sent
    after that, so a reinstalled kit's new marks are never forgotten by an old tap."""
    rev = doc.forget_rev
    if rev <= 0 or now - rev / 100 >= FORGET_PENDING_S:
        return 0
    seen = getattr(status, "last_seen_at", None)
    part = kitchen_part(status)
    done = seen is not None and seen > rev / 100 and (part is None or not part.setups)
    return 0 if done else rev


def kitchen_wanted(desk: Wanted, spots: Spots, doc: KitchenCamera, status: Any,
                   now: float) -> Wanted:  # fmt: skip
    """What the laptop is sent (`CoachSwitches.kitchen`): R8's desk coaches, his kitchen sessions
    on each kitchen camera that may coach (a session goes to the laptop only while it runs and
    only when a camera may run it), the cameras that may look now and Privacy's Forget."""
    granted = kitchen_uses(spots, doc, now)
    on = {u for uses in granted.values() for u in uses}
    kitchen = () if spots.all_off else tuple(p for p in kitchen_parts(doc, now) if p.use in on)
    target = TrackTarget(kind=desk.target, person=desk.person)  # type: ignore[arg-type]
    return Wanted.of(
        {**dict(desk.uses), **granted}, target, desk.all_off, desk.me,
        kitchen=kitchen, allowed=allowed_cameras(spots),
        forget_rev=forget_pending(doc, status, now),
    )  # fmt: skip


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


def _home_camera(parts: Mapping[str, Any] | None) -> str | None:
    """The home camera's runtime (R8's `homevision`), when a kit of R9.1 said which it is: the
    kitchen's runtime is then every other one (even before he marks a spot on it)."""
    found = (parts or {}).get("homevision")
    if not isinstance(found, Mapping):
        return None
    return str(found.get("camera") or "")


def _is_kitchen(p: HomeVisionPart, home: str | None) -> bool:
    if home is not None:
        return str(p.camera) != home
    return bool(p.setups) or bool(set(p.uses) & set(KITCHEN_HOME_USES))


def vision_cameras(parts: Mapping[str, Any] | None) -> dict[str, str]:
    """The heartbeat's runtimes' cameras -> a label ("Kitchen camera" for the kitchen's)."""
    home = _home_camera(parts)
    out: dict[str, str] = {}
    for p in _vision_parts(parts):
        out[str(p.camera)] = KITCHEN_LABEL if _is_kitchen(p, home) else HOME_LABEL
    return out


def vision_seen(parts: Mapping[str, Any] | None, last_seen_at: float | None) -> dict[str, float]:
    """Each runtime that is looking now, and the kitchen's while the kit reports it with nothing
    wrong (its stream is shut between sessions) -> when the kit last said so."""
    if last_seen_at is None:
        return {}
    home = _home_camera(parts)
    return {
        str(p.camera): float(last_seen_at)
        for p in _vision_parts(parts)
        if p.running or (home is not None and _is_kitchen(p, home) and p.why is None)
    }


async def home_status(app: FastAPI, uid: str) -> Any:
    """The home kit's last heartbeat (its `HomeStatus`), None when unreadable or not linked."""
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
        status = await home_status(app, uid)
        found = vision_cameras(status.parts if status is not None else None)
        return {**found, **(await r8_cameras(uid))}

    return cameras


def home_seen(app: FastAPI) -> Seen:
    """R8's "seen" (Frigate's cameras) with the heartbeat's runtimes."""
    r8_seen = r8._home_seen(app)  # noqa: SLF001

    async def seen(uid: str) -> Mapping[str, float]:
        status = await home_status(app, uid)
        parts = status.parts if status is not None else None
        found = vision_seen(parts, status.last_seen_at if status is not None else None)
        return {**found, **(await r8_seen(uid))}

    return seen


# ---- builder E's camera, from builder F's view; the sessions' gate -------------------------------
def screen_camera(view: Mapping[str, Any]) -> dict[str, Any] | None:
    """`GET /v1/kitchen/camera`'s `camera` as E's screen reads it: None (no kitchen camera) or
    `{id, label, on, passed, coach, looking, seen_at, fps, visual, setups, state, words, health,
    why?}`. `on` False also when its room or every camera is off (`why` says which); one the kit
    reports that he hasn't added is on, its coaches not allowed, `why` "add it"; `passed` None
    while the kit hasn't said; `why` the plain words whenever it can't look."""
    cam = view.get("camera")
    if not isinstance(cam, Mapping):
        return None
    state = str(view.get("state", ""))
    unknown = state in ("none", "not_added", "off", "waits_allow", "offline", "not_seen")
    out: dict[str, Any] = {
        "id": cam.get("id"),
        "label": cam.get("label"),
        "on": state != "off" and (bool(cam.get("on")) or state == "not_added"),
        "passed": None if unknown else state != "not_passed",
        "coach": bool(cam.get("coach")),
        "looking": state == "watching",
        "seen_at": view.get("seen_at"),
        "fps": view.get("fps"),
        "visual": cook_steps.VISUAL,  # D11: the gate's recorded answer
        "setups": list(view.get("setups") or []),
        "state": state,
        "words": view.get("words"),
        "health": view.get("health"),
    }
    if state not in ("ready", "watching", "waits_allow"):
        out["why"] = view.get("words")
    return out


def gate_words(view: Mapping[str, Any], use: str, slot: int) -> str | None:
    """May this coach start on this slot now? None, else the plain words why not: the camera's own
    (none yet, off and why, waiting for his tap, the laptop offline, the no-cloud check), then
    the set-up the heartbeat doesn't count (latch needs its clips)."""
    if str(view.get("state")) not in MAY_START:
        return str(view.get("words") or NOT_SET_UP[USE_KIND[use]])
    kind = USE_KIND[use]
    sets = [s for s in view.get("setups") or [] if isinstance(s, Mapping)]
    mine = [s for s in sets if s.get("kind") == kind and s.get("slot") == slot]
    if not mine:
        return NOT_SET_UP[kind]
    if use == "latch" and not any(int(s.get("clips") or 0) > 0 for s in mine):
        return NOT_SET_UP["clips"]
    return None


# ---- Privacy -------------------------------------------------------------------------------------
def r91_privacy_sources(
    app: FastAPI, counts: Counts | None = None, forget: Forget | None = None
) -> tuple[CallbackSource, ...]:
    """The two rows; the join's counts and Forget when it ran. Deleting his lists also ends any
    running session, so the laptop is told at once."""
    found = getattr(app.state, "kitchen_camera", None)
    if not isinstance(found, KitchenCameraApp):
        return ()
    join = getattr(app.state, "kitchen_join", None)
    counts = counts or (join.counts if join is not None else None)
    forget = forget or (join.forget if join is not None else None)
    rows = kitchen_camera_privacy(found.store, counts, forget)
    if join is None:
        return rows
    return tuple(_pushing(r, join.push) if r.id == LISTS_ID else r for r in rows)


def _pushing(row: CallbackSource, push: Callable[[str], Awaitable[None]]) -> CallbackSource:
    delete = row.delete_fn
    if delete is None:
        return row

    async def deleted(uid: str) -> Any:
        got = await delete(uid)
        await push(uid)
        return got

    return dataclasses.replace(row, delete_fn=deleted)


__all__ = [
    "END_GRACE_S",
    "FORGET_PENDING_S",
    "NOT_SET_UP",
    "PRIORITY",
    "ROUTERS",
    "allowed_cameras",
    "coach_part",
    "forget_pending",
    "gate_words",
    "home_cameras",
    "home_seen",
    "home_status",
    "install_r91_routes",
    "join_r91",
    "kitchen_part",
    "kitchen_parts",
    "kitchen_uses",
    "kitchen_wanted",
    "r91_privacy_sources",
    "screen_camera",
    "vision_cameras",
    "vision_seen",
    "wanted_of",
    "wire_r91",
]
