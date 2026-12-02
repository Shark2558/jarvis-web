// tests/fixtures/r10/thermo.mjs -- R10 builder A (docs/plans/r10-care.md v10.0.1 sections 2 row 260, 4.6, 4.7, 8): the
// thermometer's made-up screens and the reader's regression on R8's blood-pressure screens. Made-up data only: never a real
// picture, a real thermometer or a real reading. Node, no package, ASCII only; CI only.
//   bpSets() -> {sets: {name: [[[value, score], ...] per screen]}, monitors: {name: counts}}   R8's screens read again
//                                     by the engine's reader (console-vision-r8.js readDisplay): the BP reading must not
//                                     change with digits v2 (4.7); tests/fixtures/r10/bp_v1.json is this, taken from the
//                                     v1 body at r10-i0 (9065acdc) before builder A changed it
// Imported by tests/r10_fakes.run_node with every other fixture here, so nothing runs at import time.
import fs from 'node:fs';

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);
const R8 = new URL('../r8/', import.meta.url);
const BASELINE = new URL('bp_v1.json', import.meta.url);

const engineReader = () => import(new URL('console-vision-r8.js', STATIC).href);
const pairs = (lines) => (Array.isArray(lines) ? lines : []).map((l) => [l.value, l.score]);

// R8's own screen sets, each read line by line: the accuracy sets (tests/test_r8_a_engine.py) and the 300 desk screens
// (tests/test_r8_d_coaches.py, bpDisplays seed 77); the monitor sets' counts and misses (their drawer isn't exported)
const ACCURACY = Object.freeze([['plain', 7, 100], ['all', 11, 120], ['all', 5, 100]]);
const MONITORS = Object.freeze([[41, 240], [42, 240]]);
function lcg(seed) { let s = (seed >>> 0) || 1; return () => { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }; }

export async function bpSets() {
  const m = await engineReader(), eng = await import(new URL('engine.mjs', R8).href);
  const desk = await import(new URL('desk_sequences.mjs', R8).href);
  const sets = {}, monitors = {};
  for (const [kind, seed, n] of ACCURACY) {
    const all = eng.displays(n, seed), set = kind === 'plain' ? all.map((d) => ({ values: d.values, opts: { seed: d.opts.seed } })) : all;
    sets[`accuracy-${kind}-${seed}`] = set.map((d) => { const pic = eng.display(d.values, d.opts), g = m.grey(pic.px, pic.w, pic.h); return pairs(m.readDisplay(g.px, g.w, g.h)); });
  }
  const r = lcg(77), pick = (lo, hi) => lo + Math.floor(r() * (hi - lo + 1)), desk300 = [];
  for (let i = 0; i < 300; i += 1) { // bpDisplays({n: 300, seed: 77})'s own screens, in its own order
    const sys = pick(95, 199), dia = pick(55, Math.min(125, sys - 20)), pulse = pick(48, 135);
    const screen = desk.bpScreen({ w: 260, h: 220, sys, dia, pulse, seed: 77 * 31 + i, noise: pick(4, 18), slant: pick(0, 8),
      blur: r() < 0.5, backlit: r() < 0.2, gradient: pick(0, 30), scale: 0.9 + 0.2 * r(), dx: pick(-6, 6), dy: pick(-4, 4),
      clock: r() < 0.6, marks: r() < 0.8 });
    desk300.push(pairs(m.readDisplay(Float32Array.from(screen.px), screen.w, screen.h)));
  }
  sets['desk-77'] = desk300;
  for (const [seed, n] of MONITORS) monitors[`monitors-${seed}`] = await eng.monitors({ n, seed });
  return { sets, monitors };
}

/** The v1 baseline, as recorded (tests/fixtures/r10/bp_v1.json). */
export function bpBaseline() { return JSON.parse(fs.readFileSync(BASELINE, 'utf8')); }
