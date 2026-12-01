// src/jarvis/api/static/console-vision-r9.js -- R9 builder C (docs/plans/r9-kitchen.md 4.2, 4.6, seam S3; ADR-65). The
// body of the engine task whose shell console-vision.js registers before its seal:
//   measure  v1  plain arithmetic on one photo's pixels, no model file. opts.setup names the mode, opts.box the region
//                he tapped (x, y, w, h in 0..1 of the photo; the whole photo when none). Data, exactly one shape (the
//                server's jarvis.vision.results.MeasureData, console-vision.js CHECKS.measure):
//                  bands  {shares: [{band, share}]}   the fixed CIE Lab (D65) bands below, from kit.MEASURE_BANDS, each
//                                                     once, summing to <= 1; `other` is every pixel no band took
//                  mean   {lab: {l, a, b}}            the region's mean colour (l 0..100, a and b -128..127)
//                  level  {level, sure}               a liquid line in the calibrated box, 0 (empty: the box's bottom)
//                                                     .. 1 (its top), and how sure: low on a faint line, a blurred line
//                                                     or one tilted past 15 degrees (sure 0.5 at 15)
//                  area   {area}                      the leaves' share of the region (a board): every pixel far from
//                                                     the board's colour, or with target 'green' green pixels only
//                setup (plain data the pane hands still() or run(); the use case reads the same setup on its Result):
//                  {mode: 'bands' | 'mean' | 'level' | 'area', box?,
//                   white?: {l, a, b} | white_box?: {x, y, w, h}   a white reference (a plate or paper he tapped):
//                                                     the light is corrected so it reads white (bands, mean, area); it
//                                                     is taken to be neutral (a cream plate tints every colour by its
//                                                     own), and one that is plainly not white is ignored
//                   container?: {empty, full}         level: the line is looked for only from just above the empty
//                                                     line to a little above the full line (0..1 of the box)
//                   target?: 'green', board?: {l, a, b}   area: count green only; the board's colour (else the median
//                                                     colour of the region's edge, where the board shows)}
// Imported on first use by console-vision.js (an ES module); called only from there, never by a use case. Each call
// gets the engine's own kit (KIT9): it uses look(frame, fn), qualityOf(src) and sized(src, w, h) (the engine's canvas,
// emptied after the run). The pixels never leave this task: it returns numbers only. It reads no camera, sends
// nothing, keeps no frame and stores nothing. measureOf(img, setup, box) is the same arithmetic on an RGBA image
// ({width, height, data}), for the tests. ASCII source.

export const MODES = Object.freeze(['bands', 'mean', 'level', 'area']);
const NO_MODE = 'No measure was named.';
const SIDE = 400; // a photo is measured at most this many pixels on its long side
const LEVEL_SIDE = 480; // the level line on a slightly larger copy
const DEG = 180 / Math.PI;
const WHOLE = Object.freeze({ x: 0, y: 0, w: 1, h: 1 });
// bands (CIE Lab, D65): lightness L, chroma C, hue h in degrees
const DARK_L = 22, GREY_C = 10, WHITE_L = 85, CREAM_L = 80, CREAM_C = 35, BROWN_L = 48, PINK_L = 58, PINK_C = 60;
const LIGHT_GREEN_L = 65;
const HUE = Object.freeze({ brown: [45, 100], cream: [60, 115], red: 45, purple: 290, orange: 72, yellow: 100, yellowGreen: 118, green: 200 });
// the white reference: the paper is brought to this linear grey; the gains are held to a sane range
const WHITE_TARGET = 0.9, GAIN_MIN = 0.4, GAIN_MAX = 4, WHITE_L_MIN = 30, WHITE_C_MAX = 40;
// level
const STRIP = 0.6; // the middle of the box's width (a container's sides stay out)
const COLUMNS = 9; // narrow columns across the strip: the line's tilt and sharpness
const COLUMN_W = 3; // pixels per column
const WINDOW = 0.15; // a column looks for its line within this share of the rows around the strip's line
const ROWS_MIN = 12;
const CONTRAST_LO = 4, CONTRAST_HI = 14; // Delta E across the line: unsure below LO, sure from HI
const TILT_FULL = 10, TILT_ZERO = 20; // degrees: sure up to FULL, 0 from ZERO (0.5 at 15)
const EDGE_SHARP = 2, EDGE_SOFT = 6; // rows the line takes to change: sure up to SHARP, 0 from SOFT
const MARGIN_EMPTY = 0.01, MARGIN_FULL = 0.08;
// area
const AREA_DE = 22; // a pixel this far from the board's colour is a leaf
const RING = 0.06; // the region's edge (where the board shows) is this share of its smaller side
const GREEN_HUE = [95, 200], GREEN_C = 12, GREEN_L = 12;

