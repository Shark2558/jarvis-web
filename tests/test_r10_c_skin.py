# tests/test_r10_c_skin.py -- R10 builder C, row 265 (docs/plans/r10-care.md v10.0.1 2, 4.5, 4.6,
# D5, D11, 6.2; ADR-77; ROWS.md): skin tracking, the strictest part of Care. The Workshop's
# decision (I0's open point): skin works for "Me" too, under the same strict rules: a passkey every
# time (`care_open`, bound to "me" or to the person), a 5-minute door, every open audited (when
# and which person id, never a number), numbers only, never a picture or a point. Every name and
# number here is made up.
from __future__ import annotations

from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from r10_fakes import NOON, PID, UID, FakeSkin, care_store, tally

from jarvis.api.care import CareApp
from jarvis.api.identity import primary_user_id
from jarvis.api.r10_wiring import install_r10_routes
from jarvis.coach.care import models as M
from jarvis.config import Settings
from jarvis.keyring import Keyring
from jarvis.permissions.errors import PasskeyRejected, PermissionRejected
from jarvis.permissions.models import CARE_OPEN_TARGET
from jarvis.permissions.service import purpose_binding
from jarvis.storage.docs import MemoryDocs

TOKEN = "r10-c-made-up-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}
KEY = bytes(range(81, 113))  # a made-up token key: never a real one


class Perms:
    """A passkey check that records what it was asked for (purpose, target)."""

    def __init__(self, refuse: bool = False) -> None:
        self.refuse = refuse
        self.asked: list[tuple[str, str]] = []

    async def check_purpose(self, uid: str, purpose: str, target: str, proof: Any) -> str:
        self.asked.append((purpose, target))
        if self.refuse:
            raise PasskeyRejected("expired", "That passkey check expired.")
        return "passkey ab12cd34"


def _client(settings: Settings, app_care: CareApp, perms: Any = None) -> TestClient:
    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    if perms is not None:
        app.state.permissions = perms
    install_r10_routes(app)
    app.state.care = app_care
    return TestClient(app)


# ---- the Workshop's decision: skin works for "Me" too ------------------------------------------
def test_a_skin_result_may_be_mine_or_a_persons_in_care_and_no_one_elses() -> None:
    mine = M.skin_of("me", tally("skin"), NOON.isoformat())
    assert mine.who == "me" and mine.id.startswith("sk_")
    assert M.skin_of(PID, tally("skin"), NOON.isoformat()).who == PID
    for who in ("fp_0123456789ab", "ME", "", "cp_0123", "me "):
        with pytest.raises(M.Dropped):
            M.skin_of(who, tally("skin"), NOON.isoformat())


def test_care_open_binds_to_me_or_one_person_and_never_another() -> None:
    assert CARE_OPEN_TARGET == r"^(me|cp_[0-9a-f]{12})$"
    mine = purpose_binding(UID, "care_open", "me")
    assert mine and mine != purpose_binding(UID, "care_open", PID)  # my proof opens only mine
    for target in (None, "", "ME", "me2", "fp_0123456789ab", "cp_0123456789AB"):
        with pytest.raises(PermissionRejected):
            purpose_binding(UID, "care_open", target)


async def test_my_skin_is_its_own_sealed_document_bound_to_me() -> None:
    docs, ring = MemoryDocs(), Keyring(KEY)
    store = care_store(ring, docs=docs)
    kept = await store.keep_skin(UID, M.skin_of("me", tally("skin"), NOON.isoformat()))
    await store.keep_skin(UID, M.skin_of(PID, tally("skin"), NOON.isoformat()))
    assert [r.id for r in await store.skin(UID, "me")] == [kept.id]
    doc = docs._data[f"jarvis_care_skin/{UID}_me"]
    assert doc["who"] == "me" and "change_d10" not in json_text(doc)  # sealed, never in clear
    assert ring.cipher("care").decrypt(doc["blob"], aad=f"care_skin/{UID}/me/v1")
    assert (await store.counts(UID))[2] == 2
    assert len((await store.export(UID, "care_skin"))["skin"]) == 2
    assert await store.delete_people(UID) == 0  # nobody in Care: my own skin stays
    assert [r.id for r in await store.skin(UID, "me")] == [kept.id]
    assert await store.drop_skin(UID) == 2  # Privacy's "Skin tracking" row deletes mine too
    assert await store.skin(UID, "me") == []


def json_text(doc: dict[str, Any]) -> str:
    return " ".join(str(v) for v in doc.values())


def test_the_owner_opens_his_own_skin_with_his_passkey_every_time(settings: Settings) -> None:
    store = care_store(Keyring(KEY))
    perms, skin = Perms(), FakeSkin(store)
    with _client(settings, CareApp(store, skin=skin), perms) as c:
        opened = c.post("/v1/care/skin/open", headers=AUTH, json={"who": "me"})
        assert opened.status_code == 200, opened.text
        owner = primary_user_id(c.app.state.settings)
        assert perms.asked == [("care_open", "me")] and skin.opened == [(owner, "me")]
        view = {**AUTH, "X-Care-View": opened.json()["token"]}
        kept = c.post("/v1/care/skin", headers=view, json={"who": "me", "tally": tally("skin")})
        assert kept.status_code == 201, kept.text
        assert kept.json()["kept"]["who"] == "me"
        seen = c.get("/v1/care/skin?who=me", headers=view)
        assert [r["who"] for r in seen.json()["skin"]] == ["me"]
        again = c.post("/v1/care/skin/open", headers=AUTH, json={"who": "me"})
        assert again.status_code == 200 and perms.asked[-1] == ("care_open", "me")  # every time
    with _client(settings, CareApp(store, skin=FakeSkin(store)), Perms(refuse=True)) as c:
        refused = c.post("/v1/care/skin/open", headers=AUTH, json={"who": "me"})
        assert (refused.status_code, refused.json()["error"]) == (403, "passkey_rejected")
    with _client(settings, CareApp(store, skin=FakeSkin(store))) as c:  # no passkey, no Google
        refused = c.post("/v1/care/skin/open", headers=AUTH, json={"who": "me"})
        assert (refused.status_code, refused.json()["error"]) == (403, "proof_required")


def test_skin_still_refuses_anyone_but_me_or_a_person_in_care(settings: Settings) -> None:
    store = care_store(Keyring(KEY))
    with _client(settings, CareApp(store, skin=FakeSkin(store)), Perms()) as c:
        for method, path, body in (
            ("POST", "/v1/care/skin/open", {"who": "fp_0123456789ab"}),
            ("POST", "/v1/care/skin/open", {"who": "ME"}),
            ("GET", "/v1/care/skin?who=fp_0123456789ab", None),
            ("POST", "/v1/care/skin", {"who": "someone"}),
        ):
            got = c.request(method, path, json=body, headers=AUTH)
            assert got.status_code == 422, (method, path, got.text)
