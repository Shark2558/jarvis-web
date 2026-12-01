// src/jarvis/api/static/console-coach-basket.js -- R9 I0 stub, R9 builder D's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 251; seam S11): use case `basket`, the tasks objects, text, code (still: the Kitchen pane runs it
// with JarvisVision.still(['objects', 'text', 'code'], photo, {uses: ['basket'], setup})). What it does: a grocery
// basket's (or a receipt's) food-group mix by count (or by weight when a scanned product says it); an unknown item
// goes to Other and asks him; his ticks and changes win and are counted. Its setup (plain data on every Result,
// r.setup): {items?: [name] (a receipt's lines), products}. Its view widgets: bar {items}, checklist {items}; its
// tally: BasketTally (jarvis.coach.usecases). A use case, held to the guard (tests/r7_jsguard.py): Results in, a view
// and a tally out; it reads no pixels, sends nothing and keeps nothing; its words pass the kitchen's not-medical scan
// (jarvis.meals.words). I0: it registers its id and tasks and says it is not built yet; it never counts, reads or
// suggests (never a made-up answer).
const NOT_BUILT = 'This kitchen coach is not built yet.';
JarvisVision.use({
  id: 'basket', tasks: ['objects', 'text', 'code'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
