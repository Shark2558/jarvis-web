# src/jarvis/coach/home/measure.py
"""R9.1 seam S4 (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.4, D2; ADR-72; builder F): the
`measure` task on the home laptop, a NumPy port of the browser's (`console-vision-r9.js`) with the
laptop's own modes. It implements `jarvis.coach.home.MeasureEngine`.

    measure(frame, asks, key) -> {region: {name: number | [numbers]}}

- **Numbers only, inside his regions only.** Each `MeasureAsk` names a region (0..1 of the frame)
  and a mode; the answer for that region holds only the numbers of `MODE_NUMBERS[mode]` (finite
  floats, or a few: `bands`' 13 shares, `edges`' 8 bins). Never a pixel, a crop or a point; never
  a key the report checks refuse (`GEOMETRY`). A bad ask, or `fill` without its reference, is
  left out (the rule then says it is not sure).
- **The browser's four** (`mean`, `level`, `area`, `bands`) give the same numbers as
  `console-vision-r9.js measureOf` on the same arrays (tests/test_r91_f_measure.py runs both): the
  same sRGB to CIE Lab (D65) arithmetic, stored as 32-bit floats as the browser stores them, the
  same sums in the same order and the same rounding. `mean` adds the grey spread; `bands` gives all
  13 shares in `MEASURE_BANDS` order; `area`'s reference is the board's Lab (else the region's edge,
  as the browser); `level`'s reference is the container's (empty, full) lines. The browser's white
  reference is not used on the laptop (the kitchen light is his).
- **The laptop's four:** `fill` (ΔE of the region's mean Lab and the grey spread against the
  empty reference in `ask.ref`: (L, a, b, spread); score = ΔE + 0.5 x |spread - empty spread|),
  `motion` (mean grey change against the region's signature from the last look), `blobs` (small
  spots 2 to 12 px across appearing or vanishing since the last look) and `edges` (edge strength
  and an 8-bin direction histogram, for clips). The grey is 0.299 R + 0.587 G + 0.114 B (0..255);
  the spread is its standard deviation.
- **The signature rule:** `motion` and `blobs` need the last look. Per `key` (a use case's id:
  one session per coach) and region, ONE copy of at most `SIGNATURE_SIDE` x `SIGNATURE_SIDE`
  numbers is kept (the block-mean grey for `motion`, the bubbles' cells for `blobs`) until the next
  look and at most `SIGNATURE_KEEP_S`; in memory only, never reported, written or logged; dropped by
  `forget(key)` (the session's end) and `close()` ("cameras off", the stream closed).

NumPy is imported here only (the bridge image's hash-locked copy); the rest of `jarvis.coach.home`
stays standard library and Pydantic.
"""

from __future__ import annotations

import math
import threading
import time
from collections.abc import Callable, Sequence
from typing import Any

import numpy as np

from jarvis.coach.home import MeasureAsk
from jarvis.coach.home.engines import READY

NOT_INSTALLED = "the laptop's measure is not built yet: it comes with the next home kit"
SIGNATURE_SIDE = 32
SIGNATURE_KEEP_S = 10.0
BLOB_MIN_PX, BLOB_MAX_PX = 2, 12
EDGE_BINS = 8
# the numbers each mode gives (its keys are jarvis.coach.home.MEASURE_MODES, a test holds them)
MODE_NUMBERS: dict[str, tuple[str, ...]] = {
    "mean": ("l", "a", "b", "spread"),  # mean Lab (L 0..100) and the grey spread
    "level": ("level", "sure"),  # a surface line 0 (the box's bottom) .. 1 (its top); 0..1
    "area": ("area",),  # the share of the region that differs from its surround, 0..1
    "bands": ("shares",),  # the 13 colour bands' shares (MEASURE_BANDS' order)
    "fill": ("de", "spread", "score"),  # against the empty reference: ΔE, |spread - empty|, score
    "motion": ("change",),  # mean grey change since the last look, 0..255
    "blobs": ("appeared", "vanished", "count"),  # small spots since the last look
    "edges": ("strength", "hist"),  # edge strength, and the 8-bin direction histogram (sum 1)
}
# console-vision-r9.js's bands, in jarvis.vision.results.MEASURE_BANDS' order (a test holds it)
BANDS: tuple[str, ...] = (
    *("green", "light_green", "yellow_green", "yellow", "orange", "red", "pink", "purple"),
    *("brown", "dark", "white", "cream", "other"),
)
Box = tuple[float, float, float, float]
Image = Any  # np.ndarray (H, W, 3) uint8, RGB

