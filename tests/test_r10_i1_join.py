# tests/test_r10_i1_join.py -- R10 I1 join (docs/plans/r10-integration/I1-NOTES.md): the app joins
# builders A, B and C (D, the screens, joins later). On a real app's startup (mock brain, a made-up
# token key, a clock the test moves):
#   - every port on `app.state.care`: A's People, Readings and the NHS's Bands; B's CDC Checklist;
#     C's skin door (over the app's own audit chain) and D10's MaskGate;
#   - every /v1/care route answering for real (none 501) with `care_enabled` on;
#   - GET /v1/care's sources: A's band rows and B's checklist row under the same source keys, the
#     children's band line in the NHS page's own words ("38 °C or more"), a baby's urgent row;
#   - the typed reading's formula (tenths of a °F to tenths of a °C) kept at both ends of a body
#     temperature and refused past them;
#   - B's refusals (the fall survey, the bed incline, the sleep set-up) and C's gate (a live mask
#     result while MASK_LIVE is False) reaching the screen in their own words from Readings.keep;
#   - C's gap closed: the nebuliser's set-up (and the clinician's bed range) kept for "me" too;
#   - Privacy's three rows, the morning sweep past retention, the coach store and the AI's tool
#     never seeing a care reading, nothing of Care in the brief, a push, a nudge, Telegram or
#     Vitals; the six R10 evals gated in the mock run (ADD G80's lesson).
# Made-up data only.
from __future__ import annotations

import ast
import base64
import importlib.util
import json
import math
import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx
import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr

from jarvis.api import create_app
from jarvis.api.care import CareApp
from jarvis.api.identity import primary_user_id
from jarvis.api.tick_wiring import tick_jobs
from jarvis.coach.care import falls, setups
from jarvis.coach.care import words as W
from jarvis.coach.care.nebuliser import MASK_LIVE, MaskGateService
from jarvis.coach.care.people import CarePeopleService
from jarvis.coach.care.readings import ReadingsService
from jarvis.coach.care.skin import SkinService
from jarvis.coach.care.thermo import BANDS, NhsBands, c10_of
from jarvis.config import Settings
from jarvis.llm.mock_provider import MockProvider
from jarvis.memory.inmemory import InMemorySessionStore

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "jarvis"
KEY = SecretStr(base64.b64encode(bytes(range(101, 133))).decode())  # a made-up token key
NOON = datetime(2026, 12, 3, 6, 30, tzinfo=UTC)
T0 = int(NOON.timestamp())
NAME = "Nanu Testcase"  # a made-up person: the needle for "nothing of Care reaches ..."
R10_EVALS = ("thermometer", "falls", "sleep_setup", "bed_incline", "nebuliser", "skin")
SOURCE_KEYS = {"use", "name", "publisher", "address", "reviewed"}
SIG = {"part": "cup", "shares": [0.5, 0.3, 0.2], "lab": [62.0, 4.5, -18.0]}


class Clock:
    def __init__(self, at: datetime = NOON) -> None:
        self.at = at

    def __call__(self) -> datetime:
        return self.at


@asynccontextmanager
async def running(
    s: Settings, clock: Clock | None = None
) -> AsyncIterator[tuple[FastAPI, AsyncClient]]:
    app = create_app(s, provider=MockProvider(), store=InMemorySessionStore())
    app.state.helpers_now = clock or Clock()
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            yield app, c


def sealed(settings: Settings, **over: Any) -> Settings:
    return settings.model_copy(update={"token_key": KEY, **over})


def _span(**fields: Any) -> dict[str, Any]:
    return {"started_at": T0, "ended_at": T0 + 60, **fields}


THERMO = _span(temp_c10=384, unit="C", read="camera", corrected=False, score=93)
SKIN = _span(reach_d10=[12, 13, 10, 11, 15, 10, 10, 12], change_d10=58, white=True,
             reviewer="nurse", matches=True)  # fmt: skip


async def _person(c: AsyncClient, **over: Any) -> str:
    body = {"name": NAME, "relation": "family", "age_group": "adult", "given_by": "self",
            "consent_version": "cc1", "confirm": True, **over}  # fmt: skip
    r = await c.post("/v1/care/people", json=body)
    assert r.status_code == 201, r.text
    return str(r.json()["person"]["id"])


