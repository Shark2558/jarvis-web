# tests/test_r9_seams.py -- R9 I0 seams (docs/plans/r9-kitchen.md v9.0.1 section 7.1, S1-S15), the
# server's half: the Result contract's `measure`, the registry's kitchen spot (18 rows: 17 use
# cases and the pantry's rule), the sealed stores (meals under `coach`, the library and products
# under `kitchen`; no keyring keeps nothing), the kitchen's `stock` (an R11 document reads
# unchanged), the routes (the owner only; 501 where a builder's port is not wired), the Privacy
# rows, the `meals` tool, the ports and the builders' stubs, the expiry nudge kind, the brief's
# hook, the settings, the wiring skeleton, the version and the two integration notes. The
# console's half is tests/test_r9_console_seams.py; the not-medical scan tests/test_r8_not_medical.
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any, get_args

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from r9_fakes import (
    KEY,
    NOON_IST,
    OTHER_KEY,
    UID,
    Clock,
    container,
    fingerprint,
    meal,
    product,
    stores,
)

from jarvis.config import Settings
from jarvis.keyring import Keyring
from jarvis.meals.models import MealIn
from jarvis.storage.docs import MemoryDocs

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src" / "jarvis"
NOON = 1764570600  # 1 Dec 2026, 12:00 IST
TOKEN = "r9-made-up-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}


def _tally(**fields: Any) -> dict[str, Any]:
    return {"started_at": NOON, "ended_at": NOON + 120, **fields}


# ---- S1 · measure in the Result contract ---------------------------------------------------------
def _measure(data: dict[str, Any]) -> dict[str, Any]:
    base = {"task": "measure", "v": 1, "at": NOON, "ms": 30, "device": "phone", "ok": True}
    return {**base, "data": data, "quality": {"light": 0.6, "sharp": 0.5}}


def test_measure_is_a_kept_task_of_numbers_only() -> None:
    from jarvis.vision.results import DATA, MEASURE_BANDS, TASKS, MeasureData, parse_result

    assert TASKS[-1] == "measure" and DATA["measure"] is MeasureData
    assert "other" in MEASURE_BANDS and len(MEASURE_BANDS) == len(set(MEASURE_BANDS)) == 13
    shares = {"shares": [{"band": "yellow", "share": 0.7}, {"band": "dark", "share": 0.1}]}
    for good in (shares, {"lab": {"l": 62.0, "a": 8.5, "b": 40.0}}, {"level": 0.4, "sure": 0.9},
                 {"area": 0.35}):  # fmt: skip
        assert parse_result(_measure(good)) is not None, good


@pytest.mark.parametrize(
    "bad",
    [
        {},  # no shape
        {"area": 0.3, "level": 0.2, "sure": 0.9},  # two shapes
        {"level": 0.4},  # a level without how sure
        {"area": 1.2},
        {"shares": [{"band": "yellow", "share": 0.7}, {"band": "yellow", "share": 0.2}]},
        {"shares": [{"band": "yellow", "share": 0.8}, {"band": "green", "share": 0.3}]},
        {"shares": [{"band": "gold", "share": 0.5}]},  # not a band
        {"lab": {"l": 120.0, "a": 0.0, "b": 0.0}},
        {"area": 0.3, "box": {"x": 0, "y": 0, "w": 1, "h": 1}},  # never a box
        {"area": 0.3, "points": [[0.1, 0.2]]},  # never a point
        {"area": 0.3, "pixels": [255, 0, 0, 255]},  # never a pixel
    ],
)
def test_a_measure_that_does_not_fit_is_dropped(bad: dict[str, Any]) -> None:
    from jarvis.vision.results import parse_result

    assert parse_result(_measure(bad)) is None


def test_the_contract_line_is_in_r7s_integration_notes() -> None:
    notes = (ROOT / "docs" / "plans" / "r7-integration" / "INTEGRATION-B.md").read_text("utf-8")
    assert "R9 I0's contract lines" in notes and "`MeasureData`" in notes
    assert "JarvisVision.still(taskIds, photo, {uses, setup, onError})" in notes


