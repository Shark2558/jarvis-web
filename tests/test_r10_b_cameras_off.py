# tests/test_r10_b_cameras_off.py -- R10 builder B, R9.1 follow-up 3 (docs/plans/r10-care.md v10.0.1
# section 7.4 item 3; R9.1's D6): "Jarvis, cameras off" ENDS every kitchen session at once. Before
# R10 it only paused them (`all_off` sent none to the laptop, but they stayed in his document), so
# after "Allow cameras again" a coach with time left looked again. `POST /v1/camera/off` (the path
# the voice phrase and the console use) now ends every running session through the kitchen
# `Sessions` port, as Stop does (each ended now). As before, a watch's last minutes after "cameras
# off" are not kept (ADD G98). On a real app's startup (mock brain, a made-up token key, a fake
# home heartbeat with a kitchen camera that passed its no-cloud check), and on the port alone.
# Made-up data only.
from __future__ import annotations

import base64
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Any

from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr

from jarvis.api import create_app
from jarvis.api.identity import primary_user_id
from jarvis.camera.spots import Camera, Room, Spots
from jarvis.coach.kitchen.sessions import Sessions
from jarvis.coach.kitchen.store import KitchenCameraStore
from jarvis.config import Settings
from jarvis.home.models import HomeStatus
from jarvis.keyring import Keyring
from jarvis.llm.mock_provider import MockProvider
from jarvis.memory.inmemory import InMemorySessionStore
from jarvis.storage.docs import MemoryDocs

KEY = SecretStr(base64.b64encode(bytes(range(97, 129))).decode())  # a made-up token key
CAM = "kitchen_cam"
SETUPS = [{"kind": "pot", "slot": 1, "lid": True}, {"kind": "jar", "slot": 1}]
UID = "owner-r10-b"


class FakeHome:
    """The home kit's last heartbeat: a kitchen camera that passed its no-cloud check."""

    def __init__(self) -> None:
        self.parts: list[dict[str, Any]] = [
            {"running": False, "camera": CAM, "setups": SETUPS, "uses": []}
        ]
        self.seen = time.time() - 60

    async def status(self, uid: str) -> HomeStatus:
        return HomeStatus(
            home_id="h_1",
            state="online",
            linked_at=self.seen - 86400,
            last_seen_at=self.seen,
            parts={"homevisions": self.parts},
        )


@asynccontextmanager
async def running(settings: Settings) -> AsyncIterator[tuple[FastAPI, AsyncClient]]:
    app = create_app(
        settings.model_copy(update={"token_key": KEY}),
        provider=MockProvider(),
        store=InMemorySessionStore(),
    )
    async with app.router.lifespan_context(app):
        app.state.home_store = FakeHome()
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            yield app, c


async def _kitchen_camera(app: FastAPI, uid: str) -> None:
    store = app.state.camera_setup.spots
    cam = Camera(
        id=CAM,
        kind="home",
        source="home",
        label="Kitchen camera",
        spot="kitchen",
        room="kitchen",
        coach=True,
    )
    first = Spots(cameras=(cam,), rooms=(Room(id="kitchen", label="Kitchen"),))
    saved = await store.put(uid, first, base_rev=0)  # new in the kitchen: waits for his tap
    await store.put(uid, saved.model_copy(update={"cameras": (cam,)}), base_rev=saved.rev)


async def _allow_again(c: AsyncClient) -> None:
    """The console's "Allow cameras again": the whole set back, with `all_off` false."""
    view = (await c.get("/v1/camera/spots")).json()
    body = {
        "rev": view["rev"],
        "cameras": view["cameras"],
        "rooms": view["rooms"],
        "all_off": False,
    }
    r = await c.put("/v1/camera/spots", json=body)
    assert r.status_code == 200 and r.json()["all_off"] is False


# ---- the whole app: the voice phrase's and the console's path -----------------------------------
async def test_cameras_off_ends_every_kitchen_session_so_allowing_again_sends_none(
    settings: Settings,
) -> None:
    async with running(settings) as (app, c):
        st, uid = app.state, primary_user_id(app.state.settings)
        await _kitchen_camera(app, uid)
        for ask in ({"use": "boil-over", "slot": 1}, {"use": "batter", "slot": 1}):
            r = await c.post("/v1/kitchen/camera/sessions", json=ask)
            assert r.status_code == 201, r.text
        state = (await st.coach.home.state_part(uid)).coach
        assert state is not None and {k.use for k in state.kitchen} == {"boil-over", "batter"}
        r = await c.post("/v1/camera/off", json={"by": "voice"})
        assert r.status_code == 200 and r.json()["all_off"] is True
        await _allow_again(c)
        state = (await st.coach.home.state_part(uid)).coach
        assert state is not None and not state.all_off
        assert state.kitchen == ()  # no session reaches the laptop: each one ended
        doc = await st.kitchen_camera.store.get(uid)
        assert doc.sessions and all(s.until <= time.time() for s in doc.sessions)


async def test_cameras_off_with_no_kitchen_session_still_answers(settings: Settings) -> None:
    async with running(settings) as (app, c):
        r = await c.post("/v1/camera/off", json={"by": "button"})
        assert r.status_code == 200 and r.json()["all_off"] is True


# ---- the port alone ------------------------------------------------------------------------------
class _Clock:
    def __init__(self, at: float) -> None:
        self.at = at

    def __call__(self) -> float:
        return self.at


async def _ok(uid: str, use: str, slot: int) -> str | None:
    return None


async def test_end_all_ends_each_running_session_now_and_pushes_once() -> None:
    clock = _Clock(1_764_570_600.0)
    store = KitchenCameraStore(
        MemoryDocs(), Keyring(bytes(range(32))), now=lambda: datetime.fromtimestamp(clock.at, UTC)
    )
    pushed: list[str] = []

    async def push(uid: str) -> None:
        pushed.append(uid)

    sessions = Sessions(store, gate=_ok, push=push, now=clock)
    await sessions.start(UID, {"use": "boil-over", "slot": 1})
    await sessions.start(UID, {"use": "batter", "slot": 2})
    clock.at += 30
    pushed.clear()
    assert await sessions.end_all(UID) == 2
    assert pushed == [UID]  # the laptop is told at once
    doc = await store.get(UID)
    assert sorted((s.use, s.until) for s in doc.sessions) == [
        ("batter", clock.at),
        ("boil-over", clock.at),
    ]  # ended now, as Stop ends one: their last tallies are still his for the join's short grace
    clock.at += 1
    assert await sessions.end_all(UID) == 0 and pushed == [UID]  # nothing running: no push
