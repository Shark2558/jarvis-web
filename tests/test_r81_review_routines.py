# tests/test_r81_review_routines.py
"""R8.1 review, must-fix 2 (docs/plans/r8-integration/REVIEW-R81.md): his tai-chi and dance
recordings (`coach_routines`, `PUT /v1/coach/routines/{rid}`, and C's posture calibration in the
same store) had no delete and no Privacy row: "recording again replaces it" was the only way out.

Now Privacy's "Health and fitness" section has a fourth row, `coach_routines` ("Your recorded
routines"): its count (view), its export (the joint angles, his own data) and its delete with the
passkey, like the other coach rows. The recordings stay sealed at rest under the keyring's `coach`
purpose, as the kept results are: no angle in clear, no key -> nothing kept.
"""

from __future__ import annotations

import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import pytest

from jarvis.coach.people import CoachOff, PeopleStore, new_session
from jarvis.coach.privacy import ROUTINES_ID, SECTION, coach_privacy
from jarvis.coach.store import ROUTINES, CoachStore, RoutineStore
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs, Query

KEY = bytes(range(41, 73))  # a made-up token key: never a real one
ROOT = Path(__file__).resolve().parents[1]
GUIDE = ROOT / "docs" / "architecture" / "JARVIS-Architecture.md"
TAI_CHI = {
    "kind": "tai-chi",
    "angles": [[181.5, 12.25, 33.75, 347.5, 2.5, 5.5, 4.5, 355.5, 1.5]] * 25,
}
DANCE = {
    "kind": "dance",
    "angles": [[179.5, 61.25, 70.75, 291.5, 299.5, 8.5, 2.5, 352.5, 0.5]] * 30,
}


def _now() -> datetime:
    return datetime(2026, 11, 30, 9, 50, tzinfo=UTC)


def _stores(
    ring: Keyring | None = None,
) -> tuple[MemoryDocs, CoachStore, PeopleStore, RoutineStore]:
    docs = MemoryDocs()
    key = Keyring(KEY) if ring is None else ring
    return (
        docs,
        CoachStore(docs, key, now=_now),
        PeopleStore(docs, key, now=_now),
        RoutineStore(docs, key, now=_now),
    )


async def test_review_a_recording_is_sealed_at_rest_like_the_kept_results() -> None:
    docs, _, _, routines = _stores()
    await routines.put("u1", "tai-chi-1", TAI_CHI)
    rows = await docs.query(Query(f"jarvis_{ROUTINES}"))
    assert len(rows) == 1
    _, doc = rows[0]
    assert set(doc) == {"uid", "rid", "v", "kid", "blob", "updated_at"}
    stored = json.dumps(doc)
    assert "angles" not in stored and "181.5" not in stored and "12.25" not in stored
    assert (await routines.get("u1", "tai-chi-1")) is not None


async def test_review_without_a_key_no_recording_is_kept() -> None:
    docs = MemoryDocs()
    routines = RoutineStore(docs, None, now=_now)
    with pytest.raises(CoachOff):
        await routines.put("u1", "dance-1", DANCE)
    assert await docs.query(Query(f"jarvis_{ROUTINES}")) == []


async def test_review_his_recordings_are_listed_exported_and_deleted_only_his() -> None:
    _, _, _, routines = _stores()
    await routines.put("u1", "tai-chi-1", TAI_CHI)
    await routines.put("u1", "dance-3", DANCE)
    await routines.put("u1", "posture", {"kind": "posture", "angles": [[12.0, 8.5]]})
    await routines.put("u2", "dance-1", DANCE)
    listed = await routines.listing("u1")
    assert [(r["rid"], r["kind"], r["rows"]) for r in listed] == [
        ("dance-3", "dance", 30),
        ("posture", "posture", 1),
        ("tai-chi-1", "tai-chi", 25),
    ]
    assert all("angles" not in r for r in listed)  # the list names them; the export holds them
    out = await routines.export("u1")
    assert [r["rid"] for r in out["routines"]] == ["dance-3", "posture", "tai-chi-1"]
    assert out["routines"][2]["angles"] == [list(row) for row in TAI_CHI["angles"]]
    assert await routines.delete_all("u1") == 3
    assert await routines.listing("u1") == [] and await routines.get("u1", "tai-chi-1") is None
    assert [r["rid"] for r in await routines.listing("u2")] == ["dance-1"]  # another owner's stay


