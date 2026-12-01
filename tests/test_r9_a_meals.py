# tests/test_r9_a_meals.py -- R9 builder A (docs/plans/r9-kitchen.md v9.0.1 sections 2.1, 4.4, 6,
# 8; rows 241 and 245): the starter dishes and the plate table (their data, sources and words),
# the phone's two coaches through the REAL modules in Node (tests/fixtures/r9/meals_a.mjs: the
# suggestions' top-1 and top-5 on 30 synthetic dishes, "Name this dish", a correction learned,
# nothing kept before Confirm, the taps, the light and blur stops; the plate's split against its
# truth, every starter dish's groups, an unlisted dish asked, his drag wins), the JS copies kept
# equal to the data files, the dish library's server half, and logging a confirmed meal (its rough
# values worked out on the server, a cooked recipe taking the pantry down once).
from __future__ import annotations

import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from r9_fakes import FIXTURES, KEY, STATIC, UID, Clock, fingerprint, product, run_node, stores

from jarvis.coach.usecases import BY_ID, parse_tally
from jarvis.config import Settings
from jarvis.helpers.kitchen.models import Ingredient, Kitchen, Recipe
from jarvis.helpers.kitchen.nutrition import Nutrition
from jarvis.helpers.kitchen.store import KitchenStore
from jarvis.keyring import Keyring
from jarvis.meals import words
from jarvis.meals.dishes import DishLibrary, StarterList, split_name
from jarvis.meals.models import FOOD_GROUPS, Fingerprint
from jarvis.meals.plate import PlateFile
from jarvis.meals.ports import NotBuilt
from jarvis.meals.service import CONFIRM_FIRST, MealService
from jarvis.storage.docs import MemoryDocs
from jarvis.vision.results import MEASURE_BANDS

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "src" / "jarvis" / "meals" / "data"
MEALS = FIXTURES / "meals_a.mjs"
TOKEN = "r9-a-made-up-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}
AT = "2026-12-01T11:30:00+05:30"


def _node(call: str, **o: Any) -> Any:
    return run_node(MEALS, f"mod.{call}", o)


def _marked(name: str, mark: str) -> Any:
    js = (STATIC / name).read_text(encoding="utf-8")
    m = re.search(rf"/\*{mark}-BEGIN\*/(.*?)/\*{mark}-END\*/", js, re.S)
    assert m is not None, (name, mark)
    return json.loads(m.group(1))


def _texts(view: list[dict[str, Any]]) -> list[str]:
    out = [str(v) for w in view for k, v in w.items() if k not in ("kind", "items")]
    return out + [str(i["text"]) for w in view for i in w.get("items", [])]


# ---- the starter dishes and the plate table ------------------------------------------------------
def test_the_starter_list_covers_the_regions_with_groups_and_known_ingredients() -> None:
    raw = json.loads((DATA / "starter_dishes.json").read_text("utf-8"))["dishes"]
    found = StarterList().all()
    assert len(found) == len(raw) >= 60
    assert {d["region"] for d in raw} == {"all", "north", "south", "east", "west"}
    assert len({d.id for d in found}) == len(found)
    names = [n.casefold() for d in found for n in (d.name, *d.aliases)]
    assert len(names) == len(set(names))  # a name or alias is one dish
    nutrition = Nutrition.load()
    for d, r in zip(found, raw, strict=True):
        assert set(d.groups) <= set(FOOD_GROUPS) and abs(sum(d.groups.values()) - 1) < 0.011, d.id
        assert r["bands"] and set(r["bands"]) <= set(MEASURE_BANDS), d.id
        made = nutrition.dish([Ingredient(name=k, grams=v) for k, v in d.grams.items()])
        assert made.installed and made.unmatched == () and made.totals["kcal"] > 0, d.id
    assert words.scan(names) == []  # no dish name says anything medical


