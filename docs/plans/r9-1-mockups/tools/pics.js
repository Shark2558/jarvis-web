// docs/plans/r9-1-mockups/tools/pics.js -- the drawn stand-ins for what the fixed kitchen camera sees from above the
// counter: a packed lunchbox (tiffin), the same box closed with its four clips, the batter jar against the wall tiles,
// and the stove with a pot of milk. Drawn shapes only: no photo, no person, no brand. They are pictures, not console
// chrome, so they keep a kitchen's own colours whatever the theme; what JARVIS adds on top (the boxes, the numbered
// marks, the jar's lines) is drawn by tools/kcam.js in the console's tokens. Mockups only: nothing here is product code.
(function () {
  'use strict';
  let n = 0;
  const uid = (p) => `${p}${++n}`;
  const svg = (label, inner) => `<svg viewBox="0 0 640 400" role="img" aria-label="${label}" preserveAspectRatio="xMidYMid slice">${inner}</svg>`;
  const dots = (pts, r, fill, op) => pts.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"${op ? ` opacity="${op}"` : ''}/>`).join('');
  // a fixed scatter (no randomness: the same picture every time)
  const scatter = (count, w, h, seed) => { const out = []; let s = seed; for (let i = 0; i < count; i += 1) { s = (s * 9301 + 49297) % 233280; const x = s / 233280 * w; s = (s * 9301 + 49297) % 233280; out.push([Math.round(x), Math.round(s / 233280 * h)]); } return out; };

  /** The black granite counter, seen from above (the camera is fixed over it). */
  function counter(id) {
    return `<defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3A3F45"/><stop offset="1" stop-color="#25292E"/></linearGradient></defs>` +
      `<rect width="640" height="400" fill="url(#${id})"/>` + dots(scatter(120, 640, 400, 7), 1.6, '#6B7178', '.55') + dots(scatter(70, 640, 400, 31), 1.1, '#9AA0A6', '.35') +
      '<path d="M0 372h640" stroke="#1B1E22" stroke-width="3" opacity=".6"/>';
  }
  /** The wall behind the counter: white tiles (for the jar, seen from the side). */
  function tiles(y) {
    let t = `<rect width="640" height="${y}" fill="#E9ECEE"/>`;
    for (let x = 0; x <= 640; x += 80) t += `<path d="M${x} 0V${y}" stroke="#C9CED3" stroke-width="2"/>`;
    for (let yy = 0; yy <= y; yy += 80) t += `<path d="M0 ${yy}H640" stroke="#C9CED3" stroke-width="2"/>`;
    return t;
  }
  function steel(id) {
    return `<linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#E6E9EC"/><stop offset=".55" stop-color="#B9C0C7"/><stop offset="1" stop-color="#8E979F"/></linearGradient>`;
  }

  /** The lunchbox, open, from above, with its lid beside it. opts.empty: as he sets it up (empty, no cup, no spoon);
   *  otherwise packed: rice, dal, cabbage thoran, a curd cup (opts.noCurd: the cup's place empty) and a spoon beside. */
  function tiffin(opts) {
    const o = opts || {}, c = uid('ct'), s = uid('st');
    if (o.empty) {
      return svg('The empty lunchbox from above, open, its four compartments empty, its lid beside it', `<defs>${steel(s)}</defs>${counter(c)}` +
        `<rect x="128" y="84" width="372" height="248" rx="22" fill="url(#${s})" stroke="#7E878F" stroke-width="3"/>` +
        '<rect x="142" y="98" width="168" height="134" rx="10" fill="#C7CDD3"/><rect x="322" y="98" width="164" height="104" rx="10" fill="#C7CDD3"/>' +
        '<rect x="142" y="242" width="168" height="76" rx="10" fill="#C7CDD3"/><rect x="322" y="212" width="164" height="106" rx="10" fill="#C7CDD3"/>' +
        '<path d="M150 112h150M330 108h148M150 250h152M330 220h148" stroke="#DDE2E6" stroke-width="3" opacity=".7"/>' +
        `<rect x="524" y="96" width="96" height="238" rx="18" fill="url(#${s})" stroke="#7E878F" stroke-width="3"/><rect x="534" y="108" width="76" height="214" rx="12" fill="none" stroke="#A3ACB4" stroke-width="2"/>` +
        '<rect x="20" y="268" width="88" height="64" rx="6" fill="none" stroke="#C9B458" stroke-width="3" stroke-dasharray="10 6" opacity=".8"/>');
    }
    const grains = scatter(34, 150, 120, 3).map(([x, y]) => `<ellipse cx="${150 + x}" cy="${104 + y}" rx="5" ry="2.1" fill="#E4DDCB" transform="rotate(${(x * 7) % 60 - 30} ${150 + x} ${104 + y})"/>`).join('');
    const curd = o.noCurd ? '<rect x="356" y="214" width="124" height="96" rx="10" fill="#9EA6AE"/><path d="M362 232h112M362 262h112M362 292h112" stroke="#8C949C" stroke-width="2"/>'
      : '<circle cx="418" cy="262" r="46" fill="#D5DADF" stroke="#A9B1B9" stroke-width="3"/><circle cx="418" cy="262" r="38" fill="#FAFAF5"/><path d="M398 252c10-6 26-6 36 2" stroke="#E7E5DA" stroke-width="5" fill="none" stroke-linecap="round"/>';
    return svg(o.noCurd ? 'A packed lunchbox from above: rice, dal and thoran; the curd cup is not in it' : 'A packed lunchbox from above: rice, dal, cabbage thoran and a cup of curd, its lid beside it',
      `<defs>${steel(s)}</defs>${counter(c)}` +
      // the box and its four compartments
      `<rect x="128" y="84" width="372" height="248" rx="22" fill="url(#${s})" stroke="#7E878F" stroke-width="3"/>` +
      '<rect x="142" y="98" width="168" height="134" rx="10" fill="#C7CDD3"/><rect x="322" y="98" width="164" height="104" rx="10" fill="#C7CDD3"/>' +
      '<rect x="142" y="242" width="168" height="76" rx="10" fill="#C7CDD3"/><rect x="322" y="212" width="164" height="106" rx="10" fill="#C7CDD3"/>' +
      // rice
      `<path d="M150 112c40-10 110-8 152 2 6 30 6 80-2 108-44 8-108 8-148-2-8-30-8-80-2-108z" fill="#F6F3EA"/>${grains}` +
      // dal
      '<path d="M330 108h148v86H330z" fill="#D9A02A"/><ellipse cx="400" cy="146" rx="48" ry="22" fill="#E8B847" opacity=".7"/>' + dots([[360, 130], [432, 160], [404, 124], [372, 170], [450, 128]], 2.2, '#6A3A12') +
      // thoran
      '<path d="M150 250h152v60H150z" fill="#B7CB66"/>' + dots(scatter(26, 140, 50, 11).map(([x, y]) => [156 + x, 254 + y]), 2.4, '#F2EEDA') + dots(scatter(10, 140, 50, 19).map(([x, y]) => [156 + x, 254 + y]), 1.4, '#3C2A18') +
      curd +
      // the lid beside it, and a spoon
      `<rect x="524" y="96" width="96" height="238" rx="18" fill="url(#${s})" stroke="#7E878F" stroke-width="3"/><rect x="534" y="108" width="76" height="214" rx="12" fill="none" stroke="#A3ACB4" stroke-width="2"/>` +
      '<path d="M40 300c20-6 46-10 70-8" stroke="#C3C9CF" stroke-width="7" stroke-linecap="round"/><ellipse cx="34" cy="302" rx="16" ry="11" fill="#D0D5DA" stroke="#9AA3AB" stroke-width="2"/>');
  }

  /** The same lunchbox closed, from above, with its four clips (top, right, bottom, left). open: the clip numbers left
   *  open (1-4); opts.steam: a haze of steam over one corner (the camera can't be sure). */
  function lid(opts) {
    const o = opts || {}, c = uid('cl'), s = uid('sl'), open = new Set(o.open || []);
    const clip = (k, x, y, w, h, flapX, flapY, fw, fh) => open.has(k)
      ? `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="4" fill="#5C656D"/><rect x="${flapX}" y="${flapY}" width="${fw}" height="${fh}" rx="4" fill="#2F7DB8" stroke="#1E557E" stroke-width="2"/>`
      : `<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="4" fill="#2F7DB8" stroke="#1E557E" stroke-width="2"/>`;
    const steam = o.steam ? `<defs><radialGradient id="${uid('sm')}"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".9"/><stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient></defs>` : '';
    const steamId = o.steam ? `sm${n}` : '';
    return svg(o.steam ? 'The closed lunchbox from above with steam over its bottom clip' : 'The closed lunchbox from above with a clip on each side',
      `<defs>${steel(s)}</defs>${counter(c)}${steam}` +
      `<rect x="150" y="70" width="340" height="260" rx="24" fill="url(#${s})" stroke="#7E878F" stroke-width="3"/><rect x="170" y="90" width="300" height="220" rx="16" fill="none" stroke="#A3ACB4" stroke-width="3"/>` +
      '<rect x="270" y="186" width="100" height="28" rx="14" fill="#C9D0D6" stroke="#9AA3AB" stroke-width="2"/>' +
      clip(1, 290, 56, 60, 26, 290, 30, 60, 26) + clip(2, 476, 170, 26, 60, 502, 170, 26, 60) +
      clip(3, 290, 318, 60, 26, 290, 344, 60, 26) + clip(4, 138, 170, 26, 60, 112, 170, 26, 60) +
      (o.steam ? `<ellipse cx="320" cy="318" rx="130" ry="70" fill="url(#${steamId})"/><ellipse cx="300" cy="300" rx="80" ry="40" fill="url(#${steamId})"/>` : ''));
  }

  /** The batter jar against the wall tiles: bottom of the glass, the batter's level (0..1 of the jar's height). */
  function jar(level) {
    const c = uid('cj'), g = uid('gj'), top = 96, bot = 330, y = Math.round(bot - (bot - top) * level);
    return svg('A glass jar of dosa batter on the counter, against white wall tiles',
      `${tiles(250)}<defs><linearGradient id="${g}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF" stop-opacity=".55"/><stop offset=".5" stop-color="#FFFFFF" stop-opacity=".15"/><stop offset="1" stop-color="#FFFFFF" stop-opacity=".5"/></linearGradient>` +
      `<linearGradient id="${c}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3A3F45"/><stop offset="1" stop-color="#25292E"/></linearGradient></defs>` +
      `<rect y="250" width="640" height="150" fill="url(#${c})"/>` + dots(scatter(50, 640, 150, 13).map(([x, yy]) => [x, 250 + yy]), 1.5, '#6B7178', '.55') +
      `<path d="M262 ${y}h116v${bot - y - 8}a8 8 0 0 1-8 8h-100a8 8 0 0 1-8-8z" fill="#EFE6CF"/>` +
      dots(scatter(26, 104, Math.max(8, Math.min(40, bot - y - 10)), 23).map(([x, yy]) => [268 + x, y + 6 + yy]), 2.2, '#FFFDF6') +
      `<path d="M262 ${y}h116" stroke="#D8CCAA" stroke-width="3"/>` +
      `<rect x="252" y="86" width="136" height="252" rx="16" fill="url(#${g})" stroke="#9FB2BE" stroke-width="3"/>` +
      '<rect x="244" y="70" width="152" height="22" rx="6" fill="#B04A2F"/><path d="M272 120v190" stroke="#FFFFFF" stroke-width="5" opacity=".55" stroke-linecap="round"/>' +
      // a ladle beside it
      '<path d="M470 330c4-60 10-120 22-190" stroke="#8C949C" stroke-width="7" stroke-linecap="round"/><ellipse cx="466" cy="338" rx="26" ry="12" fill="#B9C0C7" stroke="#7E878F" stroke-width="2"/>');
  }

  /** The stove from above: two burners, a pot of milk on the left one (a small blue flame), the right one off. */
  function stove(opts) {
    const o = opts || {}, c = uid('cs'), s = uid('ss'), m = uid('ms');
    const foam = o.foam ? '<path d="M152 172c18-14 40-4 58-14 20-10 40 2 62-6 22-8 42 6 64-2 16-6 30 2 40 10-4 22-14 44-30 58-50 26-140 26-184-6-10-12-12-26-10-40z" fill="#FFFFFF" opacity=".95"/>' + dots(scatter(22, 220, 70, 41).map(([x, y]) => [160 + x, 168 + y]), 5, '#F4F1E6') : '';
    return svg(o.foam ? 'The stove from above: milk foaming up to the rim of the pot on the left burner' : 'The stove from above: a pot of milk on the left burner, the right burner off',
      `<defs>${steel(s)}<radialGradient id="${m}" cx=".45" cy=".4" r=".7"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#EDE8D8"/></radialGradient></defs>${counter(c)}` +
      // the stove's glass top
      '<rect x="40" y="40" width="560" height="320" rx="20" fill="#121417" stroke="#4A5058" stroke-width="3"/>' +
      '<circle cx="480" cy="200" r="70" fill="#1E2126" stroke="#3A4047" stroke-width="3"/><circle cx="480" cy="200" r="40" fill="#2A2E34" stroke="#4A5058" stroke-width="3"/>' +
      '<circle cx="480" cy="200" r="16" fill="#3A4047"/><rect x="290" y="318" width="20" height="26" rx="6" fill="#4A5058"/><rect x="330" y="318" width="20" height="26" rx="6" fill="#4A5058"/>' +
      // the flame under the pot, peeking out
      dots([[150, 256], [182, 268], [214, 272], [246, 268], [278, 256]], 6, '#3E8EF7', '.9') +
      // the pot (seen from above at a slant): its body, rim and the milk inside
      `<ellipse cx="214" cy="208" rx="128" ry="72" fill="url(#${s})" stroke="#6C757D" stroke-width="3"/>` +
      `<ellipse cx="214" cy="196" rx="112" ry="58" fill="url(#${m})"/>${foam}` +
      '<ellipse cx="214" cy="196" rx="112" ry="58" fill="none" stroke="#9AA3AB" stroke-width="4"/>' +
      '<path d="M86 204H30" stroke="#5C656D" stroke-width="12" stroke-linecap="round"/>');
  }

  window.R9PIC = Object.freeze({ tiffin, lid, jar, stove });
}());