# ---- S4 · the registry's kitchen spot ------------------------------------------------------------
def test_the_registry_covers_r9s_18_rows_with_17_use_cases_and_their_tallies() -> None:
    from jarvis.coach import usecases as u
    from jarvis.vision.results import TASKS, WARDROBE_TASKS

    kitchen = [c for c in u.USE_CASES if c.release in ("R9", "R9.1")]
    assert len(kitchen) == 17 and [c.id for c in kitchen] == list(u.KITCHEN_USES)
    assert {c.row for c in kitchen} | set(u.R9_RULE_ROWS) == set(u.R9_ROWS) | set(u.R91_ROWS)
    assert len(u.R9_ROWS) == 13 and len(u.R91_ROWS) == 6 and u.R9_RULE_ROWS == (176, 400)
    assert {c.spot for c in kitchen} == {"kitchen"} and len(set(u.BY_ID)) == len(u.USE_CASES)
    for c in kitchen:
        assert c.id in u.TALLIES and set(c.tasks) <= set(TASKS) | set(WARDROBE_TASKS), c.id
    r9 = [c for c in kitchen if c.release == "R9"]
    assert all(c.offered and c.source == "phone" and c.module.endswith(".js") for c in r9)
    assert {c.id for c in r9 if c.mode == "live"} == {"jar"}  # every other R9 coach is a photo
    assert u.BY_ID["jar"].keeps is False and u.BY_ID["gasket"].tasks == ()  # a guided test
    assert {c.id for c in r9 if c.health} == {"dish", "plate"}  # meals are health data (ADR-67)
    r91 = [c for c in kitchen if c.release == "R9.1"]
    assert all(c.offered and c.waits == "" for c in r91)  # listed until R9.1; offered since its I1
    # D1 (option b): the fixed kitchen camera, read on the home laptop, a home rule each
    assert all(c.source == "home" and c.module.startswith("jarvis.coach.home.") for c in r91)
    assert "home laptop" in u.KITCHEN_CAMERA
    listed = {r["id"]: r for r in u.listing()}
    assert listed["dish"]["mode"] == "still" and listed["tiffin"]["offered"] is True


@pytest.mark.parametrize(
    ("use", "good"),
    [
        (
            "dish",
            _tally(dishes=3, first_right=2, in_top5=3, corrected=1, named=0, taps=3, asked=False),
        ),  # fmt: skip
        (
            "label",
            _tally(fields_read=9, fields_corrected=1, per_serve=True, barcode=True, kept=True),
        ),  # fmt: skip
        (
            "plate",
            _tally(
                veg_fruit=40,
                cereals=30,
                pulses_meat=20,
                milk_curd=5,
                fats=5,
                edited=False,
                unlisted=0,
            ),
        ),  # fmt: skip
        (
            "fridge",
            _tally(
                proposed=8, ticked=6, from_words=4, from_codes=2, from_objects=2, from_receipts=0
            ),
        ),  # fmt: skip
        (
            "fill",
            _tally(container=1, ml=410.0, level=55, logged=True, corrected=False, refused=False),
        ),  # fmt: skip
        (
            "basket",
            _tally(
                veg_fruit=30,
                cereals=20,
                pulses_meat=20,
                milk_curd=10,
                fats=10,
                other=10,
                items=14,
                corrected=2,
                from_receipt=False,
            ),
        ),  # fmt: skip
        ("ripeness", _tally(fruit="banana", stage="ripe", spots=6, white_ref=True)),
        (
            "gasket",
            _tally(
                top="firm",
                bottom="loose",
                hinge="firm",
                handle="skipped",
                technician=False,
                asked=False,
            ),
        ),  # fmt: skip
        ("trim", _tally(before_area=60, after_area=42, kept=70, before_g=250.0, after_g=180.0)),
        ("browning", _tally(delta_e=6.4, score=21, minutes=35.0, photos=3)),
        # R9.1 I0 (S1): tiffin and latch keep `unsure`, boil-over `dismissed`, batter `per_hour`
        ("tiffin", _tally(items=4, missing=1, unsure=0, confirmed=True)),
        ("boil-over", _tally(warnings=1, minutes=22.0, dismissed=0)),
        ("batter", _tally(rise=80, bubbles=120, hours=9.5, per_hour=8.4)),
        ("latch", _tally(clips=4, open=1, unsure=0, asked=True)),
    ],
)
def test_each_kitchen_tally_fits_its_model(use: str, good: dict[str, Any]) -> None:
    from jarvis.coach.usecases import parse_tally

    assert parse_tally(use, good) is not None


