// tests/fixtures/r10/parts.mjs -- R10 builder C, row 278 (docs/plans/r10-care.md v10.0.1 sections 4.6, 8, D10): made-up
// nebuliser kits (the cup, the mask or mouthpiece, the tubing, the compressor) as flat coloured shapes on a plain
// surface, set up once (each part alone inside the corners: its colour signature, numbers only) and then shown at a
// session check with fingers over them, another light and tint, a little off-centre; a wrong part or nothing at all
// in the corners as decoys. Run through the REAL port core and measure body (skin.mjs's engine) and the REAL use-case
// module (console-coach-nebuliser.js). Never a real picture. ASCII only; CI only.
//   CORNERS, SURFACE_BOX                       the pane's corners and the plain surface it white-balances by (0..1)
//   kit(seed) -> {surface, parts}               one made-up kit and the table it sits on
//   partPhoto(kit, part | null, look) -> img    a part (or nothing) in the corners
//   partsRun({split, n, list?, base?, gate?}) -> [{seed, split, looks: [{asked, shown, seen}], tally, ticks, ticked}]
//      per kit: set up (the pane's own measure runs, as numbers), then a session opened on the person's face (the
//      engine tells a pose use case a photo's Result only while it holds a body: console-coach-nebuliser.js), each
//      part asked for and shown (its own, another of the kit, or none), and the session's tally with his ticks for
//      the parts the camera wasn't sure of
import { rng, seeds, splitOf } from './seeds.mjs';
import { engine, load } from './skin.mjs';

export const PW = 400, PH = 300;
export const CORNERS = Object.freeze({ x: 0.25, y: 0.2, w: 0.5, h: 0.6 });
export const SURFACE_BOX = Object.freeze({ x: 0.03, y: 0.05, w: 0.15, h: 0.2 });
export const PARTS = Object.freeze(['cup', 'mask', 'tubing', 'compressor']);
// a plain light surface, as the pane asks (its white balance needs one: a dark table can't be the white reference)
const SURFACES = [[236, 236, 232], [205, 205, 203], [228, 216, 195], [222, 228, 236]];
const CAPS = [[130, 90, 190], [70, 130, 210], [60, 170, 160], [220, 120, 60]];
const MASKS = [[160, 215, 180], [170, 200, 235], [175, 222, 205], [200, 150, 220]]; // tinted plastic (the plan's
// "coloured shapes"); a part the colour of the surface can't be told apart from it, and is his tick
const TUBES = [[175, 205, 235], [160, 195, 225], [150, 205, 165]];
const BODIES = [[235, 235, 235], [175, 178, 182], [70, 110, 170]];
const PANELS = [[60, 60, 70], [70, 170, 200], [200, 70, 70]];
const SKIN = [[224, 186, 160], [190, 140, 110], [120, 85, 65]];
const clip = (v) => Math.max(0, Math.min(255, Math.round(v)));
const lerp = (a, b, t) => a + (b - a) * t;
const pick = (r, list) => list[Math.floor(r() * list.length) % list.length];

export function kit(seed) {
  const r = rng(seed);
  return { surface: pick(r, SURFACES), cap: pick(r, CAPS), mask: pick(r, MASKS), tube: pick(r, TUBES), body: pick(r, BODIES),
    panel: pick(r, PANELS), strap: [240, 240, 240], cupBody: [205, 210, 220] };
}

// a part's colour at (u, v), its own units 0..1 (the part's box), or null where the surface shows
function partAt(k, part, u, v) {
  const inE = (cu, cv, ru, rv) => ((u - cu) / ru) ** 2 + ((v - cv) / rv) ** 2 <= 1;
  if (part === 'cup') {
    if (u < 0.3 || u > 0.7 || v < 0.15 || v > 0.9) return null;
    return v < 0.38 ? k.cap : k.cupBody;
  }
  if (part === 'mask') {
    if (Math.abs(v - 0.3) < 0.02 && u > 0.05 && u < 0.95) return k.strap;
    return inE(0.5, 0.55, 0.32, 0.33) ? k.mask : null;
  }
  if (part === 'tubing') {
    const y = 0.5 + 0.28 * Math.sin(u * Math.PI * 3);
    return u > 0.05 && u < 0.95 && Math.abs(v - y) < 0.07 ? k.tube : null;
  }
  if (u < 0.12 || u > 0.88 || v < 0.2 || v > 0.85) return null;
  return u > 0.6 && u < 0.8 && v > 0.32 && v < 0.5 ? k.panel : k.body;
}

