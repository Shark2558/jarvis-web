# tests/test_r91_f_measure.py -- R9.1 builder F (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.4, D2;
# ADR-72; seam S4): the laptop's `measure` (jarvis.coach.home.measure.LaptopMeasure). The browser's
# four modes give the SAME numbers as console-vision-r9.js's measureOf on the same arrays (run in
# Node here); the laptop's four (fill, motion, blobs, edges) on made-up footage
# (tests/fixtures/r9_1/scenes.py); the signature rule: one grey copy of at most 32 x 32 numbers per
# session and region, until the next look and at most 10 s, never in a report, a log line or the
# data folder. Never a real picture.
from __future__ import annotations

import json
import logging
import math
import shutil
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import r91_fakes as K

from jarvis.coach.home import MEASURE_MODES, MeasureAsk
from jarvis.coach.home import measure as M
from jarvis.coach.home.engines import READY, Frame

ROOT = Path(__file__).resolve().parents[1]
VISION_R9 = ROOT / "src" / "jarvis" / "api" / "static" / "console-vision-r9.js"
SC = K.scenes()
GEOMETRY = {"x", "y", "w", "h", "box", "points", "pixels", "image", "crop", "signature"}

# ---- parity with the browser (console-vision-r9.js measureOf), in Node -------------------------
_NODE = r"""
import fs from 'node:fs';
const [modUrl, specPath] = JSON.parse(process.argv[1]);
const mod = await import(modUrl);
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const out = [];
for (const c of spec.cases) {
  const rgb = fs.readFileSync(c.file), n = c.width * c.height, data = new Uint8ClampedArray(n * 4);
  for (let i = 0; i < n; i += 1) {
    const j = i * 4, k = i * 3;
    data[j] = rgb[k]; data[j + 1] = rgb[k + 1]; data[j + 2] = rgb[k + 2]; data[j + 3] = 255;
  }
  out.push(mod.measureOf({ width: c.width, height: c.height, data }, c.setup, c.box));
}
process.stdout.write(JSON.stringify(out));
"""


def _node(cases: list[dict[str, Any]], tmp: Path) -> list[dict[str, Any]]:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    files = []
    for i, c in enumerate(cases):
        path = tmp / f"img{i}.rgb"
        np.ascontiguousarray(c["rgb"], np.uint8).tofile(path)
        h, w = c["rgb"].shape[:2]
        files.append({"file": str(path), "width": w, "height": h, "setup": c["setup"],
                      "box": c["box"]})  # fmt: skip
    spec = tmp / "spec.json"
    spec.write_text(json.dumps({"cases": files}))
    done = subprocess.run(
        [node, "--input-type=module", "-e", _NODE,
         json.dumps([VISION_R9.resolve().as_uri(), str(spec)])],
        capture_output=True, text=True, timeout=120, check=True,
    )  # fmt: skip
    return json.loads(done.stdout)


def _box(b: tuple[float, float, float, float]) -> dict[str, float]:
    return {"x": b[0], "y": b[1], "w": b[2], "h": b[3]}


def _images() -> list[tuple[str, Any]]:
    g = np.random.default_rng(91)
    noise = g.integers(0, 256, (120, 160, 3), dtype=np.uint8)
    ramp = np.zeros((90, 140, 3), np.uint8)
    ramp[..., 0] = np.linspace(0, 255, 140, dtype=np.uint8)[None, :]
    ramp[..., 1] = np.linspace(255, 0, 90, dtype=np.uint8)[:, None]
    ramp[..., 2] = 120
    return [
        ("tiffin", SC.tiffin(1, filled={1: "rice", 2: "dal"}, beside={1: "spoon"}).frame(3)),
        ("pot", SC.pot(4, kind="foam").frame(500)),
        ("jar", SC.jar(3).frame(36000)),
        ("night", SC.jar(3, night=True).frame(100)),
        ("clips", SC.clips(2, look=SC.VARIATIONS[1]).frame(7)),
        ("noise", noise),
        ("ramp", ramp),
    ]


