// tests/fixtures/r9/meals_a.mjs -- R9 builder A (docs/plans/r9-kitchen.md v9.0.1 sections 2.1 rows 241 and 245, 8): the
// dish and plate coaches' synthetic sessions, run in Node by tests/test_r9_a_meals.py and evals/r9/meals.py through
// tests/r9_fakes.run_node. Never a real photo's numbers: fingerprints come from I0's dishes.mjs (clusters with mixed
// lighting and look-alikes), plates are colour shares made here. Each scenario loads the REAL use-case module
// (src/jarvis/api/static/console-coach-<x>.js) behind a stand-in for JarvisVision.use and feeds it Results the way
// still() does (one Result per task, `setup` on each), and returns what a test checks: the module's view and tally, and
// the scenario's own truth (computed here from the starter list on disk, never read from the module). `o.base` (a
// directory) loads changed module copies: the eval's negative controls. ASCII only.
//   dishBench(o)      row 241: 30 dishes, 3 confirmed photos each, new photos in mixed light -> top-1 and top-5 rates
//   dishUnknown(o)    a photo of a dish he never logged -> "Name this dish", nothing suggested
//   dishLearns(o)     a wrong first suggestion, his correction learned, the next photo -> his dish first
//   dishConfirm(o)    before Confirm nothing is kept; after it the tally (first right, edits, taps)
//   dishQuality(o)    a dark, glaring or blurred photo -> the reason, no suggestion
//   plateBench(o)     row 245: synthetic plates of starter dishes in their colours -> the split and its truth
//   plateEach(o)      every starter dish alone -> its groups from the plate table; an unlisted dish asks
//   plateSession(o)   one plate: {dishes, shares, edits, groups, saved} -> {view, tally}
import fs from 'node:fs';
import { b64, centre, lookalike, photo, rng } from './dishes.mjs';

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);
const DATA = new URL('../../../src/jarvis/meals/data/', import.meta.url);
const AT = 1764567000; // 1 Dec 2026, 11:00 IST
const MODEL = 'mnv2-int8-1';
const GROUPS = ['veg_fruit', 'cereals', 'pulses_meat', 'milk_curd', 'fats'];
const LOADED = new Map();

export async function useCase(file, base) {
  const href = new URL(file, base ? new URL(`file://${base.replace(/\/?$/, '/')}`) : STATIC).href;
  if (LOADED.has(href)) return LOADED.get(href);
  const got = [];
  globalThis.JarvisVision = Object.freeze({ use: (u) => { got.push(u); return true; } });
  await import(href);
  if (got.length !== 1) throw new Error(`${file} registered ${got.length} use cases`);
  LOADED.set(href, got[0]);
  return got[0];
}
function freeze(v) {
  if (Array.isArray(v)) return Object.freeze(v.map(freeze));
  if (v && typeof v === 'object') return Object.freeze(Object.fromEntries(Object.entries(v).map(([k, x]) => [k, freeze(x)])));
  return v;
}
function res(task, data, extra) {
  const e = extra || {};
  return freeze(Object.assign({ task, v: 1, at: AT + (e.dt || 0), ms: 40, device: 'phone', ok: true, data,
    quality: e.quality || { light: 0.6, sharp: 0.5 }, aspect: 0.75 }, e.setup === undefined ? {} : { setup: e.setup }));
}
const plain = (v) => JSON.parse(JSON.stringify(v === undefined ? null : v));
const embedRes = (u8, setup, extra) => res('embed', { v: b64(u8), dims: 1280, model: MODEL }, Object.assign({ setup }, extra || {}));
const items = (view) => ((view.find((w) => w.kind === 'checklist') || {}).items || []).map((i) => i.text);
const tips = (view) => view.filter((w) => w.kind === 'tip' || w.kind === 'line').map((w) => w.text);

// ---- row 241: the dish ------------------------------------------------------------------------------------------------
function printOf(c, seed, light) { return { v: b64(photo(c, seed, { light, noise: 12 })), model: MODEL }; }
/** 30 dishes (every fifth a look-alike of the one before), `prints` confirmed photos each in mixed light; `queries` new
 *  photos of each in light from -0.25 to +0.25 with more noise. */
