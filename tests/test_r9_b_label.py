# tests/test_r9_b_label.py -- R9 builder B, row 242 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1,
# 4.5, D6; ROWS.md: "OCR field accuracy; unit extraction accuracy; correction time"): the label
# scanner on the phone (console-coach-label.js, through tests/fixtures/r9/coach_b.mjs in Node) and
# the label's server rules (jarvis.meals.products) before a confirmed product is kept.
#   - OCR field accuracy: the nine FSSAI rows read right in >= 95 % of fields (both columns) on 30
#     synthetic Indian label tables with OCR noise (tests/fixtures/r9/labels_b.mjs);
#   - unit extraction: per 100 g (or ml) and per serve never swapped (a per-serve column printed
#     first, no header at all), kJ to kcal, g and mg kept right: 100 % of fixtures;
#   - correction: every row is its own field (one tap and typing); the server's rules keep a
#     corrected product and refuse a swapped, kJ-as-kcal or mg-as-g one in plain words;
#   - honest limits: glare, dark, blurred or no table says "I can't read this label: ... Retake or
#     type it." and keeps nothing; nothing is kept before Confirm (the tally's `kept` is False).
# Synthetic data only: made-up products and barcodes, never a real packet.
from __future__ import annotations

from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from r7_fakes_b import use_case_problems
from r7_jsguard import tokens
from r9_fakes import FIXTURES, KEY, STATIC, Clock, product, run_node, stores

from jarvis.coach.usecases import BY_ID, VIEW_KINDS, parse_tally
from jarvis.config import Settings
from jarvis.keyring import Keyring
from jarvis.meals.models import Product
from jarvis.meals.products import KJ_PER_KCAL, CheckedProductStore, checked, gs1_ok
from jarvis.meals.words import NOTHING_KEPT, kitchen_hits, scan
from jarvis.storage.docs import MemoryDocs

HARNESS = FIXTURES / "coach_b.mjs"
MODULE = "console-coach-label.js"
KEYS = ("energy_kcal", "protein_g", "carbohydrate_g", "sugars_g", "added_sugars_g", "fat_g",
        "saturated_g", "trans_g", "sodium_mg")  # fmt: skip
TOKEN = "r9-b-label-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}
REFUSALS = {"glare": "too much glare", "dark": "too dark", "blurred": "blurred",
            "table": "no nutrition table found"}  # fmt: skip


@pytest.fixture(scope="module")
def runs() -> list[dict[str, Any]]:
    got: list[dict[str, Any]] = run_node(HARNESS, "mod.labels", {})
    return got


def _checklist(run: dict[str, Any]) -> dict[str, Any] | None:
    return next((w for w in run["view"] if w["kind"] == "checklist"), None)


def _texts(view: list[dict[str, Any]]) -> list[str]:
    out = [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]
    return out + [i["text"] for w in view for i in w.get("items", [])]


def _same(got: Any, want: float) -> bool:
    return isinstance(got, int | float) and abs(got - want) <= 0.051


# ---- the module ----------------------------------------------------------------------------------
def test_it_is_the_registrys_label_use_case_held_to_the_guard() -> None:
    src = (STATIC / MODULE).read_text(encoding="utf-8")
    assert use_case_problems(src) == [] and src.isascii() and len(src.splitlines()) <= 800
    assert scan(t.text for t in tokens(src) if t.kind in ("str", "tmpl")) == []
    for bad in ("Date", "fetch(", "localStorage", "innerHTML", "console.log", "export "):
        assert bad not in src, bad
    out = run_node(HARNESS, "mod.session", {"file": MODULE, "results": []})
    assert out["id"] == "label" and tuple(out["tasks"]) == BY_ID["label"].tasks
    assert out["tally"] is None and NOTHING_KEPT in _texts(out["view"])  # before the photo


