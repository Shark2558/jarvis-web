# src/jarvis/api/r10_wiring.py
"""R10 I0 seam S9 (docs/plans/r10-care.md v10.0.1 4.5, 4.9, 7.1; I0, then I1): Care's wiring.

- `install_r10_routes(app)`: `/v1/care` (api/care.py) mounted when the app is built, so the Book's
  route facts are the app's; every route answers 404 `care_off` until `join_r10` wires it.
- `wire_r10(app, s, docs, keyring, now)`: with `care_enabled`, the sealed store (`care`) on
  `app.state.care` (`CareApp`), its readings' days from `care_keep_days`; the builders' ports stay
  None (501 `not_built`) until R10's I1 join fills them (A: People, Readings, Bands; B: Checklist;
  C: Skin, MaskGate).
- `join_r10(app, s, docs, audit)`: the app's step after R9.1's join. R10 I1 fills the builders'
  ports (`join_ports`): A's `People` (a Faces link fills in a name only when Faces is wired),
  `Readings` (B's refusals and C's D10 gate inside) and the NHS's `Bands`; B's CDC `Checklist`;
  C's skin door over the app's own audit chain and `MaskGate` (`MASK_LIVE`).
- `r10_privacy_sources(app)`: Privacy's three Care rows, registered after R9.1's.
- `r10_tick_jobs(app)`: `care_sweep`, the morning tick's job after R9's `meals_sweep` (readings
  and skin past his keep days), only when Care can keep anything (the token key).

Care is on the console only: nothing here registers an AI tool, a Telegram line, a brief line, a
push or a nudge (ADR-75).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence
from datetime import UTC, datetime

from fastapi import FastAPI

from jarvis.api.care import CareApp
from jarvis.api.care import router as care_router
from jarvis.coach.care.falls import FallChecklist
from jarvis.coach.care.nebuliser import MaskGateService
from jarvis.coach.care.people import CarePeopleService, FacesNames
from jarvis.coach.care.privacy import care_privacy
from jarvis.coach.care.readings import ReadingsService
from jarvis.coach.care.skin import SkinService
from jarvis.coach.care.store import CareStore
from jarvis.coach.care.thermo import NhsBands
from jarvis.config import Settings
from jarvis.faces.store import FacesStore
from jarvis.keyring import Keyring
from jarvis.logging import get_logger
from jarvis.privacy.sources import CallbackSource
from jarvis.storage.docs import Docs
from jarvis.tools.audit import AuditTrail

log = get_logger(__name__)

ROUTERS = (care_router,)
SWEEP_JOB = "care_sweep"
SWEEP_BUDGET_S = 30.0


def install_r10_routes(app: FastAPI) -> None:
    for router in ROUTERS:
        app.include_router(router)


def wire_r10(
    app: FastAPI,
    s: Settings,
    docs: Docs,
    keyring: Keyring | None,
    now: Callable[[], datetime],
) -> CareApp | None:
    if not s.care_enabled:
        app.state.care = None
        return None
    store = CareStore(docs, keyring, prefix=s.firestore_prefix, now=now, keep_days=s.care_keep_days)
    app.state.care = found = CareApp(store=store)
    return found


def join_ports(
    app: FastAPI,
    care: CareApp,
    s: Settings,
    docs: Docs,
    ring: Keyring | None,
    audit: AuditTrail,
    now: Callable[[], datetime],
) -> CareApp:
    """R10 I1: the builders' services into `CareApp`'s ports (each route answers for real)."""
    store = care.store
    faces = (
        FacesNames(FacesStore(docs, ring, prefix=s.firestore_prefix))
        if ring is not None and getattr(app.state, "faces", None) is not None
        else None  # without Faces a link is refused in plain words
    )
    mask = MaskGateService()
    care.people = CarePeopleService(store, now=now, faces=faces)
    care.readings = ReadingsService(store, now=now, mask=mask)
    care.bands = NhsBands()
    care.checklist = FallChecklist()
    care.skin = SkinService(store, audit=audit, now=now)
    care.mask = mask
    return care


def join_r10(app: FastAPI, s: Settings, docs: Docs, audit: AuditTrail) -> CareApp | None:
    """The app's step (after R9.1's join): `wire_r10`, then the builders' ports (R10 I1)."""
    found = getattr(app.state, "helpers_now", None)
    now: Callable[[], datetime] = found if callable(found) else (lambda: datetime.now(UTC))
    ring = Keyring.from_settings(s)
    care = wire_r10(app, s, docs, ring, now)
    return join_ports(app, care, s, docs, ring, audit, now) if care is not None else None


def _wired(app: FastAPI) -> CareApp | None:
    found = getattr(app.state, "care", None)
    return found if isinstance(found, CareApp) else None


def r10_privacy_sources(app: FastAPI) -> tuple[CallbackSource, ...]:
    """The three Care rows (Health and fitness), or none with Care off."""
    care = _wired(app)
    return care_privacy(care.store) if care is not None else ()


class CareSweep:
    """The morning tick's sweep: readings and skin past his keep days go."""

    name = SWEEP_JOB
    budget_s = SWEEP_BUDGET_S

    def __init__(self, store: CareStore) -> None:
        self._store = store

    async def run(self, owners: Sequence[str]) -> dict[str, int]:
        swept = failed = 0
        for uid in owners:
            try:
                swept += await self._store.sweep(uid)
            except Exception as exc:  # noqa: BLE001 - one owner's failure never stops the rest
                failed += 1
                log.warning("care sweep failed", extra={"error": type(exc).__name__})
        return {"swept": swept, "failed": failed}


def r10_tick_jobs(app: FastAPI) -> tuple[CareSweep, ...]:
    """The sweep, only when Care can keep anything (the token key)."""
    care = _wired(app)
    return (CareSweep(care.store),) if care is not None and care.store.sealed else ()


__all__ = [
    "ROUTERS",
    "SWEEP_JOB",
    "CareSweep",
    "install_r10_routes",
    "join_ports",
    "join_r10",
    "r10_privacy_sources",
    "r10_tick_jobs",
    "wire_r10",
]
