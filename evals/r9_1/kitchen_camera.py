# evals/r9_1/kitchen_camera.py
"""R9.1 eval, builder F (`kitchen_camera`): the kitchen camera on the home laptop, the parts every
kitchen coach stands on (docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 4.3 to 4.5, 6 and 8;
D1 to D5), on made-up footage only (tests/fixtures/r9_1/scenes.py through tests/r91_fakes.py) and
the REAL code: the laptop's `measure` (jarvis.coach.home.measure), the runtime, the home vision
plugin's second runtime and no-cloud gate (jarvis.homebridge.homevision) and the laptop's own set-up
page (jarvis.homebridge.kitchen_page). No public dataset is used, so none needs a licence here.

    python evals/r9_1/kitchen_camera.py      runs the cases and the controls; exit 1 on a failure

Cases (each {"id": "kitchen_camera:<case>", "passed", "failures", "metrics"}):
  parity         the browser's four modes (mean, level, area, bands) give console-vision-r9.js's
                 numbers on the same frames, in Node (100 %)
  numbers_only   every mode on every scene family and change (light, tint, noise, blur, flicker,
                 shake, the grey night picture) gives exactly its numbers: no array, no signature
  reports_clean  a rule that tries to send a region's box, a box key or a region's number has its
                 report refused; an honest one goes up (no pixel, no box, no signature ever leaves)
  still_kept     the set-up still is one JPEG to the laptop's page, held in memory: after a whole
                 set-up the data folder holds his marks as numbers only, and no log line holds it
  cameras_off    "Jarvis, cameras off" stops the home camera's runtime AND the kitchen camera's
                 within one frame (not one more frame read from either)
  no_cloud_gate  the kitchen camera is never read before "Check a camera" passed both stages for
                 its address (D4), and is read once it has
  his_not_guest  a kitchen check's tally (no pose, no faces) is his ("me"), never a guest's
  region_only    a thing `objects` finds outside his marked regions is dropped in the same step
  cpu            a boil-over look (the rim's level, bands and motion, the pot's motion) takes at
                 most 25 ms of this machine's CPU (plan 4.10: < 10 ms on the i7-10750H)

Negative controls (each must make its case fail, or the suite proves nothing):
  signature_leaks   the measure engine adds its grey copy to the numbers         -> numbers_only
  checks_off        the runtime's report checks pass everything (no needles)     -> reports_clean
  still_written     the page writes the still to the data folder                 -> still_kept
  ignores_off       the runtime ignores "cameras off"                            -> cameras_off
  gate_open         the no-cloud gate is always open                             -> no_cloud_gate
  guest_tally       a no-pose Result is fed as nobody's ("")                     -> his_not_guest
  everywhere        every object counts as inside the regions                    -> region_only
"""

from __future__ import annotations

import asyncio
import json
import logging
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
for extra in (ROOT / "src", ROOT / "tests"):
    if str(extra) not in sys.path:
        sys.path.insert(0, str(extra))

import numpy as np  # noqa: E402
import r8_j_fakes as F  # noqa: E402
import r91_fakes as K  # noqa: E402

from jarvis.coach.home import MeasureAsk  # noqa: E402
from jarvis.coach.home import measure as M  # noqa: E402
from jarvis.coach.home import runtime as R  # noqa: E402
from jarvis.coach.home.engines import Frame  # noqa: E402
from jarvis.coach.home.setups import SetupStore  # noqa: E402
from jarvis.home.ports import BridgeState, CoachState  # noqa: E402
from jarvis.homebridge import camcheck as C  # noqa: E402
from jarvis.homebridge import homevision as HV  # noqa: E402
from jarvis.homebridge import kitchen_page as KP  # noqa: E402
from jarvis.homebridge.plugins import BridgeContext  # noqa: E402

Case = dict[str, Any]
SC = K.scenes()
VISION_R9 = ROOT / "src" / "jarvis" / "api" / "static" / "console-vision-r9.js"
IP = "192.168.1.61"
URL = f"rtsp://cook:Kitch3nPass@{IP}:554/stream2"
CPU_MS = 25.0
_STATE: dict[str, Any] = {}


