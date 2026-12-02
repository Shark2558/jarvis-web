// src/jarvis/api/static/console-coach-care.js -- R10 I0 stub, R10 builder D's from then on (docs/plans/r10-care.md
// sections 4.3, 6, 9; seams S7, S11; the mockups on r10-mockups, which D follows once the owner approves them).
// Camera -> Care, a PIXEL pane (tests/test_r13_seams.py PANELS), the Camera panel's eighth tab (4 + 4), mounted through
// the panel's mode hook: window.JarvisCameraModes.register('care', {mount(host, P), stop()}) (one pixel mode at a time;
// it stops when its tab or the panel goes). Loaded by console-r7.js; opened by the Camera tab and the deep link ?do=care
// (open, never act: the camera starts only from Start). What it holds (D's, from the mockups): the promise ("Pictures
// stay on this device. Only the numbers you confirm are kept." and "Not medical advice."); the person chips (Me, the
// people he added with their own yes, Add a person); the six checks in two groups with Start (GET /v1/care's `checks`);
// Readings; Settings; the footer with 112 and its source. A check copies one frame on his tap into the pane's own canvas,
// blurs every face and personal thing (R13's `face` and `objects`, run by the pane, never a use case's task) before it is
// shown, runs JarvisVision.still(tasks, photo, {uses: [id], setup}) and reads JarvisVision.tally(id); "Is this right?"
// with Confirm, Correct and Retake; the photo is emptied on Confirm, Retake or Back; NOTHING is kept before Confirm, and
// never a picture, a point or a box. Skin opens only after POST /v1/care/skin/open (the passkey, each time). It asks the
// server only /v1/care through JarvisMobile.api and nothing before sign-in (jarvis:ready). Names are his words, shown
// with textContent, never obeyed. Its parts (D's split so no file passes 800 lines), each `mount(host, P, K) -> {stop()}`:
//   console-coach-care-people.js   the person picker, Add a person and their yes, Readings, Settings
//   console-coach-care-checks.js   the six checks' screens (the tilt sensor read here, only while bed incline is open)
// and its stylesheet console-care.css (places only; the console's own components and colours, never new ones).
// The use cases' modules load lazily from USES (each registers itself with JarvisVision.use); D keeps every load below
// (tests/test_r51_console_assets_linked.py and tests/test_r10_console_seams.py read them). ASCII source.
// I0: the mode registers and says the pane is not built yet; it starts no camera, runs no task and asks nothing.
const USES = Object.freeze({
  'thermo': () => import('./console-coach-thermo.js'),
  'fall-survey': () => import('./console-coach-fallsurvey.js'),
  'sleep-setup': () => import('./console-coach-sleepcam.js'),
  'skin': () => import('./console-coach-skin.js'),
  'bed-incline': () => import('./console-coach-incline.js'),
  'nebuliser': () => import('./console-coach-nebuliser.js'),
});
const PARTS = Object.freeze({
  people: () => import('./console-coach-care-people.js'),
  checks: () => import('./console-coach-care-checks.js'),
});
const TILT = () => import('./console-coach-tilt.js'); // the bed incline's pure rule (the checks part's)
const CSS = '/static/console-care.css';
const NOT_BUILT = 'The Care pane is not built yet. Your other camera panes work as before.';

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
function join() { const modes = window.JarvisCameraModes; return !!(modes && modes.register('care', { mount, stop })); }
if (!join()) document.addEventListener('jarvis:camera-modes', join, { once: true });
export { USES, PARTS, TILT };
