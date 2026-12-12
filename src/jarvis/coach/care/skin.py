# src/jarvis/coach/care/skin.py
"""R10 builder C, row 265 (docs/plans/r10-care.md v10.0.1 4.5, 4.6, D5, D11; ADR-77): skin
tracking, the strictest part of Care, behind its own door.

`SkinService` is the `Skin` port (`jarvis.coach.care.ports`) the routes reach (`api/care.py`):

- `open(uid, who)`: the route has checked a FRESH passkey for (`care_open`, who) and that the
  request came from the console; "me" or a person in Care with their yes on record (`NoConsent`
  otherwise). Every open is written to the append-only audit FIRST (when, and whose as the
  store's keyed reference, v10.0.1, G121; never "me" or an id in clear, never a number, never
  the door's key): no audit, no door (`CareUnavailable`). The
  door is a random key held only in this instance's memory, hashed, bound to (owner, whose),
  for `VIEW_S` (5 minutes); opening it again closes the last one for the same skin.
- `list(uid, who, key)` and `keep(uid, who, key, raw)`: only through an open door bound to the
  same owner and the same person (`Refused` in plain words otherwise, or once it has closed).
  `keep` asks for the person's yes again ("me" needs none), keeps one `SkinTally` (the eight
  reaches, the colour change, the white paper, the reviewer and their answer) through
  `models.skin_of`: numbers and fixed labels only, never a picture or a point (a tally holding
  anything else is refused whole), and audits the keep. `delete(uid, who, key, sid)` (R10 I1):
  one result, through the same door, audited.

The doors live in this instance's memory only (Cloud Run may answer from another instance: he
opens again, with his passkey). Logs carry class names only: never a name, a number, a person id
or a key.
"""

from __future__ import annotations

import hashlib
import secrets
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from jarvis.coach.care import consent
from jarvis.coach.care.models import Dropped, SkinResult, is_who, skin_of
from jarvis.coach.care.ports import VIEW_S, Refused
from jarvis.coach.care.store import CareStore, CareUnavailable
from jarvis.core.guardrails import ActionRisk
from jarvis.logging import get_logger
from jarvis.tools.audit import AuditTrail

log = get_logger(__name__)

AGENT = "owner"
OPEN_TOOL, KEEP_TOOL, DELETE_TOOL = "care_skin_open", "care_skin_keep", "care_skin_delete"
DOORS_MAX = 32  # open doors this instance holds at once (the oldest closes first)
KEY_BYTES = 32
KEEP_KEYS = frozenset({"who", "tally"})  # R10 review: anything else (a picture) refuses it whole
OPEN_FIRST = "Open skin tracking with your passkey first."
CLOSED = "Skin tracking closed after 5 minutes. Open it again with your passkey."
NOT_KEPT = "That result can't be kept: only the numbers and the reviewer's answer are."
NOT_WHO = "Skin tracking is for you or a person in Care."


@dataclass(frozen=True)
class _Door:
    uid: str
    who: str
    until: datetime


def _hash(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


class SkinService:
    """The `Skin` port: the passkey door (5 minutes), the audit, numbers only."""

    def __init__(
        self,
        store: CareStore,
        *,
        audit: AuditTrail,
        now: Callable[[], datetime],
        view_s: int = VIEW_S,
    ) -> None:
        self._store, self._audit, self._now = store, audit, now
        self._life = timedelta(seconds=view_s)
        self._doors: dict[str, _Door] = {}  # sha-256 of the key -> the door (never the key)

    # ---- the door ------------------------------------------------------------------------------
    def open_doors(self) -> int:
        self._close_old()
        return len(self._doors)

    def _close_old(self) -> None:
        at = self._now()
        for h in [h for h, d in self._doors.items() if d.until <= at]:
            del self._doors[h]

    async def open(self, uid: str, who: str) -> str:
        if not is_who(who):
            raise ValueError(NOT_WHO)
        consent.may_keep(await self._store.people(uid), who)
        await self._record(OPEN_TOOL, "opened", uid, who, strict=True)  # no audit, no door
        self._close_old()
        for h in [h for h, d in self._doors.items() if (d.uid, d.who) == (uid, who)]:
            del self._doors[h]  # a new open closes the last door for the same skin
        while len(self._doors) >= DOORS_MAX:
            oldest = min(self._doors, key=lambda h: self._doors[h].until)
            del self._doors[oldest]
        key = secrets.token_urlsafe(KEY_BYTES)
        self._doors[_hash(key)] = _Door(uid, who, self._now() + self._life)
        return key

    def _through(self, uid: str, who: str, key: str) -> None:
        door = self._doors.get(_hash(key)) if isinstance(key, str) and key else None
        if door is None or (door.uid, door.who) != (uid, who):
            raise Refused(OPEN_FIRST)
        if door.until <= self._now():
            self._close_old()
            raise Refused(CLOSED)

    # ---- behind the door -----------------------------------------------------------------------
    async def list(self, uid: str, who: str, token: str) -> list[SkinResult]:
        self._through(uid, who, token)
        return await self._store.skin(uid, who)

    async def keep(self, uid: str, who: str, token: str, raw: Mapping[str, Any]) -> SkinResult:
        self._through(uid, who, token)
        if not isinstance(raw, Mapping) or not set(raw) <= KEEP_KEYS:
            raise Refused(NOT_KEPT)  # R10 review: never dropped quietly, as a reading's
        consent.may_keep(await self._store.people(uid), who)  # their yes, again
        try:
            result = skin_of(who, raw.get("tally"), self._now().isoformat())
        except Dropped:
            raise Refused(NOT_KEPT) from None
        kept = await self._store.keep_skin(uid, result)
        await self._record(KEEP_TOOL, "kept", uid, who, strict=False)
        return kept

    async def delete(self, uid: str, who: str, token: str, sid: str) -> bool:
        """R10 I1 (D's history line): one result, only through an open door; audited."""
        self._through(uid, who, token)
        gone = await self._store.delete_skin(uid, who, sid)
        if gone:
            await self._record(DELETE_TOOL, "deleted", uid, who, strict=False)
        return gone

    # ---- the audit -----------------------------------------------------------------------------
    async def _record(self, tool: str, outcome: str, uid: str, who: str, *, strict: bool) -> None:
        """When (the entry's own time) and whose skin, as the store's keyed reference that only
        the `care` key can tell (v10.0.1, G121: never "me" or a person's id in clear): never a
        number, never the key. An open is written BEFORE the door opens (strict: no audit, no
        door); a keep after it is kept (an outage is logged loudly, never turned into an error
        for what already happened)."""
        try:  # v10.0.1 (G121): whose is the keyed reference, in the hashed arguments only
            ref = self._store.skin_ref(uid, who)
            await self._audit.append(
                agent=AGENT, tool=tool, risk=ActionRisk.READ_ONLY, outcome=outcome,
                args={"user": uid, "ref": ref}, detail=f"skin tracking {outcome}",
            )  # fmt: skip
        except Exception as exc:  # noqa: BLE001 - the class in the log, plain words to him
            log.error("CARE SKIN AUDIT NOT WRITTEN", extra={"error": type(exc).__name__})
            if strict:
                raise CareUnavailable() from None


__all__ = [
    "CLOSED",
    "DELETE_TOOL",
    "DOORS_MAX",
    "KEEP_TOOL",
    "NOT_KEPT",
    "OPEN_FIRST",
    "OPEN_TOOL",
    "SkinService",
]
