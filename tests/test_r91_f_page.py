# tests/test_r91_f_page.py -- R9.1 builder F (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.5, D3, D5;
# ADR-71; seams S5 and S6): the kitchen set-ups on the home laptop. The 0600 store (numbers only,
# written whole, Privacy's "Forget" by a newer forget_rev, once); the laptop's own page
# (`localhost:8098/kitchen`): the Host and Origin checks, the sign-in and CSRF; the still from
# the kitchen camera, refused unless the camera may look and passed the no-cloud check, held in
# memory only and NEVER written, logged, sent or put in an event; his marks measured on it into
# reference numbers. Made-up footage only (tests/fixtures/r9_1/scenes.py).
from __future__ import annotations

import json
import logging
import os
import stat
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import r91_fakes as K
from fastapi.testclient import TestClient

from jarvis.coach.home import setups as S
from jarvis.home.ports import SetupCount

SC = K.scenes()


def _box(b: tuple[float, float, float, float]) -> dict[str, float]:
    return {"x": b[0], "y": b[1], "w": b[2], "h": b[3]}


def _setups(rev: int = 0) -> S.Setups:
    tiffin = SC.tiffin(1)
    return K.setups_of(tiffin).model_copy(update={"rev": rev})


# ---- S5 · the store -----------------------------------------------------------------------------
def test_no_file_is_no_set_up_and_reading_writes_nothing(tmp_path: Path) -> None:
    store = S.SetupStore(tmp_path)
    assert store.load() == S.Setups() and store.counts() == ()
    assert store.for_part(K.part("tiffin")) is None
    assert list(tmp_path.iterdir()) == []


def test_a_save_is_whole_numbers_only_0600_and_one_rev_newer(tmp_path: Path) -> None:
    store = S.SetupStore(tmp_path)
    first = store.save(_setups())
    assert first.rev == 1 and store.save(first.model_copy(update={"rev": 0})).rev == 2
    path = tmp_path / S.SETUPS_FILE
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert sorted(p.name for p in tmp_path.iterdir()) == [S.SETUPS_FILE]  # no temporary file left
    raw = json.loads(path.read_text())
    assert set(raw) == {"v", "rev", "frame", "boxes", "prep", "pots", "jars"}
    assert store.load().boxes == first.boxes and store.load().rev == 2
    assert store.counts() == (SetupCount(kind="box", slot=1, parts=3, beside=4, clips=0, small=0),)
    got = store.for_part(K.part("tiffin"))
    assert got is not None and got["kind"] == "box" and len(got["compartments"]) == 3


def test_a_damaged_file_reads_as_no_set_up_and_says_only_its_class(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.DEBUG)
    (tmp_path / S.SETUPS_FILE).write_text('{"v": 1, "boxes": [{"slot": 9, "pixels": [1, 2, 3]}]}')
    assert S.SetupStore(tmp_path).load() == S.Setups()
    assert "pixels" not in caplog.text


def test_privacys_forget_deletes_the_file_once_per_newer_rev(tmp_path: Path) -> None:
    store = S.SetupStore(tmp_path)
    store.save(_setups())
    assert store.apply_forget(0) is False and store.load().boxes  # rev 0: nothing asked
    assert store.apply_forget(3) is True
    assert not (tmp_path / S.SETUPS_FILE).exists() and store.load() == S.Setups()
    store.save(_setups())  # he marks his spots again
    assert store.apply_forget(3) is False and store.load().boxes  # the same Forget: done already
    again = S.SetupStore(tmp_path)  # after a restart too
    assert again.apply_forget(3) is False and again.load().boxes
    assert again.apply_forget(4) is True and again.load() == S.Setups()
    store.forget()  # nothing there: no error


def test_a_newer_file_is_read_again(tmp_path: Path) -> None:
    store = S.SetupStore(tmp_path)
    assert store.for_part(K.part("tiffin")) is None
    S.SetupStore(tmp_path).save(_setups())  # the page's own store saves
    assert store.for_part(K.part("tiffin")) is not None