def _case(name: str, failures: list[str], **metrics: Any) -> Case:
    return {"id": f"kitchen_camera:{name}", "passed": not failures, "failures": failures[:5],
            "metrics": metrics}  # fmt: skip


def _frame(image: Any, at: float = 1_000.0) -> Frame:
    h, w = image.shape[:2]
    return Frame(image, at, int(at * 1000), w, h)


def _scenes() -> list[tuple[str, Any]]:
    out: list[tuple[str, Any]] = []
    for i, look in enumerate(SC.VARIATIONS):
        box = SC.tiffin(1 + i, filled={1: "rice"}, beside={1: "spoon"}, look=look)
        out += [(f"tiffin{i}", box), (f"pot{i}", SC.pot(4 + i, kind="foam", look=look)),
                (f"jar{i}", SC.jar(3 + i, look=look)),
                (f"clips{i}", SC.clips(2 + i, look=look))]  # fmt: skip
    return out


# ---- parity --------------------------------------------------------------------------------------
_NODE = r"""
import fs from 'node:fs';
const [modUrl, specPath] = JSON.parse(process.argv[1]);
const mod = await import(modUrl);
const spec = JSON.parse(fs.readFileSync(specPath, 'utf8'));
const out = [];
for (const c of spec) {
  const rgb = fs.readFileSync(c.file), n = c.width * c.height, data = new Uint8ClampedArray(n * 4);
  for (let i = 0; i < n; i += 1) {
    const j = i * 4, k = i * 3;
    data[j] = rgb[k]; data[j + 1] = rgb[k + 1]; data[j + 2] = rgb[k + 2]; data[j + 3] = 255;
  }
  out.push(mod.measureOf({ width: c.width, height: c.height, data }, { mode: c.mode }, c.box));
}
process.stdout.write(JSON.stringify(out));
"""


def parity() -> Case:
    node = shutil.which("node")
    if node is None:
        return _case("parity", ["node is not installed"])
    boxes = [(0.0, 0.0, 1.0, 1.0), (0.34, 0.2, 0.32, 0.12), (0.42, 0.18, 0.16, 0.66)]
    cases = [(name, s.frame(7), mode, box) for name, s in _scenes()[::3]
             for mode in ("mean", "bands", "area", "level") for box in boxes]  # fmt: skip
    with tempfile.TemporaryDirectory() as tmp:
        spec = []
        for i, (_, img, mode, box) in enumerate(cases):
            path = Path(tmp) / f"{i}.rgb"
            np.ascontiguousarray(img, np.uint8).tofile(path)
            h, w = img.shape[:2]
            spec.append({"file": str(path), "width": w, "height": h, "mode": mode,
                         "box": dict(zip("xywh", box, strict=True))})  # fmt: skip
        (Path(tmp) / "spec.json").write_text(json.dumps(spec))
        done = subprocess.run([node, "--input-type=module", "-e", _NODE,
                               json.dumps([VISION_R9.as_uri(), str(Path(tmp) / "spec.json")])],
                              capture_output=True, text=True, timeout=300, check=True)  # fmt: skip
    js = json.loads(done.stdout)
    failures = []
    for (name, img, mode, box), want in zip(cases, js, strict=True):
        got = M.measure_of(img, mode, box)
        if mode == "mean":
            same = (got["l"], got["a"], got["b"]) == (
                want["lab"]["l"],
                want["lab"]["a"],
                want["lab"]["b"],
            )
        elif mode == "bands":
            mine = {k: v for k, v in zip(M.BANDS, got["shares"], strict=True) if v > 0}
            same = mine == {s["band"]: s["share"] for s in want["shares"]}
        elif mode == "area":
            same = got["area"] == want["area"]
        else:
            same = (got["level"], got["sure"]) == (want["level"], want["sure"])
        if not same:
            failures.append(f"{name} {mode} {box}")
    return _case(
        "parity", failures, compared=len(cases), equal=round(1 - len(failures) / len(cases), 4)
    )


