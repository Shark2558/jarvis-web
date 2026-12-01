# src/jarvis/api/r9_wiring.py
"""R9 on the app: I0's skeleton (docs/plans/r9-kitchen.md v9.0.2 section 7.1, seam S14), completed
at the I1 join (docs/plans/r9-integration/I1-NOTES.md). The builders' parts stay in their own
modules; this one only builds them on `app.state` and joins them to the rest.

- `install_r9_routes(app)`: the kitchen's routes (`api/kitchen_vision.py`, `/v1/kitchen`) and R8's
  429 answer for its write limit (`api/app.py`, beside `install_r8_routes`).
- `wire_r9(app, s, docs, keyring, now, *, audit=None)`: `app.state.kitchen_vision`, a
  `KitchenVisionApp` over the sealed stores (`kitchen_meals` under the keyring's `coach` purpose;
  `kitchen_dishes` and `kitchen_products` under `kitchen`) with every builder's port: A's
  `MealService` (a confirmed meal's values worked out on the server; a meal cooked from a saved
  recipe takes the pantry down once through B's `PantryStock.deduct`), `DishLibrary` and `DishAsk`
  (over R11.1's `BrainEyes`; the brains, billing and No-AI are read late); B's
  `CheckedProductStore` (in place of the plain store), `PantryStock` over R11's `KitchenStore`
  and `ReceiptItems` (the governed path, so only with `audit`); R8's `CoachWaterLog` over the
  nudges part's service for the fill level's glasses (row 250, I1's contract line on S7); A's
  `PlateFile` (with D's `GroupKey`) for the plate guide on `GET /v1/kitchen/meals`. R11's
  kitchen and nudges parts are used when the helpers are on (the same document, the same
  nutrition data); without them the kitchen's own stores stand in and the water log is not built.
  None when `kitchen_vision_enabled` is off. Without a token key the stores answer "off".
- `join_r9(app, s, docs, audit)`: the app's step, after R8's join and before the gateway.
- `r9_clock_jobs(s, parts)`: B's `ExpiryNudger` on the helpers' 5-minute clock (`api/r11_wiring`),
  only with the token key (without it no stock is kept, so there is nothing to use soon).
- `r9_privacy_sources(app)`: Privacy's three rows (Meals you logged; Dishes JARVIS learned;
  Products you scanned). `r9_tools(app)`: the brain's `meals` (R1). `r9_tick_jobs(app)`: the meals'
  sweep past `coach_keep_days`.

D's `GroupKey` has no route of its own: S7 holds no `FoodGroups` port and the phone carries its
own copy of the key (`console-coach-basket.js`), so row 251 needs none; a receipt-only basket mix
would need a contract line (I1-NOTES.md, decisions). It serves `PlateFile` only. B's `StockLine`
goes into R11's `KitchenBrief` in the kitchen part itself (`helpers/kitchen/part.py`). Nothing
here makes a network call.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime
from typing import Any, TypeVar

from fastapi import FastAPI

from jarvis.api.coach import WriteLimited, limited_answer
from jarvis.api.kitchen_vision import KitchenVisionApp
from jarvis.api.kitchen_vision import router as kitchen_router
from jarvis.coach.water import CoachWaterLog
from jarvis.config import Settings
from jarvis.helpers.kinds import PartName
from jarvis.helpers.kitchen.nutrition import Nutrition
from jarvis.helpers.kitchen.part import SERVICE as KITCHEN_SERVICE
from jarvis.helpers.kitchen.receipt_items import ReceiptItems
from jarvis.helpers.kitchen.service import KitchenService
from jarvis.helpers.kitchen.stock import PantryStock
from jarvis.helpers.kitchen.store import KitchenStore, SpendStore
from jarvis.helpers.nudges.expiry import ExpiryNudger
from jarvis.helpers.nudges.service import NudgeService
from jarvis.helpers.ports import HelperPart
from jarvis.keyring import Keyring
from jarvis.logging import get_logger
from jarvis.meals.ask import DishAsk
from jarvis.meals.dishes import DishLibrary, StarterList
from jarvis.meals.groups import GroupKey
from jarvis.meals.plate import PlateFile
from jarvis.meals.privacy import meals_privacy
from jarvis.meals.products import CheckedProductStore
from jarvis.meals.service import MealService
from jarvis.meals.store import DishStore, MealStore
from jarvis.meals.tools import meals_tool
from jarvis.picture.eyes import BrainEyes
from jarvis.privacy.sources import CallbackSource
from jarvis.storage.docs import Docs
from jarvis.ticks import FAILED_COUNT
from jarvis.tools.audit import AuditTrail
from jarvis.tools.background import BackgroundReads
from jarvis.tools.base import Tool

log = get_logger(__name__)

ROUTERS = (kitchen_router,)
SWEEP_JOB = "meals_sweep"
SWEEP_BUDGET_S = 20.0
EXPIRY_JOB = "expiry_nudge"
EXPIRY_BUDGET_S = 8.0
NUDGES_SERVICE = "service"  # the nudges part's `NudgeService` (helpers/nudges/part.py)
T = TypeVar("T")
Parts = Mapping[PartName, HelperPart]  # R11's built parts (`app.state.r11_parts`)


def install_r9_routes(app: FastAPI) -> None:
    for router in ROUTERS:
        app.include_router(router)
    app.add_exception_handler(WriteLimited, limited_answer)  # R8's 429 {error, detail}


def _service(parts: Parts, part: PartName, key: str, kind: type[T]) -> T | None:
    """An R11 part's service (None when the helpers are off or the part failed to build)."""
    found = parts.get(part)
    got = found.services.get(key) if found is not None else None
    return got if isinstance(got, kind) else None


