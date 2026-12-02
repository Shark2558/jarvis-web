// tests/fixtures/r10/faces.mjs -- R10 builder C, row 278 (docs/plans/r10-care.md v10.0.1 sections 4.6, 8, D10): made-up
// faces in the Care pane's oval with a nebuliser mask, for the live mask check and its gate, run through the REAL port
// core and measure body (skin.mjs's engine; pose stands in for MediaPipe with the drawn face's own points) and the REAL
// use-case module (console-coach-nebuliser.js). Never a real face or person: flat shapes on one of the six made-up skin
// tones (seeds.mjs), a band of hair, eyes, a nose, a mouth; a mask that is clear (most nebuliser masks are), lightly
// tinted or coloured, at the right place, low (the nose out) or high (over the eyes); the person's own "mask on, right"
// and "mask off" looks taken once in their own light; the photo in another light and tint. ASCII only; CI only.
//   OVAL                                      the pane's oval (0..1 of a 360 x 480 portrait frame)
//   face(seed, o) -> {img, points, truth}     o: {place: 'right' | 'low' | 'high' | 'off', light, warm, jitter, mask}
//   bandBox(oval, band)                       the pane's box for one band (D's formula, written here on its own)
//   maskRun({split, n, list?, base?, gate?}) -> [{seed, split, tone, truth, mask, view, tally, ready, moving}]
//                                             one session each: the face outside the oval, then fitted and still (when
//                                             does the view say READY?), a face that keeps moving (never READY), then
//                                             the four bands measured
import { labToRgb, rng, seeds, splitOf, SKIN_TONES } from './seeds.mjs';
import { engine, load } from './skin.mjs';

export const FW = 360, FH = 480;
export const OVAL = Object.freeze({ cx: 0.5, cy: 0.45, rx: 0.3, ry: 0.3 });
const BAND_AT = { forehead: [-0.35, -0.85, 0.7, 0.3], eyes: [-0.6, -0.4, 1.2, 0.3], nose_mouth: [-0.25, -0.05, 0.5, 0.4],
  chin: [-0.3, 0.6, 0.6, 0.25] };
export const BANDS = Object.freeze(['forehead', 'eyes', 'nose_mouth', 'chin']);
const PLACE_V = { right: 0.36, low: 0.6, high: 0.12 }; // the mask's centre (v, the oval's units)
export const TRUTH = Object.freeze({ right: 'covers', low: 'low', high: 'high' });
const clip = (v) => Math.max(0, Math.min(255, Math.round(v)));
const lerp = (a, b, t) => a + (b - a) * t;
const mix = (p, q, t) => p.map((v, i) => v * (1 - t) + q[i] * t);

export function bandBox(oval, band) {
  const [u, v, w, h] = BAND_AT[band];
  return { x: oval.cx + u * oval.rx, y: oval.cy + v * oval.ry, w: w * oval.rx, h: h * oval.ry };
}

function kitMask(r) { // what the mask is made of: clear (most), lightly tinted, or coloured
  const k = r();
  if (k < 0.5) return { kind: 'clear', rgb: [236, 240, 240], alpha: lerp(0.1, 0.2, r()), glare: true };
  const tints = [[150, 215, 175], [165, 195, 235], [215, 180, 225]], cols = [[60, 165, 105], [70, 120, 205], [150, 90, 185]];
  const list = k < 0.75 ? tints : cols, rgb = list[Math.floor(r() * list.length)];
  return { kind: k < 0.75 ? 'tinted' : 'coloured', rgb, alpha: k < 0.75 ? lerp(0.3, 0.45, r()) : lerp(0.55, 0.75, r()), glare: k < 0.75 };
}