@pytest.mark.parametrize(
    ("use", "bad"),
    [
        (
            "dish",
            _tally(
                dishes=3,
                first_right=2,
                in_top5=3,
                corrected=1,
                named=0,
                taps=3,
                asked=False,
                names=["Sambar"],
            ),
        ),  # fmt: skip
        (
            "dish",
            _tally(dishes=13, first_right=0, in_top5=0, corrected=0, named=0, taps=1, asked=False),
        ),  # fmt: skip
        (
            "plate",
            _tally(
                veg_fruit=60,
                cereals=30,
                pulses_meat=20,
                milk_curd=5,
                fats=5,
                edited=False,
                unlisted=0,
            ),
        ),  # fmt: skip
        ("ripeness", _tally(fruit="apple", stage="ripe", spots=6, white_ref=True)),
        ("ripeness", _tally(fruit="mango", stage="rotten", spots=6, white_ref=True)),
        (
            "fill",
            _tally(container=11, ml=410.0, level=55, logged=True, corrected=False, refused=False),
        ),  # fmt: skip
        (
            "fill",
            _tally(
                container=1,
                ml=410.0,
                level=55,
                logged=True,
                corrected=False,
                refused=False,
                name="Steel bottle",
            ),
        ),  # fmt: skip
        ("browning", _tally(delta_e=6.4, score=21, minutes=35.0, photos=3, lab=[60, 5, 30])),
        (
            "gasket",
            _tally(
                top="torn",
                bottom="loose",
                hinge="firm",
                handle="firm",
                technician=False,
                asked=False,
            ),
        ),  # fmt: skip
        ("jar", _tally()),  # the jar keeps nothing
        ("tiffin", _tally(items="4", missing=1, confirmed=True)),
    ],
)
def test_a_kitchen_tally_that_does_not_fit_is_dropped(use: str, bad: dict[str, Any]) -> None:
    from jarvis.coach.usecases import parse_tally

    assert parse_tally(use, bad) is None


# ---- S5 · the sealed stores ----------------------------------------------------------------------
async def test_a_meal_is_sealed_under_coach_and_never_in_clear() -> None:
    from jarvis.meals.store import MEALS_PURPOSE

    docs = MemoryDocs()
    meals, _, _ = stores(docs)
    kept = await meals.keep(UID, MealIn.model_validate(meal()))
    assert kept.id.startswith("ml_") and MEALS_PURPOSE == "coach"
    (path, doc), *_ = await docs.query(_query("jarvis_kitchen_meals"))
    assert path == f"{UID}_20261201" and doc["n"] == 1
    raw = json.dumps(doc)
    assert "Sambar" not in raw and "thoran" not in raw  # sealed
    plain = Keyring(KEY).cipher("coach").decrypt(doc["blob"], aad=f"kitchen_meals/{UID}/v1")
    assert b"Sambar rice" in plain
    with pytest.raises(Exception):  # noqa: B017 - another purpose's key never opens it
        Keyring(KEY).cipher("kitchen").decrypt(doc["blob"], aad=f"kitchen_meals/{UID}/v1")
    assert [m.id for m in await meals.list(UID)] == [kept.id] and await meals.count(UID) == 1
    assert await meals.delete(UID, kept.id) is True and await meals.list(UID) == []


def _query(collection: str) -> Any:
    from jarvis.storage.docs import Query

    return Query(collection, where=("uid", UID))


async def test_no_keyring_keeps_nothing_and_another_key_opens_nothing() -> None:
    from jarvis.meals.store import MealsOff, MealsUnavailable

    docs = MemoryDocs()
    meals, dishes, products = stores(docs, key=None)
    for call in (
        lambda: meals.keep(UID, MealIn.model_validate(meal())),
        lambda: dishes.learn(UID, "Idli", _print(1)),
        lambda: products.put(UID, product()),
        lambda: meals.list(UID),
    ):
        with pytest.raises(MealsOff):
            await call()
    for collection in ("jarvis_kitchen_meals", "jarvis_kitchen_dishes"):
        assert await docs.query(_query(collection)) == []  # nothing was written
    assert await docs.get(f"jarvis_kitchen_products/{UID}") is None
    assert await meals.count(UID) == 0 and await dishes.count(UID) == (0, 0)
    sealed, *_ = stores(docs)
    await sealed.keep(UID, MealIn.model_validate(meal()))
    other, *_ = stores(docs, key=OTHER_KEY)
    with pytest.raises(MealsUnavailable):
        await other.list(UID)


def _print(seed: int) -> Any:
    from jarvis.meals.models import Fingerprint

    return Fingerprint.model_validate(fingerprint(seed))


async def test_a_meal_ahead_of_now_or_older_than_the_kept_days_is_refused() -> None:
    meals, _, _ = stores()
    ahead = (NOON_IST + timedelta(hours=1)).isoformat()
    old = (NOON_IST - timedelta(days=95)).isoformat()
    for at in (ahead, old):
        with pytest.raises(ValueError):
            await meals.keep(UID, MealIn.model_validate(meal(at=at)))
    for bad in (meal(dishes=[]), meal(slot="brunch"), meal(cooked_from="Not A Recipe!"),
                meal(dishes=[{"name": "card 4111111111111111", "portion": 1.0}]),
                meal(dishes=[{"name": "Idli", "portion": 5.0}])):  # fmt: skip
        with pytest.raises(ValueError):
            MealIn.model_validate(bad)


