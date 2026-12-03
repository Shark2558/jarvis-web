# tests/test_r10_review.py -- R10's combined security and code review
# (docs/plans/r10-integration/REVIEW.md): each finding fixed by the review, its test written red
# first. Every name and number here is made up.
from __future__ import annotations

from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from r10_fakes import UID, Clock, FakeSkin, care_store, tally

from jarvis.api.care import CareApp
from jarvis.api.r10_wiring import install_r10_routes
from jarvis.coach.care.ports import Refused
from jarvis.coach.care.skin import SkinService
from jarvis.config import Settings
from jarvis.keyring import Keyring
from jarvis.tools.audit import AuditLog

TOKEN = "r10-review-made-up-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}
KEY = bytes(range(121, 153))  # a made-up token key: never a real one
PICTURE = "data:image/jpeg;base64,AAAA"


class Perms:
    """A passkey check that always passes (the route's own checks are under test)."""

    async def check_purpose(self, uid: str, purpose: str, target: str, proof: Any) -> str:
        return "passkey ab12cd34"


def _client(settings: Settings, care: CareApp) -> TestClient:
    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    app.state.permissions = Perms()
    install_r10_routes(app)
    app.state.care = care
    return TestClient(app)


# ---- row 2 (LOW): skin's two writes take their own keys only, as a reading does -------------------
async def test_a_skin_result_with_anything_but_who_and_its_tally_is_refused_whole() -> None:
    skin = SkinService(care_store(Keyring(KEY)), audit=AuditLog(), now=Clock())
    door = await skin.open(UID, "me")
    for extra in ({"photo": PICTURE}, {"points": [[0.4, 0.5]]}, {"note": "his words"}):
        with pytest.raises(Refused):
            await skin.keep(UID, "me", door, {"who": "me", "tally": tally("skin"), **extra})
    assert await skin.list(UID, "me", door) == []  # nothing kept, not even the numbers
    kept = await skin.keep(UID, "me", door, {"who": "me", "tally": tally("skin")})
    assert [r.id for r in await skin.list(UID, "me", door)] == [kept.id]


def test_skins_door_takes_whose_skin_and_the_proof_only(settings: Settings) -> None:
    store = care_store(Keyring(KEY))
    with _client(settings, CareApp(store, skin=FakeSkin(store))) as c:
        bad = c.post("/v1/care/skin/open", headers=AUTH, json={"who": "me", "photo": PICTURE})
        assert (bad.status_code, bad.json()["error"]) == (422, "bad_request")
        good = c.post("/v1/care/skin/open", headers=AUTH, json={"who": "me"})
        assert good.status_code == 200, good.text