def test_a_dish_is_found_by_name_or_alias_and_a_name_of_dishes_by_its_parts() -> None:
    s = StarterList()
    assert s.find("  ROTI ").name == "Chapati" and s.find("Granny special") is None  # type: ignore[union-attr]
    assert split_name("Rice, dal and cabbage thoran") == ("Rice", "dal", "cabbage thoran")
    parts = s.parts("Rice, dal and cabbage thoran")
    assert parts is not None and [p.id for p in parts] == ["rice", "dal", "thoran"]
    assert s.parts("Rice and granny special") is None  # a part it doesn't know is never guessed
    grams = s.grams("Rice with curd")
    assert grams is not None and grams["rice"] == 75 and grams["yogurt"] == 100
    groups = s.groups("Rice with curd")
    assert groups is not None and abs(sum(groups.values()) - 1) < 0.01
    assert groups["cereals"] == pytest.approx(75 / 175, abs=0.01)
    assert s.link("idli") == "starter:idli" and s.link("Rice and dal") is None


def test_a_broken_starter_file_is_an_empty_list(tmp_path: Path) -> None:
    bad = tmp_path / "starters.json"
    bad.write_text('{"dishes": [{"id": "x!", "name": "Nope"}]}', encoding="utf-8")
    assert StarterList(bad).all() == () and StarterList(tmp_path / "none.json").find("Rice") is None


def test_the_plate_table_is_icmr_nins_day_with_its_source_and_pages() -> None:
    raw = json.loads((DATA / "plate_table.json").read_text("utf-8"))
    ref = PlateFile().reference()
    assert ref is not None and set(ref.shares) == set(FOOD_GROUPS)
    assert dict(ref.shares) == {"veg_fruit": 0.42, "cereals": 0.21, "pulses_meat": 0.07,
                                "milk_curd": 0.25, "fats": 0.05}  # fmt: skip
    g = raw["grams"]
    day = sum(g.values())
    assert 1_150 <= day <= 1_250  # "about 1,200 g" for about 2,000 kcal
    worked = {"veg_fruit": g["vegetables"] + g["fruits"], "cereals": g["cereals"],
              "pulses_meat": g["pulses"], "milk_curd": g["milk_curd"],
              "fats": g["nuts_seeds"] + g["fats_oils"]}  # fmt: skip
    assert {k: round(v / day, 2) for k, v in worked.items()} == dict(ref.shares)
    assert "ICMR-National Institute of Nutrition" in ref.source and "2024" in ref.source
    assert "page 6" in ref.source and "page 7" in ref.source
    assert ref.url.startswith("https://www.nin.res.in/")


def test_the_plate_reads_groups_from_the_starter_list_and_asks_for_the_rest(
    tmp_path: Path,
) -> None:
    @dataclass
    class Key:
        def group_of(self, item: str) -> str | None:
            return {"rice": "cereals", "toor dal": "pulses_meat"}.get(item)

    plate = PlateFile(starters=StarterList(), foods=Key())
    assert dict(plate.groups_of("Idli") or {}) == {"cereals": 0.75, "pulses_meat": 0.25}
    assert plate.groups_of("Granny special") is None and PlateFile().groups_of("Idli") is None
    recipe = Recipe(id="abcd1234", title="Dal rice", diet="veg", minutes=30, steps=("Cook.",),
                    ingredients=(Ingredient(name="rice", grams=150), Ingredient(name="toor dal",
                                 grams=50), Ingredient(name="salt", grams=5)))  # fmt: skip
    assert dict(plate.groups_of_recipe(recipe) or {}) == {"cereals": 0.75, "pulses_meat": 0.25}
    assert PlateFile(starters=StarterList()).groups_of_recipe(recipe) is None  # no key wired
    (tmp_path / "t.json").write_text('{"shares": {"cereals": 2}}', encoding="utf-8")
    assert PlateFile(tmp_path / "t.json").reference() is None