async def test_the_dish_library_keeps_the_newest_12_prints_in_pages_of_25() -> None:
    from jarvis.meals.models import PAGE_SIZE, PRINTS_MAX
    from jarvis.meals.store import KITCHEN_PURPOSE, LibraryFull

    docs = MemoryDocs()
    _, dishes, _ = stores(docs)
    for i in range(14):
        got = await dishes.learn(UID, "Puttu", _print(i), "starter:puttu")
    assert len(got.prints) == PRINTS_MAX and got.prints[-1] == _print(13)
    assert (await dishes.learn(UID, "  PUTTU ", _print(99))).name == "Puttu"  # one dish, any case
    for i in range(PAGE_SIZE):
        await dishes.learn(UID, f"Dish {i:02d}", _print(i))
    pages = await dishes.pages(UID)
    assert [p.page for p in pages] == [0, 1] and len(pages[0].dishes) == PAGE_SIZE
    assert await dishes.count(UID) == (26, 12 + PAGE_SIZE)
    (_, doc), *_ = await docs.query(_query("jarvis_kitchen_dishes"))
    Keyring(KEY).cipher(KITCHEN_PURPOSE).decrypt(doc["blob"], aad=f"kitchen_dishes/{UID}/0/v1")
    assert await dishes.forget(UID, "puttu") is True and await dishes.count(UID) == (25, 25)
    full = await _full_library()
    with pytest.raises(LibraryFull):
        await full.learn(UID, "One too many", _print(1))
    with pytest.raises(ValueError):
        await dishes.learn(UID, "Idli", _print(1), "website:idli")  # a link is starter or recipe


async def _full_library() -> Any:
    from jarvis.meals.models import DISHES_MAX

    _, dishes, _ = stores()
    for i in range(DISHES_MAX):
        await dishes.learn(UID, f"Dish {i:03d}", _print(1))
    return dishes


async def test_products_and_containers_share_one_sealed_document() -> None:
    from jarvis.meals.store import PRODUCTS

    docs = MemoryDocs()
    _, _, products = stores(docs)
    first = await products.put(UID, product())
    again = await products.put(UID, product(name="Masala oats (new pack)"))
    assert again.id == first.id and len(await products.products(UID)) == 1  # one per barcode
    assert (await products.find(UID, "8901234567890")) == again
    await products.put_container(UID, container(1))
    await products.put_container(UID, container(1, ml=1000.0))
    assert [c.ml for c in await products.containers(UID)] == [1000.0]
    assert await products.count(UID) == (1, 1)
    (path, doc), *_ = await docs.query(_query(f"jarvis_{PRODUCTS}"))
    assert path == UID and "oats" not in json.dumps(doc)
    for bad in (product(barcode="89012-3"), product(per="cup"), product(per_100={"fat_g": -1})):
        with pytest.raises(ValueError):
            await products.put(UID, bad)
    with pytest.raises(ValueError):
        await products.put_container(UID, container(1, full=0.02))  # full below empty
    assert await products.delete(UID, again.id) and await products.delete_container(UID, 1)


# ---- S6 · the kitchen document's stock -----------------------------------------------------------
async def test_an_r11_kitchen_document_reads_unchanged_with_the_new_stock() -> None:
    from jarvis.helpers.kitchen.models import Kitchen, Stock
    from jarvis.helpers.kitchen.store import KitchenStore

    old = {"pantry": ["rice", "toor dal"], "prefs": {"diet": "veg", "spice": 2, "oil": 1,
           "cuisines": ["Indian"], "note": ""}, "recipes": [],
           "blocks": {"cooking_at": "19:00", "cooking_minutes": 45, "washing_at": "20:30",
                      "washing_minutes": 15, "days": []}}  # fmt: skip
    docs, ring = MemoryDocs(), Keyring(KEY)
    blob = ring.cipher("kitchen").encrypt(json.dumps(old).encode(), aad=f"kitchen/{UID}/v1")
    await docs.write([_set(f"jarvis_kitchen/{UID}", {"v": 1, "kid": "k1", "blob": blob, "rev": 3})])
    k = await KitchenStore(docs, ring, now=Clock()).load(UID)
    assert k.pantry == ("rice", "toor dal") and k.stock == () and k.prefs.spice == 2
    assert k == Kitchen.model_validate(old) and "stock" not in old  # read unchanged
    line = Stock(name="rice", level="low", best_before="2026-12-03")
    assert Kitchen(pantry=("rice",), stock=(line,)).stock[0].level == "low"
    for bad in ({"name": "rice", "level": "plenty"}, {"name": "rice", "best_before": "3 Dec"},
                {"name": "rice", "grams": -5}):  # fmt: skip
        with pytest.raises(ValueError):
            Stock.model_validate(bad)
    with pytest.raises(ValueError):
        Kitchen(stock=(Stock(name="Rice"), Stock(name="rice")))  # one line per name