async def test_review_privacy_has_a_fourth_row_for_his_recordings() -> None:
    _, store, people, routines = _stores()
    water = {"started_at": 1764300000, "ended_at": 1764303600, "sips": 4, "glasses": 1}
    await store.keep("u1", "water", "me", new_session(), water)
    await routines.put("u1", "tai-chi-1", TAI_CHI)
    await routines.put("u1", "dance-1", DANCE)
    rows = coach_privacy(store, people, routines)
    assert [r.id for r in rows] == ["coach_me", "coach_people", "coach_guests", ROUTINES_ID]
    row = rows[3]
    view = await row.describe("u1")
    assert view.section == SECTION and view.label == "Your recorded routines"
    assert view.count == 2 and view.unit == "routines"
    assert view.delete == "passkey" and view.export and view.encrypted_by_jarvis
    assert "joint angles only" in view.what and "never a point or a picture" in view.what
    exported: dict[str, Any] | None = await row.export("u1")
    assert exported is not None and [r["rid"] for r in exported["routines"]] == [
        "dance-1",
        "tai-chi-1",
    ]
    assert await row.delete("u1") == 2
    after = await row.describe("u1")
    assert after.count == 0 and after.delete == "none"
    assert (await rows[0].describe("u1")).count == 1  # his kept results are not touched


async def test_review_the_recordings_row_says_off_without_a_key() -> None:
    docs = MemoryDocs()
    rows = coach_privacy(
        CoachStore(docs, None, now=_now),
        PeopleStore(docs, None, now=_now),
        RoutineStore(docs, None, now=_now),
    )
    view = await rows[3].describe("u1")
    assert view.count == 0 and view.delete == "none" and "no token key" in view.note


def test_review_the_app_lists_the_recordings_row() -> None:
    from fastapi import FastAPI

    from jarvis.api.r8_wiring import r8_privacy_sources, wire_r8
    from jarvis.config import Settings

    app = FastAPI()
    s = Settings(_env_file=None)  # type: ignore[call-arg]
    wire_r8(app, s, MemoryDocs(), Keyring(KEY), _now)
    assert [r.id for r in r8_privacy_sources(app)][-1] == ROUTINES_ID


def test_review_the_guide_no_longer_says_a_recording_cannot_be_deleted() -> None:
    guide = GUIDE.read_text(encoding="utf-8")
    assert "can't be deleted from the console or Privacy yet" not in guide
    assert "Your recorded routines" in guide


async def test_review_a_recording_that_wont_open_is_still_counted_and_deleted() -> None:
    docs, store, people, routines = _stores()
    await routines.put("u1", "tai-chi-1", TAI_CHI)
    await routines.put("u1", "dance-1", DANCE)
    path = f"jarvis_{ROUTINES}/u1_dance-1"
    doc = await docs.get(path)
    assert doc is not None
    await docs.transaction(lambda tx: _set(tx, path, {**doc, "blob": "not-a-sealed-blob"}))
    row = coach_privacy(store, people, routines)[3]
    assert (await row.describe("u1")).count == 2
    out = await row.export("u1")
    assert out is not None and [r["rid"] for r in out["routines"]] == ["tai-chi-1"]
    assert out["unreadable"] == ["dance-1"]
    assert await row.delete("u1") == 2 and (await row.describe("u1")).count == 0


async def _set(tx: Any, path: str, doc: dict[str, Any]) -> None:
    tx.set(path, doc)


@pytest.mark.parametrize(
    ("rid", "kind"), [("dance-1", "tai-chi"), ("tai-chi-2", "dance"), ("posture", "dance")]
)
async def test_review_a_recording_is_kept_only_under_an_id_of_its_kind(rid: str, kind: str) -> None:
    _, _, _, routines = _stores()
    with pytest.raises(ValueError, match="kind"):
        await routines.put("u1", rid, {**DANCE, "kind": kind})
    assert await routines.listing("u1") == []
