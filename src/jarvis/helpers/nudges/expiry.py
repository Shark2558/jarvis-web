# src/jarvis/helpers/nudges/expiry.py
"""R9 builder B (docs/plans/r9-kitchen.md v9.0.1 D8, row 176; S13): the expiry nudge, kind
`nudge_expiry` (`KIND`), OFF until he switches it on in Helpers -> Nudges ("Use soon").

`ExpiryNudger.tick(uid, now)` runs on the helpers' 5-minute clock. It sends only when:
- he switched it on and `now` is inside its window, on one of its days (`in_window`);
- his kitchen can be read (the token key; a kitchen that can't be read sends nothing) and
  `StockRules.warnings` names something to use soon (running low alone is the brief's line);
- this day's claim is free: `NudgeService.deliver` claims `nudge_expiry@<day>`, so at most
  `EXPIRY_PER_DAY` (1) a day, and the helpers' gate then applies his caps, snooze and stop.
The message is one fixed sentence, "Use soon: <his pantry names>." (at most four, then "and N
more"), never a judgement that food is safe to eat. The log gets the outcome word only: never a
pantry name or a date. True when it reached him.
"""

from __future__ import annotations

from datetime import datetime

from jarvis.helpers.kinds import EXPIRY_PER_DAY, NudgeKind
from jarvis.helpers.kitchen.stock import stock_line
from jarvis.helpers.kitchen.store import KitchenStore
from jarvis.helpers.nudges.schedule import in_window
from jarvis.helpers.nudges.service import NudgeService, Plan, fixed
from jarvis.logging import get_logger
from jarvis.meals.ports import StockRules, StockWarnings
from jarvis.meals.words import USE_SOON

log = get_logger(__name__)

KIND: NudgeKind = "nudge_expiry"
TEXT = USE_SOON  # the sentence's fixed start: "Use soon: milk, curd."
_DELIVERED = frozenset({"rang", "silent"})


class ExpiryNudger:
    def __init__(self, svc: NudgeService, kitchen: KitchenStore, rules: StockRules) -> None:
        self._svc, self._kitchen, self._rules = svc, kitchen, rules

    async def _soon(self, uid: str, now: datetime) -> str | None:
        """The sentence for what to use soon today, or None (nothing, or no readable kitchen)."""
        if not self._kitchen.sealed:
            return None
        try:
            kitchen = await self._kitchen.load(uid)
        except Exception as exc:  # noqa: BLE001 - no nudge rather than a failed tick
            log.warning("expiry nudge: kitchen unread", extra={"error": type(exc).__name__})
            return None
        soon = self._rules.warnings(kitchen, self._svc.day_of(now)).soon
        return stock_line(StockWarnings(soon=soon)) if soon else None

    async def tick(self, uid: str, now: datetime) -> bool:
        svc = self._svc
        n = (await svc.settings(uid)).nudge(KIND)
        if not n.on or not in_window(n, now, svc.zone):
            return False
        text = await self._soon(uid, now)
        if text is None:
            return False
        plan = Plan(KIND, f"{KIND}@{svc.day_of(now).isoformat()}", now, fixed(text))
        outcome = await svc.deliver(uid, plan)
        log.info("expiry nudge", extra={"outcome": outcome.split(":", 1)[0]})
        return outcome in _DELIVERED


__all__ = ["EXPIRY_PER_DAY", "KIND", "TEXT", "ExpiryNudger"]
