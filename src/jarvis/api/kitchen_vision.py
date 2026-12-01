# src/jarvis/api/kitchen_vision.py
"""R9 I0 seam S7 (docs/plans/r9-kitchen.md v9.0.1 sections 4.4, 4.5, 4.6, D4, D12; ADR-66, ADR-67):
the kitchen's routes. Owner-only (`require_auth` + `current_user`), `no-store`, JSON object bodies
of at most 64 KB, every write spending from the owner's bucket (R8's `write_limit`). Errors are
`{error, detail}` in plain words, never library text.

    GET    /v1/kitchen/meals?days=        his meals, newest first (1..keep_days; today is 1), and
                                          the plate guide's `reference` {shares, source, url}
                                          (A's `PlateTable`, ICMR-NIN; I1's line on S7) or null
    POST   /v1/kitchen/meals              a meal he CONFIRMED (A's `MealLog`: values, the stock)
    DELETE /v1/kitchen/meals/{id}         one meal
    GET    /v1/kitchen/dishes             the dish library's pages (the phone suggests from them)
    PUT    /v1/kitchen/dishes             {name, print: {v, model}, link?}: a confirmed photo's
                                          fingerprint joins its dish (never the photo)
    DELETE /v1/kitchen/dishes/{name}      one dish and its fingerprints
    GET    /v1/kitchen/products           his scanned products and his containers
    PUT    /v1/kitchen/products           a product he confirmed (the same barcode is replaced)
    DELETE /v1/kitchen/products/{id}      one product
    PUT    /v1/kitchen/containers/{slot}  a container's size and calibration (row 250), 1..10
    DELETE /v1/kitchen/containers/{slot}
    GET    /v1/kitchen/stock              the pantry's stock and its warnings (B's `StockRules`)
    PUT    /v1/kitchen/stock              {name, level?, grams?, best_before?} (B's `StockRules`)
    GET    /v1/kitchen/proposals          receipts' unticked item lines, 7 days (B, D12)
    POST   /v1/kitchen/water              one glass he confirmed from the fill level (row 250) into
                                          R8's water log (`WaterLog`): {undo} for ten minutes
    DELETE /v1/kitchen/water/{undo}       that glass off again, once (I1's contract line on S7)
    GET    /v1/kitchen/ask?kind=          the paid check's ₹ card: words, price, a one-use token
    POST   /v1/kitchen/ask?kind=&token=   the paid dish check (A's `PaidLook`, D4): the body is one
                                          JPEG he just took (`image/jpeg`, <= `ASK_MAX`), `kind`
                                          `dish` or `gasket`; the photo is never stored anywhere

`app.state.kitchen_vision` is a `KitchenVisionApp` (wired by `api/r9_wiring.py` at I1); without it
every route answers 404 `kitchen_off`. A route whose builder's port is not wired answers 501
`not_built` ("That isn't built yet."), never a made-up answer; the paid check answers 404 `ask_off`
when the owner switched it off (`kitchen_ask_enabled`, D4) and 409 `cant_look` with R11.1's words
when No-AI is on, the monthly limit is reached or no seeing brain is set. Every route reaches its
builder through a port (`jarvis.meals.ports`): no builder edits this file after I0.
"""

from __future__ import annotations

import json
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from jarvis.api.auth import require_auth
from jarvis.api.body import BodyTooLarge, read_capped
from jarvis.api.coach import write_limit
from jarvis.api.identity import current_user
from jarvis.coach.ports import WaterLog
from jarvis.helpers.kitchen.store import KitchenOff, KitchenStore, KitchenUnavailable
from jarvis.helpers.nudges.store import WellbeingOff
from jarvis.logging import get_logger
from jarvis.meals.models import Fingerprint
from jarvis.meals.ports import (
    DishSuggestions,
    MealLog,
    NotBuilt,
    PaidLook,
    PlateTable,
    ReceiptLines,
    StockRules,
)
from jarvis.meals.products import ProductRefused
from jarvis.meals.store import (
    KEEP_DAYS_RANGE,
    DishStore,
    LibraryFull,
    MealDayFull,
    MealsOff,
    MealStore,
    MealsUnavailable,
    ProductStore,
    TooLarge,
)
from jarvis.notify.quiet import local
from jarvis.picture.eyes import CantLook

