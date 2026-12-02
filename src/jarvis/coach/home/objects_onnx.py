# src/jarvis/coach/home/objects_onnx.py
"""R9.1 (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.4, D2; ADR-72, amending ADR-57; builder F):
the `objects` task on the home laptop. R13's SSD-MobileNet v1 int8 (`r13-1`: the ONNX Model Zoo's
file, MIT, its weights from the TensorFlow Object Detection API under Apache-2.0), the SAME pinned
file as the browser's, run through onnxruntime (MIT, hash-locked in the bridge image). It is an
`ObjectEngine` (`jarvis.coach.home.engines`) for the kitchen camera's runtime and, since R9.1, the
home camera's (the browser's D9 fallback, while MediaPipe's own detector stays unpinned).

- **Pinned or nothing.** The file in the models folder is loaded only when its size and SHA-256
  are `SSD_MODEL`'s (`deploy/home/models/MODELS.txt` lists the same; the kit's update fetches it
  and checks the hash); anything else is "not installed" and the runtime is never even imported.
  Without onnxruntime it says so (`NO_RUNTIME`): every kitchen coach works without `objects`.
- **As the browser does:** the picture is made 300 x 300 (uint8, RGB), the model's COCO class ids
  are mapped to the 80 labels of `jarvis.vision.results.OBJECT_LABELS` exactly as
  `console-vision-r8.js cocoObjects` (a test runs both on the same numbers): score at least 0.5,
  boxes as x, y, w, h in 0..1 of the frame, best first, at most 50; then only `labels` (the
  kitchen's: spoon, fork, bottle, the fruit and vegetables; the home camera's: phone, cup, ...).
- **A look at most every `every_s`** (the home camera: its seated coach may look 15 times a second,
  so the object model looks twice a second and the last answer stands between).
- One frame at a time, on the runtime's worker thread; one CPU thread for the model.

Kit-safe: the standard library here; NumPy, OpenCV and onnxruntime are loaded by name, only in the
bridge image.
"""

from __future__ import annotations

import importlib
import logging
import math
import threading
import time
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from jarvis.coach.home.engines import NO_OBJECTS, PERMISSIVE, READY, Frame, pinned
from jarvis.homebridge.face_engine import ModelPin

log = logging.getLogger(__name__)

ONNX_PACKAGE = "onnxruntime"  # the import name and the bridge image's package (hash-locked)
ONNX_VERSION = "1.30.0"  # the same release as the browser's onnxruntime-web (vendor/ort)
NO_RUNTIME = "the object model's runtime is not installed on this laptop: update the home kit"
SIDE = 300
OBJECT_MIN = 0.5
OBJECTS_MAX = 50
R4 = 10_000  # the browser rounds to 4 decimals
SSD_MODEL = ModelPin(
    "ssd_mobilenet_v1_12-int8.onnx",
    "2b79e6a7fb1ec6a33f332b9b10d82d9de4b7b49dcd26b5946921bb356895c954",
    9_540_809,
    "MIT",
    "https://media.githubusercontent.com/media/onnx/models/c5cae0f1942c8d7727372c7b1f6b485aa39e4421"
    "/validated/vision/object_detection_segmentation/ssd-mobilenetv1/model/"
    "ssd_mobilenet_v1_12-int8.onnx",
)
_UNUSED = frozenset({12, 26, 29, 30, 45, 66, 68, 69, 71, 83})
COCO_IDS: tuple[int, ...] = tuple(i for i in range(1, 91) if i not in _UNUSED)
COCO_LABELS: tuple[str, ...] = tuple(
    "person bicycle car motorcycle airplane bus train truck boat traffic_light fire_hydrant "
    "stop_sign parking_meter bench bird cat dog horse sheep cow elephant bear zebra giraffe "
    "backpack umbrella handbag tie suitcase frisbee skis snowboard sports_ball kite baseball_bat "
    "baseball_glove skateboard surfboard tennis_racket bottle wine_glass cup fork knife spoon "
    "bowl banana apple sandwich orange broccoli carrot hot_dog pizza donut cake chair couch "
    "potted_plant bed dining_table toilet tv laptop mouse remote keyboard cell_phone microwave "
    "oven toaster sink refrigerator book clock vase scissors teddy_bear hair_drier "
    "toothbrush".split()
)
_AT = {cid: i for i, cid in enumerate(COCO_IDS)}


def _js_round(v: float, k: int) -> float:
    return math.floor(v * k + 0.5) / k


def _cl(v: float, lo: float, hi: float) -> float:
    return min(hi, max(lo, v)) if math.isfinite(v) else lo