# ---- OCR field accuracy (>= 95 %) ----------------------------------------------------------------
def test_the_nine_fssai_rows_are_read_right_in_at_least_95_per_cent_of_fields(
    runs: list[dict[str, Any]],
) -> None:
    foods = runs[:30]
    right = total = 0
    wrong: list[tuple[str, str, str, Any, float]] = []
    for run in foods:
        cl = _checklist(run)
        assert cl is not None, run["id"]
        for col in ("per_100", "per_serve"):
            want = run["truth"][col]
            if want is None:
                assert cl["product"][col] is None, (run["id"], col)
                continue
            for key in KEYS:
                total += 1
                got = (cl["product"][col] or {}).get(key)
                if _same(got, want[key]):
                    right += 1
                else:
                    wrong.append((run["id"], col, key, got, want[key]))
    assert len(foods) == 30 and total >= 30 * 9
    assert right / total >= 0.95, wrong[:10]


# ---- unit extraction (100 % of fixtures) ---------------------------------------------------------
def test_per_100_and_per_serve_are_never_swapped_and_units_kept_right(
    runs: list[dict[str, Any]],
) -> None:
    for run in runs:
        truth, cl = run["truth"], _checklist(run)
        if truth is None:
            continue
        assert cl is not None, run["id"]
        got = cl["product"]
        assert got["per"] == truth["per"] and got["serve"] == truth["serve"], run["id"]
        for col in ("per_100", "per_serve"):
            if truth.get(col) is None:
                continue
            for key, want in truth[col].items():
                assert _same(got[col].get(key), want), (run["id"], col, key, got[col].get(key))


def test_kj_is_converted_to_kcal_and_mg_and_g_are_kept_apart(runs: list[dict[str, Any]]) -> None:
    by_id = {r["id"]: r for r in runs}
    p = _checklist(by_id["kj-only-trans-mg-sodium-g-rda"])["product"]  # type: ignore[index]
    assert p["per_100"]["energy_kcal"] == round(1590 / KJ_PER_KCAL, 1) == 380.0
    assert p["per_100"]["trans_g"] == 0.1 and p["per_serve"]["trans_g"] == 0.04  # 100 mg, 40 mg
    assert p["per_100"]["sodium_mg"] == 820 and p["per_serve"]["sodium_mg"] == 328  # 0.82 g
    first = _checklist(by_id["per-serve-first"])  # I1: the basis sits beside the product
    assert first is not None and first["basis"] == "header"
    assert first["product"]["per_100"]["energy_kcal"] == 380
    assert first["product"]["per_serve"]["energy_kcal"] == 152
    ratio = _checklist(by_id["no-header-serving-size"])
    assert ratio is not None and ratio["basis"] == "ratio"
    assert ratio["product"]["per_100"]["sodium_mg"] == 310


def test_two_columns_with_no_header_and_no_serving_size_are_a_marked_guess() -> None:
    text = "Energy   380 kcal   152 kcal\nProtein   11 g   4.4 g\nTotal Fat   9.5 g   3.8 g"
    made = [{"$fixture": "text", "args": [text]}, {"$fixture": "quality", "args": [0.5, 0.4]}]
    out = run_node(HARNESS, "mod.session", {"file": MODULE, "results": made})
    cl = next(w for w in out["view"] if w["kind"] == "checklist")
    assert cl["basis"] == "guess" and set(cl["check"]) == {"energy", "protein", "fat"}
    assert any(w["kind"] == "tip" and "guess" in w["text"] for w in out["view"])
    assert all(i["ok"] is None for i in cl["items"] if i["row"] in cl["check"])


def test_text_read_with_low_confidence_marks_every_row_check() -> None:
    text = ("Per 100 g   Per serve (40 g)\nEnergy   380 kcal   152 kcal\nProtein   11 g   4.4 g\n"
            "Total Fat   9.5 g   3.8 g\nSodium   820 mg   328 mg")  # fmt: skip
    out = run_node(HARNESS, "mod.session", {"file": MODULE, "results": [
        {"$fixture": "text", "args": [text, 0.4]}]})  # fmt: skip
    cl = next(w for w in out["view"] if w["kind"] == "checklist")
    assert set(cl["check"]) == {"energy", "protein", "fat", "sodium"}
    assert [i["ok"] for i in cl["items"] if i["row"] == "protein"] == [None]
    assert {"kind": "tip", "text": "The photo was hard to read: check each number."} in out["view"]
    assert out["tally"]["fields_read"] == 4 and out["tally"]["per_serve"] is True


