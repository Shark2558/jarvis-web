# tests/test_r10_care.py -- R10 I0 seam S2 (docs/plans/r10-care.md v10.0.1 4.4, 4.5, D2, D4, D5,
# 6.2, 6.3): the care package's frozen parts. The models (each person with their own yes; a child
# through a parent or guardian; never a birth date, a picture or a point), the yes rules (Faces'
# codes; `no_consent`), the sealed store (three collections under `care`, never `coach`; nothing
# in clear; a day that won't open hides no other; removing a person deletes all of theirs; the
# sweep), Privacy's three rows (count, export of numbers, delete with the passkey) and the care
# scan's own words. Every name and number here is made up.
from __future__ import annotations

import json
from datetime import UTC, datetime, timedelta
from types import ModuleType
from typing import Any

import pytest
from pydantic import ValidationError

from jarvis.coach.care import consent as C
from jarvis.coach.care import models as M
from jarvis.coach.care import words as W
from jarvis.coach.care.privacy import ROW_IDS, care_privacy
from jarvis.coach.care.store import CareFull, CareOff, CareStore, CareUnavailable
from jarvis.faces.consent import ConsentRejected
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

UID = "u_r10_owner"
KEY = bytes(range(51, 83))  # a made-up token key: never a real one
NOON = datetime(2026, 12, 3, 6, 30, tzinfo=UTC)  # 3 Dec 2026, 12:00 IST
T0 = int(NOON.timestamp())
PID, KID = "cp_0123456789ab", "cp_ba9876543210"


class Clock:
    def __init__(self) -> None:
        self.at = NOON

    def __call__(self) -> datetime:
        return self.at


def _person(pid: str = PID, name: str = "Amma", age: str = "adult", **kw: Any) -> M.CarePerson:
    child = age != "adult"
    raw = {"id": pid, "name": name, "relation": "family", "age_group": age, "child": child,
           "given_by": "parent_guardian" if child else "self", "consent_version": "cc1",
           "consent_at": NOON.isoformat()}  # fmt: skip
    return M.CarePerson.model_validate({**raw, **kw})


def _thermo(c10: int = 378) -> dict[str, Any]:
    return {"started_at": T0, "ended_at": T0 + 60, "temp_c10": c10, "unit": "C", "read": "camera",
            "corrected": False, "score": 92}  # fmt: skip


def _skin() -> dict[str, Any]:
    return {"started_at": T0, "ended_at": T0 + 60, "reach_d10": [12, 13, 10, 11, 15, 10, 10, 12],
            "change_d10": 58, "white": True, "reviewer": "nurse", "matches": True}  # fmt: skip


def _store(ring: Keyring | None = Keyring(KEY), docs: MemoryDocs | None = None,  # noqa: B008
           clock: Clock | None = None) -> CareStore:  # fmt: skip
    return CareStore(docs or MemoryDocs(), ring, now=clock or Clock())


async def _with_people(store: CareStore, *people: M.CarePerson) -> None:
    await store.change_people(UID, lambda cur: (cur.model_copy(update={"people": people}), None))


# ---- the models ----------------------------------------------------------------------------------
def test_a_person_has_their_own_yes_and_an_age_group_never_a_birth_date() -> None:
    p = _person(name="  Amma \n Devi ")
    assert p.name == "Amma Devi" and p.given_by == "self" and not p.child
    baby = _person(KID, "Chinnu", "baby_under_3m")
    assert baby.child and baby.given_by == "parent_guardian"
    assert "birth" not in json.dumps(M.CarePerson.model_json_schema())
    for bad in (
        {"child": True},  # an adult marked a child
        {"given_by": "parent_guardian"},  # an adult's yes given by a guardian
        {"name": "x" * 41},
        {"name": "Amma\x07"},
        {"id": "fp_0123456789ab"},
        {"face": "cp_0123456789ab"},
        {"photo": "data:image/jpeg;base64,AAAA"},
    ):
        with pytest.raises(ValidationError):
            M.CarePerson.model_validate({**_person().model_dump(), **bad})
    with pytest.raises(ValidationError):
        M.CarePerson.model_validate({**baby.model_dump(), "given_by": "self"})


