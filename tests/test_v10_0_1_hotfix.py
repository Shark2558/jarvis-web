# tests/test_v10_0_1_hotfix.py -- v10.0.1, "R10 hotfix 1": the small fixes after R10 went live.
#   1. the home kit is 0.4.1: R10 changed its set-up words, so a 0.4.0 kit is told it is older
#   3. the nebuliser never says its kit is kept only for a person (R10's join gave "Me" a kit)
#   4. the public guide says R10 is live since 3 Dec 2026 (PR #55), never "not yet deployed"
#   5. the registry's docstring: the nebuliser is the still `measure` path (MASK_LIVE is off)
#   6. G119: removing a person deletes everything of theirs in Care, a day that won't open included
#      G121: whose skin results exist is never readable without the `care` key (old records moved)
#   7. JARVIS is 10.0.1: "About JARVIS · v10.0.1"
from __future__ import annotations

import io
import json
import re
import zipfile
from datetime import timedelta
from pathlib import Path

import pytest
from r10_fakes import KEY, KID, NOON, PID, UID, Clock, care_store, person, tally

from jarvis import about
from jarvis.coach import usecases
from jarvis.coach.care import models as M
from jarvis.coach.care.nebuliser import MASK_LIVE
from jarvis.coach.care.skin import SkinService
from jarvis.coach.care.store import CareStore, CareUnavailable
from jarvis.home import kit
from jarvis.homebridge import config as bridge_config
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs
from jarvis.tools.audit import AuditLog, args_hash

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
GUIDE = ROOT / "docs" / "architecture" / "JARVIS-Architecture.md"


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


# ---- 6 · G121: whose skin results exist is never readable in clear -------------------------------
SKIN = "jarvis_care_skin/"
HEX32 = re.compile(r"^[0-9a-f]{32}$")


def _skin(who: str, at: str = NOON.isoformat()) -> M.SkinResult:
    return M.skin_of(who, tally("skin"), at)


def _clear(doc: dict[str, object]) -> str:
    return json.dumps({k: v for k, v in doc.items() if k != "blob"})


def _legacy(docs: MemoryDocs, who: str, *results: M.SkinResult) -> str:
    """A record as R10 (v10.0.0) wrote it: the id and a field name the person, AAD v1."""
    items = [r.model_dump(mode="json") for r in results]
    plain = json.dumps({"who": who, "items": items}, separators=(",", ":")).encode()
    blob = Keyring(KEY).cipher("care").encrypt(plain, aad=f"care_skin/{UID}/{who}/v1")
    path = f"{SKIN}{UID}_{who}"
    docs._data[path] = {"uid": UID, "who": who, "v": 1, "kid": "tk1", "n": len(items),
                        "blob": blob, "updated_at": NOON.isoformat()}  # fmt: skip
    return path


async def test_g121_the_skin_documents_name_nobody_in_clear() -> None:
    docs = MemoryDocs()
    store = care_store(docs=docs)
    await _people(store, person())
    mine = await store.keep_skin(UID, _skin("me"))
    theirs = await store.keep_skin(UID, _skin(PID))
    ring = Keyring(KEY)
    refs = {who: ring.mac("care", f"skin/{UID}/{who}")[:32] for who in ("me", PID)}
    assert store.skin_ref(UID, "me") == refs["me"] and store.skin_ref(UID, PID) == refs[PID]
    paths = sorted(k for k in docs._data if k.startswith(SKIN))
    assert paths == sorted(f"{SKIN}{UID}_{ref}" for ref in refs.values())
    for path in paths:
        doc = docs._data[path]
        ref = path.rsplit("_", 1)[1]
        assert HEX32.match(ref) and doc["ref"] == ref and "who" not in doc and doc["v"] == 2
        assert "me" not in json.loads(_clear(doc)).values() and PID not in _clear(doc)
        assert ring.cipher("care").decrypt(doc["blob"], aad=f"care_skin/{UID}/{ref}/v2")
    other = care_store(Keyring(bytes(range(9, 41))), docs=MemoryDocs())
    assert other.skin_ref(UID, "me") != refs["me"]  # another key never finds them
    assert [r.id for r in await store.skin(UID, "me")] == [mine.id]
    assert [r.id for r in await store.skin(UID, PID)] == [theirs.id]
    assert (await store.counts(UID))[2] == 2
    assert len((await store.export(UID, "care_skin"))["skin"]) == 2
    assert await store.forget_person(UID, PID) == 2  # their skin result and the person
    assert [r.id for r in await store.skin(UID, "me")] == [mine.id]


