# tests/test_r91_fixtures.py -- R9.1 I0 seam S17 (docs/plans/r9-1-kitchen-camera.md v9.1.1 8): the
# made-up footage (tests/fixtures/r9_1/scenes.py) and the fake RTSP source that plays it on a fake
# clock through the REAL runtime (tests/r91_fakes.py). Seeded and repeatable to the byte; at the
# sub-stream's size; each family's truth holds; and a scene's set-up, sessions and numbers reach a
# kitchen rule through the runtime while nothing of the frame or the regions leaves in a report.
from __future__ import annotations

import json
from typing import Any

import numpy as np
import pytest
import r91_fakes as K

from jarvis.coach.home import MeasureAsk

S = K.scenes()


def _families() -> list[tuple[str, Any]]:
    return [
        ("tiffin", S.tiffin(filled={1: "rice", 3: "dal"}, beside={1: "spoon", 2: "banana"})),
        ("tiffin_off", S.tiffin(filled={1: "curd"}, off_spot=True)),
        ("clips", S.clips(states=("shut", "open", "half", "shut"))),
        ("jar", S.jar()),
        ("jar_night", S.jar(night=True)),
        ("foam", S.pot(kind="foam")),
        ("steam", S.pot(kind="steam")),
        ("stir", S.pot(kind="stir")),
        ("lid", S.pot(kind="lid")),
        ("hand", S.pot(kind="hand")),
        ("rolling", S.pot(kind="rolling")),
        ("cook", S.cook()),
    ]


@pytest.mark.parametrize(
    ("name", "scene"), _families(), ids=lambda v: v if isinstance(v, str) else ""
)
def test_every_family_is_seeded_sub_stream_footage(name: str, scene: Any) -> None:
    a, b = scene.frame(123), scene.frame(123)
    assert a.shape == (S.H, S.W, 3) == (360, 640, 3) and a.dtype == np.uint8
    assert np.array_equal(a, b)  # the same frame, byte for byte
    assert not np.array_equal(a, scene.frame(124))  # sensor noise moves
    for box in scene.regions.values():
        x, y, w, h = box
        assert 0 <= x <= 1 and 0 <= y <= 1 and x + w <= 1.0001 and y + h <= 1.0001, name


@pytest.mark.parametrize("look", S.VARIATIONS, ids=lambda look: f"{look.tint}-{look.light}")
def test_every_change_of_light_noise_blur_flicker_and_shake_applies(look: Any) -> None:
    plain_frame = S.tiffin(filled={1: "rice"}).frame(10).astype(float)
    seen = S.tiffin(filled={1: "rice"}, look=look).frame(10).astype(float)
    assert seen.shape == plain_frame.shape
    if look.grey:
        assert np.array_equal(seen[..., 0], seen[..., 1])  # the grey night picture
    if look.light != 1.0:
        assert (seen.mean() < plain_frame.mean()) == (look.light < 1.0)


def _mean(frame: Any, box: tuple[float, float, float, float]) -> float:
    x0, y0, x1, y1 = S.px(box)
    return float(frame[y0:y1, x0:x1].mean())


def test_the_truth_of_each_family_holds() -> None:
    t = S.tiffin(filled={1: "rice", 3: "dal"})
    f = t.frame(0)
    assert t.truth["compartments"] == {1: "rice", 2: None, 3: "dal"} and t.truth["on_spot"]
    spread = [float(f[slice(*S.px(t.regions[c])[1::2]), slice(*S.px(t.regions[c])[0::2])].std())
              for c in ("c1", "c2")]  # fmt: skip
    assert spread[0] > spread[1] + 5  # grainy rice against an empty steel compartment
    foam = S.pot(kind="foam", foam_from=10, foam_to=40)
    assert (
        foam.truth["foam"](5) == 0
        and foam.truth["foam"](40) == 1.0
        and foam.truth["over_rim_at"] == 40
    )
    assert _mean(foam.frame(380), S.RIM) > _mean(foam.frame(50), S.RIM) + 10  # white foam rises
    jar = S.jar(start=0.35)
    assert jar.truth["level"](8 * 3600) < jar.truth["level"](0)  # the top line moves up
    assert abs(jar.truth["rise"](14 * 3600) - 1.5) < 1e-9 and jar.truth["rise"](0) == 0
    steam = S.pot(kind="steam")
    assert steam.truth["over_rim_at"] is None  # steam never overflows
    assert [e for e, _ in S.cook().truth["events"]] == ["added", "stirring", "boiling"]


# ---- the fake RTSP source plays a scene through the real runtime --------------------------------
async def test_a_tiffin_scene_reaches_a_kitchen_rule_through_the_real_runtime() -> None:
    scene = S.tiffin(filled={1: "rice", 3: "dal"})
    setups = K.setups_of(scene, slot=1)

    class Asks(K.KitchenRule):
        def measure_asks(self, state: Any, setup: Any) -> Any:
            self.setups.append(setup)
            slot = (setup or {}).get("slot") or {}
            return tuple(
                MeasureAsk(f"c{n}", "fill", tuple(c["box"][k] for k in "xywh"))
                for n, c in enumerate(slot.get("compartments", []), start=1)
            )  # fmt: skip

    rule = Asks("tiffin", tasks=("objects", "measure"))
    w = K.kitchen(scene.frame, rule, setups=K.setup_store(setups))
    w.rt.apply(K.coach(1, K.part("tiffin", slot=1, compartments=(1, 2, 3), once=True)))
    await K.steps(w, 8)
    assert w.src.reads == 3 and len(w.sink.tallies()) == 1  # one check: 3 looks, its tally
    regions = [r["data"]["regions"] for r in rule.results if r["task"] == "measure"]
    assert len(regions) == 3 and all(set(g) == {"c1", "c2", "c3"} for g in regions)
    spread = {c: regions[0][c]["spread"] for c in ("c1", "c2", "c3")}
    assert spread["c1"] > spread["c2"] + 5 and spread["c3"] > spread["c2"]  # filled vs empty
    wire = "".join(e.model_dump_json() for e in w.sink.events)
    assert "rice" not in wire and '"box"' not in wire
    for c in scene.regions.values():
        assert not any(json.dumps(v) in wire for v in c if round(v, 3) != v)


async def test_a_foaming_pot_plays_at_two_looks_a_second_on_the_fake_clock() -> None:
    scene = S.pot(kind="foam", foam_from=5, foam_to=15)
    rule = K.KitchenRule("boil-over", asks=(MeasureAsk("rim", "motion", S.RIM),))
    w = K.kitchen(scene.frame, rule, setups=K.setup_store(K.setups_of(scene)))
    w.rt.apply(K.coach(1, K.part("boil-over")))
    await K.steps(w, 40)  # 20 s of the fake clock
    gaps = np.diff(w.src.read_at)
    assert len(w.src.read_at) == 40 and np.allclose(gaps, 0.5, atol=0.11)
    light = [r["data"]["regions"]["rim"]["light"] for r in rule.results]
    assert light[-1] > light[0] + 5  # the foam's white reaches the rim band
    changes = [r["data"]["regions"]["rim"]["change"] for r in rule.results]
    assert changes[0] == 0.0 and max(changes) > 0  # the signature rule: the last look only
    assert rule.setups[-1]["slot"]["kind"] == "pot"
