# src/jarvis/helpers/kitchen/receipt_items.py
"""R9 builder B (docs/plans/r9-kitchen.md v9.0.1 section 4.5, D12, row 175; port
`jarvis.meals.ports.ReceiptLines`): the item names of his last 7 days of grocery receipts, offered
in the Kitchen pane as UNTICKED proposals. Nothing is kept: no list, no name, no count; what he
ticks is added through R11's pantry like anything he types.

`ReceiptItems.proposals(uid)` reads only when every one of R11's own conditions for reading his
receipts holds (`jarvis.helpers.kitchen.spend`), and else offers nothing:
  - the token key is there and he switched receipts on in Helpers -> Kitchen (`spend_scan.on`);
  - the gateway's governed path ALLOWs both "Search and read email" and the Kitchen row
    (`BackgroundReads.allowed(uid, "gmail_search", "spend_month")`, fail closed), with its one
    kind-only audit line around the read (job `grocery_items`);
  - Google is linked (not linked: nothing, said by the audit line's reason word).
Then it lists the fixed merchants' mail of the last `DAYS` days (one page of `PAGE`), reads each
as R11's reader does (a few at a time, inside `BUDGET_S`; a mail that fails is skipped) and keeps,
in memory for this answer only, the item names `receipts.items_of` finds in an authenticated
grocery mail (never a cancelled order's). Names his pantry already has are left out; the rest are
deduplicated by the groceries key, newest mail first, at most `PROPOSALS_MAX`. The log gets class
names only: never a name, a merchant, a count or an amount.
"""

from __future__ import annotations

import asyncio
import time
from collections.abc import Callable, Sequence
from typing import Any

from jarvis.groceries.items import norm_key
from jarvis.helpers.kitchen.receipts import gmail_query, item_lines, items_of
from jarvis.helpers.kitchen.spend import NOT_LINKED, ROW_TOOLS
from jarvis.helpers.kitchen.store import KitchenStore, SpendStore
from jarvis.integrations.google import GoogleAPIError, GoogleConnector, GoogleNotConnected
from jarvis.logging import get_logger
from jarvis.meals.ports import Proposal
from jarvis.tools.background import BackgroundReads
from jarvis.tools.gmail import MESSAGES_URL

log = get_logger(__name__)

JOB = "grocery_items"
DAYS = 7
PAGE = 25
READ_PARALLEL = 4
BUDGET_S = 8.0
PROPOSALS_MAX = 40
_ID_OK = frozenset("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-")


def _ids(listing: Any) -> list[str]:
    rows = listing.get("messages") if isinstance(listing, dict) else None
    ids = [str(x.get("id")) for x in rows or [] if isinstance(x, dict) and x.get("id")]
    return [i for i in dict.fromkeys(ids) if set(i) <= _ID_OK][:PAGE]


class ReceiptItems:
    """`ReceiptLines` over R11's receipt reader, its switch and the governed path."""

    def __init__(
        self,
        spend: SpendStore,
        *,
        google: GoogleConnector | None,
        reads: BackgroundReads | None,
        kitchen: KitchenStore | None = None,
        tz: str = "Asia/Kolkata",
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._spend, self._google, self._reads = spend, google, reads
        self._kitchen, self._tz, self._clock = kitchen, tz, clock

    def item_lines(self, text: str, merchant: str) -> tuple[str, ...]:
        return item_lines(text, merchant)

    async def _may_read(self, uid: str) -> bool:
        if self._google is None or self._reads is None or not self._spend.sealed:
            return False
        if not (await self._spend.scan(uid)).on:
            return False
        return bool(await self._reads.allowed(uid, *ROW_TOOLS, job=JOB))

    async def _mails(self, uid: str) -> list[dict[str, Any]]:
        """The last DAYS days' mails of the fixed merchants, each read in full (or skipped)."""
        assert self._google is not None
        conn, gate, deadline = (
            self._google,
            asyncio.Semaphore(READ_PARALLEL),
            self._clock() + BUDGET_S,
        )
        params = {"q": gmail_query(DAYS), "maxResults": PAGE}
        ids = _ids(await conn.request(uid, "GET", MESSAGES_URL, params=params))

        async def one(mid: str) -> dict[str, Any] | None:
            async with gate:
                if self._clock() >= deadline:
                    return None
                try:
                    got = await conn.request(
                        uid, "GET", f"{MESSAGES_URL}/{mid}", params={"format": "full"}
                    )
                except GoogleAPIError:
                    return None  # one mail that fails never hides the others
            return got if isinstance(got, dict) else None

        return [m for m in await asyncio.gather(*(one(i) for i in ids)) if m is not None]

    async def _pantry(self, uid: str) -> set[str]:
        """His pantry's keys (left out of the proposals), or none when it can't be read."""
        if self._kitchen is None or not self._kitchen.sealed:
            return set()
        try:
            return {norm_key(p) for p in (await self._kitchen.load(uid)).pantry}
        except Exception as exc:  # noqa: BLE001 - the proposals stand without the filter
            log.warning("receipt items: pantry unread", extra={"error": type(exc).__name__})
            return set()

    async def proposals(self, uid: str) -> Sequence[Proposal]:
        if not await self._may_read(uid):
            return ()
        assert self._reads is not None
        try:
            async with self._reads.reading(ROW_TOOLS[0], job=JOB, words=NOT_LINKED):
                mails = await self._mails(uid)
        except GoogleNotConnected:
            return ()
        found = [got for m in mails if (got := items_of(m, tz=self._tz)) is not None]
        found.sort(key=lambda t: t[1], reverse=True)  # newest mail first
        have = await self._pantry(uid)
        out: dict[str, Proposal] = {}
        for merchant, day, names in found:
            for name in names:
                key = norm_key(name)
                if key and key not in have and key not in out:
                    out[key] = Proposal(name=name, merchant=merchant.name, day=day.isoformat())
        log.info("receipt items read", extra={"mails": bool(mails)})
        return tuple(out.values())[:PROPOSALS_MAX]


__all__ = ["DAYS", "JOB", "PROPOSALS_MAX", "ReceiptItems"]