def test_care_people_hold_eight_with_his_settings() -> None:
    eight = tuple(_person(f"cp_{i:012x}", f"P{i}") for i in range(8))
    doc = M.CarePeople(people=eight)
    assert doc.settings.keep_days.readings == 90 and doc.settings.keep_days.skin == 30
    assert doc.settings.unit == "C" and doc.person(eight[3].id) == eight[3]
    with pytest.raises(ValidationError):
        M.CarePeople(people=(*eight, _person("cp_" + "f" * 12)))
    with pytest.raises(ValidationError):
        M.CarePeople(people=(eight[0], eight[0]))
    for days in (6, 366):
        with pytest.raises(ValidationError):
            M.Keep(readings=days)
    assert M.DEFAULT_WHO == M.ME == "me"  # Q3's default: Care is for him until he adds someone


def test_the_clinicians_range_and_the_references_are_numbers_only() -> None:
    assert M.Clinician(bed_from=30, bed_to=45).bed_to == 45
    for bad in ({"bed_from": 45, "bed_to": 30}, {"bed_from": 0, "bed_to": 91}):
        with pytest.raises(ValidationError):
            M.Clinician.model_validate(bad)
    lab = (52.0, 10.5, -3.0)
    refs = M.References(parts=(M.PartSignature(part="cup", shares=(0.5, 0.5), lab=lab),),
                        mask=(M.MaskLook(look="on", bands=(lab,) * 4),))  # fmt: skip
    assert _person(references=refs, clinician=M.Clinician(bed_from=30, bed_to=45)).references
    with pytest.raises(ValidationError):
        M.References(parts=(refs.parts[0], refs.parts[0]))
    with pytest.raises(ValidationError):
        M.MaskLook(look="on", bands=(lab,) * 3)
    with pytest.raises(ValidationError):
        M.PartSignature(part="medicine", shares=(), lab=lab)  # type: ignore[arg-type]


def test_a_reading_is_kept_only_confirmed_and_only_as_its_checks_tally() -> None:
    r = M.reading_of("thermo", PID, _thermo(), NOON.isoformat(), confirmed=True)
    assert r.id.startswith("cr_") and r.tally["temp_c10"] == 378 and r.who == PID
    for use, who, raw, confirmed in (
        ("thermo", PID, _thermo(), False),  # nothing before Confirm
        ("thermo", PID, _thermo(), "true"),
        ("thermo", "fp_0123456789ab", _thermo(), True),  # a Faces id is never whose care it is
        ("thermo", PID, _thermo(500), True),  # not a body temperature
        ("skin", PID, _skin(), True),  # skin is kept apart
        (
            "tiffin",
            "me",
            {
                "started_at": T0,
                "ended_at": T0,
                "items": 1,
                "missing": 0,
                "unsure": 0,
                "confirmed": True,
            },
            True,
        ),  # fmt: skip
    ):
        with pytest.raises(M.Dropped):
            M.reading_of(use, who, raw, NOON.isoformat(), confirmed=confirmed)
    s = M.skin_of(PID, _skin(), NOON.isoformat())
    assert s.id.startswith("sk_") and s.tally["change_d10"] == 58
    assert M.skin_of("me", _skin(), NOON.isoformat()).who == "me"  # C's contract line: me too
    with pytest.raises(M.Dropped):
        M.skin_of("fp_0123456789ab", _skin(), NOON.isoformat())  # never someone in Faces
    with pytest.raises(M.Dropped):
        M.skin_of(PID, {**_skin(), "points": [[0.4, 0.5]]}, NOON.isoformat())


