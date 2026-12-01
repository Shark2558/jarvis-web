# src/jarvis/homebridge/kitchen_page.py
"""R9.1 I0 seam S6 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.5, D3; builder F): the kitchen
set-up page on the laptop's own local app, `http://localhost:8098/kitchen`, beside the Faces page
(`local_page.py`: the same server, its Host and Origin checks, its sign-in code, its sessions and
CSRF token, its no-cache headers and CSP; no remote anything).

He marks his spots once on a still from the kitchen camera, shown on this page only:

    GET    /kitchen                      the page (static/kitchen.html; builder F)
    GET    /kitchen/{kitchen.js|kitchen.css}
    POST   /kitchen/api/login            {code}: the Faces code; a session cookie for /kitchen
    POST   /kitchen/api/logout
    GET    /kitchen/api/setups           his set-ups to draw on a still, and their counts
    POST   /kitchen/api/still            one JPEG from the kitchen camera, held in memory only
    DELETE /kitchen/api/still            the still dropped (also after Save, Cancel or 10 minutes)
    PUT    /kitchen/api/setups/{kind}/{slot}     one set-up (`jarvis.coach.home.setups`), numbers
    DELETE /kitchen/api/setups/{kind}/{slot}     one set-up forgotten

The still is refused when "cameras off", the camera or its room is off or "never", or the no-cloud
check has not passed (`CoachState.allowed`, D4). It is never written, logged, sent to the cloud or
put in an event. Every write needs the session's CSRF token (`X-CSRF`).

I0: the sign-in is real (the Faces page's code and `Sessions`); every other route answers 501
"not built yet" after its sign-in and CSRF checks. Builder F fills them (and `static/kitchen.*`).
"""

from __future__ import annotations

import hmac
from collections.abc import Callable
from typing import Any, Literal

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse, Response

from jarvis.coach.home import NOT_BUILT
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

PAGE = "/kitchen"
ASSETS = {"kitchen.html": "text/html", "kitchen.js": "text/javascript", "kitchen.css": "text/css"}
STILL_KEEP_S = 600  # the still is dropped after 10 minutes at most (D3)
Kind = Literal["box", "prep", "pot", "jar"]
Session = Callable[..., JSONResponse | None]


def _not_built() -> JSONResponse:
    return _plain(501, "not_built", NOT_BUILT)


def kitchen_routes(
    app: FastAPI,
    session: Session,
    sessions: Sessions,
    code: str,
    kitchen: Callable[[], Any] | None = None,
) -> None:
    """The kitchen page's routes on the local app. `kitchen` finds the kitchen camera's part of
    the bridge when a request arrives (None: not in this bridge); builder F's routes use it."""

    def asset(name: str) -> Response:
        path = STATIC / name
        if not path.is_file():
            return _not_built()
        return FileResponse(path, media_type=ASSETS[name], headers=HEADERS)

    @app.get(PAGE)
    async def page() -> Response:
        return asset("kitchen.html")

    @app.get(PAGE + "/{name}")
    async def static(name: str) -> Response:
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
        sessions.end(request.cookies.get(COOKIE))
        return _reply(200, {"ok": True})

    @app.get(PAGE + "/api/setups")
    async def setups(request: Request) -> JSONResponse:
        return session(request) or _not_built()

    @app.post(PAGE + "/api/still")
    async def take_still(request: Request) -> Response:
        return session(request, write=True) or _not_built()

    @app.delete(PAGE + "/api/still")
    async def drop_still(request: Request) -> JSONResponse:
        return session(request, write=True) or _not_built()

    @app.put(PAGE + "/api/setups/{kind}/{slot}")
    async def put_setup(request: Request, kind: Kind, slot: int) -> JSONResponse:
        return session(request, write=True) or _not_built()

    @app.delete(PAGE + "/api/setups/{kind}/{slot}")
    async def forget_setup(request: Request, kind: Kind, slot: int) -> JSONResponse:
        return session(request, write=True) or _not_built()


__all__ = ["ASSETS", "PAGE", "STILL_KEEP_S", "kitchen_routes"]
