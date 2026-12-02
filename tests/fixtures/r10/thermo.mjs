// tests/fixtures/r10/thermo.mjs -- R10 builder A (docs/plans/r10-care.md v10.0.1 sections 2 row 260, 4.6, 4.7, 8): the
// thermometer's made-up screens and the reader's regression on R8's blood-pressure screens. Made-up data only: never a real
// picture, a real thermometer or a real reading. Node, no package, ASCII only; CI only.
//   bpSets() -> {sets: {name: [[[value, score], ...] per screen]}, monitors: {name: counts}}   R8's screens read again
//                                     by the engine's reader (console-vision-r8.js readDisplay): the BP reading must not
//                                     change with digits v2 (4.7); tests/fixtures/r10/bp_v1.json is this, taken from the
//                                     v1 body at r10-i0 (9065acdc) before builder A changed it
//   screen(o) -> {w, h, px: RGBA, truth}   one made-up thermometer screen, the part inside his corners (below)
//   screens(kind, split, n) -> [{o, truth}] the sets the tests and evals/r10/thermometer.py read: 'plain' (the release's
//                                     20), 'hard' (the 200 harder ones) and 'refuse' (letters, a cut-off digit, glare
//                                     over a digit); seeds from seeds.mjs, tuning and held-out KEPT APART (ADD G88)
//   readSet(kind, split, n, unit, mutate) -> the reader and the use case's rule on a set: each screen's truth, lines
//                                     and what console-coach-thermo.js proposes (its view and tally)
// Imported by tests/r10_fakes.run_node with every other fixture here, so nothing runs at import time.
import fs from 'node:fs';
import { rng, seeds, splitOf } from './seeds.mjs';

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);
const R8 = new URL('../r8/', import.meta.url);
const BASELINE = new URL('bp_v1.json', import.meta.url);

const engineReader = (path) => import(path ? new URL(`file://${path}`).href : new URL('console-vision-r8.js', STATIC).href);
const pairs = (lines) => (Array.isArray(lines) ? lines : []).map((l) => [l.value, l.score]);

