// tests/fixtures/r9/measures.mjs -- R9 builder C (docs/plans/r9-kitchen.md 2.1 rows 250, 252, 255, 256, 258; 4.2, 4.6;
// section 8): the measure task and the measure coaches on synthetic photos, in Node, for tests/test_r9_c_measure.py,
// tests/test_r9_c_coaches.py and evals/r9/measures.py (through tests/r9_fakes.run_node). Every photo here is drawn from
// numbers (RGBA arrays shaped like getImageData's), never a real picture. ASCII only.
//   photo(spec) -> {width, height, truth}                 what a spec draws (the pixels stay here)
//   measureData(steps, base?) -> [{data, truth}]           the REAL measure body (console-vision-r9.js measureOf) per
//                                                          step {photo: spec, setup}
//   runOnce(spec, setup) -> {data, quality} | {error}      runMeasure through a stand-in kit (sized, look, qualityOf)
//   stillRun({use, file, tasks, steps, base?}) -> [{view, tally, errors, truth, told}]
//                                                          the REAL port core (console-vision.js in a vm with a stand-in
//                                                          canvas), the REAL measure body and the REAL use-case module:
//                                                          JarvisVision.still(tasks, photo, {uses: [use], setup}) per step
//                                                          {photo, setup, t (seconds after the first)}, then tally(use)
//   gasket(name, ...args), gasketAt(base, name, ...args)   a call into the seal's PURE module; gasketAll(base, list)
//                                                          its result() of each test in the list
// `base` (a directory path) loads console-vision-r9.js, the use-case module and the seal's module from elsewhere: the
// eval's negative controls run changed copies.
// Photo specs (480 x 360 unless w/h are given; every one takes noise (default 4), seed, dim (0..1, the light kept),
// blur (a 2-D box radius in pixels) and warm (> 0 yellower light, < 0 bluer; the brightest channel kept, nothing clipped)):
//   {kind: 'plain', rgb}                                   one colour
//   {kind: 'stripes', parts: [[rgb, share]...]}            vertical stripes, left to right
//   {kind: 'bottle', level, tilt, colour, glass, box}      images.mjs liquid(): a container filled to `level`
//   {kind: 'fruit', rgb, spots, spot}                      the fruit fills FRUIT_BOX, round dark spots cover `spots`
//                                                          of it, a white paper strip in PAPER_BOX (truth.spots)
//   {kind: 'bunch', area, kept, leaves: [rgb...], board}   leaves (ellipses) on a board in BOARD_BOX covering `area`
//                                                          of it; with `kept` < 1 only the first leaves that cover that
//                                                          share stay (truth.area: counted, painted pixels)
//   {kind: 'cut', rgb}                                     a cut fruit's face in CUT_BOX and the paper strip
import fs from 'node:fs';
import vm from 'node:vm';
import { rng } from './dishes.mjs';
import { image, fill, liquid, noise, labOf } from './images.mjs';

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);
const AT = 1764570600; // 1 Dec 2026, 06:30 UTC
export const W = 480, H = 360;
export const FRUIT_BOX = Object.freeze({ x: 0.05, y: 0.1, w: 0.6, h: 0.8 });
export const PAPER_BOX = Object.freeze({ x: 0.75, y: 0.15, w: 0.2, h: 0.7 });
export const BOARD_BOX = Object.freeze({ x: 0.08, y: 0.08, w: 0.84, h: 0.84 });
export const CUT_BOX = Object.freeze({ x: 0.1, y: 0.2, w: 0.5, h: 0.6 });
export const BOTTLE_BOX = Object.freeze({ x: 0.3, y: 0.1, w: 0.4, h: 0.8 });
const BACK = [90, 90, 95], PAPER = [244, 244, 244], SPOT = [62, 42, 22]; // a white reference is neutral white
let loads = 0;

const clip = (v) => Math.max(0, Math.min(255, Math.round(v)));
const copy = (img) => ({ width: img.width, height: img.height, data: new Uint8ClampedArray(img.data) });
const dirOf = (base) => (base ? new URL(`file://${base.replace(/\/?$/, '/')}`) : STATIC);
const fresh = (file, base) => new URL(`${file}?c=${loads++}`, dirOf(base)).href;

