# tests/test_r9_i1_join.py -- R9 I1 join (docs/plans/r9-integration/I1-NOTES.md): the app joins
# builders A-D. On a real app's startup (mock brain, a made-up token key): every port on
# `app.state.kitchen_vision` over R11's kitchen and nudges parts, every route of S7 answering for
# real (none 501), a meal cooked from a saved recipe taking the pantry down once (A -> B), the
# brief's stock line (B's StockLine in R11's KitchenBrief), the expiry nudge on the helpers' clock,
# Privacy's rows, the brain's tool, the sweep. Then the mismatches the join fixed: the label
# coach's product is what the products route keeps (B), the fill level's glasses reach R8's water
# log with Undo (C, row 250), the dish library's pages feed the phone's suggestions (A), the
# plate's split reads C's real measure (A -> C). Without a key nothing is kept and no nudge runs.
# Synthetic data only.
from __future__ import annotations

import base64
from collections.abc import AsyncIterator, Sequence
from contextlib import asynccontextmanager
from datetime import UTC, datetime, timedelta
from typing import Any

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from pydantic import SecretStr
from r9_fakes import FIXTURES, fingerprint, product, run_node

from jarvis.api import create_app
from jarvis.api.identity import primary_user_id
from jarvis.api.kitchen_vision import KitchenVisionApp
from jarvis.api.r9_wiring import EXPIRY_JOB, ExpiryJob, r9_clock_jobs, wire_r9
from jarvis.api.tick_wiring import tick_jobs
from jarvis.coach.water import CoachWaterLog
from jarvis.config import Settings
from jarvis.helpers.kitchen.brief import KitchenBrief
from jarvis.helpers.kitchen.models import Recipe
from jarvis.helpers.kitchen.receipt_items import ReceiptItems
from jarvis.helpers.kitchen.stock import PantryStock
from jarvis.helpers.nudges.schedule import zone
from jarvis.llm.mock_provider import MockProvider
from jarvis.meals.ask import DishAsk
from jarvis.meals.dishes import DishLibrary
from jarvis.meals.products import CheckedProductStore
from jarvis.meals.service import MealService
from jarvis.memory.inmemory import InMemorySessionStore
from jarvis.storage.docs import MemoryDocs

ROOT_KEY = bytes(range(61, 93))  # a made-up token key
KEY = SecretStr(base64.b64encode(ROOT_KEY).decode())
RECIPE = "dalrice01"


@asynccontextmanager
async def running(s: Settings) -> AsyncIterator[tuple[FastAPI, AsyncClient]]:
    app = create_app(s, provider=MockProvider(), store=InMemorySessionStore())
    async with app.router.lifespan_context(app):
        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as c:
            yield app, c


def sealed(settings: Settings, **over: Any) -> Settings:
    return settings.model_copy(update={"token_key": KEY, **over})


def _recipe() -> Recipe:
    return Recipe.model_validate({
        "id": RECIPE, "title": "Dal and rice", "diet": "veg", "minutes": 30,
        "ingredients": [{"name": "rice", "grams": 150}, {"name": "toor dal", "grams": 60}],
        "steps": ["Cook the dal.", "Cook the rice."],
    })  # fmt: skip


async def _pantry(k: KitchenVisionApp, uid: str) -> None:
    assert k.kitchen is not None
    await k.kitchen.change(
        uid, lambda old: old.model_copy(update={"pantry": ("rice", "toor dal"),
                                                "recipes": (_recipe(),)})
    )  # fmt: skip


def _meal(**over: Any) -> dict[str, Any]:
    at = (datetime.now(UTC) - timedelta(minutes=5)).isoformat()
    dish = {"name": "Dal and rice", "portion": 1.0, "recipe": RECIPE}
    return {"confirmed": True, "at": at, "slot": "lunch", "dishes": [dish], **over}


# ---- the whole app ------------------------------------------------------------------------------
async def test_the_app_joins_every_r9_part(settings: Settings) -> None:
    async with running(sealed(settings)) as (app, _):
        st = app.state
        k = st.kitchen_vision
        assert isinstance(k, KitchenVisionApp)
        part = st.r11_parts["kitchen"].services["kitchen"]
        assert k.kitchen is part.store  # R11's own document, never a second copy
        assert isinstance(k.log, MealService) and k.log.stock is k.stock
        assert k.log.kitchen is k.kitchen  # A's meal takes the pantry down in B's stock
        assert k.log.products is k.products and k.log.nutrition is part.nutrition
        assert isinstance(k.suggestions, DishLibrary) and isinstance(k.ask, DishAsk)
        assert isinstance(k.stock, PantryStock) and isinstance(k.receipts, ReceiptItems)
        assert isinstance(k.products, CheckedProductStore) and isinstance(k.water, CoachWaterLog)
        ids = set(st.privacy.registry.ids())
        assert {"kitchen_meals", "kitchen_dishes", "kitchen_products"} <= ids
        assert "meals" in {t.name for t in st.gateway.registry.specs()}
        assert "meals_sweep" in {j.name for j in tick_jobs(app)}
        assert EXPIRY_JOB in st.helpers_clock.job_names  # B's nudge rides the helpers' clock
        brief = st.r11_parts["kitchen"].brief[0]
        assert isinstance(brief, KitchenBrief) and brief._stock is not None  # noqa: SLF001


