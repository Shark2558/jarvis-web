# tests/test_r9_b_stock.py -- R9 builder B, row 176 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1,
# 4.5, D7, D8; ROWS.md: the workbook's one check, word for word, "Cook a dish; its items go
# down."): the pantry's stock rules (jarvis.helpers.kitchen.stock), the brief's kitchen line, the
# expiry nudge (jarvis.helpers.nudges.expiry) and the stock routes once B's port is wired.
#   - an R11 kitchen document (no `stock`) and an I0 stock line (no `full_grams`) read unchanged,
#     and keep every other field through a change (the seam S6 and B's contract line);
#   - a cooked recipe takes each matched ingredient down by its grams x the portion, or one level
#     when the pantry has no amount; "Running low" at or below a quarter; "Use soon" within 2 days;
#   - every rule returns a new Kitchen (the old one is never changed); a name not in the pantry is
#     refused; a stock line whose name left the pantry is never shown;
#   - the nudge: off by default, inside his window, once a day, one fixed sentence.
# Synthetic data only.
from __future__ import annotations

import json
import logging
from datetime import UTC, date, datetime, timedelta
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from r9_fakes import KEY, UID, Clock, stores

from jarvis.config import Settings
from jarvis.helpers.kitchen.models import Ingredient, Kitchen, Recipe, Stock
from jarvis.helpers.kitchen.stock import LOW_SHARE, SOON_DAYS, PantryStock, StockLine, stock_line
from jarvis.helpers.kitchen.store import KitchenStore
from jarvis.keyring import Keyring
from jarvis.meals.ports import StockBrief, StockRules, StockWarnings
from jarvis.meals.words import IN_DOUBT, RUNNING_LOW, USE_SOON, kitchen_hits
from jarvis.storage.docs import MemoryDocs, Set

TODAY = date(2026, 12, 1)
RULES = PantryStock()
TOKEN = "r9-b-made-up-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}
R11_DOC = {
    "pantry": ["Rice", "toor dal", "Tomatoes", "curd", "Milk"],
    "prefs": {"diet": "veg", "spice": 2, "oil": 1, "cuisines": ["South Indian"], "note": ""},
    "recipes": [],
    "blocks": {"cooking_at": "19:00", "cooking_minutes": 45, "washing_at": "20:30",
               "washing_minutes": 15, "days": []},
}  # fmt: skip


def _recipe(*items: tuple[str, int], rid: str = "sambar0001") -> Recipe:
    return Recipe(
        id=rid,
        title="Sambar",
        diet="veg",
        minutes=40,
        ingredients=tuple(Ingredient(name=n, grams=g) for n, g in items),
        steps=("Cook the dal.",),
    )


def _kitchen(**stock: dict[str, Any]) -> Kitchen:
    lines = [{"name": n, **v} for n, v in stock.items()]
    return Kitchen.model_validate({**R11_DOC, "stock": lines})


def _line(k: Kitchen, name: str) -> Stock | None:
    return next((s for s in k.stock if s.name.casefold() == name.casefold()), None)


async def _stored(doc: dict[str, Any], uid: str = UID) -> tuple[KitchenStore, MemoryDocs]:
    docs, ring = MemoryDocs(), Keyring(KEY)
    blob = ring.cipher("kitchen").encrypt(json.dumps(doc).encode(), aad=f"kitchen/{uid}/v1")
    await docs.write([Set(f"jarvis_kitchen/{uid}", {"v": 1, "kid": "k1", "blob": blob, "rev": 4})])
    return KitchenStore(docs, ring, now=Clock()), docs


# ---- the seam: old documents read unchanged ------------------------------------------------------
async def test_an_r11_kitchen_document_reads_unchanged_and_keeps_every_field_through_a_change() -> (
    None
):
    store, _ = await _stored(R11_DOC)
    k = await store.load(UID)
    assert k == Kitchen.model_validate(R11_DOC) and k.stock == ()
    assert RULES.warnings(k, TODAY) == StockWarnings()  # no stock: nothing to say
    after = await store.change(UID, lambda old: RULES.set(old, {"name": "rice", "level": "low"}))
    again = await store.load(UID)
    assert again == after and again.stock == (Stock(name="Rice", level="low"),)
    assert again.model_dump(exclude={"stock"}) == k.model_dump(exclude={"stock"})


