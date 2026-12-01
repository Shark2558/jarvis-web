// src/jarvis/api/static/console-coach-kitchen-camera.js -- R9.1 builder E (docs/plans/r9-1-kitchen-camera.md v9.1.1
// section 4.9, after the mockups of section 9). Camera -> Kitchen -> Kitchen camera, a part of the Kitchen pane
// (console-coach-kitchen.js loads it: CAMERA). It takes NO pixels: the kitchen camera is read on the home laptop and
// only views (numbers and fixed words) reach this screen, through /v1/kitchen/camera (GET, live every 2 s while open).
// It speaks only through console-voice-safety.js (the boil-over line even with Voice off); his list words are shown
// with textContent, never obeyed. Only the console's own components, colours and fonts (Night and Day).
//   mount(host, K)   draws the section into host with the Kitchen pane's kit K
//   stop()           ends its polling and its screen wake lock
// I0 stub (seam S13): the final API with an honest body ("not built yet"); builder E fills it. ASCII source.
const CSS = '/static/console-kitchen-camera.css';
const NOT_BUILT = 'The kitchen camera section is not built yet.';
function mount(host) {
  const note = document.createElement('p');
  note.className = 'sfine';
  note.textContent = NOT_BUILT;
  host.replaceChildren(note);
}
function stop() {}
export { CSS, NOT_BUILT, mount, stop };