// R8's own screen sets, each read line by line: the accuracy sets (tests/test_r8_a_engine.py) and the 300 desk screens
// (tests/test_r8_d_coaches.py, bpDisplays seed 77); the monitor sets' counts and misses (their drawer isn't exported)
const ACCURACY = Object.freeze([['plain', 7, 100], ['all', 11, 120], ['all', 5, 100]]);
const MONITORS = Object.freeze([[41, 240], [42, 240]]);
function lcg(seed) { let s = (seed >>> 0) || 1; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

export async function bpSets() {
  const m = await engineReader(), eng = await import(new URL('engine.mjs', R8).href);
  const desk = await import(new URL('desk_sequences.mjs', R8).href);
  const sets = {}, monitors = {};
  for (const [kind, seed, n] of ACCURACY) {
    const all = eng.displays(n, seed), set = kind === 'plain' ? all.map((d) => ({ values: d.values, opts: { seed: d.opts.seed } })) : all;
    sets[`accuracy-${kind}-${seed}`] = set.map((d) => { const pic = eng.display(d.values, d.opts), g = m.grey(pic.px, pic.w, pic.h); return pairs(m.readDisplay(g.px, g.w, g.h)); });
  }
  const r = lcg(77), pick = (lo, hi) => lo + Math.floor(r() * (hi - lo + 1)), desk300 = [];
  for (let i = 0; i < 300; i += 1) { // bpDisplays({n: 300, seed: 77})'s own screens, in its own order
    const sys = pick(95, 199), dia = pick(55, Math.min(125, sys - 20)), pulse = pick(48, 135);
    const screen = desk.bpScreen({ w: 260, h: 220, sys, dia, pulse, seed: 77 * 31 + i, noise: pick(4, 18), slant: pick(0, 8),
      blur: r() < 0.5, backlit: r() < 0.2, gradient: pick(0, 30), scale: 0.9 + 0.2 * r(), dx: pick(-6, 6), dy: pick(-4, 4),
      clock: r() < 0.6, marks: r() < 0.8 });
    desk300.push(pairs(m.readDisplay(Float32Array.from(screen.px), screen.w, screen.h)));
  }
  sets['desk-77'] = desk300;
  for (const [seed, n] of MONITORS) monitors[`monitors-${seed}`] = await eng.monitors({ n, seed });
  return { sets, monitors };
}

/** The v1 baseline, as recorded (tests/fixtures/r10/bp_v1.json). */
export function bpBaseline() { return JSON.parse(fs.readFileSync(BASELINE, 'utf8')); }

// ---- a thermometer's screen -------------------------------------------------------------------------------------------
// The part of the screen inside his corners: one reading in seven-segment digits with one decimal point (37.8, 101.3),
// its unit as segments (a degree square, then C or F, each a digit wide) or as a printed icon (a small ring and a letter,
// smaller than the digits), or none; letters instead of a number (Lo, Hi, Err); a memory and a battery icon; a grey LCD,
// a green or blue backlit one, or a red LED; ghost segments, slant, a tilt (+-8 degrees), glare spots, blur, the light
// (0.6..1.4), low contrast, noise, and a digit cut off at either edge. Drawn independently of the reader.
const LIT = Object.freeze({ 0: 'abcdef', 1: 'bc', 2: 'abdeg', 3: 'abcdg', 4: 'bcfg', 5: 'acdfg', 6: 'acdefg', 7: 'abc',
  8: 'abcdefg', 9: 'abcdfg', L: 'def', o: 'cdeg', H: 'bcefg', i: 'c', E: 'adefg', r: 'eg', C: 'adef', F: 'aefg',
  deg: 'abfg' });
const KINDS = Object.freeze({ // [background, segments] as RGB
  grey: [[196, 202, 188], [42, 46, 40]], green: [[128, 206, 118], [26, 52, 30]], blue: [[38, 84, 176], [226, 238, 255]],
  led: [[18, 10, 10], [246, 52, 36]] });
function segPolys(dw, dh, t, gp) { // each segment a convex polygon in the digit's own box (x right, y down)
  const hx = (yc) => [[t / 2 + gp, yc], [t + gp, yc - t / 2], [dw - t - gp, yc - t / 2], [dw - t / 2 - gp, yc],
    [dw - t - gp, yc + t / 2], [t + gp, yc + t / 2]];
  const vx = (xc, y0, y1) => [[xc, y0], [xc + t / 2, y0 + t / 2], [xc + t / 2, y1 - t / 2], [xc, y1],
    [xc - t / 2, y1 - t / 2], [xc - t / 2, y0 + t / 2]];
  return { a: hx(t / 2), g: hx(dh / 2), d: hx(dh - t / 2), f: vx(t / 2, t / 2 + gp, dh / 2 - gp / 2),
    b: vx(dw - t / 2, t / 2 + gp, dh / 2 - gp / 2), e: vx(t / 2, dh / 2 + gp / 2, dh - t / 2 - gp),
    c: vx(dw - t / 2, dh / 2 + gp / 2, dh - t / 2 - gp) };
}
function inside(poly, x, y) { // a convex polygon, either winding
  let sign = 0;
  for (let i = 0; i < poly.length; i += 1) {
    const [x0, y0] = poly[i], [x1, y1] = poly[(i + 1) % poly.length], c = (x1 - x0) * (y - y0) - (y1 - y0) * (x - x0);
    if (c !== 0) { if (sign && Math.sign(c) !== sign) return false; sign = Math.sign(c); }
  }
  return true;
}
const boxPoly = (x, y, w, h) => [[x, y], [x + w, y], [x + w, y + h], [x, y + h]];
function arcPolys(cx, cy, rx, ry, k, from, to, n) { // a thick elliptic arc (radii rx, ry; k thick; degrees, 0 = right,
  const out = [], step = (to - from) / n; //                    clockwise on screen) as quads
  const at = (inner, a) => [cx + (rx - (inner ? k : 0)) * Math.cos((a * Math.PI) / 180), cy + (ry - (inner ? k : 0)) * Math.sin((a * Math.PI) / 180)];
  for (let j = 0; j < n; j += 1) {
    const a0 = from + j * step, a1 = a0 + step;
    out.push([at(true, a0), at(false, a0), at(false, a1), at(true, a1)]);
  }
  return out;
}

/** One screen (options below; every one has a default) -> {w, h, px: RGBA, truth}. */
export function screen(opts) {
  const o = Object.assign({ text: '37.8', unit: 'C', unitStyle: 'segments', kind: 'grey', dh: 56, aspect: 0.55, pitch: 1.32,
    thick: 0.13, gap: 0.035, slant: 0.08, tilt: 0, ghost: 0, glare: [], blur: 0, light: 1, contrast: 1, noise: 3,
    memory: false, battery: false, cut: '', seed: 1, dot: 0.13 }, opts || {});
  const dh = o.dh, dw = dh * o.aspect, t = dh * o.thick, gp = Math.max(0.6, dh * o.gap);
  const pitch = Math.max(dw * o.pitch, dw + dh * o.dot + t); // a display with a point keeps room for it: clear of both digits
  const chars = [...o.text].filter((ch) => ch !== '.'), dotAfter = o.text.indexOf('.') - 1; // the digit the point follows
  const unitCells = o.unit && o.unitStyle === 'segments' ? 2 : 0, iconW = o.unit && o.unitStyle === 'icon' ? 0.75 * dw : 0;
  const W = Math.round(chars.length * pitch + unitCells * pitch + iconW + 0.5 * dh + 2 * 0.35 * dh);
  const H = Math.round(dh * 1.8), top = Math.round(dh * 0.47), left = Math.round(0.35 * dh + 0.25 * dh); // icons sit 0.16 dh above
  const polys = [], ghosts = [], P = segPolys(dw, dh, t, gp);
  const cx = W / 2, cy = H / 2, rad = (o.tilt * Math.PI) / 180, cs = Math.cos(rad), sn = Math.sin(rad);
  const place = (pts, x0, base) => pts.map(([x, y]) => { // slant about the baseline, then the tilt about the centre
    const sx = x0 + x + o.slant * (base - (top + y)), sy = top + y;
    return [cx + (sx - cx) * cs - (sy - cy) * sn, cy + (sx - cx) * sn + (sy - cy) * cs];
  });
  const glyph = (lit, x0) => Object.entries(P).forEach(([name, poly]) => (lit.includes(name) ? polys : ghosts).push(place(poly, x0, top + dh)));
  chars.forEach((ch, k) => glyph(LIT[ch], left + k * pitch));
  if (dotAfter >= 0) { // the decimal point: a square at the baseline in the gap after its digit, never touching a digit
    const s = dh * o.dot, x = left + dotAfter * pitch + dw + (pitch - dw - s) / 2;
    polys.push(place(boxPoly(x - left - dotAfter * pitch, dh - s, s, s), left + dotAfter * pitch, top + dh));
  }
  let x = left + chars.length * pitch;
  if (unitCells) { // the degree as a square of four segments, then C or F, each a digit wide (as on many thermometers)
    glyph(LIT.deg, x); glyph(LIT[o.unit], x + pitch); x += 2 * pitch;
  } else if (iconW) { // a printed icon: a small ring and the letter, top-aligned, about 60 % of a digit's height
    const ih = 0.6 * dh, r = 0.09 * dh, ix = x + 0.05 * dh;
    arcPolys(ix + r, r + 0.01 * dh, r, r, r * 0.55, 0, 360, 12).forEach((q) => polys.push(place(q, 0, top + dh)));
    const lx = ix + 2 * r + 0.06 * dh, lw = 0.62 * ih, st = 0.13 * ih;
    if (o.unit === 'C') arcPolys(lx + lw / 2, ih / 2, lw / 2, ih / 2, st, 40, 320, 16).forEach((q) => polys.push(place(q, 0, top + dh)));
    else [boxPoly(lx, 0, st, ih), boxPoly(lx, 0, lw, st), boxPoly(lx, ih * 0.45, lw * 0.8, st)].forEach((q) => polys.push(place(q, 0, top + dh)));
  }
  const icon = (x0, y0, s) => [boxPoly(x0, y0, s, s * 0.12), boxPoly(x0, y0 + s * 0.48, s, s * 0.12), boxPoly(x0, y0, s * 0.12, s * 0.6),
    boxPoly(x0 + s * 0.88, y0, s * 0.12, s * 0.6), boxPoly(x0 + s, y0 + s * 0.15, s * 0.12, s * 0.3)];
  if (o.battery) icon(W - 0.3 * dh - 0.5 * dh, -0.4 * dh, 0.4 * dh).forEach((q) => polys.push(place(q, 0, top + dh)));
  if (o.memory) [boxPoly(0.12 * dh, -0.38 * dh, 0.05 * dh, 0.22 * dh), boxPoly(0.32 * dh, -0.38 * dh, 0.05 * dh, 0.22 * dh),
    boxPoly(0.12 * dh, -0.38 * dh, 0.25 * dh, 0.05 * dh)].forEach((q) => polys.push(place(q, 0, top + dh)));
  const S = 3, cov = new Float32Array(W * S * H * S), ghostCov = new Float32Array(W * S * H * S);
  const raster = (poly, buf) => {
    const xs = poly.map((p) => p[0]), ys = poly.map((p) => p[1]);
    for (let y = Math.max(0, Math.floor(Math.min(...ys) * S)); y < Math.min(H * S, Math.ceil(Math.max(...ys) * S)); y += 1) {
      for (let xx = Math.max(0, Math.floor(Math.min(...xs) * S)); xx < Math.min(W * S, Math.ceil(Math.max(...xs) * S)); xx += 1) {
        if (inside(poly, (xx + 0.5) / S, (y + 0.5) / S)) buf[y * W * S + xx] = 1;
      }
    }
  };
  polys.forEach((p) => raster(p, cov));
  if (o.ghost > 0) ghosts.forEach((p) => raster(p, ghostCov));
  const r = rng(o.seed), [bg0, fg0] = KINDS[o.kind] || KINDS.grey;
  const fg = fg0.map((v, i) => bg0[i] + (v - bg0[i]) * o.contrast);
  let img = new Float32Array(W * H * 3);
  for (let y = 0; y < H; y += 1) for (let x2 = 0; x2 < W; x2 += 1) {
    let c = 0, g = 0;
    for (let j = 0; j < S; j += 1) for (let i = 0; i < S; i += 1) { const k = (y * S + j) * W * S + x2 * S + i; c += cov[k]; g += ghostCov[k]; }
    c /= S * S; g = (g / (S * S)) * o.ghost;
    const m = Math.min(1, c + g * (1 - c)), shade = 1 - 0.12 * (x2 / W);
    for (let k = 0; k < 3; k += 1) img[(y * W + x2) * 3 + k] = (bg0[k] + (fg[k] - bg0[k]) * m) * shade;
  }
  o.glare.forEach(([gx, gy, gr, gk]) => { // a bright spot: the screen's own light washed towards white
    for (let y = 0; y < H; y += 1) for (let x2 = 0; x2 < W; x2 += 1) {
      const d = Math.hypot(x2 - gx * W, y - gy * H) / (gr * H), a = gk * Math.max(0, 1 - d * d);
      if (a > 0) for (let k = 0; k < 3; k += 1) img[(y * W + x2) * 3 + k] += (250 - img[(y * W + x2) * 3 + k]) * a;
    }
  });
  for (let pass = 0; pass < Math.round(o.blur); pass += 1) {
    const next = new Float32Array(W * H * 3);
    for (let y = 0; y < H; y += 1) for (let x2 = 0; x2 < W; x2 += 1) for (let k = 0; k < 3; k += 1) {
      let s = 0, n = 0;
      for (let dy = -1; dy <= 1; dy += 1) for (let dx = -1; dx <= 1; dx += 1) {
        const yy = y + dy, xx = x2 + dx;
        if (yy >= 0 && xx >= 0 && yy < H && xx < W) { s += img[(yy * W + xx) * 3 + k]; n += 1; }
      }
      next[(y * W + x2) * 3 + k] = s / n;
    }
    img = next;
  }
  let x0 = 0, w = W; // a digit cut off by his corners: the picture starts (or ends) inside the first (or last) digit
  if (o.cut === 'left') { x0 = Math.round(left + (chars[0] === '1' ? dw - t / 2 : 0.45 * dw)); w = W - x0; } // through ink
  if (o.cut === 'right') w = Math.round(left + (chars.length - 1) * pitch + 0.5 * dw);
  const px = new Uint8ClampedArray(w * H * 4);
  for (let y = 0; y < H; y += 1) for (let x2 = 0; x2 < w; x2 += 1) {
    const s = ((y * W) + x2 + x0) * 3, d = (y * w + x2) * 4;
    for (let k = 0; k < 3; k += 1) px[d + k] = img[s + k] * o.light + (r() - 0.5) * 2 * o.noise;
    px[d + 3] = 255;
  }
  const digits = chars.filter((ch) => /[0-9]/.test(ch)).join(''), letters = digits.length !== chars.length;
  const dp = o.text.includes('.') ? o.text.length - 1 - o.text.indexOf('.') : 0;
  const truth = { text: o.text, value: letters ? null : Number(digits), dp, unit: o.unit, letters,
    readable: !letters && !o.cut && !o.covered };
  return { w, h: H, px, truth };
}

// ---- the reader on chosen screens (tests/test_r10_a_digits.py) -------------------------------------------------------
/** Each screen's options -> {truth, lines}: the engine's reader on the whole picture (as `digits` does inside his box). */
export async function readScreens(list) {
  const m = await engineReader();
  return list.map((o) => {
    const s = screen(o), g = m.grey(s.px, s.w, s.h);
    return { truth: s.truth, lines: m.readDisplay(g.px, g.w, g.h) };
  });
}
/** The engine's own CHECKS.digits on what the reader gives (tests/fixtures/r10/core.mjs: the real port core). */
export async function linesPassTheCore(list) {
  const core = await import(new URL('core.mjs', import.meta.url).href);
  const got = await readScreens(list);
  return core.digitsChecks(got.map((x) => ({ lines: x.lines })));
}

// ---- console-coach-thermo.js, the use case, behind a stand-in for JarvisVision.use ----------------------------------------
const LOADED = new Map();
async function useCase(file) { // `file`: an absolute path to another copy (the eval's broken-on-purpose controls)
  const href = file ? new URL(`file://${file}`).href : new URL('console-coach-thermo.js', STATIC).href;
  if (LOADED.has(href)) return LOADED.get(href);
  const got = [];
  globalThis.JarvisVision = Object.freeze({ use: (u) => { got.push(u); return true; } });
  try { await import(href); } finally { delete globalThis.JarvisVision; }
  if (got.length !== 1) throw new Error(`${href} registered ${got.length} use cases`);
  LOADED.set(href, got[0]);
  return got[0];
}
const plainOut = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));
/** What the use case shows and keeps for one photo's Results: the digits lines (and quality), its setup, the engine's
 *  `at` seconds (the photo's), as the still() driver tells it -> {id, tasks, view, tally}. */