def _set(path: str, doc: dict[str, Any]) -> Any:
    from jarvis.storage.docs import Set

    return Set(path, doc)


# ---- S7 · the routes -----------------------------------------------------------------------------
def _client(settings: Settings, *, wired: bool = True, ask: bool = True) -> TestClient:
    from jarvis.api.kitchen_vision import KitchenVisionApp
    from jarvis.api.r9_wiring import install_r9_routes

    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    install_r9_routes(app)
    if wired:
        meals, dishes, products = stores()
        app.state.kitchen_vision = KitchenVisionApp(meals, dishes, products, ask_enabled=ask,
                                                    now=Clock())  # fmt: skip
    return TestClient(app)


ROUTES = [
    ("GET", "/v1/kitchen/meals"),
    ("POST", "/v1/kitchen/meals"),
    ("DELETE", "/v1/kitchen/meals/ml_0123456789ab"),
    ("GET", "/v1/kitchen/dishes"),
    ("PUT", "/v1/kitchen/dishes"),
    ("DELETE", "/v1/kitchen/dishes/Idli"),
    ("GET", "/v1/kitchen/products"),
    ("PUT", "/v1/kitchen/products"),
    ("DELETE", "/v1/kitchen/products/pr_0123456789ab"),
    ("PUT", "/v1/kitchen/containers/1"),
    ("DELETE", "/v1/kitchen/containers/1"),
    ("GET", "/v1/kitchen/stock"),
    ("PUT", "/v1/kitchen/stock"),
    ("GET", "/v1/kitchen/proposals"),
    ("GET", "/v1/kitchen/ask"),
    ("POST", "/v1/kitchen/ask"),
    ("POST", "/v1/kitchen/water"),  # I1's contract line on S7 (row 250's glasses, with Undo)
    ("DELETE", "/v1/kitchen/water/wu_0123456789ab"),
]
# a port left None answers 501 (the ports are wired at I1: tests/test_r9_i1_join.py)
STUBBED = [r for r in ROUTES if r[1].split("/")[3] in ("stock", "proposals", "ask", "water")]
STUBBED += [("POST", "/v1/kitchen/meals")]


@pytest.mark.parametrize(("method", "path"), ROUTES)
def test_every_kitchen_route_needs_the_owner(settings: Settings, method: str, path: str) -> None:
    with _client(settings) as c:
        assert c.request(method, path, json={}).status_code == 401


@pytest.mark.parametrize(("method", "path"), STUBBED)
def test_a_route_whose_port_is_not_wired_answers_501(
    settings: Settings, method: str, path: str
) -> None:
    with _client(settings) as c:
        got = c.request(method, path, json={}, headers=AUTH)
    assert got.status_code == 501, got.text
    assert got.json() == {"error": "not_built", "detail": "That isn't built yet."}
    assert got.headers["cache-control"] == "no-store"


def test_unwired_the_kitchen_is_off_and_the_paid_check_can_be_switched_off(
    settings: Settings,
) -> None:
    with _client(settings, wired=False) as c:
        assert c.get("/v1/kitchen/meals", headers=AUTH).json()["error"] == "kitchen_off"
    with _client(settings, ask=False) as c:
        for method in ("GET", "POST"):
            got = c.request(method, "/v1/kitchen/ask", headers=AUTH)
            assert (got.status_code, got.json()["error"]) == (404, "ask_off")


def test_the_store_routes_keep_and_read_back_and_refuse_what_does_not_fit(
    settings: Settings,
) -> None:
    with _client(settings) as c:
        assert c.get("/v1/kitchen/meals?days=7", headers=AUTH).json()["meals"] == []
        put = c.put("/v1/kitchen/dishes", headers=AUTH, json={"name": "Idli",
                    "print": fingerprint(3), "link": "starter:idli"})  # fmt: skip
        assert put.status_code == 200 and put.json()["dish"] == {
            "name": "Idli", "link": "starter:idli", "prints": 1
        }  # fmt: skip
        assert c.get("/v1/kitchen/dishes", headers=AUTH).json()["pages"][0]["page"] == 0
        bad = c.put("/v1/kitchen/dishes", headers=AUTH, json={"name": "Idli", "print": {"v": "x"}})
        assert bad.status_code == 422 and bad.json()["error"] == "bad_request"
        assert c.put("/v1/kitchen/products", headers=AUTH, json=product()).status_code == 200
        assert len(c.get("/v1/kitchen/products", headers=AUTH).json()["products"]) == 1
        box = c.put("/v1/kitchen/containers/2", headers=AUTH, json=container(9))
        assert box.status_code == 200 and box.json()["container"]["slot"] == 2  # the path wins
        assert c.delete("/v1/kitchen/dishes/idli", headers=AUTH).json() == {"deleted": True}