async def test_an_i0_stock_line_without_full_grams_reads_unchanged() -> None:
    old = {**R11_DOC, "stock": [{"name": "Milk", "level": "half", "grams": None,
                                 "best_before": "2026-12-02"}]}  # fmt: skip
    store, _ = await _stored(old)
    k = await store.load(UID)
    assert k.stock == (Stock(name="Milk", level="half", best_before="2026-12-02"),)
    assert k.stock[0].full_grams is None
    assert RULES.warnings(k, TODAY) == StockWarnings(soon=("Milk",))


def test_pantry_stock_is_the_ports_rules() -> None:
    rules: StockRules = PantryStock()  # mypy holds it to the port
    brief: StockBrief = StockLine(KitchenStore(MemoryDocs(), None, now=Clock()), PantryStock())
    assert callable(rules.deduct) and callable(brief.line)
    assert LOW_SHARE == 0.25 and SOON_DAYS == 2


# ---- his changes: set ----------------------------------------------------------------------------
def test_he_sets_a_level_grams_or_a_best_before_day_on_a_pantry_item() -> None:
    k = Kitchen.model_validate(R11_DOC)
    a = RULES.set(k, {"name": "RICE", "level": "half"})
    assert _line(a, "rice") == Stock(name="Rice", level="half")  # the pantry's own spelling
    b = RULES.set(a, {"name": "rice", "grams": 1000})
    assert _line(b, "rice") == Stock(name="Rice", grams=1000, full_grams=1000)  # grams replace it
    c = RULES.set(b, {"name": "rice", "best_before": "2027-01-15"})
    assert _line(c, "rice") == Stock(name="Rice", grams=1000, full_grams=1000,
                                     best_before="2027-01-15")  # fmt: skip
    d = RULES.set(c, {"name": "rice", "level": "full"})
    assert _line(d, "rice") == Stock(name="Rice", level="full", best_before="2027-01-15")
    e = RULES.set(d, {"name": "rice", "level": None, "best_before": None})
    assert e.stock == ()  # nothing left to say about it: the line goes
    assert k.stock == () and _line(a, "rice") == Stock(name="Rice", level="half")  # never mutated


def test_a_tomato_line_matches_tomatoes_in_the_pantry_and_curd_is_yogurt() -> None:
    k = Kitchen.model_validate(R11_DOC)
    assert _line(RULES.set(k, {"name": "tomato", "level": "low"}), "Tomatoes") is not None
    assert _line(RULES.set(k, {"name": "yogurt", "level": "out"}), "curd") is not None


@pytest.mark.parametrize(
    "raw",
    [
        {"name": "saffron", "level": "low"},  # not in his pantry
        {"name": "rice", "level": "plenty"},
        {"name": "rice", "grams": -1},
        {"name": "rice", "grams": True},
        {"name": "rice", "grams": 2.5},
        {"name": "rice", "grams": 10**7},
        {"name": "rice", "level": "low", "grams": 200},  # a level or grams, never both
        {"name": "rice", "best_before": "15/01/2027"},
        {"name": "rice", "best_before": "2027-02-30"},
        {"name": "rice", "colour": "white"},
        {"level": "low"},
        {"name": 7, "level": "low"},
        ["rice", "low"],
    ],
)
def test_a_change_that_isnt_one_is_refused_in_plain_words(raw: Any) -> None:
    with pytest.raises(ValueError):
        RULES.set(Kitchen.model_validate(R11_DOC), raw)