const LIN = (() => {
  const t = new Float32Array(256);
  for (let i = 0; i < 256; i += 1) { const c = i / 255; t[i] = c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
  return t;
})();
const fLab = (t) => (t > 216 / 24389 ? Math.cbrt(t) : (t * 24389 / 27 + 16) / 116);
const fInv = (t) => (t * t * t > 216 / 24389 ? t * t * t : (116 * t - 16) * 27 / 24389);
const isObj = (o) => !!o && typeof o === 'object' && !Array.isArray(o);
const unit = (v) => typeof v === 'number' && Number.isFinite(v) && v >= 0 && v <= 1;
const round = (v, k) => Math.round(v * k) / k;
const clampTo = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

function labOfLin(r, g, b) {
  const x = fLab((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047), y = fLab(0.2126 * r + 0.7152 * g + 0.0722 * b);
  const z = fLab((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883);
  return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
}
function linOfLab(l, a, b) {
  const fy = (l + 16) / 116, X = 0.95047 * fInv(fy + a / 500), Y = fInv(fy), Z = 1.08883 * fInv(fy - b / 200);
  return [3.2406 * X - 1.5372 * Y - 0.4986 * Z, -0.9689 * X + 1.8758 * Y + 0.0415 * Z, 0.0557 * X - 0.204 * Y + 1.057 * Z];
}
const isLab = (v) => isObj(v) && [v.l, v.a, v.b].every((n) => typeof n === 'number' && Number.isFinite(n));
const boxOf = (b) => (isObj(b) && ['x', 'y', 'w', 'h'].every((k) => unit(b[k])) && b.w > 0 && b.h > 0 ? b : WHOLE);
function rectOf(img, box) { // the box in whole pixels, at least one
  const b = boxOf(box), W = img.width, H = img.height;
  const x0 = clampTo(Math.floor(b.x * W), 0, W - 1), y0 = clampTo(Math.floor(b.y * H), 0, H - 1);
  return { x0, y0, x1: clampTo(Math.ceil((b.x + b.w) * W), x0 + 1, W), y1: clampTo(Math.ceil((b.y + b.h) * H), y0 + 1, H) };
}

// ---- the white reference ----------------------------------------------------------------------------------------------
function meanLin(img, r) {
  const d = img.data, s = [0, 0, 0];
  for (let y = r.y0; y < r.y1; y += 1) for (let x = r.x0; x < r.x1; x += 1) {
    const i = (y * img.width + x) * 4;
    s[0] += LIN[d[i]]; s[1] += LIN[d[i + 1]]; s[2] += LIN[d[i + 2]];
  }
  const n = Math.max(1, (r.x1 - r.x0) * (r.y1 - r.y0));
  return s.map((v) => v / n);
}
function gainsOf(img, setup) { // per-channel gains that make the white reference read white, or null (none, or not white)
  let lin = null;
  if (isLab(setup.white)) lin = linOfLab(clampTo(setup.white.l, 0, 100), setup.white.a, setup.white.b);
  else if (isObj(setup.white_box) && boxOf(setup.white_box) !== WHOLE) lin = meanLin(img, rectOf(img, setup.white_box));
  if (!lin) return null;
  const [l, a, b] = labOfLin(...lin.map((v) => clampTo(v, 0, 1)));
  if (l < WHITE_L_MIN || Math.hypot(a, b) > WHITE_C_MAX) return null; // he tapped something that is not white
  return lin.map((v) => clampTo(WHITE_TARGET / Math.max(v, 1e-4), GAIN_MIN, GAIN_MAX));
}

// ---- the region in Lab ------------------------------------------------------------------------------------------------
function labsOf(img, r, gains) {
  const w = r.x1 - r.x0, h = r.y1 - r.y0, L = new Float32Array(w * h), A = new Float32Array(w * h), B = new Float32Array(w * h);
  const [gr, gg, gb] = gains || [1, 1, 1], d = img.data;
  for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) {
    const i = ((y + r.y0) * img.width + x + r.x0) * 4, j = y * w + x;
    const [l, a, b] = labOfLin(Math.min(1, LIN[d[i]] * gr), Math.min(1, LIN[d[i + 1]] * gg), Math.min(1, LIN[d[i + 2]] * gb));
    L[j] = l; A[j] = a; B[j] = b;
  }
  return { L, A, B, w, h };
}
const hueOf = (a, b) => { const h = Math.atan2(b, a) * DEG; return h < 0 ? h + 360 : h; };

/** The band of one Lab colour: dark, grey (white or other), then by hue and lightness. */
function bandOf(l, a, b) {
  if (l < DARK_L) return 'dark';
  const c = Math.hypot(a, b);
  if (c < GREY_C) return l >= WHITE_L ? 'white' : 'other';
  const h = hueOf(a, b);
  if (l >= CREAM_L && c < CREAM_C && h >= HUE.cream[0] && h < HUE.cream[1]) return 'cream';
  if (l < BROWN_L && h >= HUE.brown[0] && h < HUE.brown[1]) return 'brown';
  if (h >= 330 || h < HUE.red) return l >= PINK_L && c < PINK_C ? 'pink' : 'red';
  if (h < HUE.orange) return 'orange';
  if (h < HUE.yellow) return 'yellow';
  if (h < HUE.yellowGreen) return 'yellow_green';
  if (h < HUE.green) return l >= LIGHT_GREEN_L ? 'light_green' : 'green';
  return h >= HUE.purple ? 'purple' : 'other';
}
const ORDER = Object.freeze(['green', 'light_green', 'yellow_green', 'yellow', 'orange', 'red', 'pink', 'purple', 'brown',
  'dark', 'white', 'cream', 'other']); // equal to MEASURE_BANDS (tests/test_r9_c_measure.py)

function bands(lab) {
  const n = lab.L.length, counts = new Map(ORDER.map((k) => [k, 0]));
  for (let j = 0; j < n; j += 1) { const k = bandOf(lab.L[j], lab.A[j], lab.B[j]); counts.set(k, counts.get(k) + 1); }
  const shares = ORDER.map((band) => ({ band, share: Math.floor((counts.get(band) / n) * 1000) / 1000 })).filter((s) => s.share > 0);
  return { shares };
}

function mean(lab) {
  const n = lab.L.length;
  let l = 0, a = 0, b = 0;
  for (let j = 0; j < n; j += 1) { l += lab.L[j]; a += lab.A[j]; b += lab.B[j]; }
  return { lab: { l: round(clampTo(l / n, 0, 100), 100), a: round(clampTo(a / n, -128, 127), 100), b: round(clampTo(b / n, -128, 127), 100) } };
}

// ---- area: the leaves on a board --------------------------------------------------------------------------------------
function median(values) {
  const s = Float32Array.from(values).sort();
  return s.length ? s[s.length >> 1] : 0;
}
function boardOf(lab) { // the median colour of the region's edge, where the board shows
  const t = Math.max(1, Math.round(RING * Math.min(lab.w, lab.h))), L = [], A = [], B = [];
  for (let y = 0; y < lab.h; y += 1) for (let x = 0; x < lab.w; x += 1) {
    if (x >= t && x < lab.w - t && y >= t && y < lab.h - t) continue;
    const j = y * lab.w + x;
    L.push(lab.L[j]); A.push(lab.A[j]); B.push(lab.B[j]);
  }
  return [median(L), median(A), median(B)];
}
function area(lab, setup) {
  const n = lab.L.length;
  let on = 0;
  if (setup.target === 'green') {
    for (let j = 0; j < n; j += 1) {
      const h = hueOf(lab.A[j], lab.B[j]);
      if (lab.L[j] >= GREEN_L && Math.hypot(lab.A[j], lab.B[j]) >= GREEN_C && h >= GREEN_HUE[0] && h < GREEN_HUE[1]) on += 1;
    }
  } else {
    const [bl, ba, bb] = isLab(setup.board) ? [setup.board.l, setup.board.a, setup.board.b] : boardOf(lab);
    for (let j = 0; j < n; j += 1) if (Math.hypot(lab.L[j] - bl, lab.A[j] - ba, lab.B[j] - bb) > AREA_DE) on += 1;
  }
  return { area: round(on / n, 1000) };
}

// ---- level: one liquid line in a calibrated box -----------------------------------------------------------------------
function profile(lab, x0, x1) { // the mean colour of each row between columns x0 and x1
  const rows = lab.h, L = new Float64Array(rows), A = new Float64Array(rows), B = new Float64Array(rows), n = Math.max(1, x1 - x0);
  for (let y = 0; y < rows; y += 1) {
    let l = 0, a = 0, b = 0;
    for (let x = x0; x < x1; x += 1) { const j = y * lab.w + x; l += lab.L[j]; a += lab.A[j]; b += lab.B[j]; }
    L[y] = l / n; A[y] = a / n; B[y] = b / n;
  }
  return { L, A, B };
}
function meanOf(p, lo, hi) {
  const n = Math.max(1, hi - lo), m = [0, 0, 0];
  for (let y = lo; y < hi; y += 1) { m[0] += p.L[y]; m[1] += p.A[y]; m[2] += p.B[y]; }
  return m.map((v) => v / n);
}
/** The row where the profile changes most (a least-squares change point) within [lo, hi): {k, contrast}. */
function split(p, lo, hi) {
  let best = { k: -1, gain: 0, contrast: 0 };
  if (hi - lo < 4) return best;
  const sum = [0, 0, 0], tot = meanOf(p, lo, hi).map((v) => v * (hi - lo));
  for (let k = lo + 1; k < hi - 1; k += 1) {
    sum[0] += p.L[k - 1]; sum[1] += p.A[k - 1]; sum[2] += p.B[k - 1];
    const n1 = k - lo, n2 = hi - k;
    if (n1 < 2 || n2 < 2) continue;
    const d = [0, 1, 2].map((c) => sum[c] / n1 - (tot[c] - sum[c]) / n2), dd = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
    const gain = (n1 * n2) / (n1 + n2) * dd;
    if (gain > best.gain) best = { k, gain, contrast: Math.sqrt(dd) };
  }
  return best;
}
function edgeRows(p, k, win) { // how many rows the colour takes to change across the line (20 % to 80 % of the way)
  const lo = Math.max(0, k - win), hi = Math.min(p.L.length, k + win), half = Math.max(1, win >> 1);
  const up = meanOf(p, lo, Math.max(lo + 1, k - half)), down = meanOf(p, Math.min(hi - 1, k + half), hi);
  const d = [0, 1, 2].map((c) => down[c] - up[c]), dd = d[0] * d[0] + d[1] * d[1] + d[2] * d[2];
  if (!dd) return win;
  let rows = 0;
  for (let y = lo; y < hi; y += 1) {
    const t = ((p.L[y] - up[0]) * d[0] + (p.A[y] - up[1]) * d[1] + (p.B[y] - up[2]) * d[2]) / dd;
    if (t > 0.2 && t < 0.8) rows += 1;
  }
  return rows;
}
function rangeOf(setup, rows) { // the rows to look in: the whole box, or around the container's two lines
  const c = isObj(setup.container) ? setup.container : null;
  if (!c || !unit(c.empty) || !unit(c.full) || c.full <= c.empty) return [0, rows];
  const hiLevel = Math.min(1, c.full + MARGIN_FULL), loLevel = Math.max(0, c.empty + MARGIN_EMPTY);
  return [Math.floor((1 - hiLevel) * rows), Math.ceil((1 - loLevel) * rows)];
}
function columnsAt(lab, s0, s1, k, win, range) { // each narrow column's own line near k, inside the range: {x, k, rows}
  const out = [], step = (s1 - s0) / COLUMNS, lo = Math.max(range[0], k - win), hi = Math.min(range[1], k + win);
  for (let c = 0; c < COLUMNS; c += 1) {
    const x0 = Math.floor(s0 + c * step + (step - COLUMN_W) / 2), p = profile(lab, x0, x0 + COLUMN_W), got = split(p, lo, hi);
    if (got.k >= 0 && got.contrast >= CONTRAST_LO) out.push({ x: x0 + COLUMN_W / 2, k: got.k, rows: edgeRows(p, got.k, win) });
  }
  return out;
}
function tiltOf(cols) { // the line's angle from the columns' rows (a least-squares slope), degrees
  if (cols.length < 3) return 90;
  const mx = cols.reduce((s, c) => s + c.x, 0) / cols.length, my = cols.reduce((s, c) => s + c.k, 0) / cols.length;
  const sxx = cols.reduce((s, c) => s + (c.x - mx) * (c.x - mx), 0), sxy = cols.reduce((s, c) => s + (c.x - mx) * (c.k - my), 0);
  return sxx ? Math.abs(Math.atan(sxy / sxx)) * DEG : 90;
}
function level(lab, setup) {
  const none = { level: 0, sure: 0 }, rows = lab.h;
  if (rows < ROWS_MIN) return none;
  const s0 = Math.floor(lab.w * (1 - STRIP) / 2), s1 = Math.max(s0 + COLUMN_W * COLUMNS, Math.ceil(lab.w * (1 + STRIP) / 2));
  const [lo, hi] = rangeOf(setup, rows), main = split(profile(lab, s0, Math.min(lab.w, s1)), lo, hi);
  if (main.k < 0) return none;
  const win = Math.max(4, Math.round(WINDOW * rows)), cols = columnsAt(lab, s0, Math.min(lab.w, s1), main.k, win, [lo, hi]);
  const sureContrast = clampTo((main.contrast - CONTRAST_LO) / (CONTRAST_HI - CONTRAST_LO), 0, 1);
  const sureTilt = clampTo((TILT_ZERO - tiltOf(cols)) / (TILT_ZERO - TILT_FULL), 0, 1);
  const edge = cols.length ? median(cols.map((c) => c.rows)) : EDGE_SOFT;
  const sureEdge = clampTo((EDGE_SOFT - edge) / (EDGE_SOFT - EDGE_SHARP), 0, 1);
  return { level: round(clampTo((rows - main.k) / rows, 0, 1), 1000), sure: round(Math.min(sureContrast, sureTilt, sureEdge), 1000) };
}

// ---- the task -----------------------------------------------------------------------------------------------------------
/** The arithmetic on one RGBA image ({width, height, data}): exactly one shape of MeasureData. */
export function measureOf(img, setup, box) {
  const s = isObj(setup) ? setup : {};
  if (!MODES.includes(s.mode)) throw new Error(NO_MODE);
  const lab = labsOf(img, rectOf(img, box || s.box), s.mode === 'level' ? null : gainsOf(img, s));
  if (s.mode === 'bands') return bands(lab);
  if (s.mode === 'mean') return mean(lab);
  if (s.mode === 'area') return area(lab, s);
  return level(lab, s);
}

/** Ready the task: plain arithmetic, nothing to fetch; only the engine's own kit is needed. */
export async function loadMeasure(kit) {
  if (!kit || typeof kit.look !== 'function' || typeof kit.sized !== 'function' || typeof kit.qualityOf !== 'function') {
    throw new Error(kit && kit.NOT_INSTALLED ? kit.NOT_INSTALLED : 'not installed');
  }
}

/** One photo -> {data, quality}: the measure of opts.setup's mode on opts.box (the whole photo when none). */
export async function runMeasure(frame, opts, kit) {
  const o = isObj(opts) ? opts : {}, setup = isObj(o.setup) ? o.setup : {};
  if (!MODES.includes(setup.mode)) throw new Error(NO_MODE);
  return kit.look(frame, async (src) => {
    const quality = kit.qualityOf(src), side = setup.mode === 'level' ? LEVEL_SIDE : SIDE;
    const k = Math.min(1, side / Math.max(src.w, src.h)), w = Math.max(1, Math.round(src.w * k)), h = Math.max(1, Math.round(src.h * k));
    const img = { width: w, height: h, data: kit.sized(src, w, h) }; // the engine's canvas; emptied when the run ends
    return { data: measureOf(img, setup, o.box || setup.box), quality };
  });
}

/** The page left: nothing is held between runs. */
export function unload() {}
