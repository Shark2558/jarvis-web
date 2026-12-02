// tests/fixtures/r10/rooms.mjs -- R10 builder B (docs/plans/r10-care.md v10.0.1 sections 2 row 261, 4.6, 8): made-up
// ROOMS as task results (object boxes and scores, the photo's light) with planted hazards and decoys, and B's engine
// harness, shared by sleep.mjs and tilt.mjs. Never a real picture, a real person or a real home. Node, no package, ASCII.
//   drive(o) -> {id, tasks, view, tally, errors, after}   the REAL port core (console-vision.js in a vm, as R9's still.mjs
//                does), its four photo tasks' bodies replaced by stand-ins that hand back each made-up photo's own task
//                results (checked by the core's REAL CHECKS), and the REAL use-case module (or a changed copy from
//                o.base): JarvisVision.still(step.tasks, step.photo, {uses: [id], setup: step.setup}) for each step, then
//                JarvisVision.tally(id). o: {file, base?, steps: [{tasks, photo, setup}], reset?: true}; `after` is the
//                tally after each step. A photo: {width, height, aspect?, objects?, points?, quality?, measures?}, where
//                measures is {key: data} and a measure Result is measures[setup.key].
//   rooms(split, n) -> [scene]   room scenes from seeds('rooms', split, n): {seed, split, room, aspect, light, floor, path,
//                objects (what the detector says: boxes 0..1, a little off the truth), truth: [{kind, label, box}] (the
//                planted hazards the camera can see: furniture across the path, a thing on the floor, a pet on the
//                path), missed (how many of them the detector missed: only in dim rooms), decoys: [kind] (a chair by
//                the wall or across under 30 % of the path, a bag on a shelf, a plant in a corner, an upright suitcase,
//                a pet beside the path or on the sofa, a weak detection), dim: bool}
//   survey(o) -> [{seed, truth, found, view, tally, ...}]   each scene through the fall survey's module (o.base: a copy),
//                his answers given as the scene's truth says (a finding on a planted hazard "yes", any other "no"), his
//                ticks o.ticks[room] (ids), o: {split, n, base?, ticks?}
// The seeds: tuning and held-out never meet (seeds.mjs). Thresholds are tuned on 'tuning' only; every bar is on
// 'held-out' only (ADD G88).
import fs from 'node:fs';
import vm from 'node:vm';
import { rng, seeds, splitOf } from './seeds.mjs';

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);
const plainOut = (x) => JSON.parse(JSON.stringify(x === undefined ? null : x));

// ---- the engine harness ---------------------------------------------------------------------------------------------
function core() {
  const src = fs.readFileSync(new URL('console-vision.js', STATIC), 'utf8');
  const ctx = { navigator: { userAgent: 'Android' }, console, performance: { now: () => 0 }, addEventListener: () => {},
    setTimeout, clearTimeout, document: { createElement: () => ({ getContext: () => null }), head: { append() {} } } };
  ctx.window = ctx;
  vm.createContext(ctx);
  vm.runInContext(src, ctx, { filename: 'console-vision.js' });
  const tasks = vm.runInContext('tasks', ctx);
  const stand = {
    objects: (p) => ({ data: { objects: p.objects || [] }, quality: p.quality, aspect: p.aspect }),
    pose: (p) => ({ data: { points: p.points || [] }, quality: p.quality, aspect: p.aspect }),
    quality: (p) => ({ data: p.quality, quality: p.quality, aspect: p.aspect }),
    measure: (p, opts) => ({ data: (p.measures || {})[opts && opts.setup ? opts.setup.key : ''], quality: p.quality, aspect: p.aspect }),
  };
  Object.entries(stand).forEach(([id, run]) => { const t = tasks.get(id); t.load = () => Promise.resolve(); t.run = async (p, o) => run(p, o); });
  return ctx;
}

