# tests/test_r10_routes.py -- R10 I0 seams S5 and S9 (docs/plans/r10-care.md v10.0.1 4.5, 4.9, D4,
# D5): Care's routes and wiring. Every route is the owner's (401 without him), `no-store`, 404
# `care_off` until wired or with `care_enabled` off, 501 `not_built` where a builder's port isn't
# wired (never a made-up answer), 409 `not_sealed` without the token key; GET /v1/care answers
# from I0's store (his people, the statements, D3's groups). Removing a person needs the passkey
# for (privacy_delete, care:<pid>) and opening skin a fresh one for (care_open, <pid>); a passkey
# refused is a 403, the yes's own codes are 422s. The wiring: the settings, the routes mounted in
# the real app, Privacy's three rows after R9.1's, `care_sweep` in the morning tick.
from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr

from jarvis.api.care import CHECK_GROUPS, CareApp
from jarvis.api.r10_wiring import SWEEP_JOB, install_r10_routes, r10_tick_jobs, wire_r10
from jarvis.coach.care import ports as CP
from jarvis.coach.care.consent import NoConsent
from jarvis.coach.care.store import CareStore
from jarvis.coach.usecases import CARE_USES
from jarvis.config import Settings
from jarvis.keyring import Keyring
from jarvis.permissions.errors import PasskeyRejected
from jarvis.storage.docs import MemoryDocs

UID_TOKEN = "r10-made-up-token"
AUTH = {"Authorization": f"Bearer {UID_TOKEN}"}
KEY = bytes(range(61, 93))  # a made-up token key: never a real one
PID = "cp_0123456789ab"
RID = "cr_0123456789ab"
NOW = datetime(2026, 12, 3, 6, 30, tzinfo=UTC)
ROUTES = [
    ("GET", "/v1/care"),
    ("POST", "/v1/care/people"),
    ("PUT", f"/v1/care/people/{PID}"),
    ("DELETE", f"/v1/care/people/{PID}"),
    ("PUT", "/v1/care/settings"),
    ("GET", "/v1/care/readings"),
    ("POST", "/v1/care/readings"),
    ("DELETE", f"/v1/care/readings/{RID}"),
    ("POST", "/v1/care/skin/open"),
    ("GET", f"/v1/care/skin?who={PID}"),
    ("POST", "/v1/care/skin"),
]


def _store(ring: Keyring | None) -> CareStore:
    return CareStore(MemoryDocs(), ring, now=lambda: NOW)


def _client(settings: Settings, *, wired: bool = True, ring: Keyring | None = None,
            env: str = "dev", perms: Any = None, **ports: Any) -> TestClient:  # fmt: skip
    app = FastAPI()
    update = {"env": env, "api_token": SecretStr(UID_TOKEN)}
    app.state.settings = settings.model_copy(update=update)
    if perms is not None:
        app.state.permissions = perms
    install_r10_routes(app)
    if wired:
        app.state.care = CareApp(_store(ring or Keyring(KEY)), **ports)
    return TestClient(app)


def _json(path: str) -> dict[str, Any]:
    if path.endswith("/skin/open") or path == "/v1/care/skin":
        return {"who": PID}
    return {}


@pytest.mark.parametrize(("method", "path"), ROUTES)
def test_every_care_route_needs_the_owner_and_answers_501_until_built(
    settings: Settings, method: str, path: str
) -> None:
    with _client(settings) as c:
        assert c.request(method, path, json=_json(path)).status_code == 401
        got = c.request(method, path, json=_json(path), headers=AUTH)
    assert got.headers["cache-control"] == "no-store"
    if path == "/v1/care":
        body = got.json()
        assert got.status_code == 200 and body["sealed"] is True and body["people"] == []
        assert body["statements"]["version"] == "cc1" and "agreed" in body["statements"]["adult"]
        assert body["checks"] == {k: list(v) for k, v in CHECK_GROUPS.items()}
        assert body["settings"]["keep_days"] == {"readings": 90, "skin": 30}
        assert body["mask_live"] is False and body["sources"] == []
        return
    assert got.status_code == 501, got.text
    assert got.json() == {"error": "not_built", "detail": "That isn't built yet."}