# ---- row 176's one check: "Cook a dish; its items go down." --------------------------------------
def test_cook_a_dish_its_items_go_down() -> None:
    k = RULES.set(Kitchen.model_validate(R11_DOC), {"name": "toor dal", "grams": 1000})
    k = RULES.set(k, {"name": "Tomatoes", "level": "full"})
    sambar = _recipe(("toor dal", 100), ("tomato", 150), ("tamarind", 20), ("Rice", 0 + 1))
    cooked = RULES.deduct(k, sambar, 1.5)
    assert _line(cooked, "toor dal") == Stock(name="toor dal", grams=850, full_grams=1000)
    assert _line(cooked, "Tomatoes") == Stock(name="Tomatoes", level="half")  # one step down
    assert _line(cooked, "Rice") == Stock(name="Rice", level="half")  # no amount: one step
    assert _line(cooked, "tamarind") is None  # not in his pantry: nothing to take down
    assert _line(k, "toor dal") == Stock(name="toor dal", grams=1000, full_grams=1000)  # unchanged


def test_cooking_again_and_again_runs_an_item_low_then_out_and_never_below_nothing() -> None:
    k = RULES.set(Kitchen.model_validate(R11_DOC), {"name": "toor dal", "grams": 1000})
    k = RULES.set(k, {"name": "Milk", "level": "half"})
    dal = _recipe(("toor dal", 250), ("milk", 100))
    levels, grams = [], []
    for _ in range(5):
        k = RULES.deduct(k, dal, 1.0)
        line_dal, line_milk = _line(k, "toor dal"), _line(k, "Milk")
        assert line_dal is not None and line_milk is not None
        grams.append(line_dal.grams)
        levels.append(line_milk.level)
    assert grams == [750, 500, 250, 0, 0]
    assert levels == ["low", "out", "out", "out", "out"]
    assert RULES.warnings(k, TODAY).low == ("toor dal", "Milk")


def test_a_recipe_naming_one_item_twice_takes_both_amounts_and_one_level_step() -> None:
    k = RULES.set(Kitchen.model_validate(R11_DOC), {"name": "toor dal", "grams": 500})
    k = RULES.set(k, {"name": "Tomatoes", "level": "full"})
    got = RULES.deduct(k, _recipe(("toor dal", 50), ("Toor Dal", 70), ("tomato", 1),
                                  ("tomatoes", 1)), 1.0)  # fmt: skip
    assert _line(got, "toor dal") == Stock(name="toor dal", grams=380, full_grams=500)
    assert _line(got, "Tomatoes") == Stock(name="Tomatoes", level="half")


@pytest.mark.parametrize("portion", [0.0, 0.1, 4.5, float("nan"), float("inf"), True, "1"])
def test_a_portion_outside_a_quarter_to_four_servings_is_refused(portion: Any) -> None:
    with pytest.raises(ValueError):
        RULES.deduct(Kitchen.model_validate(R11_DOC), _recipe(("rice", 100)), portion)


# ---- the warnings ------------------------------------------------------------------------------
def test_running_low_at_or_below_a_quarter_and_use_soon_within_two_days() -> None:
    k = _kitchen(
        Rice={"grams": 250, "full_grams": 1000},  # a quarter: low
        **{"toor dal": {"grams": 251, "full_grams": 1000}},  # just above: not low
        Tomatoes={"level": "low"},
        curd={"level": "out", "best_before": "2026-12-04"},  # 3 days: not soon yet
        Milk={"level": "half", "best_before": "2026-12-03"},  # 2 days: soon
    )
    w = RULES.warnings(k, TODAY)
    assert w.low == ("Rice", "Tomatoes", "curd") and w.soon == ("Milk",)
    later = RULES.warnings(k, TODAY + timedelta(days=1))
    assert later.soon == ("curd", "Milk")
    past = RULES.warnings(k, date(2026, 12, 9))  # past its day: still "use soon", never "safe"
    assert past.soon == ("curd", "Milk")


def test_a_stock_line_whose_name_left_the_pantry_is_never_shown_and_goes_at_the_next_change() -> (
    None
):
    k = _kitchen(Milk={"level": "low"}, Rice={"level": "low"})
    gone = k.model_copy(update={"pantry": ("Rice",)})  # R11's pantry tools don't know the stock
    assert RULES.warnings(gone, TODAY).low == ("Rice",)
    tidied = RULES.set(gone, {"name": "rice", "level": "half"})
    assert [s.name for s in tidied.stock] == ["Rice"]