# ---- correction: each field its own; the server keeps a corrected product ------------------------
def test_every_row_is_its_own_field_and_nothing_is_kept_before_confirm(
    runs: list[dict[str, Any]],
) -> None:
    for run in runs:
        tally = run["tally"]
        assert tally is not None and parse_tally("label", tally) is not None, run["id"]
        assert tally["kept"] is False and tally["fields_corrected"] == 0  # the pane sets them
        assert all(w["kind"] in VIEW_KINDS for w in run["view"]), run["id"]
        assert run["view"][-1] == {"kind": "line", "text": NOTHING_KEPT}
        cl = _checklist(run)
        if cl is None:
            continue
        rows = [i["row"] for i in cl["items"]]
        assert len(rows) == len(set(rows)) >= 9 and len(cl["items"]) <= 10  # one per FSSAI row
        assert all(len(i["text"]) <= 120 for i in cl["items"])
        assert tally["fields_read"] == len(cl["product"]["per_100"])


def test_a_product_he_corrected_in_one_field_is_kept_whole() -> None:
    from_card = product(per_100={"energy_kcal": 380.0, "protein_g": 11.0, "sodium_mg": 820.0},
                        per_serve={"energy_kcal": 152.0, "protein_g": 4.4})  # fmt: skip
    fixed = checked(Product.model_validate({**from_card, "id": "pr_0123456789ab"}))
    assert fixed.per_serve is not None and fixed.per_serve.sodium_mg == 328.0  # worked out
    assert fixed.per_100.protein_g == 11.0 and fixed.per_serve.protein_g == 4.4
    retyped = {**from_card, "per_100": {**from_card["per_100"], "protein_g": 12.0},
               "per_serve": {"energy_kcal": 152.0}}  # fmt: skip
    again = checked(Product.model_validate({**retyped, "id": "pr_0123456789ab"}))
    assert again.per_serve is not None and again.per_serve.protein_g == 4.8  # his number wins


# ---- the server's rules --------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("over", "words"),
    [
        ({"per_serve": {"energy_kcal": 380.0}, "per_100": {"energy_kcal": 950.0}}, "kJ"),
        ({"per_100": {"energy_kcal": 1590.0}, "per_serve": None}, "kJ"),
        ({"per_100": {"protein_g": 1100.0}, "per_serve": None}, "Protein per 100 g is more"),
        ({"per_100": {"energy_kcal": 152.0}, "per_serve": {"energy_kcal": 380.0}}, "swapped"),
        ({"per_100": {"protein_g": 11.0}, "per_serve": {"protein_g": 9.0}}, "per serve"),
        ({"per_100": {"protein_g": 60.0, "carbohydrate_g": 50.0, "fat_g": 10.0}, "per_serve": None},
         "add up"),
        ({"per_100": {"carbohydrate_g": 10.0, "sugars_g": 30.0}, "per_serve": None}, "sugars"),
        ({"per_100": {"fat_g": 5.0, "saturated_g": 4.0, "trans_g": 2.0}, "per_serve": None}, "fat"),
        ({"per_100": {"sodium_mg": 82000.0}, "per_serve": None}, "Sodium per 100 g is more"),
        ({"serve": None}, "serve size"),
        ({"barcode": "8901234567891"}, "check digit"),
    ],
)  # fmt: skip
def test_a_product_a_label_cant_print_is_refused_in_plain_words(
    over: dict[str, Any], words: str
) -> None:
    raw = {**product(), **over, "id": "pr_0123456789ab"}
    with pytest.raises(ValueError, match=words) as got:
        checked(Product.model_validate(raw))
    # R9 review (G76): shown on his screen, so never a field key or "was it mg?"
    assert "_" not in str(got.value) and not kitchen_hits(str(got.value)), got.value


def test_gs1_check_digits() -> None:
    assert gs1_ok("8901234567890") and not gs1_ok("8901234567891")
    assert gs1_ok("96385074") and gs1_ok("036000291452") and not gs1_ok("036000291453")
    assert gs1_ok("123456789")  # not a GS1 length: digits only is the model's rule


