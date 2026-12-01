# tests/test_r9_b_fridge.py -- R9 builder B, row 175 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1,
# 4.5, D12; ROWS.md: "A fridge photo lists the items."; the sheet's "item precision/recall; manual
# correction rate"): the pantry from a fridge or shelf photo (console-coach-fridge.js, through
# tests/fixtures/r9/coach_b.mjs in Node) on made-up photos' results
# (tests/fixtures/r9/pantry_b.mjs).
#   - the proposed list names every item a fixture holds that the tasks can find (words on packs,
#     barcodes of products he scanned, COCO's few foods) and nothing they can't: an ingredients
#     list, an unlabelled bottle, a fruit seen below the score, an unknown barcode;
#   - nothing is added to the pantry before his tick: the module only proposes (its tally's
#     `ticked` is 0, its words say so), and what his pantry has is said, not proposed;
#   - receipt item lines are offered only as they came (unticked, from setup.receipts);
#   - a best-before day printed on a pack goes with its item.
# Synthetic data only.
from __future__ import annotations

from typing import Any

import pytest
from r7_fakes_b import use_case_problems
from r7_jsguard import tokens
from r9_fakes import FIXTURES, STATIC, run_node

from jarvis.coach.usecases import BY_ID, VIEW_KINDS, parse_tally
from jarvis.meals.words import kitchen_hits, scan

HARNESS = FIXTURES / "coach_b.mjs"
MODULE = "console-coach-fridge.js"
ADD_WORDS = "Nothing is added to your pantry until you tick it and tap Add."


@pytest.fixture(scope="module")
def runs() -> list[dict[str, Any]]:
    got: list[dict[str, Any]] = run_node(HARNESS, "mod.pantry", {})
    return got


def _proposals(run: dict[str, Any]) -> list[dict[str, Any]]:
    cl = next((w for w in run["view"] if w["kind"] == "checklist"), None)
    return list(cl["proposals"]) if cl else []


def _names(run: dict[str, Any]) -> set[str]:
    return {p["name"].casefold() for p in _proposals(run)}


def _texts(view: list[dict[str, Any]]) -> list[str]:
    out = [str(v) for w in view for k, v in w.items() if k != "kind" and isinstance(v, str)]
    return out + [i["text"] for w in view for i in w.get("items", [])]


def test_it_is_the_registrys_fridge_use_case_held_to_the_guard() -> None:
    src = (STATIC / MODULE).read_text(encoding="utf-8")
    assert use_case_problems(src) == [] and src.isascii() and len(src.splitlines()) <= 800
    assert scan(t.text for t in tokens(src) if t.kind in ("str", "tmpl")) == []
    out = run_node(HARNESS, "mod.session", {"file": MODULE, "results": []})
    assert out["id"] == "fridge" and tuple(out["tasks"]) == BY_ID["fridge"].tasks
    assert out["tally"] is None and ADD_WORDS in _texts(out["view"])


def test_a_fridge_photo_lists_every_item_the_tasks_can_find_and_nothing_they_cant(
    runs: list[dict[str, Any]],
) -> None:
    hits = proposed = findable = 0
    for run in runs:
        got, want = _names(run), {n.casefold() for n in run["findable"]}
        assert got == want, (run["id"], sorted(got ^ want))
        assert not got & {n.casefold() for n in run["beyond"]}, run["id"]
        hits, proposed, findable = hits + len(got & want), proposed + len(got), findable + len(want)
    assert findable >= 25 and hits / proposed == 1.0 and hits / findable == 1.0  # precision, recall


def test_nothing_is_added_before_his_tick_and_his_pantry_is_said_not_proposed(
    runs: list[dict[str, Any]],
) -> None:
    for run in runs:
        tally = run["tally"]
        assert tally is not None and parse_tally("fridge", tally) is not None, run["id"]
        assert tally["ticked"] == 0 and tally["proposed"] == len(_proposals(run))
        counts = [tally[k] for k in ("from_words", "from_codes", "from_objects", "from_receipts")]
        assert sum(counts) == tally["proposed"]
        assert run["view"][-1] == {"kind": "line", "text": ADD_WORDS}
        assert all(w["kind"] in VIEW_KINDS for w in run["view"]), run["id"]
        items = next((w["items"] for w in run["view"] if w["kind"] == "checklist"), [])
        assert len(items) <= 10 and all(i["ok"] is None for i in items)  # waiting for his tick
        if run["already"]:
            line = f"In your pantry already: {', '.join(run['already'])}."
            assert line in _texts(run["view"]), run["id"]


def test_each_proposal_says_how_it_was_found(runs: list[dict[str, Any]]) -> None:
    by_id = {r["id"]: r for r in runs}
    shelf = {p["name"]: (p["how"], p["why"], p["sure"]) for p in _proposals(by_id["shelf"])}
    assert shelf == {
        "Butter 100 g": ("code", "Barcode of a product you scanned", True),
        "Milk": ("read", "Read on the pack", True),
        "Toor dal": ("read", "Read on the pack", True),
        "Bananas": ("seen", "Seen: looks like bananas", True),
    }
    receipts = {p["name"]: (p["how"], p["sure"]) for p in _proposals(by_id["receipts"])}
    assert receipts == {"Toor Dal": ("receipt", False), "Coconut oil": ("receipt", False)}
    assert by_id["receipts"]["tally"]["from_receipts"] == 2


def test_a_best_before_day_goes_with_the_item_read_before_it(runs: list[dict[str, Any]]) -> None:
    for run in runs:
        dated = {p["name"]: p["best_before"] for p in _proposals(run) if p["best_before"]}
        assert dated == run["dated"], run["id"]
    milk = next(p for p in _proposals(runs[0]) if p["name"] == "Milk")
    item = next(w for w in runs[0]["view"] if w["kind"] == "checklist")["items"][1]
    assert milk["best_before"] == "2026-12-03" and item["text"].endswith("best before 3 Dec")


def test_what_it_cant_read_or_doesnt_know_it_says_plainly(runs: list[dict[str, Any]]) -> None:
    by_id = {r["id"]: r for r in runs}
    glare = _texts(by_id["glare"]["view"])
    assert "Some packs here weren't read: turn them to face the camera, or type them." in glare
    assert any(t.startswith("I couldn't find anything I know") for t in glare)
    codes = _texts(by_id["barcodes"]["view"])
    assert "1 barcode isn't a product you scanned: scan its label to add it." in codes


def test_no_view_says_anything_medical(runs: list[dict[str, Any]]) -> None:
    lines = [t for run in runs for t in _texts(run["view"])]
    assert lines and [(t, kitchen_hits(t)) for t in lines if kitchen_hits(t)] == []
