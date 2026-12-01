// src/jarvis/api/static/console-coach-fridge.js -- R9 I0 stub, R9 builder B's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 175; seam S11): use case `fridge`, the tasks objects, text, code (still: the Kitchen pane runs it
// with JarvisVision.still(['objects', 'text', 'code'], photo, {uses: ['fridge'], setup})). What it does: the pantry
// from a fridge or shelf photo: what the objects, words and barcodes name (matched to his pantry, his saved products
// and the groceries key), each with its reason; nothing is added before his tick. Its setup (plain data on every
// Result, r.setup): {pantry: [name], products: [{barcode, name}]}. Its view widgets: checklist {items}; its tally:
// FridgeTally (jarvis.coach.usecases). A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a
// tally out; it reads no pixels, sends nothing and keeps nothing; its words pass the kitchen's not-medical scan
// (jarvis.meals.words). I0: it registers its id and tasks and says it is not built yet; it never counts, reads or
// suggests (never a made-up answer).
const NOT_BUILT = 'This kitchen coach is not built yet.';
JarvisVision.use({
  id: 'fridge', tasks: ['objects', 'text', 'code'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