// ---- drawing -------------------------------------------------------------------------------------------------------
function blur2(img, radius) { // a 2-D box blur (images.mjs's blur is horizontal only)
  const k = Math.max(1, radius | 0), { width: w, height: h } = img;
  const pass = (src, dx, dy) => {
    const out = copy(src);
    for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) for (let c = 0; c < 3; c += 1) {
      let sum = 0, n = 0;
      for (let d = -k; d <= k; d += 1) {
        const xx = x + d * dx, yy = y + d * dy;
        if (xx >= 0 && xx < w && yy >= 0 && yy < h) { sum += src.data[(yy * w + xx) * 4 + c]; n += 1; }
      }
      out.data[(y * w + x) * 4 + c] = clip(sum / n);
    }
    return out;
  };
  return pass(pass(img, 1, 0), 0, 1);
}
function tint(img, warm) { // warm > 0 yellower, < 0 bluer, the brightest channel kept (a camera's exposure clips nothing)
  const out = copy(img), k = Math.abs(warm), gains = warm > 0 ? [1, 1 - k / 2, 1 - k] : [1 - k, 1 - k / 2, 1];
  for (let i = 0; i < out.data.length; i += 4) for (let c = 0; c < 3; c += 1) out.data[i + c] = clip(out.data[i + c] * gains[c]);
  return out;
}
function dim(img, kept) {
  const out = copy(img);
  for (let i = 0; i < out.data.length; i += 4) for (let c = 0; c < 3; c += 1) out.data[i + c] = clip(out.data[i + c] * kept);
  return out;
}
function disc(img, cx, cy, r, rgb, mask) { // in place on a NEW image the caller made; marks `mask` when given
  const { width: w, height: h } = img;
  for (let y = Math.max(0, Math.floor(cy - r)); y < Math.min(h, Math.ceil(cy + r)); y += 1) {
    for (let x = Math.max(0, Math.floor(cx - r)); x < Math.min(w, Math.ceil(cx + r)); x += 1) {
      if ((x - cx) * (x - cx) + (y - cy) * (y - cy) > r * r) continue;
      const i = (y * w + x) * 4;
      img.data[i] = rgb[0]; img.data[i + 1] = rgb[1]; img.data[i + 2] = rgb[2];
      if (mask) mask[y * w + x] = 1;
    }
  }
}
function ellipse(img, e, rgb, mask) {
  const { width: w, height: h } = img, c = Math.cos(e.t), s = Math.sin(e.t), r = Math.max(e.rx, e.ry);
  for (let y = Math.max(0, Math.floor(e.y - r)); y < Math.min(h, Math.ceil(e.y + r)); y += 1) {
    for (let x = Math.max(0, Math.floor(e.x - r)); x < Math.min(w, Math.ceil(e.x + r)); x += 1) {
      const u = ((x - e.x) * c + (y - e.y) * s) / e.rx, v = (-(x - e.x) * s + (y - e.y) * c) / e.ry;
      if (u * u + v * v > 1) continue;
      const i = (y * w + x) * 4;
      img.data[i] = rgb[0]; img.data[i + 1] = rgb[1]; img.data[i + 2] = rgb[2];
      mask[y * w + x] = 1;
    }
  }
}
const px = (b, w, h) => ({ x0: Math.floor(b.x * w), y0: Math.floor(b.y * h), x1: Math.ceil((b.x + b.w) * w), y1: Math.ceil((b.y + b.h) * h) });
function shareIn(mask, b, w, h) {
  const r = px(b, w, h);
  let n = 0, on = 0;
  for (let y = r.y0; y < r.y1; y += 1) for (let x = r.x0; x < r.x1; x += 1) { n += 1; on += mask[y * w + x]; }
  return n ? on / n : 0;
}