def _cases() -> list[dict[str, Any]]:
    boxes = [(0.0, 0.0, 1.0, 1.0), (0.30, 0.35, 0.36, 0.30), (0.34, 0.2, 0.32, 0.12),
             (0.42, 0.18, 0.16, 0.66), (0.1, 0.1, 0.5, 0.6)]  # fmt: skip
    out = []
    for name, rgb in _images():
        for box in boxes:
            for setup, ref in (({"mode": "mean"}, ()), ({"mode": "bands"}, ()),
                               ({"mode": "area"}, ()), ({"mode": "level"}, ()),
                               ({"mode": "area", "board": {"l": 50.0, "a": 2.0, "b": 8.0}},
                                (50.0, 2.0, 8.0)),
                               ({"mode": "level", "container": {"empty": 0.1, "full": 0.8}},
                                (0.1, 0.8))):  # fmt: skip
                out.append({"name": name, "rgb": rgb, "setup": setup, "box": _box(box),
                            "mode": setup["mode"], "ref": ref, "tuple": box})  # fmt: skip
    return out


def test_the_browsers_four_modes_give_the_same_numbers_as_console_vision_r9(tmp_path: Path) -> None:
    cases = _cases()
    js = _node(cases, tmp_path)
    assert len(js) == len(cases) > 150
    seen_levels = 0
    for c, want in zip(cases, js, strict=True):
        got = M.measure_of(c["rgb"], c["mode"], c["tuple"], c["ref"])
        where = (c["name"], c["setup"], c["tuple"])
        if c["mode"] == "mean":
            assert (got["l"], got["a"], got["b"]) == (
                want["lab"]["l"], want["lab"]["a"], want["lab"]["b"]), where  # fmt: skip
        elif c["mode"] == "bands":
            js_shares = {s["band"]: s["share"] for s in want["shares"]}
            mine = dict(zip(M.BANDS, got["shares"], strict=True))
            assert {k: v for k, v in mine.items() if v > 0} == js_shares, where
        elif c["mode"] == "area":
            assert got["area"] == want["area"], where
        else:
            assert (got["level"], got["sure"]) == (want["level"], want["sure"]), where
            seen_levels += want["sure"] > 0
    assert seen_levels >= 5  # the level parity is not only on "no line"


def test_the_bands_order_is_the_vision_contracts() -> None:
    from jarvis.vision.results import MEASURE_BANDS

    assert M.BANDS == MEASURE_BANDS and len(M.BANDS) == 13


# ---- every mode: its numbers only ---------------------------------------------------------------
def _frame(image: Any, at: float = 1_000.0) -> Frame:
    h, w = image.shape[:2]
    return Frame(image, at, int(at * 1000), w, h)


def test_each_mode_gives_exactly_its_numbers_and_never_geometry() -> None:
    m = M.LaptopMeasure()
    assert m.status() == READY
    img = SC.tiffin(1, filled={1: "rice"}).frame(0)
    ref = (60.0, 0.0, 0.0, 3.0)
    box = (0.30, 0.35, 0.12, 0.30)
    asks = [MeasureAsk(f"r{i}", mode, box, ref if mode in ("fill", "area") else ())
            for i, mode in enumerate(MEASURE_MODES)]  # fmt: skip
    got = m.measure(_frame(img), asks, "tiffin")
    assert set(got) == {a.region for a in asks}
    for ask in asks:
        numbers = got[ask.region]
        assert tuple(numbers) == M.MODE_NUMBERS[ask.mode], ask.mode
        assert not set(numbers) & GEOMETRY
        for v in numbers.values():
            values = v if isinstance(v, list) else [v]
            assert values and all(type(x) in (int, float) and math.isfinite(x) for x in values)
    assert len(got["r3"]["shares"]) == 13 and len(got["r7"]["hist"]) == M.EDGE_BINS


def test_a_bad_ask_is_left_out_and_fill_without_its_reference_too() -> None:
    m = M.LaptopMeasure()
    img = SC.tiffin(1).frame(0)
    box, odd = (0.3, 0.35, 0.1, 0.3), (0.1, 0.1, 0.1, 0.1)
    asks = [MeasureAsk("c1", "fill", box), MeasureAsk("c2", "mean", box),
            MeasureAsk("Bad Name", "mean", odd), MeasureAsk("c3", "colour", odd)]  # fmt: skip
    got = m.measure(_frame(img), asks, "tiffin")
    assert set(got) == {"c2"}