# ---- each person's yes ---------------------------------------------------------------------------
def test_the_yes_rules_are_faces_rules_with_cares_own_statements() -> None:
    C.check(child=False, given_by="self", version="cc1", confirm=True)
    C.check(child=True, given_by="parent_guardian", version="cc1", confirm=True)
    for kw, code in (
        ({"child": False, "given_by": "self", "version": "cc1", "confirm": False},
         "consent_missing"),
        ({"child": False, "given_by": "self", "version": "fc1", "confirm": True},
         "consent_missing"),  # a yes to Faces is not a yes to Care
        ({"child": True, "given_by": "self", "version": "cc1", "confirm": True},
         "child_needs_guardian"),
        ({"child": False, "given_by": "parent_guardian", "version": "cc1", "confirm": True},
         "consent_missing"),
    ):  # fmt: skip
        with pytest.raises(ConsentRejected) as got:
            C.check(**kw)  # type: ignore[arg-type]
        assert got.value.code == code
    adult, child = C.statement("cc1", False, "Amma"), C.statement("cc1", True, "Chinnu")
    assert adult.startswith("Amma agreed") and "never a picture" in adult
    assert "parent or legal guardian" in child and "never a picture" in child


def test_a_reading_needs_a_current_yes_on_record_and_me_needs_none() -> None:
    people = M.CarePeople(people=(_person(),))
    C.may_keep(people, "me")
    C.may_keep(people, PID)
    for who in (KID, "fp_0123456789ab", "guest"):
        with pytest.raises(C.NoConsent) as got:
            C.may_keep(people, who)
        assert got.value.code == "no_consent"
    old = _person(consent_at=(NOON - timedelta(days=366)).isoformat())
    assert C.renewal_due(old, NOON) and not C.renewal_due(_person(), NOON)


# ---- the sealed store ----------------------------------------------------------------------------
async def test_people_are_sealed_under_care_never_coach_and_never_in_clear() -> None:
    docs = MemoryDocs()
    store = _store(docs=docs)
    await _with_people(store, _person(name="Amma Devi"))
    dump = json.dumps(docs._data)
    assert "Amma" not in dump and "family" not in dump and "cc1" not in dump
    (path, doc), = docs._data.items()  # fmt: skip
    assert path == f"jarvis_care_people/{UID}" and doc["n"] == 1 and doc["rev"] == 1
    ring = Keyring(KEY)
    plain = ring.cipher("care").decrypt(doc["blob"], aad=f"care_people/{UID}/v1")
    assert b"Amma Devi" in plain
    with pytest.raises(Exception):  # noqa: B017 - never the coach key
        ring.cipher("coach").decrypt(doc["blob"], aad=f"care_people/{UID}/v1")
    got = await store.people(UID)
    assert got.rev == 1 and got.people[0].name == "Amma Devi"


async def test_the_setting_gives_his_readings_days_until_he_sets_his_own() -> None:
    store = CareStore(MemoryDocs(), Keyring(KEY), now=Clock(), keep_days=120)
    assert (await store.people(UID)).settings.keep_days.readings == 120
    await _with_people(store, _person())
    assert (await store.people(UID)).settings.keep_days.readings == 120  # kept with his record
    assert (
        CareStore(MemoryDocs(), None, now=Clock(), keep_days=3)._fresh.settings.keep_days.readings
        == 7
    )


async def test_without_a_key_care_keeps_nothing() -> None:
    store = _store(ring=None)
    with pytest.raises(CareOff):
        await store.people(UID)
    with pytest.raises(CareOff):
        await _with_people(store, _person())
    assert await store.counts(UID) == (0, 0, 0) and await store.sweep(UID) == 0


async def test_readings_by_day_newest_first_for_one_person_or_all() -> None:
    clock = Clock()
    store = _store(clock=clock)
    first = await store.keep(UID, M.reading_of("thermo", "me", _thermo(371), "a" * 10 + "1",
                                               confirmed=True))  # fmt: skip
    clock.at = NOON + timedelta(days=1)
    second = await store.keep(UID, M.reading_of("thermo", PID, _thermo(384), "a" * 10 + "2",
                                                confirmed=True))  # fmt: skip
    assert [r.id for r in await store.readings(UID, days=30)] == [second.id, first.id]
    assert [r.id for r in await store.readings(UID, days=30, who=PID)] == [second.id]
    assert [r.id for r in await store.readings(UID, days=1)] == [second.id]
    assert await store.delete_reading(UID, first.id) and not await store.delete_reading(UID, "x")
    assert [r.id for r in await store.readings(UID, days=30)] == [second.id]


