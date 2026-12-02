// docs/plans/r10-mockups/tools/pics-b.js -- R10 mockup agent M2: the drawn stand-ins for what the phone's camera sees in
// screens 5 to 7 (R9.1's pics.js drew the kitchen; these replace it). Drawn shapes only: no photo, no person, no brand,
// no body. A bedroom from the sleep-study camera's spot (a blanket on the bed, a BLURRED BLOB where a face is, a blurred
// blob over a personal thing: the plan's 4.3 masking, shown as the screen would show it), by day, by night (an infrared
// grey picture) and too dark; a bed from the side for the photo way of the bed incline; the four nebuliser parts on a
// plain surface and the kit put together; for skin only a NEUTRAL placeholder (a plain grey field, a white paper and a
// grey disc where the stoma is: no skin colour, no body). Pictures keep their own colours whatever the theme; what JARVIS
// draws on top (taps, lines, the oval, the corners) is drawn in the console's tokens by tools/care-b.js.
// Mockups only: nothing here is product code.
(function () {
  'use strict';
  let n = 0;
  const uid = (p) => `${p}${++n}`;
  const svg = (label, inner) => `<svg viewBox="0 0 640 400" role="img" aria-label="${label}" preserveAspectRatio="xMidYMid slice">${inner}</svg>`;
  const blur = (id, sd) => `<filter id="${id}" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="${sd}"/></filter>`;

  // ---- the bedroom, from where the sleep-study camera will stand (high, at the bed's foot) ---------------------------
  const DAY = { wall: '#D9D2C5', floor: '#A98C6B', board: '#7A5636', sheet: '#F2EFE8', frame: '#8A6748', pillow: '#FFFFFF', blanket: '#6F8FB8', fold: '#5E7CA3',
    sky: '#BFE0F2', sill: '#F4F1EA', table: '#8C6A4A', shade: '#F3E3B0', lampBase: '#5B4A3A', blob: '#B7AEA2', rug: '#7C8C6E' };
  const IR = { wall: '#3B3B3B', floor: '#2C2C2C', board: '#575757', sheet: '#A3A3A3', frame: '#4A4A4A', pillow: '#C2C2C2', blanket: '#858585', fold: '#747474',
    sky: '#1F1F1F', sill: '#4E4E4E', table: '#454545', shade: '#5C5C5C', lampBase: '#3A3A3A', blob: '#9A9A9A', rug: '#353535' };
  const DARK = { wall: '#121314', floor: '#0D0E0F', board: '#17181A', sheet: '#1B1C1E', frame: '#141517', pillow: '#1E1F21', blanket: '#18191B', fold: '#151618',
    sky: '#0B0C0D', sill: '#161719', table: '#121315', shade: '#1A1B1D', lampBase: '#101112', blob: '#1D1E20', rug: '#101112' };
  /** o: {night: false | 'ir' | 'dark', shift: px to the left (the bed cut off on the left), empty: nobody on the bed} */
  function bedroom(o) {
    const opt = o || {}, c = opt.night === 'ir' ? IR : opt.night === 'dark' ? DARK : DAY, b = uid('bb'), b2 = uid('bs');
    const dx = -(opt.shift || 0);
    const person = opt.empty ? '' :
      // the blanket over someone lying on their back, head on the pillow (the head itself is never drawn: a blurred blob)
      `<path d="M226 238c30-14 158-14 188 0 14 40 30 92 40 128H186c10-36 26-88 40-128z" fill="${c.blanket}"/>` +
      `<path d="M262 262c22 10 94 10 116 0M240 318c40 12 120 12 160 0" stroke="${c.fold}" stroke-width="5" fill="none" stroke-linecap="round"/>` +
      `<ellipse cx="320" cy="212" rx="34" ry="28" fill="${c.blob}" filter="url(#${b})"/>`;
    const label = opt.night === 'dark' ? 'The bedroom at night, too dark to see the bed' : opt.night === 'ir' ? 'The bedroom at night in the camera’s grey night view: the bed stands out from the room'
      : 'The bedroom by day from the camera’s spot: the bed, ' + (opt.empty ? 'nobody on it' : 'someone lying under a blanket with the face blurred') + ', a lamp and a bedside table' + (opt.shift ? ', the bed cut off on the left' : '');
    return svg(label, `<defs>${blur(b, 9)}${blur(b2, 6)}</defs>` +
      `<rect width="640" height="400" fill="${c.floor}"/><g transform="translate(${dx} 0)">` +
      `<rect x="-200" width="1040" height="232" fill="${c.wall}"/><path d="M-200 232H840" stroke="${c.frame}" stroke-width="4" opacity=".5"/>` +
      // the window, the bedside table and its lamp; a phone on the table (a personal thing: blurred)
      `<rect x="34" y="38" width="118" height="116" rx="4" fill="${c.sill}"/><rect x="44" y="48" width="98" height="96" fill="${c.sky}"/><path d="M93 48v96M44 96h98" stroke="${c.sill}" stroke-width="5"/>` +
      `<rect x="470" y="168" width="78" height="86" rx="4" fill="${c.table}"/><path d="M476 210h66" stroke="${c.frame}" stroke-width="3" opacity=".6"/>` +
      `<rect x="500" y="150" width="14" height="20" fill="${c.lampBase}"/><path d="M486 112h42l10 40h-62z" fill="${c.shade}"/>` +
      `<ellipse cx="534" cy="162" rx="16" ry="8" fill="${c.blob}" filter="url(#${b2})"/>` +
      // the bed: its headboard, the mattress in perspective, the pillow, the frame at the foot
      `<rect x="198" y="104" width="244" height="96" rx="10" fill="${c.board}"/>` +
      `<path d="M200 196h240l84 182H116z" fill="${c.sheet}"/><path d="M116 378h408v22H116z" fill="${c.frame}"/>` +
      `<ellipse cx="320" cy="206" rx="86" ry="22" fill="${c.pillow}"/>${person}` +
      `<path d="M60 372c30-14 70-14 96 0" stroke="${c.rug}" stroke-width="10" fill="none" opacity=".7" stroke-linecap="round"/></g>`);
  }

  // ---- the bed from the side, for the photo way of the bed incline (D9) ------------------------------------------------
  const HINGE = [262, 236], BACK = 176;
  /** The adjustable bed seen side on, its backrest raised by deg; -> the svg. Taps are drawn by care-b.js (bedTaps). */
  function bedSide(deg) {
    const a = deg;
    return svg(`A bed seen from its side, the backrest raised to about ${Math.round(deg)} degrees`,
      `<rect width="640" height="400" fill="#DDD6CA"/><rect y="302" width="640" height="98" fill="#B49877"/><path d="M0 302H640" stroke="#8C7255" stroke-width="3"/>` +
      `<rect x="470" y="70" width="120" height="150" rx="4" fill="#EEE9DF" stroke="#C9C0B1" stroke-width="3"/><path d="M530 70v150M470 145h120" stroke="#C9C0B1" stroke-width="3"/>` +
      // the frame and its legs
      `<rect x="96" y="252" width="480" height="20" rx="4" fill="#7D8A96"/><rect x="110" y="272" width="12" height="32" fill="#5F6B76"/><rect x="550" y="272" width="12" height="32" fill="#5F6B76"/>` +
      // the flat part of the mattress
      `<rect x="${HINGE[0]}" y="220" width="300" height="32" rx="6" fill="#F1ECE2" stroke="#B9AF9F" stroke-width="2"/>` +
      // the backrest, raised about the hinge, with its pillow
      `<g transform="rotate(${a} ${HINGE[0]} ${HINGE[1]})"><rect x="${HINGE[0] - BACK}" y="220" width="${BACK}" height="32" rx="6" fill="#F1ECE2" stroke="#B9AF9F" stroke-width="2"/>` +
      `<rect x="${HINGE[0] - BACK + 14}" y="200" width="70" height="22" rx="10" fill="#FFFFFF" stroke="#D3CCBF" stroke-width="2"/></g>` +
      `<circle cx="${HINGE[0]}" cy="${HINGE[1]}" r="6" fill="#5F6B76"/>`);
  }
  /** Where the four taps sit on bedSide(deg), in percent of the picture: two on the backrest's top edge, two on the flat. */
  function bedTaps(deg) {
    const r = deg * Math.PI / 180, top = 220, pt = (d) => [HINGE[0] - d * Math.cos(r) + (HINGE[1] - top) * Math.sin(r), HINGE[1] - d * Math.sin(r) - (HINGE[1] - top) * Math.cos(r)];
    const pc = ([x, y]) => [Math.round(x / 6.4 * 10) / 10, Math.round(y / 4 * 10) / 10];
    return [pc(pt(BACK - 30)), pc(pt(40)), pc([HINGE[0] + 70, top]), pc([HINGE[0] + 260, top])];
  }

  // ---- the nebuliser's parts, each alone on a plain surface, and the kit put together (D10) ------------------------------
  const SURF = (id) => `<defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#EFEBE4"/><stop offset="1" stop-color="#E2DDD4"/></linearGradient></defs><rect width="640" height="400" fill="url(#${id})"/>`;
  const SHADOW = (cx, cy, rx, ry) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="#000" opacity=".1"/>`;
  const PART = {
    cup: (x, y) => `${SHADOW(x, y + 92, 64, 12)}<rect x="${x - 50}" y="${y - 70}" width="100" height="150" rx="22" fill="#D7E8F0" fill-opacity=".85" stroke="#7FA6B8" stroke-width="4"/>` +
      `<rect x="${x - 58}" y="${y - 86}" width="116" height="26" rx="10" fill="#B9D4E1" stroke="#7FA6B8" stroke-width="4"/><rect x="${x - 14}" y="${y - 122}" width="28" height="38" rx="6" fill="#B9D4E1" stroke="#7FA6B8" stroke-width="4"/>` +
      `<rect x="${x - 9}" y="${y + 78}" width="18" height="26" rx="4" fill="#B9D4E1" stroke="#7FA6B8" stroke-width="4"/><path d="M${x - 34} ${y - 30}v70" stroke="#FFFFFF" stroke-width="6" opacity=".7" stroke-linecap="round"/>`,
    mask: (x, y) => `${SHADOW(x, y + 96, 96, 14)}<path d="M${x - 44} ${y - 84}c20-12 68-12 88 0l40 120c8 34-24 56-84 56s-92-22-84-56z" fill="#CFE6EE" fill-opacity=".85" stroke="#6F9AAE" stroke-width="4"/>` +
      `<path d="M${x - 30} ${y - 60}c14-8 46-8 60 0l26 84" stroke="#FFFFFF" stroke-width="5" fill="none" opacity=".7" stroke-linecap="round"/><rect x="${x - 16}" y="${y + 86}" width="32" height="22" rx="6" fill="#B9D4E1" stroke="#6F9AAE" stroke-width="4"/>` +
      `<path d="M${x - 92} ${y + 16}c-60-10-70-90 0-120M${x + 92} ${y + 16}c60-10 70-90 0-120" stroke="#5E6C78" stroke-width="7" fill="none" stroke-linecap="round"/>`,
    tubing: (x, y) => `${SHADOW(x, y + 70, 150, 14)}<path d="M${x - 170} ${y + 40}c40-90 120-110 170-60s20 120-60 110-90-90 0-130 190-10 180 80" stroke="#7FA6B8" stroke-width="16" fill="none" stroke-linecap="round"/>` +
      `<path d="M${x - 170} ${y + 40}c40-90 120-110 170-60s20 120-60 110-90-90 0-130 190-10 180 80" stroke="#D3E5EE" stroke-width="10" fill="none" stroke-linecap="round"/>`,
    compressor: (x, y) => `${SHADOW(x, y + 96, 140, 16)}<rect x="${x - 130}" y="${y - 70}" width="260" height="160" rx="22" fill="#F7F7F5" stroke="#9EA3A9" stroke-width="4"/>` +
      `<path d="M${x - 60} ${y - 70}c0-34 120-34 120 0" stroke="#9EA3A9" stroke-width="10" fill="none"/>` +
      `<rect x="${x - 100}" y="${y - 30}" width="46" height="26" rx="6" fill="#5E6C78"/><circle cx="${x + 84}" cy="${y + 20}" r="16" fill="#D7DCE1" stroke="#7E868E" stroke-width="4"/>` +
      `<path d="M${x - 100} ${y + 30}h120M${x - 100} ${y + 46}h120M${x - 100} ${y + 62}h120" stroke="#C7CCD2" stroke-width="4" stroke-linecap="round"/>`,
  };
  const PART_WORDS = { cup: 'The cup', mask: 'The mask', tubing: 'The tubing', compressor: 'The compressor' };
  /** One part alone on the plain surface (the set-up and a review's look). */
  function part(kind) {
    const s = uid('sf');
    return svg(`${PART_WORDS[kind]} alone on a plain surface`, SURF(s) + PART[kind](320, 200));
  }
  /** The kit put together: the compressor, the tubing from its port to the cup, the cup under the mask. */
  function kit() {
    const s = uid('sk');
    return svg('The nebuliser kit put together: the compressor, the tubing to the cup, the cup under the mask', SURF(s) + '<g transform="translate(0 16)">' +
      PART.compressor(170, 270) +
      '<path d="M254 290c60 44 170 52 226 14" stroke="#7FA6B8" stroke-width="16" fill="none" stroke-linecap="round"/>' +
      '<path d="M254 290c60 44 170 52 226 14" stroke="#D3E5EE" stroke-width="10" fill="none" stroke-linecap="round"/>' +
      PART.cup(480, 200).replace(/<ellipse[^>]*opacity=".1"\/>/, '') +
      `<g transform="translate(480 78) scale(.38) translate(-480 -108)">${PART.mask(480, 0).replace(/<ellipse[^>]*opacity=".1"\/>/, '')}</g></g>`);
  }
  /** Where the three joins sit on kit(), in percent: 1 cup to mask, 2 tubing to cup, 3 tubing to compressor. */
  const KIT_JOINS = [[75, 23.5], [75, 79], [39.7, 76.5]];

  // ---- skin: a NEUTRAL placeholder only (plan 4 / D5: never a body image, and no photo on any result) -------------------
  function skinPlaceholder() {
    const g = uid('sg');
    return svg('A neutral stand-in for the photo: a plain grey field, a white paper on the right and a grey disc where the stoma is. No body is drawn.',
      `<defs><radialGradient id="${g}" cx=".45" cy=".5" r=".75"><stop offset="0" stop-color="#A6A6A6"/><stop offset="1" stop-color="#8C8C8C"/></radialGradient></defs>` +
      `<rect width="640" height="400" fill="url(#${g})"/>` +
      '<g transform="rotate(-4 520 130)"><rect x="452" y="54" width="150" height="150" rx="3" fill="#000" opacity=".12" transform="translate(5 6)"/><rect x="452" y="54" width="150" height="150" rx="3" fill="#FAFAF8"/></g>' +
      '<circle cx="270" cy="222" r="88" fill="#7A7A7A"/><circle cx="270" cy="222" r="88" fill="none" stroke="#6C6C6C" stroke-width="4"/>');
  }
  const SKIN_TAPS = { paper: [82, 32], centre: [42.2, 55.5], edge: [55.9, 55.5] }; // percent of the placeholder

  window.R10PIC = Object.freeze({ bedroom, bedSide, bedTaps, part, kit, KIT_JOINS, skinPlaceholder, SKIN_TAPS, PART_WORDS });
}());