async def _keep(c: AsyncClient, use: str, who: str, tally: dict[str, Any]) -> httpx.Response:
    return await c.post(
        "/v1/care/readings", json={"use": use, "who": who, "tally": tally, "confirmed": True}
    )


async def _open_skin(c: AsyncClient, who: str) -> dict[str, str]:
    r = await c.post("/v1/care/skin/open", json={"who": who})  # dev: no passkey enrolled
    assert r.status_code == 200, r.text
    return {"X-Care-View": r.json()["token"]}


# ---- the whole app -------------------------------------------------------------------------------
async def test_the_app_joins_every_r10_part(settings: Settings) -> None:
    async with running(sealed(settings)) as (app, c):
        care = app.state.care
        assert isinstance(care, CareApp) and care.store.sealed
        assert isinstance(care.people, CarePeopleService)
        assert isinstance(care.readings, ReadingsService)
        assert isinstance(care.bands, NhsBands)
        assert isinstance(care.checklist, falls.FallChecklist)
        assert isinstance(care.skin, SkinService)
        assert isinstance(care.mask, MaskGateService)
        assert care.mask.live() is MASK_LIVE is False  # D10: the eval's recorded answer
        assert (await c.get("/v1/care")).json()["mask_live"] is False
        await _open_skin(c, "me")  # the door is audited in the app's own chain, first
        tail = await app.state.gateway.audit.tail(5)
        assert [e.tool for e in tail.entries][-1] == "care_skin_open" and tail.verified


async def test_without_the_setting_care_is_off(settings: Settings) -> None:
    async with running(sealed(settings, care_enabled=False)) as (app, c):
        assert app.state.care is None
        r = await c.get("/v1/care")
        assert (r.status_code, r.json()["error"]) == (404, "care_off")