# ---- S6 · the page -------------------------------------------------------------------------------
CODE = "made-up-code-123"
HOST = "localhost:8098"


class FakeKitchen:
    """The kitchen camera's part of the bridge, as the page sees it (`homevision.KitchenCamera`)."""

    def __init__(self, tmp: Path, *, why: str = "", image: Any = None) -> None:
        self.camera = "kitchen_cam"
        self.store = S.SetupStore(tmp)
        self.why = why
        self.image = image if image is not None else SC.tiffin(1).frame(0)
        self.taken = 0

    def still_refused(self) -> str:
        return self.why

    def still(self) -> Any:
        from jarvis.homebridge.kitchen_page import StillRefused

        if self.why:
            raise StillRefused(self.why)
        self.taken += 1
        return self.image


def _client(tmp: Path, kitchen: Any, now: list[float] | None = None) -> TestClient:
    from jarvis.homebridge.local_page import create_local_app

    clock = now or [1_000.0]
    peer = type("Plugin", (), {"kitchen": kitchen})() if kitchen is not None else None
    app = create_local_app(object(), CODE, now=lambda: clock[0], kitchen=lambda: peer)  # type: ignore[arg-type]
    return TestClient(app, base_url=f"http://{HOST}")


def _signed(c: TestClient) -> dict[str, str]:
    ok = c.post("/kitchen/api/login", json={"code": CODE})
    assert ok.status_code == 200
    return {"x-csrf": ok.json()["csrf"]}


def test_the_page_and_its_files_are_served_with_the_faces_pages_guards(tmp_path: Path) -> None:
    c = _client(tmp_path, FakeKitchen(tmp_path))
    page = c.get("/kitchen")
    assert page.status_code == 200 and page.headers["content-type"].startswith("text/html")
    assert "default-src 'self'" in page.headers["content-security-policy"]
    assert page.headers["cache-control"] == "no-store"
    for name, kind in (("kitchen.js", "text/javascript"), ("kitchen.css", "text/css")):
        got = c.get(f"/kitchen/{name}")
        assert got.status_code == 200 and got.headers["content-type"].startswith(kind), name
    font = c.get("/kitchen/rajdhani-latin-600-normal.woff2")
    assert font.status_code == 200 and font.headers["content-type"] == "font/woff2"
    assert c.get("/kitchen/../faces.js").status_code == 404
    assert c.get("/kitchen/other.js").status_code == 404
    assert c.get("/kitchen", headers={"host": "192.168.1.9:8098"}).status_code == 403  # D3
    html = page.text
    assert "http" not in html.replace("http://localhost:8098", "")  # nothing remote
    assert "<script" in html and "inline" not in html and "onclick" not in html


def test_the_fonts_are_the_consoles_own_files_byte_for_byte() -> None:
    from jarvis.homebridge.kitchen_page import FONTS

    ours = (
        Path(__file__).resolve().parents[1] / "src" / "jarvis" / "homebridge" / "static" / "fonts"
    )
    console = ours.parents[2] / "api" / "static" / "fonts"
    assert FONTS and all((ours / n).read_bytes() == (console / n).read_bytes() for n in FONTS)
    for licence in ("OFL-orbitron.txt", "OFL-rajdhani.txt", "OFL-share-tech-mono.txt"):
        assert (ours / licence).read_bytes() == (console / licence).read_bytes()


def test_sign_in_and_csrf_guard_every_route(tmp_path: Path) -> None:
    c = _client(tmp_path, FakeKitchen(tmp_path))
    assert c.get("/kitchen/api/setups").status_code == 401
    assert c.post("/kitchen/api/still").status_code == 401
    csrf = _signed(c)
    assert c.post("/kitchen/api/still").status_code == 403  # no token
    assert c.put("/kitchen/api/setups/box/1", json={"step": "box"}).status_code == 403
    bad = c.post("/kitchen/api/still", headers={**csrf, "origin": "http://evil.example"})
    assert bad.status_code == 403 and bad.json()["error"] == "bad_origin"
    assert c.post("/kitchen/api/logout", headers=csrf).status_code == 200
    assert c.get("/kitchen/api/setups").status_code == 401


