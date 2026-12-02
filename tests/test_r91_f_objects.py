# tests/test_r91_f_objects.py -- R9.1 builder F (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.4, D2;
# ADR-72, amending ADR-57): `objects` on the home laptop, R13's SSD-MobileNet v1 (the same pinned
# file as the browser's, hash-checked) through onnxruntime. Its COCO ids map to the 80 labels as
# the browser's cocoObjects does (run in Node on the same numbers); a missing, changed or unpinned
# file, or no runtime, is "not installed" and loads nothing; the real model, where onnxruntime is
# installed, finds the person in R13's own self-check picture.
from __future__ import annotations

import importlib
import importlib.util
import json
import shutil
import subprocess
import types
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from jarvis.coach.home import objects_onnx as O
from jarvis.coach.home.engines import NO_OBJECTS, READY, Frame
from jarvis.vision.results import OBJECT_LABELS

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
R13 = STATIC / "vendor" / "vision" / "r13-1"


def _node(script: str, *args: Any) -> Any:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    done = subprocess.run(
        [node, "--input-type=module", "-e", script, json.dumps([STATIC.as_uri() + "/", *args])],
        capture_output=True, text=True, timeout=120, check=True,
    )  # fmt: skip
    return json.loads(done.stdout)


def test_the_pin_is_r13s_file_and_the_labels_are_the_vision_contracts() -> None:
    manifest = json.loads((R13 / "MANIFEST.json").read_text())["files"][O.SSD_MODEL.name]
    assert (O.SSD_MODEL.sha256, O.SSD_MODEL.size) == (manifest["sha256"], manifest["bytes"])
    assert O.SSD_MODEL.source == manifest["source"] and O.SSD_MODEL.licence in O.PERMISSIVE
    assert O.COCO_LABELS == OBJECT_LABELS and len(O.COCO_IDS) == 80
    assert O.pinned(R13 / O.SSD_MODEL.name, O.SSD_MODEL)


def test_coco_ids_map_to_labels_exactly_as_the_browsers_coco_objects() -> None:
    g = np.random.default_rng(7)
    n = 40
    classes = [float(c) for c in g.integers(0, 95, n)] + [1.4, 44.6, 12.0, 83.0]
    scores = [round(float(s), 6) for s in g.random(n)] + [0.9, 0.7, 0.99, 0.95]
    boxes = [round(float(b), 6) for b in g.uniform(-0.1, 1.1, (n + 4) * 4)]
    js = _node(
        """
        const [base, classes, scores, boxes, count] = JSON.parse(process.argv[1]);
        const r8 = await import(base + 'console-vision-r8.js');
        const got = r8.cocoObjects(classes, scores, boxes, count, 0.5, 50);
        process.stdout.write(JSON.stringify(got));
        """,
        classes, scores, boxes, n + 4,
    )  # fmt: skip
    mine = O.coco_objects(classes, scores, boxes, n + 4, 0.5, 50)
    assert mine == js and len(mine) > 10
    assert {o["label"] for o in mine} <= set(OBJECT_LABELS)


class FakeSession:
    def __init__(self, out: list[Any]) -> None:
        self.out = out
        self.fed: list[Any] = []

    def get_inputs(self) -> list[Any]:
        return [types.SimpleNamespace(name="inputs")]

    def run(self, names: Any, feeds: dict[str, Any]) -> list[Any]:
        self.fed.append(feeds["inputs"])
        return self.out


def _runtime(session: FakeSession) -> Any:
    def make(path: str, **kw: Any) -> FakeSession:
        session.opened = (path, kw)  # type: ignore[attr-defined]
        return session

    return types.SimpleNamespace(
        InferenceSession=make, SessionOptions=lambda: types.SimpleNamespace()
    )


def _loader(session: FakeSession) -> Any:
    """onnxruntime is the fake; NumPy and OpenCV are the real ones."""
    return lambda name: (
        _runtime(session) if name == O.ONNX_PACKAGE else importlib.import_module(name)
    )


def _frame() -> Frame:
    return Frame(np.full((360, 640, 3), 90, np.uint8), 1_000.0, 1_000_000, 640, 360)


def _models(tmp: Path) -> Path:
    (tmp / O.SSD_MODEL.name).write_bytes((R13 / O.SSD_MODEL.name).read_bytes())
    return tmp