async def test_every_kitchen_route_answers_for_real_and_none_says_not_built(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (app, c):
        k, uid = app.state.kitchen_vision, primary_user_id(app.state.settings)
        await _pantry(k, uid)
        got: dict[str, int] = {}

        async def call(method: str, path: str, **kw: Any) -> Any:
            r = await c.request(method, f"/v1/kitchen{path}", **kw)
            got[f"{method} {path}"] = r.status_code
            return r

        await call("GET", "/meals?days=7")
        await call("PUT", "/stock", json={"name": "rice", "grams": 1000})
        await call("GET", "/stock")
        meal = await call("POST", "/meals", json=_meal(cooked_from=RECIPE))
        await call("DELETE", f"/meals/{meal.json()['meal']['id']}")
        await call("PUT", "/dishes", json={"name": "Idli", "print": fingerprint(3)})
        await call("GET", "/dishes")
        await call("DELETE", "/dishes/Idli")
        kept = await call("PUT", "/products", json=product())
        await call("GET", "/products")
        await call("DELETE", f"/products/{kept.json()['product']['id']}")
        box = {"name": "Steel bottle", "ml": 750, "box": {"x": 0.3, "y": 0.1, "w": 0.4, "h": 0.8},
               "empty": 0.0, "full": 0.9}  # fmt: skip
        await call("PUT", "/containers/1", json=box)
        await call("DELETE", "/containers/1")
        await call("GET", "/proposals")
        card = await call("GET", "/ask?kind=dish")
        await call("POST", "/ask?kind=dish&token=used", content=b"\xff\xd8\xff\xe0",
                   headers={"content-type": "image/jpeg"})  # fmt: skip
        glass = await call("POST", "/water")
        await call("DELETE", f"/water/{glass.json()['undo']}")
    assert 501 not in got.values(), got
    assert all(v in (200, 201) for p, v in got.items() if "/ask" not in p), got
    # the mock brain sees no pictures: the card says why (409 cant_look), never a 501
    assert got["GET /ask?kind=dish"] in (200, 409), card.text
    assert got["POST /ask?kind=dish&token=used"] in (409, 422)  # no card was taken: no look


async def test_a_meal_cooked_from_a_saved_recipe_takes_the_pantry_down_once(
    settings: Settings,
) -> None:
    async with running(sealed(settings)) as (app, c):
        k, uid = app.state.kitchen_vision, primary_user_id(app.state.settings)
        await _pantry(k, uid)
        assert (await c.put("/v1/kitchen/stock", json={"name": "rice", "grams": 1000})).is_success
        assert (await c.post("/v1/kitchen/meals", json=_meal())).status_code == 201
        stock = {s["name"]: s for s in (await c.get("/v1/kitchen/stock")).json()["stock"]}
        assert stock["rice"]["grams"] == 1000  # eaten, not cooked from the recipe: nothing goes
        cooked = await c.post("/v1/kitchen/meals", json=_meal(cooked_from=RECIPE))
        assert cooked.status_code == 201 and cooked.json()["meal"]["cooked_from"] == RECIPE
        after = (await c.get("/v1/kitchen/stock")).json()
        stock = {s["name"]: s for s in after["stock"]}
        assert stock["rice"]["grams"] == 850  # the recipe's 150 g, once
        assert stock["toor dal"]["level"] == "half"  # no amount: one level step (B's rule)
        unconfirmed = await c.post("/v1/kitchen/meals", json=_meal(confirmed=False))
        assert unconfirmed.status_code == 422  # nothing kept before Confirm (A)


async def test_the_brief_says_the_stock_line_first(settings: Settings) -> None:
    async with running(sealed(settings)) as (app, c):
        k, uid = app.state.kitchen_vision, primary_user_id(app.state.settings)
        await _pantry(k, uid)
        today = datetime.now(UTC).date()
        soon = (today + timedelta(days=1)).isoformat()
        await c.put("/v1/kitchen/stock", json={"name": "rice", "level": "low"})
        await c.put("/v1/kitchen/stock", json={"name": "toor dal", "best_before": soon})
        brief = app.state.r11_parts["kitchen"].brief[0]
        lines = await brief.lines(uid, zone("Asia/Kolkata"), today)
        assert lines[0] == "Running low: rice; use soon: toor dal."


async def test_the_meals_route_serves_the_plate_guide_with_its_source(settings: Settings) -> None:
    """I1 (E's open point 2): Helpers -> Kitchen's plate card compares with ICMR-NIN's guide, read
    from A's `plate_table.json` through `PlateTable` on `GET /v1/kitchen/meals`, source named."""
    async with running(sealed(settings)) as (_, c):
        ref = (await c.get("/v1/kitchen/meals?days=1")).json()["reference"]
    assert ref["shares"] == {"veg_fruit": 0.42, "cereals": 0.21, "pulses_meat": 0.07,
                             "milk_curd": 0.25, "fats": 0.05}  # fmt: skip
    assert "My Plate for the Day" in ref["source"] and "ICMR" in ref["source"]
    assert ref["url"].startswith("https://www.nin.res.in/")


async def test_a_label_the_rules_refuse_says_which_number_to_fix(settings: Settings) -> None:
    """I1 fix (found by the smoke run): B's rules refused in plain words, but the route answered
    its generic 422, so he could not tell which number to fix. Now the words reach him."""
    misread = product(per_100={"energy_kcal": 380.0, "protein_g": 44.0, "carbohydrate_g": 62.0,
                               "fat_g": 9.5})  # an OCR misread: 11 g read as 44 g  # fmt: skip
    async with running(sealed(settings)) as (_, c):
        r = await c.put("/v1/kitchen/products", json=misread)
        assert r.status_code == 422 and r.json()["error"] == "bad_request"
        assert r.json()["detail"] == (  # R9 review (G76): the row's words, never its key
            "Protein, carbohydrate and fat per 100 g add up to more than the food. "
            "Check the numbers on the pack."
        )
        bad_json = await c.put(
            "/v1/kitchen/products", content=b"{", headers={"content-type": "application/json"}
        )
        no_library_text = "That request isn't one JARVIS takes."
        assert bad_json.json()["detail"] == no_library_text


def test_the_paid_checks_photo_goes_through_the_picture_door() -> None:
    """I1 (E's open point 1): R7's one door sends it, so it is counted like every picture."""
    static = FIXTURES.parents[2] / "src" / "jarvis" / "api" / "static"
    door = (static / "console-r7-send.js").read_text(encoding="utf-8")
    assert "postPicture('/v1/kitchen/ask?kind=' + m.kind + '&token=' + m.token" in door
    assert "['dish', 'gasket'].includes(m.kind) && CARD.test(String(m.token))" in door
    assert "Object.freeze({ canAsk, ask, attach, vault, kitchen, wardrobe," in door
    pane = (static / "console-coach-kitchen.js").read_text(encoding="utf-8")
    assert "chat.raw(" not in pane and "d.kitchen(jpeg, { kind, token })" in pane


async def test_the_label_coachs_product_is_what_the_products_route_keeps(
    settings: Settings,
) -> None:
    """I1 fix (B): the coach's `product` carried `best_before` and `basis`, which the server's
    Product model refuses: every confirmed label answered 422. They now sit beside it."""
    runs: list[dict[str, Any]] = run_node(FIXTURES / "coach_b.mjs", "mod.labels", {})
    cards = [w for r in runs for w in r["view"] if w["kind"] == "checklist"]
    assert len(cards) >= 30
    async with running(sealed(settings)) as (_, c):
        for card in cards:
            assert {"best_before", "basis"} <= set(card) and "basis" not in card["product"]
            r = await c.put("/v1/kitchen/products", json={**card["product"], "name": "Test pack"})
            assert r.status_code == 200, (r.text, card["product"])


async def test_the_fill_levels_glasses_reach_the_water_log_with_undo(settings: Settings) -> None:
    """I1 (C's open point, row 250): one glass a call into R8's water log, Undo once."""
    async with running(sealed(settings)) as (app, c):
        uid = primary_user_id(app.state.settings)
        svc = app.state.r11_parts["nudges"].services["service"]
        day = svc.day_of().isoformat()
        ids = [(await c.post("/v1/kitchen/water")).json()["undo"] for _ in range(2)]
        assert (await svc.well.day(uid, day)).water == 2
        assert (await c.delete(f"/v1/kitchen/water/{ids[0]}")).json() == {"undone": True}
        again = await c.delete(f"/v1/kitchen/water/{ids[0]}")
        assert (again.status_code, again.json()) == (404, {"undone": False})  # once only
        assert (await svc.well.day(uid, day)).water == 1


async def test_the_dish_librarys_pages_feed_the_phones_suggestions(settings: Settings) -> None:
    """A's server half -> A's phone half through S7: a learned print is suggested first."""
    async with running(sealed(settings)) as (_, c):
        for seed, name in ((3, "Idli"), (5, "Appam")):
            r = await c.put("/v1/kitchen/dishes", json={"name": name, "print": fingerprint(seed)})
            assert r.status_code == 200
        pages = (await c.get("/v1/kitchen/dishes")).json()["pages"]
    library = [{"name": d["name"], "prints": d["prints"]} for p in pages for d in p["dishes"]]
    photo = {"task": "embed", "v": 1, "ok": True, "data": fingerprint(5)}
    run = {"file": "console-coach-dish.js", "results": [photo], "setup": {"library": library}}
    out = run_node(FIXTURES / "coach_b.mjs", "mod.session", run)
    first = next(w for w in out["view"] if w["kind"] == "checklist")["items"][0]
    assert (first["text"], first["ok"]) == ("Appam", True)


PLATES = [  # stripes of the dishes' colours; the truth by area
    ([[[240, 238, 230], 0.5], [[226, 176, 40], 0.3], [[60, 130, 50], 0.2]],
     ["Rice", "Dal", "Saga bhaja"], {"cereals": 50, "veg_fruit": 34, "pulses_meat": 13}),
    ([[[240, 238, 230], 0.7], [[60, 130, 50], 0.3]],
     ["Rice", "Palak paneer"], {"cereals": 70, "veg_fruit": 20, "milk_curd": 8}),
]  # fmt: skip


@pytest.mark.parametrize(("parts", "names", "truth"), PLATES)
def test_the_plates_split_reads_cs_real_measure(
    parts: list[Any], names: list[str], truth: dict[str, int]
) -> None:
    """A's plate coach through the REAL port core and C's REAL measure body (bands mode)."""
    dishes = [{"name": n, "portion": 1} for n in names]
    steps = [{"photo": {"kind": "stripes", "parts": parts},
              "setup": {"mode": "bands", "dishes": dishes}}]  # fmt: skip
    out = run_node(FIXTURES / "measures.mjs", "mod.stillRun", {"use": "plate", "steps": steps,
                   "file": "console-coach-plate.js", "tasks": ["measure", "quality"]})  # fmt: skip
    assert out[0]["errors"] == []
    bars = {w["group"]: w["n"] for w in out[0]["view"] if w["kind"] == "bar"}
    assert all(abs(bars[g] - n) <= 10 for g, n in truth.items()), bars


# ---- the expiry nudge's job --------------------------------------------------------------------
class Nudger:
    def __init__(self, answers: Sequence[bool | Exception]) -> None:
        self.answers, self.seen = list(answers), []

    async def tick(self, uid: str, now: datetime) -> bool:
        self.seen.append(uid)
        got = self.answers.pop(0)
        if isinstance(got, Exception):
            raise got
        return got


async def test_the_expiry_job_counts_what_it_sent_and_one_owners_failure_stops_no_one() -> None:
    nudger = Nudger([True, RuntimeError("down"), False])
    job = ExpiryJob(nudger, lambda: datetime(2026, 12, 1, 3, 30, tzinfo=UTC))  # type: ignore[arg-type]
    assert await job.run(["a", "b", "c"]) == {"sent": 1, "failed": 1}
    assert nudger.seen == ["a", "b", "c"] and job.name == "expiry_nudge"


async def test_without_a_token_key_nothing_is_kept_and_no_expiry_nudge_runs(
    settings: Settings,
) -> None:
    async with running(settings) as (app, c):
        assert EXPIRY_JOB not in app.state.helpers_clock.job_names
        assert "meals_sweep" not in {j.name for j in tick_jobs(app)}
        r = await c.post("/v1/kitchen/meals", json=_meal())
        assert (r.status_code, r.json()["error"]) == (409, "not_sealed")
        w = await c.post("/v1/kitchen/water")
        assert (w.status_code, w.json()["error"]) == (409, "not_sealed")  # the log is off


async def test_the_kitchen_coaches_switched_off_leave_r9_out(settings: Settings) -> None:
    async with running(sealed(settings, kitchen_vision_enabled=False)) as (app, c):
        st = app.state
        assert st.kitchen_vision is None and EXPIRY_JOB not in st.helpers_clock.job_names
        assert (await c.get("/v1/kitchen/stock")).json()["error"] == "kitchen_off"
        assert "meals" not in {t.name for t in st.gateway.registry.specs()}
        assert "kitchen_meals" not in set(st.privacy.registry.ids())
        assert st.r11_parts["kitchen"].brief[0]._stock is None  # noqa: SLF001


def test_a_bare_app_wires_its_own_stores_and_no_water_log(settings: Settings) -> None:
    """Without R11's parts (helpers off) the kitchen's own stores stand in; the water log needs
    the nudges part, so its route answers 501 there; no clock job without the parts."""
    app = FastAPI()
    k = wire_r9(app, settings, MemoryDocs(), None, lambda: datetime.now(UTC))
    assert k is not None and k.kitchen is not None and k.water is None
    assert r9_clock_jobs(settings, {}) == ()