# ---- console-vision-r9.js's constants, unchanged -------------------------------------------------
DEG = 180 / math.pi
DARK_L, GREY_C, WHITE_L, CREAM_L, CREAM_C, BROWN_L, PINK_L, PINK_C = 22, 10, 85, 80, 35, 48, 58, 60
LIGHT_GREEN_L = 65
HUE_BROWN, HUE_CREAM = (45, 100), (60, 115)
HUE_RED, HUE_PURPLE, HUE_ORANGE, HUE_YELLOW = 45, 290, 72, 100
HUE_YELLOW_GREEN, HUE_GREEN = 118, 200
STRIP, COLUMNS, COLUMN_W, WINDOW, ROWS_MIN = 0.6, 9, 3, 0.15, 12
CONTRAST_LO, CONTRAST_HI = 4, 14
TILT_FULL, TILT_ZERO = 10, 20
EDGE_SHARP, EDGE_SOFT = 2, 6
MARGIN_EMPTY, MARGIN_FULL = 0.01, 0.08
AREA_DE, RING = 22, 0.06
# ---- the laptop's own ----------------------------------------------------------------------------
GREY = (0.299, 0.587, 0.114)
BLOB_BG = 12  # the local background is the mean of a (2 x 12 + 1) px square around each pixel
BLOB_T_MIN = 12.0  # a spot differs from its background by at least this much grey ...
BLOB_T_NOISE = 4.0  # ... and by 4 noise sigmas
BLOB_AREA_MIN = 3
BLOB_PIXELS_MAX = 20_000  # more spot pixels than this is a change of light, not bubbles
EDGE_MIN = 48.0  # a Sobel magnitude below this (a grey step of 12) is noise, not an edge
_WHOLE: Box = (0.0, 0.0, 1.0, 1.0)


def _lin_table() -> Any:
    out = []
    for i in range(256):
        c = i / 255
        out.append(c / 12.92 if c <= 0.04045 else math.pow((c + 0.055) / 1.055, 2.4))
    return np.array(out, np.float32)  # the browser's Float32Array


_LIN = _lin_table()


def _js_round(v: float, k: int) -> float:
    """JS `Math.round(v * k) / k` (halves go up)."""
    return math.floor(v * k + 0.5) / k


def _clamp(v: float, lo: float, hi: float) -> float:
    return min(hi, max(lo, v))


def _f_lab(t: Any) -> Any:
    return np.where(t > 216 / 24389, np.cbrt(t), (t * 24389 / 27 + 16) / 116)


