# src/jarvis/coach/care/people.py
"""R10 builder A (docs/plans/r10-care.md v10.0.1 4.4, D2; ADR-75): whose care, the `People` port.

- **Add** a person with **their own yes**: the statement (`consent`, `cc1`) ticked by an adult for
  themselves, or by a parent or legal guardian for a child or a baby (Faces' rule and codes:
  `consent_missing`, `child_needs_guardian`). Nothing is written without it. A link to someone in
  Faces (`face`, an `fp_` id) only fills in the name when he typed none; it never skips the yes.
  Up to 8 people, each name once (his spacing and capitals aside).
- **Change** the name, relation, age group, his clinician's bed range (or none), the nebuliser's
  references (numbers only) and the Faces link. A baby's age group moves on (it is asked again at
  each reading) without a new yes; crossing between adult and child needs the other one's yes in
  the same change (`given_by`, `consent_version`, `confirm`), recorded now. `renew` is Faces'
  yearly question: his tap after asking the person restarts the year.
- **"Me"** (R10 I1, closing builder C's gap): his own nebuliser references and clinician's bed
  range (`change_me`), kept as a person's are; never a name or a yes.
- **Remove** a person (the route checked his passkey): their readings, their skin results, then
  the person and their yes last (`CareStore.forget_person`).
- **Settings**: the keep days per kind and the thermometer's unit, merged into what he has.

Every refusal is plain words (`Refused`) or the yes's own code; never library text. A name is his
words, data only: shown with textContent, never followed. Logs carry counts and classes only.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime
from typing import Any, Protocol, get_args

from pydantic import ValidationError

from jarvis.coach.care import consent
from jarvis.coach.care.models import (
    CONSENT_VERSION,
    FACE_ID,
    MAX_PEOPLE,
    AgeGroup,
    CarePeople,
    CarePerson,
    CareSettings,
    Clinician,
    MeCare,
    References,
    Relation,
    is_person,
    new_person_id,
)
from jarvis.coach.care.ports import Refused
from jarvis.coach.care.store import CareStore
from jarvis.faces.store import FacesStore

NAME_WORDS = "Type their name in plain words, up to 40 letters."
PICK_WORDS = "Pick their relation and age group from the lists."
FULL_WORDS = "Care keeps up to 8 people. Remove someone first."
SAME_WORDS = "Someone in Care already has that name."
NO_FACE_WORDS = "That person isn't in Faces, so the name can't be filled in from there."
NOBODY_WORDS = "That person isn't in Care."
NUMBERS_WORDS = "Those numbers don't fit: check them and try again."
BAD_WORDS = "That isn't something Care keeps."

_ADD_KEYS = frozenset({"name", "relation", "age_group", "face", "given_by", "consent_version",
                       "confirm"})  # fmt: skip
_CHANGE_KEYS = frozenset({"name", "relation", "age_group", "face", "clinician", "references",
                          "renew", "given_by", "consent_version", "confirm"})  # fmt: skip
_SETTINGS_KEYS = frozenset({"keep_days", "unit"})
_ME_KEYS = frozenset({"references", "clinician"})  # R10 I1: "me" has a set-up, never a yes
AGE_GROUPS: tuple[str, ...] = get_args(AgeGroup)
RELATIONS: tuple[str, ...] = get_args(Relation)


class FaceNames(Protocol):
    """Faces' names (R3), only to fill in a name he didn't type."""

    async def name(self, uid: str, face: str) -> str | None: ...


class FacesNames:
    """The Faces registry as `FaceNames`: a person it still holds (never one being deleted)."""

    def __init__(self, store: FacesStore) -> None:
        self._store = store

    async def name(self, uid: str, face: str) -> str | None:
        found = (await self._store.load(uid)).find(face)
        return found.name if found is not None and found.state != "deleting" else None


def _only(raw: Mapping[str, Any], keys: frozenset[str]) -> None:
    if not isinstance(raw, Mapping) or not set(raw) <= keys:
        raise ValueError(BAD_WORDS)


def _same(a: str, b: str) -> bool:
    return " ".join(a.split()).casefold() == " ".join(b.split()).casefold()


def _fits(make: Callable[[], Any], words: str) -> Any:
    """A model built from his input, or `Refused` in plain words (never pydantic's text)."""
    try:
        return make()
    except (ValidationError, TypeError, ValueError):
        raise Refused(words) from None


def _person(base: Mapping[str, Any], words: str = PICK_WORDS) -> CarePerson:
    person: CarePerson = _fits(lambda: CarePerson.model_validate(dict(base)), words)
    return person


def _name_ok(name: object) -> str:
    if not isinstance(name, str):
        raise Refused(NAME_WORDS)
    probe = {"id": "cp_000000000000", "name": name, "relation": "other", "age_group": "adult",
             "child": False, "given_by": "self", "consent_version": CONSENT_VERSION,
             "consent_at": "2026-01-01T00:00:00+00:00"}  # fmt: skip
    return _person(probe, NAME_WORDS).name


def _child(age: object) -> bool:
    """An age group from the list (a child is any but adult), else `Refused`."""
    if age not in AGE_GROUPS:
        raise Refused(PICK_WORDS)
    return age != "adult"


def _set_up(raw: Mapping[str, Any]) -> dict[str, Any]:
    """His clinician's bed range (or none) and the nebuliser's references: numbers only."""
    out: dict[str, Any] = {}
    if "clinician" in raw:
        c = raw["clinician"]
        out["clinician"] = (
            None if c is None else _fits(lambda: Clinician.model_validate(c), NUMBERS_WORDS)
        )
    if "references" in raw:
        out["references"] = _fits(lambda: References.model_validate(raw["references"]),
                                   NUMBERS_WORDS)  # fmt: skip
    return out


def _unique(people: tuple[CarePerson, ...], name: str, but: str = "") -> None:
    if any(p.id != but and _same(p.name, name) for p in people):
        raise Refused(SAME_WORDS)


class CarePeopleService:
    """`jarvis.coach.care.ports.People` over the sealed store (I1 wires it into `CareApp`)."""

    def __init__(
        self,
        store: CareStore,
        *,
        now: Callable[[], datetime],
        faces: FaceNames | None = None,
    ) -> None:
        self._store, self._now, self._faces = store, now, faces

    def _stamp(self) -> str:
        return self._now().isoformat()

    async def _face_name(self, uid: str, face: object) -> str:
        if not isinstance(face, str) or not FACE_ID.match(face):
            raise Refused(NO_FACE_WORDS)
        found = await self._faces.name(uid, face) if self._faces is not None else None
        if not found:
            raise Refused(NO_FACE_WORDS)
        return found

    async def view(self, uid: str) -> CarePeople:
        return await self._store.people(uid)

    async def add(self, uid: str, raw: Mapping[str, Any]) -> CarePerson:
        _only(raw, _ADD_KEYS)
        face = raw.get("face")
        typed = raw.get("name", "")
        name = typed if (isinstance(typed, str) and typed.strip()) or face is None else ""
        if face is not None:
            from_faces = await self._face_name(uid, face)
            name = name or from_faces
        name = _name_ok(name)
        age = raw.get("age_group")
        child = _child(age)
        if raw.get("relation") not in RELATIONS:
            raise Refused(PICK_WORDS)
        consent.check(child=child, given_by=str(raw.get("given_by", "")),
                      version=str(raw.get("consent_version", "")),
                      confirm=raw.get("confirm"))  # fmt: skip
        new = _person({"id": new_person_id(), "name": name, "relation": raw.get("relation"),
                       "age_group": age, "child": child, "given_by": raw.get("given_by"),
                       "consent_version": raw.get("consent_version"),
                       "consent_at": self._stamp(), "face": face})  # fmt: skip

        def put(cur: CarePeople) -> tuple[CarePeople, CarePerson]:
            if len(cur.people) >= MAX_PEOPLE:
                raise Refused(FULL_WORDS)
            _unique(cur.people, new.name)
            return cur.model_copy(update={"people": (*cur.people, new)}), new

        return await self._store.change_people(uid, put)

    async def _changes(self, uid: str, old: CarePerson, raw: Mapping[str, Any]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        if "name" in raw:
            out["name"] = _name_ok(raw["name"])
        if "relation" in raw:
            out["relation"] = raw["relation"]
        if "face" in raw:  # a link only: the name stays his
            if raw["face"] is not None:
                await self._face_name(uid, raw["face"])
            out["face"] = raw["face"]
        out.update(_set_up(raw))
        if "renew" in raw:
            if raw["renew"] is not True:
                raise Refused(BAD_WORDS)
            out["consent_at"] = self._stamp()
        if "age_group" in raw:
            out.update(self._age(old, raw))
        return out

    def _age(self, old: CarePerson, raw: Mapping[str, Any]) -> dict[str, Any]:
        """A new age group; crossing between adult and child needs the other one's yes now."""
        age = raw["age_group"]
        child = _child(age)
        if child == old.child:
            return {"age_group": age}
        consent.check(child=child, given_by=str(raw.get("given_by", "")),
                      version=str(raw.get("consent_version", "")),
                      confirm=raw.get("confirm"))  # fmt: skip
        return {"age_group": age, "child": child, "given_by": raw.get("given_by"),
                "consent_version": raw.get("consent_version"),
                "consent_at": self._stamp()}  # fmt: skip

    async def change(self, uid: str, pid: str, raw: Mapping[str, Any]) -> CarePerson:
        _only(raw, _CHANGE_KEYS)
        current = (await self._store.people(uid)).person(pid) if is_person(pid) else None
        if current is None:
            raise Refused(NOBODY_WORDS)
        changes = await self._changes(uid, current, raw)

        def put(cur: CarePeople) -> tuple[CarePeople, CarePerson]:
            old = cur.person(pid)
            if old is None:
                raise Refused(NOBODY_WORDS)
            new = _person({**old.model_dump(), **changes})
            _unique(cur.people, new.name, but=pid)
            left = tuple(new if p.id == pid else p for p in cur.people)
            return cur.model_copy(update={"people": left}), new

        return await self._store.change_people(uid, put)

    async def change_me(self, uid: str, raw: Mapping[str, Any]) -> MeCare:
        """R10 I1: his own nebuliser set-up and clinician's bed range as "me" (no name, no yes)."""
        _only(raw, _ME_KEYS)
        changes = _set_up(raw)

        def put(cur: CarePeople) -> tuple[CarePeople, MeCare]:
            me = cur.me.model_copy(update=changes)
            return cur.model_copy(update={"me": me}), me

        return await self._store.change_people(uid, put)

    async def remove(self, uid: str, pid: str) -> int:
        if not is_person(pid):
            return 0
        return await self._store.forget_person(uid, pid)

    async def settings(self, uid: str, raw: Mapping[str, Any]) -> CareSettings:
        _only(raw, _SETTINGS_KEYS)

        def put(cur: CarePeople) -> tuple[CarePeople, CareSettings]:
            now = cur.settings.model_dump()
            keep = raw.get("keep_days", {})
            if not isinstance(keep, Mapping):
                raise Refused(NUMBERS_WORDS)
            merged = {**now, **{k: v for k, v in raw.items() if k != "keep_days"},
                      "keep_days": {**now["keep_days"], **keep}}  # fmt: skip
            got: CareSettings = _fits(lambda: CareSettings.model_validate(merged), NUMBERS_WORDS)
            return cur.model_copy(update={"settings": got}), got

        return await self._store.change_people(uid, put)


__all__ = ["CarePeopleService", "FaceNames", "FacesNames"]
