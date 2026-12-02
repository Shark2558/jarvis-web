// tests/fixtures/r10/sleep.mjs -- R10 builder B, row 264 (docs/plans/r10-care.md v10.0.1 sections 2, 4.6, D8, 8): made-up
// SLEEP-STUDY CAMERA SET-UPS, never a real room or a real person. Each scene is drawn as three small RGBA pictures (a day
// photo, a second day photo 10 s later, a night photo: the room as dark as at night, or the sleep-study camera's grey
// infrared picture), and the use case is handed what the engine would hand it: the bed's box from `objects` (the drawn
// bed, a little off, clipped at the photo's edges), `quality` (light: the picture's mean brightness; sharpness: the
// scene's), the nine cells' `measure` means (the REAL measure arithmetic, console-vision-r9.js measureOf, on the drawn
// pixels), and the lying person's points from the pane's own `pose` run (33 points; none when nobody lies there). Node,
// no package, ASCII.
//   FAULTS                       the single faults a scene can carry: the SleepReason labels
//   CELLS, NIGHT_CELLS           the day photos' nine cells and the night photo's 36, row by row: {x, y, w, h} (0..1
//                                of the photo), 'c0'..'c8' and 'n0'..'n35'
//   scene(seed, fault?, fixed?)  -> {seed, split, fault, nobody, photos: {day, day2, night}, person, truth: {usable,
//                                reasons}}; `fixed` draws the same room with the fault put right (his guided retake)
//   steps(sc, shots?)            -> the pane's still() calls for a scene's photos, in order
//   run(o) -> [{seed, fault, truth, view, tally, retakes?}]   o: {split, n, base?, retake?: bool}: each scene through the
//                                use case (console-coach-sleepcam.js through the REAL port core: rooms.mjs drive); with
//                                retake, a single-fault scene, then the fixed photo retaken (only the shots it needs)
import { rng, seeds, splitOf, canvas, rect, ellipse, noise, labToRgb, SKIN_TONES } from './seeds.mjs';
import { drive } from './rooms.mjs';
import { measureOf } from '../../../src/jarvis/api/static/console-vision-r9.js';

export const FAULTS = Object.freeze(['no_bed', 'bed_left', 'bed_right', 'bed_top', 'bed_bottom', 'person_out', 'dark',
  'night_unseen', 'moved', 'blurred']);
export const CELLS = Object.freeze(Array.from({ length: 9 }, (_, i) => Object.freeze({ x: (i % 3) / 3, y: Math.floor(i / 3) / 3, w: 1 / 3, h: 1 / 3 })));
export const NIGHT_CELLS = Object.freeze(Array.from({ length: 36 }, (_, i) => Object.freeze({ x: (i % 6) / 6, y: Math.floor(i / 6) / 6, w: 1 / 6, h: 1 / 6 })));
const W = 96, H = 72;
const between = (r, lo, hi) => lo + (hi - lo) * r();
const grey = (v) => [v, v, v];
const clip = (v) => Math.max(0, Math.min(255, Math.round(v)));

// the sleep-study camera's grey infrared picture: each material's own grey (bedding reflects the most), times its gain
const IR = Object.freeze({ wall: 120, floor: 80, window: 60, lamp: 40, sheet: 230, pillow: 240, clothes: 150, skin: 170 });

function draw(room, o) { // one picture of the room: {img, light}
  const ir = o.night === 'ir', black = o.night === 'black', g = room.nightGain;
  const col = (name, rgb) => (black ? grey(6) : ir ? grey(IR[name] * g) : rgb);
  const c = canvas(W, H, col('wall', room.wall));
  rect(c, 0, room.floorY * H, W, H, col('floor', room.floor));
  rect(c, room.window.x * W, room.window.y * H, room.window.w * W, room.window.h * H, col('window', room.windowRgb));
  rect(c, room.lamp.x * W, room.lamp.y * H, 3, room.lamp.h * H, col('lamp', room.lampRgb));
  if (room.bed) {
    const b = room.bed, dx = o.shift || 0;
    rect(c, (b.x + dx) * W, b.y * H, b.w * W, b.h * H, col('sheet', room.sheet));
    rect(c, (b.x + dx + (room.headLeft ? 0.02 : b.w - 0.14)) * W, (b.y + 0.04) * H, 0.12 * W, b.h * 0.5 * H, col('pillow', [245, 245, 240]));
    if (room.person) {
      const p = room.person;
      rect(c, (p.x0 + dx) * W, (p.y - 0.05) * H, (p.x1 - p.x0) * W, 0.1 * H, col('clothes', room.clothes));
      ellipse(c, (p.head.x + dx) * W, p.head.y * H, 0.035 * W, 0.05 * H, col('skin', room.skin));
    }
  }
  const px = c.px, k = o.light || 1;
  for (let i = 0; i < px.length; i += 4) for (let j = 0; j < 3; j += 1) px[i + j] = clip(px[i + j] * k);
  noise(c, rng(o.noiseSeed), black ? 3 : 4);
  let sum = 0;
  for (let i = 0; i < px.length; i += 4) sum += 0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2];
  return { img: { width: W, height: H, data: px }, light: Math.round((sum / (W * H) / 255) * 1000) / 1000 };
}