// the use case runs as the page runs it: in the core's own realm, where JarvisVision is the page's global, in a scope of
// its own as a module's (a fresh realm each drive, so nothing of one run is left in the next; Node's module cache, which
// keeps a plain .js file once whatever its query, never holds it)
function load(ctx, file, base) {
  const dir = base ? new URL(`file://${base.replace(/\/?$/, '/')}`) : STATIC;
  const src = fs.readFileSync(new URL(file, dir), 'utf8');
  if (/^\s*(?:import|export)\b/m.test(src)) throw new Error(`${file} is a module: drive() runs plain use cases`);
  vm.runInContext(`(() => { 'use strict';\n${src}\n})();`, ctx, { filename: file }); // its own scope, as a module's
}

export async function drive(o) {
  const ctx = core(), V = ctx.JarvisVision, errors = [], after = [];
  load(ctx, o.file, o.base);
  const id = o.id;
  if (o.reset !== false) V.reset(id);
  for (const step of o.steps || []) {
    await V.still(step.tasks, step.photo, { uses: [id], setup: step.setup, onError: (e) => errors.push(String(e && e.message)) });
    after.push(plainOut(V.tally(id).tally));
  }
  const t = V.tally(id);
  return { id, view: plainOut(t.view), tally: plainOut(t.tally), errors, after };
}

// ---- made-up rooms ----------------------------------------------------------------------------------------------------
export const ROOMS = Object.freeze(['bedroom', 'bathroom', 'kitchen', 'hall', 'stairs', 'living_room', 'other']);
export const FLOOR = 0.55; // the floor line's default (55 % down)
export const PATH = Object.freeze([1 / 3, 2 / 3]); // the floor's middle third
const FURNITURE = Object.freeze(['chair', 'couch', 'dining_table', 'bed', 'potted_plant', 'bench']);
const THINGS = Object.freeze(['book', 'backpack', 'handbag', 'suitcase', 'bottle', 'cup', 'sports_ball', 'teddy_bear', 'umbrella']);
const PETS = Object.freeze(['cat', 'dog']);
const OTHER = Object.freeze(['tv', 'laptop', 'clock', 'vase', 'remote', 'cell_phone', 'person']);
const ASPECTS = Object.freeze([4 / 3, 3 / 4, 16 / 9]);

const clamp01 = (v) => Math.max(0, Math.min(1, v));
const pick = (r, list) => list[Math.floor(r() * list.length) % list.length];
const between = (r, lo, hi) => lo + (hi - lo) * r();
function boxOf(x, y, w, h) { // a box kept inside the photo
  const x0 = clamp01(x), y0 = clamp01(y), x1 = clamp01(x + w), y1 = clamp01(y + h);
  return { x: x0, y: y0, w: Math.max(0.005, x1 - x0), h: Math.max(0.005, y1 - y0) };
}
function jitter(r, b, k) { // the detector's box: a little off the truth
  const dx = (r() - 0.5) * k * b.w, dy = (r() - 0.5) * k * b.h, dw = (r() - 0.5) * k * b.w, dh = (r() - 0.5) * k * b.h;
  return boxOf(b.x + dx, b.y + dy, b.w + dw, b.h + dh);
}
const det = (r, label, box, lo, hi) => ({ label, score: Math.round(between(r, lo, hi) * 1000) / 1000, box: jitter(r, box, 0.12) });

// a planted hazard the camera can see (its truth box) and the detector's view of it
function hazard(r, kind, floor, path) {
  const pw = path[1] - path[0];
  if (kind === 'furniture') { // standing on the floor, across at least half the path's width
    const w = between(r, 0.55, 0.9) * pw, x = path[0] + between(r, -0.15, 0.45) * pw, bottom = between(r, floor + 0.12, 0.97);
    const h = between(r, 0.18, 0.4);
    return { kind, label: pick(r, FURNITURE), box: boxOf(x, bottom - h, w, h) };
  }
  if (kind === 'floor') { // a small thing lying on the floor
    const w = between(r, 0.05, 0.14), h = between(r, 0.05, 0.16), x = between(r, 0.08, 0.86), bottom = between(r, floor + 0.08, 0.97);
    return { kind, label: pick(r, THINGS), box: boxOf(x, bottom - h, w, h) };
  }
  const w = between(r, 0.08, 0.16), h = between(r, 0.07, 0.15), cx = between(r, path[0] + 0.03, path[1] - 0.03), bottom = between(r, floor + 0.1, 0.96);
  return { kind: 'pet', label: pick(r, PETS), box: boxOf(cx - w / 2, bottom - h, w, h) };
}