def test_setups_lists_his_marks_and_counts_for_this_laptop_only(tmp_path: Path) -> None:
    k = FakeKitchen(tmp_path)
    k.store.save(_setups())
    c = _client(tmp_path, k)
    _signed(c)
    got = c.get("/kitchen/api/setups").json()
    assert got["camera"] == {"id": "kitchen_cam", "still": "", "held": False}
    assert got["setups"]["boxes"][0]["slot"] == 1 and got["counts"][0]["kind"] == "box"
    none = _client(tmp_path, None)
    _signed(none)
    off = none.get("/kitchen/api/setups")
    assert off.status_code == 200 and off.json()["camera"] is None  # not in this bridge


def test_a_still_is_refused_with_his_words_when_the_camera_may_not_look(tmp_path: Path) -> None:
    from jarvis.coach.home.kitchen_words import NOT_PASSED

    k = FakeKitchen(tmp_path, why=NOT_PASSED)
    c = _client(tmp_path, k)
    csrf = _signed(c)
    got = c.post("/kitchen/api/still", headers=csrf)
    assert got.status_code == 409 and got.json() == {"error": "refused", "detail": NOT_PASSED}
    assert k.taken == 0
    assert c.get("/kitchen/api/setups").json()["camera"]["still"] == NOT_PASSED
    none = _client(tmp_path, None)
    csrf = _signed(none)
    assert none.post("/kitchen/api/still", headers=csrf).status_code == 404


