// src/jarvis/api/static/console-coach-trim.js -- R9 I0 stub, R9 builder C's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 256; seam S11): use case `trim`, the tasks measure (still: the Kitchen pane runs it with
// JarvisVision.still(['measure'], photo, {uses: ['trim'], setup})). What it does: the kept share of a bunch of greens
// after trimming (`measure` mode area, before and after on the same board); his two weights, when typed, shown beside
// it. Its setup (plain data on every Result, r.setup): {mode: 'area', box, before?: area}. Its view widgets: big {n,
// word}, line {text}; its tally: TrimTally (jarvis.coach.usecases). A use case, held to the guard
// (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends nothing and keeps nothing; its
// words pass the kitchen's not-medical scan (jarvis.meals.words). I0: it registers its id and tasks and says it is
// not built yet; it never counts, reads or suggests (never a made-up answer).
const NOT_BUILT = 'This kitchen coach is not built yet.';
JarvisVision.use({
  id: 'trim', tasks: ['measure'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
