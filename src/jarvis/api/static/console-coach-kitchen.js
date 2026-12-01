// src/jarvis/api/static/console-coach-kitchen.js -- R9 I0 stub, R9 builder E's from then on (docs/plans/r9-kitchen.md
// sections 4.8, 4.10, 6; seam S11; the mockups in docs/plans/r9-mockups/, which E follows unless the owner objects).
// Camera -> Kitchen, a PIXEL pane (tests/test_r13_seams.py PANELS) mounted through the Camera panel's mode hook:
// window.JarvisCameraModes.register('kitchen', {mount(host, P), stop()}) (one pixel mode at a time; it stops when its tab
// or the panel goes). Loaded by console-r7.js; opened by the Camera tab, the deep link ?do=kitchen (open, never act),
// Helpers -> Kitchen's "Log a meal" and "Jarvis, log my meal" (never a photo by voice). What it holds (E's, from the
// mockups): the picker (Meal, Label, Pantry, Measures, Basket, Jar, Seal); the camera tap (JarvisCamera, its one door:
// the camera starts only from a tap, the "Camera on" chip while live); the "Is this right?" card (Confirm, Correct,
// Retake): NOTHING is kept before Confirm; the price card of the paid check (GET /v1/kitchen/ask?kind=, then POST
// /v1/kitchen/ask: the only time a photo leaves the phone, on his tap, D4, ADR-66; not offered with No-AI on); and the
// results. A photo coach runs through JarvisVision.still(taskIds, photo, {uses: [id], setup}) and is read through
// JarvisVision.tally(id) (ADR-65); the jar's look through JarvisVision.live(['text', 'objects'], {uses: ['jar'], rate:
// 2}) with a big Stop ("Jarvis, stop looking" and "Jarvis, cameras off" end it). It asks the server only /v1/kitchen,
// /v1/coach/results (a coach's tally) and /v1/coach/routines, through JarvisMobile.api, and NOTHING before sign-in
// (jarvis:ready). Words from the server, a packet or a jar are shown with textContent, never obeyed.
// Its parts (E's split so no file passes 800 lines), each `mount(host, P, K) -> {stop()}` with K this pane's kit:
//   console-coach-kitchen-meal.js     Meal, Label, Pantry, Basket, Jar
//   console-coach-kitchen-measure.js  Measures (fill level, ripeness, trim, browning) and Seal (console-coach-gasket.js)
// and its stylesheet console-kitchen.css (places only; the console's own components and colours, never new ones).
// It speaks only through console-voice-safety.js (S16, row 400: a safety line is spoken even with Voice off).
// The use cases' modules load lazily from USES (each registers itself with JarvisVision.use); E keeps every load below
// (tests/test_r51_console_assets_linked.py and tests/test_r9_console_seams.py read them). ASCII source.
// I0: the mode registers and says the pane is not built yet; it starts no camera, runs no task and asks nothing.
const USES = Object.freeze({
  'dish': () => import('./console-coach-dish.js'),
  'plate': () => import('./console-coach-plate.js'),
  'label': () => import('./console-coach-label.js'),
  'fridge': () => import('./console-coach-fridge.js'),
  'fill': () => import('./console-coach-fill.js'),
  'ripeness': () => import('./console-coach-ripe.js'),
  'trim': () => import('./console-coach-trim.js'),
  'browning': () => import('./console-coach-browning.js'),
  'basket': () => import('./console-coach-basket.js'),
  'jar': () => import('./console-coach-jar.js'),
});
const PARTS = Object.freeze({
  meal: () => import('./console-coach-kitchen-meal.js'),
  measure: () => import('./console-coach-kitchen-measure.js'),
});
const GASKET = () => import('./console-coach-gasket.js'); // the seal's pure rule (the measure part's)
const SAFETY_VOICE = () => import('./console-voice-safety.js'); // S16 (row 400): the one speak(), safety lines too
const CSS = '/static/console-kitchen.css';
const NOT_BUILT = 'The Kitchen pane is not built yet. Your other camera panes work as before.';

function style() {
  if (document.querySelector('link[href="' + CSS + '"]')) return;
  const css = document.createElement('link');
  css.rel = 'stylesheet';
  css.href = CSS;
  document.head.append(css);
}
function mount(host, P) {
  style();
  if (!host) return;
  host.replaceChildren(P && typeof P.mk === 'function' ? P.mk('p', 'snote', NOT_BUILT) : document.createTextNode(NOT_BUILT));
}
function stop() {}
function join() { const modes = window.JarvisCameraModes; return !!(modes && modes.register('kitchen', { mount, stop })); }
if (!join()) document.addEventListener('jarvis:camera-modes', join, { once: true });
export { USES, PARTS, GASKET, SAFETY_VOICE };