def test_d3s_two_groups_hold_the_six_checks_once() -> None:
    shown = [u for group in CHECK_GROUPS.values() for u in group]
    assert sorted(shown) == sorted(CARE_USES) and len(shown) == len(set(shown))
    assert CHECK_GROUPS["everyone"] == ("thermo", "fall-survey")


@pytest.mark.parametrize(("method", "path"), ROUTES)
def test_unwired_care_is_off(settings: Settings, method: str, path: str) -> None:
    with _client(settings, wired=False) as c:
        got = c.request(method, path, json=_json(path), headers=AUTH)
    assert (got.status_code, got.json()["error"]) == (404, "care_off")


def test_without_a_key_nothing_is_sealed(settings: Settings) -> None:
    app = FastAPI()
    app.state.settings = settings.model_copy(update={"api_token": SecretStr(UID_TOKEN)})
    install_r10_routes(app)
    app.state.care = CareApp(_store(None))
    with TestClient(app) as c:
        got = c.get("/v1/care", headers=AUTH)
    assert (got.status_code, got.json()["error"]) == (409, "not_sealed")


def test_bad_ids_and_bodies_are_refused_in_plain_words(settings: Settings) -> None:
    with _client(settings) as c:
        for method, path, body in (
            ("PUT", "/v1/care/people/fp_0123456789ab", {}),
            ("DELETE", "/v1/care/readings/ct_0123456789ab", {}),
            ("GET", "/v1/care/readings?who=fp_0123456789ab", None),
            ("GET", "/v1/care/readings?days=366", None),
            ("GET", "/v1/care/skin?who=ME", None),  # "me" is allowed (C's contract line)
            ("POST", "/v1/care/skin/open", {"who": "fp_0123456789ab"}),
            ("POST", "/v1/care/skin", {"who": "fp_0123456789ab"}),
        ):
            got = c.request(method, path, json=body, headers=AUTH)
            assert got.status_code == 422, (method, path, got.text)


class Readings:
    async def list(self, uid: str, who: str | None, days: int) -> list[Any]:
        return []

    async def keep(self, uid: str, raw: Any) -> Any:
        if raw.get("who") == PID:
            raise NoConsent()
        if raw.get("use") == "thermo":
            raise CP.Refused("That doesn't look like a body temperature.")
        raise ValueError("Traceback: library words never shown")

    async def delete(self, uid: str, rid: str) -> bool:
        return False

    async def sweep(self, uid: str) -> int:
        return 0


def test_a_wired_port_answers_and_refusals_keep_their_own_words(settings: Settings) -> None:
    with _client(settings, readings=Readings()) as c:
        assert c.get("/v1/care/readings?who=me&days=7", headers=AUTH).json() == {"readings": []}
        no = c.post("/v1/care/readings", headers=AUTH, json={"who": PID})
        assert (no.status_code, no.json()["error"]) == (422, "no_consent")
        odd = c.post("/v1/care/readings", headers=AUTH, json={"use": "thermo"})
        assert odd.status_code == 422 and "body temperature" in odd.json()["detail"]
        lib = c.post("/v1/care/readings", headers=AUTH, json={})
        assert lib.status_code == 422 and "Traceback" not in lib.text
        assert c.delete(f"/v1/care/readings/{RID}", headers=AUTH).status_code == 404
        big = c.post("/v1/care/readings", headers=AUTH, content=b"{" + b" " * 20_000 + b"}")
        assert big.status_code == 413


class Perms:
    def __init__(self, refuse: bool = False) -> None:
        self.refuse, self.asked = refuse, []  # type: ignore[var-annotated]

    async def check_purpose(self, uid: str, purpose: str, target: str, proof: Any) -> str:
        self.asked.append((purpose, target))
        if self.refuse:
            raise PasskeyRejected("expired", "That passkey check expired.")
        return "passkey ab12cd34"


class Skin:
    async def open(self, uid: str, who: str) -> str:
        return "made-up-view-token"

    async def list(self, uid: str, who: str, token: str) -> list[Any]:
        if token != "made-up-view-token":
            raise CP.Refused("Open skin tracking with your passkey first.")
        return []

    async def keep(self, uid: str, who: str, token: str, raw: Any) -> Any:
        raise CP.NotBuilt


