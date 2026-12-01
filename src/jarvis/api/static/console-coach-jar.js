// src/jarvis/api/static/console-coach-jar.js -- R9 I0 stub, R9 builder D's from then on (docs/plans/r9-kitchen.md
// section 2.1 row 253; seam S11): use case `jar`, the tasks text, objects (live: the Kitchen pane runs it with
// JarvisVision.live(['text', 'objects'], {uses: ['jar'], rate: 2})). What it does: 'what's in this jar?': a live look
// at 2 a second; the label's main words spoken through the browser voice within 2 s, 'I can't read it.' below a
// score, never a guess named as fact; it keeps nothing. Its setup (plain data on every Result, r.setup): none. Its
// view widgets: big {n, word}, line {text}; its tally: none (keeps nothing) (jarvis.coach.usecases). A use case, held
// to the guard (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends nothing and keeps
// nothing; its words pass the kitchen's not-medical scan (jarvis.meals.words). I0: it registers its id and tasks and
// says it is not built yet; it never counts, reads or suggests (never a made-up answer).
const NOT_BUILT = 'This kitchen coach is not built yet.';
JarvisVision.use({
  id: 'jar', tasks: ['text', 'objects'],
  onResult: (r, state) => state,
  summary: () => ({ view: [{ kind: 'tip', text: NOT_BUILT }], tally: null }),
});
