// tests/fixtures/r10/skin.mjs -- R10 builder C, row 265 (docs/plans/r10-care.md v10.0.1 sections 4.6, 8, D11): made-up
// skin photos and the Care pane's part of the skin check, run through the REAL port core (console-vision.js in a vm
// with a stand-in canvas), the REAL measure body (console-vision-r9.js) and the REAL use-case module
// (console-coach-skin.js). Never a real picture, a real person or a real body: a flat field of one of the six made-up
// skin tones (seeds.mjs SKIN_TONES) with a little texture and shading, a red disc for the stoma, a redder halo around
// it 1.2 to 2.5 times its radius, uneven by direction, faint or strong (or none at all), with or without a plain white
// paper, sometimes blurred. ASCII only; Node, no package; CI only.
//   engine({base, pose}) -> {V, clock, reset}   the REAL core in a vm (shared with faces.mjs and parts.mjs): `base`
//                                                 loads console-vision-r9.js and the use-case modules from elsewhere (an
//                                                 eval's broken-on-purpose copies); `pose(frame)` stands in for MediaPipe
//                                                 (pose is the one task Node can't run), every other task is the core's
//   load(V, file, base)                           imports one use-case module against that core
//   skinPhoto(seed) -> {img, truth}               truth: {tone, reach: [8 radii], change (Delta E), white, blur, none}
//   boxOf(taps, aspect, d, k)                     the pane's small area for direction d, distance step k (D's formula,
//                                                 written here on its own so the module's check of it is a real check)
//   skinRun({split, n, from?, base?, plant?}) -> [{seed, tone, truth, view, tally, errors}]
//                                                 n photos from one split, each measured as the pane would: 80 still()
//                                                 calls, then JarvisVision.tally('skin'); `plant` adds a key to every
//                                                 tally (an eval's control: a point in a tally)
import fs from 'node:fs';
import vm from 'node:vm';
import { labToRgb, rng, seeds, splitOf, SKIN_TONES } from './seeds.mjs';

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);
const AT = 1764743400; // 3 Dec 2026, 06:30 UTC
export const W = 400, H = 300;
export const PAPER_BOX = Object.freeze({ x: 0.02, y: 0.02, w: 0.12, h: 0.12 });
const PAPER = [244, 244, 242], STOMA = [42, 48, 28], HALO_DIR = [-0.3, 0.92, 0.25];
const DIRS = 8, STEPS = 10, FIRST = 1.1, STEP = 0.2, SIDE = 0.15;
let loads = 0;

// ---- the REAL core in a vm (R9's harness, with a stand-in for pose) --------------------------------------------------
const clip = (v) => Math.max(0, Math.min(255, Math.round(v)));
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
function canvas() {
  const c = { width: 0, height: 0, buf: null };
  const ctx = {
    drawImage(img, x, y, w, h) { c.buf = scaledCopy(img, w, h); },
    getImageData(x, y, w, h) { return { width: w, height: h, data: c.buf || new Uint8ClampedArray(w * h * 4) }; },
  };
  c.getContext = () => ctx;
  return c;
}
const dirOf = (base) => (base ? new URL(`file://${base.replace(/\/?$/, '/')}`) : STATIC);
const fresh = (file, base) => new URL(`${file}?r10c=${loads++}`, dirOf(base)).href;
const POSE_LINE = '[textTask, codeTask, objectsTask, poseTask, qualityTask].forEach((t) => register(t));';

export async function engine(o) {
  const opts = o || {}, clock = { t: AT };
  const ctx = { navigator: { userAgent: 'Android' }, console, performance: { now: () => 0 }, addEventListener: () => {},
    setTimeout, clearTimeout, document: { createElement: () => canvas(), head: { append() {} } }, __clock: clock,
    __pose: (frame) => ({ data: { points: opts.pose ? opts.pose(frame) : [] }, aspect: frame.width / frame.height }) };
  ctx.window = ctx;
  vm.createContext(ctx);
  const src = fs.readFileSync(new URL('console-vision.js', STATIC), 'utf8');
  if (!src.includes(POSE_LINE)) throw new Error('the port core changed shape: update skin.mjs');
  // pose is MediaPipe's (no Node build): its run is a stand-in; its id, input, check and every other task are the core's
  const cut = src.replace(POSE_LINE, 'poseTask.load = async () => {}; poseTask.run = async (f) => __pose(f);\n' + POSE_LINE);
  vm.runInContext(cut, ctx, { filename: 'console-vision.js' });
  vm.runInContext('Date.now = () => Math.round(__clock.t * 1000);', ctx);
  ctx.__r9 = await import(fresh('console-vision-r9.js', opts.base)); // the core's own import() needs a loader a vm lacks
  vm.runInContext('R9 = __r9; r9Load = Promise.resolve(__r9);', ctx);
  return { V: ctx.JarvisVision, clock };
}

