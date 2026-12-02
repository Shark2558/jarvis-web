# src/jarvis/camera/kitchen_seen.py
"""R9.1 (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.3, 4.9, D4; G41, G75; builder F): the kitchen
camera as the cloud sees it, from the home kit's heartbeat (`HeartbeatParts.homevisions`, one part
per runtime on the laptop) and his camera setup (`jarvis.camera.spots`). The kitchen camera is
never in Frigate, so R8's camera lists and health (the alarm's cameras, Frigate's stats) never had
it; this is where Camera -> Kitchen -> Kitchen camera (`GET /v1/kitchen/camera`'s `camera`),
Camera -> Cameras and Vitals read it.

    kitchen_view(spots, status, now) -> {camera, state, words, fps, uses, seen_at, setups, health}

`state` is one of `STATES`, `words` its plain line: no kitchen camera yet; one the kit reports
that he has not added; off (every camera, its own switch, its room, or "never": `why_off`'s
words); waiting for his "Allow the kitchen coaches"; the home laptop offline; not reported by the
kit yet (an older kit); the no-cloud check not passed (D4, the laptop's own `why`); its stream not
answering; ready (its stream shut until a coach starts); watching. Numbers and fixed words only:
never an address, a region or a picture (the heartbeat carries none). `health_line` is Vitals'
"Kitchen camera: seen 2 min ago, 2 frames a second". `camera_view(spots_of, status_of)` is the
reader I1 hands the route (`KitchenCameraApp.camera`); a reader that fails is "offline", never a
crash.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Awaitable, Callable, Mapping
from typing import Any

from pydantic import ValidationError

from jarvis.camera.spots import Spots, looking_allowed, why_off
from jarvis.coach.home.kitchen_words import NOT_PASSED, WATCHING
from jarvis.home.ports import KITCHEN_SESSION_USES, HomeVisionPart

log = logging.getLogger(__name__)

KITCHEN_SPOT = "kitchen"
LABEL = "Kitchen camera"
STALE_S = 600.0  # a heartbeat older than this: the laptop is off, asleep or offline
STATES = (
    *("none", "not_added", "off", "waits_allow", "offline", "not_seen"),
    *("not_passed", "no_stream", "ready", "watching"),
)
NONE = (
    "No kitchen camera yet. Check one in Camera, Cameras (it must pass with its internet "
    "blocked), add it with the spot Kitchen, then mark its spots on the home laptop."
)
NOT_ADDED = "The home kit has a kitchen camera that isn't added yet: add it in Camera, Cameras."
WAITS_ALLOW = "Tap Allow the kitchen coaches in Camera, Cameras, to let it look."
OFFLINE = "Your home laptop is off, asleep or offline, so the kitchen camera can't look now."
NOT_SEEN = "The home kit hasn't reported the kitchen camera yet: update the home kit."
NO_STREAM = "The kitchen camera isn't sending a picture to the home laptop. Check that it is on."
READY = "Not looking: its stream is shut until a coach starts."
SpotsOf = Callable[[str], Awaitable[Spots | None]]
StatusOf = Callable[[str], Awaitable[Any]]


def _parts(raw: Mapping[str, Any] | None) -> list[HomeVisionPart]:
    found = (raw or {}).get("homevisions") or []
    out: list[HomeVisionPart] = []
    for item in found if isinstance(found, list) else []:
        try:
            part = HomeVisionPart.model_validate(item)
        except ValidationError:
            continue
        if part.camera is not None:
            out.append(part)
    return out


def home_camera_of(raw: Mapping[str, Any] | None) -> str | None:
    """R9.1 I1: the home camera's runtime (`homevision`), which a kit of R9.1 always reports: every
    other runtime is the kitchen's, even before he marks a spot on it. None from an older kit."""
    found = (raw or {}).get("homevision")
    return str(found.get("camera") or "") if isinstance(found, Mapping) else None


def is_kitchen(part: HomeVisionPart, home: str | None = None) -> bool:
    """The kitchen's runtime: not the home camera's; from an older kit, one with set-ups or kitchen
    coaches."""
    if home is not None:
        return str(part.camera) != home
    return bool(part.setups) or bool(set(part.uses) & set(KITCHEN_SESSION_USES))