def test_skin_opens_only_with_a_passkey_check_for_that_person(settings: Settings) -> None:
    perms = Perms()
    with _client(settings, env="prod", perms=perms, skin=Skin()) as c:
        got = c.post("/v1/care/skin/open", headers=AUTH, json={"who": PID})
        assert got.json() == {"token": "made-up-view-token", "expires_in": CP.VIEW_S}
        assert perms.asked == [("care_open", PID)]
        seen = c.get(f"/v1/care/skin?who={PID}", headers={**AUTH, "X-Care-View": "nope"})
        assert seen.status_code == 422 and "passkey" in seen.json()["detail"]
        viewer = {**AUTH, "X-Care-View": "made-up-view-token"}
        seen = c.get(f"/v1/care/skin?who={PID}", headers=viewer)
        assert seen.json() == {"skin": []}
        kept = c.post("/v1/care/skin", headers=viewer, json={"who": PID})
        assert kept.status_code == 501
    with _client(settings, env="prod", perms=Perms(refuse=True), skin=Skin()) as c:
        got = c.post("/v1/care/skin/open", headers=AUTH, json={"who": PID})
        assert (got.status_code, got.json()["error"]) == (403, "passkey_rejected")
    with _client(settings, env="prod", skin=Skin()) as c:  # no passkeys and no Google: refused
        got = c.post("/v1/care/skin/open", headers=AUTH, json={"who": PID})
        assert (got.status_code, got.json()["error"]) == (403, "proof_required")


class People:
    async def remove(self, uid: str, pid: str) -> int:
        return 3


def test_removing_a_person_needs_the_passkey_for_that_person(settings: Settings) -> None:
    perms = Perms()
    with _client(settings, env="prod", perms=perms, people=People()) as c:
        got = c.delete(f"/v1/care/people/{PID}", headers=AUTH)
        assert got.json() == {"deleted": 3} and perms.asked == [("privacy_delete", f"care:{PID}")]
    with _client(settings, env="prod", perms=Perms(refuse=True), people=People()) as c:
        assert c.delete(f"/v1/care/people/{PID}", headers=AUTH).status_code == 403


# ---- S9 · the wiring -----------------------------------------------------------------------------
def test_the_settings_and_the_wiring(settings: Settings) -> None:
    assert settings.care_enabled is True and settings.care_keep_days == 90
    app = FastAPI()
    off = settings.model_copy(update={"care_enabled": False})
    assert wire_r10(app, off, MemoryDocs(), Keyring(KEY), lambda: NOW) is None
    assert app.state.care is None and r10_tick_jobs(app) == ()
    six_months = settings.model_copy(update={"care_keep_days": 180})
    care = wire_r10(app, six_months, MemoryDocs(), Keyring(KEY), lambda: NOW)
    assert care is not None and app.state.care is care
    assert care.people is None and care.skin is None  # I1 joins the builders' ports
    jobs = r10_tick_jobs(app)
    assert [j.name for j in jobs] == [SWEEP_JOB] == ["care_sweep"]
    assert wire_r10(app, settings, MemoryDocs(), None, lambda: NOW) is not None
    assert r10_tick_jobs(app) == ()  # nothing kept without the key: no sweep


async def test_the_real_app_mounts_care_registers_its_rows_and_sweeps(settings: Settings) -> None:
    import base64

    from r63_fakes_a import flat_routes

    from jarvis.api import create_app
    from jarvis.api.tick_wiring import tick_jobs
    from jarvis.llm.mock_provider import MockProvider
    from jarvis.memory.inmemory import InMemorySessionStore

    key = SecretStr(base64.b64encode(KEY).decode())
    app = create_app(settings.model_copy(update={"token_key": key}), provider=MockProvider(),
                     store=InMemorySessionStore())  # fmt: skip
    paths = {path for _, path in flat_routes(app.routes)}
    assert {"/v1/care", "/v1/care/people/{pid}", "/v1/care/skin/open"} <= paths
    async with app.router.lifespan_context(app):
        assert isinstance(app.state.care, CareApp) and app.state.care.store.sealed
        ids = list(app.state.privacy.registry.ids())
        at = ids.index("care_people")
        assert ids[at - 1] == "kitchen_setups"  # after R9.1's rows
        assert ids[at : at + 3] == ["care_people", "care_readings", "care_skin"]
        names = [j.name for j in tick_jobs(app)]
        assert names.index("care_sweep") == names.index("meals_sweep") + 1