// a decoy the rules must not call a hazard: a chair against a side wall, a bag on a shelf, a plant in a corner, a tall
// lamp-like thing, a thing whose score is too low, a pet on the sofa (above the floor line)
function decoy(r, kind, floor, path) {
  if (kind === 'wall_chair') { const left = r() < 0.5, w = between(r, 0.1, 0.18), x = left ? between(r, 0, 0.05) : 1 - w - between(r, 0, 0.05);
    const bottom = between(r, floor + 0.05, 0.9), h = between(r, 0.18, 0.3); return { label: pick(r, ['chair', 'bench']), box: boxOf(x, bottom - h, w, h) }; }
  if (kind === 'shelf_bag') { const w = between(r, 0.06, 0.12), h = between(r, 0.06, 0.12); return { label: pick(r, ['backpack', 'handbag', 'book']), box: boxOf(between(r, 0.05, 0.85), between(r, 0.12, floor - 0.12 - h), w, h) }; }
  if (kind === 'corner_plant') { const left = r() < 0.5, w = between(r, 0.06, 0.12), x = left ? between(r, 0, 0.04) : 1 - w - between(r, 0, 0.04);
    const h = between(r, 0.2, 0.35), bottom = between(r, floor + 0.02, 0.95); return { label: 'potted_plant', box: boxOf(x, bottom - h, w, h) }; }
  if (kind === 'tall_suitcase') { const w = between(r, 0.1, 0.16), h = between(r, 0.3, 0.42), bottom = between(r, floor + 0.15, 0.97);
    return { label: 'suitcase', box: boxOf(between(r, 0.02, 0.2), bottom - h, w, h) }; } // upright by the wall: too tall to trip on
  if (kind === 'edge_chair') { // across a little of the path only (under 30 % of its width): not in the way
    const pw = path[1] - path[0], over = between(r, 0.08, 0.2) * pw, w = between(r, 0.1, 0.16), left = r() < 0.5;
    const x = left ? path[0] + over - w : path[1] - over, bottom = between(r, floor + 0.1, 0.95), h = between(r, 0.18, 0.3);
    return { label: pick(r, ['chair', 'bench']), box: boxOf(x, bottom - h, w, h) }; }
  if (kind === 'side_pet') { // on the floor beside the path, not on it
    const w = between(r, 0.08, 0.14), h = between(r, 0.07, 0.12), left = r() < 0.5, cx = left ? path[0] - between(r, 0.08, 0.25) : path[1] + between(r, 0.08, 0.25);
    const bottom = between(r, floor + 0.1, 0.95); return { label: pick(r, PETS), box: boxOf(cx - w / 2, bottom - h, w, h) }; }
  if (kind === 'sofa_cat') { const w = between(r, 0.08, 0.14), h = between(r, 0.07, 0.12); return { label: 'cat', box: boxOf(between(r, 0.4, 0.55), between(r, floor - 0.3, floor - 0.12 - h), w, h) }; }
  return { label: pick(r, THINGS), box: boxOf(between(r, 0.1, 0.8), between(r, floor + 0.1, 0.8), 0.08, 0.08), low: true }; // weak
}
const DECOYS = Object.freeze(['wall_chair', 'edge_chair', 'shelf_bag', 'corner_plant', 'tall_suitcase', 'side_pet', 'sofa_cat', 'weak']);