def _parts(app: FastAPI) -> Parts:
    return getattr(app.state, "r11_parts", None) or {}


def _late(app: FastAPI, name: str) -> Callable[[], Any]:
    return lambda: getattr(app.state, name, None)


def _reads(app: FastAPI, audit: AuditTrail | None, now: Callable[[], datetime]) -> Any:
    """The gateway's governed path for the receipts' read (read late); none without the audit."""
    if audit is None:
        return None
    return BackgroundReads(_late(app, "gateway"), audit=audit, now=now)


def _ask(app: FastAPI, s: Settings, starters: StarterList) -> DishAsk:
    brains, billing = _late(app, "brains"), _late(app, "billing")
    eyes = BrainEyes(brains=brains, billing=billing, mode=_late(app, "brain_mode"))
    return DishAsk(eyes, brains=brains, billing=billing, starters=starters, rate=s.usd_inr_rate)


def wire_r9(
    app: FastAPI,
    s: Settings,
    docs: Docs,
    keyring: Keyring | None,
    now: Callable[[], datetime],
    *,
    audit: AuditTrail | None = None,
) -> KitchenVisionApp | None:
    if not s.kitchen_vision_enabled:
        app.state.kitchen_vision = None
        return None
    prefix, tz, parts = s.firestore_prefix, s.user_timezone, _parts(app)
    part = _service(parts, "kitchen", KITCHEN_SERVICE, KitchenService)
    nudges = _service(parts, "nudges", NUDGES_SERVICE, NudgeService)
    kitchen = part.store if part else KitchenStore(docs, keyring, prefix=prefix, now=now)
    spend = part.spend.store if part else SpendStore(docs, keyring, prefix=prefix, now=now, tz=tz)
    meals = MealStore(docs, keyring, prefix=prefix, now=now, tz=tz, keep_days=s.coach_keep_days)
    dishes = DishStore(docs, keyring, prefix=prefix, now=now)
    products = CheckedProductStore(docs, keyring, prefix=prefix, now=now)
    starters, stock = StarterList(), PantryStock()
    nutrition = part.nutrition if part else Nutrition.load()
    receipts = ReceiptItems(
        spend, google=getattr(app.state, "google", None), reads=_reads(app, audit, now),
        kitchen=kitchen, tz=tz,
    )  # fmt: skip
    meal_log = MealService(
        meals, nutrition=nutrition, starters=starters, products=products, kitchen=kitchen,
        stock=stock,
    )  # fmt: skip
    k = KitchenVisionApp(
        meals=meals,
        dishes=dishes,
        products=products,
        kitchen=kitchen,
        log=meal_log,
        suggestions=DishLibrary(dishes, starters),
        stock=stock,
        receipts=receipts,
        ask=_ask(app, s, starters),
        water=CoachWaterLog(nudges) if nudges is not None else None,
        plate=PlateFile(starters=starters, foods=GroupKey()),
        ask_enabled=s.kitchen_ask_enabled,
        tz=tz,
        now=now,
    )
    app.state.kitchen_vision = k
    return k