log = get_logger(__name__)

PREFIX = "/v1/kitchen"
BODY_MAX = 64 * 1024
ASK_MAX = 1024 * 1024  # D4: one JPEG re-encoded on the phone at 1,024 px
NO_STORE = {"Cache-Control": "no-store"}
OFF = {"error": "kitchen_off", "detail": "The kitchen's camera coaches aren't set up here."}
ASK_OFF = {"error": "ask_off", "detail": "The paid dish check is switched off."}
NOT_BUILT = "That isn't built yet."
UNAVAILABLE = "Your kitchen records couldn't be read just now, Sir."
WRITES_PER_MINUTE = 60

router = APIRouter(
    prefix=PREFIX,
    dependencies=[Depends(require_auth), Depends(write_limit("kitchen", WRITES_PER_MINUTE))],
)


@dataclass
class KitchenVisionApp:
    """The stores (I0) and the builders' ports (None until I1 wires them)."""

    meals: MealStore
    dishes: DishStore
    products: ProductStore
    kitchen: KitchenStore | None = None  # R11's document, for the stock
    log: MealLog | None = None  # A
    suggestions: DishSuggestions | None = None  # A (I0: the dish store itself)
    stock: StockRules | None = None  # B
    receipts: ReceiptLines | None = None  # B
    ask: PaidLook | None = None  # A
    water: WaterLog | None = None  # I1: R8's water log, for the fill level's glasses (row 250)
    plate: PlateTable | None = None  # I1: A's plate guide (ICMR-NIN), for Helpers -> Kitchen
    ask_enabled: bool = True  # `kitchen_ask_enabled` (D4)
    tz: str = "Asia/Kolkata"
    now: Callable[[], datetime] = field(default=lambda: datetime.now(UTC))

    @property
    def library(self) -> DishSuggestions:
        return self.suggestions if self.suggestions is not None else self.dishes


def _reference(a: KitchenVisionApp) -> dict[str, Any] | None:
    """The plate guide's shares, its publication's own name and its address (public data)."""
    ref = a.plate.reference() if a.plate is not None else None
    if ref is None:
        return None
    return {"shares": dict(ref.shares), "source": ref.source, "url": ref.url}


def _answer(status: int, body: dict[str, Any]) -> JSONResponse:
    return JSONResponse(status_code=status, content=body, headers=NO_STORE)


def _not_built() -> JSONResponse:
    return _answer(501, {"error": "not_built", "detail": NOT_BUILT})


def _app(request: Request) -> KitchenVisionApp | None:
    found = getattr(request.app.state, "kitchen_vision", None)
    return found if isinstance(found, KitchenVisionApp) else None


async def _body(request: Request, limit: int = BODY_MAX) -> dict[str, Any]:
    raw = await read_capped(request, limit, too_large=lambda: BodyTooLarge(limit))
    data = json.loads(raw or b"null")
    if not isinstance(data, dict):
        raise ValueError("a JSON object")
    return data


Work = Callable[[KitchenVisionApp], Awaitable[JSONResponse]]


async def _do(request: Request, work: Work) -> JSONResponse:
    app = _app(request)
    if app is None:
        return _answer(404, OFF)
    try:
        return await work(app)
    except (MealsOff, KitchenOff, WellbeingOff) as exc:
        return _answer(409, {"error": "not_sealed", "detail": str(exc)})
    except (MealDayFull, LibraryFull, TooLarge) as exc:
        return _answer(409, {"error": "full", "detail": str(exc)})
    except (MealsUnavailable, KitchenUnavailable) as exc:
        return _answer(503, {"error": "unavailable", "detail": str(exc)})
    except NotBuilt:  # an I0 stub wired before its builder's part arrived
        return _not_built()
    except CantLook as exc:  # R11.1's refusal: No-AI, the monthly limit, no seeing brain
        return _answer(409, {"error": "cant_look", "detail": str(exc)})
    except ProductRefused as exc:  # I1: the label rules' own words (B), so he knows what to fix
        return _answer(422, {"error": "bad_request", "detail": str(exc)})
    except BodyTooLarge:
        raise
    except (ValueError, ValidationError):
        return _answer(
            422, {"error": "bad_request", "detail": "That request isn't one JARVIS takes."}
        )
    except Exception as exc:  # noqa: BLE001 - plain words, the class in the log
        log.warning("kitchen route failed", extra={"error": type(exc).__name__})
        return _answer(503, {"error": "unavailable", "detail": UNAVAILABLE})