# ---- the laptop's four ---------------------------------------------------------------------------
def test_fill_tells_a_filled_compartment_from_an_empty_one() -> None:
    empty = SC.tiffin(1, look=SC.VARIATIONS[0])
    box = empty.regions["c1"]
    ref = M.reference(empty.frame(0), box)
    asks = [MeasureAsk("c1", "fill", box, (*ref["lab"], ref["spread"]))]
    m = M.LaptopMeasure()
    same = m.measure(_frame(SC.tiffin(1).frame(5)), asks, "t")["c1"]
    assert same["score"] <= 6 and same["de"] <= 6
    for food in ("rice", "dal", "sabzi", "curd"):
        full = m.measure(_frame(SC.tiffin(1, filled={1: food}).frame(5)), asks, "t")["c1"]
        assert full["score"] >= 12, food
        assert math.isclose(full["score"], full["de"] + 0.5 * full["spread"], abs_tol=0.02)


def test_motion_is_nought_on_the_first_look_and_on_a_still_scene_and_rises_with_a_ladle() -> None:
    m = M.LaptopMeasure(clock=lambda: 0.0)
    still = SC.pot(4, kind="rolling", look=SC.Look(noise=0.0))
    ask = [MeasureAsk("pot", "motion", SC.POT)]
    assert m.measure(_frame(SC.pot(4, kind="lid").frame(0)), ask, "b")["pot"]["change"] == 0.0
    quiet = SC.pot(4, kind="lid", look=SC.Look(noise=0.0))
    m.measure(_frame(quiet.frame(1)), ask, "q")
    assert m.measure(_frame(quiet.frame(2)), ask, "q")["pot"]["change"] == 0.0
    stir = SC.pot(4, kind="stir")
    m.measure(_frame(stir.frame(0)), ask, "s")
    moved = m.measure(_frame(stir.frame(6)), ask, "s")["pot"]["change"]
    assert moved > 1.0
    m.measure(_frame(still.frame(0)), ask, "r")
    assert m.measure(_frame(still.frame(1)), ask, "r")["pot"]["change"] > 0.2  # rolling specks


def test_blobs_count_the_bubbles_that_come_and_go_and_not_the_noise() -> None:
    jar = SC.jar(3)
    top = jar.truth["level"](0.0)
    band = (SC.JAR[0] + 0.01, top, SC.JAR[2] - 0.02, 0.08)
    ask = [MeasureAsk("band", "blobs", band)]
    m = M.LaptopMeasure(clock=lambda: 0.0)
    first = m.measure(_frame(jar.frame(0)), ask, "batter")["band"]
    assert first["appeared"] == 0 and first["vanished"] == 0 and 2 <= first["count"] <= 7
    same = m.measure(_frame(jar.frame(10)), ask, "batter")["band"]  # 1 s later: the same bubbles
    assert same["appeared"] == 0 and same["vanished"] == 0
    later = m.measure(_frame(jar.frame(40)), ask, "batter")["band"]  # 4 s: new bubbles
    assert later["appeared"] + later["vanished"] >= 2
    plain = SC.jar(3, look=SC.Look(noise=6.0))
    flat = (SC.JAR[0] + 0.02, plain.truth["level"](0.0) + 0.09, SC.JAR[2] - 0.04, 0.12)
    n = M.LaptopMeasure(clock=lambda: 0.0)
    calm = [n.measure(_frame(plain.frame(i)), [MeasureAsk("low", "blobs", flat)], "x")["low"]
            for i in (0, 10, 20)]  # fmt: skip
    assert all(c["count"] == 0 and c["appeared"] == 0 for c in calm)  # the grain: no bubble


def test_edges_tell_a_shut_clip_from_an_open_one_against_its_own_two_references() -> None:
    shut_still = SC.clips(2, states=("shut",) * 4)
    open_still = SC.clips(2, states=("open",) * 4)
    now = SC.clips(2, states=("shut", "open", "shut", "open"), look=SC.VARIATIONS[4])
    m = M.LaptopMeasure()
    asks = [MeasureAsk(f"k{n}", "edges", now.regions[f"k{n}"]) for n in (1, 2, 3, 4)]
    got = m.measure(_frame(now.frame(3)), asks, "latch")
    for numbers in got.values():
        assert numbers["strength"] > 0 and math.isclose(sum(numbers["hist"]), 1.0, abs_tol=0.01)

    def dist(p: list[float] | tuple[float, ...], q: list[float] | tuple[float, ...]) -> float:
        return sum(abs(a - b) for a, b in zip(p, q, strict=True))

    for n, truth in now.truth["clips"].items():
        box = now.regions[f"k{n}"]
        shut = M.reference(shut_still.frame(0), box)["hist"]
        opened = M.reference(open_still.frame(0), box)["hist"]
        mine = got[f"k{n}"]["hist"]
        assert (dist(mine, shut) < dist(mine, opened)) == (truth == "shut"), n
    flat = m.measure(_frame(np.full((360, 640, 3), 128, np.uint8)), asks[:1], "latch")["k1"]
    assert flat["strength"] == 0.0 and flat["hist"] == [0.125] * 8  # no edge: no direction


