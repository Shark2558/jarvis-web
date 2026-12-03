# tests/r10_fakes.py -- R10 I0 seam S13 (docs/plans/r10-care.md v10.0.1 sections 4.4 to 4.6, 8): the
# R10 tests' shared fakes, so builders A, B and C each start on their own while the others' parts
# land. `run_node(module, call, *args)` imports one console ES module or a fixture in
# tests/fixtures/r10/ (seeds.mjs: the seeded generator, the tuning and held-out seeds KEPT APART,
# the six skin tones, a small RGBA drawing kit; core.mjs: the real port core's own checks) and
# returns what `call(...args)` gives, as JSON. A clock, a made-up key, the Care store on MemoryDocs,
# small builders for a person and each check's tally, and in-memory fakes of every Care port
# (`jarvis.coach.care.ports`) that keep only what the real ones would. Nothing here is a real
# person's data, a real picture or a real source's words.
from __future__ import annotations

import json
import shutil
import subprocess
from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from jarvis.api.care import CareApp
from jarvis.coach.care import consent
from jarvis.coach.care import models as M
from jarvis.coach.care.ports import NotBuilt, Refused
from jarvis.coach.care.store import CareStore
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
FIXTURES = ROOT / "tests" / "fixtures" / "r10"
KEY = bytes(range(71, 103))  # a made-up token key: never a real one
UID = "owner-r10"
NOON = datetime(2026, 12, 3, 6, 30, tzinfo=UTC)  # 3 Dec 2026, 12:00 IST
T0 = int(NOON.timestamp())
PID, KID = "cp_0123456789ab", "cp_ba9876543210"
VIEW = "fake-view-token"
_RUN = """
const [path, call, args] = JSON.parse(process.argv[1]);
const mod = await import(path);
const fixtures = {};
for (const name of %(names)s) fixtures[name] = await import(%(base)s + name + '.mjs');
const fn = call.split('.').reduce((o, k) => o[k], { mod, ...fixtures });
const out = await fn(...args);
process.stdout.write(JSON.stringify(out === undefined ? null : out));
"""


@dataclass
class Clock:
    at: datetime = NOON

    def __call__(self) -> datetime:
        return self.at


def run_node(module: str | Path, call: str, *args: Any) -> Any:
    """`call` is `mod.<export>` (the module) or `<fixture>.<fn>` (any .mjs in tests/fixtures/r10).
    Raises RuntimeError without Node."""
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("node is not installed")
    path = module if isinstance(module, Path) else STATIC / module
    names = sorted(p.stem for p in FIXTURES.glob("*.mjs"))
    script = _RUN % {"names": json.dumps(names), "base": json.dumps(FIXTURES.as_uri() + "/")}
    done = subprocess.run(
        [node, "--input-type=module", "-e", script,
         json.dumps([path.resolve().as_uri(), call, list(args)])],
        capture_output=True, text=True, timeout=120, check=True,
    )  # fmt: skip
    return json.loads(done.stdout)


def care_store(ring: Keyring | None = None, *, docs: MemoryDocs | None = None,
               clock: Clock | None = None, sealed: bool = True) -> CareStore:  # fmt: skip
    key = ring if ring is not None else (Keyring(KEY) if sealed else None)
    return CareStore(docs or MemoryDocs(), key, now=clock or Clock())


def person(pid: str = PID, name: str = "Amma", age: str = "adult", **kw: Any) -> M.CarePerson:
    """A made-up person with their own yes (a child's through a parent or guardian)."""
    child = age != "adult"
    raw = {"id": pid, "name": name, "relation": "family", "age_group": age, "child": child,
           "given_by": "parent_guardian" if child else "self", "consent_version": "cc1",
           "consent_at": NOON.isoformat()}  # fmt: skip
    return M.CarePerson.model_validate({**raw, **kw})


def _span(**fields: Any) -> dict[str, Any]:
    return {"started_at": T0, "ended_at": T0 + 60, **fields}


TALLIES: Mapping[str, dict[str, Any]] = {
    "thermo": _span(temp_c10=378, unit="C", read="camera", corrected=False, score=92),
    "fall-survey": _span(room="hall", seen={"furniture": 1, "floor": 1, "pet": 0, "dim": False},
                         said_not=0, ticks=["rugs"], photos=1),
    "sleep-setup": _span(usable=False, reasons=["bed_left"], retakes=1, night=True),
    "skin": _span(reach_d10=[12, 13, 10, 11, 15, 10, 10, 12], change_d10=58, white=True,
                  reviewer="nurse", matches=True),
    "bed-incline": _span(angle_d10=321, way="sensor", zeroed=True, inside="none"),
    "nebuliser": _span(parts_seen=3, parts_ticked=1, joins=3, mask="covers", mode="live"),
}  # fmt: skip


def tally(use: str, **change: Any) -> dict[str, Any]:
    """A made-up tally of one check that fits its model, with `change` applied."""
    return {**TALLIES[use], **change}


