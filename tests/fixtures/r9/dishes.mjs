// tests/fixtures/r9/dishes.mjs -- R9 I0 seam S15 (docs/plans/r9-kitchen.md D3, row 241, section 8): synthetic
// fingerprints shaped like R13's embed task's (uint8 x 1,280 as base64, 1,708 characters), in clusters: each dish a
// centre, each photo of it the centre plus noise (mixed lighting: a brightness shift), and look-alikes (a centre near
// another's). Never a real photo's numbers. Builder A adds a 30-dish set beside it (tests/fixtures/r9/dishes.mjs is
// I0's; A may extend it). ASCII only.
//   rng(seed) -> () => 0..1            a small deterministic generator
//   centre(seed) -> Uint8Array(1280)   one dish's centre
//   photo(c, seed, {noise, light})     one photo of it: Uint8Array(1280)
//   lookalike(c, seed, distance)       a different dish close to c
//   b64(u8) -> base64 string (1,708 characters for 1,280 bytes); bytes(s) -> Uint8Array
//   cosine(a, b) -> -1..1
//   library(n, perDish, seed) -> [{name, prints: [base64]}]   'dish-01' .. names
export const DIMS = 1280;
export function rng(seed) { let s = (seed >>> 0) || 1; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }
const clip = (v) => Math.max(0, Math.min(255, Math.round(v)));
export function centre(seed) {
  const r = rng(seed), out = new Uint8Array(DIMS);
  for (let i = 0; i < DIMS; i += 1) out[i] = r() < 0.6 ? 0 : clip(r() * 200); // pooled ReLU features: many zeros
  return out;
}
export function photo(c, seed, opts) {
  const o = Object.assign({ noise: 12, light: 0 }, opts || {}), r = rng(seed), out = new Uint8Array(DIMS);
  for (let i = 0; i < DIMS; i += 1) out[i] = c[i] === 0 && r() < 0.9 ? 0 : clip(c[i] * (1 + o.light) + (r() - 0.5) * 2 * o.noise);
  return out;
}
export function lookalike(c, seed, distance) {
  const r = rng(seed), out = new Uint8Array(DIMS), d = distance === undefined ? 0.3 : distance;
  for (let i = 0; i < DIMS; i += 1) out[i] = r() < d ? clip(r() * 200) : c[i];
  return out;
}
export const b64 = (u8) => Buffer.from(u8).toString('base64');
export const bytes = (s) => new Uint8Array(Buffer.from(s, 'base64'));
export function cosine(a, b) {
  let ab = 0, aa = 0, bb = 0;
  for (let i = 0; i < a.length; i += 1) { ab += a[i] * b[i]; aa += a[i] * a[i]; bb += b[i] * b[i]; }
  return aa && bb ? ab / Math.sqrt(aa * bb) : 0;
}
export function library(n, perDish, seed) {
  const out = [];
  for (let d = 0; d < n; d += 1) {
    const c = centre((seed || 7) * 1000 + d);
    const prints = [];
    for (let k = 0; k < perDish; k += 1) prints.push(b64(photo(c, d * 97 + k + 1, { light: (k % 3 - 1) * 0.15 })));
    out.push({ name: 'dish-' + String(d + 1).padStart(2, '0'), prints });
  }
  return out;
}