def test_the_phones_copies_equal_the_data_files() -> None:
    raw = json.loads((DATA / "starter_dishes.json").read_text("utf-8"))["dishes"]
    assert _marked("console-coach-dish.js", "STARTERS") == sorted(
        (d["name"] for d in raw), key=str.lower
    )
    want = [{"k": [d["name"].lower(), *(a.lower() for a in d["aliases"])], "g": d["groups"],
             "b": d["bands"], "w": sum(d["grams"].values())} for d in raw]  # fmt: skip
    assert _marked("console-coach-plate.js", "STARTERS") == want
    ref = PlateFile().reference()
    assert ref is not None
    guide = _marked("console-coach-plate.js", "GUIDE")
    assert (
        guide == {g: round(v * 100) for g, v in ref.shares.items()} and sum(guide.values()) == 100
    )
    plate_js = (STATIC / "console-coach-plate.js").read_text(encoding="utf-8")
    assert words.PLATE_SOURCE in plate_js and words.NOT_MEDICAL_PLATE in plate_js
    assert words.NAME_THIS_DISH in (STATIC / "console-coach-dish.js").read_text(encoding="utf-8")


# ---- row 241: the dish coach (Node) --------------------------------------------------------------
def test_the_dish_and_plate_use_cases_register_their_registry_tasks() -> None:
    got = run_node(FIXTURES / "still.mjs", "mod.registered",
                   ["console-coach-dish.js", "console-coach-plate.js"])  # fmt: skip
    assert [(g["id"], tuple(g["tasks"])) for g in got] == [
        ("dish", BY_ID["dish"].tasks), ("plate", BY_ID["plate"].tasks)]  # fmt: skip
    assert all(g["tally"] is None for g in got)  # nothing kept from a Result alone


def test_the_plate_use_case_registers_measure_and_quality() -> None:
    assert BY_ID["plate"].tasks == ("measure", "quality") and BY_ID["plate"].mode == "still"


@pytest.mark.parametrize("seed", [7, 2])
def test_three_confirmed_photos_put_the_right_dish_first_and_in_the_five(seed: int) -> None:
    got = _node("dishBench", seed=seed)
    assert got["n"] == 90 and got["top5"] >= 0.9 and got["top1"] >= 0.7, got


def test_a_dish_he_never_logged_says_name_this_dish_and_never_guesses() -> None:
    got = _node("dishUnknown")
    assert got["firstTip"] == words.NAME_THIS_DISH and got["tally"] is None
    assert got["listed"] == len(StarterList().all())  # the starter list to pick from


def test_his_correction_is_learned_and_the_next_photo_suggests_it_first() -> None:
    got = _node("dishLearns")
    assert got["first"][0] == "Olan" and "Avial" in got["first"]
    assert got["tally"]["corrected"] == 1 and got["tally"]["first_right"] == 0
    assert got["next"][0] == "Avial"


@pytest.mark.parametrize(
    ("pick", "want"),
    [
        ("first", {"first_right": 1, "in_top5": 1, "corrected": 0, "named": 0, "taps": 1}),
        ("second", {"first_right": 0, "in_top5": 1, "corrected": 1, "named": 0, "taps": 2}),
        ("typed", {"first_right": 0, "in_top5": 0, "corrected": 1, "named": 0, "taps": 3}),
        ("added", {"first_right": 1, "in_top5": 1, "corrected": 0, "named": 1, "dishes": 2}),
    ],
)
def test_nothing_is_kept_before_confirm_and_the_tally_counts_his_edits(
    pick: str, want: dict[str, int]
) -> None:
    got = _node("dishConfirm", pick=pick)
    assert got["before"]["tally"] is None  # nothing kept before Confirm
    assert words.NOTHING_KEPT in _texts(got["before"]["view"])
    tally = got["after"]["tally"]
    assert {k: tally[k] for k in want} == want and parse_tally("dish", tally) is not None
    assert tally["ended_at"] - tally["started_at"] == 25  # the logging time


