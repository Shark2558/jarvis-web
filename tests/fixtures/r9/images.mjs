// tests/fixtures/r9/images.mjs -- R9 I0 seam S15 (docs/plans/r9-kitchen.md section 8): synthetic photos as RGBA
// arrays (the shape getImageData gives: {width, height, data: Uint8ClampedArray}) for the measure task and the coaches:
// plates of food-group colours, a liquid in a container, fruit colours with dark spots, green leaves on a board, cut
// fruit browning; with noise, blur, tilt and warm or cool light. Drawn here, never a real photo. Builder C adds its own
// generators beside these. ASCII only.
//   image(w, h, rgb) -> {width, height, data}         one colour
//   fill(img, box, rgb)                                a box (x, y, w, h in 0..1) painted, in place on a NEW image
//   plate(w, h, shares, colours)                       wedges of each group's colour by its share
//   liquid(w, h, {level, box, colour, glass, tilt})    a container in `box`, filled to `level` (0..1)
//   fruit(w, h, {rgb, spots, seed})                    a fruit's colour with `spots` (0..1) of dark spots
//   greens(w, h, {area, board, leaf, seed})            green leaves covering `area` (0..1) of a board
//   noise(img, amount, seed), blur(img, r), light(img, warm)   new images; warm > 0 yellower, < 0 bluer
//   labOf(rgb) -> {l, a, b}                            CIE Lab (D65) of one sRGB colour
import { rng } from './dishes.mjs';
const clip = (v) => Math.max(0, Math.min(255, Math.round(v)));
export function image(w, h, rgb) {
  const data = new Uint8ClampedArray(w * h * 4);
  for (let i = 0; i < w * h; i += 1) { data[i * 4] = rgb[0]; data[i * 4 + 1] = rgb[1]; data[i * 4 + 2] = rgb[2]; data[i * 4 + 3] = 255; }
  return { width: w, height: h, data };
}
const copy = (img) => ({ width: img.width, height: img.height, data: new Uint8ClampedArray(img.data) });
export function fill(img, box, rgb) {
  const out = copy(img), { width: w, height: h } = out;
  const x0 = Math.floor(box.x * w), y0 = Math.floor(box.y * h), x1 = Math.ceil((box.x + box.w) * w), y1 = Math.ceil((box.y + box.h) * h);
  for (let y = Math.max(0, y0); y < Math.min(h, y1); y += 1) for (let x = Math.max(0, x0); x < Math.min(w, x1); x += 1) {
    const i = (y * w + x) * 4; out.data[i] = rgb[0]; out.data[i + 1] = rgb[1]; out.data[i + 2] = rgb[2];
  }
  return out;
}
export function plate(w, h, shares, colours) {
  let img = image(w, h, [245, 245, 240]), x = 0;
  Object.entries(shares).forEach(([group, share]) => { img = fill(img, { x, y: 0, w: share, h: 1 }, colours[group]); x += share; });
  return img;
}
export function liquid(w, h, opts) {
  const o = Object.assign({ level: 0.5, box: { x: 0.3, y: 0.1, w: 0.4, h: 0.8 }, colour: [200, 120, 40], glass: [220, 225, 230], tilt: 0 }, opts || {});
  let img = fill(image(w, h, [90, 90, 95]), o.box, o.glass);
  const top = o.box.y + o.box.h * (1 - o.level);
  img = fill(img, { x: o.box.x, y: top, w: o.box.w, h: o.box.y + o.box.h - top }, o.colour);
  return o.tilt ? tilt(img, o.tilt) : img;
}
export function fruit(w, h, opts) {
  const o = Object.assign({ rgb: [230, 200, 40], spots: 0, seed: 3 }, opts || {}), r = rng(o.seed);
  const img = image(w, h, o.rgb);
  for (let i = 0; i < w * h; i += 1) if (r() < o.spots) { img.data[i * 4] = 60; img.data[i * 4 + 1] = 40; img.data[i * 4 + 2] = 20; }
  return img;
}
export function greens(w, h, opts) {
  const o = Object.assign({ area: 0.4, board: [200, 170, 120], leaf: [40, 140, 50], seed: 5 }, opts || {}), r = rng(o.seed);
  const img = image(w, h, o.board);
  for (let i = 0; i < w * h; i += 1) if (r() < o.area) { img.data[i * 4] = o.leaf[0]; img.data[i * 4 + 1] = o.leaf[1]; img.data[i * 4 + 2] = o.leaf[2]; }
  return img;
}
export function noise(img, amount, seed) {
  const out = copy(img), r = rng(seed || 9);
  for (let i = 0; i < out.data.length; i += 4) for (let c = 0; c < 3; c += 1) out.data[i + c] = clip(out.data[i + c] + (r() - 0.5) * 2 * amount);
  return out;
}
export function blur(img, radius) {
  const out = copy(img), { width: w, height: h } = img, k = Math.max(1, radius | 0);
  for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) for (let c = 0; c < 3; c += 1) {
    let sum = 0, n = 0;
    for (let dx = -k; dx <= k; dx += 1) { const xx = x + dx; if (xx >= 0 && xx < w) { sum += img.data[(y * w + xx) * 4 + c]; n += 1; } }
    out.data[(y * w + x) * 4 + c] = clip(sum / n);
  }
  return out;
}
export function light(img, warm) {
  const out = copy(img);
  for (let i = 0; i < out.data.length; i += 4) { out.data[i] = clip(out.data[i] * (1 + warm)); out.data[i + 2] = clip(out.data[i + 2] * (1 - warm)); }
  return out;
}
function tilt(img, degrees) { // a shear of the rows: the liquid line slants by `degrees`
  const out = copy(img), { width: w, height: h } = img, t = Math.tan(degrees * Math.PI / 180);
  for (let y = 0; y < h; y += 1) for (let x = 0; x < w; x += 1) {
    const sy = Math.min(h - 1, Math.max(0, Math.round(y + (x - w / 2) * t)));
    for (let c = 0; c < 4; c += 1) out.data[(y * w + x) * 4 + c] = img.data[(sy * w + x) * 4 + c];
  }
  return out;
}
export function labOf(rgb) {
  const lin = (v) => { const c = v / 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
  const [r, g, b] = rgb.map(lin);
  const X = (0.4124 * r + 0.3576 * g + 0.1805 * b) / 0.95047, Y = 0.2126 * r + 0.7152 * g + 0.0722 * b, Z = (0.0193 * r + 0.1192 * g + 0.9505 * b) / 1.08883;
  const f = (t) => (t > 216 / 24389 ? Math.cbrt(t) : (24389 / 27 * t + 16) / 116);
  return { l: 116 * f(Y) - 16, a: 500 * (f(X) - f(Y)), b: 200 * (f(Y) - f(Z)) };
}
