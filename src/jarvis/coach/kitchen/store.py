# src/jarvis/coach/kitchen/store.py
"""R9.1 I0 seam S8 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.8, D12; frozen: a change needs a
contract line in docs/plans/r9-1-integration/I0-SEAMS.md): the kitchen camera's sealed document.

    {prefix}kitchen_camera/{uid}   uid, v, kid, n, rev, updated_at, blob = AES-GCM(JSON
                                   KitchenCamera) under the keyring's `kitchen` purpose (R11's),
                                   AAD "kitchen_camera/{uid}/v1"

His tiffin lists, prep plans and step tags, and the running sessions, changed whole in one
transaction (`change`), each change a new `rev`. No keyring: `KitchenCameraOff`, and nothing is
written (never in clear). A document that won't open or is not its shape is
`KitchenCameraUnavailable` and is never overwritten. Logs carry class names and counts only: never
a list's words, a recipe id or a session. The tallies are not here: they are `coach_results`
(R8's `CoachStore`, sealed `coach`), kept as his ("me").
"""

from __future__ import annotations

import json
from collections.abc import Callable
from datetime import datetime
from typing import Any, TypeVar

from pydantic import ValidationError

from jarvis.coach.kitchen.models import KitchenCamera
from jarvis.integrations.vault import VaultError
from jarvis.keyring import KEY_ID, Keyring
from jarvis.logging import get_logger
from jarvis.storage.docs import Delete, Doc, Docs, DocTx
from jarvis.storage.sessions import safe_id

log = get_logger(__name__)

T = TypeVar("T")
COLLECTION = "kitchen_camera"
PURPOSE = "kitchen"  # R11's kitchen purpose (his lists are kitchen data, D12)
VERSION = 1
BLOB_MAX = 900_000  # under Firestore's 1 MiB a document


class KitchenCameraOff(RuntimeError):
    def __init__(self) -> None:
        super().__init__("Kitchen camera lists aren't kept, Sir: JARVIS has no token key.")


class KitchenCameraUnavailable(RuntimeError):
    def __init__(self) -> None:
        super().__init__("Your kitchen camera lists couldn't be read just now, Sir.")


class KitchenCameraFull(RuntimeError):
    def __init__(self) -> None:
        super().__init__("That's more than the kitchen camera keeps, Sir.")


def _uid(uid: str) -> str:
    if not isinstance(uid, str) or not safe_id(uid):
        raise ValueError("invalid user id")
    return uid


class KitchenCameraStore:
    def __init__(
        self,
        docs: Docs,
        keyring: Keyring | None,
        *,
        prefix: str = "jarvis_",
        now: Callable[[], datetime],
    ) -> None:
        self._docs, self._ring, self._prefix, self._now = docs, keyring, prefix, now

    @property
    def sealed(self) -> bool:
        return self._ring is not None

    def _ring_or_off(self) -> Keyring:
        if self._ring is None:
            raise KitchenCameraOff()
        return self._ring

    def _path(self, uid: str) -> str:
        return f"{self._prefix}{COLLECTION}/{_uid(uid)}"

    @staticmethod
    def _aad(uid: str) -> str:
        return f"{COLLECTION}/{uid}/v1"

    def _open(self, uid: str, doc: Doc | None) -> KitchenCamera:
        if not doc:
            return KitchenCamera()
        try:
            cipher = self._ring_or_off().cipher(PURPOSE)
            plain = cipher.decrypt(str(doc["blob"]), aad=self._aad(uid))
            return KitchenCamera.model_validate(json.loads(plain))
        except KitchenCameraOff:
            raise
        except (KeyError, TypeError, ValueError, ValidationError, VaultError) as exc:
            log.error("the kitchen camera record did not open", extra={"error": type(exc).__name__})
            raise KitchenCameraUnavailable() from None

    def _doc(self, uid: str, data: KitchenCamera) -> Doc:
        plain = data.model_dump_json().encode()
        blob = self._ring_or_off().cipher(PURPOSE).encrypt(plain, aad=self._aad(uid))
        if len(blob) > BLOB_MAX:
            raise KitchenCameraFull()
        n = len(data.lists) + len(data.plans) + len(data.tags)
        return {"uid": uid, "v": VERSION, "kid": KEY_ID, "n": n, "rev": data.rev, "blob": blob,
                "updated_at": self._now().isoformat()}  # fmt: skip

    async def get(self, uid: str) -> KitchenCamera:
        self._ring_or_off()
        try:
            doc = await self._docs.get(self._path(uid))
        except ValueError:
            raise
        except Exception as exc:  # noqa: BLE001 - the store: plain words, the class in the log
            log.warning("kitchen camera record unreadable", extra={"error": type(exc).__name__})
            raise KitchenCameraUnavailable() from None
        return self._open(uid, doc)

    async def change(
        self, uid: str, fn: Callable[[KitchenCamera], tuple[KitchenCamera | None, T]]
    ) -> T:
        """One transaction: `fn(current)` gives (the new document or None = unchanged, a result);
        a change is saved as `rev + 1`. A `ValueError` from `fn` changes nothing."""
        self._ring_or_off()
        path = self._path(uid)

        async def work(tx: DocTx) -> T:
            current = self._open(uid, await tx.get(path))
            new, out = fn(current)
            if new is None or new == current:
                return out
            saved = KitchenCamera.model_validate(
                {**new.model_dump(), "rev": current.rev + 1}
            )  # checked again, whole
            tx.set(path, self._doc(uid, saved))
            return out

        return await self._docs.transaction(work)

    async def count(self, uid: str) -> tuple[int, int, int]:
        """(lists, plans, step tags)."""
        if not self.sealed:
            return (0, 0, 0)
        got = await self.get(uid)
        return (len(got.lists), len(got.plans), len(got.tags))

    async def delete_all(self, uid: str) -> int:
        path = self._path(uid)
        doc = await self._docs.get(path)
        if not doc:
            return 0
        await self._docs.write([Delete(path)])
        return int(doc.get("n", 0))

    async def export(self, uid: str) -> dict[str, Any]:
        if not self.sealed:
            return {"lists": [], "plans": [], "tags": [], "sessions": []}
        got = (await self.get(uid)).model_dump(mode="json")
        return {k: got[k] for k in ("lists", "plans", "tags", "sessions")}


__all__ = [
    "COLLECTION",
    "PURPOSE",
    "KitchenCameraFull",
    "KitchenCameraOff",
    "KitchenCameraStore",
    "KitchenCameraUnavailable",
]
