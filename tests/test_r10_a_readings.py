# tests/test_r10_a_readings.py -- R10 builder A (docs/plans/r10-care.md v10.0.1 4.5, D4, 6.1;
# ADR-75): the `Readings` port. Nothing is kept before Confirm; nothing for a person without their
# yes on record (`no_consent`), "me" needs none; skin never here (its own door); a thermometer
# reading says one thing about how it was read; his list (one person or all, newest first), a
# delete and the morning sweep (readings past his keep days). Made-up people and readings only.
from __future__ import annotations

from datetime import timedelta
from typing import Any

import pytest
from r10_fakes import NOON, PID, UID, Clock, care_store, person, tally

from jarvis.coach.care import models as M
from jarvis.coach.care.consent import NoConsent
from jarvis.coach.care.ports import Readings, Refused
from jarvis.coach.care.readings import CONFIRM_WORDS as CONFIRM
from jarvis.coach.care.readings import ReadingsService
from jarvis.coach.care.store import CareStore
from jarvis.config import Settings


async def _with(store: CareStore, *people: M.CarePerson) -> None:
    def put(cur: M.CarePeople) -> tuple[M.CarePeople, None]:
        return cur.model_copy(update={"people": (*cur.people, *people)}), None

    await store.change_people(UID, put)


def _service() -> tuple[ReadingsService, CareStore, Clock]:
    clock = Clock()
    store = care_store(clock=clock)
    return ReadingsService(store, now=clock), store, clock


def _raw(use: str = "thermo", who: str = M.ME, **kw: Any) -> dict[str, Any]:
    return {"use": use, "who": who, "tally": tally(use), "confirmed": True, **kw}


def test_the_service_is_the_readings_port() -> None:
    svc, _, _ = _service()
    port: Readings = svc
    assert all(callable(getattr(port, n)) for n in ("list", "keep", "delete", "sweep"))


async def test_a_confirmed_reading_is_kept_with_when_and_whose() -> None:
    svc, store, _ = _service()
    kept = await svc.keep(UID, _raw())
    assert (kept.use, kept.who, kept.at) == ("thermo", M.ME, NOON.isoformat())
    assert kept.tally == tally("thermo")
    assert [r.id for r in await store.readings(UID, days=1)] == [kept.id]


@pytest.mark.parametrize("confirmed", [False, None, "true", 1])
async def test_nothing_is_kept_before_confirm(confirmed: Any) -> None:
    svc, store, _ = _service()
    with pytest.raises(Refused) as got:
        await svc.keep(UID, _raw(confirmed=confirmed))
    assert "confirm" in str(got.value)
    assert await store.readings(UID, days=30) == []


async def test_no_yes_no_reading_and_me_needs_none() -> None:
    svc, store, _ = _service()
    with pytest.raises(NoConsent) as got:
        await svc.keep(UID, _raw(who=PID))
    assert got.value.code == "no_consent" and await store.readings(UID, days=30) == []
    await _with(store, person())
    assert (await svc.keep(UID, _raw(who=PID))).who == PID
    assert (await svc.keep(UID, _raw("fall-survey"))).who == M.ME


@pytest.mark.parametrize(
    "raw",
    [
        _raw("skin"),  # skin has its own door
        {**_raw(), "use": "dish"},  # not a care check
        _raw(who="cp_xyz"),
        _raw(who="fp_0123456789ab"),
        _raw(tally={"temp_c10": 378}),
        _raw(tally=tally("thermo", temp_c10=450)),  # not a body temperature
        _raw(tally=tally("thermo", score=60)),  # the camera proposes only a sure line
        _raw(tally=tally("thermo", read="typed")),  # typed: corrected, no reader's score
        {**_raw(), "photo": "data:image/png;base64,AAAA"},  # never a picture
        {**_raw(), "tally": {**tally("thermo"), "box": [0, 0, 1, 1]}},  # never a box
    ],
)
async def test_a_reading_that_doesnt_fit_is_refused_and_nothing_kept(raw: dict[str, Any]) -> None:
    svc, store, _ = _service()
    with pytest.raises(ValueError) as got:
        await svc.keep(UID, raw)
    assert str(got.value) and "pydantic" not in str(got.value).lower()
    assert await store.readings(UID, days=30) == []


async def test_his_list_delete_and_sweep() -> None:
    svc, store, clock = _service()
    await _with(store, person())
    first = await svc.keep(UID, _raw(who=PID))
    clock.at = NOON + timedelta(days=1)
    mine = await svc.keep(UID, _raw())
    assert [r.id for r in await svc.list(UID, None, 30)] == [mine.id, first.id]
    assert [r.id for r in await svc.list(UID, PID, 30)] == [first.id]
    assert [r.id for r in await svc.list(UID, None, 1)] == [mine.id]
    assert await svc.delete(UID, mine.id) is True and await svc.delete(UID, mine.id) is False
    clock.at = NOON + timedelta(days=95)  # his readings are kept 90 days unless he changes it
    assert await svc.sweep(UID) == 1 and await svc.list(UID, None, 365) == []


# ---- A's three ports through I0's routes ------------------------------------------------------
def test_people_readings_and_the_nhs_lines_through_the_routes(settings: Settings) -> None:
    from fastapi import FastAPI
    from fastapi.testclient import TestClient
    from pydantic import SecretStr

    from jarvis.api.care import CareApp
    from jarvis.api.r10_wiring import install_r10_routes
    from jarvis.coach.care.people import CarePeopleService
    from jarvis.coach.care.thermo import NhsBands

    clock = Clock()
    store = care_store(clock=clock)
    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "dev", "api_token": SecretStr("t")})
    install_r10_routes(app)
    people, readings = CarePeopleService(store, now=clock), ReadingsService(store, now=clock)
    app.state.care = CareApp(store, people=people, readings=readings, bands=NhsBands())
    auth = {"Authorization": "Bearer t"}
    with TestClient(app) as c:
        care = c.get("/v1/care", headers=auth).json()
        assert [s["use"] for s in care["sources"]] == ["thermo"] * 4
        assert care["sources"][2]["line"].startswith("38 °C or above: a high temperature")
        refused = c.post("/v1/care/people", headers=auth, json={"name": "Amma",
                         "relation": "family", "age_group": "adult", "given_by": "self",
                         "consent_version": "cc1", "confirm": False})  # fmt: skip
        assert (refused.status_code, refused.json()["error"]) == (422, "consent_missing")
        added = c.post("/v1/care/people", headers=auth, json={"name": "Amma",
                       "relation": "family", "age_group": "adult", "given_by": "self",
                       "consent_version": "cc1", "confirm": True})  # fmt: skip
        pid = added.json()["person"]["id"]
        assert added.status_code == 201 and M.PERSON_ID.match(pid)
        early = c.post("/v1/care/readings", headers=auth, json=_raw(who=pid, confirmed=False))
        assert early.status_code == 422 and early.json()["detail"] == CONFIRM
        kept = c.post("/v1/care/readings", headers=auth, json=_raw(who=pid))
        assert kept.status_code == 201 and kept.json()["kept"]["tally"]["temp_c10"] == 378
        got = c.get(f"/v1/care/readings?who={pid}&days=7", headers=auth).json()["readings"]
        assert [r["who"] for r in got] == [pid]
        unit = c.put("/v1/care/settings", headers=auth, json={"unit": "F"})
        assert unit.json()["settings"]["unit"] == "F"
        ok = c.put(f"/v1/care/people/{pid}", headers=auth, json={"age_group": "child"})
        assert ok.status_code == 422 and ok.json()["error"] == "consent_missing"
