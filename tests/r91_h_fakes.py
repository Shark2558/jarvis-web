# tests/r91_h_fakes.py -- R9.1 builder H (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.4, 4.6): a
# stand-in for builder F's laptop `measure` that gives the REAL engine's numbers by name
# (`jarvis.coach.home.measure.MODE_NUMBERS`: `mean` l a b spread, `level` level sure, `bands`
# shares, `fill` de spread score, `motion` change, `blobs` appeared vanished count, `edges` strength
# hist), so the boil-over, batter and cooking-step rules can be tested and evaluated before F's
# body lands. Honest NumPy arithmetic on the frame's pixels inside each asked box: the Lab of
# console-vision-r9.js (sRGB, D65), its `level` line (a least-squares change point, sure from the
# contrast, the tilt and the edge's sharpness) and its 13 colour bands; the signature rule kept
# (one grey copy of at most 32 x 32 numbers per session and region, until the next look and at
# most 10 s, never returned). The join runs the evals against F's real engine.
from __future__ import annotations

import ast
import importlib.util
import math
import sys
import types
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from typing import Any

import numpy as np
import r91_fakes as K

from jarvis.coach.home import MeasureAsk
from jarvis.coach.home import runtime as R
from jarvis.coach.home.engines import READY, Frame
from jarvis.coach.home.report import measured
from jarvis.coach.home.runtime import HomeRuntime
from jarvis.coach.home.setups import Setups

SIDE = 32  # SIGNATURE_SIDE
KEEP_S = 10.0  # SIGNATURE_KEEP_S
BANDS = ("green", "light_green", "yellow_green", "yellow", "orange", "red", "pink", "purple",
         "brown", "dark", "white", "cream", "other")  # fmt: skip
WHITE = BANDS.index("white")
_C = np.arange(256, dtype=np.float64) / 255.0
LIN = np.where(_C <= 0.04045, _C / 12.92, ((_C + 0.055) / 1.055) ** 2.4)


def _f(t: Any) -> Any:
    return np.where(t > 216 / 24389, np.cbrt(t), (t * 24389 / 27 + 16) / 116)


