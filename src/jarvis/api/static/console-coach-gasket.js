// src/jarvis/api/static/console-coach-gasket.js -- R9 I0 stub, R9 builder C's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 255, 4.6; seam S11): the fridge door's seal, a GUIDED paper test with no engine task (the registry's
// `gasket` has none): close the door on a sheet of paper at each side (top, bottom, hinge, handle) and pull; he taps
// firm, loose or falls for each. PURE (held to the use-case guard, `export` aside: tests/r7_jsguard.py pure_problems):
// numbers and labels in, numbers and labels out; no page, network, storage, camera or engine, and it keeps nothing.
// The Kitchen pane's measure part (console-coach-kitchen-measure.js) imports it and keeps the dated result (POST
// /v1/coach/results, use `gasket`, its tally GasketTally). No automatic tear detection is claimed: the optional paid
// look (D4, POST /v1/kitchen/ask?kind=gasket) is the pane's, on his tap. Its words pass the kitchen's not-medical scan.
//   SIDES                       ['top', 'bottom', 'hinge', 'handle']
//   RESULTS                     ['firm', 'loose', 'falls', 'skipped']
//   result(sides) -> {top, bottom, hinge, handle, technician} | null   his four taps as the tally's fields; technician
//                               true when two or more sides are loose or fall (the card says a technician should look)
//   trend(results) -> {sides: {side: [result...]}, worse: [side]}       oldest first: which sides got worse
// I0: the lists are final; result() and trend() say "not built yet" (null and an empty trend), never a made-up answer.
export const SIDES = Object.freeze(['top', 'bottom', 'hinge', 'handle']);
export const RESULTS = Object.freeze(['firm', 'loose', 'falls', 'skipped']);
export const NOT_BUILT = 'The door-seal check is not built yet.';

export function result(sides) {
  return null;
}

export function trend(results) {
  return Object.freeze({ sides: Object.freeze({}), worse: Object.freeze([]) });
}