# ---- the brief's line ----------------------------------------------------------------------------
def test_the_brief_line_names_what_is_low_and_what_to_use_soon_or_says_nothing() -> None:
    assert stock_line(StockWarnings()) is None
    assert stock_line(StockWarnings(low=("rice",))) == f"{RUNNING_LOW}: rice."
    assert stock_line(StockWarnings(soon=("curd",))) == f"{USE_SOON}: curd."
    both = stock_line(StockWarnings(low=("rice", "toor dal"), soon=("curd",)))
    assert both == "Running low: rice, toor dal; use soon: curd."
    many = stock_line(StockWarnings(low=tuple(f"item {i}" for i in range(9))))
    assert many == "Running low: item 0, item 1, item 2, item 3 and 5 more."
    for line in (both, many):
        assert line is not None and kitchen_hits(line) == [] and len(line) <= 160


async def test_the_stock_line_reads_his_kitchen_and_is_none_without_a_key() -> None:
    lines = [{"name": "Rice", "level": "low"}, {"name": "Milk", "best_before": "2026-12-02"}]
    store, _ = await _stored({**R11_DOC, "stock": lines})
    assert await StockLine(store, RULES).line(UID, TODAY) == "Running low: Rice; use soon: Milk."
    assert await StockLine(store, RULES).line(UID, date(2026, 11, 20)) == "Running low: Rice."
    off = KitchenStore(MemoryDocs(), None, now=Clock())
    assert await StockLine(off, RULES).line(UID, TODAY) is None


async def test_the_brief_gives_the_stock_line_first() -> None:
    from zoneinfo import ZoneInfo

    from jarvis.helpers.kitchen.brief import KitchenBrief

    class Spend:
        class store:  # noqa: N801 - the shape SpendService has
            sealed = False

    store, _ = await _stored({**R11_DOC, "stock": [{"name": "Rice", "level": "out"}]})
    brief = KitchenBrief(Spend(), stock=StockLine(store, RULES))  # type: ignore[arg-type]
    assert await brief.lines(UID, ZoneInfo("Asia/Kolkata"), TODAY) == ["Running low: Rice."]


# ---- the expiry nudge ----------------------------------------------------------------------------
@pytest.fixture
def rig() -> Any:
    from r11_fakes_c import part

    return part(at=datetime(2026, 12, 1, 6, 0, tzinfo=UTC))  # Tuesday 11:30 in Kolkata


async def _nudger(rig: Any, doc: dict[str, Any]) -> Any:
    from r11_fakes import UID as OWNER

    from jarvis.helpers.nudges.expiry import ExpiryNudger

    store, _ = await _stored(doc, OWNER)
    return ExpiryNudger(rig.part.services["service"], store, RULES)


async def _switch_on(rig: Any, **window: Any) -> None:
    from r11_fakes import UID as OWNER

    svc = rig.part.services["service"]
    await svc.store.change(OWNER, lambda s: s.changed("nudge_expiry", {"on": True, **window}))


SOON_DOC = {**R11_DOC, "stock": [{"name": "Milk", "best_before": "2026-12-02"},
                                 {"name": "curd", "best_before": "2026-12-03"},
                                 {"name": "Rice", "level": "low"}]}  # fmt: skip