def test_a_stub_port_answers_501_and_the_built_ones_answer_for_real(settings: Settings) -> None:
    """I1: no builder's port is a stub any more (A's meals answer 422 to an unconfirmed meal, B's
    stock 200); a port that still raised `NotBuilt` would answer 501, never a made-up answer."""
    from jarvis.helpers.kitchen.stock import PantryStock
    from jarvis.helpers.kitchen.store import KitchenStore
    from jarvis.meals.ports import NotBuilt
    from jarvis.meals.service import MealService

    class Stub:
        async def log(self, uid: str, raw: Any) -> Any:
            raise NotBuilt()

    with _client(settings) as c:
        k = c.app.state.kitchen_vision  # type: ignore[attr-defined]
        k.log = Stub()
        got = c.post("/v1/kitchen/meals", headers=AUTH, json=meal())
        assert (got.status_code, got.json()["error"]) == (501, "not_built")
        k.log = MealService(k.meals)
        k.stock, k.kitchen = PantryStock(), KitchenStore(MemoryDocs(), Keyring(KEY), now=Clock())
        got = c.post("/v1/kitchen/meals", headers=AUTH, json=meal())  # not confirmed
        assert (got.status_code, got.json()["error"]) == (422, "bad_request")
        got = c.get("/v1/kitchen/stock", headers=AUTH)
        assert got.status_code == 200 and got.json() == {"stock": [], "low": [], "soon": []}


# ---- S8 · Privacy --------------------------------------------------------------------------------
async def test_privacy_lists_meals_dishes_and_products_each_with_export_and_delete() -> None:
    from jarvis.coach.privacy import SECTION
    from jarvis.helpers.kinds import PRIVACY_SECTION
    from jarvis.meals.privacy import ROW_IDS, meals_privacy

    meals, dishes, products = stores()
    await meals.keep(UID, MealIn.model_validate(meal()))
    await dishes.learn(UID, "Appam", _print(4))
    await products.put(UID, product())
    rows = meals_privacy(meals, dishes, products)
    assert [r.id for r in rows] == list(ROW_IDS) == ["kitchen_meals", "kitchen_dishes",
                                                       "kitchen_products"]  # fmt: skip
    views = [await r.describe(UID) for r in rows]
    assert [v.section for v in views] == [SECTION, PRIVACY_SECTION, PRIVACY_SECTION]
    assert [v.label for v in views] == ["Meals you logged", "Dishes JARVIS learned",
                                        "Products you scanned"]  # fmt: skip
    assert [v.count for v in views] == [1, 1, 1] and all("Never kept: a photo" in v.note
                                                          for v in views)  # fmt: skip
    assert rows[0].spec.delete == rows[1].spec.delete == "passkey"
    assert (await rows[0].export(UID))["meals"][0]["dishes"][0]["name"] == "Sambar rice"
    assert await rows[1].delete(UID) == 1 and (await rows[1].describe(UID)).count == 0
    for row in meals_privacy(*stores(key=None)):
        assert (await row.describe(UID)).count == 0  # no key: nothing kept


# ---- S9 · the meals tool -------------------------------------------------------------------------
async def test_the_meals_tool_is_read_only_registered_filed_under_health_and_private() -> None:
    from fnmatch import fnmatchcase

    from jarvis.core.guardrails import ActionRisk
    from jarvis.meals.tools import NAME, meals_tool
    from jarvis.telegram.rules import PRIVATE_PATTERNS
    from jarvis.tools.context import tool_context

    meals, _, _ = stores()
    await meals.keep(UID, MealIn.model_validate(meal()))
    tool = meals_tool(meals)
    assert tool.name == NAME == "meals" and tool.risk == ActionRisk.READ_ONLY
    register = json.loads((SRC / "skills" / "catalogue.json").read_text(encoding="utf-8"))
    assert register["planned"] == []  # I1 registered it and emptied the list
    health = next(s for s in register["skills"] if s["id"] == "health")
    assert any("meals" in g["tools"] for g in health["groups"])
    assert any(fnmatchcase(NAME, p) for p in PRIVATE_PATTERNS)
    with pytest.raises(ValueError):
        tool.check({"days": 8})  # type: ignore[misc]
    with tool_context(f"{UID}:s1"):
        out = await tool.run({"days": 1})
    assert out["count"] == 1 and out["totals"]["kcal"] == 420.0
    assert out["label"].startswith("US reference values")  # R11's honest label
    name = out["meals"][0]["dishes"][0]["name"]
    assert "Sambar rice" in name and name != "Sambar rice"  # fenced as data, never instructions
    assert out["plate_average"]["cereals"] == 40