async def test_every_care_route_answers_for_real_and_none_says_not_built(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (_app, c):
        got: dict[str, int] = {}

        async def call(method: str, path: str, **kw: Any) -> httpx.Response:
            r = await c.request(method, f"/v1/care{path}", **kw)
            got[f"{method} {path.split('?')[0]}"] = r.status_code
            return r

        assert (await call("GET", "")).json()["checklist"]["rooms"]["stairs"]
        body = {"name": NAME, "relation": "family", "age_group": "adult", "given_by": "self",
                "consent_version": "cc1", "confirm": True}  # fmt: skip
        pid = (await call("POST", "/people", json=body)).json()["person"]["id"]
        await call("PUT", f"/people/{pid}", json={"clinician": {"bed_from": 30, "bed_to": 45}})
        await call("PUT", "/people/me", json={"references": {"parts": [SIG]}})
        await call("PUT", "/settings", json={"unit": "F", "keep_days": {"readings": 60}})
        reading = {"use": "thermo", "who": pid, "tally": THERMO, "confirmed": True}
        kept = await call("POST", "/readings", json=reading)
        await call("GET", f"/readings?who={pid}&days=30")
        token = (await call("POST", "/skin/open", json={"who": pid})).json()["token"]
        view = {"X-Care-View": token}
        await call("POST", "/skin", json={"who": pid, "tally": SKIN}, headers=view)
        sid = (await call("GET", f"/skin?who={pid}", headers=view)).json()["skin"][0]["id"]
        await call("DELETE", f"/skin/{sid}?who={pid}", headers=view)
        await call("DELETE", f"/readings/{kept.json()['kept']['id']}")
        await call("DELETE", f"/people/{pid}", json={})  # dev: no passkey enrolled
        assert 501 not in got.values(), got
        assert all(code < 300 for code in got.values()), got
        assert len(got) == 13  # every route of plan 4.9 (+ "me"'s set-up, + one skin result)


# ---- A and B: the sourced rows the console picks its words from ----------------------------------
async def test_the_band_rows_and_the_checklist_row_share_their_source_keys(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (_app, c):
        body = (await c.get("/v1/care")).json()
        rows = body["sources"]
        assert all(SOURCE_KEYS <= set(r) and all(isinstance(v, str) for v in r.values())
                   for r in rows), rows  # fmt: skip
        thermo = [r for r in rows if r["use"] == "thermo"]
        assert len(thermo) == len(BANDS) and {r["publisher"] for r in thermo} == {"NHS"}
        cdc = [r for r in rows if r["use"] != "thermo"]  # D's shape: a row a CDC question
        assert {r["use"] for r in cdc} == {"fall-survey"} and len(cdc) == len(falls.CHECKLIST)
        assert all({"id", "rooms", "question", "tip"} <= set(r) for r in cdc)
        hall = [r["id"] for r in cdc if "hall" in r["rooms"].split()]
        assert hall == list(body["checklist"]["rooms"]["hall"])  # the same as B's `checklist`
        child = next(r for r in thermo if r["ages"] == "child baby_3_6m baby_under_3m")
        assert child["line"] == (
            "38 °C or more: a high temperature (by NHS, High temperature (fever) in children, "
            "2024)."
        )  # the children's page's own words, never the mockup's "or above"
        urgent = [r for r in thermo if r["urgent"] == "yes"]
        assert {r["ages"] for r in urgent} == {"baby_under_3m", "baby_3_6m"}
        assert all("urgent medical advice. Talk to your doctor now." in r["line"] for r in urgent)
        assert body["settings"]["unit"] == "C"  # the thermometer's set-up: his unit, the rows
        assert W.scan(r["line"] for r in thermo) == []


async def test_a_typed_reading_is_kept_as_tenths_of_a_degree_c_at_both_ends(
    settings: Settings,
) -> None:
    def pane(v10: int, unit: str) -> int:  # the pane's formula (A's notes), as D types it
        return math.floor((v10 - 320) * 5 / 9 + 0.5) if unit == "F" else v10

    for v10 in range(896, 1111):  # 89.6 to 111.0 °F: every typed °F is the server's own number
        assert pane(v10, "F") == c10_of(v10, 1, "F")
    # past them the server refuses what leaves 32.0-43.9 °C (111.1 °F rounds to 43.9 °C: the
    # pane's own °F bounds refuse it first, in NOT_BODY's words)
    async with running(sealed(settings)) as (_app, c):
        for v10, unit, code in ((896, "F", 201), (1110, "F", 201), (1013, "F", 201),
                                (320, "C", 201), (439, "C", 201), (1112, "F", 422),
                                (895, "F", 422), (440, "C", 422), (319, "C", 422)):  # fmt: skip
            typed = _span(temp_c10=pane(v10, unit), unit=unit, read="typed", corrected=True,
                          score=0)  # fmt: skip
            r = await _keep(c, "thermo", "me", typed)
            assert r.status_code == code, (v10, unit, r.text)
        bad = {**THERMO, "corrected": True}  # a camera reading he changed is typed, not camera
        r = await _keep(c, "thermo", "me", bad)
        assert (r.status_code, r.json()["detail"]) == (422, "A camera reading is kept only as "
                                                       "the reader proposed it.")  # fmt: skip
        kept = (await c.get("/v1/care/readings?who=me")).json()["readings"]
        assert [r["tally"]["temp_c10"] for r in kept if r["tally"]["unit"] == "F"].count(385) == 1


# ---- B and C: each refusal reaches the screen in its own words -----------------------------------
ROOM = {"furniture": 1, "floor": 0, "pet": 0, "dim": False}


@pytest.mark.parametrize(
    ("use", "tally", "words"),
    [
        ("fall-survey", _span(room="hall", seen=ROOM, said_not=0, ticks=["stair_light"],
                              photos=1), falls.NOT_THIS_ROOM),
        ("fall-survey", _span(room="hall", seen=ROOM, said_not=2, ticks=[], photos=1),
         falls.TOO_MANY_NOT),
        ("fall-survey", _span(room="hall", seen=ROOM, said_not=0, ticks=[], photos=0),
         falls.NO_PHOTO),
        ("bed-incline", _span(angle_d10=321, way="photo", zeroed=True, inside="none"),
         setups.PHOTO_NO_ZERO),
        ("bed-incline", _span(angle_d10=321, way="sensor", zeroed=True, inside="yes"),
         setups.RANGE_CHANGED),  # no clinician's range for "me" yet: "yes" is a made-up verdict
        ("sleep-setup", _span(usable=True, reasons=[], retakes=0, night=False),
         setups.NIGHT_FIRST),
        ("nebuliser", _span(parts_seen=3, parts_ticked=1, joins=3, mask="covers", mode="live"),
         W.CHECKLIST_ONLY),  # D10: the live mask check is shut, so a live result is refused
    ],
)  # fmt: skip
async def test_b_and_cs_refusals_reach_the_screen_in_the_plans_words(
    settings: Settings, use: str, tally: dict[str, Any], words: str
) -> None:
    async with running(sealed(settings)) as (_app, c):
        r = await _keep(c, use, "me", tally)
        assert (r.status_code, r.json()) == (422, {"error": "bad_request", "detail": words})
        assert (await c.get("/v1/care/readings?who=me")).json()["readings"] == []


async def test_what_the_rules_allow_is_kept(settings: Settings) -> None:
    async with running(sealed(settings)) as (_app, c):
        pid = await _person(c)
        r = await c.put(f"/v1/care/people/{pid}", json={"clinician": {"bed_from": 30,
                                                                       "bed_to": 45}})  # fmt: skip
        assert r.status_code == 200, r.text
        for use, tally in (
            ("fall-survey", _span(room="stairs", seen=ROOM, said_not=1,
                                  ticks=["stair_light", "handrails"], photos=2)),
            ("bed-incline", _span(angle_d10=321, way="sensor", zeroed=True, inside="yes")),
            ("bed-incline", _span(angle_d10=480, way="photo", zeroed=False, inside="above")),
            ("sleep-setup", _span(usable=False, reasons=["night_unseen"], retakes=1,
                                  night=False)),
            ("nebuliser", _span(parts_seen=2, parts_ticked=2, joins=3, mask="checklist",
                                mode="checklist")),
        ):  # fmt: skip
            got = await _keep(c, use, pid, tally)
            assert got.status_code == 201, (use, got.text)
        r = await _keep(c, "bed-incline", "me", _span(angle_d10=321, way="sensor", zeroed=True,
                                                      inside="none"))  # fmt: skip
        assert r.status_code == 201, r.text


# ---- C's gap: "me" has a nebuliser set-up (and a clinician's range) too --------------------------
async def test_mes_nebuliser_set_up_and_bed_range_are_kept_like_a_persons(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (app, c):
        uid = primary_user_id(app.state.settings)
        mask = {"look": "on", "bands": [[60.0, 5.0, 10.0]] * 4}
        refs = {"parts": [SIG], "mask": [mask]}
        r = await c.put(
            "/v1/care/people/me",
            json={"references": refs, "clinician": {"bed_from": 30, "bed_to": 45}},
        )
        assert r.status_code == 200, r.text
        me = r.json()["me"]
        assert me["references"]["parts"][0]["part"] == "cup" and me["clinician"]["bed_to"] == 45
        assert (await c.get("/v1/care")).json()["me"] == me  # the pane's `refs` for "me"
        inside = _span(angle_d10=321, way="sensor", zeroed=True, inside="yes")
        assert (await _keep(c, "bed-incline", "me", inside)).status_code == 201
        for bad in ({"name": "Me"}, {"age_group": "child"}, {"renew": True},
                    {"references": {"parts": [SIG, SIG]}}):  # fmt: skip
            r = await c.put("/v1/care/people/me", json=bad)
            assert r.status_code == 422, (bad, r.text)
        assert (await c.request("DELETE", "/v1/care/people/me", json={})).status_code == 422
        row = app.state.privacy.registry.get("care_people")
        assert row is not None
        assert (await row.export_fn(uid))["me"] == me  # type: ignore[misc]
        await row.delete_fn(uid)  # type: ignore[misc]
        assert (await c.get("/v1/care")).json()["me"] == {
            "references": {"parts": [], "mask": []},
            "clinician": None,
        }


# ---- D's item: one skin result deleted, behind the same door ------------------------------------
async def test_one_skin_result_is_deleted_only_through_the_open_door(settings: Settings) -> None:
    async with running(sealed(settings)) as (app, c):
        uid = primary_user_id(app.state.settings)
        view = await _open_skin(c, "me")
        for _ in range(2):
            r = await c.post("/v1/care/skin", json={"who": "me", "tally": SKIN}, headers=view)
            assert r.status_code == 201
        sid = (await c.get("/v1/care/skin?who=me", headers=view)).json()["skin"][0]["id"]
        shut = await c.delete(f"/v1/care/skin/{sid}?who=me")  # no view token: the door asks first
        assert (shut.status_code, shut.json()["detail"]) == (422, "Open skin tracking with your "
                                                             "passkey first.")  # fmt: skip
        assert (await c.delete(f"/v1/care/skin/{sid}?who=me", headers=view)).json() == {
            "deleted": True
        }
        again = await c.delete(f"/v1/care/skin/{sid}?who=me", headers=view)
        assert again.status_code == 404
        assert len(await app.state.care.store.skin(uid, "me")) == 1
        tail = await app.state.gateway.audit.tail(5)
        assert [e.tool for e in tail.entries][-1] == "care_skin_delete"
        assert "sk_" not in json.dumps([e.model_dump(mode="json") for e in tail.entries])
        bad = await c.delete("/v1/care/skin/sk_nothex?who=me", headers=view)
        assert bad.status_code == 422


# ---- D's item: linking someone from Faces reads names only, the owner's only ---------------------
FACES_KEYS = {"id", "name", "relation", "child", "vip", "state", "consent_at", "consent_version",
              "renewal_due", "pictures", "laptop_code"}  # fmt: skip


async def test_faces_gives_the_link_names_and_ids_only_and_only_to_the_owner(
    settings: Settings,
) -> None:
    async with running(sealed(settings, api_token=SecretStr("r10-i1-made-up"))) as (_app, c):
        assert (await c.get("/v1/faces")).status_code == 401  # nobody but the owner
        r = await c.get("/v1/faces", headers={"Authorization": "Bearer r10-i1-made-up"})
        assert r.status_code == 200, r.text
        assert all(set(p) <= FACES_KEYS for p in r.json()["people"])  # never a picture or a face
    pane = (SRC / "api" / "static" / "console-coach-care-people.js").read_text(encoding="utf-8")
    body = pane[pane.index("async function faces(") :]
    body = body[: body.index("\nfunction ")]
    used = set(re.findall(r"\bp\.([a-z_]+)", body))
    assert used == {"id", "name", "state"}, used  # the pane reads a name and an id, nothing else
    assert "/v1/faces'" in body and body.count("K.api(") == 1  # one GET, nothing sent


# ---- everyone: Privacy, the sweep, the coach store and the AI's tool -----------------------------
async def test_privacys_three_care_rows_count_export_and_delete(settings: Settings) -> None:
    async with running(sealed(settings)) as (app, c):
        uid = primary_user_id(app.state.settings)
        pid = await _person(c)
        assert (await _keep(c, "thermo", pid, THERMO)).status_code == 201
        assert (await _keep(c, "thermo", "me", THERMO)).status_code == 201
        view = await _open_skin(c, pid)
        assert (await c.post("/v1/care/skin", json={"who": pid, "tally": SKIN},
                             headers=view)).status_code == 201  # fmt: skip
        reg = app.state.privacy.registry
        rows = {i: reg.get(i) for i in ("care_people", "care_readings", "care_skin")}
        counts = {}
        for rid, row in rows.items():
            assert row is not None
            seen = await row.describe(uid)
            assert seen.delete == "passkey" and seen.export, rid
            counts[rid] = seen.count
            dump = json.dumps(await row.export_fn(uid))  # type: ignore[misc]
            assert not {"photo", "picture", "box", "point", "image"} & set(_keys(dump)), rid
        assert counts == {"care_people": 1, "care_readings": 2, "care_skin": 1}
        assert await rows["care_skin"].delete_fn(uid) == 1  # type: ignore[misc,union-attr]
        assert await rows["care_people"].delete_fn(uid) >= 2  # type: ignore[misc,union-attr]
        left = (await c.get("/v1/care/readings")).json()["readings"]
        assert [r["who"] for r in left] == ["me"]  # his own stay
        assert await rows["care_readings"].delete_fn(uid) == 1  # type: ignore[misc,union-attr]
        for rid, row in rows.items():
            assert (await row.describe(uid)).count == 0, rid  # type: ignore[union-attr]


def _keys(dump: str) -> list[str]:
    def walk(v: Any) -> list[str]:
        if isinstance(v, dict):
            return [*v, *(k for x in v.values() for k in walk(x))]
        if isinstance(v, list):
            return [k for x in v for k in walk(x)]
        return []

    return walk(json.loads(dump))


async def test_the_morning_sweep_deletes_what_is_past_its_keep_days(settings: Settings) -> None:
    clock = Clock(NOON - timedelta(days=95))
    async with running(sealed(settings), clock) as (app, c):
        uid = primary_user_id(app.state.settings)
        assert (await _keep(c, "thermo", "me", THERMO)).status_code == 201  # 95 days old
        view = await _open_skin(c, "me")
        assert (await c.post("/v1/care/skin", json={"who": "me", "tally": SKIN},
                             headers=view)).status_code == 201  # fmt: skip
        clock.at = NOON - timedelta(days=10)
        assert (await _keep(c, "thermo", "me", THERMO)).status_code == 201  # 10 days old
        clock.at = NOON
        [job] = [j for j in tick_jobs(app) if j.name == "care_sweep"]
        assert await job.run([uid]) == {"swept": 2, "failed": 0}
        left = (await c.get("/v1/care/readings?days=365")).json()["readings"]
        assert len(left) == 1  # the reading inside his 90 days stays
        assert await app.state.care.store.skin(uid, "me") == []  # skin past its 30 days


async def test_the_coach_store_and_the_ais_tool_never_see_a_care_reading(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (app, c):
        uid = primary_user_id(app.state.settings)
        assert (await _keep(c, "thermo", "me", THERMO)).status_code == 201
        coach = app.state.coach
        assert coach is not None
        assert await coach.store.list(uid, days=7) == []
        r = await c.post(
            "/v1/coach/results",
            json={"use": "thermo", "who": "me", "session": "s1", "tally": THERMO},
        )
        assert r.status_code >= 400  # the coach's own route refuses a care check
        assert await coach.store.list(uid, days=7) == []
        tool = app.state.gateway.registry.get("coach_results")
        assert tool is not None
        enum = json.dumps(tool.spec().input_schema)
        assert '"thermo"' not in enum and "fall-survey" not in enum and '"skin"' not in enum
        names = [s.name for s in app.state.gateway.registry.specs()]
        assert not [n for n in names if "care" in n.lower()], names  # no Care tool for the AI


# ---- everyone: nothing of Care reaches the brief, a push, a nudge, Telegram or Vitals ------------
ALLOWED_IMPORTERS = {
    "api/app.py",  # mounts the routes and runs the join
    "api/care.py",
    "api/personal.py",  # Privacy's three rows only
    "api/r10_wiring.py",
    "api/tick_wiring.py",  # the morning sweep only
    "coach/care/",  # the package itself
}
CARE_MODULES = ("jarvis.coach.care", "jarvis.api.care", "jarvis.api.r10_wiring")


def _imports(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module:
            found |= {node.module, *(f"{node.module}.{a.name}" for a in node.names)}
        elif isinstance(node, ast.Import):
            found |= {a.name for a in node.names}
    return found


def test_only_cares_own_modules_import_care() -> None:
    importers = set()
    for path in SRC.rglob("*.py"):
        rel = path.relative_to(SRC).as_posix()
        if any(m == c or m.startswith(c + ".") for m in _imports(path) for c in CARE_MODULES):
            importers.add(rel)
    stray = {p for p in importers if not any(p.startswith(a) for a in ALLOWED_IMPORTERS)}
    assert stray == set(), stray  # never the brief, notify, telegram, helpers, vitals or tools
    assert "api/tick_wiring.py" in importers and "coach/care/readings.py" in importers


async def test_nothing_of_care_reaches_the_brief_a_nudge_or_vitals(settings: Settings) -> None:
    async with running(sealed(settings)) as (app, c):
        uid = primary_user_id(app.state.settings)
        pid = await _person(c)
        for who in (pid, "me"):
            assert (await _keep(c, "thermo", who, THERMO)).status_code == 201
        made = await app.state.brief.generate(uid, trigger="manual", force=True)
        assert made.status == "ready"  # a real brief, with its Vitals section
        seen = [json.dumps(made.model_dump(mode="json"))]
        for path in ("/v1/brief/today", "/v1/vitals", "/v1/helpers/today",
                     "/v1/helpers/nudges"):  # fmt: skip
            seen.append((await c.get(path)).text)
        for text in seen:
            assert NAME not in text and "38.4" not in text and "temp_c10" not in text
        assert NAME not in json.dumps([e.model_dump(mode="json") for e in (
            await app.state.gateway.audit.tail(200)).entries])  # fmt: skip


# ---- the evals (G80's lesson: every suite of the release in the mock run) ------------------------
def test_the_six_r10_evals_are_gated_in_the_mock_run() -> None:
    spec = importlib.util.spec_from_file_location(
        "run_all_mock_r10", ROOT / "evals" / "run_all_mock.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    gated: dict[str, Any] = {str(cmd[-1]): (name, g) for name, cmd, g in mod.SUITES}
    for part in R10_EVALS:
        path = str(ROOT / "evals" / "r10" / f"{part}.py")
        assert path in gated, part
        name, g = gated[path]
        assert g is True and name.endswith("(gated)"), part


# ---- phase 2 item 6: the skin row's export asks for the passkey, as its delete does --------------
async def test_the_skin_and_people_exports_need_the_passkey_like_their_deletes(
    settings: Settings,
) -> None:
    from jarvis.permissions.errors import ProofRequired

    async with running(sealed(settings)) as (app, c):
        uid, svc = primary_user_id(app.state.settings), app.state.privacy
        view = await _open_skin(c, "me")
        assert (await c.post("/v1/care/skin", json={"who": "me", "tally": SKIN},
                             headers=view)).status_code == 201  # fmt: skip
        r = await c.put("/v1/care/people/me", json={"references": {"parts": [SIG]}})
        assert r.status_code == 200  # "me"'s set-up alone, no person added
        for rid in ("care_skin", "care_people"):
            row = svc.registry.get(rid)
            assert row is not None and (await row.describe(uid)).delete == "passkey", rid
            with pytest.raises(ProofRequired):  # no passkey and no fresh sign-in: refused
                await svc.export(uid, rid)
            assert (await c.get(f"/v1/privacy/{rid}/export")).status_code == 403  # a token: never
        assert await svc.export(uid, "care_skin", fresh_left_s=120)  # with the fresh check: yes


# ---- phase 2: D's pane calls each builder's module in its own documented shape -------------------
def _js(name: str) -> str:
    return (SRC / "api" / "static" / name).read_text(encoding="utf-8")


def test_the_panes_calls_carry_each_modules_own_setup() -> None:
    checks, people, pane = (_js(f"console-coach-care{x}.js") for x in ("-checks", "-people", ""))
    # B's fall survey: its marks (targets), his answers and the dim answer through its own rule
    assert "K.of(res.view, 'targets')" in checks
    assert "Object.assign(setup(), { answers, dark })" in checks and "tasks: ['quality']" in checks
    assert "S.said.slice(0, S.n)" in checks  # "Not a hazard"s counted by B's rule, never the pane's
    # B's sleep set-up: shot, take, the pane's own pose as `person`, the 3 x 3 and 6 x 6 cells
    assert "{ day: 'day', second: 'day2', night: 'night' }" in checks
    assert "K.run('pose', x.orig, {})" in checks and "(n === 3 ? 'c' : 'n') + i" in checks
    # B's photo way: way, level, his clinician's range by its own keys
    assert "way: 'photo', taps: S.taps.slice(), level:" in checks
    assert "clinician: clin ? { bed_from: clin.from, bed_to: clin.to } : null" in checks
    # "me" has a set-up (the bed range, the kit): K.setup(), PUT /v1/care/people/me
    assert checks.count("p = K.setup()") == 2 and "setupOf" in pane
    assert "people(?:/(?:me|cp_[0-9a-f]{12}))?" in pane
    assert "{ id: 'me', name: 'You', clinician: d.me ? d.me.clinician : null }" in people
    # C's skin: its taps and cell keys on each of the 80 calls
    taps = "taps: { centre: { x: c.x, y: c.y }, edge: { x: e.x, y: e.y } }"
    assert f"{taps}, cell: {{ d: dir, k: i % 10 }}" in people