export async function load(V, file, base, edit) { // edit (R10 I1): a changed copy of the module's source, e.g. the gate's LIVE
  globalThis.JarvisVision = V;
  try {
    if (typeof edit !== 'function') { await import(fresh(file, base)); return; }
    const src = fs.readFileSync(new URL(file, dirOf(base)), 'utf8'), changed = edit(src);
    if (changed === src) throw new Error('the edit changed nothing: update the fixture');
    await import('data:text/javascript;charset=utf-8,' + encodeURIComponent(changed));
  } finally { delete globalThis.JarvisVision; }
}

// ---- drawing ---------------------------------------------------------------------------------------------------------
function image(w, h, rgb) {
  const data = new Uint8ClampedArray(w * h * 4);
  for (let i = 0; i < data.length; i += 4) { data[i] = rgb[0]; data[i + 1] = rgb[1]; data[i + 2] = rgb[2]; data[i + 3] = 255; }
  return { width: w, height: h, data };
}
function boxBlur(img, k) {
  const { width: w, height: h } = img;
  const pass = (src, dx, dy) => {
    const out = new Uint8ClampedArray(src);
    for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) for (let c = 0; c < 3; c += 1) {
      let sum = 0, n = 0;
      for (let d = -k; d <= k; d += 1) {
        const xx = x + d * dx, yy = y + d * dy;
        if (xx >= 0 && xx < w && yy >= 0 && yy < h) { sum += src[(yy * w + xx) * 4 + c]; n += 1; }
      }
      out[(y * w + x) * 4 + c] = clip(sum / n);
    }
    return out;
  };
  return { width: w, height: h, data: pass(pass(img.data, 1, 0), 0, 1) };
}
// sRGB (D65) -> Lab, the measure body's own arithmetic (so the truth is what a perfect measure would read)
const lin = (c) => { const v = c / 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; };
const f = (t) => (t > 216 / 24389 ? Math.cbrt(t) : (t * 24389 / 27 + 16) / 116);
export function labOfRgb(rgb) {
  const [r, g, b] = rgb.map(lin);
  const x = f((0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047), y = f(0.2126 * r + 0.7152 * g + 0.0722 * b);
  const z = f((0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883);
  return [116 * y - 16, 500 * (x - y), 200 * (y - z)];
}
const dE = (p, q) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]);
const lerp = (a, b, t) => a + (b - a) * t;

/** One made-up photo: the tone, the stoma, the halo (reach per direction), the paper, the light. */
export function skinPhoto(seed) {
  const r = rng(seed), tone = seed % 6, skin = SKIN_TONES[tone];
  const none = r() < 0.1, strong = r() < 0.5, s = strong ? lerp(12, 22, r()) : lerp(7, 9.5, r()); // none: no change
  const halo = skin.map((v, i) => v + s * HALO_DIR[i]);
  const skinRgb = labToRgb(skin), haloRgb = labToRgb(halo), stomaRgb = labToRgb(STOMA);
  const anchors = Array.from({ length: DIRS }, () => lerp(1.2, 2.5, r())), phase = r() * 45;
  const reachAt = (deg) => { // the halo's reach at an angle (0 up, clockwise), in radii, linear between the anchors
    const u = (((deg - phase) % 360) + 360) % 360 / 45, i = Math.floor(u) % DIRS;
    return lerp(anchors[i], anchors[(i + 1) % DIRS], u - Math.floor(u));
  };
  const rad = lerp(28, 40, r()), cx = lerp(170, 230, r()), cy = lerp(135, 165, r());
  const white = r() < 0.75, b = r(), blur = b < 0.08 ? 3 : b < 0.33 ? 1 : 0;
  const k = white ? lerp(0.65, 1.04, r()) : 1, warm = white ? lerp(-0.12, 0.12, r()) : 0;
  const gains = warm > 0 ? [1, 1 - warm / 2, 1 - warm] : [1 + warm, 1 + warm / 2, 1];
  const shade = lerp(-0.03, 0.03, r()), grain = 4 + r() * 2;
  let img = image(W, H, skinRgb);
  const d = img.data;
  for (let y = 0; y < H; y += 1) for (let x = 0; x < W; x += 1) {
    const i = (y * W + x) * 4, dx = x + 0.5 - cx, dy = y + 0.5 - cy, rho = Math.hypot(dx, dy) / rad;
    const deg = ((Math.atan2(dy, dx) * 180) / Math.PI + 90 + 360) % 360;
    let rgb = skinRgb;
    if (rho <= 1) rgb = stomaRgb;
    else if (!none && rho <= reachAt(deg)) rgb = haloRgb;
    const px = PAPER_BOX.x * W, py = PAPER_BOX.y * H;
    if (white && x >= px && x < px + PAPER_BOX.w * W && y >= py && y < py + PAPER_BOX.h * H) rgb = PAPER;
    const light = k * (1 + shade * (x / W - 0.5) * 2);
    for (let c = 0; c < 3; c += 1) d[i + c] = clip(rgb[c] * light * gains[c] + (r() - 0.5) * 2 * grain);
  }
  if (blur) img = boxBlur(img, blur);
  const reach = Array.from({ length: DIRS }, (_, j) => (none ? 1 : reachAt(j * 45)));
  return { img, truth: { tone, reach, change: none ? 0 : dE(labOfRgb(haloRgb), labOfRgb(skinRgb)), white, blur, strong, none,
    centre: { x: cx / W, y: cy / H }, radius: rad / H } };
}

