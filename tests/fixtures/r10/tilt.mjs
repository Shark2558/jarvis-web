// tests/fixtures/r10/tilt.mjs -- R10 builder B, row 273 (docs/plans/r10-care.md v10.0.1 sections 2, 4.6, 4.8, D9, 8):
// made-up BED INCLINES, never a real phone's or a real bed's. Node, no package, ASCII.
//   streams(split, n) -> [case]   gravity streams as a phone's accelerationIncludingGravity gives them (m/s2, device
//                 axes: x right, y to the top, z out of the screen; about 9.81 on z when it lies face up): the phone
//                 flat on the mattress (the zero), then flat along the backrest raised `truth` tenths of a degree
//                 (0..80 degrees); the mattress or floor not level (pitch along the bed up to 4 degrees, roll across
//                 it up to 2), the phone laid the same way both times but a little turned each time (on its side,
//                 landscape, or face down in some: both times), in a few turned a quarter between Zero and Measure,
//                 sensor noise, ~60 samples a second for 2 s, and in some a bump (a knock while it reads: never a
//                 reading) with a still retry. {seed, split, truth, zero, back, retry, bumped, side, faceDown, turned,
//                 floor: {pitch, roll}}
//   sides(split, n) -> [case]     side photos of a bed for the photo way: his four taps (0..1 of the photo: two on the
//                 backrest, two on the bed's flat part, each a little off), the photo's aspect, the phone's tilt from
//                 upright when it was taken (`level`, degrees: within 5 in most, 6..25 in some) and the view it gives
//                 (a phone tilted forward squashes the picture's height, one turned squashes its width)
//   sensorRun(o) -> [{seed, truth, got, refused, retried, zeroed, inside, tally, view}]   each stream through the tilt
//                 rule (console-coach-tilt.js, or a changed copy from o.base), o: {split, n, base?, clinician?, noZero?}
//   tiltWords(o?) -> WORDS          the tilt rule's fixed words
//   photoRun(o) -> [{seed, truth, level, got, tally, view}]   each side photo through the incline use case
//                 (console-coach-incline.js through the REAL port core: rooms.mjs drive), o: {split, n, base?, clinician?}
import { rng, seeds, splitOf } from './seeds.mjs';
import { drive } from './rooms.mjs';

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);
const G = 9.80665;
const RAD = Math.PI / 180;
let loads = 0;

const between = (r, lo, hi) => lo + (hi - lo) * r();
const gauss = (r) => Math.sqrt(-2 * Math.log(1 - r())) * Math.cos(2 * Math.PI * r());
// rotations (world X along the bed toward its head, Y across it, Z up)
const rotY = (a) => [[Math.cos(a), 0, Math.sin(a)], [0, 1, 0], [-Math.sin(a), 0, Math.cos(a)]];
const rotX = (a) => [[1, 0, 0], [0, Math.cos(a), -Math.sin(a)], [0, Math.sin(a), Math.cos(a)]];
const mul = (A, B) => A.map((row) => [0, 1, 2].map((j) => row.reduce((s, v, k) => s + v * B[k][j], 0)));
const apply = (A, v) => A.map((row) => row[0] * v[0] + row[1] * v[1] + row[2] * v[2]);
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];

// the phone lying on a surface (its rotation from the world), turned `yaw` in its plane, face up or down: what its
// accelerometer reads (up, in device axes, times g)
function reading(surface, yaw, faceDown) {
  const u = apply(surface, [1, 0, 0]), v = apply(surface, [0, 1, 0]), w = apply(surface, [0, 0, 1]);
  let y = [0, 1, 2].map((i) => Math.cos(yaw) * u[i] + Math.sin(yaw) * v[i]);
  let x = [0, 1, 2].map((i) => Math.sin(yaw) * u[i] - Math.cos(yaw) * v[i]);
  let z = w;
  if (faceDown) { x = x.map((c) => -c); z = w.map((c) => -c); } // turned over about its long side: y stays
  const up = [0, 0, 1];
  return [dot(up, x) * G, dot(up, y) * G, dot(up, z) * G];
}

function samples(r, g, n, sigma, bump) {
  const out = [];
  const at = bump ? Math.floor(between(r, 0.2, 0.8) * n) : -1, len = bump ? 5 + Math.floor(r() * 8) : 0;
  const kick = bump ? [gauss(r), gauss(r), gauss(r)].map((c) => c * between(r, 1.5, 3)) : [0, 0, 0];
  for (let i = 0; i < n; i += 1) {
    const k = i >= at && i < at + len ? 1 : 0;
    out.push({ x: g[0] + gauss(r) * sigma + k * kick[0], y: g[1] + gauss(r) * sigma + k * kick[1], z: g[2] + gauss(r) * sigma + k * kick[2] });
  }
  return out;
}

function stream(seed) {
  const r = rng(seed), truth = Math.round(between(r, 0, 80) * 10);
  const pitch = between(r, -4, 4), roll = between(r, -2, 2);
  const mattress = mul(rotY(pitch * RAD), rotX(roll * RAD));
  const backrest = mul(mattress, rotY((-truth / 10) * RAD)); // raised about the bed's width at the hinge
  // laid the same way both times, as the steps say (on its side, landscape, or face down in some: both times), a little
  // turned each time; in a few he turns it a quarter between Zero and Measure (the steps say not to: it costs accuracy)
  const side = r() < 0.15, faceDown = r() < 0.08, turned = r() < 0.05;
  const yaw0 = between(r, -10, 10) * RAD + (side ? Math.PI / 2 : 0);
  const yaw1 = yaw0 + between(r, -8, 8) * RAD + (turned ? Math.PI / 2 : 0);
  const sigma = between(r, 0.01, 0.06), n = 100 + Math.floor(r() * 30), bumped = r() < 0.2;
  const zero = samples(r, reading(mattress, yaw0, faceDown), n, sigma, false);
  const back = samples(r, reading(backrest, yaw1, faceDown), n, sigma, bumped);
  const retry = bumped ? samples(r, reading(backrest, yaw1, faceDown), n, sigma, false) : null;
  return { seed, split: splitOf(seed), truth, zero, back, retry, bumped, side, faceDown, turned, floor: { pitch, roll } };
}

