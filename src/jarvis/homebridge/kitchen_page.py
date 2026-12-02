# src/jarvis/homebridge/kitchen_page.py
"""R9.1 seam S6 (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.5, D3 answered "on the home laptop
only", D5; ADR-71; builder F): the kitchen set-up page on the laptop's own local app,
`http://localhost:8098/kitchen`, beside the Faces page (`local_page.py`: the same server, bound
to 127.0.0.1 and published by the kit on the laptop's 127.0.0.1 only, its Host and Origin checks,
its sign-in code, its sessions and CSRF token, its no-cache headers and CSP; no remote anything).

He marks his spots once on a still from the kitchen camera, shown on this page only:

    GET    /kitchen                      the page (static/kitchen.html, in the console's look)
    GET    /kitchen/{name}               kitchen.js, kitchen.css and the console's own fonts
    POST   /kitchen/api/login            {code}: the Faces code; a session cookie for /kitchen
    POST   /kitchen/api/logout
    GET    /kitchen/api/setups           his set-ups to draw on a still, their counts, the camera
    POST   /kitchen/api/still            one JPEG from the kitchen camera, held in memory only
    DELETE /kitchen/api/still            the still dropped (also after a save or 10 minutes)
    PUT    /kitchen/api/setups/{kind}/{slot}     one step of one set-up (`jarvis.coach.home.setups`)
    DELETE /kitchen/api/setups/{kind}/{slot}     one set-up forgotten

- **The still** is refused (409, in plain words) when "cameras off", the camera or its room is
  off or "never", or the no-cloud check has not passed (`CoachState.allowed`, D4: the kitchen
  part's `still_refused()`). Taken, it is ONE frame: sent to this page as one JPEG and kept here
  as an array in memory only, for measuring his marks; never written, logged, sent to the cloud
  or put in an event; dropped by Cancel, by his next save, or after `STILL_KEEP_S`.
- **A step** (`PUT`, JSON: `{"step": ..., boxes in 0..1 of the frame}`) is measured on the held
  still into reference numbers (`jarvis.coach.home.measure.reference`: mean Lab, grey spread,
  edge strength and directions) and saved whole in the 0600 store: `box` (the box's outline, its
  compartments and the spots beside it, taken empty and open), `clips` (every clip shut), `open`
  (the same clips open, on a second still), `spots` (the prep bowls' spots), `rim` (the pot's rim
  box and the pot), `lid` (the rim with the lid on), `jar` (the jar's box and his three marks; no
  still needed). A clip under 24 x 24 pixels is refused with `TOO_SMALL` (D5).

Every write needs the session's CSRF token (`X-CSRF`). The kitchen part (`homevision.
KitchenCamera`) is found when a request arrives: `kitchen()` is the home vision plugin, its
`kitchen` attribute the kitchen camera's part (None: not in this bridge).
"""

from __future__ import annotations

import asyncio
import hmac
import importlib
import json
import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, Any, Literal

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from jarvis.coach.home import measure as M
from jarvis.coach.home.kitchen_words import TOO_SMALL
from jarvis.coach.home.setups import (
    AnySetup,
    Box,
    BoxSetup,
    Clip,
    JarSetup,
    Part,
    PotSetup,
    PrepSetup,
    Ref,
    Setups,
    SetupStore,
)
from jarvis.homebridge.local_page import (
    COOKIE,
    HEADERS,
    SESSION_S,
    STATIC,
    Login,
    Sessions,
    _plain,
    _reply,
)

log = logging.getLogger(__name__)

PAGE = "/kitchen"
ASSETS = {"kitchen.html": "text/html", "kitchen.js": "text/javascript", "kitchen.css": "text/css"}
# the console's own fonts (OFL), byte for byte (a test holds them equal to api/static/fonts)
FONTS = (
    *("orbitron-latin-600-normal.woff2", "orbitron-latin-700-normal.woff2"),
    *("rajdhani-latin-500-normal.woff2", "rajdhani-latin-600-normal.woff2"),
    *("rajdhani-latin-700-normal.woff2", "share-tech-mono-latin-400-normal.woff2"),
)
STILL_KEEP_S = 600  # the still is dropped after 10 minutes at most (D3)
MAX_BODY = 16 * 1024
JPEG_QUALITY = 85
Kind = Literal["box", "prep", "pot", "jar"]
Session = Callable[..., JSONResponse | None]

