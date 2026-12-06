# tests/test_v10_0_1_hotfix.py -- v10.0.1, "R10 hotfix 1": the small fixes after R10 went live.
#   1. the home kit is 0.4.1: R10 changed its set-up words, so a 0.4.0 kit is told it is older
#   3. the nebuliser never says its kit is kept only for a person (R10's join gave "Me" a kit)
#   5. the registry's docstring: the nebuliser is the still `measure` path (MASK_LIVE is off)
#   6. G119: removing a person deletes everything of theirs in Care, a day that won't open included
from __future__ import annotations

import io
import re
import zipfile
from datetime import timedelta
from pathlib import Path

import pytest
from r10_fakes import KID, NOON, PID, UID, Clock, care_store, person, tally

from jarvis.coach import usecases
from jarvis.coach.care import models as M
from jarvis.coach.care.nebuliser import MASK_LIVE
from jarvis.coach.care.store import CareStore, CareUnavailable
from jarvis.home import kit
from jarvis.homebridge import config as bridge_config
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"


# ---- 1 · the home kit's version ------------------------------------------------------------------
def test_the_kit_is_0_4_1_so_a_0_4_0_kit_is_told_it_is_older() -> None:
    """R10 changed the kit's set-up words (setup-windows.ps1, README) but left it 0.4.0, so
    Integrations -> Home never said "Your home kit is older than this JARVIS" to a 0.4.0 kit."""
    assert bridge_config.BRIDGE_VERSION == kit.KIT_VERSION == "0.4.1"
    assert kit.outdated("0.4.0") and kit.outdated("0.3.0") and not kit.outdated("0.4.1")
    assert not kit.outdated(None) and not kit.outdated("not a version")


def test_the_kit_zip_carries_its_own_version() -> None:
    zf = zipfile.ZipFile(io.BytesIO(kit.build("https://jarvis.example.app")))
    init = zf.read("JARVIS-Home/bridge-src/jarvis/__init__.py").decode()
    assert '__version__ = "0.4.1"' in init


# ---- 3 · the nebuliser's parts line --------------------------------------------------------------
def test_the_nebuliser_never_says_the_kit_is_kept_only_for_a_person() -> None:
    """R10's join gave "Me" a nebuliser kit (PUT people/me), so "For you, the parts are your ticks:
    the kit's colours are kept only for a person you added." was untrue. With no set-up to read,
    the parts are his ticks, for "Me" and for a person alike."""
    code = (STATIC / "console-coach-care-checks.js").read_text(encoding="utf-8")
    words = code.replace("\\u2019", "\u2019")
    assert "kept only for a person" not in words
    assert "For you, the parts are your ticks" not in words
    nebuliser = words[words.index("function nebuliser(") :]
    ticks = re.search(r"if \(!setUp\) \{(.*?)\n    \}", nebuliser, re.S)
    assert ticks is not None
    line = "The kit\u2019s set-up couldn\u2019t be read just now, so the parts are your ticks."
    assert line in ticks[1]
    assert "for you" not in ticks[1].lower() and "person you added" not in ticks[1]


# ---- 5 · the registry's docstring ---------------------------------------------------------------
def test_the_registry_docstring_says_the_nebuliser_is_still_measure_photos() -> None:
    """The docstring called the nebuliser's mask "a live `pose` look", but its entry is the still
    `measure` path: the live mask check is off (`MASK_LIVE` is False)."""
    entry = usecases.BY_ID["nebuliser"]
    assert (entry.mode, entry.tasks, MASK_LIVE) == ("still", ("measure",), False)
    doc = " ".join((usecases.__doc__ or "").split())
    care = doc[doc.index("R10 I0") :]
    assert "live `pose` look" not in care and "Five are photos" not in care
    assert "All six are photos on his tap (`still`)" in care and "`MASK_LIVE`" in care


# ---- 6 · G119: a removed person's readings in a day that won't open ------------------------------
OTHER = Keyring(bytes(range(9, 41)))  # a made-up key that isn't the store's


async def _people(store: CareStore, *people: M.CarePerson) -> None:
    await store.change_people(UID, lambda cur: (cur.model_copy(update={"people": people}), None))


async def _reading(store: CareStore, who: str) -> M.Reading:
    raw = M.reading_of("thermo", who, tally("thermo"), NOON.isoformat(), confirmed=True)
    return await store.keep(UID, raw)


def _spoil(docs: MemoryDocs, day: str) -> None:
    """The day's sealed record no longer opens (sealed under another key)."""
    path = f"jarvis_care_readings/{UID}_{day}"
    docs._data[path]["blob"] = OTHER.cipher("care").encrypt(b"{}", aad=f"care_readings/{UID}/v1")


async def test_g119_removing_a_person_deletes_a_day_that_wont_open() -> None:
    """A day that won't open can't be read to tell whose readings it holds, so removing a person
    skipped it and their readings stayed. Nobody can read that day: it goes whole now."""
    docs, clock = MemoryDocs(), Clock()
    store = care_store(docs=docs, clock=clock)
    await _people(store, person(), person(KID, "Chinnu", "child"))
    await _reading(store, PID)
    await _reading(store, "me")
    clock.at = NOON + timedelta(days=1)
    kept = [await _reading(store, "me"), await _reading(store, KID)]
    _spoil(docs, "20261203")
    assert await store.forget_person(UID, PID) == 3  # the spoiled day's two, and the person
    assert f"jarvis_care_readings/{UID}_20261203" not in docs._data
    left = await store.readings(UID, days=30)
    assert sorted(r.id for r in left) == sorted(r.id for r in kept)  # the days that open stay
    assert [p.id for p in (await store.people(UID)).people] == [KID]


async def test_g119_a_day_is_deleted_whole_only_once_his_own_record_opens() -> None:
    """The key is proved first: when his Care record itself won't open (the key, not one day),
    nothing is deleted and the removal says Care couldn't be read."""
    docs = MemoryDocs()
    store = care_store(docs=docs)
    await _people(store, person())
    await _reading(store, PID)
    wrong = care_store(OTHER, docs=docs)  # a store whose key opens nothing here
    before = dict(docs._data)
    with pytest.raises(CareUnavailable):
        await wrong.forget_person(UID, PID)
    assert docs._data == before


async def test_g119_privacys_people_row_removes_a_spoiled_day_too() -> None:
    docs = MemoryDocs()
    store = care_store(docs=docs)
    await _people(store, person())
    await _reading(store, PID)
    _spoil(docs, "20261203")
    assert await store.delete_people(UID) == 2  # the spoiled day's one, and the person
    assert await store.counts(UID) == (0, 0, 0)
