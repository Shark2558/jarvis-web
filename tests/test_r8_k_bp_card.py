# tests/test_r8_k_bp_card.py -- R8 builder K (docs/plans/r8-integration/K-PLAN.md; row 262, D7): the
# blood-pressure reading card's states, in Node (console-coach-bpcard.js's pure helpers):
#   - the camera's lines -> "Is this right?" with the three numbers, or the refusal in D's words
#     (CANT_READ); above 180/120 the AHA's own steps (SEVERE_STEPS) ride on the proposal
#   - the server's reply (made here by jarvis.coach.bp.reading_view itself) -> the saved card: the
#     steps first when there are any, the category line with its source, the trend, the note
#   - typed numbers: digits only, the server's ranges, the top the larger; the body Confirm sends is
#     one BpConfirm accepts (who and session beside it), always `confirmed: true`
#   - the 30-day series: his bp-reading results only, inside the window, oldest first
#   - the file is not a pixel pane: it never names the camera or the engine, never fetches
from __future__ import annotations

import re
from typing import Any

import pytest
from r8_fakes import STATIC, run_node

from jarvis.coach import bp

CARD = "console-coach-bpcard.js"
NOW = 1764300000
DAY = 86400


def card(call: str, *args: Any) -> Any:
    return run_node(CARD, "mod." + call, *args)


def lines(*pairs: tuple[int, float]) -> list[dict[str, float]]:
    return [{"value": v, "score": s} for v, s in pairs]


def _reading(s: int, d: int, p: int = 72, at: int = NOW) -> bp.BpReading:
    return bp.BpReading(systolic=s, diastolic=d, pulse=p, taken_at=at, source="camera")


def _reply(s: int, d: int, earlier: list[bp.BpReading] | None = None) -> dict[str, Any]:
    view = bp.reading_view(_reading(s, d), earlier or [])
    return {"kept": {"id": "ct_00000000000a", "corrected": False}, "view": view}


# ---- the camera's lines -> the card -------------------------------------------------------------
def test_a_sure_reading_asks_is_this_right_with_its_three_numbers() -> None:
    got = card("fromLines", lines((128, 0.97), (82, 0.95), (72, 0.9)))
    assert got == {
        "state": "confirm",
        "proposal": {"systolic": 128, "diastolic": 82, "pulse": 72},
        "steps": None,
        "words": "",
    }


def test_above_180_over_120_the_proposal_carries_the_ahas_steps() -> None:
    for top, bottom in ((186, 104), (150, 125)):
        got = card("fromLines", lines((top, 0.97), (bottom, 0.95), (80, 0.9)))
        assert got["state"] == "confirm" and got["steps"] == bp.SEVERE_STEPS
    edge = card("fromLines", lines((180, 0.97), (120, 0.95), (80, 0.9)))
    assert edge["steps"] is None


@pytest.mark.parametrize(
    "seen",
    [
        [],
        lines((128, 0.97), (82, 0.5), (72, 0.9)),  # one line unsure
        lines((128, 0.97), (82, 0.95)),  # two lines
        lines((82, 0.97), (128, 0.95), (72, 0.9)),  # the top number smaller
        "not lines",
    ],
)
def test_a_screen_the_reader_cant_be_sure_of_is_refused_in_ds_words(seen: Any) -> None:
    got = card("fromLines", seen)
    assert got == {"state": "refused", "proposal": None, "steps": None, "words": bp.CANT_READ}


# ---- the server's reply -> the saved card -------------------------------------------------------
def test_a_calm_reply_is_the_category_with_its_source_the_trend_and_the_note() -> None:
    got = card("savedOf", _reply(128, 82))
    assert got["state"] == "saved" and got["id"] == "ct_00000000000a" and got["corrected"] is False
    assert got["steps"] is None
    assert got["category"] == bp.reading_view(_reading(128, 82), [])["category"]
    assert "American Heart Association" in got["category"]  # its source named
    assert got["trend"].startswith("Your last reading") and got["note"] == bp.NOT_MEDICAL


def test_a_severe_reply_puts_the_ahas_steps_first() -> None:
    got = card("savedOf", _reply(186, 104))
    assert got["steps"] == bp.SEVERE_STEPS and got["severe"] is True
    assert got["category"].startswith("Severe Hypertension")
    assert list(got)[:3] == ["state", "severe", "steps"]  # the card draws them in this order


def test_a_reply_that_isnt_the_servers_shape_is_no_saved_card() -> None:
    for bad in (None, {}, {"kept": {"id": "x"}}, {"kept": {"id": 7}, "view": {}}, [1, 2]):
        assert card("savedOf", bad) is None, bad
    odd = _reply(128, 82)
    odd["view"]["category"] = {"name": "not words"}
    odd["view"]["extra"] = "never shown"
    got = card("savedOf", odd)
    assert got["category"] is None and "extra" not in got
    long = _reply(128, 82)
    long["view"]["trend"] = "x" * 5000
    assert len(card("savedOf", long)["trend"]) <= 600


