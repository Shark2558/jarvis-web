# tests/test_r10_a_people.py -- R10 builder A (docs/plans/r10-care.md v10.0.1 4.4, D2; ADR-75):
# whose care. `jarvis.coach.care.people.CarePeopleService` is the `People` port: each person he
# adds has their own yes (an adult ticks it for themselves; a child's or a baby's is a parent's or
# legal guardian's), Faces' codes when it is missing; a link to someone in Faces only fills in the
# name, never skips the yes; up to 8 people, each name once; the age group changes at a baby's
# reading without a new yes, but crossing between adult and child needs the other one's yes; the
# yearly question restarts the year; his clinician's bed range and the nebuliser's references are
# numbers; his settings merge; removing a person deletes everything of theirs. Made-up people only.
from __future__ import annotations

from datetime import timedelta
from typing import Any

import pytest
from r10_fakes import NOON, UID, Clock, care_store, tally

from jarvis.coach.care import consent
from jarvis.coach.care import models as M
from jarvis.coach.care.people import CarePeopleService, FacesNames
from jarvis.coach.care.ports import People, Refused
from jarvis.coach.care.store import CareStore
from jarvis.faces.consent import ConsentRejected
from jarvis.faces.models import Person, State
from jarvis.faces.store import FacesStore
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

FACE = "fp_00112233aabb"


def _adult(name: str = "Amma", **kw: Any) -> dict[str, Any]:
    return {"name": name, "relation": "family", "age_group": "adult", "given_by": "self",
            "consent_version": "cc1", "confirm": True, **kw}  # fmt: skip


def _baby(name: str = "Anu", age: str = "baby_3_6m", **kw: Any) -> dict[str, Any]:
    return {**_adult(name), "age_group": age, "given_by": "parent_guardian", **kw}


class _Faces:
    """A made-up Faces registry: one adult, one being deleted."""

    def __init__(self) -> None:
        self.asked: list[tuple[str, str]] = []

    async def name(self, uid: str, face: str) -> str | None:
        self.asked.append((uid, face))
        return {FACE: "Achan"}.get(face)


def _service(store: CareStore | None = None, clock: Clock | None = None,
             faces: Any = None) -> tuple[CarePeopleService, CareStore, Clock]:  # fmt: skip
    c = clock or Clock()
    s = store or care_store(clock=c)
    return CarePeopleService(s, now=c, faces=faces), s, c


def test_the_service_is_the_people_port() -> None:
    svc, _, _ = _service()
    port: People = svc  # mypy holds the Protocol; this holds the names
    assert all(callable(getattr(port, n)) for n in ("view", "add", "change", "remove", "settings"))


# ---- the yes ----------------------------------------------------------------------------------
async def test_an_adult_is_added_with_their_own_yes_recorded_now() -> None:
    svc, store, clock = _service()
    amma = await svc.add(UID, _adult())
    assert M.PERSON_ID.match(amma.id) and amma.name == "Amma" and amma.child is False
    yes = (amma.given_by, amma.consent_version, amma.consent_at)
    assert yes == ("self", "cc1", NOON.isoformat())
    assert (await store.people(UID)).people == (amma,) and (await svc.view(UID)).people == (amma,)


@pytest.mark.parametrize(
    ("raw", "code"),
    [
        ({"confirm": False}, "consent_missing"),  # the statement not ticked
        ({"confirm": "yes"}, "consent_missing"),  # only a real tick counts
        ({"consent_version": "fc1"}, "consent_missing"),  # Faces' yes is not Care's
        ({"given_by": "parent_guardian"}, "consent_missing"),  # a guardian can't agree for an adult
    ],
)
async def test_an_adult_without_their_own_yes_is_refused_and_nothing_is_kept(
    raw: dict[str, Any], code: str
) -> None:
    svc, store, _ = _service()
    with pytest.raises(ConsentRejected) as got:
        await svc.add(UID, _adult(**raw))
    assert got.value.code == code and (await store.people(UID)).people == ()


@pytest.mark.parametrize("age", ["child", "baby_3_6m", "baby_under_3m"])
async def test_a_child_or_a_baby_needs_a_parents_or_guardians_yes(age: str) -> None:
    svc, store, _ = _service()
    with pytest.raises(ConsentRejected) as got:
        await svc.add(UID, _baby(age=age, given_by="self"))
    assert got.value.code == "child_needs_guardian" and (await store.people(UID)).people == ()
    kid = await svc.add(UID, _baby(age=age))
    assert kid.child is True and kid.given_by == "parent_guardian" and kid.age_group == age


