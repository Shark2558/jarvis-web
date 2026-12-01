# src/jarvis/helpers/kitchen/brief.py
"""The kitchen's line in the brief's Helpers section (docs/plans/r11-free-helpers.md D15): on the
1st of the month, last month's grocery total from his receipts, when receipts are on. A fixed
template (the month, the amount, the number of orders); never a merchant's words, never AI input.

R9 I0 seam S13 (docs/plans/r9-kitchen.md v9.0.1 sections 4.5, D8; ADR-68): the hook for row 176's
line. `stock` (R9 builder B's `StockBrief`, `jarvis.helpers.kitchen.stock`) gives one fixed line
every morning ("Running low: ...; use soon: ...") or None; it comes first, before the monthly
grocery total. Without it (I0, or the token key off) the brief is R11's. A stock line that fails is
left out (logged by class name) and never takes the grocery line with it.
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import date, tzinfo

from jarvis.helpers.kitchen.spend import SpendService
from jarvis.logging import get_logger
from jarvis.meals.ports import StockBrief

log = get_logger(__name__)


class KitchenBrief:
    name = "kitchen"

    def __init__(self, spend: SpendService, *, stock: StockBrief | None = None) -> None:
        self._spend = spend
        self._stock = stock

    async def _stock_line(self, uid: str, day: date) -> list[str]:
        if self._stock is None:
            return []
        try:
            line = await self._stock.line(uid, day)
        except Exception as exc:  # noqa: BLE001 - one line left out, never the brief
            log.warning("the kitchen's stock line failed", extra={"error": type(exc).__name__})
            return []
        return [line] if line else []

    async def lines(self, uid: str, tz: tzinfo, day: date) -> Sequence[str]:
        out = await self._stock_line(uid, day)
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


__all__ = ["KitchenBrief"]
