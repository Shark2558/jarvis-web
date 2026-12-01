// src/jarvis/api/static/console-coach-label.js -- R9 I0 stub, R9 builder B's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 242; seam S11): use case `label`, the tasks text, code, quality (still: the Kitchen pane runs it
// with JarvisVision.still(['text', 'code', 'quality'], photo, {uses: ['label'], setup})). What it does: the packet's
// nutrition table (FSSAI's rows; per 100 g or 100 ml and per serve, never swapped; kJ to kcal; g and mg kept right)
// and its barcode; every field he can correct, nothing kept before Confirm. Its setup (plain data on every Result,
// r.setup): {products: [{barcode, name}]} (his saved products). Its view widgets: checklist {items}, tip {text}; its
// tally: LabelTally (jarvis.coach.usecases). A use case, held to the guard (tests/r7_jsguard.py): Results in, a view
// and a tally out; it reads no pixels, sends nothing and keeps nothing; its words pass the kitchen's not-medical scan
// (jarvis.meals.words). I0: it registers its id and tasks and says it is not built yet; it never counts, reads or
// suggests (never a made-up answer).
const NOT_BUILT = 'This kitchen coach is not built yet.';
JarvisVision.use({
  id: 'label', tasks: ['text', 'code', 'quality'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
