# src/jarvis/helpers/nudges/expiry.py
"""R9 I0 stub, builder B's from then on (docs/plans/r9-kitchen.md v9.0.1 D8, row 176; S13): the
expiry nudge, kind `nudge_expiry` (`KIND`), OFF until he switches it on in Helpers -> Nudges.

`ExpiryNudger.tick(uid, now)` runs on the helpers' 5-minute clock: inside his nudge window, at most
`EXPIRY_PER_DAY` (1) a day, and only when `StockRules.warnings` names something to use soon, it
sends one fixed sentence through Part C's nudge service and the helpers' gate (his caps, snooze and
stop apply): "Use soon: <his pantry names>." True when it reached him. Never a judgement that food
is safe to eat.

I0: `tick` raises `NotBuilt` (nothing is sent; the kind is off by default anyway).
"""

from __future__ import annotations

from datetime import datetime

from jarvis.helpers.kinds import EXPIRY_PER_DAY, NudgeKind
from jarvis.helpers.kitchen.store import KitchenStore
from jarvis.helpers.nudges.service import NudgeService
from jarvis.meals.ports import NotBuilt, StockRules

KIND: NudgeKind = "nudge_expiry"


class ExpiryNudger:
    def __init__(self, svc: NudgeService, kitchen: KitchenStore, rules: StockRules) -> None:
        self._svc, self._kitchen, self._rules = svc, kitchen, rules

    async def tick(self, uid: str, now: datetime) -> bool:
        raise NotBuilt()


__all__ = ["EXPIRY_PER_DAY", "KIND", "ExpiryNudger"]