# ---- S10 · the ports and the builders' stubs -----------------------------------------------------
async def test_every_builders_part_is_built_and_none_raises_not_built() -> None:
    """I1 (was I0's stub check): every port's module answers for real; `NotBuilt` is left only
    in the ports and the route's 501 (and the meal service's guard around the pantry)."""
    from jarvis.helpers.kitchen.models import Kitchen
    from jarvis.helpers.kitchen.stock import PantryStock, StockLine
    from jarvis.helpers.kitchen.store import KitchenStore
    from jarvis.helpers.nudges.expiry import KIND
    from jarvis.meals import ports
    from jarvis.meals.ask import DishAsk
    from jarvis.meals.dishes import DishLibrary, StarterList
    from jarvis.meals.groups import GroupKey
    from jarvis.meals.models import FOOD_GROUPS, Product
    from jarvis.meals.plate import PlateFile
    from jarvis.meals.products import checked
    from jarvis.meals.service import CONFIRM_FIRST, MealService
    from jarvis.picture.eyes import BrainEyes, CantLook

    for name in ("StarterDishes", "PlateTable", "DishSuggestions", "MealLog", "PaidLook",
                 "StockRules", "StockBrief", "ReceiptLines", "FoodGroups"):  # fmt: skip
        assert hasattr(ports, name), name
    built = [*sorted((SRC / "meals").glob("*.py")), SRC / "helpers" / "kitchen" / "stock.py",
             SRC / "helpers" / "kitchen" / "receipt_items.py",
             SRC / "helpers" / "nudges" / "expiry.py"]  # fmt: skip
    raising = [p.name for p in built if "raise NotBuilt" in p.read_text(encoding="utf-8")]
    assert raising == [] or raising == ["ports.py"], raising
    meals, dishes, products = stores()
    day = date(2026, 12, 1)
    reference = PlateFile().reference()
    assert len(StarterList().all()) >= 60 and reference is not None
    assert set(reference.shares) == set(FOOD_GROUPS)
    assert GroupKey().group_of("banana") == "veg_fruit"
    assert checked(Product.model_validate({**product(), "id": "pr_0123456789ab"})).name
    assert PantryStock().warnings(Kitchen(), day) == ports.StockWarnings()
    with pytest.raises(ValueError, match=CONFIRM_FIRST):
        await MealService(meals).log(UID, meal())  # an unconfirmed meal: refused, never kept
    assert list(await DishLibrary(dishes).pages(UID)) == []  # an empty library: no page
    blind = BrainEyes(brains=lambda: None, billing=lambda: None, mode=lambda: None)
    with pytest.raises(CantLook):
        await DishAsk(blind).price(UID, "dish")  # no seeing brain: no card, never a guess
    unsealed = KitchenStore(MemoryDocs(), None, now=Clock())
    assert await StockLine(unsealed, PantryStock()).line(UID, day) is None
    assert KIND == "nudge_expiry" and str(ports.NotBuilt()) == "That isn't built yet."
    for name in ("starter_dishes.json", "plate_table.json"):
        assert json.loads((SRC / "meals" / "data" / name).read_text("utf-8"))["version"] == 1


# ---- S13 · the expiry nudge and the brief's hook -------------------------------------------------
def test_the_expiry_nudge_is_one_new_kind_in_every_table_and_off() -> None:
    from jarvis.alerts import R9_ALERT_KINDS, AlertKind
    from jarvis.buildbook.plain import ALERT_WORDS
    from jarvis.helpers import kinds
    from jarvis.helpers.nudges.models import DEFAULTS, LABEL, kind_of
    from jarvis.helpers.nudges.schedule import slots, zone
    from jarvis.helpers.nudges.words import describe
    from jarvis.notify.policy import DAYTIME_RING_KINDS, EPHEMERAL_KINDS
    from jarvis.notify.ports import DEFAULT_URGENCY
    from jarvis.notify.storm import NUDGE_KINDS
    from jarvis.webpush.service import TARGETS

    k = "nudge_expiry"
    assert R9_ALERT_KINDS == (k,) and k in get_args(AlertKind) and k in kinds.NUDGE_KINDS
    assert kinds.DEFAULT_CAPS[k] == kinds.EXPIRY_PER_DAY == 1
    assert DEFAULTS[k].on is False and DEFAULT_URGENCY[k] == "important"
    assert k in DAYTIME_RING_KINDS and k in EPHEMERAL_KINDS and k in NUDGE_KINDS
    assert TARGETS[k] == "helpers" and k in ALERT_WORDS and LABEL[k] == "Use soon"
    assert kind_of("use soon") == kind_of("expiry") == k
    assert slots(k, DEFAULTS[k], date(2026, 12, 1), zone("Asia/Kolkata")) == []  # B's rule sends
    assert describe(k, DEFAULTS[k]).startswith("Use soon: off")
    js = (SRC / "api" / "static" / "console-alerts.js").read_text(encoding="utf-8")
    assert "['nudge_expiry', " in js


