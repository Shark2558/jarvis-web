// src/jarvis/api/static/console-coach-care-people.js -- R10 I0 stub, R10 builder D's from then on (docs/plans/r10-care.md
// sections 4.3, 4.4, 9 screens 1, 2 and 8; seam S11): the Care pane's first part, imported by console-coach-care.js (D's
// split so no file passes 800 lines). It draws the person chips (Me, the people he added, Add a person), Add a person and
// their yes (the adult statement ticked by the person, the child statement by a parent or guardian; the refusals in the
// server's own words), Remove this person (the passkey), Readings (the chosen person's last 30 days, Delete) and Settings
// (keep days per kind, the thermometer's unit, each person's clinician bed angle). It asks the server only through the
// pane's kit; names are his words, shown with textContent.
//   mount(host, P, K) -> {stop()}   host: its element; P: the Camera panel's builders; K: the Care pane's kit
// I0: it says it is not built yet.
export const NOT_BUILT = 'People, readings and settings are not built yet.';
export function mount(host, P, K) {
  if (host) host.replaceChildren(P && typeof P.mk === 'function' ? P.mk('p', 'snote', NOT_BUILT) : document.createTextNode(NOT_BUILT));
  return Object.freeze({ stop() {} });
}
