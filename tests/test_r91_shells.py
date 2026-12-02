# tests/test_r91_shells.py -- R9.1 I0 seams S4, S5 and S6 (docs/plans/r9-1-kitchen-camera.md v9.1.1
# 4.4, 4.5): the laptop's `measure` (builder F's shell: the modes, the signature rule, "not
# installed"), the kitchen set-ups (the model and its heartbeat counts are I0's and frozen; the
# 0600 store is F's shell) and the kitchen set-up page's routes on the laptop's local app (the
# Faces page's Host check, sign-in and CSRF; 501 "not built yet" bodies). Each shell's contract.
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import r91_fakes as K
from fastapi.testclient import TestClient
from pydantic import ValidationError

from jarvis.coach.home import MEASURE_MODES, MeasureAsk
from jarvis.coach.home import measure as M
from jarvis.coach.home import setups as S
from jarvis.home.ports import SetupCount

# ---- S4 · measure on the laptop (builder F's shell) ---------------------------------------------


def test_the_laptop_measure_names_every_mode_and_is_ready() -> None:
    # builder F filled the shell (tests/test_r91_f_measure.py holds the numbers): it is ready now
    assert set(M.MODE_NUMBERS) == set(MEASURE_MODES) and len(MEASURE_MODES) == 8
    geometry = {"x", "y", "w", "h", "box", "points", "pixels", "image", "crop"}
    assert not {n for names in M.MODE_NUMBERS.values() for n in names} & geometry
    m = M.LaptopMeasure()
    assert m.status() == "ready" != M.NOT_INSTALLED
    frame = K.plain()(0)
    assert m.measure(frame, [MeasureAsk("c1", "fill", K.BOX)], "tiffin") == {}  # no reference
    m.forget("tiffin")
    m.close()
    assert M.SIGNATURE_SIDE == 32 and M.SIGNATURE_KEEP_S == 10.0  # plan 4.4's signature rule


async def test_a_kitchen_camera_whose_measure_is_not_installed_waits_and_says_why() -> None:
    w = K.kitchen(K.plain(), K.KitchenRule("boil-over"), measure=K.FakeMeasure(M.NOT_INSTALLED))
    w.rt.apply(K.coach(1, K.part("boil-over")))
    await K.steps(w, 3)
    assert w.src.reads == 0 and w.rt.why == M.NOT_INSTALLED


# ---- S5 · the set-ups on the laptop (the model: I0; the store: F) -------------------------------
def _ref(l_: float = 60.0) -> dict[str, Any]:
    return {"lab": (l_, 1.0, 2.0), "spread": 4.0}


def _box(x: float, y: float, w: float, h: float) -> dict[str, float]:
    return {"x": x, "y": y, "w": w, "h": h}


def _setups() -> S.Setups:
    return S.Setups.model_validate(
        {
            "boxes": [
                {
                    "slot": 1,
                    "outline": {"box": _box(0.2, 0.3, 0.3, 0.3), "empty": _ref()},
                    "compartments": [
                        {"box": _box(0.21, 0.31, 0.09, 0.12), "empty": _ref()},
                        {"box": _box(0.31, 0.31, 0.09, 0.12), "empty": _ref()},
                        {"box": _box(0.41, 0.31, 0.09, 0.12), "empty": _ref()},
                    ],
                    "beside": [{"box": _box(0.55, 0.3, 0.06, 0.1)}],
                    "clips": [
                        {"box": _box(0.20, 0.29, 0.02, 0.03), "shut": _ref(), "open": _ref(40)},
                        {"box": _box(0.48, 0.29, 0.05, 0.08), "shut": _ref()},
                    ],
                }
            ],
            "prep": [{"spots": [{"box": _box(0.05 * i, 0.7, 0.05, 0.1)} for i in range(6)]}],
            "pots": [{"slot": 1, "rim": {"box": _box(0.6, 0.2, 0.2, 0.08)}, "lid": _ref(80)}],
            "jars": [
                {
                    "slot": 1,
                    "box": _box(0.8, 0.5, 0.1, 0.3),
                    "bottom": 0.78,
                    "level": 0.7,
                    "top": 0.52,
                }
            ],  # fmt: skip
        }
    )


def test_the_heartbeat_sees_counts_only_with_too_small_parts_flagged() -> None:
    counts = _setups().counts()
    assert counts == (
        SetupCount(kind="box", slot=1, parts=3, beside=1, clips=2, small=1),  # a 13 x 11 px clip
        SetupCount(kind="prep", slot=1, parts=6, small=0),
        SetupCount(kind="pot", slot=1, parts=1, small=0, lid=True),
        SetupCount(kind="jar", slot=1, parts=1, small=0),
    )
    wire = "".join(c.model_dump_json() for c in counts)
    assert "." not in wire and "lab" not in wire and "empty" not in wire  # whole counts only


