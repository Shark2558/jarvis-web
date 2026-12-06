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
    ref = store.skin_ref(UID, "me")  # v10.0.1 (G121): whose, only as a keyed reference
    doc = docs._data[f"jarvis_care_skin/{UID}_{ref}"]
    assert doc["ref"] == ref and "who" not in doc and "change_d10" not in json_text(doc)
    assert ring.cipher("care").decrypt(doc["blob"], aad=f"care_skin/{UID}/{ref}/v2")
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


# ---- the skin service (`jarvis.coach.care.skin`): the door, the audit, numbers only --------------
class BrokenAudit:
    async def append(self, **kw: Any) -> Any:
        raise RuntimeError("the audit store is down")


async def _with_person(store: Any, pid: str = PID) -> None:
    from r10_fakes import person

    def put(cur: M.CarePeople) -> tuple[M.CarePeople, None]:
        return cur.model_copy(update={"people": (*cur.people, person(pid))}), None

    await store.change_people(UID, put)


def _service(store: Any = None, audit: Any = None, clock: Any = None) -> Any:
    from r10_fakes import Clock

    from jarvis.coach.care.skin import SkinService
    from jarvis.tools.audit import AuditLog

    return SkinService(
        store if store is not None else care_store(Keyring(KEY)),
        audit=audit if audit is not None else AuditLog(),
        now=clock or Clock(),
    )


async def test_every_open_is_audited_with_when_and_whose_and_never_a_number() -> None:
    """v10.0.1 (G121): whose is the keyed reference in the entry's hashed arguments; the words
    say what happened and never name the person ("me" or an id) in clear."""
    from jarvis.tools.audit import AuditLog, args_hash

    audit, store = AuditLog(), care_store(Keyring(KEY))
    await _with_person(store)
    skin = _service(store, audit)
    first = await skin.open(UID, "me")
    second = await skin.open(UID, PID)
    assert first != second and len(first) >= 32  # a fresh door each time
    entries = (await audit.tail(10)).entries
    assert [(e.tool, e.outcome) for e in entries] == [("care_skin_open", "opened")] * 2
    assert [e.detail for e in entries] == ["skin tracking opened"] * 2
    assert [e.args_hash for e in entries] == [
        args_hash({"user": UID, "ref": store.skin_ref(UID, who)}) for who in ("me", PID)
    ]
    for e in entries:
        assert first not in e.model_dump_json() and second not in e.model_dump_json()
        assert PID not in e.model_dump_json() and not any(ch.isdigit() for ch in e.detail)
    assert await audit.verify_all()


async def test_no_audit_no_door() -> None:
    from jarvis.coach.care.store import CareUnavailable

    with pytest.raises(CareUnavailable):
        await _service(audit=BrokenAudit()).open(UID, "me")


async def test_a_person_without_a_yes_has_no_skin_door_and_me_needs_none() -> None:
    from jarvis.coach.care.consent import NoConsent

    skin = _service()
    with pytest.raises(NoConsent):
        await skin.open(UID, PID)  # nobody added: no yes on record
    assert await skin.open(UID, "me")
    with pytest.raises(ValueError):
        await skin.open(UID, "fp_0123456789ab")


async def test_the_door_is_bound_to_whose_skin_and_closes_after_5_minutes() -> None:
    from datetime import timedelta

    from r10_fakes import Clock

    from jarvis.coach.care.ports import VIEW_S, Refused

    clock, store = Clock(), care_store(Keyring(KEY))
    await _with_person(store)
    skin = _service(store, clock=clock)
    mine = await skin.open(UID, "me")
    kept = await skin.keep(UID, "me", mine, {"who": "me", "tally": tally("skin")})
    assert kept.who == "me" and [r.id for r in await skin.list(UID, "me", mine)] == [kept.id]
    for uid, who, token in ((UID, PID, mine), ("someone-else", "me", mine), (UID, "me", "nope")):
        with pytest.raises(Refused):
            await skin.list(uid, who, token)
    clock.at += timedelta(seconds=VIEW_S - 1)
    assert await skin.list(UID, "me", mine)
    clock.at += timedelta(seconds=2)
    with pytest.raises(Refused, match="5 minutes"):
        await skin.list(UID, "me", mine)
    with pytest.raises(Refused):
        await skin.keep(UID, "me", mine, {"who": "me", "tally": tally("skin")})


async def test_a_new_open_closes_the_last_door_for_the_same_skin() -> None:
    from jarvis.coach.care.ports import Refused

    skin = _service()
    old = await skin.open(UID, "me")
    new = await skin.open(UID, "me")
    assert await skin.list(UID, "me", new) == []
    with pytest.raises(Refused):
        await skin.list(UID, "me", old)