async def test_g121_a_record_moved_to_another_persons_place_never_opens() -> None:
    docs = MemoryDocs()
    store = care_store(docs=docs)
    await store.keep_skin(UID, _skin("me"))
    mine = docs._data[f"{SKIN}{UID}_{store.skin_ref(UID, 'me')}"]
    theirs = store.skin_ref(UID, PID)
    docs._data[f"{SKIN}{UID}_{theirs}"] = {**mine, "ref": theirs}
    with pytest.raises(CareUnavailable):
        await store.skin(UID, PID)


async def test_g121_an_old_record_moves_to_its_keyed_place_and_reads_the_same() -> None:
    """R10 has been live since 3 Dec 2026: an old record may exist. It reads as before, and the
    first touch moves it (the door, a keep, a delete, the morning sweep or an export)."""
    docs = MemoryDocs()
    store = care_store(docs=docs)
    await _people(store, person())
    old_me = _skin("me")
    old = _legacy(docs, "me", old_me)
    assert (await store.counts(UID))[2] == 1  # counted before it moves
    assert [r.id for r in await store.skin(UID, "me")] == [old_me.id]
    assert old not in docs._data
    new = docs._data[f"{SKIN}{UID}_{store.skin_ref(UID, 'me')}"]
    assert new["n"] == 1 and "who" not in new
    later = await store.keep_skin(UID, _skin("me"))
    assert {r.id for r in await store.skin(UID, "me")} == {old_me.id, later.id}
    _legacy(docs, PID, _skin(PID))
    assert len((await store.export(UID, "care_skin"))["skin"]) == 3  # the export moves it too
    assert not [k for k in docs._data if k.startswith(SKIN) and k.endswith((PID, "_me"))]


async def test_g121_an_old_record_is_swept_and_removed_with_its_person() -> None:
    docs, clock = MemoryDocs(), Clock()
    store = care_store(docs=docs, clock=clock)
    await _people(store, person(), person(KID, "Chinnu", "child"))
    _legacy(docs, PID, _skin(PID))
    _legacy(docs, KID, _skin(KID))
    _legacy(docs, "me", _skin("me"))
    assert await store.forget_person(UID, KID) == 2  # the old record goes unopened, then KID
    clock.at = NOON + timedelta(days=31)
    assert await store.sweep(UID) == 2  # skin keeps 30 days: both left are past it
    assert not [k for k in docs._data if k.startswith(SKIN)]
    _legacy(docs, "me", _skin("me"))
    assert await store.drop_skin(UID) == 1  # Privacy's "Skin tracking" delete takes old ones too


async def test_g121_the_skin_audit_names_nobody_in_clear() -> None:
    """Each audited open named the person ("me" or the person's id) in clear, and the entry's
    arguments are only hashed in the clear: "me" could be guessed. The entry keeps when, and
    whose as the keyed reference (in its hashed arguments), never "me" or an id."""
    audit, store = AuditLog(), care_store()
    await _people(store, person())
    skin = SkinService(store, audit=audit, now=Clock())
    await skin.open(UID, "me")
    await skin.open(UID, PID)
    entries = (await audit.tail(10)).entries
    assert [(e.tool, e.outcome, e.detail) for e in entries] == [
        ("care_skin_open", "opened", "skin tracking opened")
    ] * 2
    for e, who in zip(entries, ("me", PID), strict=True):
        assert e.args_hash == args_hash({"user": UID, "ref": store.skin_ref(UID, who)})
        assert e.args_hash != args_hash({"user": UID, "who": who})
        entry = json.loads(e.model_dump_json())
        assert who not in entry.values() and PID not in json.dumps(entry)
        assert not entry["detail"].endswith(("me", PID))
    assert await audit.verify_all()


# ---- 7 · the version ---------------------------------------------------------------------------
def test_the_about_line_says_v10_0_1() -> None:
    assert about.version() == "v10.0.1"


# ---- 4 · the public guide: R10 is live --------------------------------------------------------
def test_the_guide_says_r10_is_live_since_3_dec_2026() -> None:
    """R10 is live since 16:17 IST on 3 Dec 2026 (PR #55, merge commit 880111e); the guide still
    said "not yet deployed" in nine places (the opening, the skills row, C104 to C109 and the
    releases' summary)."""
    text = GUIDE.read_text("utf-8")
    body = text[: text.index("## Change log")]
    assert "not yet deployed" not in body
    cards = [ln for ln in body.splitlines() if ln.startswith("| What it does | Built in R10 (")]
    assert len(cards) == 6 and all("live since 3 Dec 2026" in ln for ln in cards)
    opening = " ".join(body[: body.index("For engineers")].split())
    assert "program at version v10.0.1" in opening and "This is edition v10.0.3" in opening
    r10 = opening[opening.index('release R10, "Care & health assist"') :]
    assert "live since 3 Dec 2026" in r10.split(". ")[0]
    assert text.splitlines()[0].startswith("Version v10.0.3 · 7 Dec 2026, ")
    assert "\n| v10.0.3 | 7 Dec 2026, " in text