export function streams(split, n) {
  return seeds('tilt', split, n).map(stream);
}

async function tiltModule(base) {
  loads += 1;
  const dir = base ? new URL(`file://${base.replace(/\/?$/, '/')}`) : STATIC;
  return import(new URL(`console-coach-tilt.js?t10=${loads}`, dir).href);
}

export async function tiltWords(o) { // the tilt rule's fixed words (o.base: a changed copy)
  return JSON.parse(JSON.stringify((await tiltModule(o && o.base)).WORDS));
}

export async function sensorRun(o) {
  const T = await tiltModule(o.base), out = [];
  for (const c of streams(o.split, o.n)) {
    const zero = o.noZero ? null : T.gravityOf(c.zero);
    let back = T.gravityOf(c.back), retried = false;
    const refused = back === null;
    if (refused && c.retry) { back = T.gravityOf(c.retry); retried = true; }
    const res = back ? T.reading({ zero, back, clinician: o.clinician || null, started_at: 1764570600, ended_at: 1764570660 }) : null;
    out.push({ seed: c.seed, split: c.split, truth: c.truth, bumped: c.bumped, side: c.side, faceDown: c.faceDown, turned: c.turned, refused, retried,
      live: T.angleOf(c.back), zeroOk: zero !== null || !!o.noZero, got: res ? res.tally.angle_d10 : null,
      inside: res ? res.tally.inside : null, tally: res ? res.tally : null, view: res ? res.view : null });
  }
  return JSON.parse(JSON.stringify(out));
}

// ---- the photo way: the bed from the side ------------------------------------------------------------------------------
function side(seed) {
  const r = rng(seed), truth = Math.round(between(r, 5, 80) * 10), aspect = r() < 0.5 ? 4 / 3 : 3 / 4;
  const tilted = r() < 0.2, pitch = tilted ? between(r, 6, 25) * (r() < 0.5 ? -1 : 1) : between(r, -4, 4);
  const roll = between(r, -3, 3), yaw = between(r, -12, 12), floorTilt = between(r, -3, 3);
  const level = Math.round(Math.hypot(pitch, Math.min(Math.abs(roll), 3)) * 10) / 10; // its tilt from upright (degrees)
  // the bed in metres, side on: the hinge at the origin, the flat part toward +x (its far end), the backrest up-left
  const flat = [[0, 0], [1.2, 0]], back = [[0, 0], [-0.8 * Math.cos(truth / 10 * RAD), 0.8 * Math.sin(truth / 10 * RAD)]];
  const tilt = (p) => { const a = floorTilt * RAD; return [p[0] * Math.cos(a) - p[1] * Math.sin(a), p[0] * Math.sin(a) + p[1] * Math.cos(a)]; };
  const view = (p) => { // the camera: squashed by its forward tilt and its turn, rolled in its plane, then scaled into the photo
    const q = [p[0] * Math.cos(yaw * RAD), p[1] * Math.cos(pitch * RAD)], a = roll * RAD;
    return [q[0] * Math.cos(a) - q[1] * Math.sin(a), q[0] * Math.sin(a) + q[1] * Math.cos(a)];
  };
  const pts = [back[1], [back[1][0] * 0.15, back[1][1] * 0.15], [0.15, 0], [1.1, 0]].map((p) => view(tilt(p)));
  const xs = pts.map((p) => p[0]), ys = pts.map((p) => p[1]);
  const span = Math.max(Math.max(...xs) - Math.min(...xs), (Math.max(...ys) - Math.min(...ys)) * 1.0, 0.3);
  const scale = 0.7 / span, cx = (Math.max(...xs) + Math.min(...xs)) / 2, cy = (Math.max(...ys) + Math.min(...ys)) / 2;
  const noise = () => (r() - 0.5) * 0.012;
  const taps = pts.map(([x, y]) => ({ // photo units: x / aspect so that x * aspect is the true width (ADR-55)
    x: Math.max(0, Math.min(1, 0.5 + ((x - cx) * scale) / aspect + noise())), y: Math.max(0, Math.min(1, 0.5 - (y - cy) * scale + noise())) }));
  return { seed, split: splitOf(seed), truth, aspect, level, tilted: level > 5, taps };
}

export function sides(split, n) {
  return seeds('tilt', split, n).map((s) => side(s + 200)); // the same block, its second half: never a stream's seed
}

export async function photoRun(o) {
  const out = [];
  for (const c of sides(o.split, o.n)) {
    const photo = { width: 640, height: Math.round(640 / c.aspect), aspect: c.aspect, quality: { light: 0.6, sharp: 0.3 } };
    const setup = { way: 'photo', taps: c.taps, level: c.level, clinician: o.clinician || null };
    const got = await drive({ file: 'console-coach-incline.js', base: o.base, id: 'bed-incline', steps: [{ tasks: ['quality'], photo, setup }] });
    out.push({ seed: c.seed, split: c.split, truth: c.truth, level: c.level, tilted: c.tilted, got: got.tally ? got.tally.angle_d10 : null,
      tally: got.tally, view: got.view, errors: got.errors });
  }
  return out;
}
