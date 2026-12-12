# tests/test_v10_0_1_review.py -- v10.0.1, the fresh-context review of "R10 hotfix 1" (G119).
#   Removing a person deletes a readings day whole only when its seal won't open with the proven
#   key at all: nobody can read it. A day that opens but holds a reading this version doesn't read
#   (a later JARVIS's check after a roll-back, or a stricter rule later) is readable data and stays.
#   The day goes by its own document id, never by the `day` field written in clear beside it.
from __future__ import annotations

import json
from datetime import timedelta

from r10_fakes import KEY, NOON, PID, UID, Clock, care_store, person, tally

from jarvis.coach.care import models as M
from jarvis.coach.care.store import CareStore
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

DAY = "20261203"
PATH = f"jarvis_care_readings/{UID}_{DAY}"
OTHER = Keyring(bytes(range(9, 41)))  # a made-up key that isn't the store's


async def _with_person(store: CareStore) -> None:
    await store.change_people(
        UID, lambda cur: (cur.model_copy(update={"people": (person(),)}), None)
    )


async def _reading(store: CareStore, who: str) -> M.Reading:
    raw = M.reading_of("thermo", who, tally("thermo"), NOON.isoformat(), confirmed=True)
    return await store.keep(UID, raw)


def _later_day(docs: MemoryDocs) -> dict[str, object]:
    """The day as a later JARVIS might have written it: sealed with the RIGHT key and AAD, holding
    the person's reading, his own, and a check this version doesn't know."""
    plain = json.loads(Keyring(KEY).cipher("care").decrypt(
        str(docs._data[PATH]["blob"]), aad=f"care_readings/{UID}/v1"))  # fmt: skip
    later = {**plain["items"][0], "id": "r_" + "f" * 16, "use": "pulse-later", "who": "me"}
    plain["items"].append(later)
    sealed = json.dumps(plain, separators=(",", ":")).encode()
    blob = Keyring(KEY).cipher("care").encrypt(sealed, aad=f"care_readings/{UID}/v1")
    docs._data[PATH] = {**docs._data[PATH], "blob": blob, "n": len(plain["items"])}
    return dict(docs._data[PATH])


async def test_a_day_that_opens_but_holds_a_later_check_is_never_deleted_whole() -> None:
    """Readable with the key (it decrypts and authenticates), so it is not G119's "nobody can read
    it": removing a person leaves it as it is, with his own readings in it."""
    docs, clock = MemoryDocs(), Clock()
    store = care_store(docs=docs, clock=clock)
    await _with_person(store)
    await _reading(store, PID)
    await _reading(store, "me")
    before = _later_day(docs)
    clock.at = NOON + timedelta(days=1)
    await _reading(store, PID)  # a day that opens: the person's reading there goes
    assert await store.forget_person(UID, PID) == 2  # that reading, and the person
    assert docs._data.get(PATH) == before  # the later day is untouched, never deleted whole
    assert f"jarvis_care_readings/{UID}_20261204" not in docs._data


async def test_a_sealed_shut_day_goes_by_its_own_id_whatever_its_day_field_says() -> None:
    """The day field is written in clear beside the seal: a day whose seal won't open, with that
    field missing or garbled, still goes whole on a person's removal (its count read safely)."""
    docs = MemoryDocs()
    store = care_store(docs=docs)
    await _with_person(store)
    await _reading(store, PID)
    shut = {**docs._data[PATH], "day": "", "n": "many"}
    shut["blob"] = OTHER.cipher("care").encrypt(b"{}", aad=f"care_readings/{UID}/v1")
    docs._data[PATH] = shut
    assert await store.forget_person(UID, PID) == 1  # the person; the shut day's count unreadable
    assert PATH not in docs._data
    assert [p.id for p in (await store.people(UID)).people] == []


async def test_a_day_with_no_seal_at_all_goes_whole_too() -> None:
    docs = MemoryDocs()
    store = care_store(docs=docs)
    await _with_person(store)
    await _reading(store, PID)
    docs._data[PATH] = {k: v for k, v in docs._data[PATH].items() if k != "blob"}
    assert await store.forget_person(UID, PID) == 2  # its one reading (n), and the person
    assert PATH not in docs._data


async def test_one_readings_delete_never_deletes_a_shut_day() -> None:
    """One reading's Delete (`whole` off) leaves a day that won't open as it is, as before."""
    docs = MemoryDocs()
    store = care_store(docs=docs)
    await _with_person(store)
    mine = await _reading(store, "me")
    docs._data[PATH]["blob"] = OTHER.cipher("care").encrypt(b"{}", aad=f"care_readings/{UID}/v1")
    before = dict(docs._data[PATH])
    assert await store.delete_reading(UID, mine.id) is False
    assert docs._data[PATH] == before
