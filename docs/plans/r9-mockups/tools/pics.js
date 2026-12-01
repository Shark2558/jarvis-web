// docs/plans/r9-mockups/tools/pics.js -- the drawn stand-ins for what the phone's camera sees (a lunch plate, a fridge
// shelf, a bottle, bananas, a bunch of greens, cut apple). They are pictures, not console chrome, so they keep the
// natural colours of food whatever the theme; the console's own tokens draw only what JARVIS adds on top of them
// (the corners, the numbered marks, the bottle's set-up lines). Mockups only: nothing here is product code.
(function () {
  'use strict';
  let n = 0;
  const uid = (p) => `${p}${++n}`;
  const svg = (vb, label, inner, fit) => `<svg viewBox="${vb}" role="img" aria-label="${label}" preserveAspectRatio="xMidYMid ${fit || 'slice'}"${fit ? ' style="overflow:visible"' : ''}>${inner}</svg>`;
  const dots = (pts, r, fill, op) => pts.map(([x, y]) => `<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}"${op ? ` opacity="${op}"` : ''}/>`).join('');

  function table(id) {
    return `<defs><linearGradient id="${id}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5E412A"/><stop offset="1" stop-color="#36251A"/></linearGradient></defs>` +
      `<rect x="-40" y="-80" width="400" height="400" fill="url(#${id})"/>` +
      '<path d="M-40-30c120-6 240 8 400-4M-40 34C80 28 160 44 360 30M-40 92c90-8 170 10 400-4M-40 168c110-10 190 8 400-6M-40 214c80-6 200 10 400-2M-40 280c120-8 240 8 400-4" fill="none" stroke="#7A5537" stroke-width="2" opacity=".45"/>';
  }
  function steel(id) {
    return `<radialGradient id="${id}" cx=".42" cy=".38" r=".72"><stop offset="0" stop-color="#F1F3F6"/><stop offset=".72" stop-color="#C4CAD1"/><stop offset="1" stop-color="#99A1AA"/></radialGradient>`;
  }
  /** A lunch plate: rice, dal in a katori, cabbage thoran, a little pickle. opts.dark: too dark and cut off (can't read). */
  function plate(opts) {
    const o = opts || {}, t = uid('tb'), s = uid('st');
    const rice = 'M78 150c-6-26 14-50 46-54 30-4 56 10 60 34 4 26-20 46-52 48-28 2-50-8-54-28z';
    const grains = [[96, 132], [110, 124], [126, 120], [142, 126], [156, 134], [104, 150], [120, 146], [138, 142], [152, 152], [116, 166], [134, 164], [98, 166], [146, 168], [128, 132]];
    const plateG = `<g transform="translate(${o.dark ? -70 : 0} 0)">` +
      `<circle cx="160" cy="124" r="106" fill="#20160E" opacity=".35"/><circle cx="160" cy="120" r="104" fill="url(#${s})"/><circle cx="160" cy="120" r="90" fill="#D6DBE0" stroke="#B3BAC2" stroke-width="2"/>` +
      `<path d="${rice}" fill="#F7F4EB"/>` + grains.map(([x, y]) => `<ellipse cx="${x}" cy="${y}" rx="5" ry="2.2" fill="#E6DFCE" transform="rotate(${(x * 7) % 60 - 30} ${x} ${y})"/>`).join('') +
      `<circle cx="214" cy="88" r="38" fill="url(#${s})"/><circle cx="214" cy="88" r="30" fill="#D89A22"/><circle cx="208" cy="82" r="18" fill="#E7B23E" opacity=".7"/>` +
      dots([[204, 80], [222, 92], [214, 74], [228, 84], [200, 96], [216, 100]], 1.8, '#5B3010') +
      '<ellipse cx="226" cy="78" rx="6" ry="2.4" fill="#2F6A2A" transform="rotate(-30 226 78)"/><ellipse cx="202" cy="90" rx="6" ry="2.4" fill="#2F6A2A" transform="rotate(20 202 90)"/>' +
      '<path d="M182 160c4-20 30-30 52-22 20 8 26 28 12 40-16 14-46 12-58 0-6-6-8-12-6-18z" fill="#A9C25A"/>' +
      dots([[196, 156], [210, 150], [224, 158], [236, 166], [204, 170], [220, 174], [192, 168], [230, 150]], 2.2, '#F4F0E0') +
      dots([[200, 162], [216, 162], [228, 172], [212, 178]], 1.3, '#3A2A1A') +
      '<path d="M188 158l10-4M204 166l12-3M218 156l10 2M222 168l8-4" stroke="#7DA23A" stroke-width="1.6" stroke-linecap="round"/>' +
      '<path d="M100 76c6-10 22-10 26 0 3 8-6 14-14 14s-16-6-12-14z" fill="#B23E1C"/><path d="M106 76c3-3 8-4 12-2" stroke="#E2734E" stroke-width="2" fill="none" stroke-linecap="round"/></g>';
    const dark = o.dark ? '<rect x="-40" y="-80" width="400" height="400" fill="#05070A" opacity=".74"/>' : '';
    return svg(o.tall ? '0 -56 320 352' : '0 0 320 240', o.label || 'A lunch plate: rice, dal in a small bowl, cabbage thoran and pickle', `<defs>${steel(s)}</defs>${table(t)}${plateG}${dark}`);
  }

  /** A fridge shelf (pantry photo). opts.glare: light reflected off the packs (only part can be read). */
  function shelf(opts) {
    const o = opts || {}, g = uid('fr');
    const gl = uid('gl');
    const glare = o.glare ? `<defs><radialGradient id="${gl}"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".55" stop-color="#FFFFFF" stop-opacity=".95"/><stop offset="1" stop-color="#FFF6D8" stop-opacity="0"/></radialGradient></defs>` +
      `<rect width="320" height="200" fill="#5A6670" opacity=".28"/><ellipse cx="62" cy="62" rx="74" ry="40" fill="url(#${gl})"/><ellipse cx="170" cy="156" rx="86" ry="34" fill="url(#${gl})"/><ellipse cx="284" cy="62" rx="44" ry="52" fill="url(#${gl})"/>` : '';
    return svg('0 0 320 200', 'A fridge shelf: milk, curd, eggs, a green bottle, tomatoes, a jar of dal, butter and coriander',
      `<defs><linearGradient id="${g}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#EEF3F6"/><stop offset="1" stop-color="#D3DDE3"/></linearGradient></defs>` +
      `<rect width="320" height="200" fill="url(#${g})"/><rect x="0" y="116" width="320" height="6" fill="#B9C9D2"/><rect x="0" y="194" width="320" height="6" fill="#B9C9D2"/>` +
      // milk pouch
      '<path d="M20 30h46l4 80H16z" fill="#F8FAFC" stroke="#C9D3DB"/><rect x="18" y="58" width="50" height="18" fill="#2F6DB5"/><text x="43" y="71" text-anchor="middle" font-size="10" font-family="sans-serif" font-weight="700" fill="#FFFFFF">MILK</text>' +
      // curd tub
      '<path d="M82 62h46l-4 50H86z" fill="#FBFBF7" stroke="#D8D8CF"/><rect x="80" y="54" width="50" height="10" rx="3" fill="#2E8B57"/><text x="105" y="92" text-anchor="middle" font-size="8" font-family="sans-serif" fill="#5B6670">CURD</text>' +
      // eggs in a tray
      '<rect x="140" y="92" width="74" height="20" rx="3" fill="#C9D1D8"/>' + [152, 170, 188, 204].map((x) => `<ellipse cx="${x}" cy="88" rx="8" ry="11" fill="#EFDDC2" stroke="#D8C3A2"/>`).join('') +
      // green bottle
      '<rect x="270" y="40" width="30" height="72" rx="6" fill="#2F7A4A"/><rect x="278" y="22" width="14" height="20" fill="#2F7A4A"/><rect x="276" y="14" width="18" height="10" rx="2" fill="#1C4A2C"/><rect x="272" y="66" width="26" height="22" fill="#D9E8D2" opacity=".55"/>' +
      // tomatoes
      [[30, 172], [52, 168], [74, 174], [40, 152], [64, 150], [86, 156]].map(([x, y]) => `<circle cx="${x}" cy="${y}" r="12" fill="#D2412F"/><path d="M${x - 4} ${y - 11}l4 3 4-3" stroke="#3E7A2E" stroke-width="2" fill="none"/>`).join('') +
      // dal jar, a quarter full
      '<rect x="104" y="132" width="48" height="58" rx="6" fill="#F3F7F9" stroke="#AFC0CA" stroke-width="2"/><rect x="106" y="174" width="44" height="14" rx="4" fill="#E3B23C"/><rect x="102" y="124" width="52" height="10" rx="3" fill="#C9A227"/><rect x="112" y="146" width="32" height="14" fill="#FFFFFF" stroke="#C8D2D8"/><text x="128" y="156" text-anchor="middle" font-size="7.5" font-family="sans-serif" fill="#55606A">TOOR DAL</text>' +
      // butter
      '<rect x="164" y="160" width="56" height="30" rx="2" fill="#F2D14B" stroke="#D4B12F"/><text x="192" y="179" text-anchor="middle" font-size="9" font-family="sans-serif" font-weight="700" fill="#7A5A10">BUTTER</text>' +
      // coriander
      '<path d="M232 190c6-24 12-40 18-52M246 190c2-22 8-36 18-48M260 190c0-20 6-34 20-42M276 190c-2-16 4-30 18-38" stroke="#5E8F3A" stroke-width="2.4" fill="none"/>' +
      dots([[250, 136], [264, 140], [280, 146], [294, 150], [242, 146], [258, 128], [272, 132], [288, 138], [300, 140], [236, 158]], 9, '#3F8F3A') +
      dots([[254, 140], [270, 136], [284, 150], [246, 152]], 6, '#5DAA4B') + glare);
  }
  /** The bottle he set up. level: 0..1 of the full line; opts.marks draws the two set-up lines (empty, full). */
  function bottle(level, opts) {
    const o = opts || {}, top = 66, bot = 184, y = Math.round(bot - (bot - top) * level);
    const water = level > 0 ? `<path d="M37 ${y}h46v${bot - y - 6}a6 6 0 0 1-6 6H43a6 6 0 0 1-6-6z" fill="#8FC7EA" opacity=".85"/><path d="M37 ${y}h46" stroke="#5FA8D8" stroke-width="2"/>` : '';
    const marks = o.marks ? `<path d="M26 ${top}h68M26 ${bot}h68" stroke="var(--accent-2)" stroke-width="2" stroke-dasharray="4 3"/>` : '';
    const wall = o.busy
      ? '<rect x="-200" width="520" height="200" fill="#C98F5A"/>' + [[-40, 20, '#3A6EA5'], [8, 120, '#D94F3D'], [96, 30, '#E8C547'], [92, 132, '#3E8E5A'], [-10, 70, '#8A4FA3'], [130, 80, '#D94F3D']].map(([x, y, c]) => `<rect x="${x}" y="${y}" width="46" height="46" rx="6" fill="${c}" opacity=".85"/>`).join('')
      : '<rect x="-200" width="520" height="200" fill="#E7E2D9"/><rect x="-200" y="188" width="520" height="12" fill="#C9C0B1"/>';
    const body = '<path d="M47 30h26v14c0 6 12 10 12 22v116a8 8 0 0 1-8 8H43a8 8 0 0 1-8-8V66c0-12 12-16 12-22z" fill="#F4F8FA" opacity=".55" stroke="#9FB2BE" stroke-width="2"/>' +
      water + '<rect x="45" y="14" width="30" height="18" rx="3" fill="#2A5DB0"/><path d="M40 80v90" stroke="#FFFFFF" stroke-width="4" opacity=".6" stroke-linecap="round"/>' + marks;
    return svg('0 0 120 200', o.label || 'A clear bottle with a blue cap', wall + (o.busy ? `<g transform="translate(18 -40)">${body}</g>` : body), 'meet');
  }
  /** Bananas on the counter, ripe, a few brown spots. */
  function bananas() {
    const one = (d, spots) => `<path d="${d}" fill="#F1CF3B" stroke="#C99F1C" stroke-width="2"/>` + dots(spots, 2.2, '#6B4A1F');
    return svg('0 0 320 200', 'Three bananas, yellow with a few brown spots', '<rect width="320" height="200" fill="#D9D2C5"/><path d="M0 150h320v50H0z" fill="#CFC6B6"/>' +
      one('M40 120c40 40 150 44 222-6 8-6 14 2 8 8-70 64-196 58-238 10-6-8 2-18 8-12z', [[90, 146], [140, 154], [196, 146], [118, 150], [230, 132]]) +
      one('M48 96c44 34 150 32 214-16 8-6 14 2 8 8-62 58-188 56-230 18-6-8 2-16 8-10z', [[100, 118], [160, 122], [210, 108], [132, 124]]) +
      one('M60 72c40 26 140 22 196-22 8-6 14 2 8 8-56 52-172 52-212 26-6-6 2-16 8-12z', [[110, 92], [170, 90], [214, 74], [140, 96], [90, 86]]) +
      '<path d="M262 40l20-14 8 10-18 14z" fill="#6B5A2A"/><path d="M262 40c4 4 6 30 0 72" stroke="#8C7A3A" stroke-width="6" fill="none" stroke-linecap="round"/>');
  }
  /** A bunch of red amaranth (cheera): before trimming (with stems and roots) or after (the leaves kept). */
  function greens(after) {
    const leaf = (x, y, r, c) => `<ellipse cx="${x}" cy="${y}" rx="${r}" ry="${r * 0.62}" fill="${c}" transform="rotate(${(x + y) % 70 - 35} ${x} ${y})"/>`;
    const before = '<path d="M80 128c-2-30 0-50 2-64M70 128c4-30 8-48 16-62M90 128c-6-28-6-46-2-60M62 130c8-26 16-40 28-52M98 130c-10-24-12-38-8-52" stroke="#B9766E" stroke-width="2.6" fill="none"/>' +
      '<path d="M66 128c6 4 22 6 30 0M70 132l-4 6M80 132v8M90 132l4 6" stroke="#A58B6A" stroke-width="2" fill="none"/>' +
      [[60, 44, 18, '#8C2F4B'], [84, 34, 20, '#4F7D32'], [106, 46, 18, '#8C2F4B'], [72, 62, 16, '#5E8F3A'], [98, 66, 16, '#7A2A45'], [52, 66, 14, '#4F7D32'], [116, 68, 14, '#5E8F3A']].map((a) => leaf(...a)).join('');
    const kept = [[52, 86, 16, '#8C2F4B'], [76, 80, 18, '#4F7D32'], [100, 86, 16, '#8C2F4B'], [64, 104, 15, '#5E8F3A'], [90, 104, 16, '#7A2A45'], [114, 102, 13, '#4F7D32']].map((a) => leaf(...a)).join('');
    return svg('0 0 160 140', after ? 'The leaves kept after trimming' : 'A bunch of red amaranth with its stems and roots',
      '<rect width="160" height="140" fill="#CDB48E"/><path d="M0 22c50-6 110 6 160-2M0 118c60-6 100 8 160 0" stroke="#B89C74" stroke-width="2" fill="none" opacity=".6"/>' + (after ? kept : before));
  }
  /** Apple slices on a board, the cut sides turning a little brown at the edges. */
  function apple() {
    const g = uid('ap');
    const slice = (x, y, rot) => `<g transform="translate(${x} ${y}) rotate(${rot})"><path d="M-50 0C-50-22-30-34 0-34S50-22 50 0H17c-5-11-29-11-34 0z" fill="#B8322C"/>` +
      `<path d="M-45 0C-45-18-27-29 0-29S45-18 45 0H14c-4-8-24-8-28 0z" fill="url(#${g})"/></g>`;
    return svg('0 0 320 180', 'Four apple slices, cut 25 minutes ago, slightly brown at the edges',
      `<defs><radialGradient id="${g}" cx=".5" cy="1" r="1"><stop offset="0" stop-color="#F6EED6"/><stop offset=".72" stop-color="#EEDDB0"/><stop offset="1" stop-color="#D6B272"/></radialGradient></defs>` +
      '<rect width="320" height="180" fill="#CDB48E"/><path d="M0 40c80-6 160 8 320-2M0 140c90-8 180 8 320 0" stroke="#B89C74" stroke-width="2" fill="none" opacity=".6"/>' +
      slice(70, 100, -8) + slice(150, 120, 6) + slice(226, 96, -4) + slice(286, 140, 10));
  }
  window.R9PIC = Object.freeze({ plate, shelf, bottle, bananas, greens, apple });
}());
