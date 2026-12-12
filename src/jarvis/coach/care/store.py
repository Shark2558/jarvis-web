# src/jarvis/coach/care/store.py
"""R10 I0 seam S2 (docs/plans/r10-care.md v10.0.1 4.4, 4.5, D4, ADR-75, ADR-77; frozen: a change
needs a contract line in docs/plans/r10-integration/I0-SEAMS.md): Care's three sealed collections,
each under the keyring's own `care` purpose (never `coach`).

    {prefix}care_people/{uid}             uid, v, kid, n, rev, updated_at, blob = AES-GCM(JSON
                                          CarePeople), AAD "care_people/{uid}/v1"
    {prefix}care_readings/{uid}_{yyyymmdd} uid, day, v, kid, n, updated_at, blob = AES-GCM(JSON
                                          {day, items: [Reading]}), AAD "care_readings/{uid}/v1"
    {prefix}care_skin/{uid}_{ref}         uid, ref, v 2, kid, n, updated_at, blob = AES-GCM(JSON
                                          {who, items: [SkinResult]}), AAD
                                          "care_skin/{uid}/{ref}/v2"; `ref` = the first 32 hex of
                                          HMAC-SHA256 under the `care` MAC domain of
                                          "skin/{uid}/{who}" (`skin_ref`), and the sealed `who`
                                          must give the same ref. `who` is "me" or a `cp_` id (C's
                                          contract line on S2), never in clear (v10.0.1, G121)

A v1 skin record (R10 as first built: `care_skin/{uid}_{who}` with `who` in clear, AAD
"care_skin/{uid}/{who}/v1") is read as before and moved to its keyed place, in one transaction,
the first time it is touched (the door, a keep, a delete, the morning sweep or an export).

No keyring: `CareOff`, nothing written (never in clear). A document that won't open is
`CareUnavailable` and never overwritten; a day that won't open never hides the others. At most
`PER_DAY_MAX` 200 readings a day and `SKIN_MAX` results a person. The morning sweep deletes
readings past `keep_days.readings` and skin results past `keep_days.skin` (his Care settings; the
setting `care_keep_days` gives the readings' days until he sets his own).
Removing a person deletes their readings and skin first, then the person (their yes) last; once
his own record has opened, a readings day whose seal won't open at all goes whole (v10.0.1, G119:
it can't be read to tell whose readings it holds); one that opens but holds what this version
doesn't read stays. Logs carry class names and counts only: never a name, a number or a person id.
"""

from __future__ import annotations

import json
import re
from collections.abc import Awaitable, Callable
from datetime import date, datetime, timedelta
from typing import Any, TypeVar

from pydantic import ValidationError

from jarvis.coach.care.models import (
    KEEP_DAYS_RANGE,
    READING_ID,
    READINGS_KEEP_DAYS,
    CarePeople,
    CareSettings,
    Keep,
    MeCare,
    Reading,
    SkinResult,
    is_person,
    is_who,
)
from jarvis.integrations.vault import VaultError
from jarvis.keyring import KEY_ID, Keyring
from jarvis.logging import get_logger
from jarvis.notify.quiet import local
from jarvis.storage.docs import Delete, Doc, Docs, DocTx, Query
from jarvis.storage.sessions import safe_id

log = get_logger(__name__)

T = TypeVar("T")
PURPOSE = "care"
PEOPLE, READINGS, SKIN = "care_people", "care_readings", "care_skin"
COLLECTIONS: tuple[str, ...] = (PEOPLE, READINGS, SKIN)
VERSION = 1
SKIN_VERSION = 2  # v10.0.1 (G121): whose skin as a keyed reference, never in clear
SKIN_REF_HEX = 32
_SKIN_REF = re.compile(r"^[0-9a-f]{32}$")
PER_DAY_MAX = 200
SKIN_MAX = 400  # a year of two a day at most
BLOB_MAX = 900_000  # under Firestore's 1 MiB a document


class CareOff(RuntimeError):
    def __init__(self) -> None:
        super().__init__("Care keeps nothing, Sir: JARVIS has no token key.")


class CareUnavailable(RuntimeError):
    def __init__(self) -> None:
        super().__init__("Care couldn't be read just now, Sir.")