function fruitPhoto(o, w, h) {
  let img = fill(fill(image(w, h, BACK), FRUIT_BOX, o.rgb), PAPER_BOX, PAPER);
  const mask = new Uint8Array(w * h), r = rng(o.seed || 3), b = px(FRUIT_BOX, w, h), want = o.spots || 0;
  img = copy(img);
  for (let tries = 0; tries < 4000 && shareIn(mask, FRUIT_BOX, w, h) < want; tries += 1) {
    disc(img, b.x0 + r() * (b.x1 - b.x0), b.y0 + r() * (b.y1 - b.y0), 2 + r() * 4, o.spot || SPOT, mask);
  }
  return { img, truth: { spots: shareIn(mask, FRUIT_BOX, w, h) } };
}
function leavesOf(o, w, h) { // ellipses in the board's middle until they cover o.area of the board box
  const r = rng(o.seed || 5), b = px(BOARD_BOX, w, h), mask = new Uint8Array(w * h), out = [], img = image(w, h, [0, 0, 0]);
  const cx = (b.x0 + b.x1) / 2, cy = (b.y0 + b.y1) / 2, sx = (b.x1 - b.x0) * 0.3, sy = (b.y1 - b.y0) * 0.3;
  for (let tries = 0; tries < 3000 && shareIn(mask, BOARD_BOX, w, h) < o.area; tries += 1) {
    const e = { x: cx + (r() * 2 - 1) * sx, y: cy + (r() * 2 - 1) * sy, rx: 10 + r() * 16, ry: 5 + r() * 8, t: r() * Math.PI };
    ellipse(img, e, [1, 1, 1], mask);
    out.push(e);
  }
  return out;
}
function bunchPhoto(o, w, h) { // the first leaves that cover `kept` of the whole bunch stay (the rest were trimmed)
  const colours = o.leaves && o.leaves.length ? o.leaves : [[40, 140, 50]], board = o.board || [200, 170, 120];
  const all = leavesOf(o, w, h), scratch = image(w, h, [0, 0, 0]), seen = new Uint8Array(w * h), cum = [];
  all.forEach((e) => { ellipse(scratch, e, [1, 1, 1], seen); cum.push(shareIn(seen, BOARD_BOX, w, h)); });
  const full = cum.length ? cum[cum.length - 1] : 0, goal = full * (o.kept === undefined ? 1 : o.kept);
  const at = cum.findIndex((a) => a >= goal - 1e-9), n = at < 0 ? all.length : at + 1;
  const mask = new Uint8Array(w * h), img = copy(fill(image(w, h, [150, 150, 155]), BOARD_BOX, board));
  all.slice(0, n).forEach((e, i) => ellipse(img, e, colours[i % colours.length], mask));
  return { img, truth: { area: shareIn(mask, BOARD_BOX, w, h), full } };
}

export function photo(spec) {
  const o = Object.assign({ noise: 4, seed: 7 }, spec || {}), w = o.w || W, h = o.h || H;
  let drawn;
  if (o.kind === 'plain') drawn = { img: image(w, h, o.rgb), truth: { lab: labOf(o.rgb) } };
  else if (o.kind === 'stripes') {
    let img = image(w, h, o.parts[0][0]), x = 0;
    o.parts.forEach(([rgb, share]) => { img = fill(img, { x, y: 0, w: share, h: 1 }, rgb); x += share; });
    drawn = { img, truth: {} };
  } else if (o.kind === 'bottle') {
    const given = Object.fromEntries(['colour', 'glass'].filter((k) => o[k]).map((k) => [k, o[k]]));
    drawn = { img: liquid(w, h, Object.assign({ level: o.level, box: o.box || BOTTLE_BOX, tilt: o.tilt || 0 }, given)),
      truth: { level: o.level } };
  } else if (o.kind === 'fruit') drawn = fruitPhoto(o, w, h);
  else if (o.kind === 'bunch') drawn = bunchPhoto(o, w, h);
  else if (o.kind === 'cut') {
    drawn = { img: fill(fill(image(w, h, BACK), CUT_BOX, o.rgb), PAPER_BOX, PAPER), truth: { lab: labOf(o.rgb) } };
  } else throw new Error(`no such photo: ${o.kind}`);
  let img = drawn.img;
  if (o.warm) img = tint(img, o.warm);
  if (o.dim !== undefined) img = dim(img, o.dim);
  if (o.blur) img = blur2(img, o.blur);
  if (o.noise) img = noise(img, o.noise, o.seed);
  return { img, truth: drawn.truth };
}

// ---- the measure body, directly and through a stand-in kit ---------------------------------------------------------
async function measureModule(base) { return import(fresh('console-vision-r9.js', base)); }

export async function measureData(steps, base) {
  const M = await measureModule(base);
  return steps.map((st) => {
    const { img, truth } = photo(st.photo);
    return { data: M.measureOf(img, st.setup || {}, st.setup && st.setup.box), truth };
  });
}