def _state(spots: Spots | None, status: Any, part: HomeVisionPart | None, cam: Any,
           now: float) -> tuple[str, str]:  # fmt: skip
    if cam is None:
        return ("not_added", NOT_ADDED) if part is not None else ("none", NONE)
    assert spots is not None
    if not looking_allowed(spots, cam.id):
        return "off", why_off(spots, cam.id)
    if not cam.coach:
        return "waits_allow", WAITS_ALLOW
    seen = getattr(status, "last_seen_at", None)
    if (
        status is None
        or getattr(status, "state", "") == "offline"
        or seen is None
        or now - seen > STALE_S
    ):
        return "offline", OFFLINE
    if part is None:
        return "not_seen", NOT_SEEN
    if part.why == "not_passed":
        return "not_passed", NOT_PASSED
    if part.why == "no_stream":
        return "no_stream", NO_STREAM
    return ("watching", WATCHING) if part.running else ("ready", READY)


def kitchen_view(spots: Spots | None, status: Any, now: float) -> dict[str, Any]:
    """The kitchen camera's state from his setup and the home kit's last heartbeat."""
    cams = [
        c for c in (spots.cameras if spots else ()) if c.kind == "home" and c.spot == KITCHEN_SPOT
    ]
    cam = cams[0] if cams else None
    parts = _parts(getattr(status, "parts", None))
    if cam is not None:
        part = next((p for p in parts if p.camera == cam.id), None)
    else:  # one the kit reports for the kitchen, not added yet
        home = home_camera_of(getattr(status, "parts", None))
        part = next((p for p in parts if is_kitchen(p, home)), None)
    state, words = _state(spots, status, part, cam, now)
    if cam is not None:
        camera = {"id": cam.id, "label": cam.label, "on": cam.on, "coach": cam.coach}
    elif part is not None:
        camera = {"id": str(part.camera), "label": LABEL, "on": False, "coach": False}
    else:
        camera = None
    seen = getattr(status, "last_seen_at", None) if part is not None else None
    view = {
        "camera": camera,
        "state": state,
        "words": words,
        "fps": part.fps if part is not None and part.running else None,
        "uses": list(part.uses) if part is not None else [],
        "seen_at": seen,
        "setups": [s.model_dump(mode="json") for s in part.setups] if part is not None else [],
    }
    view["health"] = health_line(view, now)
    return view


def _ago(seconds: float) -> str:
    m = int(max(0.0, seconds) // 60)
    if m < 1:
        return "now"
    if m < 120:
        return f"{m} min ago"
    h = m // 60
    return f"{h} hours ago" if h < 48 else f"{m // 1440} days ago"


def health_line(view: Mapping[str, Any], now: float) -> str:
    """Vitals' line: "Kitchen camera: seen 2 min ago, 2 frames a second"."""
    seen = view.get("seen_at")
    if not isinstance(seen, int | float):
        return f"{LABEL}: not seen yet"
    line = f"{LABEL}: seen {_ago(now - float(seen))}"
    fps = view.get("fps")
    if isinstance(fps, int | float) and fps > 0:
        n = round(float(fps), 1)
        shown = int(n) if n == int(n) else n
        line += f", {shown} frame{'' if shown == 1 else 's'} a second"
    return line


def camera_view(
    spots_of: SpotsOf, status_of: StatusOf, *, now: Callable[[], float] = time.time
) -> Callable[[str], Awaitable[dict[str, Any]]]:
    """The route's camera reader (I1: `KitchenCameraApp.camera`)."""

    async def view(uid: str) -> dict[str, Any]:
        spots = status = None
        try:
            spots = await spots_of(uid)
            status = await status_of(uid)
        except Exception as exc:  # noqa: BLE001 - a reader that fails is "can't reach"
            log.warning("kitchen camera state unreadable", extra={"error": type(exc).__name__})
            spots = spots if isinstance(spots, Spots) else None
            if spots is None:
                return {**kitchen_view(None, None, now()), "state": "offline", "words": OFFLINE}
        return kitchen_view(spots, status, now())

    return view


__all__ = [
    "LABEL",
    "NONE",
    "NOT_ADDED",
    "NOT_SEEN",
    "NO_STREAM",
    "OFFLINE",
    "READY",
    "STATES",
    "WAITS_ALLOW",
    "camera_view",
    "health_line",
    "home_camera_of",
    "is_kitchen",
    "kitchen_view",
]