NOT_SET_UP = (
    "The kitchen camera isn't set up on this laptop yet: run the home kit's update and give it "
    "the kitchen camera's address."
)
NO_STILL = "Take a still first: the last one was dropped."
NO_PICTURE = "The kitchen camera didn't send a picture. Check that it is on, then try again."
NO_BOX = "Mark the box first: its outline, on a still with the box empty and open."
NO_CLIPS = "Mark the clips first, on a still with every clip shut."
NO_POT = "Mark the pot's rim first, with the pot on the burner."
BAD_MARKS = (
    "Those marks don't fit: each one inside the picture, and the jar's top above its bottom."
)


class StillRefused(Exception):
    """The kitchen camera may not give a still now; `words` say why (shown on the page)."""

    def __init__(self, words: str) -> None:
        super().__init__(words)
        self.words = words


# ---- the steps he saves --------------------------------------------------------------------------
class _Step(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    step: str


class BoxStep(_Step):
    step: Literal["box"]
    outline: Box
    compartments: list[Box] = Field(default_factory=list, max_length=8)
    beside: list[Box] = Field(default_factory=list, max_length=4)


class ClipsStep(_Step):
    step: Literal["clips"]
    clips: list[Box] = Field(min_length=1, max_length=6)


class OpenStep(_Step):
    step: Literal["open"]


class SpotsStep(_Step):
    step: Literal["spots"]
    spots: list[Box] = Field(min_length=1, max_length=8)


class RimStep(_Step):
    step: Literal["rim"]
    rim: Box
    pot: Box | None = None


class LidStep(_Step):
    step: Literal["lid"]


class JarStep(_Step):
    step: Literal["jar"]
    box: Box
    bottom: Annotated[float, Field(ge=0.0, le=1.0, allow_inf_nan=False)]
    level: Annotated[float, Field(ge=0.0, le=1.0, allow_inf_nan=False)]
    top: Annotated[float, Field(ge=0.0, le=1.0, allow_inf_nan=False)]


STEPS: dict[str, dict[str, type[_Step]]] = {
    "box": {"box": BoxStep, "clips": ClipsStep, "open": OpenStep},
    "prep": {"spots": SpotsStep},
    "pot": {"rim": RimStep, "lid": LidStep},
    "jar": {"jar": JarStep},
}
NEEDS_STILL = frozenset({"box", "clips", "open", "spots", "rim", "lid"})
SLOT_MAX = {"box": 5, "prep": 1, "pot": 3, "jar": 3}  # jarvis.coach.home.setups' limits


class _Conflict(Exception):
    def __init__(self, error: str, words: str, status: int = 409) -> None:
        super().__init__(words)
        self.error, self.words, self.status = error, words, status


# ---- the still, in memory only -------------------------------------------------------------------
@dataclass
class _Held:
    image: Any
    at: float
    token: int


class StillHolder:
    """At most one still, as an array in memory, for at most `STILL_KEEP_S` (never on disk)."""

    def __init__(self, clock: Callable[[], float]) -> None:
        self._clock = clock
        self._held: _Held | None = None
        self._lock = threading.Lock()
        self._n = 0

    def hold(self, image: Any) -> int:
        with self._lock:
            self._n += 1
            self._held = _Held(image, self._clock(), self._n)
            return self._n

    def get(self) -> Any:
        with self._lock:
            held = self._held
            if held is not None and self._clock() - held.at > STILL_KEEP_S:
                self._held = held = None
            return None if held is None else held.image

    def drop(self, token: int | None = None) -> None:
        with self._lock:
            if self._held is not None and (token is None or self._held.token == token):
                self._held = None


def _jpeg(image: Any) -> bytes:
    """One JPEG of the still, for this page only (OpenCV's encoder; nothing is written)."""
    cv = importlib.import_module("cv2")
    bgr = cv.cvtColor(image, cv.COLOR_RGB2BGR)
    ok, buf = cv.imencode(".jpg", bgr, [cv.IMWRITE_JPEG_QUALITY, JPEG_QUALITY])
    if not ok:
        raise ValueError("encode")
    return bytes(buf)


def _ref(image: Any, box: Box) -> Ref:
    return Ref.model_validate(M.reference(image, box.as_tuple()))


def _part(image: Any, box: Box) -> Part:
    return Part(box=box, empty=_ref(image, box))


def _built(
    cur: AnySetup | None, slot: int, step: _Step, image: Any, frame: tuple[int, int]
) -> AnySetup:
    """The set-up after one step, measured on the held still (`image`)."""
    if isinstance(step, BoxStep):
        clips = cur.clips if isinstance(cur, BoxSetup) else ()
        return BoxSetup(slot=slot, outline=_part(image, step.outline), clips=clips,
                        compartments=tuple(_part(image, b) for b in step.compartments),
                        beside=tuple(_part(image, b) for b in step.beside))  # fmt: skip
    if isinstance(step, ClipsStep):
        if not isinstance(cur, BoxSetup):
            raise _Conflict("no_box", NO_BOX)
        if any(b.small(frame) for b in step.clips):
            raise _Conflict("too_small", TOO_SMALL, 422)
        clips = tuple(Clip(box=b, shut=_ref(image, b)) for b in step.clips)
        return cur.model_copy(update={"clips": clips})
    if isinstance(step, OpenStep):
        if not isinstance(cur, BoxSetup) or not cur.clips:
            raise _Conflict("no_clips", NO_CLIPS)
        clips = tuple(c.model_copy(update={"open": _ref(image, c.box)}) for c in cur.clips)
        return cur.model_copy(update={"clips": clips})
    if isinstance(step, SpotsStep):
        return PrepSetup(slot=slot, spots=tuple(_part(image, b) for b in step.spots))
    if isinstance(step, RimStep):
        return PotSetup(slot=slot, rim=_part(image, step.rim), pot=step.pot)
    if isinstance(step, LidStep):
        if not isinstance(cur, PotSetup):
            raise _Conflict("no_pot", NO_POT)
        return cur.model_copy(update={"lid": _ref(image, cur.rim.box)})
    assert isinstance(step, JarStep)
    return JarSetup(slot=slot, box=step.box, bottom=step.bottom, level=step.level, top=step.top)


def _with(setups: Setups, kind: str, slot: int, new: AnySetup | None) -> Setups:
    """`setups` with one slot of one kind replaced (or removed when `new` is None), re-checked."""
    field = {"box": "boxes", "prep": "prep", "pot": "pots", "jar": "jars"}[kind]
    kept = [s for s in getattr(setups, field) if s.slot != slot]
    group = sorted([*kept, *([new] if new is not None else [])], key=lambda s: s.slot)
    return Setups.model_validate({**setups.model_dump(), field: [s.model_dump() for s in group]})


def _view(store: SetupStore | None) -> dict[str, Any]:
    setups = store.load() if store is not None else Setups()
    return {"setups": setups.model_dump(mode="json"),
            "counts": [c.model_dump(mode="json") for c in setups.counts()]}  # fmt: skip


async def _json(request: Request) -> dict[str, Any]:
    data = bytearray()
    async for chunk in request.stream():
        data.extend(chunk)
        if len(data) > MAX_BODY:
            raise _Conflict("too_big", BAD_MARKS, 413)
    try:
        body = json.loads(bytes(data) or b"{}")
    except ValueError:
        raise _Conflict("bad_request", BAD_MARKS, 422) from None
    if not isinstance(body, dict):
        raise _Conflict("bad_request", BAD_MARKS, 422)
    return body


def kitchen_routes(
    app: FastAPI,
    session: Session,
    sessions: Sessions,
    code: str,
    kitchen: Callable[[], Any] | None = None,
) -> None:
    """The kitchen page's routes on the local app. `kitchen` finds the home vision plugin when a
    request arrives; its `kitchen` attribute is the kitchen camera's part (or None)."""
    clock: Callable[[], float] = getattr(sessions, "_now", time.time)  # the page's own clock
    holder = StillHolder(clock)
    lock = asyncio.Lock()

    def part() -> Any:
        plugin = kitchen() if kitchen is not None else None
        return getattr(plugin, "kitchen", None) if plugin is not None else None

    def asset(name: str) -> Response:
        path = STATIC / name
        if not path.is_file():
            return _plain(404, "not_found", "No such page.")
        return FileResponse(path, media_type=ASSETS[name], headers=HEADERS)

    @app.get(PAGE)
    async def page() -> Response:
        return asset("kitchen.html")

    @app.get(PAGE + "/{name}")
    async def static(name: str) -> Response:
        if name in FONTS:
            path: Path = STATIC / "fonts" / name
            return FileResponse(path, media_type="font/woff2", headers=HEADERS)
        if name not in ASSETS or name == "kitchen.html":
            return _plain(404, "not_found", "No such page.")
        return asset(name)

    @app.post(PAGE + "/api/login")
    async def login(body: Login) -> JSONResponse:
        if sessions.locked():
            return _plain(429, "locked", "Too many wrong codes. Wait a minute.")
        if not hmac.compare_digest(body.code.encode(), code.encode()):
            sessions.failed()
            return _plain(401, "wrong_code", "That code isn't right.")
        token, csrf = sessions.start()
        out = _reply(200, {"csrf": csrf})
        out.set_cookie(
            COOKIE, token, max_age=SESSION_S, httponly=True, samesite="strict", path=PAGE
        )
        return out

    @app.post(PAGE + "/api/logout")
    async def logout(request: Request) -> JSONResponse:
        if (refused := session(request, write=True)) is not None:
            return refused
        holder.drop()
        sessions.end(request.cookies.get(COOKIE))
        return _reply(200, {"ok": True})

    @app.get(PAGE + "/api/setups")
    async def setups(request: Request) -> JSONResponse:
        if (refused := session(request)) is not None:
            return refused
        k = part()
        camera = None
        if k is not None:
            why = await asyncio.to_thread(k.still_refused)
            camera = {"id": k.camera, "still": why, "held": holder.get() is not None}
        csrf = sessions.csrf(request.cookies.get(COOKIE))
        return _reply(200, {"camera": camera, **_view(k.store if k else None), "csrf": csrf})

    @app.post(PAGE + "/api/still")
    async def take_still(request: Request) -> Response:
        if (refused := session(request, write=True)) is not None:
            return refused
        k = part()
        if k is None:
            return _plain(404, "not_set_up", NOT_SET_UP)
        holder.drop()
        try:
            image = await asyncio.to_thread(k.still)
            jpeg = await asyncio.to_thread(_jpeg, image)
        except StillRefused as exc:
            return _plain(409, "refused", exc.words)
        except Exception as exc:  # noqa: BLE001 - the stream's own words may hold its address
            log.info("the kitchen still was not taken", extra={"error": type(exc).__name__})
            return _plain(503, "no_picture", NO_PICTURE)
        token = holder.hold(image)
        asyncio.get_running_loop().call_later(STILL_KEEP_S, holder.drop, token)
        return Response(jpeg, media_type="image/jpeg", headers=HEADERS)

    @app.delete(PAGE + "/api/still")
    async def drop_still(request: Request) -> JSONResponse:
        if (refused := session(request, write=True)) is not None:
            return refused
        holder.drop()
        return _reply(200, {"held": False})

    @app.put(PAGE + "/api/setups/{kind}/{slot}")
    async def put_setup(request: Request, kind: Kind, slot: int) -> JSONResponse:
        if (refused := session(request, write=True)) is not None:
            return refused
        k = part()
        if k is None:
            return _plain(404, "not_set_up", NOT_SET_UP)
        if not 1 <= slot <= SLOT_MAX[kind]:
            return _plain(422, "bad_request", BAD_MARKS)
        try:
            body = await _json(request)
            kinds = STEPS[kind]
            step = kinds[str(body.get("step"))].model_validate(body)
        except _Conflict as exc:
            return _plain(exc.status, exc.error, exc.words)
        except (KeyError, ValidationError):
            return _plain(422, "bad_request", BAD_MARKS)
        image = holder.get() if step.step in NEEDS_STILL else None
        if step.step in NEEDS_STILL and image is None:
            return _plain(409, "no_still", NO_STILL)
        async with lock:
            try:
                saved = await asyncio.to_thread(_save, k.store, kind, slot, step, image)
            except _Conflict as exc:
                return _plain(exc.status, exc.error, exc.words)
            except (ValidationError, ValueError):
                return _plain(422, "bad_request", BAD_MARKS)
        holder.drop()  # saved: the still is not needed any more
        log.info("a kitchen set-up was saved", extra={"kind": kind, "slot": slot})
        return _reply(200, saved)

    @app.delete(PAGE + "/api/setups/{kind}/{slot}")
    async def forget_setup(request: Request, kind: Kind, slot: int) -> JSONResponse:
        if (refused := session(request, write=True)) is not None:
            return refused
        k = part()
        if k is None:
            return _plain(404, "not_set_up", NOT_SET_UP)
        async with lock:
            store: SetupStore = k.store
            cur = store.load()
            if cur.slot(kind, slot) is not None:
                store.save(_with(cur, kind, slot, None))
        return _reply(200, _view(k.store))


def _save(store: SetupStore, kind: str, slot: int, step: _Step, image: Any) -> dict[str, Any]:
    cur = store.load()
    new = _built(
        cur.slot(kind, slot), slot, step, image, cur.frame if image is None else _size(image)
    )
    updated = _with(cur, kind, slot, new)
    if image is not None:
        updated = updated.model_copy(update={"frame": _size(image)})
    store.save(updated)
    return _view(store)


def _size(image: Any) -> tuple[int, int]:
    return int(image.shape[1]), int(image.shape[0])


__all__ = [
    "ASSETS",
    "FONTS",
    "PAGE",
    "STEPS",
    "STILL_KEEP_S",
    "StillHolder",
    "StillRefused",
    "kitchen_routes",
]