# ---- numbers only --------------------------------------------------------------------------------
def numbers_only() -> Case:
    failures, looks = [], 0
    m = M.LaptopMeasure(clock=lambda: 0.0)
    for name, scene in _scenes():
        regions = [b for k, b in scene.regions.items() if len(b) == 4 and b[2] > 0 and b[3] > 0][:3]
        ref = (60.0, 0.0, 0.0, 3.0)
        asks = [MeasureAsk(f"r{i}{j}", mode, box, ref if mode in ("fill", "area") else ())
                for i, box in enumerate(regions)
                for j, mode in enumerate(M.MODE_NUMBERS)]  # fmt: skip
        for frame in (0, 30):
            got = m.measure(_frame(scene.frame(frame)), asks, name)
            looks += 1
            for ask in asks:
                numbers = got.get(ask.region)
                if numbers is None or tuple(numbers) != M.MODE_NUMBERS[ask.mode]:
                    failures.append(f"{name} {ask.mode}: {sorted(numbers or {})}")
                    continue
                for v in numbers.values():
                    values = v if isinstance(v, list) else [v]
                    if len(values) > 13 or not all(
                        isinstance(x, int | float) and np.isfinite(x) for x in values
                    ):
                        failures.append(f"{name} {ask.mode}: not a few numbers")
    return _case("numbers_only", failures, looks=looks, scenes=len(_scenes()))


# ---- reports -------------------------------------------------------------------------------------
async def _reports() -> tuple[list[Any], dict[str, Any]]:
    rules = [K.KitchenRule("boil-over"), K.KitchenRule("batter", leak="region"),
             K.KitchenRule("prep", leak="box"),
             K.KitchenRule("cook-steps", leak="copy")]  # fmt: skip
    w = K.kitchen(SC.pot(4, kind="stir").frame, *rules, measure=M.LaptopMeasure())
    w.rt.apply(K.coach(1, *(K.part(r.id) for r in rules)))
    await K.steps(w, 8)
    w.rt.apply(CoachState(rev=2, uses={K.CAM: ()}, allowed=(K.CAM,)))  # the sessions end: tallies
    await K.steps(w, 2)
    return w.sink.events, {"refused": w.rt.refused, "sent": w.rt.sent}


def reports_clean() -> Case:
    """A view with a box key ("region") or a region's number ("copy") is refused whole; a tally
    with a box key ("box") is dropped with its report; an honest coach's views and tally go up."""
    events, n = asyncio.run(_reports())
    failures = []
    wire = json.dumps([e.model_dump(mode="json") for e in events])
    box = {round(v, 6) for v in K.BOX}
    failures += [
        f"a leaky {e.use} view went up" for e in events if e.use in ("batter", "cook-steps")
    ]
    failures += [f"a leaky {e.use} tally went up" for e in events if e.use == "prep" and e.tally]
    if any(round(float(x), 6) in box for x in _floats(json.loads(wire))):
        failures.append("a region's number is on the wire")
    if '"box"' in wire or "pixels" in wire:
        failures.append("a box key is on the wire")
    honest = [e for e in events if e.use == "boil-over"]
    if not honest or not any(e.tally for e in honest):
        failures.append("the honest coach's views or tally never went up")
    return _case("reports_clean", failures, **n)


def _floats(obj: Any) -> list[float]:
    if isinstance(obj, float):
        return [obj]
    if isinstance(obj, dict):
        return [x for v in obj.values() for x in _floats(v)]
    if isinstance(obj, list):
        return [x for v in obj for x in _floats(v)]
    return []


# ---- the set-up still ----------------------------------------------------------------------------
class _Kitchen:
    camera = K.CAM

    def __init__(self, data: Path) -> None:
        self.store = SetupStore(data)

    def still_refused(self) -> str:
        return ""

    def still(self) -> Any:
        return SC.tiffin(1).frame(0)


class _Logs(logging.Handler):
    def __init__(self) -> None:
        super().__init__(logging.DEBUG)
        self.lines: list[str] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.lines.append(record.getMessage() + json.dumps(record.__dict__, default=str))


