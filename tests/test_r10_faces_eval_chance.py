# tests/test_r10_faces_eval_chance.py -- R10 I0 seam S14 (docs/plans/r10-care.md v10.0.1 4.11,
# D16; ADD G104): the faces eval's case `the_registry_holds_no_name_in_clear_in_firestore` lower-
# cased the whole made-up Firestore dump, the sealed base64 blob included, so a short name such as
# "mini" could turn up inside a blob by chance (about 1 run in 1,000; it failed once on PR #54).
# The fix searches every field EXCEPT the blob, then opens the blob with the rig's keyring (purpose
# `faces`, AAD `faces/{uid}/v1`) and checks each name is inside it: sealed, not dropped.
# Deterministic: the planted blob is found by counting nonces, never by luck.
from __future__ import annotations

import asyncio
import importlib.util
import itertools
import json
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

import jarvis.integrations.vault as vault
from jarvis.keyring import Keyring

ROOT = Path(__file__).resolve().parents[1]
UID = "u_owner"
NEEDLES = ("anjali", "verma", "mini", "friend", "parent_guardian")
MAX_NONCES = 400_000  # about 1 blob in 1,300 holds "mini" somewhere; never reached in practice
PEOPLE = {
    "people": [
        {"id": "fp_0123456789ab", "name": "Anjali Verma", "relation": "friend", "child": False,
         "consent": {"version": "fc1", "given_by": "self", "at": "2026-11-05T12:00:00+00:00"}},
        {"id": "fp_ba9876543210", "name": "Mini", "relation": "family", "child": True,
         "consent": {"version": "fc1", "given_by": "parent_guardian",
                     "at": "2026-11-05T12:00:00+00:00"}},
    ]
}  # fmt: skip


@pytest.fixture(scope="module")
def run() -> ModuleType:
    path = ROOT / "evals" / "faces" / "run.py"
    spec = importlib.util.spec_from_file_location("r10_faces_eval_run", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


def _ring(run: ModuleType) -> Keyring:
    return Keyring(run.ROOT_KEY)


def _seal(ring: Keyring, people: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> str:
    """A real sealed blob of `people` whose base64 holds "mini" in some case ("MiNi", "mINi")."""
    plain = json.dumps(people, ensure_ascii=False).encode()
    counter = (i.to_bytes(vault.NONCE_BYTES, "big") for i in itertools.count())
    with monkeypatch.context() as m:
        m.setattr(vault.os, "urandom", lambda n: next(counter))
        for _ in range(MAX_NONCES):
            blob = ring.cipher("faces").encrypt(plain, aad=f"faces/{UID}/v1")
            if "mini" in blob.lower():
                return blob
    raise AssertionError("no blob held 'mini'")


def _dump(blob: str, **extra: Any) -> dict[str, dict[str, Any]]:
    doc = {"rev": 2, "v": 1, "kid": "k1", "blob": blob, "updated_at": "2026-11-05T12:00:00"}
    return {f"faces/{UID}": {**doc, **extra}}


def _old_check(data: dict[str, Any]) -> list[str]:
    dump = str(data).lower()  # the check as it was: the sealed blob searched too
    return [f"{n} in Firestore in clear" for n in NEEDLES if n in dump]


def test_a_blob_holding_mini_by_chance_fails_the_old_check_and_passes_the_new(
    run: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    ring = _ring(run)
    blob = _seal(ring, PEOPLE, monkeypatch)
    assert "mini" in blob.lower() and "mini" not in json.dumps(_dump(blob)).replace(blob, "")
    data = _dump(blob)
    assert _old_check(data) == ["mini in Firestore in clear"]  # the chance match (G104)
    assert run.names_in_clear(data, ring, UID, NEEDLES) == []  # sealed, not in clear


def test_a_name_in_clear_outside_the_blob_still_fails(
    run: ModuleType, monkeypatch: pytest.MonkeyPatch
) -> None:
    ring = _ring(run)
    data = _dump(_seal(ring, PEOPLE, monkeypatch), label="Mini")
    assert run.names_in_clear(data, ring, UID, NEEDLES) == ["mini in Firestore in clear"]


def test_a_name_dropped_from_the_blob_fails(run: ModuleType) -> None:
    ring = _ring(run)
    people = {"people": [{**PEOPLE["people"][0], "name": "Anjali"}]}  # Verma and Mini dropped
    plain = json.dumps(people).encode()
    data = _dump(ring.cipher("faces").encrypt(plain, aad=f"faces/{UID}/v1"))
    got = run.names_in_clear(data, ring, UID, NEEDLES)
    assert "verma not sealed in the registry" in got and "mini not sealed in the registry" in got


def test_a_blob_that_does_not_open_fails(run: ModuleType) -> None:
    ring, other = _ring(run), Keyring(bytes(range(40, 72)))
    blob = other.cipher("faces").encrypt(json.dumps(PEOPLE).encode(), aad=f"faces/{UID}/v1")
    assert run.names_in_clear(_dump(blob), ring, UID, NEEDLES) == [
        "the registry's sealed blob doesn't open"
    ]


def test_the_real_case_passes_on_the_rig(run: ModuleType) -> None:
    fn = dict(run.CASES)["the_registry_holds_no_name_in_clear_in_firestore"]
    assert asyncio.run(fn()) == []
