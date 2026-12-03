// tests/fixtures/r10/seeds.mjs -- R10 I0 seam S13 (docs/plans/r10-care.md v10.0.1 section 8): what every R10 fixture
// shares. Made-up data only: never a real picture, a real person or a real home. Node, no package, ASCII only; CI only
// (the 3.11 job has no NumPy, so every R10 fixture is drawn here in Node).
//   rng(seed) -> () => [0, 1)          mulberry32: the same seed always gives the same numbers
//   TUNING, HELD_OUT                   the two seed ranges, KEPT APART: thresholds are tuned only on TUNING seeds and
//                                      every bar is measured only on HELD_OUT seeds (ADD G88: R9.1's cooking steps
//                                      passed on their tuning scenes and missed on held-out ones)
//   seeds(kind, split, n) -> [int]     n seeds of one fixture kind ('thermo', 'rooms', ...) from one split; each kind
//                                      has its own block, so no two kinds share a scene
//   splitOf(seed) -> 'tuning' | 'held-out'   which range a seed came from (an eval refuses a tuning seed in its bar)
//   SKIN_TONES                         six made-up skin tones (CIE Lab, light to dark), each bar holds on each
//   canvas(w, h, rgb) -> {w, h, px}    an RGBA picture (Uint8ClampedArray, as ImageData holds it)
//   rect(c, x, y, w, h, rgb), ellipse(c, cx, cy, rx, ry, rgb)   paint a shape (pixels, inside the picture only)
//   noise(c, r, amount)                add seeded noise to every channel; light(c, k) scale the light (0.6..1.4)
//   labToRgb([l, a, b]) -> [r, g, b]   D65 sRGB, clamped, whole numbers
//   plain(c) -> {w, h, px: [..]}       the picture as plain JSON for Python
// Builders add their own scene files beside this one (A: thermo.mjs; B: rooms.mjs, sleep.mjs, tilt.mjs; C: faces.mjs,
// parts.mjs, skin.mjs), each drawing from seeds(kind, split, n) only.
export const TUNING = Object.freeze({ from: 1000, to: 4999 });
export const HELD_OUT = Object.freeze({ from: 5000, to: 9999 });
export const KINDS = Object.freeze(['thermo', 'bp', 'rooms', 'sleep', 'tilt', 'parts', 'faces', 'skin']);
const BLOCK = 400; // seeds per kind inside each split