function points(room) { // the pane's pose run on the day photo: 33 points, the lying person's own; none for nobody
  if (!room.person) return [];
  const p = room.person, out = Array.from({ length: 33 }, () => ({ x: 0.5, y: 0.5, z: 0, visibility: 0.2 }));
  const put = (i, x, y) => { out[i] = { x: Math.round(x * 1000) / 1000, y: Math.round(y * 1000) / 1000, z: 0, visibility: x < 0 || x > 1 || y < 0 || y > 1 ? 0.3 : 0.92 }; };
  const toward = (a, b, t) => a + (b - a) * t;
  [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].forEach((i) => put(i, p.head.x + (i % 3 - 1) * 0.01, p.head.y + (i % 2) * 0.01));
  [[11, 0.2], [12, 0.2], [23, 0.5], [24, 0.5], [25, 0.72], [26, 0.72], [27, 0.95], [28, 0.95]].forEach(([i, t], k) => {
    put(i, toward(p.head.x, p.feet, t), p.y + (k % 2 ? 0.02 : -0.02));
  });
  return out;
}

function roomOf(r, fault, fixed) {
  const f = fixed ? '' : fault;
  const wallV = between(r, 170, 225), floorV = between(r, 95, 150);
  const room = { wall: [wallV, wallV - 6, wallV - 14], floor: [floorV, floorV - 18, floorV - 34], floorY: between(r, 0.42, 0.52),
    window: { x: between(r, 0.05, 0.6), y: between(r, 0.06, 0.15), w: between(r, 0.15, 0.25), h: between(r, 0.15, 0.22) },
    windowRgb: [between(r, 120, 160), between(r, 160, 200), between(r, 200, 240)], lampRgb: grey(between(r, 40, 80)),
    lamp: { x: between(r, 0.85, 0.93), y: between(r, 0.2, 0.3), h: between(r, 0.2, 0.3) },
    sheet: [between(r, 205, 240), between(r, 205, 240), between(r, 210, 245)], clothes: [between(r, 40, 150), between(r, 40, 150), between(r, 60, 170)],
    skin: labToRgb(SKIN_TONES[Math.floor(r() * 6) % 6]), headLeft: r() < 0.5, nightGain: between(r, 0.35, 0.8), bed: null, person: null };
  const nobody = r() < 0.2;
  const w = between(r, 0.5, 0.68), h = between(r, 0.3, 0.4);
  let x = between(r, 0.07, 0.93 - w), y = between(r, 0.42, 0.93 - h);
  if (f === 'bed_left') x = between(r, -0.15, -0.03);
  if (f === 'bed_right') x = 1 - w + between(r, 0.03, 0.15);
  if (f === 'bed_top') y = between(r, -0.12, -0.02);
  if (f === 'bed_bottom') y = 1 - h + between(r, 0.02, 0.12);
  if (f === 'person_out') x = room.headLeft ? between(r, 0.035, 0.05) : 1 - w - between(r, 0.035, 0.05);
  if (f !== 'no_bed') room.bed = { x, y, w, h };
  if (room.bed && (!nobody || f === 'person_out')) {
    const cy = y + h * 0.5, headX = room.headLeft ? x + 0.07 : x + w - 0.07, feet = room.headLeft ? x + w - 0.04 : x + 0.04;
    const head = { x: f === 'person_out' ? (room.headLeft ? between(r, -0.08, -0.02) : 1 + between(r, 0.02, 0.08)) : headX, y: cy };
    room.person = { head, feet, y: cy, x0: Math.min(head.x, feet) + 0.04, x1: Math.max(head.x, feet) - 0.04 };
  }
  const look = { light: f === 'dark' ? between(r, 0.1, 0.24) : between(r, 0.85, 1.15), sharp: f === 'blurred' ? between(r, 0.02, 0.08) : between(r, 0.15, 0.6),
    night: f === 'night_unseen' ? 'black' : 'ir', shift: f === 'moved' ? between(r, 0.07, 0.15) * (r() < 0.5 ? -1 : 1) : 0 };
  return { room, look, nobody: !room.person };
}

