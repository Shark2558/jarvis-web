// src/jarvis/api/static/console-coach-kitchen-measure.js -- R9 I0 stub, R9 builder E's from then on (docs/plans/
// r9-kitchen.md sections 4.6, 4.8; seam S11): the Kitchen pane's second part, imported by console-coach-kitchen.js (E's
// split so no file passes 800 lines). It draws Measures (row 250's fill level with its one-time container set-up: an
// empty photo, a full photo and the size in ml, PUT /v1/kitchen/containers/{slot}; a drink he confirms goes to R8's
// water count with Undo; row 252's ripeness with a white-reference tap; row 256's trim yield with optional weights; row
// 258's browning over time) and Seal (row 255's guided paper test through console-coach-gasket.js, with a dated result
// per side and its trend). A part of a PIXEL pane: it may hand a photo to JarvisVision.still and read
// JarvisVision.tally; it keeps nothing before Confirm and asks the server only through the pane's kit.
//   mount(host, P, K) -> {stop()}   host: its element; P: the Camera panel's builders; K: the Kitchen pane's kit
// I0: it says it is not built yet.
export const NOT_BUILT = 'The kitchen measures and the door-seal check are not built yet.';
export function mount(host, P, K) {
  if (host) host.replaceChildren(P && typeof P.mk === 'function' ? P.mk('p', 'snote', NOT_BUILT) : document.createTextNode(NOT_BUILT));
  return Object.freeze({ stop() {} });
}