def test_the_still_is_one_jpeg_in_memory_never_written_logged_or_sent(
    tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    pytest.importorskip("cv2")  # the still is a JPEG made by OpenCV, as on the kit
    caplog.set_level(logging.DEBUG)
    data = tmp_path / "data"
    data.mkdir()
    k = FakeKitchen(data)
    c = _client(data, k)
    csrf = _signed(c)
    got = c.post("/kitchen/api/still", headers=csrf)
    assert got.status_code == 200 and got.headers["content-type"] == "image/jpeg"
    assert got.content[:3] == b"\xff\xd8\xff" and got.headers["cache-control"] == "no-store"
    assert k.taken == 1 and list(data.iterdir()) == []  # nothing on disk
    assert c.get("/kitchen/api/setups").json()["camera"]["held"] is True
    assert c.delete("/kitchen/api/still", headers=csrf).json() == {"held": False}
    assert c.get("/kitchen/api/setups").json()["camera"]["held"] is False
    for record in caplog.records:
        line = record.getMessage() + json.dumps(record.__dict__, default=str)
        assert "\\xff\\xd8" not in line and "jpeg" not in line.lower() or "image/jpeg" in line


def test_the_still_is_dropped_after_ten_minutes(tmp_path: Path) -> None:
    from jarvis.homebridge.kitchen_page import STILL_KEEP_S

    clock = [1_000.0]
    c = _client(tmp_path, FakeKitchen(tmp_path), clock)
    csrf = _signed(c)
    c.post("/kitchen/api/still", headers=csrf)
    clock[0] += STILL_KEEP_S + 1
    assert c.get("/kitchen/api/setups").json()["camera"]["held"] is False
    marks = {"step": "spots", "spots": [_box(SC.BOWL)]}
    gone = c.put("/kitchen/api/setups/prep/1", headers=csrf, json=marks)
    assert gone.status_code == 409 and gone.json()["error"] == "no_still"


def _mark_box(c: TestClient, csrf: dict[str, str], scene: Any) -> Any:
    r = scene.regions
    body = {"step": "box", "outline": _box(r["box"]),
            "compartments": [_box(r[f"c{n}"]) for n in (1, 2, 3)],
            "beside": [_box(r["b1"])]}  # fmt: skip
    return c.put("/kitchen/api/setups/box/1", headers=csrf, json=body)


def test_his_marks_become_reference_numbers_measured_on_the_still(tmp_path: Path) -> None:
    pytest.importorskip("cv2")  # the still is a JPEG made by OpenCV, as on the kit
    from jarvis.coach.home import measure as M

    scene = SC.tiffin(1)
    k = FakeKitchen(tmp_path, image=scene.frame(0))
    c = _client(tmp_path, k)
    csrf = _signed(c)
    c.post("/kitchen/api/still", headers=csrf)
    got = _mark_box(c, csrf, scene)
    assert got.status_code == 200, got.text
    saved = k.store.load()
    box = saved.boxes[0]
    want = M.reference(scene.frame(0), scene.regions["c2"])
    assert box.compartments[1].empty is not None
    assert box.compartments[1].empty.lab == pytest.approx(want["lab"])
    assert got.json()["counts"] == [{"kind": "box", "slot": 1, "parts": 3, "beside": 1,
                                     "clips": 0, "small": 0, "lid": False}]  # fmt: skip
    raw = (tmp_path / S.SETUPS_FILE).read_text()
    assert "jpeg" not in raw.lower() and len(raw) < 6_000  # numbers, never the picture


def test_clips_take_a_shut_still_then_an_open_one_and_a_tiny_clip_is_refused(
    tmp_path: Path,
) -> None:
    pytest.importorskip("cv2")  # the still is a JPEG made by OpenCV, as on the kit
    from jarvis.coach.home.kitchen_words import TOO_SMALL

    tiffin = SC.tiffin(1)
    shut, opened = SC.clips(2, states=("shut",) * 4), SC.clips(2, states=("open",) * 4)
    k = FakeKitchen(tmp_path, image=tiffin.frame(0))
    c = _client(tmp_path, k)
    csrf = _signed(c)
    c.post("/kitchen/api/still", headers=csrf)
    assert _mark_box(c, csrf, tiffin).status_code == 200
    clip_boxes = [_box(shut.regions[f"k{n}"]) for n in (1, 2, 3, 4)]
    k.image = shut.frame(0)
    c.post("/kitchen/api/still", headers=csrf)
    tiny = {"step": "clips", "clips": [*clip_boxes[:3], {"x": 0.5, "y": 0.5, "w": 0.02, "h": 0.03}]}
    refused = c.put("/kitchen/api/setups/box/1", headers=csrf, json=tiny)
    assert refused.status_code == 422 and refused.json()["detail"] == TOO_SMALL
    assert c.put("/kitchen/api/setups/box/1", headers=csrf,
                 json={"step": "clips", "clips": clip_boxes}).status_code == 200  # fmt: skip
    k.image = opened.frame(0)
    c.post("/kitchen/api/still", headers=csrf)
    done = c.put("/kitchen/api/setups/box/1", headers=csrf, json={"step": "open"})
    assert done.status_code == 200
    box = k.store.load().boxes[0]
    assert len(box.clips) == 4 and all(cl.open is not None for cl in box.clips)
    assert box.clips[0].shut.hist != box.clips[0].open.hist  # type: ignore[union-attr]
    assert len(box.compartments) == 3  # the box's own marks are kept


def test_the_pot_the_jar_and_the_prep_spots_and_forgetting_one(tmp_path: Path) -> None:
    pytest.importorskip("cv2")  # the still is a JPEG made by OpenCV, as on the kit
    pot, jar = SC.pot(4, kind="rolling"), SC.jar(3)
    k = FakeKitchen(tmp_path, image=pot.frame(0))
    c = _client(tmp_path, k)
    csrf = _signed(c)
    c.post("/kitchen/api/still", headers=csrf)
    rim = {"step": "rim", "rim": _box(SC.RIM), "pot": _box(SC.POT)}
    assert c.put("/kitchen/api/setups/pot/1", headers=csrf, json=rim).status_code == 200
    k.image = SC.pot(4, kind="lid").frame(150)
    c.post("/kitchen/api/still", headers=csrf)
    assert c.put("/kitchen/api/setups/pot/1", headers=csrf, json={"step": "lid"}).status_code == 200
    k.image = jar.frame(0)
    c.post("/kitchen/api/still", headers=csrf)
    marks = {"step": "jar", "box": _box(SC.JAR), "bottom": jar.truth["bottom"],
             "level": jar.truth["level"](0.0), "top": jar.truth["top"]}  # fmt: skip
    assert c.put("/kitchen/api/setups/jar/2", headers=csrf, json=marks).status_code == 200
    upside = {**marks, "top": 0.9}
    assert c.put("/kitchen/api/setups/jar/2", headers=csrf, json=upside).status_code == 422
    c.post("/kitchen/api/still", headers=csrf)
    spots = {"step": "spots", "spots": [_box(SC.BOWL)]}
    assert c.put("/kitchen/api/setups/prep/1", headers=csrf, json=spots).status_code == 200
    saved = k.store.load()
    assert (
        saved.pots[0].lid is not None and saved.jars[0].slot == 2 and len(saved.prep[0].spots) == 1
    )
    assert c.put("/kitchen/api/setups/pot/4", headers=csrf, json=rim).status_code == 422  # 3 pots
    assert (
        c.put("/kitchen/api/setups/box/1", headers=csrf, json={"step": "open"}).status_code == 409
    )
    gone = c.delete("/kitchen/api/setups/jar/2", headers=csrf)
    assert gone.status_code == 200 and k.store.load().jars == ()
    odd = c.put("/kitchen/api/setups/pot/1", headers=csrf, json={"step": "rim", "pixels": [1]})
    assert odd.status_code == 422


def test_the_page_words_say_the_still_stays_on_this_laptop() -> None:
    static = Path(__file__).resolve().parents[1] / "src" / "jarvis" / "homebridge" / "static"
    html = (static / "kitchen.html").read_text()
    js = (static / "kitchen.js").read_text()
    assert "This still stays on this laptop." in html
    assert "never saved or sent anywhere" in html
    assert "innerHTML" not in js and "eval(" not in js and "fetch('http" not in js
    assert "localStorage" not in js and "sessionStorage" not in js  # nothing of his kept here
    assert all(ord(ch) < 128 for ch in js)


def test_the_data_folder_never_holds_a_picture_after_a_whole_set_up(tmp_path: Path) -> None:
    scene = SC.tiffin(1)
    k = FakeKitchen(tmp_path, image=scene.frame(0))
    c = _client(tmp_path, k)
    csrf = _signed(c)
    c.post("/kitchen/api/still", headers=csrf)
    _mark_box(c, csrf, scene)
    for path in tmp_path.rglob("*"):
        data = path.read_bytes()
        assert b"\xff\xd8\xff" not in data and path.suffix in (".json", ".forget"), path
        assert oct(stat.S_IMODE(os.stat(path).st_mode)) == oct(0o600)
    assert np.asarray(scene.frame(0)).nbytes > 600_000  # the picture was big; the file is not


def test_the_pages_colours_are_the_consoles_tokens_day_and_night() -> None:
    import re

    root = Path(__file__).resolve().parents[1] / "src" / "jarvis"
    ours = (root / "homebridge" / "static" / "kitchen.css").read_text()
    console = (root / "api" / "static" / "console.css").read_text()

    def tokens(css: str, head: str) -> dict[str, str]:
        start = css.index(head)
        block = css[start : css.index("}", start)]
        block = re.sub(r"/\*.*?\*/", "", block, flags=re.S)
        return {k: v.strip() for k, v in re.findall(r"(--[a-z0-9-]+):([^;]+);", block + ";")}

    for head in (":root{", 'html[data-surface="night"]{', 'html[data-theme="workshop"]{'):
        mine, theirs = tokens(ours, head), tokens(console, head)
        assert len(mine) >= 4 and all(theirs[k] == v for k, v in mine.items()), head
