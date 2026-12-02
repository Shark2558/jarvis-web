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


# ---- row 3: G's recall gate says plainly which number it uses ----------------------------------
def _load_eval(name: str) -> Any:
    import importlib.util
    import sys
    from pathlib import Path

    mod_name = f"r91_review_eval_{name}"
    if mod_name in sys.modules:
        return sys.modules[mod_name]
    path = Path(__file__).resolve().parents[1] / "evals" / "r9_1" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(mod_name, path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[mod_name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_the_tiffin_recall_case_names_the_clear_picture_number_as_the_gate() -> None:
    ev = _load_eval("packing")
    case = ev.recall_case(clear=0.95, every=0.80, caught=1.0, missing=120, missed=0)
    m = case["metrics"]
    assert case["passed"] and m["recall_clear_pictures_gated"] == 0.95
    assert m["recall_every_picture_not_gated"] == 0.80
    assert "clear pictures" in m["gate"] and "never called seen" in m["gate"]
    assert not ev.recall_case(clear=0.85, every=0.95, caught=1.0, missing=120, missed=0)["passed"]
    assert not ev.recall_case(clear=1.0, every=0.9, caught=1.0, missing=120, missed=1)["passed"]


def test_the_prep_recall_case_names_the_clear_picture_number_as_the_gate() -> None:
    ev = _load_eval("prep")
    case = ev.recall_case(clear=0.93, every=0.80, bowls=148, lag=2.0, whole="32/32", white="1/2")
    m = case["metrics"]
    assert case["passed"] and m["recall_clear_pictures_gated"] == 0.93
    assert m["recall_every_picture_not_gated"] == 0.80 and "clear pictures" in m["gate"]
    assert not ev.recall_case(clear=0.89, every=0.95, bowls=9, lag=None, whole="", white="")[
        "passed"
    ]


# ---- row 6: the laptop's kitchen page names itself when another host is refused ----------------
def test_a_refused_host_on_the_kitchen_page_names_the_kitchen_page() -> None:
    from fastapi.testclient import TestClient

    from jarvis.homebridge.local_page import create_local_app

    app = create_local_app(object(), "made-up-code-123", kitchen=lambda: None)  # type: ignore[arg-type]
    c = TestClient(app, base_url="http://localhost:8098")
    evil = {"host": "evil.example:8098"}
    kitchen = c.get("/kitchen", headers=evil)
    assert kitchen.status_code == 403
    assert "http://localhost:8098/kitchen" in kitchen.json()["detail"]
    faces = c.get("/faces/api/people", headers=evil)
    assert faces.status_code == 403 and "http://localhost:8098/faces" in faces.json()["detail"]
