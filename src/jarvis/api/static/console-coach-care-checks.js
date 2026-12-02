// src/jarvis/api/static/console-coach-care-checks.js -- R10 I0 stub, R10 builder D's from then on (docs/plans/r10-care.md
// sections 4.3, 4.6, 4.8, 9 screens 3 to 7; seam S11): the Care pane's second part, imported by console-coach-care.js. It
// draws the six checks: each names its person before Start, starts the camera only from Start, takes one frame on his tap
// and stops the camera, blurs faces and personal things before a photo is shown, and empties the photo on Confirm,
// Retake or Back. The bed incline reads `devicemotion` here (only while its check is open, after his tap on Zero or
// Measure) and hands the samples to console-coach-tilt.js. A part of a PIXEL pane: it may hand a photo to
// JarvisVision.still and read JarvisVision.tally; it keeps nothing before Confirm.
//   mount(host, P, K) -> {stop()}   host: its element; P: the Camera panel's builders; K: the Care pane's kit
// I0: it says it is not built yet.
export const NOT_BUILT = 'The care checks are not built yet.';
export function mount(host, P, K) {
  if (host) host.replaceChildren(P && typeof P.mk === 'function' ? P.mk('p', 'snote', NOT_BUILT) : document.createTextNode(NOT_BUILT));
  return Object.freeze({ stop() {} });
}
