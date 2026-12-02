// tests/fixtures/r10/core.mjs -- R10 I0 seam S6's harness (docs/plans/r10-care.md 4.7): the REAL port core
// (console-vision.js) in a vm, never sealed off or changed, so its own CHECKS can be asked about made-up task data.
// Never a real picture. ASCII only.
//   digitsChecks(samples) -> [bool]   console-vision.js's own CHECKS.digits on each sample (the server's parity)
//   taskVersion(id) -> number         the version a registered engine task carries (digits v2 at R10)
import fs from 'node:fs';
import vm from 'node:vm';

const STATIC = new URL('../../../src/jarvis/api/static/', import.meta.url);

function core() {
  const src = fs.readFileSync(new URL('console-vision.js', STATIC), 'utf8');
  const ctx = { navigator: { userAgent: 'Android' }, console, performance: { now: () => 0 }, addEventListener: () => {},
    setTimeout, clearTimeout, document: { createElement: () => ({ getContext: () => null }), head: { append() {} } } };
  ctx.window = ctx;
  vm.createContext(ctx);
  vm.runInContext(src, ctx, { filename: 'console-vision.js' });
  return ctx;
}

export function digitsChecks(samples) {
  const ctx = core();
  return samples.map((d) => vm.runInContext('CHECKS.digits(' + JSON.stringify(d) + ')', ctx) === true);
}

export function taskVersion(id) {
  const found = core().JarvisVision.tasks().find((t) => t.id === id);
  return found ? found.v : null;
}