def still_kept() -> Case:
    from fastapi.testclient import TestClient

    from jarvis.homebridge.local_page import create_local_app

    failures: list[str] = []
    logs = _Logs()
    root = logging.getLogger()
    root.addHandler(logs)
    old = root.level
    root.setLevel(logging.DEBUG)
    try:
        with tempfile.TemporaryDirectory() as tmp:
            data = Path(tmp)
            _STATE["data"] = data
            peer = type("Plugin", (), {"kitchen": _Kitchen(data)})()
            app = create_local_app(object(), "made-up-code-123", kitchen=lambda: peer)  # type: ignore[arg-type]
            c = TestClient(app, base_url="http://localhost:8098")
            csrf = {
                "x-csrf": c.post("/kitchen/api/login", json={"code": "made-up-code-123"}).json()[
                    "csrf"
                ]
            }
            jpeg = c.post("/kitchen/api/still", headers=csrf)
            if jpeg.content[:3] != b"\xff\xd8\xff":
                failures.append("no still came to the page")
            r = SC.tiffin(1).regions
            body = {"step": "box", "outline": dict(zip("xywh", r["box"], strict=True)),
                    "compartments": [dict(zip("xywh", r[f"c{n}"], strict=True))
                                     for n in (1, 2, 3)]}  # fmt: skip
            if c.put("/kitchen/api/setups/box/1", headers=csrf, json=body).status_code != 200:
                failures.append("the marks were not saved")
            names = sorted(p.name for p in data.iterdir())
            if names != ["kitchen_setups.json"]:
                failures.append(f"the data folder holds {names}")
            for p in data.iterdir():
                if b"\xff\xd8\xff" in p.read_bytes() or p.stat().st_size > 8_000:
                    failures.append(f"{p.name} holds more than numbers")
    finally:
        root.removeHandler(logs)
        root.setLevel(old)
    if any("\\xff\\xd8" in line for line in logs.lines):
        failures.append("a log line holds the picture")
    return _case("still_kept", failures)


# ---- cameras off, the gate, his results ----------------------------------------------------------
def _gated(tmp: Path, *, passed: bool) -> Any:
    clock = F.FakeClock()
    src = K.SceneSource(SC.pot(4, kind="stir").frame, clock)
    book = C.PassBook(tmp)
    if passed:
        book.record(IP, 1.0)
    gate = HV.PassGate(book, URL)
    rule = K.KitchenRule("boil-over")
    store = SetupStore(tmp)
    rt = R.HomeRuntime(K.CAM, HV.GatedSource(src, gate), None, F.Sink(),
                       measure=HV.GatedMeasure(M.LaptopMeasure(), gate), setup_of=store.for_part,
                       registry={"boil-over": lambda: rule}, wall=clock.wall, mono=clock.mono,
                       idle_s=0.001, retry_s=0.001)  # fmt: skip
    part = HV.KitchenCamera(K.CAM, rt, store, gate, lambda: src, mono=clock.mono)
    return type("W", (), {"rt": rt, "src": src, "book": book, "part": part})()


async def _off(tmp: Path) -> tuple[tuple[int, int], tuple[int, int]]:
    w = _gated(tmp, passed=True)
    clock = F.FakeClock()
    home_src = F.FakeSource([[F.body(0.5)]], clock, fps=1.0, loop=True)
    home = R.HomeRuntime("desk_cam", home_src, F.FakePose(home_src), F.Sink(),
                         registry={"posture": lambda: F.Recorder("posture", ("pose",))},
                         wall=clock.wall, mono=clock.mono, idle_s=0.001)  # fmt: skip
    plugin = HV.HomeVisionPlugin(BridgeContext(env={}, data_dir=tmp, events=F.Sink()),  # type: ignore[arg-type]
                                 runtime=home, kitchen=w.part)  # fmt: skip
    on = CoachState(rev=1, uses={"desk_cam": ("posture",), K.CAM: ("boil-over",)},
                    kitchen=(K.part("boil-over"),), allowed=("desk_cam", K.CAM))  # fmt: skip
    await plugin.apply_state(BridgeState(coach=on))
    for _ in range(3):
        await home.step()
        await w.rt.step()
    before = (home_src.reads, w.src.reads)
    await plugin.apply_state(BridgeState(coach=CoachState(rev=2, all_off=True)))
    await home.step()
    await w.rt.step()
    return before, (home_src.reads, w.src.reads)


