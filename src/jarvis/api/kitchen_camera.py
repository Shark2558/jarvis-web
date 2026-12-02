# src/jarvis/api/kitchen_camera.py
"""R9.1 I0 seam S9 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.7, 4.8; ADR-71 to ADR-74): the
kitchen camera's routes. Owner-only (`require_auth` + `current_user`), `no-store`, JSON object
bodies of at most 16 KB, every write spending from the owner's `kitchen_camera` bucket (R8's
`write_limit`). Errors are `{error, detail}` in plain words, never library text.

    GET    /v1/kitchen/camera                  the camera (its switches, health and the laptop's
                                               set-up counts: I1's `camera`), his lists, plans,
                                               step tags and running sessions
    GET    /v1/kitchen/camera/live             every running kitchen session's newest view (I1's
                                               `live`, from `HomeLive`); the open screen polls it
                                               every 2 s (the boil-over banner, D7, D8)
    POST   /v1/kitchen/camera/sessions         {use, slot, list_no?, recipe?, target?}: start
                                               (H's `Sessions`)
    DELETE /v1/kitchen/camera/sessions/{use}   stop
    PUT    /v1/kitchen/camera/lists/{n}        a tiffin list, whole (G's `Lists`), n 1..5
    DELETE /v1/kitchen/camera/lists/{n}
    PUT    /v1/kitchen/camera/plans/{recipe}   a recipe's prep spots (G's `PrepPlans`)
    PUT    /v1/kitchen/camera/steps/{recipe}   a recipe's camera events (H's `StepTags`)
    POST   /v1/kitchen/camera/answer           his answer to "unsure" (H's `Sessions.answer`)
    POST   /v1/kitchen/camera/dismiss          "Not boiling over" (H's `Sessions.dismiss`)

`app.state.kitchen_camera` is a `KitchenCameraApp` (wired by `api/r91_wiring.py` at I1); without
it every route answers 404 `kitchen_camera_off`. A route whose builder's port is not wired answers
501 `not_built`, never a made-up answer; 409 `not_sealed` without the token key; 409 `full`; 422
`bad_request` (a builder's `Refused` in its own plain words, else the generic words); 503
`unavailable`. Every route reaches its builder through a port (`jarvis.coach.kitchen.ports`): no
builder edits this file after I0. His list words are data, never instructions.
"""

from __future__ import annotations

import json
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from fastapi import APIRouter, Depends, Path, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from jarvis.api.auth import require_auth
from jarvis.api.body import BodyTooLarge, read_capped
from jarvis.api.coach import write_limit
from jarvis.api.identity import current_user
from jarvis.coach.kitchen.models import LISTS_MAX, RECIPE_ID
from jarvis.coach.kitchen.ports import (
    NOT_BUILT,
    Lists,
    NotBuilt,
    PrepPlans,
    Refused,
    Sessions,
    StepTags,
)
from jarvis.coach.kitchen.store import (
    KitchenCameraFull,
    KitchenCameraOff,
    KitchenCameraStore,
    KitchenCameraUnavailable,
)
from jarvis.home.ports import KITCHEN_SESSION_USES
from jarvis.logging import get_logger

log = get_logger(__name__)

PREFIX = "/v1/kitchen/camera"
BODY_MAX = 16 * 1024
NO_STORE = {"Cache-Control": "no-store"}
OFF = {"error": "kitchen_camera_off", "detail": "The kitchen camera isn't set up here."}
UNAVAILABLE = "Your kitchen camera couldn't be reached just now, Sir."
BAD = "That request isn't one JARVIS takes."
WRITES_PER_MINUTE = 60
USE_RE = "^(" + "|".join(KITCHEN_SESSION_USES) + ")$"

router = APIRouter(
    prefix=PREFIX,
    dependencies=[
        Depends(require_auth),
        Depends(write_limit("kitchen_camera", WRITES_PER_MINUTE)),
    ],
)
CameraView = Callable[[str], Awaitable[dict[str, Any] | None]]  # None: no kitchen camera
LiveViews = Callable[[str], Awaitable[list[dict[str, Any]]]]


@dataclass
class KitchenCameraApp:
    """The store (I0) and the builders' ports (None until I1 wires them)."""

    store: KitchenCameraStore
    camera: CameraView | None = None  # I1: switches, health, the set-ups' counts (heartbeat)
    live: LiveViews | None = None  # I1: HomeLive's newest kitchen views (numbers and words)
    lists: Lists | None = None  # G
    plans: PrepPlans | None = None  # G
    steps: StepTags | None = None  # H
    sessions: Sessions | None = None  # H


def _answer(status: int, body: dict[str, Any]) -> JSONResponse:
    return JSONResponse(status_code=status, content=body, headers=NO_STORE)


def _not_built() -> JSONResponse:
    return _answer(501, {"error": "not_built", "detail": NOT_BUILT})


def _app(request: Request) -> KitchenCameraApp | None:
    found = getattr(request.app.state, "kitchen_camera", None)
    return found if isinstance(found, KitchenCameraApp) else None


