// docs/plans/r8-2-mockups/tools/hands.js -- the drawn hands for the R8.2 mockups: a plain silhouette glyph for each
// gesture (in currentColor, so every theme and Day and Night draw it in the console's own ink), and the 21 hand points
// as Practice draws them (lines and dots on the console's well, never a picture). Drawings only: no photo, no person.
// window.R82H = { glyph(name, label) -> '<svg>', skeleton(shape) -> '<svg>' }.
(function () {
  'use strict';
  const F = 'fill="currentColor"';
  const L = (x1, y1, x2, y2, w) => `<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="currentColor" stroke-width="${w || 4.2}" stroke-linecap="round"/>`;
  // an open hand, palm to the camera: four fingers up, the thumb out to the side
  const open = `<rect x="12" y="18" width="16" height="14" rx="5" ${F}/>` + L(14.2, 19, 14.2, 8) + L(18.4, 19, 18.4, 5.6) + L(22.6, 19, 22.6, 6.8) +
    L(26.4, 21, 26.4, 10.4, 3.8) + L(12.6, 26, 6.6, 19.6) + `<rect x="14.5" y="30" width="11" height="6" rx="2" ${F}/>`;
  // a fist, knuckles to the camera
  const fist = `<rect x="11.5" y="14.5" width="17" height="16" rx="6" ${F}/>` + [13.7, 17.9, 22.1, 26.3].map((x) => `<circle cx="${x}" cy="15.4" r="2.5" ${F}/>`).join('') +
    `<rect x="14.5" y="29" width="11" height="7" rx="2" ${F}/>`;
  // a closed hand side on, the thumb up (thumb down: the same, turned over): the palm, four curled fingers as rows
  const thumb = `<rect x="9.5" y="17" width="10" height="16" rx="4" ${F}/>` + L(13.4, 18.5, 13.4, 5.2, 5.4) +
    [18.6, 22.6, 26.6, 30.4].map((y, i) => `<rect x="15.5" y="${y - 1.7}" width="${15.2 - i * 0.9}" height="3.4" rx="1.7" ${F}/>`).join('') +
    `<rect x="10.5" y="31" width="9" height="6.5" rx="2" ${F}/>`;
  // a closed hand, the index finger up (point down: turned over): the palm, the folded fingers' knuckles, the thumb
  const point = `<rect x="11.5" y="18" width="17" height="14" rx="5" ${F}/>` + L(15.2, 19, 15.2, 3.6, 4.6) +
    [20, 24.2].map((x) => `<circle cx="${x}" cy="18.6" r="2.6" ${F}/>`).join('') + L(12, 25.5, 7.6, 21.2, 4) +
    `<rect x="14.5" y="30.5" width="11" height="6.5" rx="2" ${F}/>`;
  const arrow = (dir) => dir < 0
    ? `<path d="M31 37.2H9.5M14 33l-4.5 4.2 4.5 4.2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>`
    : `<path d="M9 37.2h21.5M26 33l4.5 4.2-4.5 4.2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>`;
  const shrink = (inner, x, y, k) => `<g transform="translate(${x} ${y}) scale(${k})">${inner}</g>`;
  const flipV = (inner) => `<g transform="translate(0 40) scale(1 -1)">${inner}</g>`;
  const SHAPES = {
    wake: shrink(open, -1, 6, 0.62) + `<path d="M17.4 21h5.4M20.6 18.2l2.6 2.8-2.6 2.8" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>` + shrink(fist, 16, 7, 0.62),
    stop: open,
    yes: thumb,
    no: flipV(thumb),
    next: shrink(open, 7, 0, 0.8) + arrow(-1),
    back: shrink(open, 7, 0, 0.8) + arrow(1),
    up: point,
    down: flipV(point),
    fist,
  };
  function glyph(name, label) {
    const inner = SHAPES[name] || SHAPES.stop;
    const vb = name === 'next' || name === 'back' ? '0 0 40 44' : '0 0 40 40';
    return `<svg class="r82-hand" viewBox="${vb}" ${label ? `role="img" aria-label="${label}"` : 'aria-hidden="true"'}>${inner}</svg>`;
  }

  // the 21 points (MediaPipe's order: wrist 0; thumb 1-4; index 5-8; middle 9-12; ring 13-16; little 17-20), 0..100
  const POINTS = {
    open: [[50, 92], [36, 84], [26, 74], [19, 64], [13, 56], [38, 56], [35, 40], [33, 29], [32, 19], [49, 54], [49, 36], [49, 24], [49, 13],
      [60, 56], [62, 40], [63, 29], [64, 20], [70, 60], [74, 48], [76, 40], [78, 32]],
    yes: [[52, 94], [40, 84], [33, 68], [30, 52], [29, 34], [44, 58], [64, 56], [70, 64], [62, 69], [46, 66], [67, 65], [72, 73], [63, 77],
      [48, 74], [67, 74], [71, 81], [62, 84], [50, 81], [65, 83], [68, 89], [60, 91]],
    none: [],
  };
  const BONES = [[0, 1], [1, 2], [2, 3], [3, 4], [0, 5], [5, 6], [6, 7], [7, 8], [5, 9], [9, 10], [10, 11], [11, 12], [9, 13], [13, 14], [14, 15], [15, 16],
    [13, 17], [0, 17], [17, 18], [18, 19], [19, 20]];
  function skeleton(shape) {
    const p = POINTS[shape] || [];
    const bones = p.length ? BONES.map(([a, b]) => `<line x1="${p[a][0]}" y1="${p[a][1]}" x2="${p[b][0]}" y2="${p[b][1]}"/>`).join('') : '';
    const dots = p.map(([x, y], i) => `<circle cx="${x}" cy="${y}" r="${i === 0 ? 2.6 : 1.9}"/>`).join('');
    return `<svg class="r82-bones" viewBox="0 0 100 100" aria-hidden="true"><g class="b">${bones}</g><g class="d">${dots}</g></svg>`;
  }
  window.R82H = Object.freeze({ glyph, skeleton });
}());
