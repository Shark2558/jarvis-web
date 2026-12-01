// tests/fixtures/r9/basket_jar.mjs -- R9 builder D (docs/plans/r9-kitchen.md 4.7; rows 251 and 253): drives the REAL
// use-case modules console-coach-basket.js and console-coach-jar.js in Node, behind a stand-in for JarvisVision.use,
// with Results made as console-vision.js makes them (deep-frozen plain data, tests/fixtures/r9/results.mjs; a module
// that changed one would throw here: ES modules are strict) and the port core's own view rule (tally(): the fixed widget
// kinds, at most 8, plain data). Synthetic only, never a real person's data. ASCII only.
//   basket({steps, base?})    -> {views: [view after each step], view, tally, widgets: [count before the core's cut]}
//   jar({steps, base?})       -> {views, view, tally, said: [{i, t, text, n}]}  each new line the pane would speak
//   groupsOf({lines, base?})  -> [{line, group, ask, key}]  each line alone, as a receipt's item line
//   step: {task: 'text' | 'objects' | 'code' | 'bad' | any other task, text?, confidence?, objects?: [[label, score]],
//          codes?: [value], of?: task (for 'bad': a failed Result), data? (another task's), at?: unix seconds,
//          t?: seconds (the jar's clock, kept here only), setup?: plain data}
//   base: a directory holding changed copies of the modules (an eval's negative control); default the real ones.
import { pathToFileURL } from 'node:url';
import * as R from './results.mjs';

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);
const VIEW_KINDS = ['big', 'line', 'tip', 'timer', 'pacer', 'targets', 'checklist', 'bar', 'paused'];
const VIEW_MAX = 8;
let loads = 0;

function deepFreeze(v) {
  if (v && typeof v === 'object' && !Object.isFrozen(v)) {
    Object.values(v).forEach(deepFreeze);
    Object.freeze(v);
  } else if (v && typeof v === 'object') Object.values(v).forEach(deepFreeze);
  return v;
}

async function load(file, base) {
  const got = [];
  globalThis.JarvisVision = Object.freeze({ use: (u) => { got.push(u); return true; } });
  loads += 1;
  const url = base ? pathToFileURL(base + '/' + file).href : new URL(file, STATIC).href;
  try { await import(url + '?d=' + loads); } finally { delete globalThis.JarvisVision; }
  if (got.length !== 1) throw new Error(file + ' registered ' + got.length + ' use cases');
  return got[0];
}

function make(step) {
  const over = { at: Number.isInteger(step.at) ? step.at : 1764567000 };
  let r;
  if (step.task === 'text') {
    r = R.result('text', { text: String(step.text), confidence: step.confidence === undefined ? 0.9 : step.confidence }, over);
  } else if (step.task === 'objects') {
    const box = { x: 0.2, y: 0.2, w: 0.3, h: 0.3 };
    r = R.result('objects', { objects: (step.objects || []).map(([label, score]) => ({ label, score, box })) }, over);
  } else if (step.task === 'code') {
    r = R.result('code', { codes: (step.codes || []).map((value) => ({ format: 'ean_13', value: String(value) })) }, over);
  } else if (step.task === 'bad') {
    r = R.result(step.of || 'text', {}, Object.assign({ ok: false }, over));
  } else {
    r = R.result(String(step.task), step.data || {}, over); // a task the use case never asked for
  }
  const withSetup = step.setup === undefined ? Object.assign({}, r) : Object.assign({}, r, { setup: step.setup });
  return deepFreeze(JSON.parse(JSON.stringify(withSetup)));
}

function tallyOf(u, state) { // the port core's tally(): fixed kinds, at most 8 widgets, plain data
  let out = null;
  try { out = u.summary(state); } catch (e) { throw new Error('summary threw: ' + e.message); }
  const o = out && typeof out === 'object' && !Array.isArray(out) ? out : {};
  const raw = Array.isArray(o.view) ? o.view : [];
  const view = raw.filter((w) => !!w && typeof w === 'object' && VIEW_KINDS.includes(w.kind)).slice(0, VIEW_MAX);
  const tally = o.tally && typeof o.tally === 'object' && !Array.isArray(o.tally) ? o.tally : null;
  return JSON.parse(JSON.stringify({ view, tally, widgets: raw.length }));
}

async function session(file, o) {
  const u = await load(file, o.base);
  let state;
  const views = [], widgets = [], said = [];
  let last = null;
  (o.steps || []).forEach((step, i) => {
    state = u.onResult(make(step), state);
    const out = tallyOf(u, state);
    views.push(out.view);
    widgets.push(out.widgets);
    const say = out.view.find((w) => w.kind === 'line' && w.say === true);
    if (say && say.n !== last) { said.push({ i, t: Number(step.t) || 0, text: say.text, n: say.n }); last = say.n; }
  });
  const end = tallyOf(u, state);
  return { views, widgets, said, view: end.view, tally: end.tally, id: u.id, tasks: u.tasks };
}

export async function basket(o) { return session('console-coach-basket.js', o); }
export async function jar(o) { return session('console-coach-jar.js', o); }

export async function groupsOf(o) {
  const u = await load('console-coach-basket.js', o.base);
  return (o.lines || []).map((line) => {
    const state = u.onResult(make({ task: 'code', codes: [], setup: { items: [line] } }), undefined);
    const list = tallyOf(u, state).view.find((w) => w.kind === 'checklist');
    const item = list && list.items.length ? list.items[0] : null;
    return { line, group: item ? item.group : null, ask: item ? item.ask : null, key: item ? item.key : null };
  });
}
