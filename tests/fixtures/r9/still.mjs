// tests/fixtures/r9/still.mjs -- R9 I0 seam S2's harness (docs/plans/r9-kitchen.md 4.2, ADR-65): the REAL port core
// (console-vision.js) in a vm, its seal lifted only so fake photo tasks can be registered, then JarvisVision.still()
// driven with a made-up photo. Never a real picture. ASCII only.
//   scenario(o) o: {tasks: [ids to ask], uses: [ids named], registered: [{id, tasks}], setup, photo: bool,
//                   fail: [task ids whose run throws]}
//            -> {told: {useId: [{task, setup}]}, errors: [message], api: [JarvisVision's keys], states}
//   measureChecks(samples) -> [bool]     console-vision.js's own CHECKS.measure on each sample (the server's parity)
//   bands() -> [string]                  its MEASURE_BANDS
//   stubSays() -> {load, run}            what console-vision-r9.js's I0 stub answers (its error messages)
//   registered(files) -> [{file, id, tasks, view, tally}]   each use-case module imported with a fake JarvisVision
import fs from 'node:fs';
import vm from 'node:vm';

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);

function core() {
  const src = fs.readFileSync(new URL('console-vision.js', STATIC), 'utf8');
  const cut = src.replace(/\nsealRegistry\(\);\n?/, '\n');
  if (cut === src) throw new Error('the port core changed shape: update still.mjs');
  const ctx = { navigator: { userAgent: 'Android' }, console, performance: { now: () => 0 }, addEventListener: () => {},
    setTimeout, clearTimeout, document: { createElement: () => ({ getContext: () => null }), head: { append() {} } } };
  ctx.window = ctx;
  vm.createContext(ctx);
  vm.runInContext(cut, ctx, { filename: 'console-vision.js' });
  return ctx;
}

export async function scenario(o) {
  const ctx = core(), V = ctx.JarvisVision, fail = new Set(o.fail || []);
  ['fake-a', 'fake-b', 'fake-c', 'fake-d', 'fake-e'].forEach((id) => V.register({ id, v: 1, input: 'photo',
    run: (photo, opts) => { if (fail.has(id)) throw new Error('not installed'); return { data: { n: 1, box: opts && opts.box ? 1 : 0 } }; },
    check: (d) => !!d && d.n === 1 }));
  V.register({ id: 'fake-live', v: 1, input: 'live', run: () => ({ data: { n: 1 } }), check: () => true });
  const told = {};
  (o.registered || []).forEach((u) => V.use({ id: u.id, tasks: u.tasks,
    onResult: (r, s) => { (told[u.id] = told[u.id] || []).push({ task: r.task, setup: r.setup === undefined ? null : r.setup, box: r.data.box }); return (s || 0) + 1; },
    summary: (s) => ({ view: [{ kind: 'big', n: s || 0 }], tally: { n: s || 0 } }) }));
  const errors = [];
  await V.still(o.tasks, o.photo === false ? null : { width: 4, height: 3 }, { uses: o.uses, setup: o.setup,
    onError: (e) => errors.push(String(e && e.message)) });
  const states = Object.fromEntries((o.registered || []).map((u) => [u.id, V.tally(u.id).tally]));
  return JSON.parse(JSON.stringify({ told, errors, api: Object.keys(V), states }));
}

export function measureChecks(samples) {
  const ctx = core();
  return samples.map((d) => vm.runInContext('CHECKS.measure(' + JSON.stringify(d) + ')', ctx) === true);
}
export function bands() { return JSON.parse(vm.runInContext('JSON.stringify(MEASURE_BANDS)', core())); }

export async function stubSays() {
  const R9 = await import(new URL('console-vision-r9.js', STATIC).href);
  const kit = { NOT_INSTALLED: 'not installed' };
  const said = async (fn) => { try { await fn(); return 'answered'; } catch (e) { return String(e && e.message); } };
  return { load: await said(() => R9.loadMeasure(kit)), run: await said(() => R9.runMeasure({}, {}, kit)), modes: R9.MODES };
}

export async function registered(files) {
  const out = [];
  for (const file of files) {
    const got = [];
    globalThis.JarvisVision = Object.freeze({ use: (u) => { got.push(u); return true; } });
    await import(new URL(file + '?r9=' + out.length, STATIC).href);
    got.forEach((u) => { const s = u.summary(u.onResult({ task: 'x', ok: true, data: {} }, undefined));
      out.push({ file, id: u.id, tasks: u.tasks, view: s.view, tally: s.tally }); });
    if (!got.length) out.push({ file, id: null });
  }
  delete globalThis.JarvisVision;
  return out;
}
