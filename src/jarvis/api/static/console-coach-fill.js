// src/jarvis/api/static/console-coach-fill.js -- R9 I0 stub, R9 builder C's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 250; seam S11): use case `fill`, the tasks measure, quality (still: the Kitchen pane runs it with
// JarvisVision.still(['measure', 'quality'], photo, {uses: ['fill'], setup})). What it does: a calibrated container's
// fill level (`measure` mode level in its box) as ml; a dark, blurred or tilted (> 15 degrees) photo says 'I can't
// read the level.'; his typed amount wins. Its setup (plain data on every Result, r.setup): {mode: 'level', box,
// container: {slot, ml, empty, full}}. Its view widgets: big {n, word}, tip {text}; its tally: FillTally
// (jarvis.coach.usecases). A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out;
// it reads no pixels, sends nothing and keeps nothing; its words pass the kitchen's not-medical scan
// (jarvis.meals.words). I0: it registers its id and tasks and says it is not built yet; it never counts, reads or
// suggests (never a made-up answer).
const NOT_BUILT = 'This kitchen coach is not built yet.';
JarvisVision.use({
  id: 'fill', tasks: ['measure', 'quality'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