# ---- meals ---------------------------------------------------------------------------------------
@router.get("/meals", response_model=None)
async def kitchen_meals(
    request: Request,
    days: int = Query(default=1, ge=1, le=KEEP_DAYS_RANGE[1]),
    uid: str = Depends(current_user),
) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        meals = await a.meals.list(uid, days=days)
        return _answer(200, {"sealed": a.meals.sealed, "keep_days": a.meals.keep_days,
                             "meals": [m.model_dump(mode="json") for m in meals],
                             "reference": _reference(a)})  # fmt: skip

    return await _do(request, work)


@router.post("/meals", response_model=None)
async def kitchen_meal_log(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        if a.log is None:
            return _not_built()
        meal = await a.log.log(uid, await _body(request))
        return _answer(201, {"meal": meal.model_dump(mode="json")})

    return await _do(request, work)


@router.delete("/meals/{mid}", response_model=None)
async def kitchen_meal_forget(
    request: Request, mid: str, uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        gone = await a.meals.delete(uid, mid)
        return _answer(200 if gone else 404, {"deleted": gone})

    return await _do(request, work)


# ---- the dish library ----------------------------------------------------------------------------
@router.get("/dishes", response_model=None)
async def kitchen_dishes(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        pages = await a.library.pages(uid)
        return _answer(200, {"pages": [p.model_dump(mode="json") for p in pages]})

    return await _do(request, work)


@router.put("/dishes", response_model=None)
async def kitchen_dish_learn(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        body = await _body(request)
        print_ = Fingerprint.model_validate(body.get("print"))
        link = body.get("link")
        if link is not None and not isinstance(link, str):
            raise ValueError("link")
        dish = await a.library.learn(uid, str(body.get("name", "")), print_, link)
        return _answer(200, {"dish": {"name": dish.name, "link": dish.link,
                                      "prints": len(dish.prints)}})  # fmt: skip

    return await _do(request, work)


@router.delete("/dishes/{name}", response_model=None)
async def kitchen_dish_forget(
    request: Request, name: str, uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        gone = await a.library.forget(uid, name[:120])
        return _answer(200 if gone else 404, {"deleted": gone})

    return await _do(request, work)


# ---- products and containers ---------------------------------------------------------------------
@router.get("/products", response_model=None)
async def kitchen_products(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        return _answer(200, {"sealed": a.products.sealed, **await a.products.export(uid)})

    return await _do(request, work)


@router.put("/products", response_model=None)
async def kitchen_product_put(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        kept = await a.products.put(uid, await _body(request))
        return _answer(200, {"product": kept.model_dump(mode="json")})

    return await _do(request, work)


@router.delete("/products/{pid}", response_model=None)
async def kitchen_product_forget(
    request: Request, pid: str, uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        gone = await a.products.delete(uid, pid)
        return _answer(200 if gone else 404, {"deleted": gone})

    return await _do(request, work)


@router.put("/containers/{slot}", response_model=None)
async def kitchen_container_put(
    request: Request, slot: int, uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        kept = await a.products.put_container(uid, {**await _body(request), "slot": slot})
        return _answer(200, {"container": kept.model_dump(mode="json")})

    return await _do(request, work)


@router.delete("/containers/{slot}", response_model=None)
async def kitchen_container_forget(
    request: Request, slot: int, uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        gone = await a.products.delete_container(uid, slot)
        return _answer(200 if gone else 404, {"deleted": gone})

    return await _do(request, work)


# ---- the pantry's stock, the receipts' proposals (B) ---------------------------------------------
@router.get("/stock", response_model=None)
async def kitchen_stock(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        if a.stock is None or a.kitchen is None:
            return _not_built()
        k = await a.kitchen.load(uid)
        w = a.stock.warnings(k, local(a.now(), a.tz).date())
        return _answer(200, {"stock": [s.model_dump(mode="json") for s in k.stock],
                             "low": list(w.low), "soon": list(w.soon)})  # fmt: skip

    return await _do(request, work)


@router.put("/stock", response_model=None)
async def kitchen_stock_put(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        if a.stock is None or a.kitchen is None:
            return _not_built()
        rules, body = a.stock, await _body(request)
        k = await a.kitchen.change(uid, lambda old: rules.set(old, body))
        return _answer(200, {"stock": [s.model_dump(mode="json") for s in k.stock]})

    return await _do(request, work)


@router.get("/proposals", response_model=None)
async def kitchen_proposals(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        if a.receipts is None:
            return _not_built()
        found = await a.receipts.proposals(uid)
        return _answer(200, {"proposals": [p.__dict__ for p in found]})

    return await _do(request, work)


# ---- the fill level's glasses into R8's water log (row 250; I1's contract line on S7) -----------
UNDO_MAX = 40


@router.post("/water", response_model=None)
async def kitchen_water(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    """One glass he confirmed; the pane calls it once a glass and offers Undo with the id."""

    async def work(a: KitchenVisionApp) -> JSONResponse:
        if a.water is None:
            return _not_built()
        return _answer(201, {"undo": await a.water.add_glass(uid)})

    return await _do(request, work)


@router.delete("/water/{undo}", response_model=None)
async def kitchen_water_undo(
    request: Request, undo: str, uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: KitchenVisionApp) -> JSONResponse:
        if a.water is None:
            return _not_built()
        done = await a.water.undo(uid, undo[:UNDO_MAX])
        return _answer(200 if done else 404, {"undone": done})

    return await _do(request, work)


# ---- the paid dish check (A, D4) -----------------------------------------------------------------
KINDS = ("dish", "gasket")
JPEG = b"\xff\xd8\xff"


def _ask_ready(request: Request) -> tuple[KitchenVisionApp | None, JSONResponse | None]:
    a = _app(request)
    if a is None:
        return None, _answer(404, OFF)
    if not a.ask_enabled:
        return None, _answer(404, ASK_OFF)
    return (a, None) if a.ask is not None else (None, _not_built())


@router.get("/ask", response_model=None)
async def kitchen_ask_price(
    request: Request, kind: str = Query(default="dish"), uid: str = Depends(current_user)
) -> JSONResponse:
    """The ₹ card he sees before the paid check: its words, the price and a one-use token."""
    a, stop = _ask_ready(request)
    if a is None or a.ask is None:
        return stop or _not_built()
    look = a.ask

    async def work(_: KitchenVisionApp) -> JSONResponse:
        if kind not in KINDS:
            raise ValueError("kind")
        p = await look.price(uid, kind)  # type: ignore[arg-type]
        return _answer(200, {"words": p.words, "rupees": p.rupees, "token": p.token})

    return await _do(request, work)


@router.post("/ask", response_model=None)
async def kitchen_ask(
    request: Request,
    kind: str = Query(default="dish"),
    token: str = Query(default="", max_length=200),
    uid: str = Depends(current_user),
) -> JSONResponse:
    """One JPEG he just took (`image/jpeg`, <= ASK_MAX) with the token of the card he saw. The
    photo is held for this call alone: never written to a store, a log or the audit."""
    a, stop = _ask_ready(request)
    if a is None or a.ask is None:
        return stop or _not_built()
    look = a.ask

    async def work(_: KitchenVisionApp) -> JSONResponse:
        if kind not in KINDS or not token:
            raise ValueError("kind or token")
        if request.headers.get("content-type", "").split(";")[0].strip() != "image/jpeg":
            raise ValueError("a JPEG")
        jpeg = await read_capped(request, ASK_MAX, too_large=lambda: BodyTooLarge(ASK_MAX))
        if not jpeg.startswith(JPEG):
            raise ValueError("a JPEG")
        try:
            got = await look.ask(uid, kind, jpeg, token)  # type: ignore[arg-type]
        finally:
            del jpeg  # held for this call alone
        return _answer(200, {"names": list(got.names), "words": got.words})

    return await _do(request, work)


__all__ = [
    "ASK_MAX",
    "BODY_MAX",
    "KINDS",
    "NOT_BUILT",
    "PREFIX",
    "KitchenVisionApp",
    "router",
]
