// docs/plans/r10-mockups/tools/carepics.js -- the drawn stand-ins for what the phone's camera sees in R10's Care checks
// (screens 3 and 4): a digital thermometer's seven-segment screen on a bedsheet (read, glary, letters, a room's
// temperature) and a bedroom seen from its doorway in flat shapes, with blurred blobs where a face (in a framed photo)
// and personal things (a bag, a book, a laptop) are masked, as the Care pane blurs them on its own canvas before the
// photo is shown (the R10 plan 4.3). Drawn shapes only: no photo, no person, no body, no brand. They are pictures, not
// console chrome, so they keep a home's own colours whatever the theme; what JARVIS adds on top (the corners, the floor
// line, the path, the numbered marks) is drawn by tools/care.js in the console's tokens. Mockups only.
(function () {
  'use strict';
  let n = 0;
  const uid = (p) => `${p}${++n}`;
  const svg = (label, inner, box) => `<svg viewBox="${box || '0 0 640 400'}" role="img" aria-label="${label}" preserveAspectRatio="xMidYMid slice">${inner}</svg>`;

  // ---- seven segments: a digit or letter as the LCD draws it, its unlit segments faint ---------------------------------
  const SEGS = { 0: 'abcdef', 1: 'bc', 2: 'abged', 3: 'abgcd', 4: 'fgbc', 5: 'afgcd', 6: 'afgedc', 7: 'abc', 8: 'abcdefg', 9: 'abcdfg',
    L: 'def', o: 'cdeg', C: 'adef', F: 'aefg', E: 'adefg', r: 'eg', H: 'bcefg', ' ': '' };
  function seg(x0, y0, x1, y1, t) { // a hexagonal bar from (x0,y0) to (x1,y1), horizontal or vertical
    const h = t / 2;
    if (y0 === y1) return `${x0},${y0} ${x0 + h},${y0 - h} ${x1 - h},${y0 - h} ${x1},${y0} ${x1 - h},${y0 + h} ${x0 + h},${y0 + h}`;
    return `${x0},${y0} ${x0 + h},${y0 + h} ${x0 + h},${y1 - h} ${x0},${y1} ${x0 - h},${y1 - h} ${x0 - h},${y0 + h}`;
  }
  function glyph(ch, x, y, w, h, t, on, off) {
    const lit = SEGS[ch] || '', g = t * 0.8, m = y + h / 2; // g: the small gap an LCD leaves between segments
    const parts = { a: seg(x + g, y, x + w - g, y, t), d: seg(x + g, y + h, x + w - g, y + h, t), g: seg(x + g, m, x + w - g, m, t),
      f: seg(x, y + g, x, m - g, t), b: seg(x + w, y + g, x + w, m - g, t), e: seg(x, m + g, x, y + h - g, t), c: seg(x + w, m + g, x + w, y + h - g, t) };
    return Object.entries(parts).map(([k, pts]) => `<polygon points="${pts}" fill="${lit.includes(k) ? on : off}"/>`).join('');
  }
  /** The screen's line: digits (and one decimal point), then the degree mark and the C or F glyph at its right end. */
  function lcdLine(text, unit, x, y) {
    const on = '#1C2A22', off = 'rgba(28,42,34,.06)', W = 46, H = 86, T = 10, gap = 22;
    let out = '', cx = x;
    for (const ch of text) {
      if (ch === '.') { out += `<rect x="${cx - gap / 2 - 5}" y="${y + H - 6}" width="10" height="10" fill="${on}"/>`; continue; }
      out += glyph(ch, cx, y, W, H, T, on, off);
      cx += W + gap;
    }
    if (unit) {
      out += `<circle cx="${cx + 2}" cy="${y + 7}" r="6" fill="none" stroke="${on}" stroke-width="4"/>`;
      out += glyph(unit, cx + 18, y + 2, 26, 46, 7, on, off);
    }
    return out;
  }
  /** A bedsheet, close up (the thermometer lies on it). */
  function sheet(id) {
    return `<defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#C9D3DC"/><stop offset="1" stop-color="#AEBAC6"/></linearGradient></defs>` +
      `<rect width="640" height="400" fill="url(#${id})"/>` +
      '<path d="M-20 60c140 30 260-10 400 20s220 10 280-10M-20 340c160-30 300 20 420-6s180-20 260 0" stroke="#9EABB8" stroke-width="14" fill="none" opacity=".45" stroke-linecap="round"/>' +
      '<path d="M0 0h640v400H0z" fill="none"/>';
  }
  /** A digital thermometer lying on a bedsheet, its screen up. opts.text ('37.8'), opts.unit ('C' | 'F' | ''),
   *  opts.glare (a lamp's glare over the screen), opts.thumb (a 4:3 crop on the screen, for a card's small copy). */
  function thermo(opts) {
    const o = opts || {}, b = uid('tb'), s = uid('ts'), gl = uid('tg');
    const label = o.glare ? 'A thermometer on a bedsheet; a lamp’s glare covers its screen'
      : `A thermometer on a bedsheet; its screen shows ${o.text}${o.unit ? ' degrees ' + o.unit : ''}`;
    const glare = o.glare ? `<defs><radialGradient id="${gl}"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".96"/><stop offset=".55" stop-color="#FFFFFF" stop-opacity=".7"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient></defs>` +
      `<ellipse cx="300" cy="196" rx="150" ry="84" fill="url(#${gl})"/>` : '';
    return svg(label, sheet(s) +
      `<defs><linearGradient id="${b}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FBFCFD"/><stop offset="1" stop-color="#D9DEE3"/></linearGradient></defs>` +
      '<g transform="rotate(-3 320 200)">' +
      // the probe and its metal tip, then the body, the screen's window, the screen, the one button
      '<path d="M-10 186h70v28h-70z" fill="#C9CED3"/><path d="M-30 190h24a10 10 0 0 1 0 20h-24z" fill="#A7AEB5"/>' +
      `<rect x="40" y="118" width="590" height="164" rx="70" fill="url(#${b})" stroke="#AEB6BE" stroke-width="3"/>` +
      '<rect x="172" y="136" width="316" height="128" rx="14" fill="#5E6B72"/>' +
      '<rect x="182" y="146" width="296" height="108" rx="8" fill="#B9C6B2"/>' +
      lcdLine(o.text || '', o.unit || '', 204, 156) +
      '<circle cx="556" cy="200" r="26" fill="#3F7CB5" stroke="#2D5F8C" stroke-width="3"/><circle cx="556" cy="200" r="15" fill="none" stroke="#9FC2E3" stroke-width="2"/>' +
      '</g>' + glare, o.thumb ? '140 84 380 285' : '');
  }

  // ---- a bedroom from its doorway (screen 4) ---------------------------------------------------------------------------
  /** Flat shapes in one-point perspective: the floor below the back wall (55 % down), a bed on the right, a chair in
   *  the way, a cat on the path, a bag by the bed, a rug by the door, a lamp; a framed photo on the wall (its face
   *  masked), a book and a laptop: every face and personal thing a blurred blob. opts.dim: an evening's low light. */
  function room(opts) {
    const o = opts || {}, f = uid('bl'), fl = uid('fl'), w = uid('wl');
    const planks = [150, 230, 300, 360, 420, 490].map((x) => `<path d="M${320 + (x - 320) * 0.32} 220L${x * 1.6 - 192} 400" stroke="#8E6A47" stroke-width="2" opacity=".7"/>`).join('');
    const blob = (cx, cy, rx, ry, fill) => `<ellipse cx="${cx}" cy="${cy}" rx="${rx}" ry="${ry}" fill="${fill}" filter="url(#${f})"/>`;
    return svg(`A bedroom seen from its doorway${o.dim ? ' in low light' : ''}: a bed on the right, a chair in the way, a cat on the floor, a rug by the door; a framed photo, a bag, a book and a laptop are blurred`,
      `<defs><filter id="${f}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="7"/></filter>` +
      `<linearGradient id="${fl}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#9C7650"/><stop offset="1" stop-color="#B58C63"/></linearGradient>` +
      `<linearGradient id="${w}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6F8399"/><stop offset="1" stop-color="#93A4B6"/></linearGradient></defs>` +
      // the room's box: ceiling, side walls, back wall, floor
      '<path d="M0 0h640L530 40H110z" fill="#E7DED1"/><path d="M0 0l110 40v180L0 400z" fill="#CDBEA8"/><path d="M640 0l-110 40v180l110 180z" fill="#C7B7A0"/>' +
      '<rect x="110" y="40" width="420" height="180" fill="#D9CBB6"/>' +
      `<path d="M0 400l110-180h420l110 180z" fill="url(#${fl})"/>${planks}` +
      '<path d="M110 220h420" stroke="#B8A68C" stroke-width="4"/>' +
      // the window (dusk) and the framed photo on the back wall: the face inside it is masked
      `<rect x="290" y="66" width="120" height="92" rx="3" fill="url(#${w})" stroke="#F3EEE6" stroke-width="7"/><path d="M350 66v92M290 112h120" stroke="#F3EEE6" stroke-width="5"/>` +
      '<rect x="150" y="78" width="62" height="74" rx="2" fill="#F5EFE4" stroke="#7A5B3C" stroke-width="6"/>' + blob(181, 112, 22, 26, '#C99C7E') + blob(181, 112, 26, 30, '#E9DCCB') +
      // the bedside table with its lamp and a book (blurred)
      '<rect x="338" y="176" width="52" height="46" rx="3" fill="#8A6643"/><rect x="338" y="176" width="52" height="8" fill="#9C7650"/>' +
      '<path d="M352 176v-22h24v22" fill="#E9E2D2"/><path d="M346 156l10-26h16l10 26z" fill="#F4E2B8"/>' + blob(380, 172, 12, 6, '#6A4FA0') +
      // the bed: headboard, pillow, blanket, its front face; a laptop on it (blurred)
      '<rect x="404" y="122" width="122" height="78" rx="6" fill="#7B5A3A"/>' +
      '<path d="M398 186h132l78 112H322z" fill="#7393B3"/><path d="M322 298h286v34H322z" fill="#5E7C9A"/>' +
      '<path d="M414 176h96l6 18H408z" fill="#F4F1EA"/>' + blob(470, 238, 38, 18, '#3B4048') + blob(470, 236, 44, 22, '#8EA2B7') +
      // a rug by the door (the camera knows no rugs: his tick)
      '<ellipse cx="170" cy="362" rx="98" ry="26" fill="#B5543C"/><ellipse cx="170" cy="362" rx="74" ry="17" fill="none" stroke="#E7B36A" stroke-width="5"/>' +
      // a chair in the way
      '<path d="M232 228h62v58h-62z" fill="#6B4A2E"/><path d="M240 236h46M240 250h46M240 264h46" stroke="#8B6544" stroke-width="5"/>' +
      '<path d="M222 286h82l6 16h-94z" fill="#7C5636"/><path d="M226 302v44M302 302v44M238 302v30M290 302v30" stroke="#5A3D25" stroke-width="7" stroke-linecap="round"/>' +
      // a bag on the floor by the bed (a personal thing: blurred)
      blob(352, 352, 26, 22, '#2F4F3E') + blob(352, 350, 30, 26, '#6E8A6A') +
      // a cat on the path
      '<ellipse cx="300" cy="372" rx="30" ry="14" fill="#5B5550"/><circle cx="268" cy="360" r="12" fill="#5B5550"/><path d="M259 352l3-12 7 8zM272 349l6-10 3 12z" fill="#5B5550"/>' +
      '<path d="M330 370c16-4 22-16 18-26" stroke="#5B5550" stroke-width="6" fill="none" stroke-linecap="round"/>' +
      (o.dim ? '<rect width="640" height="400" fill="#10141F" opacity=".34"/><ellipse cx="364" cy="150" rx="60" ry="44" fill="#FFE9B0" opacity=".14"/>' : ''));
  }

  window.R10PIC = Object.freeze({ thermo, room });
}());