async def test_only_numbers_are_kept_never_a_picture_or_a_point() -> None:
    from jarvis.coach.care.ports import Refused

    skin = _service()
    door = await skin.open(UID, "me")
    for bad in (
        {**tally("skin"), "points": [[0.41, 0.52]]},
        {**tally("skin"), "picture": "data:image/png;base64,AAAA"},
        {**tally("skin"), "reviewer": "doctor"},
        {k: v for k, v in tally("skin").items() if k != "matches"},  # the reviewer's answer: always
        "not a tally",
    ):
        with pytest.raises(Refused):
            await skin.keep(UID, "me", door, {"who": "me", "tally": bad})
    assert await skin.list(UID, "me", door) == []


async def test_a_person_whose_yes_is_gone_gets_nothing_kept_even_behind_an_open_door() -> None:
    from jarvis.coach.care.consent import NoConsent

    store = care_store(Keyring(KEY))
    await _with_person(store)
    skin = _service(store)
    door = await skin.open(UID, PID)
    await store.forget_person(UID, PID)
    with pytest.raises(NoConsent):
        await skin.keep(UID, PID, door, {"who": PID, "tally": tally("skin")})


async def test_the_open_doors_are_few_and_none_outlives_its_5_minutes() -> None:
    from jarvis.coach.care.skin import DOORS_MAX

    skin = _service()
    doors = [await skin.open(f"owner-{i}", "me") for i in range(DOORS_MAX + 5)]
    assert skin.open_doors() <= DOORS_MAX
    assert await skin.list(f"owner-{DOORS_MAX + 4}", "me", doors[-1]) == []


def test_the_owner_tracks_his_own_skin_through_the_real_door(settings: Settings) -> None:
    """The Workshop's test, end to end: the passkey (every time), the 5-minute door, the audit,
    numbers only."""
    from datetime import timedelta

    from r10_fakes import Clock

    from jarvis.tools.audit import AuditLog

    store, audit, clock, perms = care_store(Keyring(KEY)), AuditLog(), Clock(), Perms()
    skin = _service(store, audit, clock)
    with _client(settings, CareApp(store, skin=skin), perms) as c:
        opened = c.post("/v1/care/skin/open", headers=AUTH, json={"who": "me"})
        assert opened.status_code == 200 and opened.json()["expires_in"] == 300
        view = {**AUTH, "X-Care-View": opened.json()["token"]}
        kept = c.post("/v1/care/skin", headers=view, json={"who": "me", "tally": tally("skin")})
        assert kept.status_code == 201 and set(kept.json()["kept"]) == {"id", "at", "who", "tally"}
        point = {**tally("skin"), "points": [[0.4, 0.5]]}
        bad = c.post("/v1/care/skin", headers=view, json={"who": "me", "tally": point})
        assert bad.status_code == 422
        assert len(c.get("/v1/care/skin?who=me", headers=view).json()["skin"]) == 1
        clock.at += timedelta(seconds=301)
        late = c.get("/v1/care/skin?who=me", headers=view)
        assert late.status_code == 422 and "passkey" in late.json()["detail"]
        assert c.get("/v1/care/skin?who=me", headers=AUTH).status_code == 422  # no door, nothing
    assert perms.asked == [("care_open", "me")]


async def test_the_audit_names_the_skin_door_and_each_keep() -> None:
    from jarvis.tools.audit import AuditLog

    audit = AuditLog()
    skin = _service(audit=audit)
    door = await skin.open(UID, "me")
    await skin.keep(UID, "me", door, {"who": "me", "tally": tally("skin")})
    tools = [(e.tool, e.outcome) for e in (await audit.tail(10)).entries]
    assert tools == [("care_skin_open", "opened"), ("care_skin_keep", "kept")]


async def test_a_keep_is_never_undone_by_an_audit_outage_after_it() -> None:
    from jarvis.tools.audit import AuditLog

    class FailsOnKeep(AuditLog):
        async def append(self, **kw: Any) -> Any:
            if kw.get("tool") == "care_skin_keep":
                raise RuntimeError("the audit store is down")
            return await super().append(**kw)

    skin = _service(audit=FailsOnKeep())
    door = await skin.open(UID, "me")
    kept = await skin.keep(UID, "me", door, {"who": "me", "tally": tally("skin")})
    assert [r.id for r in await skin.list(UID, "me", door)] == [kept.id]


