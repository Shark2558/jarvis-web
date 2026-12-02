# tests/test_r10_c_nebuliser.py -- R10 builder C, row 278 (docs/plans/r10-care.md v10.0.1 2, 4.6,
# D10, 6.2; ROWS.md): the nebuliser's parts and mask, behind D10's gate. The server twin
# (`jarvis.coach.care.nebuliser`: `MASK_LIVE`, held equal to evals/r10/nebuliser.py's recorded
# held-out answer; the `MaskGate` port; a live tally refused while the gate is shut) and the use
# case (console-coach-nebuliser.js) through the REAL port core and measure body with made-up kits
# and faces (tests/fixtures/r10/parts.mjs, faces.mjs): "the cup", never "medicine"; "session",
# never "treatment"; never a dose; numbers and his ticks only. Every name and number here is made
# up.
from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

from r10_fakes import FIXTURES, STATIC, run_node, tally

from jarvis.coach.care import nebuliser as N
from jarvis.coach.care import words
from jarvis.coach.care.ports import MaskGate
from jarvis.coach.usecases import BY_ID, VIEW_KINDS, parse_tally

ROOT = Path(__file__).resolve().parents[1]
JS = "console-coach-nebuliser.js"


def _eval() -> Any:
    path = ROOT / "evals" / "r10" / "nebuliser.py"
    spec = importlib.util.spec_from_file_location("r10_nebuliser_eval", path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---- the server twin: D10's gate --------------------------------------------------------------
def test_mask_live_is_the_evals_recorded_held_out_answer() -> None:
    ev = _eval()
    assert isinstance(N.MASK_LIVE, bool)
    assert ev.RECORDED_MASK_LIVE == N.MASK_LIVE  # D10: set from the held-out run, never by hand
    assert ev.RECORDED["split"] == "held-out" and ev.RECORDED["mask_live"] == N.MASK_LIVE


def test_the_gate_port_answers_mask_live() -> None:
    gate: MaskGate = N.MaskGateService()
    assert gate.live() is N.MASK_LIVE
    assert N.MaskGateService(live=True).live() and not N.MaskGateService(live=False).live()


def test_a_live_mask_result_is_refused_while_the_gate_is_shut() -> None:
    live = tally("nebuliser", mask="covers", mode="live")
    listed = tally("nebuliser", mask="checklist", mode="checklist")
    shut, open_ = N.MaskGateService(live=False), N.MaskGateService(live=True)
    assert shut.allows(listed) and not shut.allows(live)
    assert open_.allows(live) and open_.allows(listed)
    assert not shut.allows({"mask": "covers"}) and not shut.allows("not a tally")


def test_the_nebuliser_words_are_the_plans_and_never_medical() -> None:
    assert N.PARTS == ("cup", "mask", "tubing", "compressor")
    assert N.JOINS == ("cup_to_mask", "tubing_to_cup", "tubing_to_compressor")
    for line in (*N.PART_NAMES.values(), *N.JOIN_NAMES.values()):
        assert words.care_hits(line) == [], line


# ---- the use case: the guard and the words -----------------------------------------------------
def test_the_module_holds_to_the_guard_and_says_only_the_plans_words() -> None:
    from r7_fakes_b import use_case_problems
    from r7_jsguard import tokens

    js = (STATIC / JS).read_text(encoding="utf-8")
    assert use_case_problems(js) == [] and js.isascii() and len(js.splitlines()) <= 800
    strings = [t.text for t in tokens(js) if t.kind in ("str", "tmpl")]
    assert words.scan(strings) == []
    for fixed in (words.STEPS_FIRST, words.MIRROR, words.CHECKLIST_ONLY):  # 6.2, word for word
        assert fixed in strings, fixed
    for never in ("medicine", "treatment", "dose", "puff"):  # its comments may name them
        assert not any(never in s.lower() for s in strings), never
    assert "This care check is not built yet." not in js


def test_its_band_list_is_the_engines() -> None:
    from jarvis.vision.results import MEASURE_BANDS

    js = (STATIC / JS).read_text(encoding="utf-8")
    listed = js.split("const ORDER = Object.freeze([")[1].split("]")[0]
    names = [b.strip().strip("'") for b in listed.replace("\n", " ").split(",")]
    assert names == list(MEASURE_BANDS)


def test_it_registers_its_registry_id_and_tasks() -> None:
    got = run_node(FIXTURES / "../r9/still.mjs", "mod.registered", [JS])
    assert got[0]["id"] == "nebuliser" and tuple(got[0]["tasks"]) == BY_ID["nebuliser"].tasks
    assert got[0]["tally"] is None and [w["kind"] for w in got[0]["view"]] == ["tip"]
    assert got[0]["view"][0]["text"] == words.STEPS_FIRST


# ---- the parts and the checklist, through the real core -----------------------------------------
def _texts(view: list[dict[str, Any]]) -> list[str]:
    out: list[str] = []
    for w in view:
        out += [str(v) for k, v in w.items() if k != "kind" and isinstance(v, str)]
        out += [str(i["text"]) for i in w.get("items", [])]
    return out


def test_each_part_is_seen_by_its_own_colours_and_never_an_empty_box_or_another_part() -> None:
    got = run_node(FIXTURES / "parts.mjs", "mod.partsRun", {"list": [3001, 3002, 3003, 3005]})
    looks = [lk for kit in got for lk in kit["looks"]]
    assert sum(lk["seen"] for lk in looks if lk["shown"] == "same") >= 14  # of 16
    assert sum(lk["seen"] for lk in looks if lk["shown"] != "same") <= 1  # of 32 decoys
    for kit in got:
        t = kit["tally"]
        assert parse_tally("nebuliser", t) is not None, t
        assert t["parts_seen"] + t["parts_ticked"] == 4 and t["joins"] == kit["joins"]
        assert (t["mask"], t["mode"]) == ("checklist", "checklist")  # the gate shut: his ticks
        said = _texts(kit["view"])
        assert words.STEPS_FIRST in said and words.CHECKLIST_ONLY in said and words.scan(said) == []
        assert {w["kind"] for w in kit["view"]} <= set(VIEW_KINDS)


def test_a_session_opened_on_the_face_keeps_numbers_and_ticks_only() -> None:
    got = run_node(FIXTURES / "parts.mjs", "mod.partsRun", {"list": [3004]})
    t = got[0]["tally"]
    keys = {"started_at", "ended_at", "parts_seen", "parts_ticked", "joins", "mask", "mode"}
    assert set(t) == keys


# ---- the mask: the oval, holding still, the four bands -----------------------------------------
def test_the_face_must_fit_the_oval_and_hold_still_before_the_photo() -> None:
    got = run_node(FIXTURES / "faces.mjs", "mod.maskRun", {"list": [3400, 3401, 3402, 3409]})
    for s in got:
        assert not s["moving"]  # a face that keeps moving never gets its photo taken
        assert 1 <= s["ready"] <= 7, s["ready"]  # still for 5 looks (about 1 s at 5 a second)
        assert any(t.startswith("Fit Amma's face inside the oval") for t in _texts(s["outside"]))


def test_a_coloured_mask_reads_right_low_and_high_and_never_covers_when_it_doesnt() -> None:
    got = run_node(FIXTURES / "faces.mjs", "mod.maskRun", {"list": [3403, 3410, 3417, 3418]})
    for s in got:
        assert s["mask"] in ("covers", "low", "high", "not_sure")
        if s["truth"]["want"] != "covers":
            assert s["mask"] != "covers", s
        if s["truth"]["mask"] != "clear":
            assert s["mask"] == s["truth"]["want"], s
        t = s["tally"]
        assert parse_tally("nebuliser", t) is not None and t["mode"] == "live"
        said = _texts(s["view"])
        assert words.scan(said) == [] and words.STEPS_FIRST in said


def test_with_the_gate_shut_the_mask_is_a_checklist_and_the_view_says_so() -> None:
    got = run_node(FIXTURES / "faces.mjs", "mod.maskRun", {"list": [3403], "gate": "checklist"})
    assert (got[0]["tally"]["mask"], got[0]["tally"]["mode"]) == ("checklist", "checklist")
    assert words.CHECKLIST_ONLY in _texts(got[0]["view"])