# ---- in-memory fakes of the Care ports (each keeps only what the real one would) --------------
@dataclass
class FakePeople:
    store: CareStore

    async def view(self, uid: str) -> M.CarePeople:
        return await self.store.people(uid)

    async def add(self, uid: str, raw: Mapping[str, Any]) -> M.CarePerson:
        age = str(raw.get("age_group", "adult"))
        consent.check(child=age != "adult", given_by=str(raw.get("given_by", "")),
                      version=str(raw.get("consent_version", "")),
                      confirm=raw.get("confirm"))  # fmt: skip
        new = person(M.new_person_id(), str(raw.get("name", "")), age,
                     relation=raw.get("relation", "family"))  # fmt: skip

        def put(cur: M.CarePeople) -> tuple[M.CarePeople, M.CarePerson]:
            if len(cur.people) >= M.MAX_PEOPLE:
                raise Refused("Care keeps up to 8 people.")
            return cur.model_copy(update={"people": (*cur.people, new)}), new

        return await self.store.change_people(uid, put)

    async def change(self, uid: str, pid: str, raw: Mapping[str, Any]) -> M.CarePerson:
        raise NotBuilt()

    async def change_me(self, uid: str, raw: Mapping[str, Any]) -> M.MeCare:
        raise NotBuilt()

    async def remove(self, uid: str, pid: str) -> int:
        return await self.store.forget_person(uid, pid)

    async def settings(self, uid: str, raw: Mapping[str, Any]) -> M.CareSettings:
        got = M.CareSettings.model_validate(raw)

        def put(cur: M.CarePeople) -> tuple[M.CarePeople, M.CareSettings]:
            return cur.model_copy(update={"settings": got}), got

        return await self.store.change_people(uid, put)


@dataclass
class FakeReadings:
    store: CareStore

    async def list(self, uid: str, who: str | None, days: int) -> list[M.Reading]:
        return await self.store.readings(uid, days=days, who=who)

    async def keep(self, uid: str, raw: Mapping[str, Any]) -> M.Reading:
        who = str(raw.get("who", ""))
        consent.may_keep(await self.store.people(uid), who)
        reading = M.reading_of(str(raw.get("use", "")), who, raw.get("tally"), NOON.isoformat(),
                               confirmed=raw.get("confirmed"))  # fmt: skip
        return await self.store.keep(uid, reading)

    async def delete(self, uid: str, rid: str) -> bool:
        return await self.store.delete_reading(uid, rid)

    async def sweep(self, uid: str) -> int:
        return await self.store.sweep(uid)


@dataclass
class FakeBands:
    """No source's words here: `lines` are what a test gives it (builder A copies the NHS's)."""

    given: tuple[str, ...] = ()

    def lines(self, temp_c10: int, age_group: str) -> tuple[str, ...]:
        return self.given if temp_c10 >= 380 else ()

    def sources(self) -> list[dict[str, str]]:
        return []


@dataclass
class FakeChecklist:
    """No CDC words here: builder B copies them, word for word, into `falls.CHECKLIST`."""

    def room(self, room: str) -> list[dict[str, str]]:
        return []

    def sources(self) -> list[dict[str, str]]:
        return []


@dataclass
class FakeSkin:
    """A view token per open (no expiry here: builder C's holds it for `VIEW_S`); every open is
    counted in `opened`, as C audits each one."""

    store: CareStore
    opened: list[tuple[str, str]] = field(default_factory=list)

    async def open(self, uid: str, who: str) -> str:
        self.opened.append((uid, who))
        return VIEW

    def _check(self, token: str) -> None:
        if token != VIEW:
            raise Refused("Open skin tracking with your passkey first.")

    async def list(self, uid: str, who: str, token: str) -> list[M.SkinResult]:
        self._check(token)
        return await self.store.skin(uid, who)

    async def keep(self, uid: str, who: str, token: str, raw: Mapping[str, Any]) -> M.SkinResult:
        self._check(token)
        return await self.store.keep_skin(uid, M.skin_of(who, raw.get("tally"), NOON.isoformat()))

    async def delete(self, uid: str, who: str, token: str, sid: str) -> bool:
        self._check(token)
        return await self.store.delete_skin(uid, who, sid)


@dataclass
class FakeMaskGate:
    passed: bool = False

    def live(self) -> bool:
        return self.passed


def care_app(store: CareStore | None = None, **ports: Any) -> CareApp:
    """A CareApp over `store` with every port faked unless given (None leaves a port unwired)."""
    s = store or care_store()
    made: dict[str, Any] = {
        "people": FakePeople(s), "readings": FakeReadings(s), "bands": FakeBands(),
        "checklist": FakeChecklist(), "skin": FakeSkin(s), "mask": FakeMaskGate(),
    }  # fmt: skip
    return CareApp(s, **{**made, **ports})


__all__ = [
    "FIXTURES",
    "KEY",
    "KID",
    "NOON",
    "PID",
    "STATIC",
    "UID",
    "VIEW",
    "Clock",
    "FakeBands",
    "FakeChecklist",
    "FakeMaskGate",
    "FakePeople",
    "FakeReadings",
    "FakeSkin",
    "care_app",
    "care_store",
    "person",
    "run_node",
    "tally",
]