export async function dishBench(o) {
  const opt = Object.assign({ dishes: 30, prints: 3, queries: 3, seed: 7, distance: 0.35 }, o || {});
  const uc = await useCase('console-coach-dish.js', opt.base), r = rng(opt.seed), centres = [];
  for (let d = 0; d < opt.dishes; d += 1) {
    centres.push(d % 5 === 4 ? lookalike(centres[d - 1], opt.seed * 31 + d, opt.distance) : centre(opt.seed * 1000 + d));
  }
  const name = (d) => 'dish-' + String(d + 1).padStart(2, '0');
  const library = centres.map((c, d) => ({ name: name(d),
    prints: Array.from({ length: opt.prints }, (_, k) => printOf(c, d * 97 + k + 1, (k % 3 - 1) * 0.15)) }));
  let n = 0, top1 = 0, top5 = 0, none = 0;
  centres.forEach((c, d) => {
    for (let q = 0; q < opt.queries; q += 1) {
      const u8 = photo(c, 50000 + d * 13 + q, { light: (r() - 0.5) * 0.5, noise: 16 });
      const view = uc.summary(uc.onResult(embedRes(u8, { library }), undefined)).view, got = items(view);
      n += 1;
      if (got[0] === name(d)) top1 += 1;
      if (got.slice(0, 5).includes(name(d)) && !tips(view).includes('Name this dish')) top5 += 1;
      if (tips(view).includes('Name this dish')) none += 1;
    }
  });
  return { n, top1: top1 / n, top5: top5 / n, none: none / n };
}
export async function dishUnknown(o) {
  const opt = Object.assign({ seed: 3 }, o || {});
  const uc = await useCase('console-coach-dish.js', opt.base);
  const library = [0, 1, 2, 3, 4].map((d) => ({ name: 'known-' + d, prints: [printOf(centre(900 + d), d + 1, 0)] }));
  const s = uc.onResult(embedRes(photo(centre(77777 + opt.seed), 5, { light: 0.1 }), { library }), undefined);
  const out = uc.summary(uc.onResult(res('quality', { light: 0.6, sharp: 0.5 }, { setup: { library } }), s));
  return plain({ view: out.view, tally: out.tally, firstTip: out.view[0].text, listed: items(out.view).length });
}
/** His dish X is in the library from one photo that looks unlike today's; Y, another dish, looks like X today. The
 *  first photo suggests Y; he corrects it to X (the pane learns that photo's fingerprint for X); the next photo of X. */
export async function dishLearns(o) {
  const opt = Object.assign({ seed: 5 }, o || {});
  const uc = await useCase('console-coach-dish.js', opt.base);
  const cx = centre(4242 + opt.seed);
  const library = [
    { name: 'Avial', prints: [{ v: b64(lookalike(cx, 11, 0.45)), model: MODEL }] },
    { name: 'Olan', prints: [{ v: b64(lookalike(cx, 12, 0.25)), model: MODEL }, { v: b64(lookalike(cx, 13, 0.25)), model: MODEL }] },
    { name: 'Rice', prints: [printOf(centre(31), 1, 0)] },
  ];
  const q1 = photo(cx, 101, { light: 0.1, noise: 14 }), q2 = photo(cx, 202, { light: -0.1, noise: 14 });
  let s = uc.onResult(embedRes(q1, { library }), undefined);
  const first = items(uc.summary(s).view);
  s = uc.onResult(res('quality', { light: 0.6, sharp: 0.5 }, { dt: 20, setup: { picks: ['Avial'] } }), s);
  const tally = uc.summary(s).tally;
  const learned = library.map((d) => (d.name === 'Avial' ? { name: d.name, prints: [...d.prints, { v: b64(q1), model: MODEL }] } : d));
  const next = items(uc.summary(uc.onResult(embedRes(q2, { library: learned }), undefined)).view);
  return plain({ first, tally, next });
}
export async function dishConfirm(o) {
  const opt = Object.assign({ pick: 'first', taps: null, asked: false }, o || {});
  const uc = await useCase('console-coach-dish.js', opt.base);
  const c0 = centre(501), cs = [c0, lookalike(c0, 7, 0.2), centre(503)]; // Dosa looks like Idli
  const library = cs.map((c, d) => ({ name: ['Idli', 'Dosa', 'Upma'][d], prints: [printOf(c, d + 1, 0), printOf(c, d + 9, 0.1)] }));
  let s = uc.onResult(embedRes(photo(cs[0], 61, { noise: 10 }), { library }), undefined);
  s = uc.onResult(res('quality', { light: 0.6, sharp: 0.5 }, { setup: { library } }), s);
  const before = uc.summary(s);
  const picks = { first: ['Idli'], second: [items(before.view)[1]], typed: ['Pongal'], added: ['Idli', 'Coconut chutney'] }[opt.pick];
  const setup = Object.assign({ picks }, opt.taps === null ? {} : { taps: opt.taps }, opt.asked ? { asked: true } : {});
  const after = uc.summary(uc.onResult(res('quality', { light: 0.6, sharp: 0.5 }, { dt: 25, setup }), s));
  return plain({ before, after, offered: items(before.view) });
}
export async function dishQuality(o) {
  const opt = Object.assign({ light: 0.6, sharp: 0.5 }, o || {});
  const uc = await useCase('console-coach-dish.js', opt.base);
  const library = [{ name: 'Idli', prints: [printOf(centre(501), 1, 0)] }];
  const q = { light: opt.light, sharp: opt.sharp };
  let s = uc.onResult(embedRes(photo(centre(501), 2, {}), { library }, { quality: q }), undefined);
  s = uc.onResult(res('quality', q, { setup: { library } }), s);
  return plain(uc.summary(s));
}