async def test_a_faces_link_fills_in_the_name_and_never_skips_the_yes() -> None:
    faces = _Faces()
    svc, store, _ = _service(faces=faces)
    linked = await svc.add(UID, {**_adult(), "name": "", "face": FACE})
    assert (linked.name, linked.face) == ("Achan", FACE) and faces.asked == [(UID, FACE)]
    with pytest.raises(ConsentRejected):  # linked, still no yes: refused
        await svc.add(UID, {**_adult("x"), "name": "", "face": FACE, "confirm": False})
    with pytest.raises(Refused):  # someone not (or no longer) in Faces
        await svc.add(UID, {**_adult("x"), "name": "", "face": "fp_ffffffffffff"})
    own = await svc.add(UID, {**_adult("Valiyachan"), "face": FACE})  # his own words win
    assert own.name == "Valiyachan" and own.face == FACE
    with pytest.raises(Refused):  # without Faces wired, a link can't fill anything in
        await _service()[0].add(UID, {**_adult(), "name": "", "face": FACE})
    assert len((await store.people(UID)).people) == 2


async def test_faces_names_reads_only_people_faces_still_holds() -> None:
    ring, docs = Keyring(bytes(range(9, 41))), MemoryDocs()
    faces = FacesStore(docs, ring)
    keep = Person(FACE, "Achan", "family", False, False, "fc1", "self", NOON.isoformat(),
                  "consented", NOON.isoformat())  # fmt: skip
    gone = Person("fp_aaaaaaaaaaaa", "Gone", "friend", False, False, "fc1", "self",
                  NOON.isoformat(), "deleting", NOON.isoformat())  # fmt: skip
    await faces.change(UID, lambda s: State(s.rev, (keep, gone)))
    names = FacesNames(faces)
    assert await names.name(UID, FACE) == "Achan"
    assert await names.name(UID, "fp_aaaaaaaaaaaa") is None  # being deleted
    assert await names.name(UID, "fp_bbbbbbbbbbbb") is None


@pytest.mark.parametrize(
    "raw",
    [
        {"name": ""},
        {"name": "x" * 41},
        {"name": "Am\u0007ma"},
        {"name": 7},
        {"relation": "neighbour"},
        {"age_group": "toddler"},
        {"age_group": "adult", "born": "2020-01-01"},  # never a birth date
        {"face": "Achan"},
    ],
)
async def test_a_person_that_doesnt_fit_is_refused_in_plain_words(raw: dict[str, Any]) -> None:
    svc, store, _ = _service(faces=_Faces())
    with pytest.raises(ValueError) as got:
        await svc.add(UID, _adult(**raw))
    assert str(got.value) and "pydantic" not in str(got.value).lower()
    assert (await store.people(UID)).people == ()


async def test_up_to_eight_people_each_name_once() -> None:
    svc, store, _ = _service()
    for i in range(M.MAX_PEOPLE):
        await svc.add(UID, _adult(f"Person {i}"))
    with pytest.raises(Refused) as full:
        await svc.add(UID, _adult("Ninth"))
    assert "8" in str(full.value)
    svc2, _, _ = _service()
    await svc2.add(UID, _adult("Amma"))
    with pytest.raises(Refused):
        await svc2.add(UID, _adult(" amma "))  # the same name, his spacing aside
    assert len((await store.people(UID)).people) == M.MAX_PEOPLE


# ---- changes ----------------------------------------------------------------------------------
async def test_a_babys_age_group_moves_on_without_a_new_yes() -> None:
    svc, _, clock = _service()
    anu = await svc.add(UID, _baby(age="baby_under_3m"))
    clock.at = NOON + timedelta(days=40)
    older = await svc.change(UID, anu.id, {"age_group": "baby_3_6m"})
    assert older.age_group == "baby_3_6m" and older.consent_at == anu.consent_at
    child = await svc.change(UID, anu.id, {"age_group": "child", "name": "Anu K"})
    assert (child.age_group, child.name, child.given_by) == ("child", "Anu K", "parent_guardian")


