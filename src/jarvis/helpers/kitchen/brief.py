# src/jarvis/helpers/kitchen/brief.py
"""The kitchen's line in the brief's Helpers section (docs/plans/r11-free-helpers.md D15): on the
1st of the month, last month's grocery total from his receipts, when receipts are on. A fixed
template (the month, the amount, the number of orders); never a merchant's words, never AI input.

R9 I0 seam S13 (docs/plans/r9-kitchen.md v9.0.1 sections 4.5, D8; ADR-68): the hook for row 176's
line. `stock` (R9 builder B's `StockBrief`, `jarvis.helpers.kitchen.stock`) gives one fixed line
every morning ("Running low: ...; use soon: ...") or None; it comes first, before the monthly
grocery total. Without it (I0, or the token key off) the brief is R11's. A stock line that fails is
left out (logged by class name) and never takes the grocery line with it.

R9.1 builder H (docs/plans/r9-1-kitchen-camera.md v9.1.2 D14; a contract line in
docs/plans/r9-1-integration/BUILDER-H.md): `batter` (`BatterLine`) gives "Batter: up 85 % in 9
hours." when a batter session's newest tally ended in the last 12 hours (his own coach results,
`who` "me"), after the stock line; a batter line that fails is left out the same way. A rise is a
measure, never a verdict on the food.
"""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping, Sequence
from datetime import date, tzinfo
from typing import Any, Protocol

from jarvis.coach.home.batter import batter_line
from jarvis.helpers.kitchen.spend import SpendService
from jarvis.logging import get_logger
from jarvis.meals.ports import StockBrief

log = get_logger(__name__)


BATTER_WITHIN_S = 12 * 3600  # D14: a batter session in the last 12 hours


class CoachResults(Protocol):
    """R8's `CoachStore.list` (his kept coach tallies, newest first)."""

    async def list(
        self, uid: str, *, days: int = 7, who: str | None = None
    ) -> list[dict[str, Any]]: ...


class BatterLine:
    """R9.1 (D14): the newest batter tally of the last 12 hours, as one plain line, or None."""

    def __init__(
        self,
        results: CoachResults,
        *,
        now: Callable[[], Any] | None = None,
        within_s: int = BATTER_WITHIN_S,
    ) -> None:
        self._results = results
        self._now = now
        self._within = within_s

    def _epoch(self) -> float:
        if self._now is None:
            return time.time()
        got = self._now()
        return float(got.timestamp()) if hasattr(got, "timestamp") else float(got)

    async def line(self, uid: str, day: date) -> str | None:
        items = await self._results.list(uid, days=2, who="me")
        since = self._epoch() - self._within
        for item in items:  # newest first
            tally = item.get("tally") if isinstance(item, Mapping) else None
            if item.get("use") != "batter" or not isinstance(tally, Mapping):
                continue
            ended, rise, hours = tally.get("ended_at"), tally.get("rise"), tally.get("hours")
            if not isinstance(ended, int) or not isinstance(rise, int):
                continue
            if ended < since:
                return None
            return batter_line(rise, float(hours) if isinstance(hours, int | float) else 0.0)
        return None


class KitchenBrief:
    name = "kitchen"

    def __init__(
        self,
        spend: SpendService,
        *,
        stock: StockBrief | None = None,
        batter: StockBrief | None = None,
    ) -> None:
        self._spend = spend
        self._stock = stock
        self._batter = batter  # R9.1 (D14): "Batter: up 85 % in 9 hours."

    async def _one(self, port: StockBrief | None, uid: str, day: date, what: str) -> list[str]:
        if port is None:
            return []
        try:
            line = await port.line(uid, day)
        except Exception as exc:  # noqa: BLE001 - one line left out, never the brief
            log.warning(f"the kitchen's {what} line failed", extra={"error": type(exc).__name__})
            return []
        return [line] if line else []

    async def _stock_line(self, uid: str, day: date) -> list[str]:
        return await self._one(self._stock, uid, day, "stock")

    async def lines(self, uid: str, tz: tzinfo, day: date) -> Sequence[str]:
        out = [
            *(await self._stock_line(uid, day)),
            *(await self._one(self._batter, uid, day, "batter")),
        ]
        if day.day != 1 or not self._spend.store.sealed:
            return out
        prev = date(day.year - 1, 12, 1) if day.month == 1 else date(day.year, day.month - 1, 1)
        got = await self._spend.month(uid, prev.strftime("%Y-%m"))
        if "total" not in got:
            return out
        n = int(got["orders"])
        return [
            *out,
            f"Groceries in {got['label']}: about {got['total']} from {n} "
            f"order{'s' if n != 1 else ''} (your e-mailed receipts).",
        ]


__all__ = ["BATTER_WITHIN_S", "BatterLine", "CoachResults", "KitchenBrief"]
