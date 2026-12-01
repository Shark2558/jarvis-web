// tests/fixtures/r9/coach_b.mjs -- R9 builder B's harness (docs/plans/r9-kitchen.md 2.1 rows 242 and 175, section 8):
// one of the console's use-case modules (console-coach-label.js, console-coach-fridge.js) imported behind a stand-in
// for JarvisVision.use, then fed Results exactly as JarvisVision.still() tells them (each with the pane's `setup` on
// it as r.setup), and summarised as the pane reads it (tally(id): {view, tally}). `base` (a directory of changed module
// copies, for an eval's negative control) replaces the real static directory. Synthetic Results only. ASCII only.
//   session(o)  o: {file, results, setup, base} -> {id, tasks, view, tally}; a Result may be given as
//               {$fixture: 'text' | 'code' | 'objects' | 'quality' | 'result', args} (results.mjs makes it)
//   labels(o)   o: {base, file}                   -> every labels_b.mjs case with what the label coach made of it
//   pantry(o)   o: {base, file}                   -> every pantry_b.mjs case with what the fridge coach made of it
import { cases as labelCases } from './labels_b.mjs';
import { cases as pantryCases } from './pantry_b.mjs';
import * as made from './results.mjs';

const MAKERS = Object.freeze({ text: made.text, code: made.code, objects: made.objects, quality: made.quality,
  result: made.result });
const resultOf = (r) => (r && r.$fixture ? Object.entries(MAKERS).find((e) => e[0] === r.$fixture)[1](...(r.args || [])) : r);

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);
let loads = 0;
const plainOut = (x) => JSON.parse(JSON.stringify(x === undefined ? null : x));

async function load(file, base) {
  const got = [];
  globalThis.JarvisVision = Object.freeze({ use: (u) => { got.push(u); return true; } });
  try {
    loads += 1;
    const dir = base ? new URL(`file://${base.replace(/\/?$/, '/')}`) : STATIC;
    await import(new URL(`${file}?b=${loads}`, dir).href);
  } finally {
    delete globalThis.JarvisVision;
  }
  if (got.length !== 1) throw new Error(`${file} registered ${got.length} use cases`);
  return got[0];
}

function told(u, results, setup) {
  let state;
  results.forEach((r) => {
    if (!u.tasks.includes(r.task)) return; // still() tells a use case only the tasks it asked for
    state = u.onResult(Object.freeze(setup === undefined ? r : Object.assign({}, r, { setup })), state);
  });
  const out = u.summary(state);
  return { id: u.id, tasks: u.tasks, view: plainOut(out && out.view), tally: plainOut(out && out.tally) };
}

export async function session(o) {
  return told(await load(o.file, o.base), (o.results || []).map(resultOf), o.setup);
}

export async function labels(o) {
  const u = await load((o && o.file) || 'console-coach-label.js', o && o.base);
  return labelCases().map((c) => Object.assign({ id: c.id, truth: c.truth, refuse: c.refuse, known: c.known },
    told(u, c.results, c.setup), { id: c.id }));
}

export async function pantry(o) {
  const u = await load((o && o.file) || 'console-coach-fridge.js', o && o.base);
  return pantryCases().map((c) => Object.assign({ id: c.id, findable: c.findable, beyond: c.beyond, already: c.already,
    dated: c.dated }, told(u, c.results, c.setup), { id: c.id }));
}