def _labs(crop: Image) -> tuple[Any, Any, Any]:
    """The region in Lab, as the browser's `labsOf` (no white gains): float32 arrays (h, w)."""
    r = _LIN[crop[..., 0]].astype(np.float64)
    g = _LIN[crop[..., 1]].astype(np.float64)
    b = _LIN[crop[..., 2]].astype(np.float64)
    x = _f_lab((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047)
    y = _f_lab(0.2126 * r + 0.7152 * g + 0.0722 * b)
    z = _f_lab((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883)
    return (
        (116 * y - 16).astype(np.float32),
        (500 * (x - y)).astype(np.float32),
        (200 * (y - z)).astype(np.float32),
    )


def _seq_sum(values: Any) -> float:
    """A sum in the browser's order (left to right, in doubles)."""
    flat = np.ravel(values).astype(np.float64)
    return float(np.cumsum(flat)[-1]) if flat.size else 0.0


def _unit_box(box: Sequence[float]) -> Box:
    """The browser's `boxOf`: a box of four 0..1 numbers with a width and height, else the whole."""
    if len(box) == 4 and all(isinstance(v, int | float) and 0 <= v <= 1 for v in box):
        x, y, w, h = (float(v) for v in box)
        if w > 0 and h > 0:
            return (x, y, w, h)
    return _WHOLE


def _rect(width: int, height: int, box: Sequence[float]) -> tuple[int, int, int, int]:
    """The browser's `rectOf`: the box in whole pixels, at least one."""
    x, y, w, h = _unit_box(box)
    x0 = int(_clamp(math.floor(x * width), 0, width - 1))
    y0 = int(_clamp(math.floor(y * height), 0, height - 1))
    x1 = int(_clamp(math.ceil((x + w) * width), x0 + 1, width))
    y1 = int(_clamp(math.ceil((y + h) * height), y0 + 1, height))
    return x0, y0, x1, y1


def _crop(image: Image, box: Sequence[float]) -> Image:
    height, width = image.shape[:2]
    x0, y0, x1, y1 = _rect(width, height, box)
    return image[y0:y1, x0:x1, :3]


# ---- the browser's four --------------------------------------------------------------------------
def _mean_lab(lab: tuple[Any, Any, Any]) -> tuple[float, float, float]:
    n = lab[0].size
    return _seq_sum(lab[0]) / n, _seq_sum(lab[1]) / n, _seq_sum(lab[2]) / n


def _mean(lab: tuple[Any, Any, Any]) -> dict[str, float]:
    l_, a, b = _mean_lab(lab)
    return {
        "l": _js_round(_clamp(l_, 0, 100), 100),
        "a": _js_round(_clamp(a, -128, 127), 100),
        "b": _js_round(_clamp(b, -128, 127), 100),
    }


def _hue(a: Any, b: Any) -> Any:
    h = np.arctan2(b, a) * DEG
    return np.where(h < 0, h + 360, h)


def _bands(lab: tuple[Any, Any, Any]) -> list[float]:
    L, A, B = (v.astype(np.float64).ravel() for v in lab)  # noqa: N806 - the browser's names
    c = np.hypot(A, B)
    h = _hue(A, B)
    grey = c < GREY_C
    conditions = [
        L < DARK_L,
        grey & (L >= WHITE_L),
        grey,
        (L >= CREAM_L) & (c < CREAM_C) & (h >= HUE_CREAM[0]) & (h < HUE_CREAM[1]),
        (L < BROWN_L) & (h >= HUE_BROWN[0]) & (h < HUE_BROWN[1]),
        ((h >= 330) | (h < HUE_RED)) & (L >= PINK_L) & (c < PINK_C),
        (h >= 330) | (h < HUE_RED),
        h < HUE_ORANGE,
        h < HUE_YELLOW,
        h < HUE_YELLOW_GREEN,
        (h < HUE_GREEN) & (L >= LIGHT_GREEN_L),
        h < HUE_GREEN,
        h >= HUE_PURPLE,
    ]
    names = ["dark", "white", "other", "cream", "brown", "pink", "red", "orange", "yellow",
             "yellow_green", "light_green", "green", "purple"]  # fmt: skip
    index = {k: i for i, k in enumerate(BANDS)}
    which = np.select(conditions, [index[k] for k in names], default=index["other"])
    counts = np.bincount(which, minlength=len(BANDS))
    n = L.size
    return [math.floor((int(counts[i]) / n) * 1000) / 1000 for i in range(len(BANDS))]


def _median32(values: Any) -> float:
    s = np.sort(np.asarray(values, np.float32))
    return float(s[s.size >> 1]) if s.size else 0.0


def _area(lab: tuple[Any, Any, Any], ref: Sequence[float]) -> dict[str, float]:
    L, A, B = lab  # noqa: N806
    h, w = L.shape
    if len(ref) >= 3:
        bl, ba, bb = float(ref[0]), float(ref[1]), float(ref[2])
    else:  # the median colour of the region's edge, where the board shows
        t = max(1, int(_js_round(RING * min(w, h), 1)))
        yy, xx = np.mgrid[0:h, 0:w]
        ring = ~((xx >= t) & (xx < w - t) & (yy >= t) & (yy < h - t))
        bl, ba, bb = _median32(L[ring]), _median32(A[ring]), _median32(B[ring])
    dl = L.astype(np.float64) - bl
    da = A.astype(np.float64) - ba
    db = B.astype(np.float64) - bb
    on = int(np.count_nonzero(np.sqrt(dl * dl + da * da + db * db) > AREA_DE))
    return {"area": _js_round(on / L.size, 1000)}


# level: one line in the box (the browser's split, profile, edgeRows, columnsAt, tiltOf)
Profile = tuple[Any, Any, Any]


def _profile(lab: tuple[Any, Any, Any], x0: int, x1: int) -> Profile:
    n = max(1, x1 - x0)
    w = lab[0].shape[1]
    x0, x1 = max(0, min(x0, w - 1)), max(1, min(x1, w))
    return tuple(np.cumsum(c[:, x0:x1].astype(np.float64), axis=1)[:, -1] / n for c in lab)


def _mean_of(p: Profile, lo: int, hi: int) -> list[float]:
    n = max(1, hi - lo)
    if hi <= lo:
        return [0.0, 0.0, 0.0]
    return [float(np.cumsum(c[lo:hi])[-1]) / n for c in p]


def _split(p: Profile, lo: int, hi: int) -> tuple[int, float]:
    """The row where the profile changes most within [lo, hi): (k, contrast), k -1 when none."""
    if hi - lo < 4:
        return -1, 0.0
    tot = [m * (hi - lo) for m in _mean_of(p, lo, hi)]
    ks = np.arange(lo + 1, hi - 1, dtype=np.float64)
    sums = [np.cumsum(c[lo : hi - 2]) for c in p]
    n1, n2 = ks - lo, hi - ks
    d = [s / n1 - (t - s) / n2 for s, t in zip(sums, tot, strict=True)]
    dd = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]
    gain = (n1 * n2) / (n1 + n2) * dd
    gain = np.where((n1 >= 2) & (n2 >= 2), gain, 0.0)
    if gain.size == 0 or not float(np.max(gain)) > 0:
        return -1, 0.0
    i = int(np.argmax(gain))
    return lo + 1 + i, math.sqrt(float(dd[i]))


def _edge_rows(p: Profile, k: int, win: int) -> int:
    rows = p[0].size
    lo, hi, half = max(0, k - win), min(rows, k + win), max(1, win >> 1)
    up = _mean_of(p, lo, max(lo + 1, k - half))
    down = _mean_of(p, min(hi - 1, k + half), hi)
    d = [down[c] - up[c] for c in range(3)]
    dd = d[0] * d[0] + d[1] * d[1] + d[2] * d[2]
    if not dd:
        return win
    t = ((p[0][lo:hi] - up[0]) * d[0] + (p[1][lo:hi] - up[1]) * d[1]
         + (p[2][lo:hi] - up[2]) * d[2]) / dd  # fmt: skip
    return int(np.count_nonzero((t > 0.2) & (t < 0.8)))


def _range(ref: Sequence[float], rows: int) -> tuple[int, int]:
    if len(ref) < 2:
        return 0, rows
    empty, full = float(ref[0]), float(ref[1])
    if not (0 <= empty <= 1 and 0 <= full <= 1) or full <= empty:
        return 0, rows
    hi_level, lo_level = min(1, full + MARGIN_FULL), max(0, empty + MARGIN_EMPTY)
    return math.floor((1 - hi_level) * rows), math.ceil((1 - lo_level) * rows)


def _columns(lab: tuple[Any, Any, Any], s0: int, s1: int, k: int, win: int,
             rng: tuple[int, int]) -> list[tuple[float, int, int]]:  # fmt: skip
    out = []
    step = (s1 - s0) / COLUMNS
    lo, hi = max(rng[0], k - win), min(rng[1], k + win)
    for c in range(COLUMNS):
        x0 = math.floor(s0 + c * step + (step - COLUMN_W) / 2)
        p = _profile(lab, x0, x0 + COLUMN_W)
        got_k, contrast = _split(p, lo, hi)
        if got_k >= 0 and contrast >= CONTRAST_LO:
            out.append((x0 + COLUMN_W / 2, got_k, _edge_rows(p, got_k, win)))
    return out


def _tilt(cols: list[tuple[float, int, int]]) -> float:
    if len(cols) < 3:
        return 90.0
    mx = sum(c[0] for c in cols) / len(cols)
    my = sum(c[1] for c in cols) / len(cols)
    sxx = sum((c[0] - mx) * (c[0] - mx) for c in cols)
    sxy = sum((c[0] - mx) * (c[1] - my) for c in cols)
    return abs(math.atan(sxy / sxx)) * DEG if sxx else 90.0


def _level(lab: tuple[Any, Any, Any], ref: Sequence[float]) -> dict[str, float]:
    rows, w = lab[0].shape
    if rows < ROWS_MIN:
        return {"level": 0.0, "sure": 0.0}
    s0 = math.floor(w * (1 - STRIP) / 2)
    s1 = min(w, max(s0 + COLUMN_W * COLUMNS, math.ceil(w * (1 + STRIP) / 2)))
    lo, hi = _range(ref, rows)
    k, contrast = _split(_profile(lab, s0, s1), lo, hi)
    if k < 0:
        return {"level": 0.0, "sure": 0.0}
    win = max(4, int(_js_round(WINDOW * rows, 1)))
    cols = _columns(lab, s0, s1, k, win, (lo, hi))
    sure_contrast = _clamp((contrast - CONTRAST_LO) / (CONTRAST_HI - CONTRAST_LO), 0, 1)
    sure_tilt = _clamp((TILT_ZERO - _tilt(cols)) / (TILT_ZERO - TILT_FULL), 0, 1)
    edge = _median32([c[2] for c in cols]) if cols else EDGE_SOFT
    sure_edge = _clamp((EDGE_SOFT - edge) / (EDGE_SOFT - EDGE_SHARP), 0, 1)
    return {
        "level": _js_round(_clamp((rows - k) / rows, 0, 1), 1000),
        "sure": _js_round(min(sure_contrast, sure_tilt, sure_edge), 1000),
    }


def measure_of(
    image: Image, mode: str, box: Sequence[float], ref: Sequence[float] = ()
) -> dict[str, Any]:
    """One region's numbers (no signature modes: `motion` and `blobs` need `LaptopMeasure`)."""
    crop = _crop(image, box)
    if mode in ("mean", "bands", "area", "level", "fill"):
        lab = _labs(crop)
        if mode == "mean":
            return {**_mean(lab), "spread": _spread(crop)}
        if mode == "bands":
            return {"shares": _bands(lab)}
        if mode == "area":
            return _area(lab, ref)
        if mode == "level":
            return _level(lab, ref)
        return _fill(lab, crop, ref)
    if mode == "edges":
        return _edges(_grey(crop))
    raise ValueError("a mode with a signature needs the engine")


# ---- the laptop's four ---------------------------------------------------------------------------
def _grey(crop: Image) -> Any:
    return crop[..., :3].astype(np.float32) @ np.array(GREY, np.float32)


def _spread(crop: Image) -> float:
    return round(float(np.std(_grey(crop).astype(np.float64))), 2)


def _fill(lab: tuple[Any, Any, Any], crop: Image, ref: Sequence[float]) -> dict[str, Any]:
    if len(ref) < 4:
        return {}
    l_, a, b = _mean_lab(lab)
    de = math.sqrt((l_ - ref[0]) ** 2 + (a - ref[1]) ** 2 + (b - ref[2]) ** 2)
    spread = abs(float(np.std(_grey(crop).astype(np.float64))) - float(ref[3]))
    return {"de": round(de, 2), "spread": round(spread, 2), "score": round(de + 0.5 * spread, 2)}


def _small(g: Any, side: int = SIGNATURE_SIDE) -> Any:
    """A grey copy of at most side x side numbers (block means)."""
    h, w = g.shape
    ys = np.linspace(0, h, min(side, h) + 1).astype(int)
    xs = np.linspace(0, w, min(side, w) + 1).astype(int)
    rows = np.add.reduceat(g.astype(np.float64), ys[:-1], axis=0)
    blocks = np.add.reduceat(rows, xs[:-1], axis=1)
    counts = np.outer(np.diff(ys), np.diff(xs))
    return (blocks / counts).astype(np.float32)


def _box_mean(g: Any, r: int) -> Any:
    """The mean of the (2r + 1)-pixel square around each pixel (smaller at the edges)."""
    h, w = g.shape
    s = np.zeros((h + 1, w + 1), np.float64)
    s[1:, 1:] = np.cumsum(np.cumsum(g, axis=0), axis=1)
    y0 = np.clip(np.arange(h) - r, 0, h)
    y1 = np.clip(np.arange(h) + r + 1, 0, h)
    x0 = np.clip(np.arange(w) - r, 0, w)
    x1 = np.clip(np.arange(w) + r + 1, 0, w)
    total = s[y1][:, x1] - s[y0][:, x1] - s[y1][:, x0] + s[y0][:, x0]
    return total / np.outer(y1 - y0, x1 - x0)


def _components(mask: Any) -> list[tuple[int, int, int, int, int]]:
    """The 8-connected groups of a small mask: (y0, x0, y1, x1, area) each."""
    h, w = mask.shape
    todo = set(zip(*np.nonzero(mask), strict=True))
    out = []
    while todo:
        y, x = todo.pop()
        stack, ys, xs, area = [(y, x)], [y], [x], 1
        while stack:
            cy, cx = stack.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    n = (cy + dy, cx + dx)
                    if n in todo:
                        todo.discard(n)
                        stack.append(n)
                        ys.append(n[0])
                        xs.append(n[1])
                        area += 1
        out.append((min(ys), min(xs), max(ys), max(xs), area))
    return out


def _blob_cells(g: Any) -> tuple[Any, int]:
    """The cells (of a <= 32 x 32 grid over the region) holding a small spot, and how many spots."""
    h, w = g.shape
    gh, gw = min(SIGNATURE_SIDE, h), min(SIGNATURE_SIDE, w)
    cells = np.zeros((gh, gw), np.uint8)
    diff = g.astype(np.float64) - _box_mean(g.astype(np.float64), BLOB_BG)
    sigma = 1.4826 * float(np.median(np.abs(diff - np.median(diff))))
    spots = np.abs(diff) > max(BLOB_T_MIN, BLOB_T_NOISE * sigma)
    if int(np.count_nonzero(spots)) > BLOB_PIXELS_MAX:
        return cells, 0
    count = 0
    for y0, x0, y1, x1, area in _components(spots):
        across = max(y1 - y0, x1 - x0) + 1
        if BLOB_MIN_PX <= across <= BLOB_MAX_PX and area >= BLOB_AREA_MIN:
            count += 1
            cells[int((y0 + y1) / 2 * gh / h), int((x0 + x1) / 2 * gw / w)] = 1
    return cells, count


def _near(cells: Any) -> Any:
    """Each cell and its eight neighbours (a 1 px camera shake moves a spot one cell at most)."""
    p = np.pad(cells, 1)
    h, w = cells.shape
    return np.max([p[dy : dy + h, dx : dx + w] for dy in range(3) for dx in range(3)], axis=0)


def _edges(g: Any) -> dict[str, Any]:
    if g.shape[0] < 3 or g.shape[1] < 3:
        return {"strength": 0.0, "hist": [1 / EDGE_BINS] * EDGE_BINS}
    gx = (g[:-2, 2:] + 2 * g[1:-1, 2:] + g[2:, 2:]) - (g[:-2, :-2] + 2 * g[1:-1, :-2] + g[2:, :-2])
    gy = (g[2:, :-2] + 2 * g[2:, 1:-1] + g[2:, 2:]) - (g[:-2, :-2] + 2 * g[:-2, 1:-1] + g[:-2, 2:])
    mag = np.hypot(gx.astype(np.float64), gy.astype(np.float64))
    strong = mag > EDGE_MIN
    strength = round(min(1000.0, float(mag[strong].sum()) / 4 / mag.size), 2)
    if not strong.any():
        return {"strength": 0.0, "hist": [1 / EDGE_BINS] * EDGE_BINS}
    angle = np.arctan2(gy[strong], gx[strong])
    width = 2 * math.pi / EDGE_BINS
    bins = np.floor((angle + math.pi + width / 2) / width).astype(int) % EDGE_BINS
    hist = np.bincount(bins, weights=mag[strong], minlength=EDGE_BINS)
    hist = hist / hist.sum()
    return {"strength": strength, "hist": [round(float(v), 3) for v in hist]}


def reference(image: Image, box: Sequence[float]) -> dict[str, Any]:
    """The reference numbers a set-up keeps for one region of his still (`setups.Ref`'s fields):
    the mean Lab, the grey spread, the edge strength and its 8 directions. Never pixels."""
    crop = _crop(image, box)
    m = _mean(_labs(crop))
    e = _edges(_grey(crop))
    spread = min(128.0, _spread(crop))
    return {"lab": (m["l"], m["a"], m["b"]), "spread": spread, "strength": e["strength"],
            "hist": tuple(min(1.0, max(0.0, v)) for v in e["hist"])}  # fmt: skip


# ---- the engine ----------------------------------------------------------------------------------
class LaptopMeasure:
    """The laptop's `MeasureEngine`: numbers per asked region, the signatures per (key, region)."""

    def __init__(self, *, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._lock = threading.Lock()
        # (key, region) -> (when, mode, the copy): until the next look only (the signature rule)
        self._signatures: dict[tuple[str, str], tuple[float, str, Any]] = {}

    def status(self) -> str:
        return READY

    def measure(
        self, frame: Any, asks: Sequence[MeasureAsk], key: str
    ) -> dict[str, dict[str, Any]]:
        """Numbers per asked region (`MODE_NUMBERS`); a bad ask is left out."""
        image = getattr(frame, "image", frame)
        now = self._clock()
        out: dict[str, dict[str, Any]] = {}
        with self._lock:
            self._signatures = {k: v for k, v in self._signatures.items()
                                if now - v[0] <= SIGNATURE_KEEP_S}  # fmt: skip
            for ask in asks:
                if not isinstance(ask, MeasureAsk) or not ask.ok():
                    continue
                numbers = self._one(image, ask, key, now)
                if numbers:
                    out[ask.region] = numbers
        return out

    def _one(self, image: Image, ask: MeasureAsk, key: str, now: float) -> dict[str, Any]:
        if ask.mode not in ("motion", "blobs"):
            return measure_of(image, ask.mode, ask.box, ask.ref)
        g = _grey(_crop(image, ask.box))
        last = self._signatures.pop((key, ask.region), None)
        before = last[2] if last is not None and last[1] == ask.mode else None
        if ask.mode == "motion":
            sig = _small(g)
            same = before is not None and before.shape == sig.shape
            change = float(np.abs(sig - before).mean()) if same else 0.0
            self._signatures[(key, ask.region)] = (now, ask.mode, sig)
            return {"change": round(change, 2)}
        cells, count = _blob_cells(g)
        self._signatures[(key, ask.region)] = (now, ask.mode, cells)
        if before is None or before.shape != cells.shape:
            return {"appeared": 0, "vanished": 0, "count": count}
        appeared = int(np.count_nonzero(cells & (1 - _near(before))))
        vanished = int(np.count_nonzero(before & (1 - _near(cells))))
        return {"appeared": appeared, "vanished": vanished, "count": count}

    def kept(self) -> dict[tuple[str, str], tuple[int, int]]:
        """What is kept now: (key, region) -> the copy's shape (never its numbers)."""
        with self._lock:
            return {
                k: (int(v[2].shape[0]), int(v[2].shape[1])) for k, v in self._signatures.items()
            }

    def _signatures_now(self) -> list[Any]:  # for the signature rule's own test only
        with self._lock:
            return [v[2] for v in self._signatures.values()]

    def forget(self, key: str) -> None:
        """A session ended: its signatures are dropped."""
        with self._lock:
            self._signatures = {k: v for k, v in self._signatures.items() if k[0] != key}

    def close(self) -> None:
        """'Cameras off' or the stream closed: every signature is dropped."""
        with self._lock:
            self._signatures.clear()


__all__ = [
    "BANDS",
    "BLOB_MAX_PX",
    "BLOB_MIN_PX",
    "EDGE_BINS",
    "MODE_NUMBERS",
    "NOT_INSTALLED",
    "SIGNATURE_KEEP_S",
    "SIGNATURE_SIDE",
    "LaptopMeasure",
    "measure_of",
    "reference",
]