class CareFull(RuntimeError):
    def __init__(self) -> None:
        super().__init__("That's more than Care keeps in a day, Sir.")


def _uid(uid: str) -> str:
    if not isinstance(uid, str) or not safe_id(uid):
        raise ValueError("invalid user id")
    return uid


class CareStore:
    def __init__(
        self,
        docs: Docs,
        keyring: Keyring | None,
        *,
        prefix: str = "jarvis_",
        now: Callable[[], datetime],
        tz: str = "Asia/Kolkata",
        keep_days: int = READINGS_KEEP_DAYS,
    ) -> None:
        self._docs, self._ring, self._prefix, self._now, self._tz = docs, keyring, prefix, now, tz
        days = min(KEEP_DAYS_RANGE[1], max(KEEP_DAYS_RANGE[0], int(keep_days)))
        # the setting `care_keep_days`: his readings' days until he sets his own in Care, Settings
        self._fresh = CarePeople(settings=CareSettings(keep_days=Keep(readings=days)))

    @property
    def sealed(self) -> bool:
        return self._ring is not None

    def _ring_or_off(self) -> Keyring:
        if self._ring is None:
            raise CareOff()
        return self._ring

    def _col(self, name: str) -> str:
        return f"{self._prefix}{name}"

    def _today(self) -> date:
        return local(self._now(), self._tz).date()

    def _seal(self, aad: str, data: object) -> str:
        plain = json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode()
        blob = self._ring_or_off().cipher(PURPOSE).encrypt(plain, aad=aad)
        if len(blob) > BLOB_MAX:
            raise CareFull()
        return blob

    def _unseal(self, aad: str, doc: Doc) -> Any:
        try:
            return json.loads(
                self._ring_or_off().cipher(PURPOSE).decrypt(str(doc["blob"]), aad=aad)
            )
        except CareOff:
            raise
        except (KeyError, TypeError, ValueError, VaultError) as exc:
            log.error("a care record did not open", extra={"error": type(exc).__name__})
            raise CareUnavailable() from None

    async def _rows(self, name: str, uid: str) -> list[tuple[str, Doc]]:
        try:
            return await self._docs.query(Query(self._col(name), where=("uid", _uid(uid))))
        except ValueError:
            raise
        except Exception as exc:  # noqa: BLE001 - the store: plain words, the class in the log
            log.warning("care records unreadable", extra={"error": type(exc).__name__})
            raise CareUnavailable() from None

    # ---- people and their yes, his settings ------------------------------------------------------
    def _people_path(self, uid: str) -> str:
        return f"{self._col(PEOPLE)}/{_uid(uid)}"

    def _open_people(self, uid: str, doc: Doc | None) -> CarePeople:
        if not doc:
            return self._fresh
        try:
            return CarePeople.model_validate(self._unseal(f"{PEOPLE}/{uid}/v1", doc))
        except ValidationError:
            log.error("care people did not open", extra={"error": "ValidationError"})
            raise CareUnavailable() from None

    async def people(self, uid: str) -> CarePeople:
        self._ring_or_off()
        return self._open_people(uid, await self._docs.get(self._people_path(uid)))

    async def change_people(
        self, uid: str, fn: Callable[[CarePeople], tuple[CarePeople | None, T]]
    ) -> T:
        """One transaction: `fn(current)` gives (the new record or None = unchanged, a result);
        a change is saved whole as `rev + 1`. A `ValueError` from `fn` changes nothing."""
        self._ring_or_off()
        path = self._people_path(uid)

        async def work(tx: DocTx) -> T:
            current = self._open_people(uid, await tx.get(path))
            new, out = fn(current)
            if new is None or new == current:
                return out
            saved = CarePeople.model_validate({**new.model_dump(), "rev": current.rev + 1})
            blob = self._seal(f"{PEOPLE}/{uid}/v1", saved.model_dump(mode="json"))
            tx.set(path, {"uid": uid, "v": VERSION, "kid": KEY_ID, "n": len(saved.people),
                          "rev": saved.rev, "blob": blob,
                          "updated_at": self._now().isoformat()})  # fmt: skip
            return out

        return await self._docs.transaction(work)

    # ---- readings and checks ---------------------------------------------------------------------
    def _day_path(self, uid: str, day: str) -> str:
        return f"{self._col(READINGS)}/{_uid(uid)}_{day.replace('-', '')}"

    def _open_day(self, uid: str, doc: Doc) -> list[Reading]:
        data = self._unseal(f"{READINGS}/{uid}/v1", doc)
        if not isinstance(data, dict) or data.get("day") != doc.get("day"):
            log.error("a care day did not open", extra={"error": "moved"})
            raise CareUnavailable()
        try:
            return [Reading.model_validate(i) for i in data.get("items", [])]
        except (ValidationError, TypeError):
            log.error("a care day did not open", extra={"error": "ValidationError"})
            raise CareUnavailable() from None

    def _day_doc(self, uid: str, day: str, items: list[Reading]) -> Doc:
        blob = self._seal(
            f"{READINGS}/{uid}/v1",
            {"day": day, "items": [i.model_dump(mode="json") for i in items]},
        )
        return {"uid": uid, "day": day, "v": VERSION, "kid": KEY_ID, "n": len(items),
                "blob": blob, "updated_at": self._now().isoformat()}  # fmt: skip

    async def keep(self, uid: str, reading: Reading) -> Reading:
        """Keep one confirmed reading (the service checked the person's yes first)."""
        self._ring_or_off()
        day = self._today().isoformat()
        path = self._day_path(uid, day)

        async def work(tx: DocTx) -> Reading:
            old = await tx.get(path)
            items = self._open_day(uid, old) if old else []
            if len(items) >= PER_DAY_MAX:
                raise CareFull()
            tx.set(path, self._day_doc(uid, day, [*items, reading]))
            return reading

        return await self._docs.transaction(work)

    async def readings(self, uid: str, *, days: int, who: str | None = None) -> list[Reading]:
        """Newest first, from the last `days` days; a day that doesn't open is left out (and
        logged), never the others."""
        self._ring_or_off()
        first = (self._today() - timedelta(days=max(1, int(days)) - 1)).isoformat()
        found: list[Reading] = []
        unreadable = 0
        for _, doc in await self._rows(READINGS, uid):
            if str(doc.get("day", "")) < first:
                continue
            try:
                found.extend(r for r in self._open_day(uid, doc) if who in (None, r.who))
            except CareUnavailable:
                unreadable += 1
        if unreadable and not found:
            raise CareUnavailable()
        return sorted(found, key=lambda r: r.at, reverse=True)

    def _shut(self, uid: str, doc: Doc) -> bool:
        """v10.0.1 review (G119): True only when the day's seal won't open with the live key at
        all (no seal, or it fails authentication), so nobody can read it. A day that opens but
        holds what this version doesn't read (a later check after a roll-back) is readable data."""
        try:
            self._ring_or_off().cipher(PURPOSE).decrypt(
                str(doc["blob"]), aad=f"{READINGS}/{uid}/v1"
            )
        except (KeyError, TypeError, VaultError):
            return True
        return False

    async def drop_readings(
        self, uid: str, gone: Callable[[Reading], bool], *, whole: bool = False
    ) -> int:
        """The readings `gone` picks, day by day. A day that won't open stays as it is, unless
        `whole` (a person's removal, after his own record opened: v10.0.1, G119) and its seal
        won't open at all: it can't be read to tell whose readings it holds, and nobody can read
        it, so it goes whole, by its own document id (the clear `day` field is never trusted)."""
        dropped = 0
        for i, doc in await self._rows(READINGS, uid):
            try:
                if not any(gone(r) for r in self._open_day(uid, doc)):
                    continue
            except CareUnavailable:
                if not (whole and self._shut(uid, doc)):
                    continue  # that day stays as it is
            dropped += await self._docs.transaction(
                self._drop_day(uid, f"{self._col(READINGS)}/{i}", gone, whole=whole)
            )
        return dropped

    def _drop_day(
        self, uid: str, path: str, gone: Callable[[Reading], bool], *, whole: bool
    ) -> Callable[[DocTx], Awaitable[int]]:
        async def work(tx: DocTx) -> int:
            old = await tx.get(path)
            try:
                items = self._open_day(uid, old) if old else []
            except CareUnavailable:
                if not (whole and old and self._shut(uid, old)):
                    raise
                tx.delete(path)  # G119: unreadable to everyone, so nothing of theirs stays
                log.warning("an unreadable care day was deleted", extra={"error": "G119"})
                n = old.get("n")
                return n if isinstance(n, int) and not isinstance(n, bool) and n > 0 else 0
            left = [r for r in items if not gone(r)]
            if left and old:  # its `day` field opened as the sealed day's (`_open_day`)
                tx.set(path, self._day_doc(uid, str(old["day"]), left))
            else:
                tx.delete(path)
            return len(items) - len(left)

        return work

    async def delete_reading(self, uid: str, rid: str) -> bool:
        if not isinstance(rid, str) or not READING_ID.match(rid):
            return False
        return await self.drop_readings(uid, lambda r: r.id == rid) > 0

    # ---- skin (its own collection, one document a person, whose only as a keyed ref) ------------
    def skin_ref(self, uid: str, who: str) -> str:
        """Whose skin, as only the `care` key can tell it (v10.0.1, G121): the document's id, its
        `ref` and the skin door's audit carry this, never "me" or a person's id."""
        if not is_who(who):  # "me" too (R10 C's contract line on S2)
            raise ValueError("not me or a person in Care")
        return self._ring_or_off().mac(PURPOSE, f"skin/{_uid(uid)}/{who}")[:SKIN_REF_HEX]

    def _skin_path(self, uid: str, who: str) -> str:
        return f"{self._col(SKIN)}/{_uid(uid)}_{self.skin_ref(uid, who)}"

    def _old_skin_path(self, uid: str, who: str) -> str:
        """Where R10 as first built kept it (whose in the id): read and moved, never written."""
        return f"{self._col(SKIN)}/{_uid(uid)}_{who}"

    def _open_skin_at(self, uid: str, ref: str, doc: Doc) -> tuple[str, list[SkinResult]]:
        """(whose, the results) of a keyed record; the sealed `who` must give its own ref."""
        data = self._unseal(f"{SKIN}/{uid}/{ref}/v{SKIN_VERSION}", doc)
        try:
            who = data.get("who") if isinstance(data, dict) else None
            if not isinstance(who, str) or not is_who(who) or doc.get("ref") != ref:
                raise TypeError("moved")
            if self.skin_ref(uid, who) != ref:
                raise TypeError("moved")  # another person's record, moved here
            return who, [SkinResult.model_validate(i) for i in data.get("items", [])]
        except (ValidationError, TypeError):
            log.error("a skin record did not open", extra={"error": "ValidationError"})
            raise CareUnavailable() from None

    def _open_skin(self, uid: str, who: str, doc: Doc | None) -> list[SkinResult]:
        if not doc:
            return []
        found, items = self._open_skin_at(uid, self.skin_ref(uid, who), doc)
        if found != who:
            raise CareUnavailable()
        return items

    def _open_old_skin(self, uid: str, who: str, doc: Doc) -> list[SkinResult]:
        data = self._unseal(f"{SKIN}/{uid}/{who}/v1", doc)
        try:
            if not isinstance(data, dict) or data.get("who") != who:
                raise TypeError("moved")
            return [SkinResult.model_validate(i) for i in data.get("items", [])]
        except (ValidationError, TypeError):
            log.error("a skin record did not open", extra={"error": "ValidationError"})
            raise CareUnavailable() from None

    def _skin_doc(self, uid: str, who: str, items: list[SkinResult]) -> Doc:
        ref = self.skin_ref(uid, who)
        blob = self._seal(
            f"{SKIN}/{uid}/{ref}/v{SKIN_VERSION}",
            {"who": who, "items": [i.model_dump(mode="json") for i in items]},
        )
        return {"uid": uid, "ref": ref, "v": SKIN_VERSION, "kid": KEY_ID, "n": len(items),
                "blob": blob, "updated_at": self._now().isoformat()}  # fmt: skip

    async def _move_old_skin(self, uid: str, who: str) -> None:
        """A v1 record of `who` goes to its keyed place (merged with anything there), and the
        old one is deleted, in one transaction. One that won't open stays: never overwritten."""
        old_path, path = self._old_skin_path(uid, who), self._skin_path(uid, who)

        async def work(tx: DocTx) -> None:
            old = await tx.get(old_path)
            if not old:
                return
            moved = self._open_old_skin(uid, who, old)
            kept = self._open_skin(uid, who, await tx.get(path))
            seen = {r.id for r in kept}
            tx.set(path, self._skin_doc(uid, who, [*(r for r in moved if r.id not in seen), *kept]))
            tx.delete(old_path)

        await self._docs.transaction(work)

    async def _move_every_old_skin(self, uid: str, *, strict: bool) -> None:
        """Every v1 record moved; one that won't open stays (`strict`: an export says so)."""
        for _, doc in await self._rows(SKIN, uid):
            if "ref" not in doc and is_who(doc.get("who")):
                try:
                    await self._move_old_skin(uid, str(doc["who"]))
                except CareUnavailable:
                    if strict:
                        raise
                    continue  # it stays as it is; Privacy's delete still removes it

    async def keep_skin(self, uid: str, result: SkinResult) -> SkinResult:
        self._ring_or_off()
        await self._move_old_skin(uid, result.who)
        path = self._skin_path(uid, result.who)

        async def work(tx: DocTx) -> SkinResult:
            items = self._open_skin(uid, result.who, await tx.get(path))
            if len(items) >= SKIN_MAX:
                raise CareFull()
            tx.set(path, self._skin_doc(uid, result.who, [*items, result]))
            return result

        return await self._docs.transaction(work)

    async def skin(self, uid: str, who: str) -> list[SkinResult]:
        self._ring_or_off()
        await self._move_old_skin(uid, who)
        found = self._open_skin(uid, who, await self._docs.get(self._skin_path(uid, who)))
        return sorted(found, key=lambda r: r.at, reverse=True)

    async def delete_skin(self, uid: str, who: str, sid: str) -> bool:
        """R10 I1 (D's history): one skin result of one person; False when it isn't there."""
        self._ring_or_off()
        await self._move_old_skin(uid, who)
        path = self._skin_path(uid, who)

        async def work(tx: DocTx) -> bool:
            items = self._open_skin(uid, who, await tx.get(path))
            left = [r for r in items if r.id != sid]
            if len(left) == len(items):
                return False
            if left:
                tx.set(path, self._skin_doc(uid, who, left))
            else:
                tx.delete(path)
            return True

        return await self._docs.transaction(work)

    async def _skin_rows(self, uid: str) -> list[tuple[str, Doc]]:
        """Every skin record, keyed (`ref`) or not yet moved (`who`, v1)."""
        return [
            (i, d)
            for i, d in await self._rows(SKIN, uid)
            if _SKIN_REF.match(str(d.get("ref", ""))) or ("ref" not in d and is_who(d.get("who")))
        ]

    async def drop_skin(self, uid: str, who: str | None = None) -> int:
        """Every skin result of one person (or of everyone), moved or not; the number gone."""
        ref = None if who is None else self.skin_ref(uid, who)
        rows = [
            (i, d)
            for i, d in await self._skin_rows(uid)
            if who is None or d.get("ref") == ref or ("ref" not in d and d.get("who") == who)
        ]
        if rows:
            await self._docs.write([Delete(f"{self._col(SKIN)}/{i}") for i, _ in rows])
        return sum(int(d.get("n", 0)) for _, d in rows)

    # ---- removing a person, the sweep, Privacy's counts and exports ------------------------------
    async def forget_person(self, uid: str, who: str) -> int:
        """Everything of one person: readings, skin, then the person (their yes) last. v10.0.1
        (G119): his own record is opened first, so the key is known to be right; then a day whose
        seal won't open at all goes whole (with no record of his to open, such a day stays as
        before; a day that opens but holds what this version doesn't read always stays)."""
        if not is_person(who):
            raise ValueError("not a person in Care")
        doc = await self._docs.get(self._people_path(uid))
        if doc:
            self._open_people(uid, doc)  # CareUnavailable: the key itself is wrong, nothing goes
        gone = await self.drop_readings(uid, lambda r: r.who == who, whole=bool(doc))
        gone += await self.drop_skin(uid, who)

        def drop(cur: CarePeople) -> tuple[CarePeople | None, int]:
            left = tuple(p for p in cur.people if p.id != who)
            return (cur.model_copy(update={"people": left}), 1) if left != cur.people else (None, 0)

        return gone + await self.change_people(uid, drop)

    async def sweep(self, uid: str) -> int:
        """Readings past `keep_days.readings`, skin results past `keep_days.skin`."""
        if not self.sealed:
            return 0
        keep = (await self.people(uid)).settings.keep_days
        first = (self._today() - timedelta(days=keep.readings - 1)).isoformat()
        old = [i for i, d in await self._rows(READINGS, uid) if str(d.get("day", "")) < first]
        if old:
            await self._docs.write([Delete(f"{self._col(READINGS)}/{i}") for i in old])
        cut = (self._now() - timedelta(days=keep.skin)).isoformat()
        gone = len(old)
        await self._move_every_old_skin(uid, strict=False)  # v10.0.1 (G121): the sweep moves them
        for _, doc in await self._skin_rows(uid):
            ref = str(doc.get("ref", ""))
            if not _SKIN_REF.match(ref):
                continue  # an old record that won't open: never overwritten
            path = f"{self._col(SKIN)}/{uid}_{ref}"

            async def work(tx: DocTx, ref: str = ref, path: str = path) -> int:
                now = await tx.get(path)
                if not now:
                    return 0
                who, items = self._open_skin_at(uid, ref, now)
                left = [r for r in items if r.at >= cut]
                if len(left) == len(items):
                    return 0
                if left:
                    tx.set(path, self._skin_doc(uid, who, left))
                else:
                    tx.delete(path)
                return len(items) - len(left)

            try:
                gone += await self._docs.transaction(work)
            except CareUnavailable:
                continue  # a record that won't open is never overwritten
        return gone

    async def counts(self, uid: str) -> tuple[int, int, int]:
        """(people, readings, skin results) for Privacy; nothing kept without a keyring."""
        if not self.sealed:
            return (0, 0, 0)
        people = len((await self.people(uid)).people)
        readings = sum(int(d.get("n", 0)) for _, d in await self._rows(READINGS, uid))
        skin = sum(int(d.get("n", 0)) for _, d in await self._skin_rows(uid))
        return (people, readings, skin)

    async def export(self, uid: str, kind: str) -> dict[str, Any]:
        """JSON of numbers and fixed labels (and the names he typed) for one Privacy row."""
        if not self.sealed:
            return {kind: []}
        if kind == PEOPLE:
            got = (await self.people(uid)).model_dump(mode="json")
            return {"people": got["people"], "settings": got["settings"], "me": got["me"]}
        if kind == READINGS:
            days = (self._today() - date(2000, 1, 1)).days + 1
            found = await self.readings(uid, days=days)
            return {"readings": [r.model_dump(mode="json") for r in found]}
        out: list[dict[str, Any]] = []
        await self._move_every_old_skin(uid, strict=True)  # v10.0.1 (G121)
        for _, doc in await self._skin_rows(uid):
            _, found_skin = self._open_skin_at(uid, str(doc.get("ref", "")), doc)
            found_skin.sort(key=lambda r: r.at, reverse=True)
            out += [r.model_dump(mode="json") for r in found_skin]
        return {"skin": out}

    async def delete_people(self, uid: str) -> int:
        """Privacy's "People in Care": every person and all their care data ("me"'s readings
        stay); R10 I1: "me"'s own nebuliser set-up and bed range in this record go too."""
        people = (await self.people(uid)).people if self.sealed else ()
        gone = 0
        for person in people:
            gone += await self.forget_person(uid, person.id)
        if not self.sealed:
            return gone

        def clear(cur: CarePeople) -> tuple[CarePeople | None, int]:
            if cur.me == MeCare():
                return None, 0
            return cur.model_copy(update={"me": MeCare()}), 1

        return gone + await self.change_people(uid, clear)

    async def delete_readings(self, uid: str) -> int:
        rows = await self._rows(READINGS, uid)
        if rows:
            await self._docs.write([Delete(f"{self._col(READINGS)}/{i}") for i, _ in rows])
        return sum(int(d.get("n", 0)) for _, d in rows)


__all__ = [
    "COLLECTIONS",
    "PEOPLE",
    "PER_DAY_MAX",
    "PURPOSE",
    "READINGS",
    "SKIN",
    "SKIN_MAX",
    "SKIN_VERSION",
    "CareFull",
    "CareOff",
    "CareStore",
    "CareUnavailable",
]
