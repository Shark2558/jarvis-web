# tests/test_r91_review.py -- R9.1's combined security and code review (docs/plans/r9-1-integration/
# REVIEW.md): the findings fixed here, each test written red first.
#   - G89 (row 2): the home heartbeat's camera-runtime parts (`homevision`, `homevisions`: which
#     kitchen coaches run now, the kitchen set-ups' counts) are sealed in the `home` document like
#     the link's own blob, never in a clear field; every reader still gets them through `status()`.
from __future__ import annotations

import json
from typing import Any

from faces_fakes import ROOT
from r51c_fakes import SEEN, UID

from jarvis.home.store import HomeStore
from jarvis.keyring import Keyring
from jarvis.storage.docs import MemoryDocs, Set

KITCHEN = {
    "running": True,
    "fps": 2.0,
    "uses": ["boil-over", "batter"],
    "camera": "kitchen_cam",
    "setups": [{"kind": "box", "slot": 1, "parts": 3, "beside": 1, "clips": 2}],
}
HOME = {"running": False, "uses": ["posture"], "camera": "desk_cam"}
PARTS: dict[str, Any] = {
    "ha": True,
    "cameras": [{"id": "gate", "online": True}],
    "homevision": HOME,
    "homevisions": [HOME, KITCHEN],
}


async def _linked(docs: MemoryDocs) -> HomeStore:
    store = HomeStore(docs, Keyring(ROOT), clock=lambda: SEEN)
    await store.link(UID, "home1", "https://bridge.example", b"s" * 32)
    return store


async def test_g89_the_camera_runtimes_heartbeat_parts_are_sealed_never_in_clear() -> None:
    docs = MemoryDocs()
    store = await _linked(docs)
    await store.seen(UID, parts=PARTS, bridge_version="0.4.0")
    raw = await docs.get(f"jarvis_home/{UID}")
    assert raw is not None
    clear = json.dumps({k: v for k, v in raw.items() if k != "vision"})
    for word in ("homevision", "boil-over", "batter", "kitchen_cam", "posture", "clips"):
        assert word not in clear, word
    assert raw["parts"] == {"ha": True, "cameras": [{"id": "gate", "online": True}]}
    sealed = Keyring(ROOT).cipher("home").decrypt(raw["vision"], aad=f"home/vision/{UID}/v1")
    assert json.loads(sealed) == {"homevision": HOME, "homevisions": [HOME, KITCHEN]}
    status = await store.status(UID)
    assert status is not None and status.parts == PARTS  # every reader, unchanged


async def test_g89_the_same_heartbeat_again_is_not_a_change_and_a_new_one_reseals() -> None:
    docs = MemoryDocs()
    store = await _linked(docs)
    await store.seen(UID, parts=PARTS, bridge_version="0.4.0")
    first = (await docs.get(f"jarvis_home/{UID}") or {})["vision"]
    await store.seen(UID, parts=PARTS, bridge_version="0.4.0")
    assert (await docs.get(f"jarvis_home/{UID}") or {})["vision"] == first  # not rewritten
    quiet = {**PARTS, "homevisions": [HOME, {**KITCHEN, "uses": [], "running": False}]}
    await store.seen(UID, parts=quiet, bridge_version="0.4.0")
    status = await store.status(UID)
    assert status is not None and status.parts == quiet


async def test_g89_an_older_clear_document_reads_and_a_bad_seal_drops_only_the_vision() -> None:
    docs = MemoryDocs()
    store = await _linked(docs)
    await store.seen(UID, parts={"ha": True}, bridge_version="0.3.0")
    path = f"jarvis_home/{UID}"
    doc = await docs.get(path) or {}
    await docs.write([Set(path, {**doc, "parts": {"ha": True, "homevision": HOME}})])  # R8's
    status = await store.status(UID)
    assert status is not None and status.parts == {"ha": True, "homevision": HOME}
    await docs.write([Set(path, {**doc, "parts": {"ha": True}, "vision": "not-sealed"})])
    status = await store.status(UID)
    assert status is not None and status.parts == {"ha": True}  # the link still reads