async def test_the_checked_store_keeps_a_good_product_and_refuses_a_bad_one() -> None:
    from jarvis.meals.store import ProductStore

    store = CheckedProductStore(MemoryDocs(), Keyring(KEY), now=Clock())
    assert isinstance(store, ProductStore)
    kept = await store.put("owner-r9", product(per_serve=None))
    assert kept.per_serve is not None and kept.per_serve.protein_g == 4.4 and kept.id
    with pytest.raises(ValueError, match="swapped"):
        await store.put("owner-r9", product(per_100={"energy_kcal": 152.0},
                                            per_serve={"energy_kcal": 380.0}))  # fmt: skip
    assert len(await store.products("owner-r9")) == 1


def test_the_products_route_answers_422_for_a_swapped_label(settings: Settings) -> None:
    from jarvis.api.kitchen_vision import KitchenVisionApp
    from jarvis.api.r9_wiring import install_r9_routes

    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    install_r9_routes(app)
    meals, dishes, _ = stores()
    checked_store = CheckedProductStore(MemoryDocs(), Keyring(KEY), now=Clock())
    app.state.kitchen_vision = KitchenVisionApp(meals, dishes, checked_store, now=Clock())
    with TestClient(app) as c:
        bad = product(per_100={"energy_kcal": 152.0}, per_serve={"energy_kcal": 380.0})
        got = c.put("/v1/kitchen/products", headers=AUTH, json=bad)
        assert got.status_code == 422 and got.json()["error"] == "bad_request"
        ok = c.put("/v1/kitchen/products", headers=AUTH, json=product())
        assert ok.status_code == 200 and ok.json()["product"]["per_serve"]["sodium_mg"] == 328.0


# ---- honest limits -------------------------------------------------------------------------------
def test_a_label_it_cant_read_says_why_and_keeps_nothing(runs: list[dict[str, Any]]) -> None:
    refused = [r for r in runs if r["refuse"]]
    assert {r["refuse"] for r in refused} == set(REFUSALS)
    for run in refused:
        tip = run["view"][0]
        assert tip["kind"] == "tip", run["id"]
        assert (
            tip["text"] == f"I can't read this label: {REFUSALS[run['refuse']]}. Retake or type it."
        )
        assert _checklist(run) is None and run["tally"]["fields_read"] == 0


def test_the_barcode_names_a_product_he_scanned_and_a_misread_one_is_dropped(
    runs: list[dict[str, Any]],
) -> None:
    by_id = {r["id"]: r for r in runs}
    known = by_id["saved-product-barcode"]
    assert any("a product you scanned before (Masala oats)" in t for t in _texts(known["view"]))
    assert known["tally"]["barcode"] is True
    bad = by_id["bad-check-digit"]
    assert _checklist(bad)["product"]["barcode"] is None  # type: ignore[index]
    assert bad["tally"]["barcode"] is False
    assert any("didn't read cleanly" in t for t in _texts(bad["view"]))


def test_a_best_before_day_is_read_never_a_made_on_day(runs: list[dict[str, Any]]) -> None:
    by_id = {r["id"]: r for r in runs}
    days = {i: _checklist(by_id[i])["best_before"]  # type: ignore[index] - I1: beside the product
            for i in ("best-before-month-name", "best-before-month-year", "use-by-noisy",
                      "no-day-in-the-calendar", "kj-only-trans-mg-sodium-g-rda")}  # fmt: skip
    assert days == {"best-before-month-name": "2027-01-15", "best-before-month-year": "2027-06-30",
                    "use-by-noisy": "2026-12-30", "no-day-in-the-calendar": None,
                    "kj-only-trans-mg-sodium-g-rda": "2026-12-03"}  # fmt: skip
    assert "Best before 15 Jan 2027, read on the pack." in _texts(
        by_id["best-before-month-name"]["view"]
    )


def test_no_view_says_anything_medical(runs: list[dict[str, Any]]) -> None:
    lines = [t for run in runs for t in _texts(run["view"])]
    assert lines and [(t, kitchen_hits(t)) for t in lines if kitchen_hits(t)] == []
