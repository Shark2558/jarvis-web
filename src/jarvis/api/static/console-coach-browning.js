// src/jarvis/api/static/console-coach-browning.js -- R9 I0 stub, R9 builder C's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 258; seam S11): use case `browning`, the tasks measure (still: the Kitchen pane runs it with
// JarvisVision.still(['measure'], photo, {uses: ['browning'], setup})). What it does: cut fruit's browning: the first
// photo's mean Lab colour, then Delta E (CIE76) at each later photo, a 0..100 score and the minutes since the first
// photo. Its setup (plain data on every Result, r.setup): {mode: 'mean', box, first?: {l, a, b}, at?}. Its view
// widgets: big {n, word}, line {text}; its tally: BrowningTally (jarvis.coach.usecases). A use case, held to the
// guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends nothing and keeps
// nothing; its words pass the kitchen's not-medical scan (jarvis.meals.words). I0: it registers its id and tasks and
// says it is not built yet; it never counts, reads or suggests (never a made-up answer).
const NOT_BUILT = 'This kitchen coach is not built yet.';
JarvisVision.use({
  id: 'browning', tasks: ['measure'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