export function rng(seed) {
  let a = (Number(seed) >>> 0) || 1;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export function seeds(kind, split, n) {
  const k = KINDS.indexOf(kind);
  if (k < 0) throw new Error('not a fixture kind: ' + kind);
  const range = split === 'tuning' ? TUNING : split === 'held-out' ? HELD_OUT : null;
  if (!range) throw new Error('a split is tuning or held-out');
  if (!(Number.isInteger(n) && n >= 1 && n <= BLOCK)) throw new Error('1 to ' + BLOCK + ' seeds');
  const first = range.from + k * BLOCK;
  return Array.from({ length: n }, (_, i) => first + i);
}

export function splitOf(seed) {
  if (seed >= TUNING.from && seed <= TUNING.to) return 'tuning';
  if (seed >= HELD_OUT.from && seed <= HELD_OUT.to) return 'held-out';
  throw new Error('a seed from neither split: ' + seed);
}

// six made-up tones (Lab), light to dark: the skin and the mask checks compare against the person's own skin, so each
// bar is measured on each tone separately (D11, row 265's acceptance test)
export const SKIN_TONES = Object.freeze([
  Object.freeze([82, 8, 16]), Object.freeze([72, 12, 20]), Object.freeze([62, 14, 24]),
  Object.freeze([52, 15, 25]), Object.freeze([40, 14, 22]), Object.freeze([28, 10, 16]),
]);

export function canvas(w, h, rgb) {
  const px = new Uint8ClampedArray(w * h * 4);
  const [r, g, b] = rgb || [255, 255, 255];
  for (let i = 0; i < px.length; i += 4) { px[i] = r; px[i + 1] = g; px[i + 2] = b; px[i + 3] = 255; }
  return { w, h, px };
}

function put(c, x, y, rgb) {
  if (x < 0 || y < 0 || x >= c.w || y >= c.h) return;
  const i = (y * c.w + x) * 4;
  c.px[i] = rgb[0]; c.px[i + 1] = rgb[1]; c.px[i + 2] = rgb[2];
}

export function rect(c, x, y, w, h, rgb) {
  for (let j = Math.round(y); j < Math.round(y + h); j += 1) {
    for (let i = Math.round(x); i < Math.round(x + w); i += 1) put(c, i, j, rgb);
  }
  return c;
}

export function ellipse(c, cx, cy, rx, ry, rgb) {
  for (let j = Math.floor(cy - ry); j <= Math.ceil(cy + ry); j += 1) {
    for (let i = Math.floor(cx - rx); i <= Math.ceil(cx + rx); i += 1) {
      if (((i - cx) / rx) ** 2 + ((j - cy) / ry) ** 2 <= 1) put(c, i, j, rgb);
    }
  }
  return c;
}

export function noise(c, r, amount) {
  for (let i = 0; i < c.px.length; i += 4) {
    for (let k = 0; k < 3; k += 1) c.px[i + k] = c.px[i + k] + (r() - 0.5) * 2 * amount;
  }
  return c;
}

export function light(c, k) {
  for (let i = 0; i < c.px.length; i += 4) {
    for (let j = 0; j < 3; j += 1) c.px[i + j] = c.px[i + j] * k;
  }
  return c;
}

export function labToRgb(lab) {
  const [l, a, b] = lab;
  const fy = (l + 16) / 116, fx = fy + a / 500, fz = fy - b / 200;
  const inv = (t) => (t ** 3 > 0.008856 ? t ** 3 : (t - 16 / 116) / 7.787);
  const [x, y, z] = [0.95047 * inv(fx), 1.0 * inv(fy), 1.08883 * inv(fz)];
  const lin = [3.2406 * x - 1.5372 * y - 0.4986 * z, -0.9689 * x + 1.8758 * y + 0.0415 * z,
    0.0557 * x - 0.204 * y + 1.057 * z];
  const gam = (v) => (v <= 0.0031308 ? 12.92 * v : 1.055 * v ** (1 / 2.4) - 0.055);
  return lin.map((v) => Math.max(0, Math.min(255, Math.round(gam(v) * 255))));
}

export function plain(c) {
  return { w: c.w, h: c.h, px: Array.from(c.px) };
}

// the shared harness's self-check (tests/test_r10_fixtures.py): the same seed, the same picture; the splits apart
export function selfCheck() {
  const draw = (seed) => {
    const r = rng(seed), c = canvas(16, 12, [200, 200, 200]);
    ellipse(c, 8, 6, 4, 3, labToRgb(SKIN_TONES[seed % 6]));
    noise(c, r, 6);
    return Array.from(c.px).reduce((s, v) => (s * 31 + v) % 1000000007, 7);
  };
  const tuning = KINDS.flatMap((k) => seeds(k, 'tuning', 5));
  const held = KINDS.flatMap((k) => seeds(k, 'held-out', 5));
  return {
    same: draw(1234) === draw(1234), differs: draw(1234) !== draw(1235),
    apart: tuning.every((s) => !held.includes(s)), splits: [splitOf(tuning[0]), splitOf(held[0])],
    unique: new Set([...tuning, ...held]).size === tuning.length + held.length,
    tones: SKIN_TONES.map(labToRgb), first: [seeds('skin', 'tuning', 1)[0], seeds('skin', 'held-out', 1)[0]],
    rngFirst: [rng(1)(), rng(1)()],
  };
}