def test_a_right_first_suggestion_takes_at_most_three_taps_and_the_panes_count_wins() -> None:
    assert _node("dishConfirm", pick="first")["after"]["tally"]["taps"] <= 3
    tally = _node("dishConfirm", pick="first", taps=2, asked=True)["after"]["tally"]
    assert tally["taps"] == 2 and tally["asked"] is True


@pytest.mark.parametrize(
    ("light", "sharp", "said"),
    [
        (0.05, 0.5, "too dark"),
        (0.98, 0.5, "too bright"),
        (0.6, 0.01, "blurred"),
    ],
)
def test_a_photo_it_cannot_read_says_why_and_suggests_nothing(
    light: float, sharp: float, said: str
) -> None:
    got = _node("dishQuality", light=light, sharp=sharp)
    assert said in got["view"][0]["text"] and got["tally"] is None
    assert not any(w["kind"] == "checklist" for w in got["view"])
    assert _node("dishQuality")["view"][1]["kind"] == "checklist"  # a good photo: suggestions


# ---- row 245: the plate coach (Node) -------------------------------------------------------------
def test_the_plates_colour_split_is_within_ten_points_of_the_truth() -> None:
    plates = _node("plateBench")
    assert len(plates) == 40 and max(p["err"] for p in plates) <= 10, plates


def test_each_starter_dish_takes_its_groups_from_the_table_and_an_unlisted_one_asks() -> None:
    got = _node("plateEach")
    for d in got["dishes"]:
        for g in FOOD_GROUPS:
            assert abs(d["pct"][g] - round(100 * d["groups"].get(g, 0))) <= 1, d
    head = got["unlisted"]["view"][0]
    assert head["kind"] == "tip" and "Granny special mix" in head["text"]
    bars = [w for w in got["unlisted"]["view"] if w["kind"] == "bar"]
    assert {w["group"]: w["n"] for w in bars}["cereals"] == 100  # the rice it knows


def test_his_drag_always_wins_and_only_a_saved_plate_is_kept() -> None:
    dishes = [{"name": "Rice", "portion": 1.5}, {"name": "Sambar"}, {"name": "Thoran"}]
    shares = {"white": 0.45, "orange": 0.3, "light_green": 0.2}
    before = _node("plateSession", dishes=dishes, shares=shares)
    assert before["tally"] is None
    got = _node("plateSession", dishes=dishes, shares=shares, edits={"veg_fruit": 30}, saved=True)
    tally = got["tally"]
    assert tally["veg_fruit"] == 30 and tally["edited"] is True and tally["unlisted"] == 0
    assert sum(tally[g] for g in FOOD_GROUPS) == 100 and parse_tally("plate", tally) is not None
    mine = _node("plateSession", dishes=[{"name": "Granny mix"}],
                 groups={"Granny mix": {"pulses_meat": 1}}, saved=True)  # fmt: skip
    assert mine["tally"]["pulses_meat"] == 100  # his answer for a dish it didn't know


def test_the_plate_card_names_its_source_and_says_nothing_medical() -> None:
    by_colour = _node("plateSession", dishes=[{"name": "Rice"}, {"name": "Dal"}],
                      shares={"white": 0.6, "yellow": 0.3})  # fmt: skip
    by_portion = _node("plateSession", dishes=[{"name": "Rice"}, {"name": "Dal"}])
    for got in (by_colour, by_portion):
        texts = _texts(got["view"])
        assert words.PLATE_SOURCE in texts and any(words.NOT_MEDICAL_PLATE in t for t in texts)
        assert words.scan(texts) == [] and len(got["view"]) <= 8
    assert (
        "colours" in _texts(by_colour["view"])[-1] and "portions" in _texts(by_portion["view"])[-1]
    )
    assert _texts(by_colour["view"])[0].endswith("than the guide's day.")