function room(seed) {
  const r = rng(seed), name = pick(r, ROOMS), aspect = pick(r, ASPECTS);
  const floor = Math.round(between(r, 0.5, 0.6) * 100) / 100, shift = between(r, -0.06, 0.06);
  const path = [Math.round((PATH[0] + shift) * 1000) / 1000, Math.round((PATH[1] + shift) * 1000) / 1000];
  const kinds = ['furniture', 'floor', 'pet'].filter(() => r() < 0.45);
  if (!kinds.length && r() < 0.7) kinds.push(pick(r, ['furniture', 'floor', 'floor']));
  const truth = kinds.map((k) => hazard(r, k, floor, path));
  const dim = r() < 0.2, light = Math.round((dim ? between(r, 0.05, 0.22) : between(r, 0.3, 0.85)) * 1000) / 1000;
  const missed = truth.map(() => dim && r() < 0.15); // in a dim room the detector misses some: never one to invent
  const objects = truth.filter((_, i) => !missed[i]).map((t) => det(r, t.label, t.box, 0.42, 0.97));
  const decoys = DECOYS.filter(() => r() < 0.35).map((k) => ({ k, d: decoy(r, k, floor, path) }));
  decoys.forEach(({ d }) => objects.push(det(r, d.label, d.box, d.low ? 0.05 : 0.45, d.low ? 0.35 : 0.95)));
  if (r() < 0.5) objects.push(det(r, pick(r, OTHER), boxOf(between(r, 0.1, 0.8), between(r, 0.05, 0.4), 0.1, 0.12), 0.4, 0.9));
  return { seed, split: splitOf(seed), room: name, aspect, light, sharp: Math.round(between(r, 0.12, 0.6) * 1000) / 1000, floor, path,
    objects: objects.slice(0, 50), truth, missed: missed.filter(Boolean).length,
    decoys: decoys.map(({ k }) => k), dim };
}

export function rooms(split, n) {
  return seeds('rooms', split, n).map(room);
}

// a finding's dot (0..1 of the photo) inside a planted hazard's box, a little grown
const inBox = (d, b) => d.x >= b.x - 0.02 && d.x <= b.x + b.w + 0.02 && d.y >= b.y - 0.02 && d.y <= b.y + b.h + 0.02;

export async function survey(o) {
  const out = [];
  for (const s of rooms(o.split, o.n)) {
    const photo = { width: 640, height: Math.round(640 / s.aspect), aspect: s.aspect, objects: s.objects, quality: { light: s.light, sharp: s.sharp } };
    const setup = { room: s.room, shot: 1, floor: s.floor, path: s.path };
    const first = await drive({ file: o.file || 'console-coach-fallsurvey.js', base: o.base, id: 'fall-survey',
      steps: [{ tasks: ['objects', 'quality'], photo, setup }] });
    const list = (first.view.find((w) => w.kind === 'checklist') || { items: [] }).items;
    const dots = (first.view.find((w) => w.kind === 'targets') || { dots: [] }).dots;
    const texts = list.map((it) => String(it.text || ''));
    const used = new Set(), kindOf = (text) => (/^Furniture/.test(text) ? 'furniture' : /^Something/.test(text) ? 'floor' : 'pet');
    const hits = dots.map((d, i) => { // a mark on a planted hazard of its own kind (each hazard found once)
      const k = kindOf(String((list[i] || {}).text || '')), j = s.truth.findIndex((h, at) => !used.has(at) && h.kind === k && inBox(d, h.box));
      if (j >= 0) used.add(j);
      return j;
    });
    const answers = hits.map((h) => (h >= 0 ? 'yes' : 'no'));
    const answered = await drive({ file: o.file || 'console-coach-fallsurvey.js', base: o.base, id: 'fall-survey', steps: [
      { tasks: ['objects', 'quality'], photo, setup },
      { tasks: ['quality'], photo, setup: Object.assign({}, setup, { answers, dark: s.dim ? 'yes' : undefined, ticks: (o.ticks || {})[s.room] || [] }) }] });
    out.push({ seed: s.seed, split: s.split, room: s.room, truth: s.truth.map((t) => t.kind), decoys: s.decoys, dim: s.dim,
      found: s.truth.map((_, i) => hits.includes(i)), extra: hits.filter((h) => h < 0).length, texts, items: list.length,
      view: first.view, answeredView: answered.view, tally: answered.tally, errors: [...first.errors, ...answered.errors] });
  }
  return out;
}