def test_a_fake_session_gives_the_kitchens_labels_only_and_the_input_is_300_square(
    tmp_path: Path,
) -> None:
    out = [
        np.array([[[0.1, 0.2, 0.5, 0.4], [0.6, 0.6, 0.9, 0.8], [0.0, 0.0, 1.0, 1.0]]], np.float32),
        np.array([[50.0, 44.0, 1.0]], np.float32),  # COCO 50 spoon, 44 bottle, 1 person
        np.array([[0.9, 0.8, 0.95]], np.float32),
        np.array([3.0], np.float32),
    ]
    session = FakeSession(out)
    eng = O.OnnxObjects(_models(tmp_path), ("spoon", "bottle", "banana"),
                        load=_loader(session))  # fmt: skip
    assert eng.status() == READY
    found = eng.objects(_frame())
    assert [o["label"] for o in found] == ["spoon", "bottle"]  # best first
    assert "person" not in {o["label"] for o in found}  # not a kitchen thing: dropped
    fed = session.fed[0]
    assert fed.shape == (1, 300, 300, 3) and fed.dtype == np.uint8
    assert found and set(found[0]) == {"label", "score", "box"}
    eng.close()
    assert eng.status() == READY  # loads again on its next use


def test_a_throttled_engine_looks_at_most_every_so_often(tmp_path: Path) -> None:
    out = [np.zeros((1, 1, 4), np.float32), np.ones((1, 1), np.float32),
           np.ones((1, 1), np.float32), np.array([1.0], np.float32)]  # fmt: skip
    session = FakeSession(out)
    t = [0.0]
    eng = O.OnnxObjects(_models(tmp_path), ("person",), load=_loader(session),
                        every_s=0.5, clock=lambda: t[0])  # fmt: skip
    first = eng.objects(_frame())
    t[0] = 0.2
    assert eng.objects(_frame()) == first and len(session.fed) == 1
    t[0] = 0.6
    eng.objects(_frame())
    assert len(session.fed) == 2


@pytest.mark.parametrize("case", ["missing", "changed", "unpinned", "no_runtime"])
def test_anything_short_of_the_pinned_file_and_the_runtime_loads_nothing(
    tmp_path: Path, case: str
) -> None:
    calls: list[str] = []

    def load(name: str) -> Any:
        calls.append(name)
        if case == "no_runtime":
            raise ImportError(name)
        return _runtime(FakeSession([]))

    pin = O.SSD_MODEL
    if case != "missing":
        _models(tmp_path)
    if case == "changed":
        data = bytearray((tmp_path / pin.name).read_bytes())
        data[1000] ^= 0xFF
        (tmp_path / pin.name).write_bytes(bytes(data))
    if case == "unpinned":
        pin = O.ModelPin(pin.name, "", 0, pin.licence, pin.source)
    eng = O.OnnxObjects(tmp_path, ("spoon",), load=load, pin=pin)
    want = O.NO_RUNTIME if case == "no_runtime" else NO_OBJECTS
    assert eng.status() == want and eng.objects(_frame()) == []
    assert (calls == []) == (case != "no_runtime")  # a wrong file never reaches the runtime


@pytest.mark.skipif(importlib.util.find_spec("onnxruntime") is None, reason="onnxruntime missing")
def test_the_real_model_finds_the_person_in_r13s_self_check_picture() -> None:
    pixels = _node(
        """
        const [base] = JSON.parse(process.argv[1]);
        const r13 = await import(base + 'console-vision-r13.js');
        process.stdout.write(JSON.stringify(Array.from(r13.silhouette())));
        """
    )
    image = np.array(pixels, np.uint8).reshape(300, 300, 3)
    eng = O.OnnxObjects(R13, ("person",))
    assert eng.status() == READY
    (person,) = [o for o in eng.objects(Frame(image, 1.0, 1, 300, 300)) if o["label"] == "person"][
        :1
    ]
    check = json.loads((R13 / "MANIFEST.json").read_text())["files"][O.SSD_MODEL.name]["selfcheck"]
    assert abs(person["score"] - check["score"]) <= check["tol"]
    ymin, xmin, ymax, xmax = check["box"]
    b = person["box"]
    got = (b["y"], b["x"], b["y"] + b["h"], b["x"] + b["w"])
    assert all(
        abs(p - q) <= check["tol"] for p, q in zip(got, (ymin, xmin, ymax, xmax), strict=True)
    )
    eng.close()


def test_the_runtime_is_hash_locked_in_the_bridge_image() -> None:
    lock = (ROOT / "deploy" / "home" / "bridge-requirements.txt").read_text()
    block = lock[lock.index(f"{O.ONNX_PACKAGE}==") :].split("\n")
    assert block[0].startswith(f"{O.ONNX_PACKAGE}=={O.ONNX_VERSION} ")
    hashes = [line for line in block[1:3] if "--hash=sha256:" in line]
    assert len(hashes) == 2  # the two Linux wheels for the bridge image's Python
    models = (ROOT / "deploy" / "home" / "models" / "MODELS.txt").read_text()
    line = next(x for x in models.splitlines() if O.SSD_MODEL.name in x and not x.startswith("#"))
    sha, size, licence, name, source = line.split(maxsplit=4)
    assert (sha, int(size), name, source) == (O.SSD_MODEL.sha256, O.SSD_MODEL.size,
                                              O.SSD_MODEL.name, O.SSD_MODEL.source)  # fmt: skip
    assert licence == "MIT"
