// src/jarvis/api/static/console-coach-ripe.js -- R9 I0 stub, R9 builder C's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 252; seam S11): use case `ripeness`, the tasks measure (still: the Kitchen pane runs it with
// JarvisVision.still(['measure'], photo, {uses: ['ripeness'], setup})). What it does: ripeness from colour (`measure`
// mode bands per fruit: banana, mango, tomato, papaya, guava) and the dark-spot share, with a white-reference tap;
// 'Colour only: taste may differ.'. Its setup (plain data on every Result, r.setup): {mode: 'bands', fruit, box,
// white?, bands}. Its view widgets: line {text}, bar {items}; its tally: RipenessTally (jarvis.coach.usecases). A use
// case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends
// nothing and keeps nothing; its words pass the kitchen's not-medical scan (jarvis.meals.words). I0: it registers its
// id and tasks and says it is not built yet; it never counts, reads or suggests (never a made-up answer).
const NOT_BUILT = 'This kitchen coach is not built yet.';
JarvisVision.use({
  id: 'ripeness', tasks: ['measure'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
