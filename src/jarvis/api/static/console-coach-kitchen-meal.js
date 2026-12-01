// src/jarvis/api/static/console-coach-kitchen-meal.js -- R9 I0 stub, R9 builder E's from then on (docs/plans/r9-kitchen.md
// sections 4.4, 4.5, 4.7, 4.8; seam S11): the Kitchen pane's first part, imported by console-coach-kitchen.js (E's split
// so no file passes 800 lines). It draws Meal (row 241: the photo, the top 5 or "Name this dish", Confirm, Correct,
// Retake, "Ask Claude about this dish" after its price card; then the plate, row 245), Label (row 242), Pantry (row 175:
// the proposed list to tick, then "Add to my pantry"), Basket (row 251) and Jar (row 253: a live look with a big Stop,
// spoken through the browser voice). A part of a PIXEL pane: it may hand a photo to JarvisVision.still and read
// JarvisVision.tally; it keeps nothing before Confirm and asks the server only through the pane's kit.
//   mount(host, P, K) -> {stop()}   host: its element; P: the Camera panel's builders; K: the Kitchen pane's kit
// I0: it says it is not built yet.
export const NOT_BUILT = 'Meals, labels, the pantry, the basket and the jar are not built yet.';
export function mount(host, P, K) {
  if (host) host.replaceChildren(P && typeof P.mk === 'function' ? P.mk('p', 'snote', NOT_BUILT) : document.createTextNode(NOT_BUILT));
  return Object.freeze({ stop() {} });
}