function measures(img, night) {
  return Object.fromEntries((night ? NIGHT_CELLS : CELLS).map((box, i) => [(night ? 'n' : 'c') + i, measureOf(img, { mode: 'mean' }, box)]));
}

function bedBox(r, room) { // what the detector says of the bed: a little off, clipped at the photo's edges
  if (!room.bed) return [];
  const b = room.bed, j = () => (r() - 0.5) * 0.04;
  const x0 = Math.max(0, b.x + j()), y0 = Math.max(0, b.y + j()), x1 = Math.min(1, b.x + b.w + j()), y1 = Math.min(1, b.y + b.h + j());
  return [{ label: 'bed', score: Math.round(between(r, 0.55, 0.95) * 100) / 100, box: { x: x0, y: y0, w: x1 - x0, h: y1 - y0 } }];
}

export function scene(seed, fault, fixed) {
  const r = rng(seed * 7 + (fault ? FAULTS.indexOf(fault) + 1 : 0)), { room, look, nobody } = roomOf(r, fault || '', !!fixed);
  const day = draw(room, { light: look.light, noiseSeed: seed * 3 + 1 });
  const day2 = draw(room, { light: look.light * between(r, 0.98, 1.02), shift: look.shift, noiseSeed: seed * 3 + 2 });
  const night = draw(room, { night: look.night, noiseSeed: seed * 3 + 3 });
  const photo = (p, objects, night) => ({ width: W, height: H, aspect: W / H, objects, quality: { light: p.light, sharp: Math.round(look.sharp * 1000) / 1000 }, measures: measures(p.img, night) });
  const objects = bedBox(r, room);
  const reasons = fixed || !fault ? [] : [fault];
  return { seed, split: splitOf(seed), fault: fixed ? '' : fault || '', nobody,
    photos: { day: photo(day, objects), day2: photo(day2, objects), night: photo(night, [], true) }, person: points(room),
    truth: { usable: !reasons.length, reasons } };
}

export function steps(sc, shots) {
  const out = [];
  (shots || ['day', 'day2', 'night']).forEach((shot) => {
    const p = sc.photos[shot], take = `${sc.seed}:${sc.fault || 'ok'}:${shot}`; // the pane's id for this photo
    const first = shot === 'day' ? { shot, take, person: sc.person } : { shot, take };
    out.push({ tasks: shot === 'day' ? ['objects', 'quality'] : ['quality'], photo: p, setup: first });
    (shot === 'night' ? NIGHT_CELLS : CELLS).forEach((box, i) => out.push({ tasks: ['measure'], photo: p,
      setup: { shot, take, key: (shot === 'night' ? 'n' : 'c') + i, mode: 'mean', box } }));
  });
  return out;
}

const SHOTS_FOR = Object.freeze({ dark: ['day', 'day2'], blurred: ['day', 'day2'], moved: ['day', 'day2'], night_unseen: ['night'] });

export async function run(o) {
  const out = [], base = o.base, file = 'console-coach-sleepcam.js';
  const list = seeds('sleep', o.split, o.n);
  for (const [k, seed] of list.entries()) {
    const fault = o.faults === false ? '' : (k % 2 ? FAULTS[(k >> 1) % FAULTS.length] : '');
    const sc = scene(seed, fault);
    let plan = steps(sc), retake = null;
    if (o.retake && fault) {
      const fix = scene(seed, fault, true), again = SHOTS_FOR[fault] || ['day', 'day2', 'night'];
      plan = plan.concat(steps(fix, again));
      retake = again;
    }
    const got = await drive({ file, base, id: 'sleep-setup', steps: plan });
    out.push({ seed, split: sc.split, fault, nobody: sc.nobody, truth: sc.truth, view: got.view, tally: got.tally, retake, errors: got.errors,
      before: got.after.length ? got.after[steps(sc).length - 1] : null });
  }
  return out;
}