def coco_objects(
    classes: Sequence[float],
    scores: Sequence[float],
    boxes: Sequence[float],
    count: float,
    min_score: float,
    most: int,
) -> list[dict[str, Any]]:
    """SSD's outputs (boxes as ymin xmin ymax xmax, 0..1) -> the objects task's list, best first,
    at most `most` (console-vision-r8.js `cocoObjects`, the same arithmetic)."""
    out: list[dict[str, Any]] = []
    for i in range(min(int(count), len(scores))):
        at = _AT.get(int(_js_round(float(classes[i]), 1)))
        score = float(scores[i])
        if at is None or not score >= min_score:
            continue
        y0, x0 = _cl(float(boxes[i * 4]), 0, 1), _cl(float(boxes[i * 4 + 1]), 0, 1)
        y1, x1 = _cl(float(boxes[i * 4 + 2]), 0, 1), _cl(float(boxes[i * 4 + 3]), 0, 1)
        w, h = max(0.0, x1 - x0), max(0.0, y1 - y0)
        box = {"x": _js_round(x0, R4), "y": _js_round(y0, R4),
               "w": _js_round(w, R4), "h": _js_round(h, R4)}  # fmt: skip
        out.append({"label": COCO_LABELS[at], "score": _js_round(_cl(score, 0, 1), R4), "box": box})
    out.sort(key=lambda o: -o["score"])  # a stable sort, as the browser's
    return out[:most]


def _square(image: Any, load: Callable[[str], Any]) -> Any:
    """The picture as SSD takes it: 300 x 300 RGB uint8, one batch."""
    np = load("numpy")
    try:
        cv = load("cv2")
        small = cv.resize(image, (SIDE, SIDE), interpolation=cv.INTER_AREA)
    except ImportError:  # nearest pixels: the tests' venv without OpenCV
        h, w = image.shape[:2]
        ys = (np.arange(SIDE) * h // SIDE).clip(0, h - 1)
        xs = (np.arange(SIDE) * w // SIDE).clip(0, w - 1)
        small = image[ys][:, xs]
    return np.ascontiguousarray(small[..., :3], dtype=np.uint8)[None, ...]


class OnnxObjects:
    """`objects` through onnxruntime on the laptop's CPU (an `ObjectEngine`)."""

    def __init__(
        self,
        models_dir: Path,
        labels: Sequence[str],
        *,
        load: Callable[[str], Any] = importlib.import_module,
        pin: ModelPin = SSD_MODEL,
        every_s: float = 0.0,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._dir = models_dir
        self._labels = frozenset(labels)
        self._load = load
        self._pin = pin
        self._every = every_s
        self._clock = clock
        self._session: Any = None
        self._input = "inputs"
        self._last: tuple[float, list[dict[str, Any]]] | None = None
        self._lock = threading.Lock()

    def status(self) -> str:
        with self._lock:
            if self._session is not None:
                return READY
            path = self._dir / self._pin.name
            if self._pin.licence not in PERMISSIVE or not pinned(path, self._pin):
                return NO_OBJECTS
            try:
                ort = self._load(ONNX_PACKAGE)
            except ImportError:
                return NO_RUNTIME
            try:
                opts = ort.SessionOptions()
                opts.intra_op_num_threads = 1
                opts.inter_op_num_threads = 1
                self._session = ort.InferenceSession(
                    str(path), sess_options=opts, providers=["CPUExecutionProvider"]
                )
                self._input = str(self._session.get_inputs()[0].name)
            except Exception as exc:  # noqa: BLE001 - the runtime's own text stays out of the log
                log.error(
                    "the object model could not be loaded", extra={"error": type(exc).__name__}
                )
                self._session = None
                return NO_OBJECTS
            return READY

    def objects(self, frame: Frame) -> list[dict[str, Any]]:
        if self._session is None and self.status() != READY:
            return []
        now = self._clock()
        if self._every > 0 and self._last is not None and now - self._last[0] < self._every:
            return [dict(o, box=dict(o["box"])) for o in self._last[1]]
        with self._lock:
            session = self._session
            if session is None:
                return []
            batch = _square(frame.image, self._load)
            boxes, classes, scores, count = session.run(None, {self._input: batch})[:4]
        found = coco_objects(
            classes.ravel().tolist(),
            scores.ravel().tolist(),
            boxes.ravel().tolist(),
            float(count.ravel()[0]),
            OBJECT_MIN,
            OBJECTS_MAX,
        )
        kept = [o for o in found if o["label"] in self._labels]
        self._last = (now, kept)
        return kept

    def close(self) -> None:
        with self._lock:
            self._session = None
            self._last = None


__all__ = [
    "COCO_IDS",
    "COCO_LABELS",
    "NO_RUNTIME",
    "OBJECTS_MAX",
    "OBJECT_MIN",
    "ONNX_PACKAGE",
    "ONNX_VERSION",
    "PERMISSIVE",
    "SSD_MODEL",
    "ModelPin",
    "OnnxObjects",
    "coco_objects",
    "pinned",
]