async def test_a_day_that_wont_open_hides_no_other_and_is_never_overwritten() -> None:
    docs, clock = MemoryDocs(), Clock()
    store = _store(docs=docs, clock=clock)
    await store.keep(UID, M.reading_of("thermo", "me", _thermo(), NOON.isoformat(),
                                       confirmed=True))  # fmt: skip
    bad = f"jarvis_care_readings/{UID}_20261203"
    docs._data[bad]["blob"] = (
        Keyring(bytes(range(9, 41))).cipher("care").encrypt(b"{}", aad=f"care_readings/{UID}/v1")
    )
    clock.at = NOON + timedelta(days=1)
    kept = await store.keep(UID, M.reading_of("thermo", "me", _thermo(), clock.at.isoformat(),
                                              confirmed=True))  # fmt: skip
    assert [r.id for r in await store.readings(UID, days=30)] == [kept.id]
    clock.at = NOON
    with pytest.raises(CareUnavailable):
        await store.keep(UID, M.reading_of("thermo", "me", _thermo(), NOON.isoformat(),
                                           confirmed=True))  # fmt: skip


async def test_a_day_holds_two_hundred_readings() -> None:
    store = _store()
    for _ in range(200):
        await store.keep(UID, M.reading_of("thermo", "me", _thermo(), NOON.isoformat(),
                                           confirmed=True))  # fmt: skip
    with pytest.raises(CareFull):
        await store.keep(UID, M.reading_of("thermo", "me", _thermo(), NOON.isoformat(),
                                           confirmed=True))  # fmt: skip


async def test_skin_is_its_own_collection_bound_to_the_person() -> None:
    docs = MemoryDocs()
    store = _store(docs=docs)
    kept = await store.keep_skin(UID, M.skin_of(PID, _skin(), NOON.isoformat()))
    assert [r.id for r in await store.skin(UID, PID)] == [kept.id]
    assert await store.skin(UID, KID) == []
    ref, kid_ref = store.skin_ref(UID, PID), store.skin_ref(UID, KID)  # v10.0.1 (G121): keyed
    doc = docs._data[f"jarvis_care_skin/{UID}_{ref}"]
    ring = Keyring(KEY)
    assert ring.cipher("care").decrypt(doc["blob"], aad=f"care_skin/{UID}/{ref}/v2")
    with pytest.raises(Exception):  # noqa: B017 - the AAD binds the person
        ring.cipher("care").decrypt(doc["blob"], aad=f"care_skin/{UID}/{kid_ref}/v2")
    docs._data[f"jarvis_care_skin/{UID}_{kid_ref}"] = {**doc, "ref": kid_ref}  # moved
    with pytest.raises(CareUnavailable):
        await store.skin(UID, KID)
    assert await store.skin(UID, "me") == []  # mine is its own (C's contract line on S2)
    with pytest.raises(ValueError):
        await store.skin(UID, "fp_0123456789ab")


async def test_removing_a_person_deletes_everything_of_theirs_and_their_yes_last() -> None:
    store = _store()
    await _with_people(store, _person(), _person(KID, "Chinnu", "child"))
    for who in ("me", PID, KID):
        await store.keep(UID, M.reading_of("thermo", who, _thermo(), NOON.isoformat(),
                                           confirmed=True))  # fmt: skip
    await store.keep_skin(UID, M.skin_of(PID, _skin(), NOON.isoformat()))
    assert await store.counts(UID) == (2, 3, 1)
    assert await store.forget_person(UID, PID) == 3  # a reading, a skin result and the person
    assert await store.counts(UID) == (1, 2, 0)
    assert {r.who for r in await store.readings(UID, days=30)} == {"me", KID}
    assert await store.delete_people(UID) == 2  # Privacy's row: every person, "me" stays
    assert await store.counts(UID) == (0, 1, 0)