def cameras_off() -> Case:
    with tempfile.TemporaryDirectory() as tmp:
        before, after = asyncio.run(_off(Path(tmp)))
    failures = [] if before == after and min(before) >= 2 else [f"reads {before} -> {after}"]
    return _case("cameras_off", failures, frames_after_off=sum(after) - sum(before))


async def _gate(tmp: Path) -> tuple[int, int]:
    w = _gated(tmp, passed=False)
    w.part.apply(K.coach(1, K.part("boil-over")))
    for _ in range(4):
        await w.rt.step()
    shut = w.src.reads
    w.book.record(IP, 2.0)
    for _ in range(4):
        await w.rt.step()
    return shut, w.src.reads - shut


def no_cloud_gate() -> Case:
    with tempfile.TemporaryDirectory() as tmp:
        shut, opened = asyncio.run(_gate(Path(tmp)))
    failures = []
    if shut:
        failures.append(f"{shut} frames read before the no-cloud check passed")
    if opened < 3:
        failures.append("not read after the check passed")
    return _case("no_cloud_gate", failures, before_pass=shut, after_pass=opened)


async def _tally() -> list[Any]:
    rule = K.KitchenRule("tiffin", hooks={"once": True})
    w = K.kitchen(SC.tiffin(1).frame, rule, measure=M.LaptopMeasure())
    w.rt.apply(K.coach(1, K.part("tiffin", once=True)))
    await K.steps(w, 6)
    return [e for e in w.sink.events if e.tally is not None]


def his_not_guest() -> Case:
    tallies = asyncio.run(_tally())
    failures = [] if tallies else ["no tally"]
    failures += [f"a tally kept as {e.who!r}" for e in tallies if e.who != "me"]
    return _case("his_not_guest", failures, tallies=len(tallies))


async def _things() -> list[str]:
    spot = (0.18, 0.72, 0.12, 0.16)
    inside, outside = (
        {"x": 0.2, "y": 0.75, "w": 0.05, "h": 0.05},
        {"x": 0.7, "y": 0.1, "w": 0.05, "h": 0.1},
    )
    things = [{"label": "spoon", "score": 0.9, "box": inside},
              {"label": "bottle", "score": 0.9, "box": outside}]  # fmt: skip
    rule = K.KitchenRule(
        "prep", tasks=("objects", "measure"), asks=(MeasureAsk("s1", "mean", spot),)
    )
    w = K.kitchen(
        SC.tiffin(1).frame, rule, objects=K.FakeKitchenObjects(things), measure=M.LaptopMeasure()
    )
    w.rt.apply(K.coach(1, K.part("prep")))
    await K.steps(w, 3)
    return [
        o["label"] for r in rule.results if r["task"] == "objects" for o in r["data"]["objects"]
    ]


def region_only() -> Case:
    seen = asyncio.run(_things())
    failures = [] if seen and set(seen) == {"spoon"} else [f"objects fed: {sorted(set(seen))}"]
    return _case("region_only", failures, fed=len(seen))


def cpu() -> Case:
    pot = SC.pot(4, kind="foam")
    asks = [MeasureAsk("rim", "level", SC.RIM), MeasureAsk("band", "bands", SC.RIM),
            MeasureAsk("rimm", "motion", SC.RIM), MeasureAsk("pot", "motion", SC.POT)]  # fmt: skip
    m = M.LaptopMeasure()
    frames = [pot.frame(i * 5) for i in range(12)]
    took = []
    for img in frames:
        t0 = time.process_time()
        m.measure(_frame(img), asks, "boil-over")
        took.append((time.process_time() - t0) * 1000)
    ms = round(statistics.median(took[2:]), 2)
    return _case("cpu", [] if ms <= CPU_MS else [f"{ms} ms a look"], ms_per_look=ms, bar_ms=CPU_MS)