// ---- the pane's part: the taps and the 80 small areas ------------------------------------------------------------------
export function boxOf(taps, aspect, d, k) {
  const r = Math.hypot((taps.edge.x - taps.centre.x) * aspect, taps.edge.y - taps.centre.y);
  const t = ((d * 45 - 90) * Math.PI) / 180, rho = FIRST + STEP * k, s = SIDE * r;
  const x = taps.centre.x + (rho * r * Math.cos(t)) / aspect, y = taps.centre.y + rho * r * Math.sin(t);
  return { x: x - s / aspect / 2, y: y - s / 2, w: s / aspect, h: s };
}
function tapsFor(truth, r) { // his two taps: a little off the centre and the edge, as a finger is
  const a = W / H, jit = () => (r() - 0.5) * 0.08 * truth.radius;
  const centre = { x: truth.centre.x + jit() / a, y: truth.centre.y + jit() };
  const t = r() * 2 * Math.PI, rr = truth.radius * (1 + (r() - 0.5) * 0.08);
  return { centre, edge: { x: truth.centre.x + (rr * Math.cos(t)) / a, y: truth.centre.y + rr * Math.sin(t) } };
}

export async function measureOne(V, img, taps, white, at) {
  const errors = [], base = { mode: 'mean', taps, ...(white ? { white_box: PAPER_BOX } : {}) };
  const onError = (e) => errors.push(String(e && e.message));
  for (let d = 0; d < DIRS; d += 1) for (let k = 0; k < STEPS; k += 1) {
    at();
    await V.still(['measure'], img, { uses: ['skin'], setup: { ...base, box: boxOf(taps, W / H, d, k), cell: { d, k } }, onError });
  }
  return errors;
}

export async function skinRun(o) {
  const { V, clock } = await engine({ base: o.base });
  await load(V, 'console-coach-skin.js', o.base);
  const out = [];
  for (const seed of o.list || seeds('skin', o.split, o.n)) {
    const { img, truth } = skinPhoto(seed), r = rng(seed + 7);
    V.reset('skin');
    const errors = await measureOne(V, img, tapsFor(truth, r), truth.white, () => { clock.t += 0.01; });
    const got = V.tally('skin'), tally = got.tally && o.plant ? { ...got.tally, ...o.plant } : got.tally;
    out.push(JSON.parse(JSON.stringify({ seed, split: splitOf(seed), tone: truth.tone, truth, view: got.view, tally, errors })));
  }
  return out;
}

// one photo with chosen taps (the tests: taps too close, an area outside the photo, a pane that measured elsewhere)
export async function skinOnce(o) {
  const { V, clock } = await engine();
  await load(V, 'console-coach-skin.js');
  const { img, truth } = skinPhoto(o.seed);
  const taps = o.taps || tapsFor(truth, rng(o.seed + 7)), a = W / H, steps = [];
  const shift = o.shift || 0;
  for (let d = 0; d < DIRS; d += 1) for (let k = 0; k < STEPS; k += 1) {
    clock.t += 0.01;
    const b = boxOf(taps, a, d, k), box = { ...b, x: Math.min(1 - b.w, Math.max(0, b.x + shift)) };
    await V.still(['measure'], o.dark ? dimmed(img) : img, { uses: ['skin'], setup: { mode: 'mean', taps, box, cell: { d, k },
      ...(o.paper === false || !truth.white ? {} : { white_box: PAPER_BOX }) } });
    if (o.watch && (d * STEPS + k) % 20 === 19) steps.push(V.tally('skin'));
  }
  return JSON.parse(JSON.stringify({ truth, last: V.tally('skin'), steps }));
}
function dimmed(img) {
  const data = new Uint8ClampedArray(img.data);
  for (let i = 0; i < data.length; i += 4) for (let c = 0; c < 3; c += 1) data[i + c] = data[i + c] * 0.05;
  return { width: img.width, height: img.height, data };
}