# ---- the dish library's server half --------------------------------------------------------------
async def test_the_library_learns_a_confirmed_photo_with_its_starter_link(
    caplog: pytest.LogCaptureFixture,
) -> None:
    _, dishes, _ = stores()
    library = DishLibrary(dishes, StarterList())
    with caplog.at_level(logging.INFO):
        idli = await library.learn(UID, "  idli ", Fingerprint.model_validate(fingerprint(1)), None)
        mine = await library.learn(UID, "Granny mix", Fingerprint.model_validate(fingerprint(2)),
                                   None)  # fmt: skip
        again = await library.learn(UID, "IDLI", Fingerprint.model_validate(fingerprint(3)), None)
    assert (idli.link, mine.link, again.name, len(again.prints)) == ("starter:idli", None,
                                                                    "idli", 2)  # fmt: skip
    assert sum(len(p.dishes) for p in await library.pages(UID)) == 2
    assert await library.forget(UID, "granny MIX") and not await library.forget(UID, "Nope")
    logged = " ".join(r.getMessage() + str(r.__dict__) for r in caplog.records)
    assert "idli" not in logged.lower() and "Granny" not in logged
    with pytest.raises(ValueError):
        await library.learn(UID, "   ", Fingerprint.model_validate(fingerprint(4)), None)


# ---- logging a confirmed meal --------------------------------------------------------------------
@dataclass
class Rules:
    """A stand-in for builder B's `StockRules`: records each deduction."""

    calls: list[tuple[str, float]] = field(default_factory=list)
    fail: bool = False

    def deduct(self, kitchen: Kitchen, recipe: Recipe, portion: float) -> Kitchen:
        if self.fail:
            raise NotBuilt()
        self.calls.append((recipe.id, portion))
        return kitchen


RECIPE = Recipe(id="dalrice01", title="Dal and rice", diet="veg", minutes=40, steps=("Cook.",),
                ingredients=(Ingredient(name="rice", grams=150), Ingredient(name="toor dal",
                             grams=60)))  # fmt: skip


async def _service(**over: Any) -> tuple[MealService, Any, Any, KitchenStore]:
    docs = MemoryDocs()
    meals, _, products = stores(docs)
    kitchen = KitchenStore(docs, Keyring(KEY), now=Clock())
    await kitchen.change(UID, lambda k: k.model_copy(update={"recipes": (RECIPE,)}))
    args: dict[str, Any] = {"nutrition": Nutrition.load(), "starters": StarterList(),
                            "products": products, "kitchen": kitchen, "stock": Rules()}  # fmt: skip
    return MealService(meals, **{**args, **over}), meals, products, kitchen


def _raw(*dishes: dict[str, Any], **over: Any) -> dict[str, Any]:
    return {"confirmed": True, "at": AT, "slot": "lunch", "dishes": list(dishes), **over}


async def test_a_meal_is_kept_only_once_he_confirmed_it() -> None:
    service, meals, _, _ = await _service()
    unconfirmed = (
        _raw({"name": "Idli"}, confirmed=False),
        _raw({"name": "Idli"}, confirmed="yes"),
        {k: v for k, v in _raw({"name": "Idli"}).items() if k != "confirmed"},
    )
    for raw in unconfirmed:
        with pytest.raises(ValueError, match=CONFIRM_FIRST):
            await service.log(UID, raw)
    assert await meals.list(UID) == []
    kept = await service.log(UID, _raw({"name": "Idli"}))
    assert [m.id for m in await meals.list(UID)] == [kept.id]


async def test_a_starter_dish_gets_its_rough_values_times_the_portion_never_the_phones() -> None:
    service, _, _, _ = await _service()
    raw = _raw({"name": "Rice, dal and cabbage thoran", "portion": 1.5,
                "values": {"kcal": 9_999.0}, "source": "label"},
               {"name": "Granny special"})  # fmt: skip
    kept = await service.log(UID, raw)
    first, second = kept.dishes
    grams = StarterList().grams("Rice, dal and cabbage thoran") or {}
    made = Nutrition.load().dish([Ingredient(name=k, grams=v) for k, v in grams.items()])
    assert first.source == "starter" and first.values is not None
    assert first.values.kcal == pytest.approx(made.totals["kcal"] * 1.5, abs=0.1)
    assert first.values.protein == pytest.approx(made.totals["protein_g"] * 1.5, abs=0.1)
    assert (second.source, second.values) == ("own", None)  # never guessed