/** One frame: the person's face in the oval (shifted by o.jitter, oval units), the mask at o.place. */
export function face(seed, o) {
  const r = rng(seed), tone = seed % 6, skin = labToRgb(SKIN_TONES[tone]);
  const wall = [lerp(150, 225, r()), lerp(150, 220, r()), lerp(145, 215, r())], hair = [lerp(20, 70, r()), lerp(15, 50, r()), lerp(10, 40, r())];
  const lips = labToRgb([SKIN_TONES[tone][0] - 6, SKIN_TONES[tone][1] + 14, SKIN_TONES[tone][2] + 4]);
  const shadow = skin.map((v) => v * 0.9), mask = o.mask || kitMask(rng(seed + 31));
  const jit = o.jitter || { u: 0, v: 0, s: 1 }, grain = rng(seed * 7 + Math.round((o.light || 1) * 1000));
  const light = o.light || 1, warm = o.warm || 0, gains = warm > 0 ? [1, 1 - warm / 2, 1 - warm] : [1 + warm, 1 + warm / 2, 1];
  const toPx = (u, v) => [(OVAL.cx + (u * jit.s + jit.u) * OVAL.rx) * FW, (OVAL.cy + (v * jit.s + jit.v) * OVAL.ry) * FH];
  const data = new Uint8ClampedArray(FW * FH * 4);
  const inE = (u, v, cu, cv, ru, rv) => ((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2 <= 1;
  for (let y = 0; y < FH; y += 1) for (let x = 0; x < FW; x += 1) {
    const u = ((x / FW - OVAL.cx) / OVAL.rx - jit.u) / jit.s, v = ((y / FH - OVAL.cy) / OVAL.ry - jit.v) / jit.s;
    let rgb = wall;
    if (inE(u, v, 0, 0, 0.85, 0.97)) {
      rgb = v < -0.8 ? hair : skin;
      if (inE(u, v, 0, -0.4, 0.55, 0.035) && Math.abs(u) > 0.12) rgb = hair; // brows
      if (inE(u, v, -0.32, -0.25, 0.13, 0.055) || inE(u, v, 0.32, -0.25, 0.13, 0.055)) rgb = [235, 235, 230];
      if (inE(u, v, -0.32, -0.25, 0.05, 0.05) || inE(u, v, 0.32, -0.25, 0.05, 0.05)) rgb = [40, 30, 25];
      if (inE(u, v, 0, 0.08, 0.13, 0.15)) rgb = shadow; // the nose
      if (inE(u, v, 0, 0.33, 0.22, 0.055)) rgb = lips;
      if (o.place !== 'off' && inE(u, v, 0, PLACE_V[o.place], 0.56, 0.42)) {
        rgb = mix(rgb, mask.rgb, mask.alpha);
        if (mask.glare && (inE(u, v, -0.2, PLACE_V[o.place] - 0.15, 0.06, 0.03) || inE(u, v, 0.25, PLACE_V[o.place] + 0.1, 0.05, 0.025))) rgb = [250, 250, 250];
      }
    } else if (inE(u, v, 0, 1.35, 1.1, 0.4)) rgb = [lerp(40, 90, r()), 70, 110]; // shoulders
    const i = (y * FW + x) * 4;
    for (let c = 0; c < 3; c += 1) data[i + c] = clip(rgb[c] * light * gains[c] + (grain() - 0.5) * 8);
    data[i + 3] = 255;
  }
  const pt = (u, v, vis) => { const [px, py] = toPx(u, v); return { x: px / FW, y: py / FH, z: 0, visibility: vis }; };
  const points = [pt(0, 0.12, 0.95), pt(-0.18, -0.25, 0.9), pt(-0.32, -0.25, 0.9), pt(-0.46, -0.25, 0.9), pt(0.18, -0.25, 0.9),
    pt(0.32, -0.25, 0.9), pt(0.46, -0.25, 0.9), pt(-0.85, -0.1, 0.6), pt(0.85, -0.1, 0.6), pt(-0.22, 0.33, 0.9), pt(0.22, 0.33, 0.9)];
  for (let k = 11; k < 33; k += 1) points.push(pt((k % 2 ? -1 : 1) * 0.9, 1.4 + (k - 11) * 0.1, 0.3));
  return { img: { width: FW, height: FH, data, points }, truth: { tone, place: o.place, mask: mask.kind } };
}

async function bands(V, img, setup, clock) { // the pane's four still() calls on one frame
  for (const band of BANDS) {
    clock.t += 0.05;
    await V.still(['measure'], img, { uses: ['nebuliser'], setup: { ...setup, step: 'mask', oval: OVAL, band, mode: 'mean', box: bandBox(OVAL, band) } });
  }
}
async function looks(seed, clock, V) { // the person's own two looks, taken once (their own light), as numbers
  const r = rng(seed + 11), lightRef = lerp(0.9, 1.1, r()), mask = kitMask(rng(seed + 31)), out = [];
  for (const [look, place] of [['on', 'right'], ['off', 'off']]) {
    const { img } = face(seed, { place, light: lightRef, mask, jitter: { u: (r() - 0.5) * 0.04, v: (r() - 0.5) * 0.04, s: 1 } });
    const labs = [];
    for (const band of BANDS) {
      clock.t += 0.05;
      const got = await V.run('measure', img, { setup: { mode: 'mean', box: bandBox(OVAL, band) } }); // the pane's set-up step
      labs.push(got.ok ? [got.data.lab.l, got.data.lab.a, got.data.lab.b] : [50, 0, 0]);
    }
    out.push({ look, bands: labs });
  }
  return out;
}

export async function maskRun(o) {
  const { V, clock } = await engine({ base: o.base, pose: (frame) => frame.points || [] });
  // R10 I1: the live mask path waits behind the module's LIVE (MASK_LIVE False); the gate's eval runs it in its own copy
  await load(V, 'console-coach-nebuliser.js', o.base, (src) => src.replace('const LIVE = false;', 'const LIVE = true;'));
  const out = [];
  for (const seed of o.list || seeds('faces', o.split, o.n)) {
    const r = rng(seed + 5), place = ['right', 'low', 'high'][Math.floor(seed / 6) % 3], mask = kitMask(rng(seed + 31));
    const setup = { who: 'cp_0123456789ab', name: 'Amma', gate: o.gate || 'live', refs: { parts: [], mask: await looks(seed, clock, V) },
      ticks: { parts: [], joins: 3 } };
    const light = lerp(0.75, 1.25, r()), warm = lerp(-0.1, 0.1, r());
    const frame = (jitter) => face(seed, { place, light, warm, mask, jitter }).img;
    V.reset('nebuliser');
    const look = async (img) => { clock.t += 0.2; await V.still(['pose'], img, { uses: ['nebuliser'], setup: { ...setup, step: 'mask', oval: OVAL } }); };
    await look(frame({ u: 0.6, v: 0.1, s: 1 })); // not in the oval yet
    const outside = V.tally('nebuliser').view;
    let moving = false; // a face that keeps moving never gets its photo taken
    for (let k = 0; k < 8; k += 1) {
      await look(frame({ u: (k % 2 ? 1 : -1) * 0.12, v: 0, s: 1 }));
      moving = moving || V.tally('nebuliser').view.some((w) => w.text === 'Hold still: taking the photo.');
    }
    let ready = -1;
    for (let k = 0; k < 10 && ready < 0; k += 1) {
      await look(frame({ u: (r() - 0.5) * 0.02, v: (r() - 0.5) * 0.02, s: 1 + (r() - 0.5) * 0.02 }));
      if (V.tally('nebuliser').view.some((w) => w.text === 'Hold still: taking the photo.')) ready = k + 1;
    }
    await bands(V, frame({ u: (r() - 0.5) * 0.04, v: (r() - 0.5) * 0.04, s: 1 + (r() - 0.5) * 0.04 }), setup, clock);
    const got = V.tally('nebuliser');
    out.push(JSON.parse(JSON.stringify({ seed, split: splitOf(seed), tone: seed % 6, truth: { place, want: TRUTH[place], mask: mask.kind },
      mask: got.tally ? got.tally.mask : null, view: got.view, outside, tally: got.tally, ready, moving })));
  }
  return out;
}