function scaledCopy(img, w, h) { // an area average, as a browser's drawImage roughly does
  if (w === img.width && h === img.height) return new Uint8ClampedArray(img.data);
  const out = new Uint8ClampedArray(w * h * 4), kx = img.width / w, ky = img.height / h;
  for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) {
    const x0 = Math.floor(x * kx), x1 = Math.max(x0 + 1, Math.floor((x + 1) * kx));
    const y0 = Math.floor(y * ky), y1 = Math.max(y0 + 1, Math.floor((y + 1) * ky));
    const sum = [0, 0, 0, 0];
    let n = 0;
    for (let yy = y0; yy < Math.min(img.height, y1); yy += 1) for (let xx = x0; xx < Math.min(img.width, x1); xx += 1) {
      for (let c = 0; c < 4; c += 1) sum[c] += img.data[(yy * img.width + xx) * 4 + c];
      n += 1;
    }
    for (let c = 0; c < 4; c += 1) out[(y * w + x) * 4 + c] = Math.round(sum[c] / Math.max(1, n));
  }
  return out;
}

export async function runOnce(spec, setup, box) {
  const M = await measureModule();
  const { img } = photo(spec);
  const kit = Object.freeze({
    NOT_INSTALLED: 'not installed', NO_PICTURE: 'There is no picture to look at.',
    look: async (frame, fn) => fn({ img: frame, w: frame.width, h: frame.height, pads: [] }),
    qualityOf: () => ({ light: 0.5, sharp: 0.3 }),
    sized: (src, w, h) => scaledCopy(src.img, w, h),
    clamp: (v, lo, hi) => Math.min(hi, Math.max(lo, v)),
  });
  try {
    await M.loadMeasure(kit);
    return await M.runMeasure(img, { setup, box }, kit);
  } catch (e) { return { error: String(e && e.message) }; } // what the engine would say through onError
}

// ---- the REAL port core in a vm, with a stand-in canvas -------------------------------------------------------------
function canvas() {
  const c = { width: 0, height: 0, buf: null };
  const ctx = {
    drawImage(img, x, y, w, h) { c.buf = scaledCopy(img, w, h); },
    getImageData(x, y, w, h) { return { width: w, height: h, data: c.buf || new Uint8ClampedArray(w * h * 4) }; },
  };
  c.getContext = () => ctx;
  return c;
}
async function engine(base) {
  const clock = { t: AT };
  const ctx = { navigator: { userAgent: 'Android' }, console, performance: { now: () => 0 }, addEventListener: () => {},
    setTimeout, clearTimeout, document: { createElement: () => canvas(), head: { append() {} } }, __clock: clock };
  ctx.window = ctx;
  vm.createContext(ctx);
  vm.runInContext(fs.readFileSync(new URL('console-vision.js', STATIC), 'utf8'), ctx, { filename: 'console-vision.js' });
  vm.runInContext('Date.now = () => __clock.t * 1000;', ctx);
  ctx.__r9 = await measureModule(base); // the engine's own import() needs a module loader a vm lacks: hand it over
  vm.runInContext('R9 = __r9; r9Load = Promise.resolve(__r9);', ctx);
  return { V: ctx.JarvisVision, clock };
}

export async function stillRun(o) {
  const { V, clock } = await engine(o.base);
  globalThis.JarvisVision = V;
  try { await import(fresh(o.file, o.base)); } finally { delete globalThis.JarvisVision; }
  const out = [];
  for (const st of o.steps) {
    if (st.reset) V.reset(o.use);
    clock.t = AT + (st.t || 0);
    const { img, truth } = photo(st.photo);
    const errors = [];
    await V.still(o.tasks, img, { uses: [o.use], setup: st.setup, onError: (e) => errors.push(String(e && e.message)) });
    const got = V.tally(o.use);
    out.push(JSON.parse(JSON.stringify({ view: got.view, tally: got.tally, errors, truth })));
  }
  return out;
}

// ---- the seal's pure module ------------------------------------------------------------------------------------------
export async function gasket(name, ...args) { return gasketAt(null, name, ...args); }
export async function gasketAt(base, name, ...args) {
  const G = await import(fresh('console-coach-gasket.js', base));
  const v = G[name];
  const out = typeof v === 'function' ? v(...args) : v;
  return JSON.parse(JSON.stringify(out === undefined ? null : out));
}
export async function gasketAll(base, list) { // result() of each test in one call
  const G = await import(fresh('console-coach-gasket.js', base));
  return JSON.parse(JSON.stringify(list.map((sides) => G.result(sides))));
}
export async function gasketFrozen() { // its lists and answers are frozen (immutable data)
  const G = await import(fresh('console-coach-gasket.js'));
  const r = G.result({ top: 'firm', bottom: 'loose', hinge: 'falls', handle: 'firm' });
  return { sides: Object.isFrozen(G.SIDES), results: Object.isFrozen(G.RESULTS), result: Object.isFrozen(r),
    trend: Object.isFrozen(G.trend([r, r])) };
}
