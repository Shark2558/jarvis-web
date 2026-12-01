// src/jarvis/api/static/console-coach-gasket.js -- R9 builder C, row 255 (docs/plans/r9-kitchen.md v9.0.1 sections
// 2.1, 4.6; ROWS.md; seam S11): the fridge door's seal, a GUIDED paper test with no engine task (the registry's `gasket`
// has none): close the door on a sheet of paper at each side (top, bottom, hinge, handle) and pull it gently; he taps
// firm, loose or falls for each (or skips a side). PURE (held to the use-case guard, `export` aside: tests/r7_jsguard.py
// pure_problems): labels in, labels out; no page, network, storage, camera or engine, and it keeps nothing. The Kitchen
// pane's measure part (console-coach-kitchen-measure.js) imports it and keeps the dated result (POST /v1/coach/results,
// use `gasket`, its tally GasketTally: these fields, its session's start and end, and `asked`). A side passes when the
// paper holds (firm) and fails when it is loose or falls; two or more failing sides say a technician should look. No
// automatic tear detection is claimed (no permissive model detects tears): the optional paid look (D4, POST
// /v1/kitchen/ask?kind=gasket) is the pane's, on his tap. Its words pass the kitchen's not-medical scan.
//   SIDES                          ['top', 'bottom', 'hinge', 'handle']
//   RESULTS                        ['firm', 'loose', 'falls', 'skipped']
//   WORDS                          the guided test's fixed sentences (the pane shows them as they are)
//   result(sides) -> {top, bottom, hinge, handle, technician} | null   his four taps as the tally's fields; null when a
//                                  side is missing or not one of RESULTS, or every side was skipped (nothing to keep)
//   verdicts(result) -> {top, bottom, hinge, handle}                   each side 'pass', 'fail' or null (skipped)
//   trend(results) -> {sides: {side: [result...]}, worse: [side]}       oldest first: each side's results, and the sides
//                                  whose last two tested results got worse (firm, then loose, then falls)
// Every answer is a frozen copy; nothing given is changed.
export const SIDES = Object.freeze(['top', 'bottom', 'hinge', 'handle']);
export const RESULTS = Object.freeze(['firm', 'loose', 'falls', 'skipped']);
const FAILS = Object.freeze(['loose', 'falls']);
const RANK = new Map([['firm', 0], ['loose', 1], ['falls', 2]]); // skipped is not tested
const TECHNICIAN_AT = 2;
export const WORDS = Object.freeze({
  how: 'Close the door on a sheet of paper at one side, then pull the paper out gently.',
  sides: 'Do it at each side: top, bottom, hinge and handle.',
  firm: 'Firm: the paper holds and needs a tug.',
  loose: 'Loose: the paper slides out easily.',
  falls: 'Falls: the paper drops out by itself.',
  skipped: 'Skipped: not tested this time.',
  technician: 'Two sides are loose: a technician should look at the door seal.',
  limits: 'This checks the seal by feel; it does not look for tears.',
  kept: "Kept: each side's result and the date. Never a photo.",
});

const mapOf = (v) => (v && typeof v === 'object' && !Array.isArray(v) ? new Map(Object.entries(v)) : null);

export function result(sides) {
  const m = mapOf(sides);
  if (!m) return null;
  const got = SIDES.map((side) => [side, m.get(side)]);
  if (got.some(([, v]) => !RESULTS.includes(v)) || got.every(([, v]) => v === 'skipped')) return null;
  const technician = got.filter(([, v]) => FAILS.includes(v)).length >= TECHNICIAN_AT;
  return Object.freeze(Object.fromEntries([...got, ['technician', technician]]));
}

export function verdicts(one) {
  const m = mapOf(one) || new Map();
  const verdict = (v) => (v === 'firm' ? 'pass' : (FAILS.includes(v) ? 'fail' : null));
  return Object.freeze(Object.fromEntries(SIDES.map((side) => [side, verdict(m.get(side))])));
}

export function trend(results) {
  const list = Array.isArray(results) ? results.map(mapOf).filter((m) => m !== null) : [];
  const sides = SIDES.map((side) => [side, Object.freeze(list.map((m) => m.get(side)).filter((v) => RESULTS.includes(v)))]);
  const worse = sides.filter(([, rs]) => {
    const tested = rs.filter((v) => RANK.has(v));
    return tested.length >= 2 && RANK.get(tested.at(-1)) > RANK.get(tested.at(-2));
  }).map(([side]) => side);
  return Object.freeze({ sides: Object.freeze(Object.fromEntries(sides)), worse: Object.freeze(worse) });
}
