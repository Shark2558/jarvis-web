// docs/plans/r12-mockups/tools/pics.js -- the drawn stand-ins for what the home camera sees, for the home laptop's own
// areas page (the R12 plan's 4.7): a living room in flat shapes, seen from a camera high on a wall (the sofa, a pet's
// bowls, the kitchen counter through an opening, the balcony door, a dog on the floor). No photo, no person, no brand.
// The only colours that are not console tokens are here, inside the drawing: they stand for the room. Mockups only.
(function () {
  'use strict';
  /** The living room, 320 x 200 (16:10, the sub-stream's shape). opts.dog: draw the dog; opts.night: the camera's grey
   *  infrared picture. */
  function room(opts) {
    const o = opts || {};
    const n = !!o.night;
    const c = n ? { wall: '#5c5f63', floor: '#45484c', sofa: '#6b6e72', cush: '#7a7d81', counter: '#727579', top: '#8a8d91', door: '#3a3d41',
      glass: '#4d5054', bowl: '#9a9da1', water: '#85888c', dog: '#b0b3b7', rug: '#505357', frame: '#686b6f', plant: '#5f6266' }
      : { wall: '#d9cdb8', floor: '#b48a5e', sofa: '#4f6f8f', cush: '#6d8bab', counter: '#8a6a4a', top: '#e8e2d6', door: '#7b8a8f',
        glass: '#b9d3df', bowl: '#c0392b', water: '#2e86c1', dog: '#c8995b', rug: '#a0522d', frame: '#6b4f3a', plant: '#4c7a3d' };
    const dog = o.dog ? `<g transform="translate(${o.dogX || 214} ${o.dogY || 150})"><ellipse cx="0" cy="0" rx="17" ry="8" fill="${c.dog}"/>` +
      `<circle cx="16" cy="-6" r="6.5" fill="${c.dog}"/><path d="M19 -11 l4 -5 l1 6 z" fill="${c.dog}"/><rect x="-14" y="5" width="3" height="7" fill="${c.dog}"/>` +
      `<rect x="9" y="5" width="3" height="7" fill="${c.dog}"/><path d="M-17 -2 q-7 -6 -6 -12" stroke="${c.dog}" stroke-width="3" fill="none"/></g>` : '';
    return `<svg viewBox="0 0 320 200" role="img" aria-label="A drawing of a living room seen from the camera: a sofa on the left, a balcony door, the kitchen counter through an opening on the right, the pet's bowls on the floor${o.dog ? ', a dog on the floor' : ''}.">` +
      `<rect width="320" height="200" fill="${c.wall}"/>` +
      `<polygon points="0,118 320,118 320,200 0,200" fill="${c.floor}"/>` +
      // the balcony door (left wall)
      `<rect x="14" y="30" width="58" height="92" fill="${c.door}"/><rect x="20" y="36" width="21" height="80" fill="${c.glass}"/><rect x="45" y="36" width="21" height="80" fill="${c.glass}"/>` +
      // a picture frame and a plant
      `<rect x="118" y="34" width="40" height="28" fill="${c.frame}"/><rect x="122" y="38" width="32" height="20" fill="${c.top}"/>` +
      `<rect x="168" y="104" width="12" height="16" fill="${c.frame}"/><circle cx="174" cy="96" r="12" fill="${c.plant}"/>` +
      // the sofa (left, on the floor)
      `<rect x="78" y="92" width="96" height="44" rx="6" fill="${c.sofa}"/><rect x="84" y="80" width="84" height="22" rx="6" fill="${c.cush}"/>` +
      `<rect x="72" y="96" width="12" height="40" rx="4" fill="${c.sofa}"/><rect x="168" y="96" width="12" height="40" rx="4" fill="${c.sofa}"/>` +
      // a rug
      `<ellipse cx="150" cy="168" rx="70" ry="16" fill="${c.rug}" opacity=".55"/>` +
      // the kitchen opening and its counter (right)
      `<rect x="232" y="22" width="88" height="98" fill="${c.door}" opacity=".45"/><rect x="236" y="80" width="84" height="44" fill="${c.counter}"/>` +
      `<rect x="232" y="74" width="88" height="8" fill="${c.top}"/>` +
      // the pet's bowls
      `<ellipse cx="262" cy="178" rx="10" ry="4" fill="${c.bowl}"/><ellipse cx="286" cy="180" rx="10" ry="4" fill="${c.water}"/>` +
      dog + '</svg>';
  }
  window.R12PIC = Object.freeze({ room });
}());