async def test_the_expiry_nudge_is_off_until_he_switches_it_on_then_once_a_day(
    rig: Any, caplog: pytest.LogCaptureFixture
) -> None:
    from r11_fakes import UID as OWNER

    from jarvis.helpers.nudges.expiry import KIND, TEXT

    nudger = await _nudger(rig, SOON_DOC)
    now = rig.clock()
    assert await nudger.tick(OWNER, now) is False and rig.notifier.calls == []  # off by default
    await _switch_on(rig)
    with caplog.at_level(logging.DEBUG):
        assert await nudger.tick(OWNER, now) is True
    assert await nudger.tick(OWNER, now + timedelta(minutes=5)) is False  # once a day
    assert [c[1:3] for c in rig.notifier.calls] == [(KIND, "Use soon: curd, Milk.")]  # pantry order
    assert TEXT == USE_SOON and kitchen_hits(rig.notifier.calls[0][2]) == []
    assert not any(
        "Milk" in r.getMessage() + json.dumps(vars(r), default=str) for r in caplog.records
    )  # fmt: skip  (no pantry name in a log line)
    rig.clock.at = rig.clock.at + timedelta(days=1)
    assert await nudger.tick(OWNER, rig.clock()) is True  # the next day, once again


async def test_the_expiry_nudge_says_nothing_outside_his_window_or_with_nothing_to_use_soon(
    rig: Any,
) -> None:
    from r11_fakes import UID as OWNER

    await _switch_on(rig, start="14:00", end="18:00")
    nudger = await _nudger(rig, SOON_DOC)
    assert await nudger.tick(OWNER, rig.clock()) is False
    await _switch_on(rig)
    quiet = await _nudger(rig, {**R11_DOC, "stock": [{"name": "Rice", "level": "low"}]})
    assert await quiet.tick(OWNER, rig.clock()) is False  # running low alone: the brief says it
    assert rig.notifier.calls == []


async def test_the_expiry_nudge_without_a_readable_kitchen_sends_nothing(rig: Any) -> None:
    from r11_fakes import UID as OWNER

    from jarvis.helpers.nudges.expiry import ExpiryNudger

    await _switch_on(rig)
    off = ExpiryNudger(rig.part.services["service"], KitchenStore(MemoryDocs(), None,
                                                                  now=Clock()), RULES)  # fmt: skip
    assert await off.tick(OWNER, rig.clock()) is False and rig.notifier.calls == []


def test_the_words_are_plain_and_never_a_judgement_of_safety() -> None:
    from jarvis.helpers.kitchen import stock as S

    assert kitchen_hits(IN_DOUBT) == [] and all(kitchen_hits(w) == [] for w in S.WORDS)


# ---- the routes once B's port is wired -----------------------------------------------------------
def _client(settings: Settings) -> tuple[TestClient, KitchenStore]:
    from jarvis.api.kitchen_vision import KitchenVisionApp
    from jarvis.api.r9_wiring import install_r9_routes

    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    install_r9_routes(app)
    meals, dishes, products = stores()
    kitchen = KitchenStore(MemoryDocs(), Keyring(KEY), now=Clock())
    app.state.kitchen_vision = KitchenVisionApp(meals, dishes, products, kitchen=kitchen,
                                                stock=PantryStock(), now=Clock())  # fmt: skip
    return TestClient(app), kitchen


async def test_the_stock_routes_answer_from_the_rules(settings: Settings) -> None:
    from jarvis.api.identity import primary_user_id

    client, kitchen = _client(settings)
    owner = primary_user_id(client.app.state.settings)  # type: ignore[attr-defined]
    await kitchen.change(owner, lambda _: Kitchen.model_validate(R11_DOC))
    with client as c:
        empty = {"stock": [], "low": [], "soon": []}
        assert c.get("/v1/kitchen/stock", headers=AUTH).json() == empty
        milk = {"name": "milk", "best_before": "2026-12-02"}
        put = c.put("/v1/kitchen/stock", headers=AUTH, json=milk)
        assert put.status_code == 200, put.text
        kept = {"name": "Milk", "level": None, "grams": None, "best_before": "2026-12-02"}
        assert put.json()["stock"] == [{**kept, "full_grams": None}]
        got = c.get("/v1/kitchen/stock", headers=AUTH).json()
        assert got["soon"] == ["Milk"] and got["low"] == []
        bad = c.put("/v1/kitchen/stock", headers=AUTH, json={"name": "saffron", "level": "low"})
        assert bad.status_code == 422 and bad.json()["error"] == "bad_request"
