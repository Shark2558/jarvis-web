// src/jarvis/api/static/console-coach-plate.js -- R9 I0 stub, R9 builder A's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 245; seam S11): use case `plate`, the tasks colour (still: the Kitchen pane runs it with
// JarvisVision.still(['colour'], photo, {uses: ['plate'], setup})). What it does: the balanced plate: the confirmed
// dishes' food groups from the plate table, the colour split as a first guess he can drag, beside ICMR-NIN's 'My
// Plate for the Day' with its source named; never advice. Its setup (plain data on every Result, r.setup): {groups:
// {dish: {group: share}}, box?}. Its view widgets: bar {items}, line {text}; its tally: PlateTally
// (jarvis.coach.usecases). A use case, held to the guard (tests/r7_jsguard.py): Results in, a view and a tally out;
// it reads no pixels, sends nothing and keeps nothing; its words pass the kitchen's not-medical scan
// (jarvis.meals.words). I0: it registers its id and tasks and says it is not built yet; it never counts, reads or
// suggests (never a made-up answer).
const NOT_BUILT = 'This kitchen coach is not built yet.';
JarvisVision.use({
  id: 'plate', tasks: ['colour'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
