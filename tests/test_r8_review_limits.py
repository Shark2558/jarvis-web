# tests/test_r8_review_limits.py
"""R8 review (MEDIUM, security): the R8 write routes had no per-owner limit of their own (only
the app-wide one), unlike every other panel's changes (Faces, Helpers, Vault, Calls ...). Each
write now spends from a per-owner bucket: the coaches' writes 60 a minute, camera setup's changes
30 a minute, and the no-cloud camera check (each one makes the home laptop probe a camera) 6 a
minute; past it, 429 `rate_limited` in plain words with Retry-After. Reads are not limited here."""

from __future__ import annotations

import base64
from datetime import UTC, datetime

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from jarvis.api.auth import require_auth
from jarvis.api.camera_spots import CHANGES_PER_MINUTE, CHECKS_PER_MINUTE, build_camera_setup
from jarvis.api.coach import WRITES_PER_MINUTE, CoachApp
from jarvis.api.identity import current_user
from jarvis.api.r8_wiring import install_r8_routes
from jarvis.coach.people import PeopleStore
from jarvis.coach.store import CoachStore, RoutineStore
from jarvis.coach.target import TargetStore
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

ROOT_KEY = bytes(range(91, 123))
KEY = SecretStr(base64.b64encode(ROOT_KEY).decode())


def _now() -> datetime:
    return datetime(2026, 11, 30, 6, 30, tzinfo=UTC)


def _client(who: dict[str, str] | None = None) -> TestClient:
    who = who if who is not None else {"uid": "u1"}
    docs, ring = MemoryDocs(), Keyring(ROOT_KEY)
    app = FastAPI()
    app.state.coach = CoachApp(
        store=CoachStore(docs, ring, now=_now),
        people=PeopleStore(docs, ring, now=_now),
        target=TargetStore(docs, now=_now),
        routines=RoutineStore(docs, ring, now=_now),
    )
    app.state.camera_setup = build_camera_setup(docs, ring)
    install_r8_routes(app)
    app.dependency_overrides[require_auth] = lambda: None
    app.dependency_overrides[current_user] = lambda: who["uid"]
    return TestClient(app)


def test_review_the_coaches_writes_are_limited_per_owner_and_reads_are_not() -> None:
    c = _client()
    codes = [
        c.put("/v1/coach/target", json={"kind": "all"}).status_code
        for _ in range(WRITES_PER_MINUTE + 1)
    ]
    assert codes[:-1] == [200] * WRITES_PER_MINUTE
    last = c.put("/v1/coach/target", json={"kind": "all"})
    assert last.status_code == 429 and last.json()["error"] == "rate_limited"
    assert int(last.headers["Retry-After"]) >= 1
    assert c.get("/v1/coach/target").status_code == 200  # a read still answers


def test_review_camera_changes_and_checks_have_their_own_budgets() -> None:
    c = _client()
    body = {"camera": "desk_web", "fps": 1.0, "ms": 40}
    codes = [c.post("/v1/camera/health", json=body).status_code for _ in range(CHANGES_PER_MINUTE)]
    assert 429 not in codes
    assert c.post("/v1/camera/health", json=body).status_code == 429
    check = {"action": "start", "ip": "192.168.1.20", "stage": "first"}
    got = [c.post("/v1/camera/check", json=check).status_code for _ in range(CHECKS_PER_MINUTE)]
    assert 429 not in got  # (409: no home laptop linked here, which is fine)
    assert c.post("/v1/camera/check", json=check).status_code == 429
    assert c.get("/v1/camera/spots").status_code == 200


def test_review_one_owners_flood_never_spends_anothers_budget() -> None:
    who = {"uid": "u1"}
    c = _client(who)
    for _ in range(WRITES_PER_MINUTE + 2):
        c.put("/v1/coach/target", json={"kind": "all"})
    assert c.put("/v1/coach/target", json={"kind": "all"}).status_code == 429
    who["uid"] = "u2"
    assert c.put("/v1/coach/target", json={"kind": "me"}).status_code == 200