async def _body(request: Request) -> dict[str, Any]:
    raw = await read_capped(request, BODY_MAX, too_large=lambda: BodyTooLarge(BODY_MAX))
    data = json.loads(raw or b"null")
    if not isinstance(data, dict):
        raise ValueError(BAD)
    return data


Work = Callable[[KitchenCameraApp], Awaitable[JSONResponse]]


async def _do(request: Request, work: Work) -> JSONResponse:
    app = _app(request)
    if app is None:
        return _answer(404, OFF)
    try:
        return await work(app)
    except KitchenCameraOff as exc:
        return _answer(409, {"error": "not_sealed", "detail": str(exc)})
    except KitchenCameraFull as exc:
        return _answer(409, {"error": "full", "detail": str(exc)})
    except KitchenCameraUnavailable as exc:
        return _answer(503, {"error": "unavailable", "detail": str(exc)})
    except NotBuilt:  # an I0 stub wired before its builder's part arrived
        return _not_built()
    except BodyTooLarge:
        raise
    except Refused as exc:  # a builder's refusal in its own plain words
        return _answer(422, {"error": "bad_request", "detail": str(exc)[:200] or BAD})
    except (ValueError, ValidationError):
        return _answer(422, {"error": "bad_request", "detail": BAD})
    except Exception as exc:  # noqa: BLE001 - plain words, the class in the log
        log.warning("kitchen camera route failed", extra={"error": type(exc).__name__})
        return _answer(503, {"error": "unavailable", "detail": UNAVAILABLE})


# ---- reading -------------------------------------------------------------------------------------
@router.get("", response_model=None)
async def kitchen_camera(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenCameraApp) -> JSONResponse:
        doc = await a.store.get(uid)
        body = doc.model_dump(mode="json", exclude={"v"})
        camera = await a.camera(uid) if a.camera is not None else None
        return _answer(200, {"sealed": a.store.sealed, "camera": camera, **body})

    return await _do(request, work)


@router.get("/live", response_model=None)
async def kitchen_camera_live(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenCameraApp) -> JSONResponse:
        if a.live is None:
            return _not_built()
        return _answer(200, {"views": await a.live(uid)})

    return await _do(request, work)


# ---- sessions ------------------------------------------------------------------------------------
@router.post("/sessions", response_model=None)
async def kitchen_camera_start(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenCameraApp) -> JSONResponse:
        if a.sessions is None:
            return _not_built()
        session = await a.sessions.start(uid, await _body(request))
        return _answer(201, {"session": session.model_dump(mode="json")})

    return await _do(request, work)


@router.delete("/sessions/{use}", response_model=None)
async def kitchen_camera_stop(
    request: Request, use: str = Path(pattern=USE_RE), uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenCameraApp) -> JSONResponse:
        if a.sessions is None:
            return _not_built()
        stopped = await a.sessions.stop(uid, use)
        return _answer(200 if stopped else 404, {"stopped": stopped})

    return await _do(request, work)


@router.post("/answer", response_model=None)
async def kitchen_camera_answer(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenCameraApp) -> JSONResponse:
        if a.sessions is None:
            return _not_built()
        return _answer(200, await a.sessions.answer(uid, await _body(request)))

    return await _do(request, work)


@router.post("/dismiss", response_model=None)
async def kitchen_camera_dismiss(
    request: Request, uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenCameraApp) -> JSONResponse:
        if a.sessions is None:
            return _not_built()
        return _answer(200, await a.sessions.dismiss(uid, await _body(request)))

    return await _do(request, work)


# ---- his lists, plans and step tags --------------------------------------------------------------
@router.put("/lists/{n}", response_model=None)
async def kitchen_camera_list(
    request: Request, n: int = Path(ge=1, le=LISTS_MAX), uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenCameraApp) -> JSONResponse:
        if a.lists is None:
            return _not_built()
        got = await a.lists.put(uid, n, await _body(request))
        return _answer(200, {"list": got.model_dump(mode="json")})

    return await _do(request, work)


@router.delete("/lists/{n}", response_model=None)
async def kitchen_camera_list_forget(
    request: Request, n: int = Path(ge=1, le=LISTS_MAX), uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenCameraApp) -> JSONResponse:
        if a.lists is None:
            return _not_built()
        gone = await a.lists.delete(uid, n)
        return _answer(200 if gone else 404, {"deleted": gone})

    return await _do(request, work)


@router.put("/plans/{recipe}", response_model=None)
async def kitchen_camera_plan(
    request: Request, recipe: str = Path(pattern=RECIPE_ID), uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenCameraApp) -> JSONResponse:
        if a.plans is None:
            return _not_built()
        got = await a.plans.put(uid, recipe, await _body(request))
        return _answer(200, {"plan": got.model_dump(mode="json")})

    return await _do(request, work)


@router.put("/steps/{recipe}", response_model=None)
async def kitchen_camera_steps(
    request: Request, recipe: str = Path(pattern=RECIPE_ID), uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenCameraApp) -> JSONResponse:
        if a.steps is None:
            return _not_built()
        got = await a.steps.put(uid, recipe, await _body(request))
        return _answer(200, {"steps": got.model_dump(mode="json")})

    return await _do(request, work)


__all__ = ["PREFIX", "KitchenCameraApp", "router"]