export async function propose(lines, setup, o) {
  const uc = await useCase(o && o.module), at = (o && o.at) || 1764750000;
  const res = (task, ok, data) => Object.freeze({ task, v: task === 'digits' ? 2 : 1, at, ms: 40, device: 'phone', ok, data,
    quality: { light: 0.7, sharp: 0.5 }, aspect: 1.5, setup });
  let state = uc.onResult(res('digits', lines !== null, lines === null ? {} : { lines }), undefined);
  state = uc.onResult(res('quality', true, { light: 0.7, sharp: 0.5 }), state);
  return plainOut({ id: uc.id, tasks: uc.tasks, ...uc.summary(state) });
}
/** summary() before any Result, and after Results it ignores. */
export async function empty() {
  const uc = await useCase();
  return plainOut({ none: uc.summary(undefined), other: uc.summary(uc.onResult({ task: 'pose', ok: true, data: {}, at: 1 }, undefined)) });
}

// ---- the sets (seeds from seeds.mjs: tuning and held-out KEPT APART) ------------------------------------------------------
// The 'thermo' block of 400 seeds per split: the release's 20 plain screens from its first 40, the 200 harder ones from
// the next 300, the screens to refuse from its last 60 (letters, a cut-off digit, a glare spot over a digit).
const SLICES = Object.freeze({ plain: [0, 40], hard: [40, 340], refuse: [340, 400] });
const pick = (r, list) => list[Math.floor(r() * list.length)];
const within = (r, lo, hi) => lo + r() * (hi - lo);
function reading(r, unit) { // a made-up body temperature, one decimal, in the screen's unit: mostly 35.5 to 40.5 C
  const c = r() < 0.85 ? within(r, 35.5, 40.5) : within(r, 32.5, 42.5); // (95.9 to 104.9 F), a few further out
  const v = unit === 'F' ? Math.round((c * 9 / 5 + 32) * 10) : Math.round(c * 10);
  return `${Math.floor(v / 10)}.${v % 10}`;
}
// what makes a screen harder (plan 8): each harder screen has one or two of these, the rest as on a plain screen
const HARDER = Object.freeze({
  glare: (r) => ({ glare: [[within(r, 0.1, 0.9), within(r, 0.2, 0.8), within(r, 0.15, 0.3), within(r, 0.3, 0.6)]] }),
  tilt: (r) => ({ tilt: (r() < 0.5 ? -1 : 1) * within(r, 3, 8) }),
  blur: (r) => ({ blur: pick(r, [1, 2]) }),
  light: (r) => ({ light: r() < 0.5 ? within(r, 0.6, 0.8) : within(r, 1.2, 1.4) }),
  contrast: (r) => ({ contrast: within(r, 0.45, 0.7) }),
  ghost: (r) => ({ ghost: within(r, 0.03, 0.1) }),
  noise: (r) => ({ noise: within(r, 8, 12) }),
});
function optionsOf(kind, seed) {
  const r = rng(seed * 7919 + 17), unit = r() < 0.3 ? 'F' : 'C';
  if (kind === 'plain') {
    return { seed, text: reading(r, unit), unit, unitStyle: r() < 0.6 ? 'segments' : 'icon', kind: pick(r, ['grey', 'grey', 'green']),
      dh: within(r, 44, 64), slant: within(r, 0, 0.12), tilt: within(r, -2, 2), noise: within(r, 2, 5), light: within(r, 0.9, 1.1) };
  }
  const base = { seed, unit, kind: pick(r, ['grey', 'grey', 'green', 'blue', 'led']), dh: within(r, 36, 70), aspect: within(r, 0.5, 0.6),
    pitch: within(r, 1.25, 1.45), thick: within(r, 0.1, 0.16), slant: r() < 0.3 ? 0 : within(r, 0.02, 0.18), tilt: within(r, -2, 2),
    light: within(r, 0.9, 1.1), noise: within(r, 2, 5), dot: within(r, 0.09, 0.17), memory: r() < 0.3, battery: r() < 0.3 };
  base.unitStyle = unit === 'C' && r() < 0.15 ? 'none' : (r() < 0.55 ? 'segments' : 'icon');
  if (base.unitStyle === 'none') base.unit = '';
  if (kind === 'hard') {
    const names = Object.keys(HARDER), first = pick(r, names), second = r() < 0.5 ? pick(r, names.filter((x) => x !== first)) : '';
    const why = [first, second].filter(Boolean);
    return Object.assign({ ...base, text: reading(r, unit), harder: why }, ...why.map((x) => HARDER[x](r)));
  }
  const how = pick(r, ['letters', 'cut', 'covered']);
  if (how === 'letters') return { ...base, text: pick(r, ['Lo', 'Hi', 'Err']), unit: '', unitStyle: 'none' };
  if (how === 'cut') return { ...base, text: reading(r, unit), cut: pick(r, ['left', 'right']) };
  const text = reading(r, unit), digits = text.replace('.', '').length, at = Math.floor(r() * digits);
  const x = (0.6 + (at + 0.5) * 1.32) / (digits * 1.32 + 1.6 + (base.unitStyle === 'segments' ? 2.64 : 0.75));
  return { ...base, text, covered: true, glare: [[x, 0.5, 0.42, 0.97]] }; // a lamp's glare over one digit
}
/** n screens' options of one set and split, with each one's truth (no picture: the reader draws it). */
export function screens(kind, split, n) {
  const [from, to] = SLICES[kind], all = seeds('thermo', split, 400).slice(from, to);
  if (!(n >= 1 && n <= all.length)) throw new Error(`1 to ${all.length} ${kind} screens`);
  return all.slice(0, n).map((seed) => { const o = optionsOf(kind, seed); return { o, split: splitOf(seed), truth: screen({ ...o, noise: 0 }).truth }; });
}
/** A set through the engine's reader (or another copy of it: `reader`, a path) and the use case (or a copy: `module`),
 *  his unit `unit`, the person's age group and the NHS rows `bands` -> one row a screen: truth, lines, view, tally. */
export async function readSet(input) {
  const i = Object.assign({ kind: 'plain', split: 'tuning', n: 20, unit: 'C', age: 'adult', bands: [] }, input || {});
  const m = await engineReader(i.reader), out = [];
  for (const { o: o0, truth, split } of screens(i.kind, i.split, i.n)) {
    const o = { ...o0, ...(i.change || {}) }, s = screen(o), g = m.grey(s.px, s.w, s.h), lines = m.readDisplay(g.px, g.w, g.h);
    const shown = await propose(lines, { box: { x: 0, y: 0, w: 1, h: 1 }, unit: i.unit, age_group: i.age, bands: i.bands }, { module: i.module });
    out.push({ seed: o.seed, split, truth: { ...truth, readable: truth.readable && !o.covered }, lines, view: shown.view, tally: shown.tally });
  }
  return out;
}