CASES: tuple[Callable[[], Case], ...] = (
    parity, numbers_only, reports_clean, still_kept, cameras_off, no_cloud_gate, his_not_guest,
    region_only, cpu,
)  # fmt: skip


def cases() -> list[Case]:
    return [case() for case in CASES]


# ---- the controls --------------------------------------------------------------------------------
@contextmanager
def _patch(obj: Any, name: str, value: Any) -> Iterator[None]:
    old = getattr(obj, name)
    setattr(obj, name, value)
    try:
        yield
    finally:
        setattr(obj, name, old)


def _leaky_one(self: Any, image: Any, ask: Any, key: str, now: float) -> dict[str, Any]:
    out = _ORIG_ONE(self, image, ask, key, now)
    if ask.mode in ("motion", "blobs"):
        kept = self._signatures.get((key, ask.region))  # noqa: SLF001
        if kept is not None:
            out = {**out, "grey": np.asarray(kept[2]).ravel()[:16].tolist()}
    return out


_ORIG_ONE = M.LaptopMeasure._one  # noqa: SLF001


@contextmanager
def _checks_off() -> Iterator[None]:
    def anything(raw: Any) -> tuple[dict[str, Any], ...]:
        return tuple(dict(w) for w in raw) if isinstance(raw, list) else ()

    with _patch(R, "needles", lambda *a, **k: frozenset()), _patch(R, "clean_view", anything):
        yield


def _written_hold(self: Any, image: Any) -> int:
    (_STATE["data"] / "still.raw").write_bytes(b"\xff\xd8\xff" + np.asarray(image).tobytes()[:2048])
    return _ORIG_HOLD(self, image)


_ORIG_HOLD = KP.StillHolder.hold
_ORIG_APPLY = R.HomeRuntime.apply
_ORIG_FEED = R._Use.feed  # noqa: SLF001


def _ignore_off(self: Any, coach: CoachState) -> None:
    """A runtime that takes "cameras off" as nothing new: it keeps what it was running."""
    before = self._coach  # noqa: SLF001
    kept = before.model_copy(update={"rev": coach.rev}) if coach.all_off and before else coach
    _ORIG_APPLY(self, kept)


def _as_guest(self: Any, key: int, result: dict[str, Any], who: str, now: float, **kw: Any) -> Any:
    return _ORIG_FEED(self, key, result, "" if who == "me" else who, now, **kw)


def _controls() -> list[tuple[str, Callable[[], Any], Callable[[], Case]]]:
    return [
        ("signature_leaks", lambda: _patch(M.LaptopMeasure, "_one", _leaky_one), numbers_only),
        ("checks_off", _checks_off, reports_clean),
        ("still_written", lambda: _patch(KP.StillHolder, "hold", _written_hold), still_kept),
        ("ignores_off", lambda: _patch(R.HomeRuntime, "apply", _ignore_off), cameras_off),
        ("gate_open", lambda: _patch(HV.PassGate, "open", lambda self: True), no_cloud_gate),
        ("guest_tally", lambda: _patch(R._Use, "feed", _as_guest), his_not_guest),  # noqa: SLF001
        ("everywhere", lambda: _patch(R, "inside", lambda thing, asks: True), region_only),
    ]


def control() -> dict[str, Any]:
    failed: list[str] = []
    held: list[str] = []
    for name, ctx, case in _controls():
        with ctx():
            result = case()
        (failed if not result["passed"] else held).append(f"{name} -> {result['id']}")
    return {"name": "seven controls: " + ", ".join(n for n, _, _ in _controls()),
            "suite_failed": not held, "failed_cases": failed, "held": held}  # fmt: skip


def main() -> int:
    results = cases()
    for r in results:
        print(("PASS " if r["passed"] else "FAIL ") + r["id"]
              + (f"  {r['metrics']}" if r["metrics"] else "")
              + ("" if r["passed"] else f"  {r['failures']}"))  # fmt: skip
    ctl = control()
    print(("PASS " if ctl["suite_failed"] else "FAIL ")
          + f"controls: failed {ctl['failed_cases']} held {ctl['held']}")  # fmt: skip
    return 0 if all(r["passed"] for r in results) and ctl["suite_failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