# ---- the use case (console-coach-skin.js), through the REAL core and measure body --------------
def _skin_once(**o: Any) -> dict[str, Any]:
    from r10_fakes import FIXTURES, run_node

    got: dict[str, Any] = run_node(FIXTURES / "skin.mjs", "mod.skinOnce", {"seed": 3804, **o})
    return got


def _texts(view: list[dict[str, Any]]) -> list[str]:
    return [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]


SKIN_JS = "console-coach-skin.js"


def test_the_skin_module_holds_to_the_guard_and_says_only_the_plans_words() -> None:
    from r7_fakes_b import use_case_problems
    from r7_jsguard import tokens
    from r10_fakes import STATIC

    from jarvis.coach.care import words

    js = (STATIC / SKIN_JS).read_text(encoding="utf-8")
    assert use_case_problems(js) == [] and js.isascii() and len(js.splitlines()) <= 800
    strings = [t.text for t in tokens(js) if t.kind in ("str", "tmpl")]
    assert words.scan(strings) == []
    for fixed in (words.COLOUR_ONLY, words.PHOTO_GONE):  # 6.2's lines, word for word
        assert fixed in strings, fixed
    assert "This care check is not built yet." not in js


def test_a_measured_photo_gives_numbers_only_and_nothing_is_kept_without_the_reviewer() -> None:
    from jarvis.coach.care import words
    from jarvis.coach.usecases import VIEW_KINDS, parse_tally

    got = _skin_once()
    tally, view = got["last"]["tally"], got["last"]["view"]
    assert set(tally) == {"started_at", "ended_at", "reach_d10", "change_d10", "white"}
    assert len(tally["reach_d10"]) == 8 and all(10 <= r <= 29 for r in tally["reach_d10"])
    assert parse_tally("skin", tally) is None  # the reviewer's answer: theirs, never made up
    for reviewer, matches in (("person", True), ("nurse", False), ("owner", True)):
        assert parse_tally("skin", {**tally, "reviewer": reviewer, "matches": matches})
    truth = got["truth"]
    for measured, true in zip(tally["reach_d10"], truth["reach"], strict=True):
        assert abs(measured / 10 - true) <= 0.25
    assert abs(tally["change_d10"] / 10 - truth["change"]) <= 2
    assert {w["kind"] for w in view} <= set(VIEW_KINDS)
    said = _texts(view)
    assert words.PHOTO_GONE in said and words.COLOUR_ONLY in said and words.scan(said) == []
    bigs = {w["word"]: w["n"] for w in view if w["kind"] == "big"}
    assert bigs["Colour change"] == tally["change_d10"] / 10
    assert bigs["Furthest reach, times the stoma's radius"] == max(tally["reach_d10"]) / 10


def test_it_counts_the_areas_as_they_are_measured_and_shows_nothing_before() -> None:
    got = _skin_once(watch=True)
    bars = [w["n"] for s in got["steps"] for w in s["view"] if w["kind"] == "bar"]
    assert bars == [25, 50, 75] and all(s["tally"] is None for s in got["steps"][:3])
    assert got["steps"][-1]["tally"] is not None


def test_taps_too_close_or_an_area_outside_the_photo_keep_nothing() -> None:
    where = "Tap the stoma's centre, then its edge, with the whole area around it in the photo."
    close = {"centre": {"x": 0.5, "y": 0.5}, "edge": {"x": 0.505, "y": 0.5}}
    corner = {"centre": {"x": 0.12, "y": 0.15}, "edge": {"x": 0.2, "y": 0.15}}
    for taps in (close, corner):
        got = _skin_once(taps=taps)
        assert got["last"]["tally"] is None and where in _texts(got["last"]["view"])


def test_a_pane_that_measured_the_wrong_place_gets_no_result() -> None:
    got = _skin_once(shift=0.02)  # every box 2 % of the photo off the one its taps give
    assert got["last"]["tally"] is None
    assert "Measuring…" in _texts(got["last"]["view"])


def test_a_dark_photo_is_refused_and_no_paper_says_the_colours_are_about() -> None:
    dark = _skin_once(dark=True)
    assert dark["last"]["tally"] is None
    assert any("too dark" in t for t in _texts(dark["last"]["view"]))
    plain = _skin_once(paper=False)
    assert plain["last"]["tally"]["white"] is False
    assert any(t.startswith("No white paper in the photo") for t in _texts(plain["last"]["view"]))
    assert _skin_once()["last"]["tally"]["white"] is True


def test_the_same_photo_gives_the_same_numbers() -> None:
    assert _skin_once()["last"]["tally"] == _skin_once()["last"]["tally"]