// ---- row 245: the plate -----------------------------------------------------------------------------------------------
const STARTERS = JSON.parse(fs.readFileSync(new URL('starter_dishes.json', DATA), 'utf8')).dishes;
const GUIDE = JSON.parse(fs.readFileSync(new URL('plate_table.json', DATA), 'utf8')).shares;
const byName = (n) => STARTERS.find((d) => d.name === n);
export const guide = () => GUIDE;
export async function plateSession(o) {
  const uc = await useCase('console-coach-plate.js', o.base);
  const setup = { mode: 'bands', dishes: o.dishes, groups: o.groups, edits: o.edits, saved: o.saved };
  const r = o.shares ? res('measure', { shares: Object.entries(o.shares).map(([band, share]) => ({ band, share })) }, { setup })
    : res('quality', { light: 0.6, sharp: 0.5 }, { setup });
  return plain(uc.summary(uc.onResult(r, undefined)));
}
const pctOf = (view) => Object.fromEntries(view.filter((w) => w.kind === 'bar').map((w) => [w.group, w.n]));
/** Plates of 2 to 4 starter dishes, each painted in its first colour band (dishes whose colours don't overlap), with
 *  areas at random, some background no dish claims, and a little noise on every share. Truth: each dish's area times
 *  its groups. */
export async function plateBench(o) {
  const opt = Object.assign({ plates: 40, seed: 11, noise: 0.02 }, o || {});
  const r = rng(opt.seed), out = [];
  for (let p = 0; p < opt.plates; p += 1) {
    const want = 2 + Math.floor(r() * 3), picked = [];
    for (let tries = 0; picked.length < want && tries < 200; tries += 1) {
      const d = STARTERS[Math.floor(r() * STARTERS.length)];
      const clash = picked.some((e) => e.bands.includes(d.bands[0]) || d.bands.includes(e.bands[0]) || e.name === d.name);
      if (!clash) picked.push(d);
    }
    const raw = picked.map(() => 0.3 + r()), sum = raw.reduce((a, b) => a + b, 0);
    const food = 0.8 + r() * 0.2, areas = raw.map((x) => (x / sum) * food);
    const shares = {};
    picked.forEach((d, i) => { shares[d.bands[0]] = Math.max(0, areas[i] + (r() - 0.5) * 2 * opt.noise); });
    shares.other = Math.max(0, 1 - food);
    const total = Object.values(shares).reduce((a, b) => a + b, 0);
    if (total > 1) Object.keys(shares).forEach((k) => { shares[k] /= total; });
    const truth = Object.fromEntries(GROUPS.map((g) => [g, Math.round(100 * picked.reduce((a, d, i) => a + areas[i] * (d.groups[g] || 0), 0) / food)]));
    const got = await plateSession({ base: opt.base, dishes: picked.map((d) => ({ name: d.name, portion: 1 })), shares });
    const pct = pctOf(got.view);
    out.push({ dishes: picked.map((d) => d.name), truth, pct, err: Math.max(...GROUPS.map((g) => Math.abs(pct[g] - truth[g]))) });
  }
  return out;
}
export async function plateEach(o) {
  const opt = Object.assign({}, o || {}), out = [];
  for (const d of STARTERS) {
    const got = await plateSession({ base: opt.base, dishes: [{ name: d.name, portion: 1 }] });
    out.push({ name: d.name, groups: d.groups, pct: pctOf(got.view), head: got.view[0] });
  }
  const unlisted = await plateSession({ base: opt.base, dishes: [{ name: 'Rice' }, { name: 'Granny special mix' }] });
  return plain({ dishes: out, unlisted });
}