async def test_crossing_between_child_and_adult_needs_the_others_yes() -> None:
    svc, _, clock = _service()
    kid = await svc.add(UID, _baby("Chinnu", age="child"))
    with pytest.raises(ConsentRejected):  # 18 now: their own yes, not the guardian's
        await svc.change(UID, kid.id, {"age_group": "adult"})
    with pytest.raises(ConsentRejected):
        await svc.change(UID, kid.id, {"age_group": "adult", "given_by": "parent_guardian",
                                       "consent_version": "cc1", "confirm": True})  # fmt: skip
    clock.at = NOON + timedelta(days=3)
    grown = await svc.change(UID, kid.id, {"age_group": "adult", "given_by": "self",
                                           "consent_version": "cc1", "confirm": True})  # fmt: skip
    assert (grown.child, grown.given_by, grown.consent_at) == (False, "self", clock.at.isoformat())


async def test_the_yearly_question_restarts_the_year() -> None:
    svc, _, clock = _service()
    amma = await svc.add(UID, _adult())
    clock.at = NOON + timedelta(days=400)
    assert consent.renewal_due(amma, clock.at)
    renewed = await svc.change(UID, amma.id, {"renew": True})
    assert renewed.consent_at == clock.at.isoformat() and not consent.renewal_due(renewed, clock.at)
    with pytest.raises(ValueError):
        await svc.change(UID, amma.id, {"renew": "yes"})


async def test_his_clinicians_range_and_the_references_are_numbers() -> None:
    svc, _, _ = _service()
    amma = await svc.add(UID, _adult())
    got = await svc.change(UID, amma.id, {"clinician": {"bed_from": 30, "bed_to": 45}})
    assert got.clinician == M.Clinician(bed_from=30, bed_to=45)
    looks = [[60, 5, 9], [55, 6, 8], [50, 7, 9], [58, 6, 9]]
    refs = {"parts": [{"part": "cup", "shares": [0.5, 0.5], "lab": [60.0, 2.0, 3.0]}],
            "mask": [{"look": "on", "bands": looks}]}  # fmt: skip
    got = await svc.change(UID, amma.id, {"references": refs})
    assert got.references.parts[0].part == "cup" and got.clinician is not None
    cleared = await svc.change(UID, amma.id, {"clinician": None})
    assert cleared.clinician is None and cleared.references == got.references
    odd_part = {"parts": [{"part": "jug", "shares": [], "lab": [1, 1, 1]}]}
    for bad in ({"clinician": {"bed_from": 45, "bed_to": 30}}, {"clinician": "30 to 45"},
                {"references": odd_part}, {"id": "cp_ffffffffffff"},
                {"consent_at": "2020-01-01T00:00:00+00:00"}):  # fmt: skip
        with pytest.raises(ValueError):
            await svc.change(UID, amma.id, bad)
    with pytest.raises(Refused):
        await svc.change(UID, "cp_ffffffffffff", {"name": "Nobody"})


# ---- settings and removing --------------------------------------------------------------------
async def test_his_settings_merge_and_stay_in_their_ranges() -> None:
    svc, store, _ = _service()
    got = await svc.settings(UID, {"unit": "F"})
    assert got.unit == "F" and got.keep_days == M.Keep()
    got = await svc.settings(UID, {"keep_days": {"skin": 14}})
    assert (got.unit, got.keep_days.readings, got.keep_days.skin) == ("F", 90, 14)
    assert (await store.people(UID)).settings == got
    for bad in ({"unit": "K"}, {"keep_days": {"readings": 3}}, {"keep_days": {"skin": 400}},
                {"keep_days": 30}, {"colour": "red"}):  # fmt: skip
        with pytest.raises(ValueError):
            await svc.settings(UID, bad)
    assert (await store.people(UID)).settings == got


async def test_removing_a_person_deletes_everything_of_theirs() -> None:
    svc, store, _ = _service()
    amma = await svc.add(UID, _adult())
    achan = await svc.add(UID, _adult("Achan"))
    for who in (amma.id, achan.id, M.ME):
        await store.keep(UID, M.reading_of("thermo", who, tally("thermo"), NOON.isoformat(),
                                           confirmed=True))  # fmt: skip
    await store.keep_skin(UID, M.skin_of(amma.id, tally("skin"), NOON.isoformat()))
    gone = await svc.remove(UID, amma.id)
    assert gone == 3  # one reading, one skin result, then the person (their yes)
    assert [p.id for p in (await store.people(UID)).people] == [achan.id]
    left = await store.readings(UID, days=30)
    assert sorted(r.who for r in left) == sorted([achan.id, M.ME])
    assert await store.skin(UID, amma.id) == []
    assert await svc.remove(UID, amma.id) == 0  # nobody left to remove