async def test_the_sweep_keeps_readings_and_skin_for_their_own_days() -> None:
    clock = Clock()
    store = _store(clock=clock)
    await store.keep(UID, M.reading_of("thermo", "me", _thermo(), NOON.isoformat(),
                                       confirmed=True))  # fmt: skip
    await store.keep_skin(UID, M.skin_of(PID, _skin(), NOON.isoformat()))
    clock.at = NOON + timedelta(days=31)
    assert await store.sweep(UID) == 1 and await store.counts(UID) == (0, 1, 0)  # skin: 30 days

    def short(cur: M.CarePeople) -> tuple[M.CarePeople, None]:
        keep = M.Keep(readings=7, skin=30)
        return cur.model_copy(update={"settings": M.CareSettings(keep_days=keep)}), None

    await store.change_people(UID, short)
    assert await store.sweep(UID) == 1 and await store.counts(UID) == (0, 0, 0)


# ---- Privacy's three rows ------------------------------------------------------------------------
async def test_privacys_three_rows_count_export_numbers_and_delete_with_the_passkey() -> None:
    store = _store()
    await _with_people(store, _person())
    await store.keep(UID, M.reading_of("thermo", PID, _thermo(), NOON.isoformat(),
                                       confirmed=True))  # fmt: skip
    await store.keep_skin(UID, M.skin_of(PID, _skin(), NOON.isoformat()))
    rows = care_privacy(store)
    assert tuple(r.id for r in rows) == ROW_IDS == ("care_people", "care_readings", "care_skin")
    for row, count in zip(rows, (1, 1, 1), strict=True):
        assert row.section == "Health and fitness" and row.spec.delete == "passkey"
        assert row.spec.encrypted_by_jarvis and "Never kept: a picture" in row.spec.note
        assert (await row.look(UID)).count == count
    exported = [await r.export_fn(UID) for r in rows if r.export_fn is not None]
    text = json.dumps(exported)
    assert "data:image" not in text and "points" not in text and '"temp_c10": 378' in text
    assert exported[2]["skin"][0]["tally"]["reach_d10"][0] == 12
    assert rows[2].delete_fn is not None and await rows[2].delete_fn(UID) == 1
    assert rows[0].delete_fn is not None and await rows[0].delete_fn(UID) == 2
    assert await store.counts(UID) == (0, 0, 0)


async def test_privacys_rows_say_off_without_a_key() -> None:
    for row in care_privacy(_store(ring=None)):
        seen = await row.look(UID)
        assert seen.count == 0 and not seen.deletable and "no token key" in seen.note


# ---- the care scan's own words -------------------------------------------------------------------
def test_every_fixed_care_line_passes_the_care_scan() -> None:
    lines = [line for group in W.CARE_WORDS.values() for line in group]
    assert len(lines) >= 25 and W.scan(lines) == []
    assert W.scan([C.statement("cc1", False, "Amma"), C.statement("cc1", True, "Chinnu")]) == []
    assert W.care_hits("Health and fitness") == []  # "heal" never matches "health"
    assert W.care_hits("This rash is healing.") == ["heal", "rash is"]


def test_a_quote_names_its_source_and_is_found_only_in_its_own_module() -> None:
    q = W.Quote("Do you have throw rugs on the floor?", W.SOURCES[2])
    assert W.care_hits(q.text) == ["you have"]  # the CDC's own words: let through only here
    with pytest.raises(ValueError):
        W.Quote("Do you have rugs?", "A blog")
    mod = ModuleType("falls_like")
    mod.CHECKLIST = ({"id": "rugs", "question": q},)  # type: ignore[attr-defined]
    mod.lower = (W.Quote("x", W.SOURCES[0]),)  # type: ignore[attr-defined]  # not a table
    assert W.quotes_in(mod) == (q,)