def join_r9(app: FastAPI, s: Settings, docs: Docs, audit: AuditTrail) -> KitchenVisionApp | None:
    """The app's step: after R11's parts (their kitchen document and nudges) and R8's join, before
    the gateway (the `meals` tool) and Privacy (the three rows)."""
    found = getattr(app.state, "helpers_now", None)
    now: Callable[[], datetime] = found if callable(found) else (lambda: datetime.now(UTC))
    return wire_r9(app, s, docs, Keyring.from_settings(s), now, audit=audit)


# ---- the expiry nudge on the helpers' clock (B, D8, row 176) ------------------------------------
class ExpiryJob:
    """`ExpiryNudger.tick` for each owner every 5 minutes (it sends at most once a day, inside
    his window, only when he switched it on). Counts only: never a pantry name."""

    name = EXPIRY_JOB
    budget_s = EXPIRY_BUDGET_S

    def __init__(self, nudger: ExpiryNudger, now: Callable[[], datetime]) -> None:
        self._nudger, self._now = nudger, now

    async def run(self, owners: Sequence[str]) -> dict[str, int]:
        sent = failed = 0
        for uid in owners:
            try:
                sent += int(await self._nudger.tick(uid, self._now()))
            except Exception as exc:  # noqa: BLE001 - one owner's failure never stops the rest
                failed += 1
                log.warning("expiry nudge failed", extra={"error": type(exc).__name__})
        return {"sent": sent, FAILED_COUNT: failed}


def r9_clock_jobs(s: Settings, parts: Parts) -> tuple[ExpiryJob, ...]:
    """For `api/r11_wiring` (the helpers' clock): the expiry nudge over the nudges part's service
    and the kitchen part's document, only with the token key and the kitchen coaches on."""
    if not s.kitchen_vision_enabled:
        return ()
    nudges = _service(parts, "nudges", NUDGES_SERVICE, NudgeService)
    part = _service(parts, "kitchen", KITCHEN_SERVICE, KitchenService)
    if nudges is None or part is None or not part.store.sealed:
        return ()
    return (ExpiryJob(ExpiryNudger(nudges, part.store, PantryStock()), nudges.now),)


# ---- Privacy, the brain's tool, the sweep -------------------------------------------------------
def _wired(app: FastAPI) -> KitchenVisionApp | None:
    found = getattr(app.state, "kitchen_vision", None)
    return found if isinstance(found, KitchenVisionApp) else None


def r9_privacy_sources(app: FastAPI) -> tuple[CallbackSource, ...]:
    k = _wired(app)
    return meals_privacy(k.meals, k.dishes, k.products) if k is not None else ()


def r9_tools(app: FastAPI) -> list[Tool]:
    k = _wired(app)
    return [meals_tool(k.meals)] if k is not None else []


class MealSweep:
    """The morning tick's sweep: meals older than `coach_keep_days` go."""

    name = SWEEP_JOB
    budget_s = SWEEP_BUDGET_S

    def __init__(self, store: MealStore) -> None:
        self._store = store

    async def run(self, owners: Sequence[str]) -> dict[str, int]:
        swept = failed = 0
        for uid in owners:
            try:
                swept += await self._store.sweep(uid)
            except Exception as exc:  # noqa: BLE001 - one owner's failure never stops the rest
                failed += 1
                log.warning("meals sweep failed", extra={"error": type(exc).__name__})
        return {"swept": swept, "failed": failed}


def r9_tick_jobs(app: FastAPI) -> tuple[MealSweep, ...]:
    """The sweep, only when meals can be kept (the token key): unsealed, nothing is kept."""
    k = _wired(app)
    return (MealSweep(k.meals),) if k is not None and k.meals.sealed else ()


__all__ = [
    "EXPIRY_JOB",
    "ROUTERS",
    "SWEEP_JOB",
    "ExpiryJob",
    "MealSweep",
    "install_r9_routes",
    "join_r9",
    "r9_clock_jobs",
    "r9_privacy_sources",
    "r9_tick_jobs",
    "r9_tools",
    "wire_r9",
]