# ---- typed numbers -------------------------------------------------------------------------------
def test_typed_numbers_are_digits_only_inside_the_servers_ranges() -> None:
    ok = card("checkTyped", {"systolic": " 132 ", "diastolic": "084", "pulse": "70"})
    assert ok == {"reading": {"systolic": 132, "diastolic": 84, "pulse": 70}, "errors": []}
    for field, value, said in (
        ("systolic", "300", "Top: a number from 60 to 260."),
        ("systolic", "", "Top: a number from 60 to 260."),
        ("diastolic", "12.5", "Bottom: a number from 30 to 160."),
        ("pulse", "7O", "Pulse: a number from 30 to 220."),
        ("pulse", "-80", "Pulse: a number from 30 to 220."),
    ):
        typed = {"systolic": "132", "diastolic": "84", "pulse": "70", field: value}
        got = card("checkTyped", typed)
        assert got["reading"] is None and {"field": field, "words": said} in got["errors"], value
    order = card("checkTyped", {"systolic": "80", "diastolic": "84", "pulse": "70"})
    assert order["reading"] is None
    assert order["errors"] == [{"field": "diastolic", "words": "The top number is the larger one."}]


def test_the_ranges_are_the_servers_own() -> None:
    js = (STATIC / CARD).read_text(encoding="utf-8")
    for name, field in (("systolic", "Systolic"), ("diastolic", "Diastolic"), ("pulse", "Pulse")):
        meta = getattr(bp, field).__metadata__[0].metadata
        lo = next(m.ge for m in meta if hasattr(m, "ge"))
        hi = next(m.le for m in meta if hasattr(m, "le"))
        assert f"{name}: [{lo}, {hi}]" in js, name


# ---- the body sent on Confirm -------------------------------------------------------------------
@pytest.mark.parametrize(
    "source,corrected",
    [("camera", False), ("camera", True), ("typed", False)],
)
def test_the_body_confirm_sends_is_one_the_server_takes(source: str, corrected: bool) -> None:
    reading = {"systolic": 132, "diastolic": 84, "pulse": 70}
    opts = {"source": source, "corrected": corrected, "takenAt": NOW, "session": "cs_0123456789ab"}
    body = card("bodyOf", reading, opts)
    assert body["confirmed"] is True and body["who"] == "me"
    assert body["session"] == "cs_0123456789ab"
    rest = {k: v for k, v in body.items() if k not in ("who", "session")}
    confirm = bp.BpConfirm.model_validate(rest)
    assert confirm.reading.source == source and confirm.corrected is corrected
    assert confirm.reading.taken_at == NOW and confirm.reading.systolic == 132


def test_the_body_takes_nothing_but_the_reading() -> None:
    reading = {"systolic": 132, "diastolic": 84, "pulse": 70, "photo": "data:image/png;base64,AA"}
    body = card(
        "bodyOf", reading, {"source": "camera", "takenAt": NOW, "session": "cs_0123456789ab"}
    )
    assert set(body["reading"]) == {"systolic", "diastolic", "pulse", "taken_at", "source"}
    assert body["corrected"] is False


# ---- the 30-day series ---------------------------------------------------------------------------
def test_the_series_is_his_readings_in_the_last_30_days_oldest_first() -> None:
    def item(use: str, s: int, at: int, who: str = "me") -> dict[str, Any]:
        tally = {"systolic": s, "diastolic": 80, "pulse": 70, "taken_at": at, "source": "camera"}
        return {"id": "ct_0000000000" + str(s)[:2], "use": use, "who": who, "tally": tally}

    results = [
        item("bp-reading", 131, NOW - DAY),
        item("water", 0, NOW),  # another coach's tally
        item("bp-reading", 129, NOW - 3 * DAY),
        item("bp-reading", 150, NOW - 31 * DAY),  # outside the window
        item("bp-reading", 140, NOW, who="gst_0123456789ab"),  # a guest's: not his
        {"use": "bp-reading", "tally": {"systolic": "high"}},  # not a reading
    ]
    got = card("seriesOf", results, NOW, 30)
    assert [(p["systolic"], p["t"]) for p in got] == [(129, NOW - 3 * DAY), (131, NOW - DAY)]
    assert set(got[0]) == {"t", "systolic", "diastolic", "pulse"}
    assert card("seriesOf", "not a list", NOW, 30) == []


# ---- the file's guard ----------------------------------------------------------------------------
def test_the_card_is_not_a_pixel_pane_and_never_fetches() -> None:
    js = (STATIC / CARD).read_text(encoding="utf-8")
    assert js.isascii() and len(js.splitlines()) <= 400
    for never in ("JarvisCamera", "JarvisVision", "fetch(", "XMLHttpRequest", "innerHTML",
                  "outerHTML", "insertAdjacentHTML", "localStorage", "getUserMedia"):  # fmt: skip
        assert never not in js, never
    for pixels in ("drawImage", "getImageData", "toBlob", "createImageBitmap", "captureStream"):
        assert pixels not in js, pixels
    imports = re.findall(r"""import\s*(?:\{[^}]*\}\s*from\s*)?['"]([^'"]+)['"]""", js)
    assert imports == ["./console-coach-bp.js"]  # D's rule is the one source of its words


def test_the_desk_pane_mounts_the_card_and_posts_only_through_save() -> None:
    desk = (STATIC / "console-coach-desk.js").read_text(encoding="utf-8")
    assert "import('./console-coach-bpcard.js')" in desk
    assert desk.count("'/bp/readings'") == 1  # one place sends a reading: the card's save
    assert "V.run('digits'," in desk  # the monitor is read by the engine's task, on this device