async def test_his_recipe_and_his_scanned_product_give_their_own_numbers() -> None:
    service, _, products, _ = await _service()
    packet = await products.put(UID, product())
    kept = await service.log(UID, _raw({"name": "Dal rice", "recipe": "dalrice01", "servings": 2},
                                       {"name": "Masala oats", "product": packet.id,
                                        "portion": 2}))  # fmt: skip
    mine, label = kept.dishes
    made = Nutrition.load().dish(RECIPE.ingredients)
    assert mine.source == "recipe" and mine.values is not None
    assert mine.values.kcal == pytest.approx(made.totals["kcal"] / 2, abs=0.1)
    assert label.source == "label" and label.values is not None
    assert (label.values.kcal, label.values.sodium) == (304.0, 656.0)  # per serve x 2
    for bad in ({"name": "X", "recipe": "nosuchone1"}, {"name": "Y", "product": "pr_0000000000ff"}):
        with pytest.raises(ValueError):
            await service.log(UID, _raw(bad))
    bare = MealService(stores()[0])  # nothing wired: kept, with no numbers
    assert (await bare.log(UID, _raw({"name": "Idli"}))).dishes[0].values is None


async def test_a_meal_cooked_from_his_recipe_takes_the_pantry_down_once_after_it_is_kept() -> None:
    rules = Rules()
    service, meals, _, _ = await _service(stock=rules)
    await service.log(UID, _raw({"name": "Dal rice", "recipe": "dalrice01"},
                                cooked_from="dalrice01"))  # fmt: skip
    assert rules.calls == [("dalrice01", 1.0)] and len(await meals.list(UID)) == 1
    with pytest.raises(ValueError):
        await service.log(UID, _raw({"name": "Idli"}, cooked_from="nosuchone1"))
    assert len(await meals.list(UID)) == 1 and len(rules.calls) == 1  # refused before keeping
    failing, meals2, _, _ = await _service(stock=Rules(fail=True))
    await failing.log(UID, _raw({"name": "Idli"}, cooked_from="dalrice01"))
    assert len(await meals2.list(UID)) == 1  # the meal stays kept; the pantry waits


async def test_the_meal_log_never_logs_a_dish_or_a_value(caplog: pytest.LogCaptureFixture) -> None:
    service, _, _, _ = await _service()
    with caplog.at_level(logging.DEBUG):
        await service.log(UID, _raw({"name": "Secret kozhi curry", "portion": 2}))
    logged = " ".join(r.getMessage() + json.dumps(r.__dict__, default=str) for r in caplog.records)
    assert "kozhi" not in logged.lower() and "Secret" not in logged


def test_the_route_keeps_a_confirmed_meal_through_the_service(settings: Settings) -> None:
    from jarvis.api.kitchen_vision import KitchenVisionApp
    from jarvis.api.r9_wiring import install_r9_routes

    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    install_r9_routes(app)
    meals, dishes, products = stores()
    kv = KitchenVisionApp(meals, dishes, products, now=Clock())
    kv.log = MealService(meals, nutrition=Nutrition.load(), starters=StarterList())
    app.state.kitchen_vision = kv
    with TestClient(app) as c:
        ok = c.post("/v1/kitchen/meals", headers=AUTH, json=_raw({"name": "Masala dosa"}))
        assert ok.status_code == 201 and ok.json()["meal"]["dishes"][0]["values"]["kcal"] > 0
        no = c.post("/v1/kitchen/meals", headers=AUTH, json=_raw({"name": "Dosa"}, confirmed=False))
        assert (no.status_code, no.json()["error"]) == (422, "bad_request")
        assert len(c.get("/v1/kitchen/meals", headers=AUTH).json()["meals"]) == 1
