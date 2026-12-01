# src/jarvis/api/r9_wiring.py
"""R9 on the app: I0's skeleton (docs/plans/r9-kitchen.md v9.0.1 section 7.1, seam S14), completed
at the I1 join (docs/plans/r9-integration/I1-NOTES.md). The builders' parts stay in their own
modules; this one only builds them on `app.state` and joins them to the rest.

- `install_r9_routes(app)`: the kitchen's routes (`api/kitchen_vision.py`, `/v1/kitchen`) and R8's
  429 answer for its write limit. I1 calls it in `api/app.py` beside `install_r8_routes`.
- `wire_r9(app, s, docs, keyring, now)`: `app.state.kitchen_vision`, a `KitchenVisionApp` over the
  sealed stores (`kitchen_meals` under the keyring's `coach` purpose; `kitchen_dishes` and
  `kitchen_products` under `kitchen`), with every builder's port None (each route answers 501
  until I1 wires it); None when `kitchen_vision_enabled` is off. Without a token key the stores
  answer "off" (never in clear).
- `r9_privacy_sources(app)`: Privacy's three rows (Meals you logged; Dishes JARVIS learned;
  Products you scanned). `r9_tools(app)`: the brain's `meals` (R1). `r9_tick_jobs(app)`: the meals'
  sweep past `coach_keep_days`.

Left for I1 (I0-SEAMS.md): `join_r9` wires A's `MealService`, `DishLibrary`, `PlateFile` and
`DishAsk` (over R11.1's eyes), B's `PantryStock`, `StockLine` (into R11's `KitchenBrief`, its
`stock=`), receipts' item lines and `ExpiryNudger` (on the helpers' clock), D's `GroupKey`, and
R11's `KitchenStore` (the kitchen part's own), then registers the rows, the tool (and empties the
skill register's `planned`) and the sweep. Nothing here makes a network call.
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import datetime

from fastapi import FastAPI

from jarvis.api.coach import WriteLimited, limited_answer
from jarvis.api.kitchen_vision import KitchenVisionApp
from jarvis.api.kitchen_vision import router as kitchen_router
from jarvis.config import Settings
from jarvis.keyring import Keyring
from jarvis.logging import get_logger
from jarvis.meals.privacy import meals_privacy
from jarvis.meals.store import DishStore, MealStore, ProductStore
from jarvis.meals.tools import meals_tool
from jarvis.privacy.sources import CallbackSource
from jarvis.storage.docs import Docs
from jarvis.tools.base import Tool

log = get_logger(__name__)

ROUTERS = (kitchen_router,)
SWEEP_JOB = "meals_sweep"
SWEEP_BUDGET_S = 20.0


def install_r9_routes(app: FastAPI) -> None:
    for router in ROUTERS:
        app.include_router(router)
    app.add_exception_handler(WriteLimited, limited_answer)  # R8's 429 {error, detail}


def wire_r9(
    app: FastAPI,
    s: Settings,
    docs: Docs,
    keyring: Keyring | None,
    now: Callable[[], datetime],
) -> KitchenVisionApp | None:
    if not s.kitchen_vision_enabled:
        app.state.kitchen_vision = None
        return None
    prefix, tz = s.firestore_prefix, s.user_timezone
    kitchen = KitchenVisionApp(
        meals=MealStore(docs, keyring, prefix=prefix, now=now, tz=tz, keep_days=s.coach_keep_days),
        dishes=DishStore(docs, keyring, prefix=prefix, now=now),
        products=ProductStore(docs, keyring, prefix=prefix, now=now),
        ask_enabled=s.kitchen_ask_enabled,
        tz=tz,
        now=now,
    )
    app.state.kitchen_vision = kitchen
    return kitchen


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
    "ROUTERS",
    "SWEEP_JOB",
    "MealSweep",
    "install_r9_routes",
    "r9_privacy_sources",
    "r9_tick_jobs",
    "r9_tools",
    "wire_r9",
]