def test_reference_numbers_fit_the_set_ups_ref_model() -> None:
    from jarvis.coach.home.setups import Ref

    scene = SC.clips(2)
    ref = M.reference(scene.frame(0), scene.regions["k1"])
    assert set(ref) == {"lab", "spread", "strength", "hist"}
    Ref.model_validate(ref)
    assert M.reference(np.zeros((40, 40, 3), np.uint8), (0.0, 0.0, 1.0, 1.0))["lab"][0] == 0.0


# ---- the signature rule (plan 4.4) ---------------------------------------------------------------
def test_one_small_grey_copy_per_session_and_region_until_the_next_look_or_ten_seconds() -> None:
    t = [0.0]
    m = M.LaptopMeasure(clock=lambda: t[0])
    pot = SC.pot(4, kind="stir")
    asks = [MeasureAsk("rim", "motion", SC.RIM), MeasureAsk("pot", "motion", SC.POT),
            MeasureAsk("c1", "mean", SC.POT)]  # fmt: skip
    m.measure(_frame(pot.frame(0)), asks, "boil-over")
    m.measure(_frame(pot.frame(0)), asks[:1], "cook-steps")
    kept = m.kept()
    assert set(kept) == {("boil-over", "rim"), ("boil-over", "pot"), ("cook-steps", "rim")}
    assert all(h <= M.SIGNATURE_SIDE and w <= M.SIGNATURE_SIDE for h, w in kept.values())
    m.forget("boil-over")
    assert set(m.kept()) == {("cook-steps", "rim")}
    t[0] = M.SIGNATURE_KEEP_S + 0.1
    after = m.measure(_frame(pot.frame(6)), asks[:1], "cook-steps")["rim"]
    assert after["change"] == 0.0  # too old: no last look
    m.close()
    assert m.kept() == {}


async def test_a_signature_is_never_in_a_report_a_log_line_or_the_data_folder(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    real = M.LaptopMeasure()
    seen: list[Any] = []

    class Spy(M.LaptopMeasure):
        def measure(self, frame: Any, asks: Any, key: str) -> dict[str, dict[str, Any]]:
            out = real.measure(frame, asks, key)
            seen.extend(np.asarray(v).ravel().tolist() for v in real._signatures_now())  # noqa: SLF001
            return out

    rule = K.KitchenRule("boil-over", asks=(MeasureAsk("rim", "motion", SC.RIM),
                                           MeasureAsk("pot", "blobs", SC.POT)))  # fmt: skip
    w = K.kitchen(SC.pot(4, kind="stir").frame, rule, measure=Spy())
    w.rt.apply(K.coach(1, K.part("boil-over")))
    await K.steps(w, 6)
    assert w.src.reads >= 4 and seen
    wire = json.dumps([e.model_dump(mode="json") for e in w.sink.events])
    numbers = {round(float(v), 3) for chunk in seen for v in chunk if float(v) != round(float(v))}
    sent = {round(float(v), 3) for e in w.sink.events for v in _numbers(e.model_dump(mode="json"))}
    assert not (numbers - {0.0}) & sent and "signature" not in wire
    logged = " ".join(r.getMessage() + json.dumps(r.__dict__, default=str) for r in caplog.records)
    assert "signature" not in logged.lower()
    assert list(tmp_path.iterdir()) == []
    assert all("signature" not in str(v) for r in rule.results for v in r.get("data", {}).values())


def _numbers(obj: Any) -> list[float]:
    if isinstance(obj, float):
        return [obj]
    if isinstance(obj, dict):
        return [x for v in obj.values() for x in _numbers(v)]
    if isinstance(obj, list):
        return [x for v in obj for x in _numbers(v)]
    return []