/** A photo: `part` (or nothing) in the corners. look: {dx, dy, s, light, warm, finger: [u, v, w, h] | null, seed}. */
export function partPhoto(k, part, look) {
  const o = Object.assign({ dx: 0, dy: 0, s: 1, light: 1, warm: 0, finger: null, seed: 1, skin: SKIN[0] }, look || {});
  const g = rng(o.seed), gains = o.warm > 0 ? [1, 1 - o.warm / 2, 1 - o.warm] : [1 + o.warm, 1 + o.warm / 2, 1];
  const data = new Uint8ClampedArray(PW * PH * 4);
  for (let y = 0; y < PH; y += 1) for (let x = 0; x < PW; x += 1) {
    const bu = (x / PW - CORNERS.x) / CORNERS.w, bv = (y / PH - CORNERS.y) / CORNERS.h;
    const u = (bu - 0.5 - o.dx) / o.s + 0.5, v = (bv - 0.5 - o.dy) / o.s + 0.5;
    let rgb = k.surface;
    if (part && u >= 0 && u <= 1 && v >= 0 && v <= 1) rgb = partAt(k, part, u, v) || rgb;
    if (o.finger && bu >= o.finger[0] && bu <= o.finger[0] + o.finger[2] && bv >= o.finger[1] && bv <= o.finger[1] + o.finger[3]) rgb = o.skin;
    const i = (y * PW + x) * 4;
    for (let c = 0; c < 3; c += 1) data[i + c] = clip(rgb[c] * o.light * gains[c] + (g() - 0.5) * 8);
    data[i + 3] = 255;
  }
  return { width: PW, height: PH, data };
}

const ORDER = ['green', 'light_green', 'yellow_green', 'yellow', 'orange', 'red', 'pink', 'purple', 'brown', 'dark', 'white',
  'cream', 'other'];
const vec = (shares) => { const by = new Map(shares.map((s) => [s.band, s.share])); return ORDER.map((b) => by.get(b) || 0); };
export const OPENER = (() => { // the session opens on the person's face: a small frame whose pose stand-in finds a body
  const points = Array.from({ length: 33 }, (_, i) => ({ x: 0.5 + (i % 3) * 0.01, y: 0.4 + i * 0.005, z: 0, visibility: 0.9 }));
  return { width: 40, height: 30, data: new Uint8ClampedArray(40 * 30 * 4).fill(128), points };
})();

async function signature(V, img) { // the pane's set-up step: its own measure runs, kept as numbers (models.PartSignature)
  const setup = { box: CORNERS, white_box: SURFACE_BOX };
  const b = await V.run('measure', img, { setup: { ...setup, mode: 'bands' } });
  const m = await V.run('measure', img, { setup: { ...setup, mode: 'mean' } });
  return { shares: vec(b.data.shares), lab: [m.data.lab.l, m.data.lab.a, m.data.lab.b] };
}

export async function partsRun(o) {
  const { V, clock } = await engine({ base: o.base, pose: (frame) => frame.points || [] });
  await load(V, 'console-coach-nebuliser.js', o.base);
  const out = [];
  for (const seed of o.list || seeds('parts', o.split, o.n)) {
    const k = kit(seed), r = rng(seed + 3), refs = { parts: [], mask: [] };
    for (const part of PARTS) refs.parts.push({ part, ...(await signature(V, partPhoto(k, part, { seed: seed + 1 }))) });
    V.reset('nebuliser');
    const base = { who: 'cp_0123456789ab', name: 'Amma', gate: o.gate || 'checklist', refs };
    clock.t += 1;
    // R10 I1: no look at a person first: the parts are photos measured (the use case asks only measure)
    const looks = [], ticked = [];
    const show = async (asked, shown, ticks) => {
      const look = { dx: (r() - 0.5) * 0.16, dy: (r() - 0.5) * 0.16, s: lerp(0.9, 1.1, r()), light: lerp(0.75, 1.2, r()),
        warm: lerp(-0.08, 0.08, r()), seed: Math.floor(r() * 1e6), skin: pick(r, SKIN),
        finger: r() < 0.4 ? [r() < 0.5 ? 0 : 0.85, lerp(0.2, 0.6, r()), lerp(0.1, 0.15, r()), lerp(0.2, 0.4, r())] : null };
      const img = partPhoto(k, shown === 'empty' ? null : shown, look);
      for (const mode of ['bands', 'mean']) {
        clock.t += 0.3;
        await V.still(['measure'], img, { uses: ['nebuliser'], setup: { ...base, step: 'part', part: asked, mode, box: CORNERS,
          white_box: SURFACE_BOX, ticks } });
      }
      const item = (V.tally('nebuliser').view.find((w) => w.kind === 'checklist') || { items: [] }).items
        .find((it) => it.text.toLowerCase().startsWith(`the ${asked}`));
      return item ? item.ok : null;
    };
    for (const asked of PARTS) { // decoys first (another part of the kit, then nothing), then the part itself
      const other = PARTS.at((PARTS.indexOf(asked) + 1 + Math.floor(r() * 3)) % 4);
      looks.push({ asked, shown: 'other', seen: (await show(asked, other, { parts: ticked, joins: 0 })) === true });
      looks.push({ asked, shown: 'empty', seen: (await show(asked, 'empty', { parts: ticked, joins: 0 })) === true });
      const seen = (await show(asked, asked, { parts: ticked, joins: 0 })) === true;
      looks.push({ asked, shown: 'same', seen });
      if (!seen) ticked.push(asked); // he ticks a part the camera wasn't sure of: his tick wins
    }
    const joins = Math.floor(r() * 4);
    clock.t += 0.3; // his final ticks (the pane sets them; here they ride on one more measured look)
    await V.still(['measure'], OPENER, { uses: ['nebuliser'], setup: { ...base, step: 'open', mode: 'mean', box: CORNERS, ticks: { parts: ticked, joins } } });
    const got = V.tally('nebuliser');
    out.push(JSON.parse(JSON.stringify({ seed, split: splitOf(seed), looks, tally: got.tally, view: got.view, ticked, joins })));
  }
  return out;
}
