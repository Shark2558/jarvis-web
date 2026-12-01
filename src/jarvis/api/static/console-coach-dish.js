// src/jarvis/api/static/console-coach-dish.js -- R9 I0 stub, R9 builder A's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 241; seam S11): use case `dish`, the tasks embed, quality (still: the Kitchen pane runs it with
// JarvisVision.still(['embed', 'quality'], photo, {uses: ['dish'], setup})). What it does: the meal photo's dish
// suggestions: the photo's fingerprint (`embed`) against his dish library's, a cosine vote naming the top 5 (learned
// only from his own confirmed meals, on the phone); no match says 'Name this dish', never a guess. Its setup (plain
// data on every Result, r.setup): {library: [{name, prints: [base64]}]} (GET /v1/kitchen/dishes, read once a
// session). Its view widgets: checklist {items} (the top 5), tip {text}; its tally: DishTally
// (jarvis.coach.usecases). A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out;
// it reads no pixels, sends nothing and keeps nothing; its words pass the kitchen's not-medical scan
// (jarvis.meals.words). I0: it registers its id and tasks and says it is not built yet; it never counts, reads or
// suggests (never a made-up answer).
const NOT_BUILT = 'This kitchen coach is not built yet.';
JarvisVision.use({
  id: 'dish', tasks: ['embed', 'quality'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