def test_a_session_reads_the_set_up_of_its_slot_or_none() -> None:
    s = _setups()
    got = s.for_part(K.part("latch", slot=1, once=True))
    assert got is not None and got["kind"] == "box" and len(got["clips"]) == 2
    assert got["frame"] == list(S.FRAME) or got["frame"] == S.FRAME
    assert s.for_part(K.part("boil-over", slot=1))["kind"] == "pot"  # type: ignore[index]
    assert s.for_part(K.part("batter", slot=2)) is None  # not set up: the coach says so
    assert set(S.USE_KIND) == {"tiffin", "latch", "prep", "boil-over", "cook-steps", "batter"}


@pytest.mark.parametrize(
    "bad",
    [
        {"boxes": [{"slot": 1, "outline": {"box": _box(0.8, 0.3, 0.3, 0.3)}}]},  # past the edge
        {"boxes": [{"slot": 6, "outline": {"box": _box(0.1, 0.1, 0.1, 0.1)}}]},
        {"pots": [{"slot": 1, "rim": {"box": _box(0.1, 0.1, 0.1, 0.1)}, "pixels": [1, 2]}]},
        {
            "jars": [
                {
                    "slot": 1,
                    "box": _box(0.1, 0.1, 0.1, 0.1),
                    "bottom": 0.2,
                    "level": 0.5,
                    "top": 0.1,
                }
            ]
        },  # fmt: skip
        {"pots": [{"slot": 1, "rim": {"box": _box(0.1, 0.1, 0.1, 0.1)}}] * 2},  # a slot twice
        {
            "prep": [
                {
                    "spots": [
                        {
                            "box": _box(0.1, 0.1, 0.1, 0.1),
                            "empty": {"lab": (60, 0, 0), "hist": [0.5] * 5},
                        }
                    ]
                }
            ]
        },  # fmt: skip
    ],
)
def test_a_set_up_that_isnt_numbers_in_the_frame_is_refused(bad: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        S.Setups.model_validate(bad)


def test_the_store_is_builder_fs_and_reads_nothing_into_no_set_up(tmp_path: Path) -> None:
    # builder F filled the store (tests/test_r91_f_page.py holds it): no file is no set-up
    store = S.SetupStore(tmp_path)
    assert store.path == tmp_path / "kitchen_setups.json"
    assert store.load() == S.Setups() and store.counts() == ()
    assert store.for_part(K.part("tiffin")) is None
    store.forget()
    assert list(tmp_path.iterdir()) == []  # nothing written


# ---- S6 · the kitchen set-up page on the laptop's local app ------------------------------------
CODE = "made-up-code-123"
HOST = {"host": "localhost:8098"}


def _client() -> TestClient:
    from jarvis.homebridge.local_page import create_local_app

    app = create_local_app(object(), CODE, now=lambda: 1_000.0, kitchen=lambda: None)  # type: ignore[arg-type]
    return TestClient(app, base_url="http://localhost:8098")


def test_the_kitchen_page_checks_the_host_and_the_sign_in_then_says_not_set_up() -> None:
    c = _client()
    evil = c.get("/kitchen/api/setups", headers={"host": "evil.example:8098"})
    assert evil.status_code == 403 and evil.json()["error"] == "bad_host"
    assert c.get("/kitchen/api/setups").status_code == 401  # sign in first
    assert c.post("/kitchen/api/still").status_code == 401
    assert c.post("/kitchen/api/login", json={"code": "wrong-code-0"}).status_code == 401
    ok = c.post("/kitchen/api/login", json={"code": CODE})
    assert ok.status_code == 200 and "Path=/kitchen" in ok.headers["set-cookie"]
    assert "HttpOnly" in ok.headers["set-cookie"] and "SameSite=strict" in ok.headers["set-cookie"]
    csrf = {"x-csrf": ok.json()["csrf"]}
    got = c.get("/kitchen/api/setups")  # builder F: no kitchen camera in this bridge
    assert got.status_code == 200 and got.json()["camera"] is None
    assert got.headers["cache-control"] == "no-store"
    assert c.post("/kitchen/api/still").status_code == 403  # no CSRF token: refused
    for method, path in (("POST", "/kitchen/api/still"), ("PUT", "/kitchen/api/setups/box/1"),
                         ("DELETE", "/kitchen/api/setups/jar/2")):  # fmt: skip
        got = c.request(method, path, headers=csrf, json={"step": "box"})
        assert got.status_code == 404 and got.json()["error"] == "not_set_up", path
    assert c.delete("/kitchen/api/still", headers=csrf).status_code == 200
    assert c.put("/kitchen/api/setups/bowl/1", headers=csrf).status_code == 422
    other = c.post("/kitchen/api/still", headers={**csrf, "origin": "https://evil.example"})
    assert other.status_code == 403 and other.json()["error"] == "bad_origin"
    assert c.post("/kitchen/api/logout", headers=csrf).status_code == 200
    assert c.get("/kitchen/api/setups").status_code == 401


def test_the_kitchen_page_is_builder_fs_and_the_faces_page_is_unchanged() -> None:
    c = _client()
    assert c.get("/kitchen").status_code == 200  # static/kitchen.html is builder F's
    assert c.get("/kitchen/other.js").status_code == 404
    assert c.post("/faces/api/login", json={"code": CODE}).status_code == 200