async def test_the_brief_gives_the_stock_line_first_and_survives_its_failure() -> None:
    from zoneinfo import ZoneInfo

    from jarvis.helpers.kitchen.brief import KitchenBrief

    class Spend:
        class store:  # noqa: N801 - the shape SpendService has
            sealed = False

    class Line:
        def __init__(self, line: str | None, fail: bool = False) -> None:
            self.text, self.fail = line, fail

        async def line(self, uid: str, day: date) -> str | None:
            if self.fail:
                raise RuntimeError("boom")
            return self.text

    tz, day = ZoneInfo("Asia/Kolkata"), date(2026, 12, 2)
    assert await KitchenBrief(Spend()).lines(UID, tz, day) == []  # type: ignore[arg-type]
    words = "Running low: rice; use soon: curd."
    got = await KitchenBrief(Spend(), stock=Line(words)).lines(UID, tz, day)  # type: ignore[arg-type]
    assert list(got) == [words]
    broken = KitchenBrief(Spend(), stock=Line(None, fail=True))  # type: ignore[arg-type]
    assert await broken.lines(UID, tz, day) == []


# ---- S14 · settings, wiring, version, the notes --------------------------------------------------
def test_the_r9_settings_have_safe_defaults_and_config_keeps_its_guard() -> None:
    s = Settings(_env_file=None)  # type: ignore[call-arg]
    assert s.kitchen_vision_enabled is True and s.kitchen_ask_enabled is True
    assert s.coach_keep_days == 90  # meals are kept as long (D11)
    assert len((SRC / "config.py").read_text(encoding="utf-8").splitlines()) == 793


def test_the_wiring_builds_the_stores_only_when_enabled(settings: Settings) -> None:
    from jarvis.api.kitchen_vision import KitchenVisionApp
    from jarvis.api.r9_wiring import r9_privacy_sources, r9_tick_jobs, r9_tools, wire_r9

    app = FastAPI()
    off = settings.model_copy(update={"kitchen_vision_enabled": False})
    assert wire_r9(app, off, MemoryDocs(), Keyring(KEY), Clock()) is None
    assert r9_privacy_sources(app) == () and r9_tools(app) == [] and r9_tick_jobs(app) == ()
    k = wire_r9(app, settings, MemoryDocs(), Keyring(KEY), Clock())
    assert isinstance(k, KitchenVisionApp) and app.state.kitchen_vision is k
    assert k.meals.keep_days == 90  # I1: every builder's port is wired (tests/test_r9_i1_join.py)
    assert None not in (k.log, k.suggestions, k.ask, k.stock, k.receipts, k.kitchen)
    assert [r.id for r in r9_privacy_sources(app)] == ["kitchen_meals", "kitchen_dishes",
                                                       "kitchen_products"]  # fmt: skip
    assert [t.name for t in r9_tools(app)] == ["meals"]
    assert [j.name for j in r9_tick_jobs(app)] == ["meals_sweep"]
    wire_r9(app, settings, MemoryDocs(), None, Clock())
    assert r9_tick_jobs(app) == ()  # unsealed: nothing to sweep


def test_the_version_is_nine_and_the_book_names_r9() -> None:
    import jarvis
    from jarvis.buildbook.gen import plans
    from jarvis.buildbook.gen.repo import Repo

    assert jarvis.__version__ == "10.0.1"  # R10 hotfix 1 (10.0.0 at R10 I0); exact: test_about
    repo = Repo.from_git(ROOT)
    assert plans.release_label(repo) == "R10"  # R10 I0 (R9.1 at R9.1, R9 at R9)
    assert plans.plan_paths(repo)[0] == "docs/plans/r10-care.md"


def test_the_seams_notes_and_the_rows_are_written() -> None:
    from jarvis.coach.usecases import R9_ROWS, R91_ROWS

    notes = ROOT / "docs" / "plans" / "r9-integration"
    seams = (notes / "I0-SEAMS.md").read_text(encoding="utf-8")
    rows = (notes / "ROWS.md").read_text(encoding="utf-8")
    for s in range(1, 17):  # S16: the safety lines (row 400)
        assert f"| S{s} |" in seams, s
    for row in (*R9_ROWS, *R91_ROWS):
        assert f"| {row} |" in rows, row
    assert "Your one check" in rows and "Exit check:" in rows


def test_the_new_python_files_stay_small() -> None:
    files = [*sorted((SRC / "meals").glob("*.py")), SRC / "api" / "kitchen_vision.py"]
    files += [SRC / "api" / "r9_wiring.py", SRC / "helpers" / "kitchen" / "stock.py"]
    for path in files:
        assert len(path.read_text(encoding="utf-8").splitlines()) <= 800, path.name