def lab_of(rgb: Any) -> tuple[Any, Any, Any]:
    """Each pixel's CIE Lab (D65), as console-vision-r9.js `labOfLin`."""
    r, g, b = (LIN[rgb[..., i]] for i in range(3))
    x = _f((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047)
    y = _f(0.2126 * r + 0.7152 * g + 0.0722 * b)
    z = _f((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883)
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


def grey(rgb: Any) -> Any:
    return rgb[..., :3].astype(np.float64) @ np.array([0.299, 0.587, 0.114])


def crop(image: Any, box: Sequence[float]) -> Any:
    h, w = image.shape[:2]
    x, y, bw, bh = box
    x0, y0 = min(w - 1, max(0, math.floor(x * w))), min(h - 1, max(0, math.floor(y * h)))
    x1 = min(w, max(x0 + 1, math.ceil((x + bw) * w)))
    y1 = min(h, max(y0 + 1, math.ceil((y + bh) * h)))
    return image[y0:y1, x0:x1]


def small(g: Any, side: int = SIDE) -> Any:
    """Block means: at most side x side numbers."""
    h, w = g.shape
    ys = np.linspace(0, h, min(side, h) + 1).astype(int)
    xs = np.linspace(0, w, min(side, w) + 1).astype(int)
    rows = np.add.reduceat(g, ys[:-1], axis=0) / np.diff(ys)[:, None]
    return np.add.reduceat(rows, xs[:-1], axis=1) / np.diff(xs)[None, :]


# ---- level: console-vision-r9.js `level`, in NumPy -----------------------------------------------
STRIP, COLUMNS, COLUMN_W, WINDOW, ROWS_MIN = 0.6, 9, 3, 0.15, 12
CONTRAST_LO, CONTRAST_HI, TILT_FULL, TILT_ZERO, EDGE_SHARP, EDGE_SOFT = 4, 14, 10, 20, 2, 6


def _split(p: Any, lo: int, hi: int) -> tuple[int, float]:
    if hi - lo < 4:
        return -1, 0.0
    seg = p[lo:hi]
    n = hi - lo
    csum = np.cumsum(seg, axis=0)
    tot = csum[-1]
    best, contrast = -1, 0.0
    k = np.arange(1, n - 1)
    n1, n2 = k.astype(np.float64), (n - k).astype(np.float64)
    ok = (n1 >= 2) & (n2 >= 2)
    m1 = csum[k - 1] / n1[:, None]
    m2 = (tot - csum[k - 1]) / n2[:, None]
    dd = ((m1 - m2) ** 2).sum(axis=1)
    gain = np.where(ok, n1 * n2 / (n1 + n2) * dd, 0.0)
    if gain.size and gain.max() > 0:
        i = int(np.argmax(gain))
        best, contrast = lo + int(k[i]), float(math.sqrt(dd[i]))
    return best, contrast


def _edge_rows(p: Any, k: int, win: int) -> int:
    lo, hi, half = max(0, k - win), min(len(p), k + win), max(1, win >> 1)
    up = p[lo : max(lo + 1, k - half)].mean(axis=0)
    down = p[min(hi - 1, k + half) : hi].mean(axis=0)
    d = down - up
    dd = float((d * d).sum())
    if not dd:
        return win
    t = ((p[lo:hi] - up) @ d) / dd
    return int(((t > 0.2) & (t < 0.8)).sum())


def level_of(lab: tuple[Any, Any, Any], container: tuple[float, float] | None) -> dict[str, float]:
    big_l, big_a, big_b = lab
    rows, cols = big_l.shape
    if rows < ROWS_MIN:
        return {"level": 0.0, "sure": 0.0}
    stack = np.stack([big_l, big_a, big_b], axis=-1)
    s0 = math.floor(cols * (1 - STRIP) / 2)
    s1 = min(cols, max(s0 + COLUMN_W * COLUMNS, math.ceil(cols * (1 + STRIP) / 2)))
    lo, hi = 0, rows
    if container is not None and 0 <= container[0] < container[1] <= 1:
        lo = math.floor((1 - min(1.0, container[1] + 0.08)) * rows)
        hi = math.ceil((1 - max(0.0, container[0] + 0.01)) * rows)
    k, contrast = _split(stack[:, s0:s1].mean(axis=1), lo, hi)
    if k < 0:
        return {"level": 0.0, "sure": 0.0}
    win = max(4, round(WINDOW * rows))
    step = (s1 - s0) / COLUMNS
    found = []
    for c in range(COLUMNS):
        x0 = math.floor(s0 + c * step + (step - COLUMN_W) / 2)
        p = stack[:, x0 : x0 + COLUMN_W].mean(axis=1)
        ck, cc = _split(p, max(lo, k - win), min(hi, k + win))
        if ck >= 0 and cc >= CONTRAST_LO:
            found.append((x0 + COLUMN_W / 2, ck, _edge_rows(p, ck, win)))
    tilt = 90.0
    if len(found) >= 3:
        xs = np.array([f[0] for f in found])
        ks = np.array([f[1] for f in found], np.float64)
        sxx = float(((xs - xs.mean()) ** 2).sum())
        tilt = abs(math.degrees(math.atan(((xs - xs.mean()) * (ks - ks.mean())).sum() / sxx)))
    edge = float(np.sort([f[2] for f in found])[len(found) >> 1]) if found else EDGE_SOFT
    sure = min(
        min(1.0, max(0.0, (contrast - CONTRAST_LO) / (CONTRAST_HI - CONTRAST_LO))),
        min(1.0, max(0.0, (TILT_ZERO - tilt) / (TILT_ZERO - TILT_FULL))),
        min(1.0, max(0.0, (EDGE_SOFT - edge) / (EDGE_SOFT - EDGE_SHARP))),
    )
    return {"level": round(min(1.0, max(0.0, (rows - k) / rows)), 3), "sure": round(sure, 3)}


# ---- bands: console-vision-r9.js `bandOf`, vectorised --------------------------------------------
def bands_of(lab: tuple[Any, Any, Any]) -> list[float]:
    big_l, a, b = (np.asarray(v).ravel() for v in lab)
    c = np.hypot(a, b)
    h = np.degrees(np.arctan2(b, a)) % 360
    out = np.full(big_l.shape, BANDS.index("other"))
    rest = big_l >= 22
    out[~rest] = BANDS.index("dark")
    g = rest & (c < 10)
    out[g & (big_l >= 85)] = WHITE
    rest &= ~g
    picks = (
        ("cream", (big_l >= 80) & (c < 35) & (h >= 60) & (h < 115)),
        ("brown", (big_l < 48) & (h >= 45) & (h < 100)),
        ("pink", ((h >= 330) | (h < 45)) & (big_l >= 58) & (c < 60)),
        ("red", (h >= 330) | (h < 45)),
        ("orange", h < 72),
        ("yellow", h < 100),
        ("yellow_green", h < 118),
        ("light_green", (h < 200) & (big_l >= 65)),
        ("green", h < 200),
        ("purple", h >= 290),
    )
    for name, cond in picks:
        hit = rest & cond
        out[hit] = BANDS.index(name)
        rest &= ~hit
    counts = np.bincount(out, minlength=len(BANDS))
    return [math.floor(n / max(1, out.size) * 1000) / 1000 for n in counts]


# ---- the laptop's own four -----------------------------------------------------------------------
def _spots(sig: Any, thresh: float) -> Any:
    """Cells darker than their 3 x 3 surround by more than `thresh` (a small spot)."""
    pad = np.pad(sig, 1, mode="edge")
    around = sum(pad[1 + dy:1 + dy + sig.shape[0], 1 + dx:1 + dx + sig.shape[1]]
                 for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx) / 8.0  # fmt: skip
    return (around - sig) > thresh


def _near(a: Any, b: Any) -> Any:
    """a's cells with a cell of b in their 3 x 3 neighbourhood."""
    pad = np.pad(b, 1)
    hit = np.zeros_like(a)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            hit |= pad[1 + dy : 1 + dy + a.shape[0], 1 + dx : 1 + dx + a.shape[1]]
    return a & hit


def edges_of(g: Any) -> dict[str, Any]:
    gx = np.zeros_like(g)
    gy = np.zeros_like(g)
    gx[:, 1:-1] = (g[:, 2:] - g[:, :-2]) / 2
    gy[1:-1, :] = (g[2:, :] - g[:-2, :]) / 2
    mag = np.hypot(gx, gy)
    ang = (np.degrees(np.arctan2(gy, gx)) % 180) // (180 / 8)
    w = np.bincount(ang.astype(int).ravel().clip(0, 7), weights=mag.ravel(), minlength=8)
    total = float(w.sum())
    hist = [round(float(v) / total, 4) if total else 0.0 for v in w]
    return {"strength": round(float(mag.mean()), 3), "hist": hist}


class HMeasure:
    """A `MeasureEngine` giving `MODE_NUMBERS` by name, from the frame inside each asked box."""

    SPOT = 15.0  # grey levels darker than the surround: a spot (blobs), well over sensor noise

    def __init__(self, status: str = READY, *, jitter: float = 0.0, seed: int = 0) -> None:
        self.word = status
        self.asked: list[tuple[str, tuple[MeasureAsk, ...]]] = []
        self.signatures: dict[tuple[str, str], tuple[float, Any]] = {}
        self.forgot: list[str] = []
        self.closed = 0
        self.jitter = jitter  # a control: a level that wobbles from look to look
        self._rng = np.random.default_rng(seed)

    def status(self) -> str:
        return self.word

    def measure(
        self, frame: Any, asks: Sequence[MeasureAsk], key: str
    ) -> dict[str, dict[str, Any]]:
        self.asked.append((key, tuple(asks)))
        now = float(getattr(frame, "at", 0.0))
        image = frame.image if hasattr(frame, "image") else frame
        out: dict[str, dict[str, Any]] = {}
        for ask in asks:
            out[ask.region] = self._one(image, ask, key, now)
        return out

    def _one(self, image: Any, ask: MeasureAsk, key: str, now: float) -> dict[str, Any]:
        rgb = crop(image, ask.box)
        if ask.mode in ("mean", "fill", "level", "bands"):
            lab = lab_of(rgb)
            if ask.mode == "level":
                got = level_of(lab, tuple(ask.ref[:2]) if len(ask.ref) >= 2 else None)  # type: ignore[arg-type]
                if self.jitter:
                    got["level"] = round(got["level"] + float(self._rng.normal(0, self.jitter)), 3)
                return got
            if ask.mode == "bands":
                return {"shares": bands_of(lab)}
            spread = float(grey(rgb).std())
            m = [float(v.mean()) for v in lab]
            if ask.mode == "mean":
                return {"l": round(m[0], 2), "a": round(m[1], 2), "b": round(m[2], 2),
                        "spread": round(spread, 2)}  # fmt: skip
            ref = list(ask.ref) + [0.0] * (4 - len(ask.ref))
            de = math.dist(m, ref[:3])
            ds = abs(spread - ref[3])
            return {"de": round(de, 2), "spread": round(ds, 2), "score": round(de + 0.5 * ds, 2)}
        g = grey(rgb)
        if ask.mode == "edges":
            return edges_of(g)
        sig = small(g)
        last_at, last = self.signatures.get((key, ask.region), (-math.inf, None))
        fresh = last is not None and last.shape == sig.shape and now - last_at <= KEEP_S
        self.signatures[(key, ask.region)] = (now, sig)
        if ask.mode == "motion":
            return {"change": round(float(np.abs(sig - last).mean()), 3) if fresh else 0.0}
        if ask.mode == "blobs":
            spots = _spots(sig, self.SPOT)
            if not fresh:
                return {"appeared": 0, "vanished": 0, "count": int(spots.sum())}
            before = _spots(last, self.SPOT)
            appeared = int((spots & ~_near(spots, before)).sum())
            vanished = int((before & ~_near(before, spots)).sum())
            return {"appeared": appeared, "vanished": vanished, "count": int(spots.sum())}
        return {"area": 0.0}

    def forget(self, key: str) -> None:
        self.forgot.append(key)
        self.signatures = {k: v for k, v in self.signatures.items() if k[0] != key}

    def close(self) -> None:
        self.closed += 1
        self.signatures.clear()


# ---- the real runtime over made-up footage, on a fake clock --------------------------------------
@contextmanager
def steady_looks() -> Iterator[None]:
    """A look's own time reads 0 ms, so the live gap is the rate's alone (a loaded test machine
    would otherwise slow the fake clock's looks and change what a run sees)."""
    real = R.time
    R.time = types.SimpleNamespace(perf_counter=lambda: 0.0)  # type: ignore[assignment]
    try:
        yield
    finally:
        R.time = real  # type: ignore[assignment]


def world(frame: Callable[[int], Any], setups: Setups, *, measure: Any = None,
          registry: Mapping[str, Callable[[], Any]] | None = None) -> Any:  # fmt: skip
    """A kitchen camera's runtime (no pose, no faces) with the REAL rules over `frame`."""
    clock = K.FakeClock()
    src = K.SceneSource(frame, clock)
    sink = K.Sink()
    m = HMeasure() if measure is None else measure
    rt = HomeRuntime(K.CAM, src, None, sink, measure=m, setup_of=setups.for_part,
                     registry=registry, wall=clock.wall, mono=clock.mono, idle_s=0.001,
                     retry_s=0.001)  # fmt: skip
    return types.SimpleNamespace(rt=rt, src=src, sink=sink, clock=clock, measure=m)


async def run_for(w: Any, seconds: float, *, limit: int = 100_000) -> None:
    """Steps until the fake clock passes `seconds` (or nothing more is looked at). While the
    stream is closed between interval checks the fake clock moves on to the next check."""
    with steady_looks():
        for _ in range(limit):
            if w.clock.t >= seconds:
                return
            before = w.clock.t
            await w.rt.step()
            if w.clock.t != before:
                continue
            wait = w.rt._wait_s(w.clock.mono())  # noqa: SLF001 - the runtime's own schedule
            if not w.rt.wanted() or wait is None:
                return
            w.clock.t = min(float(seconds), w.clock.t + max(wait, 0.01))


def ref_of(image: Any, box: Sequence[float]) -> dict[str, Any]:
    """A region's reference numbers as F's set-up page would measure them on his still."""
    m = HMeasure()._one(image, MeasureAsk("ref", "mean", tuple(box)), "ref", 0.0)  # noqa: SLF001
    out: dict[str, Any] = {"lab": (m["l"], m["a"], m["b"]), "spread": min(128.0, m["spread"])}
    out.update(edges_of(grey(crop(image, box))))
    out["strength"] = min(1000.0, out["strength"])
    out["hist"] = tuple(out["hist"])
    return out


def _box(b: Sequence[float]) -> dict[str, float]:
    return {"x": b[0], "y": b[1], "w": b[2], "h": b[3]}


def pot_setup(regions: Mapping[str, Sequence[float]], *, slot: int = 1,
              lid: Any = None) -> Setups:  # fmt: skip
    """His pot marked on the laptop: the rim box, the pot's box and (optional) the lid-on look."""
    pot: dict[str, Any] = {"slot": slot, "rim": {"box": _box(regions["rim"])},
                           "pot": _box(regions["pot"])}  # fmt: skip
    if lid is not None:
        pot["lid"] = ref_of(lid, regions["rim"])
    return Setups.model_validate({"pots": [pot]})


def check_times(seconds: float, *, every_s: float = 300.0, gap_s: float = 1.0,
                looks: int = 3, first: float = 0.1) -> list[list[float]]:  # fmt: skip
    """The runtime's interval checks: `looks` looks `gap_s` apart, every `every_s` seconds."""
    out, t = [], first
    while t + gap_s * (looks - 1) <= seconds:
        out.append([t + gap_s * k for k in range(looks)])
        t += every_s
    return out


def drive(rule: Any, frame: Callable[[int], Any], setup: Mapping[str, Any] | None,
          checks: Sequence[Sequence[float]], *, measure: Any = None, key: str = "batter",
          seen: Callable[[float, Any], None] | None = None) -> Any:  # fmt: skip
    """A rule's looks as the runtime makes them (its asks measured on frame `t * FPS`, the
    answer cleaned by the runtime's `measured`, the engine closed between checks), without the
    runtime's pacing: for the evals, which read the rule's state after every look (`seen`)."""
    m = measure if measure is not None else HMeasure()
    state = None
    for check in checks:
        for t in check:
            asks = tuple(a for a in rule.measure_asks(state, setup) if a.ok())
            image = frame(int(round(t * K.FPS)))
            got = m.measure(Frame(image, K.WALL0 + t, int(t * 1000), image.shape[1],
                                  image.shape[0]), asks, key)  # fmt: skip
            result = {"task": "measure", "at": int(K.WALL0 + t), "who": "me",
                      "data": {"regions": measured(got, asks)}, "setup": setup}  # fmt: skip
            state = rule.on_result(result, state)
            if seen is not None:
                seen(t, state)
        m.close()  # the stream (and every signature) closed between checks
    return state


def jar_setup(jar: Any, *, slot: int = 1) -> Setups:
    """His batter jar marked on the laptop: its box and his three marks (image y)."""
    mark = {"slot": slot, "box": _box(jar.regions["jar"]), "bottom": round(jar.bottom, 4),
            "level": round(jar.start, 4), "top": round(jar.top, 4)}  # fmt: skip
    return Setups.model_validate({"jars": [mark]})


# ---- no kitchen module calls a home device (JARVIS never controls the stove) ------------------
HOME_DEVICE_MODULES = ("jarvis.home.devices", "jarvis.home.tools", "jarvis.home.client",
                       "jarvis.home.link", "jarvis.homebridge", "jarvis.tools")  # fmt: skip
DEVICE_CALLS = frozenset({"call_service", "turn_on", "turn_off", "toggle", "set_state",
                          "HomeCaller", "DeviceService", "HomeTools", "call"})  # fmt: skip


def kitchen_modules(src: Any) -> tuple[Any, ...]:
    """Every kitchen module (the six rules, their words, measure, set-ups; the cloud package)."""
    home = ("tiffin.py", "latch.py", "prep.py", "boil_over.py", "batter.py", "cook_steps.py",
            "kitchen_words.py", "measure.py", "setups.py")  # fmt: skip
    return (*(src / "coach" / "home" / f for f in home),
            *sorted((src / "coach" / "kitchen").glob("*.py")))  # fmt: skip


def device_calls(source: str) -> list[str]:
    """What in a module could reach a home device: an import of the device path, or a call of a
    device service by name. Empty: it never controls the stove or anything else at home."""
    found: list[str] = []
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom | ast.Import):
            names = [node.module or ""] if isinstance(node, ast.ImportFrom) else []
            names += [a.name for a in node.names]
            if isinstance(node, ast.ImportFrom) and node.module == "jarvis.home.ports":
                names = [a.name for a in node.names if a.name in DEVICE_CALLS]
            found += [n for n in names if n.startswith(HOME_DEVICE_MODULES) or n in DEVICE_CALLS]
        elif isinstance(node, ast.Attribute) and node.attr in DEVICE_CALLS:
            found.append(node.attr)
        elif isinstance(node, ast.Name) and node.id in DEVICE_CALLS:
            found.append(node.id)
    return found


def load(name: str) -> Any:
    """A fixture module of tests/fixtures/r9_1 by its file name, loaded by path."""
    key = f"r91_{name}"
    if key in sys.modules:
        return sys.modules[key]
    spec = importlib.util.spec_from_file_location(key, K.FIXTURES / f"{name}.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    sys.modules[key] = mod
    spec.loader.exec_module(mod)
    return mod


__all__ = [
    *("BANDS", "DEVICE_CALLS", "HOME_DEVICE_MODULES", "WHITE", "HMeasure", "bands_of", "crop"),
    *("device_calls", "edges_of", "grey", "jar_setup", "kitchen_modules", "lab_of", "level_of"),
    *("load", "pot_setup", "ref_of", "run_for", "small", "steady_looks", "world"),
]
