// kit/kit.js -- made by tools/kit.py from tools/deck.js, tools/pics.js, tools/kcam.js; edit those, never this file.
// docs/plans/r9-1-mockups/tools/deck.js -- R9.1's copy of R9's deck stand-in (docs/plans/r9-mockups/tools/deck.js on
// r9-mockups, itself R8's): top bar, 24-hour ruler, rails, the 2D Core, floating panels, the dock (laptop) or tab bar
// (phone). It only draws markup with the console's own classes (kit/kit.css styles it), with fixed example numbers:
// nothing here is product code. R9.1 changes: the date and time (Wed 2 Dec 2026, 07:42, a morning in the kitchen), the
// ruler's "now" from the clock, the Core's own alert state (console-fx.js toggles .core.alert), a page-level alarm slot
// (opts.alarm, drawn by tools/kcam.js), localPage() for the home laptop's own page (localhost:8098/kitchen: the
// console's background, a bare top bar and one panel; the R9.1 plan's D3), a bare panel (no move or close), a few icons.
// Query: ?s=night|day (surface), ?st=<state>, ?v=laptop|phone. Sets <html data-ready="1"> when drawn (tools/shoot.py).
(function () {
  'use strict';
  const q = new URLSearchParams(location.search);
  const P = Object.freeze({ s: q.get('s') === 'day' ? 'day' : 'night', st: q.get('st') || '', v: q.get('v') === 'phone' ? 'phone' : 'laptop' });
  const root = document.documentElement;
  root.dataset.surface = P.s;
  root.dataset.theme = 'workshop';
  root.dataset.motion = 'off'; // still pictures: the console's own Motion Off level
  const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const S = (inner, w) => `<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="${w || 1.6}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${inner}</svg>`;

  // icons: the dock's own (console.html) and a few the panels use
  const DOCK = [
    ['chat', 'Chat', '<path d="M3.5 5.5a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2H9l-3.5 3v-3h0a2 2 0 0 1-2-2z"/><path d="M7 8.5h6"/>'],
    ['brief', 'Brief', '<path d="M2.5 14.5h15M5.5 17.2h9"/><path d="M6 14.5a4 4 0 0 1 8 0"/><path d="M10 2.8v4.4M7.9 4.9 10 2.8l2.1 2.1"/><path d="m3.6 11.2 1.6.9M16.4 11.2l-1.6.9"/>'],
    ['approvals', 'Approvals', '<path d="M10 2.5 4 5v4.6c0 3.6 2.5 6.6 6 7.9 3.5-1.3 6-4.3 6-7.9V5z"/><path d="m7.3 10 1.9 1.9 3.6-3.8"/>'],
    ['activity', 'Activity', '<path d="m4 6 3.5 4L4 14M9.5 14.5H16"/>'],
    ['history', 'History', '<path d="M3.6 10a6.4 6.4 0 1 0 1.9-4.5L3.5 7.5"/><path d="M3.5 3.8v3.7h3.7M10 6.5V10l2.5 1.6"/>'],
    ['memory', 'Memory', '<path d="M5 3.5h9a1.5 1.5 0 0 1 1.5 1.5v11.5H6.5A1.5 1.5 0 0 1 5 15z"/><path d="M5 15a1.5 1.5 0 0 1 1.5-1.5h9"/><path d="M8.5 3.5v5l1.75-1.3L12 8.5v-5"/>'],
    ['integrations', 'Integrations', '<path d="M8.2 11.8 11.8 8.2"/><path d="M7 13 5.6 14.4a2.7 2.7 0 0 1-3.8-3.8L5 7.4a2.7 2.7 0 0 1 3.8 0"/><path d="M13 7l1.4-1.4a2.7 2.7 0 0 1 3.8 3.8L15 12.6a2.7 2.7 0 0 1-3.8 0"/>', 'wide'],
    ['|'],
    ['vault', 'Vault', '<rect x="4" y="9" width="12" height="8.5" rx="1.6"/><path d="M6.8 9V6.6a3.2 3.2 0 0 1 6.4 0V9M10 12.4v2"/>'],
    ['things', 'Things', '<circle cx="7" cy="12.5" r="3.2"/><path d="m9.3 10.2 6.4-6.4M13.6 6.2l2 2M11.8 8l1.6 1.6"/>'],
    ['notes', 'Notes', '<path d="M5 2.5h7.5L16 6v11.5H5z"/><path d="M12.5 2.5V6H16M7.5 10h6M7.5 13h4"/>'],
    ['privacy', 'Privacy', '<path d="M2.5 10s2.8-5 7.5-5 7.5 5 7.5 5-2.8 5-7.5 5-7.5-5-7.5-5z"/><circle cx="10" cy="10" r="2.2"/>'],
    ['home', 'Home', '<path d="M3 9.2 10 3.5l7 5.7"/><path d="M5 8v8.5h10V8"/><path d="M8.5 16.5v-4h3v4"/>'],
    ['faces', 'Faces', '<circle cx="10" cy="8" r="3.2"/><path d="M4 17c.8-3 3.2-4.6 6-4.6s5.2 1.6 6 4.6"/><path d="M2.5 6V3.5H5M15 3.5h2.5V6M2.5 14v2.5M17.5 14v2.5"/>'],
    ['vitals', 'Vitals', '<path d="M2.5 10.5h3.2l1.8-4.5 3 9 2.2-6 1.3 1.5h3.5"/>'],
    ['connectors', 'Connectors', '<circle cx="5" cy="10" r="2.2"/><circle cx="15" cy="5" r="2.2"/><circle cx="15" cy="15" r="2.2"/><path d="m7 9 6-3M7 11l6 3"/>'],
    ['people', 'People', '<circle cx="8.5" cy="8.5" r="4.5"/><path d="m12 12 4.5 4.5"/>'],
    ['book', 'Book', '<path d="M10 5.2C8.4 4 6.2 3.5 3.5 3.8v11.4c2.7-.3 4.9.2 6.5 1.4 1.6-1.2 3.8-1.7 6.5-1.4V3.8c-2.7-.3-4.9.2-6.5 1.4z"/><path d="M10 5.2v11.4"/>'],
    ['voice', 'Voice', '<path d="M10 2.6a2.6 2.6 0 0 0-2.6 2.6v4.6a2.6 2.6 0 0 0 5.2 0V5.2A2.6 2.6 0 0 0 10 2.6z"/><path d="M5 9.6a5 5 0 0 0 10 0M10 14.6v2.8M7.2 17.4h5.6"/>'],
    ['media', 'Media', '<rect x="2.5" y="4.5" width="15" height="11" rx="2.5"/><path d="m8.5 7.6 4 2.4-4 2.4z"/>'],
    ['construct', 'Construct', '<path d="m10 2.5 6.5 3.8v7.4L10 17.5l-6.5-3.8V6.3z"/><path d="m3.5 6.3 6.5 3.8 6.5-3.8M10 10.1v7.4"/>'],
    ['helpers', 'Helpers', '<rect x="4.5" y="3.5" width="11" height="14" rx="1.6"/><path d="M7.5 3.5V2.6h5v.9M7.4 9.2l1.7 1.7 3.5-3.5M7.5 14h5"/>'],
    ['camera', 'Camera', '<path d="M3.5 7.2A1.7 1.7 0 0 1 5.2 5.5h1.9l1.3-1.8h3.2l1.3 1.8h1.9a1.7 1.7 0 0 1 1.7 1.7v7.1a1.7 1.7 0 0 1-1.7 1.7H5.2a1.7 1.7 0 0 1-1.7-1.7z"/><circle cx="10" cy="10.6" r="2.8"/>'],
  ];
  const ICON = {
    more: '<rect x="3.5" y="3.5" width="5" height="5" rx="1"/><rect x="11.5" y="3.5" width="5" height="5" rx="1"/><rect x="3.5" y="11.5" width="5" height="5" rx="1"/><rect x="11.5" y="11.5" width="5" height="5" rx="1"/>',
    grip: '<path d="M10 2.5v15M2.5 10h15M10 2.5 8 4.5M10 2.5l2 2M10 17.5l-2-2M10 17.5l2-2M2.5 10l2-2M2.5 10l2 2M17.5 10l-2-2M17.5 10l-2 2"/>',
    close: '<path d="m5.5 5.5 9 9M14.5 5.5l-9 9"/>',
    edit: '<path d="M11.5 4.5h-6a1 1 0 0 0-1 1v9a1 1 0 0 0 1 1h9a1 1 0 0 0 1-1v-6"/><path d="m9 11 .4-2.1 6-6a1.2 1.2 0 0 1 1.7 1.7l-6 6z"/>',
    eye: '<path d="M2.5 10s2.8-5 7.5-5 7.5 5 7.5 5-2.8 5-7.5 5-7.5-5-7.5-5z"/><circle cx="10" cy="10" r="2.2"/>',
    check: '<path d="m4.5 10.5 3.5 3.5 7.5-8"/>',
    warn: '<path d="M10 3 2.5 16.5h15z"/><path d="M10 8v4M10 14.2v.1"/>',
    no: '<circle cx="10" cy="10" r="7"/><path d="m7.2 7.2 5.6 5.6M12.8 7.2l-5.6 5.6"/>',
    wait: '<circle cx="10" cy="10" r="7"/><path d="M10 6.2V10l2.5 1.6"/>',
    diamond: '<path d="M10 5.5 14.5 10 10 14.5 5.5 10z" fill="currentColor"/>',
    back: '<path d="m12.5 4-6 6 6 6"/>',
    stop: '<rect x="5" y="5" width="10" height="10" rx="1.5"/>',
    pause: '<path d="M7 4.5v11M13 4.5v11"/>',
    play: '<path d="m6.5 4.5 9 5.5-9 5.5z"/>',
    plus: '<path d="M10 4.5v11M4.5 10h11"/>',
    minus: '<path d="M4.5 10h11"/>',
    chev: '<path d="m6 8 4 4 4-4"/>',
    gear: '<circle cx="10" cy="10" r="2.4"/><path d="M10 2.8v2M10 15.2v2M2.8 10h2M15.2 10h2M4.9 4.9l1.4 1.4M13.7 13.7l1.4 1.4M4.9 15.1l1.4-1.4M13.7 6.3l1.4-1.4"/>',
    mic: '<path d="M10 2.6a2.6 2.6 0 0 0-2.6 2.6v4.6a2.6 2.6 0 0 0 5.2 0V5.2A2.6 2.6 0 0 0 10 2.6z"/><path d="M5 9.6a5 5 0 0 0 10 0M10 14.6v2.8M7.2 17.4h5.6"/>',
    clip: '<path d="m14.5 9.2-5.3 5.3a3.2 3.2 0 0 1-4.5-4.5l5.6-5.6a2.1 2.1 0 0 1 3 3l-5.4 5.4a1 1 0 0 1-1.5-1.5l4.9-4.9"/>',
    folder: '<path d="M3 6.2a1.5 1.5 0 0 1 1.5-1.5h3.2l1.6 1.8h6.2A1.5 1.5 0 0 1 17 8v6.5a1.5 1.5 0 0 1-1.5 1.5h-11A1.5 1.5 0 0 1 3 14.5z"/>',
    up: '<path d="M10 16V4.5M5 9.5l5-5 5 5"/>',
    shutter: '<circle cx="10" cy="10" r="6.5"/><circle cx="10" cy="10" r="3.6" fill="currentColor" stroke="none"/>',
    image: '<rect x="3" y="4" width="14" height="12" rx="1.8"/><circle cx="7.4" cy="8" r="1.4"/><path d="m3.5 14.5 4-4 3 3 2-2 4 3.5"/>',
    redo: '<path d="M15.8 9.2A6 6 0 1 0 14.2 14"/><path d="M16 4.5v4.7h-4.7"/>',
    speak: '<path d="M3.5 8v4h3l4 3.5v-11l-4 3.5z"/><path d="M13.5 7.2a4 4 0 0 1 0 5.6M15.6 5.2a7 7 0 0 1 0 9.6"/>',
    send: '<path d="m3.5 10 13-6-5 13-2.2-5.2z"/><path d="m9.3 11.8 7.2-7.8"/>',
    next: '<path d="m7.5 4 6 6-6 6"/>',
    bell: '<path d="M5.5 13.5V9a4.5 4.5 0 0 1 9 0v4.5l1.5 2H4z"/><path d="M8.3 17.2a1.9 1.9 0 0 0 3.4 0"/>',
    target: '<rect x="3.5" y="3.5" width="13" height="13" rx="1.5" stroke-dasharray="2.6 2.2"/><path d="M10 7.5v5M7.5 10h5"/>',
    palette: '<path d="M10 2.8a7.2 7.2 0 1 0 0 14.4c1 0 1.6-.7 1.6-1.5 0-.5-.2-.8-.5-1.2-.3-.3-.4-.7-.4-1.1 0-.9.7-1.6 1.6-1.6h1.9a3.6 3.6 0 0 0 3.6-3.6C17.8 5.6 14.3 2.8 10 2.8z"/><circle cx="6.3" cy="9.6" r=".9" fill="currentColor" stroke="none"/><circle cx="8.6" cy="6.3" r=".9" fill="currentColor" stroke="none"/><circle cx="12.4" cy="6.3" r=".9" fill="currentColor" stroke="none"/>',
  };
  DOCK.forEach((d) => { if (d[2]) ICON[d[0]] = d[2]; });
  const icon = (name, w) => S(ICON[name] || '', w);

  // ---- the 2D Core: console-fx.js coreSVG(), the same arithmetic ------------------------------------------------
  const f2 = (n) => Math.round(n * 100) / 100;
  let seq = 0;
  function tick(deg, r0, r1, cls, w) {
    const a = (deg - 90) * Math.PI / 180, c = Math.cos(a), s = Math.sin(a);
    return `<line class="${cls}" x1="${f2(60 + r0 * c)}" y1="${f2(60 + r0 * s)}" x2="${f2(60 + r1 * c)}" y2="${f2(60 + r1 * s)}" stroke-width="${w}"/>`;
  }
  function diamond(deg, r, size) {
    const a = (deg - 90) * Math.PI / 180, x = f2(60 + r * Math.cos(a)), y = f2(60 + r * Math.sin(a));
    return `<rect class="mark" x="${f2(x - size / 2)}" y="${f2(y - size / 2)}" width="${size}" height="${size}" transform="rotate(${deg + 45} ${x} ${y})"/>`;
  }
  function coreSVG(size) {
    const lg = size === 'lg' || size === 'xl', k = size === 'xl' ? 0.55 : lg ? 1 : 2.3;
    const n = lg ? 72 : 24, every = lg ? 6 : 3, gid = 'r9g' + (++seq);
    let outer = `<circle class="faint" cx="60" cy="60" r="57.5" stroke-width="${0.8 * k}"/>`;
    for (let i = 0; i < n; i++) { const major = i % every === 0; outer += tick(i * 360 / n, major ? 48.5 : 52.5, 56, major ? 'tick major' : 'tick', (major ? 1.7 : 0.9) * k); }
    const c2 = 2 * Math.PI * 43, c3 = 2 * Math.PI * 31;
    const mid = `<circle class="arc" cx="60" cy="60" r="43" stroke-width="${3 * k}" stroke-dasharray="${f2(c2 * 70 / 360)} ${f2(c2 * 50 / 360)}"/>` +
      (lg ? diamond(95, 36.5, 4) + diamond(215, 36.5, 4) + diamond(335, 36.5, 4) : '');
    const inner = (lg ? '<circle class="faint" cx="60" cy="60" r="31" stroke-width="1" stroke-dasharray="1 3"/>' : '') +
      `<circle class="arc2" cx="60" cy="60" r="31" stroke-width="${2.2 * k}" stroke-dasharray="${f2(c3 * 40 / 360)} ${f2(c3 * 140 / 360)}"/>`;
    return `<svg viewBox="0 0 120 120" focusable="false"><defs><radialGradient id="${gid}"><stop offset="0" stop-color="#fff"/><stop class="s1" offset=".5" stop-opacity=".55"/><stop class="s2" offset="1" stop-opacity="0"/></radialGradient></defs>` +
      `<g class="r1">${outer}</g><g class="r2">${mid}</g><g class="r3">${inner}</g>` +
      `<g class="glow"><circle cx="60" cy="60" r="22" fill="url(#${gid})"/><circle class="nucleus" cx="60" cy="60" r="${lg ? 8 : 11}" stroke-width="${1.5 * k}"/><circle cx="60" cy="60" r="${lg ? 3.2 : 4.5}" fill="var(--accent)"/></g></svg>`;
  }

  // ---- pieces ------------------------------------------------------------------------------------------------------
  const CLOCK = '07:42', DATE = 'Wed Dec 02 2026';
  const NOW_H = Number(CLOCK.slice(0, 2)) + Number(CLOCK.slice(3)) / 60;
  const promise = (bold, rest) => `<p class="r8-promise">${icon('eye')}<span><b>${bold}</b> ${rest}</span></p>`;
  function panel(p) {
    const style = P.v === 'laptop' && !p.full ? ` style="left:${p.x}px;top:${p.y}px;width:${p.w}px;${p.h ? 'height:' + p.h + 'px' : ''}"` : '';
    const acts = p.full || p.bare ? '' : `<div class="pacts">${p.edit ? `<button class="pbtn" type="button" aria-label="New conversation">${icon('edit')}</button>` : ''}<button class="pbtn grip" type="button" aria-label="Move ${esc(p.title)} panel with arrow keys">${icon('grip')}</button><button class="pbtn" type="button" aria-label="Close ${esc(p.title)} panel">${icon('close', 1.8)}</button></div>`;
    const head = p.head || `<svg class="pico" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[p.icon] || ''}</svg><h2 id="t-${p.id}">${esc(p.title)}</h2><span class="pmeta${p.metaCls ? ' ' + p.metaCls : ''}">${esc(p.meta || '')}</span>${acts}`;
    return `<section class="panel card${p.front ? ' front' : ''}${p.full ? ' r8-full' : ''}${p.cls ? ' ' + p.cls : ''}" id="p-${p.id}" aria-labelledby="t-${p.id}"${style}><header class="ptitle">${head}</header><div class="pbody${p.flush ? ' flush' : ''}"${p.bodyId ? ` id="${p.bodyId}"` : ''}>${p.body}</div></section>`;
  }
  const chat = () => panel({ id: 'chat', title: 'Conversation', icon: 'chat', edit: true, x: 1238, y: 92, w: 437, h: 680, flush: true,
    body: '<div class="r9-empty"></div><div class="composer-wrap"><div class="composer"><button class="icon-btn" type="button" aria-label="Attach">' + icon('clip') + '</button>' +
      '<button class="icon-btn" type="button" aria-label="Files">' + icon('folder') + '</button><textarea rows="1" aria-label="Message JARVIS" placeholder="Message JARVIS"></textarea>' +
      '<button class="icon-btn" type="button" aria-label="Talk">' + icon('mic') + '</button><button class="send" type="button" aria-label="Send" disabled>' + icon('up', 1.8) + '</button></div>' +
      '<p class="hint">Enter to send, Shift + Enter for a new line. Anything that sends, pays or can’t be undone waits for your approval.</p></div>' });
  function topbar(phone, alert) {
    return `<header class="topbar" role="banner"><div class="brand"><span class="core${alert ? ' alert' : ''}" aria-hidden="true">${coreSVG('sm')}</span><b class="wordmark">JARVIS</b>` +
      `<span class="status"><i aria-hidden="true"></i><span>Online</span></span>` +
      `<span class="bmslot"><button class="status brainmode" type="button"><i aria-hidden="true"></i><span class="bm-long">Brain: AI on</span><span class="bm-short">AI on</span></button></span></div>` +
      (phone ? '' : `<div class="timebox" aria-hidden="true"><time class="clock">${CLOCK}</time><span class="date">${DATE}</span></div>`) +
      `<div class="tools"><label class="picker"><span class="sr-only">AI brain</span><select aria-label="AI brain"><option>Auto</option></select>` +
      `<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.5 4.5 6 8l3.5-3.5"/></svg></label>` +
      `<button class="icon-btn" type="button" aria-label="Appearance">${icon('palette')}</button></div></header>`;
  }
  function ruler() {
    let h = '';
    for (let i = 0; i <= 24; i += 3) h += `<span class="hr" style="left:${(i / 24 * 100).toFixed(3)}%">${String(i).padStart(2, '0')}</span>`;
    const now = NOW_H / 24 * 100;
    return `<div class="ruler" aria-hidden="true">${h}<span class="ev" style="left:${(6.5 / 24 * 100).toFixed(2)}%"></span><span class="ev" style="left:${(9.5 / 24 * 100).toFixed(2)}%"></span>` +
      `<span class="now" style="left:${now.toFixed(3)}%"><b>${CLOCK}</b></span></div>`;
  }
  function rails() {
    const radar = '<div class="r9-radar" aria-hidden="true"><svg viewBox="0 0 100 100"><circle class="g" cx="50" cy="50" r="46"/><circle class="g" cx="50" cy="50" r="31"/><circle class="g" cx="50" cy="50" r="16"/>' +
      '<path class="g" d="M50 2v96M2 50h96"/><text x="27" y="30">TOOL</text><text x="63" y="30">MSG</text><text x="20" y="76">APPROVAL</text><text x="63" y="76">REPLY</text><circle cx="50" cy="50" r="1.6" fill="currentColor"/><circle cx="74" cy="83" r="2.2" fill="currentColor"/></svg></div>';
    const globe = '<div class="globe2d" aria-hidden="true"><svg viewBox="0 0 100 100"><circle class="g" cx="50" cy="50" r="40"/><ellipse class="g" cx="50" cy="50" rx="14" ry="40"/><ellipse class="g" cx="50" cy="50" rx="28" ry="40"/><ellipse class="g" cx="50" cy="50" rx="40" ry="12"/><ellipse class="g" cx="50" cy="50" rx="40" ry="26"/><ellipse class="o" cx="50" cy="50" rx="48" ry="16"/></svg></div>';
    const spark = '<svg class="spark" viewBox="0 0 100 30" preserveAspectRatio="none" aria-hidden="true"><line class="base" x1="0" y1="29.5" x2="100" y2="29.5"/><polygon class="area" points="0,30 0,18 14,20 28,12 42,16 56,9 70,14 84,11 100,15 100,30"/><polyline points="0,18 14,20 28,12 42,16 56,9 70,14 84,11 100,15"/></svg>';
    return `<aside class="rail rail-l" aria-label="Link and activity"><div class="rgroup"><div class="ri"><span class="k">Link</span><span class="v ok"><i class="blink" aria-hidden="true"></i>Online</span></div>` +
      `<div class="ri"><span class="k">Reply latency</span><span class="v">1.4<span class="u">s</span></span><span class="bar" aria-hidden="true"><i style="width:46%"></i></span></div><div class="ri"><span class="k">Audit chain</span><span class="v ok">Verified</span></div></div>` +
      `<div><div class="rhead"><span class="k">Activity radar</span><span class="k live">Live</span></div><div class="instrument">${radar}</div>` +
      `<div class="pair"><div class="ri"><span class="k nw">Events 5m</span><span class="v">3</span></div><div class="ri"><span class="k nw">Last</span><span class="v">07:41</span></div></div></div>` +
      `<div class="rgroup"><div class="ri"><span class="k nw">Latency · last 20</span>${spark}</div><div class="ri"><span class="k nw">Turns</span><span class="v">6</span></div><span class="foot">Private by default</span></div></aside>` +
      `<aside class="rail rail-r" aria-label="Brain, approvals and time"><div class="rgroup"><div class="ri"><span class="k">Brain</span><span class="v acc">Auto</span></div><div class="ri"><span class="k">Last reply by</span><span class="v">Gemini</span></div>` +
      `<div class="ri"><span class="k">Approvals</span><span class="v">0 waiting</span></div><div class="ri"><span class="k">Google</span><span class="v up">Linked</span></div></div>` +
      `<div><div class="rhead"><span class="k">Time zone</span><span class="k live">Asia</span></div><div class="instrument">${globe}</div>` +
      `<div class="pair"><div class="ri"><span class="k nw">Zone</span><span class="v">Calcutta</span></div><div class="ri"><span class="k nw">Offset</span><span class="v">UTC+05:30</span></div></div></div>` +
      `<div class="rgroup"><div class="ri"><span class="k">Session uptime</span><span class="v">00:46:09</span></div><div class="ri"><span class="k">Connection</span><span class="v ok">Online</span></div><span class="foot">${DATE}</span></div></aside>`;
  }
  function stage(log, alert) {
    return `<div class="stage"><div class="core-wrap" aria-hidden="true"><div class="core-top"><div class="logline"><span class="k">Log</span><time>${CLOCK}:02</time><span>${esc(log || 'Console online')}</span></div></div>` +
      `<div class="core-fallback"><span class="core xl${alert ? ' alert' : ''}" aria-hidden="true">${coreSVG('xl')}</span></div><div class="core-label"><b>JARVIS</b><i class="line"></i><span>${alert ? 'Attention' : 'Standing by'}</span></div>` +
      `<div class="core-read l"><span class="k">Last reply</span><span class="v">1.4 s</span></div><div class="core-read r"><span class="k">Turns</span><span class="v">6</span></div>` +
      `<div class="core-bottom"><div class="ri"><span class="k">Waiting</span><span class="v">0</span></div><div class="ri"><span class="k">Avg reply</span><span class="v">1.6 s</span></div><div class="ri"><span class="k">Audit</span><span class="v">OK</span></div></div></div></div>`;
  }
  function dock(pressed, phone) {
    const list = phone ? DOCK.filter((d) => ['chat', 'brief', 'approvals', 'activity', 'history', 'memory'].includes(d[0])) : DOCK;
    const more = phone ? `<button class="dk more${pressed.some((p) => !list.find((d) => d[0] === p)) ? ' on' : ''}" type="button" aria-label="More panels">${icon('more')}<span>More</span></button>` : '';
    return `<nav class="dock card" aria-label="Panels">` + list.map((d) => d[0] === '|' ? '<span class="sep" aria-hidden="true"></span>'
      : `<button class="dk${d[3] ? ' ' + d[3] : ''}" type="button" aria-pressed="${pressed.includes(d[0])}">${icon(d[0])}${d[0] === 'integrations' ? '<span class="full">Integrations</span><span class="short" aria-hidden="true">Links</span>' : `<span>${d[1]}</span>`}</button>`).join('') + more + '</nav>';
  }
  const camChip = (text) => text ? `<button class="status alert cam-chip" type="button" aria-label="${esc(text)}. Stop the camera"><i aria-hidden="true"></i>${esc(text)} · Stop</button>` : '';

  /** The laptop deck (1920 x 1080): opts.panels [{id,title,icon,meta,metaCls,x,y,w,h,body,front}], opts.chip, opts.log,
   *  opts.alarm (a page-level banner's markup, above every panel), opts.alert (the Cores' own alert state). */
  function laptop(opts) {
    const ids = opts.panels.map((p) => p.id);
    document.body.innerHTML = '<div class="aurora a1" aria-hidden="true"></div><div class="aurora a2" aria-hidden="true"></div><div class="r9-field" aria-hidden="true"></div>' +
      `<div class="deck">${topbar(false, opts.alert)}${ruler()}${rails()}${stage(opts.log, opts.alert)}</div>` + (opts.noChat ? '' : chat()) + opts.panels.map(panel).join('') +
      dock(['chat', ...ids], false) + camChip(opts.chip) + (opts.alarm || '');
    layoutCore();
    ready();
  }
  /** console-deck.js layoutCore(): the Core centres itself in the widest free span beside the Conversation panel. */
  function layoutCore() {
    const stageEl = document.querySelector('.stage'), wrap = document.querySelector('.core-wrap'), chatEl = document.getElementById('p-chat');
    if (!stageEl || !wrap) return;
    const sr = stageEl.getBoundingClientRect();
    let cx = sr.left + sr.width / 2, span = sr.width;
    if (chatEl) {
      const r = chatEl.getBoundingClientRect();
      if (r.left < sr.right && r.right > sr.left) {
        const l = Math.max(0, r.left - sr.left), rr = Math.max(0, sr.right - r.right);
        if (l >= rr) { cx = sr.left + l / 2; span = l; } else { cx = r.right + rr / 2; span = rr; }
      }
    }
    const reads = document.querySelector('.core-read');
    const foot = wrap.offsetWidth + (reads && reads.offsetWidth ? 2 * (reads.offsetWidth + 12) : 0);
    const scale = Math.min(1, Math.max(0.42, (span - 24) / foot));
    wrap.style.transform = `translateX(${Math.round(cx - (sr.left + sr.width / 2))}px) scale(${scale.toFixed(3)})`;
  }
  /** The phone (390 x 844): one panel between the top bar and the tab bar, or opts.full for a whole-screen view. */
  function phone(opts) {
    document.body.innerHTML = '<div class="aurora a1" aria-hidden="true"></div><div class="aurora a2" aria-hidden="true"></div><div class="r9-field" aria-hidden="true"></div>' +
      (opts.full ? panel(Object.assign({ full: true }, opts.panel)) + camChip(opts.chip) : `<div class="deck">${topbar(true, opts.alert)}</div>${panel(opts.panel)}${dock([opts.panel.id], true)}${camChip(opts.chip)}`) +
      (opts.alarm || '');
    ready();
  }
  /** The home laptop's own page (localhost:8098/kitchen, R9.1 plan D3): not the console, but in its look: the
   *  console's background, a top bar with the brand and "this laptop only", and one panel. opts.panel as panel(). */
  function localPage(opts) {
    const bar = `<header class="topbar" role="banner"><div class="brand"><span class="core" aria-hidden="true">${coreSVG('sm')}</span><b class="wordmark">JARVIS</b>` +
      '<span class="status"><i aria-hidden="true"></i><span>This laptop only</span></span></div>' +
      `<div class="timebox" aria-hidden="true"><time class="clock">${CLOCK}</time><span class="date">localhost:8098/kitchen</span></div>` +
      `<div class="tools">${btn('Sign out', 'r91-signout')}</div></header>`;
    document.body.innerHTML = '<div class="aurora a1" aria-hidden="true"></div><div class="aurora a2" aria-hidden="true"></div><div class="r9-field" aria-hidden="true"></div>' +
      `<div class="deck r91-local">${bar}</div>${panel(opts.panel)}`;
    ready();
  }
  function ready() { requestAnimationFrame(() => requestAnimationFrame(() => { root.dataset.ready = '1'; })); }

  // ---- the Camera panel's frame (console-camera-panel.js): intro line, the tab strip, one pane -----------------------
  const CAM_TABS = [['look', 'Look'], ['results', 'Results'], ['cameras', 'Cameras'], ['wardrobe', 'Wardrobe'], ['desk', 'Desk'], ['workout', 'Workout'], ['kitchen', 'Kitchen']];
  function camFrame(sel, pane) {
    const tabs = CAM_TABS.map(([id, t]) => `<button class="hp-tab" type="button" role="tab" id="camt-${id}" aria-selected="${id === sel}" aria-controls="camp-${id}" tabindex="${id === sel ? 0 : -1}">${t}</button>`).join('');
    return '<p class="sfine">JARVIS looks on this device. A picture leaves it only when you press a button that says so.</p>' +
      `<div class="hp-tabs" role="tablist" aria-label="Camera">${tabs}</div><div class="hp-pane" role="tabpanel" id="camp-${sel}" aria-labelledby="camt-${sel}" tabindex="0">${pane}</div>`;
  }
  // ---- the Helpers panel's frame (console-helpers.js): the clock line, the tab strip, one pane (R9's) -------------------
  const HP_TABS = [['today', 'Today'], ['house', 'Home'], ['nudges', 'Nudges'], ['kitchen', 'Kitchen'], ['watch', 'Watch'], ['wardrobe', 'Wardrobe']];
  function helpersFrame(sel, pane) {
    const tabs = HP_TABS.map(([id, t]) => `<button class="hp-tab" type="button" role="tab" id="hpt-${id}" aria-selected="${id === sel}" aria-controls="hpp-${id}" tabindex="${id === sel ? 0 : -1}">${t}</button>`).join('');
    return '<p class="sfine hp-status">Reminders are checked every 5 minutes. Last run 07:40.</p>' +
      `<div class="hp-tabs" role="tablist" aria-label="Helpers">${tabs}</div><div class="hp-pane" role="tabpanel" id="hpp-${sel}" aria-labelledby="hpt-${sel}" tabindex="0">${pane}</div>`;
  }
  const chip = (st, word) => `<span class="vt-chip"${st ? ` data-status="${st}"` : ''}>${esc(word)}</span>`;
  const btn = (label, cls, extra) => `<button class="btn lift sact${cls ? ' ' + cls : ''}" type="button"${extra || ''}>${label}</button>`;
  const sw = (on, label) => `<button class="bsw" type="button" aria-pressed="${on}" aria-label="${esc(label)}"><span class="track" aria-hidden="true"><i></i></span><span class="st">${on ? 'On' : 'Off'}</span></button>`;
  const mark = (kind) => icon({ ok: 'check', warn: 'warn', no: 'no', wait: 'wait', need: 'diamond' }[kind], 1.8);

  /** Scroll a panel body so the element with this id sits near its top (a state whose point is lower down). */
  function scrollTo(id, pad) {
    const el = document.getElementById(id), body = el && el.closest('.pbody');
    if (!body) return;
    body.scrollTop += el.getBoundingClientRect().top - body.getBoundingClientRect().top - (pad == null ? 8 : pad);
  }

  window.R9 = Object.freeze({ P, esc, icon, promise, laptop, phone, localPage, coreSVG, camFrame, helpersFrame, chip, btn, sw, mark, scrollTo, CLOCK });
}());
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
// docs/plans/r9-1-mockups/tools/kcam.js -- the R9.1 Kitchen camera's pieces for the four mockup pages, drawn with the
// console's own classes (the built R9 Kitchen pane's .r9-kit and console-kitchen.css; .hp-sec, .hp-row.r8-sess,
// .hp-row.r8-cam, .r8-health, .r8-progs, .vt-card.r8-card, .vt-chip, .tiles, .r8-big, .mbar, .r8-checks, .r9-steps,
// .vopt, .seg, .btn.sact, .bnote, .r8-promise, the BP card's urgent box .bnote.bad.r8-bp-steps and its chart
// .r8-bp-chart) and tools/r91-common.css. It follows the R9.1 plan (docs/plans/r9-1-kitchen-camera.md v9.1.1 on
// r9-1-plan): each coach its own session (Check or Start, Stop; D6), the set-ups marked on the home laptop's own page
// (D3), the tiffin lists in Helpers -> Kitchen, the boil-over warning spoken by the open screen and pushed to the phone
// (D7). Fixed example data for Wed 2 Dec 2026, 07:42 IST, a morning in his kitchen. Mockups only: nothing here is
// product code. Needs tools/deck.js (window.R9) and tools/pics.js (window.R9PIC).
(function () {
  'use strict';
  const { icon, promise, chip, btn } = window.R9;
  const PIC = window.R9PIC;
  const EXTRA = 'This is an extra warning only. It is not a fire or gas detector.';
  const SAID = 'Your pot may boil over. Check the stove.';
  const NEXT = '“Jarvis, next”';

  // ---- small builders ------------------------------------------------------------------------------------------
  const slug = (s) => s.replace(/\W+/g, '');
  const seg = (name, opts, sel, cls, id) => `<div class="seg${cls ? ' ' + cls : ''}"${id ? ` id="${id}"` : ''} role="radiogroup" aria-label="${name}">` +
    opts.map((o, i) => `<input class="opt-in" type="radio" name="r91-${slug(name)}" id="r91-${slug(name)}-${i}"${i === sel ? ' checked' : ''}><label class="seg-opt" for="r91-${slug(name)}-${i}">${o}</label>`).join('') + '</div>';
  const tiles = (list) => `<div class="tiles">${list.map(([v, k]) => `<div class="tile"><b>${v}</b><span>${k}</span></div>`).join('')}</div>`;
  const big = (value, unit) => `<div class="r8-big"><b>${value}</b><span>${unit}</span></div>`;
  const card = (id, title, chipHtml, body, cls, role) => `<section class="vt-card r8-card${cls ? ' ' + cls : ''}" id="${id}" aria-labelledby="${id}-h"${role ? ` role="${role}"` : ''}>` +
    `<div class="rhead"><h3 class="k nw" id="${id}-h">${title}</h3>${chipHtml || ''}</div>${body}</section>`;
  const checks = (rows) => `<ul class="r8-checks">${rows.map(([cls, mark, name, small, word]) => `<li class="${cls}"><span class="r8-mark" aria-hidden="true">${mark}</span>` +
    `<span>${name}${small ? `<small>${small}</small>` : ''}</span><em>${word}</em></li>`).join('')}</ul>`;
  const extra = () => `<p class="bnote r91-extra">${icon('warn', 1.8)}<b>${EXTRA}</b></p>`;
  const acts = (...b) => `<div class="sacts">${b.join('')}</div>`;
  const steps = (list, cls) => `<ol class="r9-steps${cls ? ' ' + cls : ''}">${list.map(([t, s, st]) => `<li class="${st === 'done' ? 'done' : st === 'now' ? 'r91-now' : ''}"${st === 'now' ? ' aria-current="step"' : ''}><b>${t}</b>${s ? `<small>${s}</small>` : ''}</li>`).join('')}</ol>`;

  /** The Kitchen pane's top: the built pane's root (.r9-kit) with R9.1's two-way choice, Kitchen camera first. */
  const pane = (inner) => `<div class="r9-kit kitchen-pane r91-kit">${seg('Kitchen', ['Kitchen camera', 'Photo coaches'], 0, 'two r91-seg', 'r91-seg')}${inner}</div>`;

  // ---- screen 1: the camera, its set-ups, the six coaches ---------------------------------------------------------------
  const camPromise = (where) => where === 'phone'
    ? promise('The kitchen camera’s pictures stay on the home laptop.', 'This phone gets only words and numbers: what each coach found, and when.')
    : promise('The kitchen camera’s pictures stay on the home laptop.', 'It looks only while a coach runs, only inside the spots you marked, and records nothing. Counts, times and scores are kept, sealed.');

  function cameraRow(live) {
    return `<div class="hp-row r8-cam"><div class="hp-txt"><b>Kitchen camera${live ? chip('ok', 'Camera on') : chip('', 'Not looking')}</b>` +
      '<span class="r8-sub">Through the home kit · Kitchen spot · kitchen coaches allowed</span>' +
      `<span class="r8-health"><i class="dot ok" aria-hidden="true"></i><span>${live ? 'Watching for 4 coaches · 2 frames a second' : 'Seen 07:20 · its stream is closed until a coach starts'}</span></span></div>` +
      `<div class="hp-acts">${btn('Switch off', '', ' aria-label="Switch off the kitchen camera"')}</div></div>`;
  }
  const setups = () => '<section class="hp-sec r8-add" id="r91-setups"><h3 class="hp-h">Set-ups on the home laptop</h3>' +
    '<ul class="r8-progs"><li><span>Tiffin box 1</span><em>4 compartments · 1 beside · 4 clips</em></li><li><span>Prep bowls</span><em>6 spots</em></li>' +
    '<li><span>Pot 1</span><em>its rim</em></li><li><span>Batter jar 1</span><em>3 marks</em></li></ul>' +
    '<p class="sfine">Marked on the home laptop’s own page, localhost:8098/kitchen. Its still never leaves the laptop; only these counts come here.</p></section>';
  const WHAT = {
    tiffin: 'Checks the packed tiffin against your packing list',
    latch: 'Says which of the lid’s clips is still open',
    prep: 'Ticks a recipe’s ingredients as their bowls fill',
    batter: 'The dosa or idli batter’s rise in its marked jar, overnight',
    'boil-over': 'Watches the marked pot’s rim for rising foam, and says so aloud',
    'cook-steps': 'A saved recipe’s steps, one at a time',
  };
  const NAMES = [['tiffin', 'Tiffin check'], ['latch', 'Lid clips'], ['prep', 'Prep checklist'], ['batter', 'Batter rise'], ['boil-over', 'Boil-over watch'], ['cook-steps', 'Cooking steps']];
  // [chip status, chip word, the one-line state, the button: Check | Start | Stop | '']
  const STATES = {
    none: Object.fromEntries(NAMES.map(([id]) => [id, ['', 'Waits', WHAT[id], '']])),
    ready: {
      tiffin: ['', 'Ready', 'Box 1 · your list “School tiffin”: 5 things', 'Check'],
      latch: ['', 'Ready', 'Box 1 · 4 clips marked', 'Check'],
      prep: ['', 'Ready', 'Pick a saved recipe; 6 prep bowls marked', 'Start'],
      batter: ['', 'Ready', 'Jar 1 · says when it has doubled · last +45 %, 28 Nov', 'Start'],
      'boil-over': ['', 'Ready', 'Pot 1’s rim marked · watches for up to 2 hours', 'Start'],
      'cook-steps': ['', 'Voice-guided', 'Runs with Boil-over watch on the same pot', 'Start'],
    },
    live: {
      tiffin: ['amber', 'Missing 1', 'Checked 07:31 · compartment 4, curd, looks empty', 'Check'],
      latch: ['amber', '3 of 4', 'Checked 07:33 · clip 2, on the right, is open', 'Check'],
      prep: ['ok', '5 of 7', 'Vegetable upma · running until 08:36', 'Stop'],
      batter: ['ok', '+38 %', 'Since 21:40 · a check every 5 minutes', 'Stop'],
      'boil-over': ['ok', 'Calm', 'Pot 1 · running until 09:28', 'Stop'],
      'cook-steps': ['ok', 'Step 3 of 6', 'Say ' + NEXT + ' when a step is done', 'Stop'],
    },
  };
  STATES.warn = Object.assign({}, STATES.live, { 'boil-over': ['red', 'Warning', '07:44 · foam near the rim · said aloud', 'Stop'] });
  STATES.unsure = Object.assign({}, STATES.live, { latch: ['amber', 'Please look', 'Checked 07:36 · not sure about clip 3', 'Check'] });
  function coaches(state) {
    const st = STATES[state];
    const rows = NAMES.map(([id, name]) => {
      const [cs, cw, line, act] = st[id];
      const b = act ? btn(act, act === 'Start' ? '' : act === 'Stop' ? '' : '', ` aria-label="${act} ${name}"`) : '';
      const row = `<div class="hp-row r8-sess r91-coach" id="r91-row-${id}"><div class="hp-txt"><b>${name}${chip(cs, cw)}</b><small>${line}</small></div>` +
        (b ? `<div class="hp-acts">${b}</div>` : '') + '</div>';
      return id === 'boil-over' ? row + extra() : row;
    }).join('');
    const foot = state === 'none' ? '<p class="sfine">Listed, never offered, until a kitchen camera is added: each waits for one.</p>'
      : '<p class="sfine">Each coach looks only in its own session: a check, or from Start until Stop or its end. “Jarvis, cameras off” ends them all at once.</p>';
    return `<section class="hp-sec r8-add r91-coaches" id="r91-coaches"><h3 class="hp-h">${state === 'none' ? 'Six coaches' : 'Coaches'}</h3>${rows}${foot}</section>`;
  }
  /** Camera -> Kitchen -> Kitchen camera. state: none | ready | live | unsure | warn; where: laptop | phone. */
  function kitchenCamera(state, where) {
    let top;
    if (state === 'none') {
      top = '<section class="hp-sec r8-add" id="r91-cam"><h3 class="hp-h">Kitchen camera</h3>' +
        '<div class="bnote r91-none"><p><b>No kitchen camera yet.</b> These coaches need a camera fixed over the counter, read on the home laptop (about ₹2,000, yours to buy).</p>' +
        '<ol class="r9-tips"><li>Check it in Camera, Cameras, Check a camera: it must pass with its internet blocked.</li>' +
        '<li>Add it, spot Kitchen, then tap Allow the kitchen coaches.</li><li>Mark your spots once on the home laptop, at localhost:8098/kitchen.</li></ol>' +
        acts(btn('Open Cameras', 'primary')) + '</div></section>';
    } else {
      top = `<section class="hp-sec r8-add" id="r91-cam"><h3 class="hp-h">Kitchen camera</h3>${cameraRow(state !== 'ready')}</section>${setups()}`;
    }
    const found = ['live', 'unsure', 'warn'].includes(state) ? results(state) : '';
    return pane(camPromise(where) + top + coaches(state) + found);
  }

  // ---- screen 3: what each coach found (words, numbers and drawn maps: never a picture) -----------------------------------
  function tiffinCard() {
    const cell = (n, name, ok, wide) => `<div class="r91-cell${ok ? '' : ' miss'}${wide ? ' wide' : ''}"><span class="r91-n">${n}</span><b>${name}</b><em>${ok ? '✓ Seen' : '◆ Looks empty'}</em></div>`;
    return card('r91-tiffin', 'Tiffin check', chip('amber', 'Missing 1'),
      '<p class="r8-lead">Missing: curd.</p><p class="sfine">Checked 07:31 against “School tiffin”: compartment 4 looks empty. It checks that each place holds something, not what it is.</p>' +
      `<div class="r91-map" role="img" aria-label="Box 1 from above: compartments 1 to 3 hold something, compartment 4 (curd) looks empty, the spoon is beside it">${cell(1, 'Rice', true)}${cell(2, 'Dal', true)}${cell(3, 'Cabbage thoran', true)}${cell(4, 'Curd', false)}${cell('B1', 'Spoon, beside', true, true)}</div>` +
      acts(btn('Confirm', 'primary', ' aria-label="Confirm: curd is missing"'), btn('It’s there')) +
      '<p class="sfine">Confirm keeps “1 missing”. It’s there keeps your answer instead.</p>', 'r8-warn');
  }
  function lidMap(states) { // states: {1: 'ok'|'open'|'unsure', ...}; positions: 1 top, 2 right, 3 bottom, 4 left
    const where = ['', 'Top', 'Right', 'Bottom', 'Left'], word = { ok: '✓ Shut', open: '◆ Open', unsure: '? Not sure' };
    const clip = (k) => `<span class="r91-clip c${k} ${states[k]}"><b>${k} · ${where[k]}</b><em>${word[states[k]]}</em></span>`;
    const label = [1, 2, 3, 4].map((k) => `clip ${k} ${where[k].toLowerCase()} ${word[states[k]].slice(2).toLowerCase()}`).join(', ');
    return `<div class="r91-lid" role="img" aria-label="The lid from above: ${label}"><i class="r91-lidbox" aria-hidden="true"></i>${[1, 2, 3, 4].map(clip).join('')}</div>`;
  }
  function latchCard(unsure) {
    if (unsure) {
      return card('r91-latch', 'Lid clips', chip('amber', 'Please look'),
        '<p class="r8-lead">Please look at clip 3.</p><p class="sfine">Checked 07:36. Steam on the lid hides the bottom clip, so I can’t tell; the other three are shut.</p>' +
        lidMap({ 1: 'ok', 2: 'ok', 3: 'unsure', 4: 'ok' }) +
        acts(btn('It’s shut', 'primary', ' aria-label="Clip 3 is shut"'), btn('It’s open', '', ' aria-label="Clip 3 is open"')) +
        '<p class="sfine">Asked because I wasn’t sure: I never guess a clip. Your answer is kept with this check.</p>', 'r8-warn', 'alert');
    }
    return card('r91-latch', 'Lid clips', chip('amber', '3 of 4'),
      '<p class="r8-lead">3 of 4 clips latched. Clip 2, on the right, is open.</p><p class="sfine">Checked 07:33, when you put the closed box on its spot.</p>' +
      lidMap({ 1: 'ok', 2: 'open', 3: 'ok', 4: 'ok' }) + acts(btn('Check again', 'primary'), btn('It’s shut')), 'r8-warn');
  }
  function prepCard() {
    return card('r91-prep', 'Prep checklist', chip('', 'Vegetable upma'),
      `${big('5 of 7', 'seen')}<div class="mbar" role="meter" aria-valuemin="0" aria-valuemax="7" aria-valuenow="5" aria-label="5 of 7 ingredients seen"><i style="width:71%"></i></div>` +
      checks([['ok', '✓', 'Rava', 'Bowl 1', 'Seen'], ['ok', '✓', 'Onion', 'Bowl 2', 'Seen'], ['ok', '✓', 'Green chillies', 'Bowl 3', 'Seen'], ['ok', '✓', 'Ginger', 'Bowl 4', 'Seen'],
        ['ok', '✓', 'Carrot and beans', 'Bowl 5', 'Seen'], ['ok', '✓', 'Mustard seeds', 'No bowl: you ticked it', 'You ticked'],
        ['warn', '◆', 'Curry leaves', 'Bowl 6 is still empty', 'Not yet']]) +
      tiles([['5', 'Seen'], ['1', 'You ticked'], ['6 min', 'So far']]) +
      acts(btn('Tick curry leaves'), btn('Done', 'primary')) + '<p class="sfine">Your ticks always win. The minutes it took are kept.</p>');
  }
  // the batter's rise every 30 minutes since 21:40 (percent of the height between "start" and "top"; checked every 5)
  const RISE = [0, 0, 1, 2, 4, 6, 9, 12, 15, 18, 21, 24, 27, 29, 31, 33, 34, 35, 36, 37, 38];
  function chart() {
    const W = 360, H = 150, L = 34, R = 10, T = 10, B = 24, max = 50;
    const x = (i) => L + (W - L - R) * i / (RISE.length - 1), y = (v) => T + (H - T - B) * (1 - v / max);
    const grid = [0, 25, 50].map((v) => `<line class="r8-bp-grid" x1="${L}" x2="${W - R}" y1="${y(v).toFixed(1)}" y2="${y(v).toFixed(1)}"/><text x="${L - 6}" y="${(y(v) + 3.5).toFixed(1)}" text-anchor="end">${v} %</text>`).join('');
    const xs = [[0, '21:40'], [4, '23:40'], [8, '01:40'], [12, '03:40'], [16, '05:40'], [20, '07:40']].map(([i, t]) => `<text x="${x(i).toFixed(1)}" y="${H - 6}" text-anchor="middle">${t}</text>`).join('');
    const pts = RISE.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' ');
    return `<svg class="r8-bp-chart r91-chart" viewBox="0 0 ${W} ${H}" role="img" aria-label="The batter's rise since 21:40, every half hour: 0 % to 38 %, slower since about 05:00">` +
      `${grid}${xs}<polyline class="r8-bp-line top" points="${pts}"/><circle class="r8-bp-dot top" cx="${x(20).toFixed(1)}" cy="${y(38).toFixed(1)}" r="4"/></svg>`;
  }
  function batterCard() {
    return card('r91-batter', 'Batter rise', chip('ok', 'Rising'),
      `${big('+38 %', 'since 21:40')}<p class="sfine">Of the jar’s marked height. Slower since 05:00: about 1 % an hour now. I’ll say when it has doubled.</p>` +
      `<h4 class="r8-sub-h">The rise over 10 hours</h4>${chart()}` +
      '<ul class="r8-bp-key"><li><i class="r8-bp-sw" aria-hidden="true"></i>Rise, every half hour (checked every 5 min)</li></ul>' +
      tiles([['+38 %', 'Rise'], ['46', 'Bubbles'], ['1 %', 'An hour now']]) +
      '<details class="r8-bp-every"><summary>Every reading</summary></details>' +
      '<p class="sfine">Your last batter rose 45 % (28 Nov). The same checks always give the same trend.</p>' + acts(btn('Stop', '', ' aria-label="Stop Batter rise"')));
  }
  function boilCard(warn) {
    if (warn) {
      return card('r91-boil', 'Boil-over watch', chip('red', 'Warning'),
        `<div class="bnote bad r8-bp-steps r91-urgent" role="alert"><h4>Boil-over warning · 07:44</h4><p>${SAID}</p></div>` +
        tiles([['07:44', 'Warned'], ['1', 'Warnings'], ['16 min', 'Watching']]) + acts(btn('Dismiss', 'primary'), btn('Not boiling over')) + extra());
    }
    return card('r91-boil', 'Boil-over watch', chip('ok', 'Calm'),
      '<p class="r8-lead">Calm. Watching pot 1 until 09:28.</p><p class="sfine">Foam at the rim: none. A warning is said aloud even with Voice off, and sent to your phone.</p>' +
      acts(btn('Keep watching · 1 hour more'), btn('Stop', '', ' aria-label="Stop Boil-over watch"')) + extra());
  }
  const STEP_LIST = [
    ['Heat the oil; add mustard seeds', 'Done 07:36', 'done'],
    ['Add onion, green chillies, ginger and curry leaves; fry 2 minutes', 'Done 07:39', 'done'],
    ['Add the carrot and beans; cook 3 minutes', 'Now', 'now'],
    ['Add 2 cups of water and salt; bring it to a boil', '', ''],
    ['Pour in the rava slowly, stirring', '', ''],
    ['Cover; rest 2 minutes off the heat', '', ''],
  ];
  function stepsCard() {
    return card('r91-steps', 'Cooking steps', chip('', 'Voice-guided'),
      `<p class="bnote r91-voice">${icon('mic', 1.8)}<span>Watching the pot isn’t reliable enough yet, so I go step by step when you say ${NEXT}.</span></p>` +
      `<p class="r91-step"><b>Step 3 of 6</b> <span>· say ${NEXT}</span></p><p class="r9-say">Add the carrot and beans. Cook 3 minutes.</p>` +
      `<div class="r91-ctl">${btn(icon('back') + 'Back')}${btn('Next' + icon('next'), 'primary')}</div>` +
      acts(btn(icon('speak') + 'Repeat the step')) +
      `<h4 class="r8-sub-h">Vegetable upma · 6 steps</h4>${steps(STEP_LIST)}` +
      '<p class="sfine">Boil-over watch runs with it, on the same pot. Steps are said aloud with Voice on; the boil-over warning even with Voice off.</p>');
  }
  /** What the coaches found, under the list: the warning first when there is one. state: live | unsure | warn. */
  function results(state) {
    const cards = [tiffinCard(), latchCard(state === 'unsure'), prepCard(), batterCard(), boilCard(state === 'warn'), stepsCard()];
    if (state === 'warn') cards.unshift(cards.splice(4, 1)[0]);
    return `<section class="hp-sec r8-add r91-found" id="r91-found"><h3 class="hp-h">What they found</h3>${cards.join('')}</section>`;
  }

  // ---- screen 4: the warning, above everything ------------------------------------------------------------------------
  /** The boil-over warning as a page-level banner (role=alert; never closes by itself). where: laptop | phone. */
  function alarm(where) {
    const aloud = where === 'phone' ? 'Said aloud on this phone, even with Voice off · pot 1.' : 'Said aloud now, even with Voice off, and sent to your phone · pot 1.';
    return `<section class="r91-alarm r91-${where}" role="alert" aria-labelledby="r91-al-h"><div class="r91-al-icon" aria-hidden="true">${icon('warn', 1.8)}</div>` +
      `<div class="r91-al-txt"><h2 class="r91-al-h" id="r91-al-h">Boil-over warning · 07:44</h2><p class="r91-al-said">“${SAID}”</p>` +
      `<p class="r91-al-aloud">${icon('speak', 1.8)}<span>${aloud}</span></p></div>` +
      `<div class="r91-al-act">${btn('Dismiss', 'primary', ' id="r91-dismiss"')}${btn('Not boiling over')}</div>` +
      `<p class="r91-al-extra"><b>${EXTRA}</b> JARVIS never controls the stove.</p></section>`;
  }

  // ---- screen 2: marking the spots once, on the home laptop's own page (plan D3), and the tiffin list (Helpers) ---------
  const KEYS = '<p class="sfine r91-keys">No mouse needed: Tab to a mark, move it with the arrow keys, resize a box with Shift and the arrows.</p>';
  /** marks: [{kind:'box'|'line'|'spot'|'rim', x, y, w, h, n, tag, cls}] in percent of the still */
  function still(pic, marks, cap) {
    const m = marks.map((k) => {
      const pos = `left:${k.x}%;top:${k.y}%` + (k.w != null ? `;width:${k.w}%` : '') + (k.h != null ? `;height:${k.h}%` : '');
      if (k.kind === 'box') return `<span class="r91-box${k.cls ? ' ' + k.cls : ''}" style="${pos}"><i class="r91-badge">${k.n}</i>${k.tag ? `<em class="r91-tag">${k.tag}</em>` : ''}</span>`;
      if (k.kind === 'rim') return `<span class="r91-rim" style="${pos}"><i></i><i></i><i></i><i></i><em class="r91-tag">${k.tag}</em></span>`;
      if (k.kind === 'line') return `<span class="r91-line${k.cls ? ' ' + k.cls : ''}" style="${pos}"><em class="r91-tag">${k.tag}</em></span>`;
      return `<span class="r91-spot${k.cls ? ' ' + k.cls : ''}" style="${pos}"><i class="r91-badge">${k.n}</i></span>`;
    }).join('');
    return `<figure class="r91-still" id="r91-still">${pic}<div class="r91-marks" aria-hidden="true">${m}</div><figcaption>${cap}</figcaption></figure>`;
  }
  const marked = (rows) => checks(rows.map(([name, small, done]) => [done ? 'ok' : 'warn', done ? '✓' : '◆', name, small, done ? 'Marked' : 'Next']));
  const SETUPS = {
    tiffin: {
      title: 'Tiffin box 1',
      pic: () => still(PIC.tiffin({ empty: true }), [
        { kind: 'box', x: 19, y: 19, w: 61.5, h: 66, n: 'B', tag: 'Box 1', cls: 'outline' },
        { kind: 'box', x: 22.2, y: 24.5, w: 26.3, h: 33.5, n: 1 }, { kind: 'box', x: 50.3, y: 24.5, w: 25.6, h: 26, n: 2 },
        { kind: 'box', x: 22.2, y: 60.5, w: 26.3, h: 19, n: 3 }, { kind: 'box', x: 50.3, y: 53, w: 25.6, h: 26.5, n: 4 },
        { kind: 'box', x: 2.5, y: 66, w: 15, h: 18, n: 'S1', tag: 'Beside' },
      ], 'Still · 07:20 · the box empty and open'),
      side: () => steps([['Put the empty box on its spot, open', 'Mark the spot on the counter with tape', 'done'], ['Take a still', '07:20, held in memory only', 'done'],
        ['Drag round the box, then each compartment and each spot beside it', '4 compartments and 1 spot beside', 'now']]) +
        marked([['Box outline', 'On its counter spot', true], ['Compartments 1 to 4', '', true], ['Beside spot 1', 'For a spoon or a bottle', true]]) +
        '<p class="bnote r91-note">What goes where is your packing list, in JARVIS, Helpers, Kitchen, Tiffin lists. This page never sees its words: it keeps only the numbers.</p>' +
        acts(btn('Save box 1', 'primary'), btn('Take a new still')),
    },
    lid: {
      title: 'Clips of box 1',
      pic: () => still(PIC.lid(), [
        { kind: 'spot', x: 50, y: 17.2, n: 1 }, { kind: 'spot', x: 76.4, y: 50, n: 2 },
        { kind: 'spot', x: 50, y: 82.8, n: 3 }, { kind: 'spot', x: 23.6, y: 50, n: 4, cls: 'now' },
      ], 'Still · 07:21 · every clip shut'),
      side: () => steps([['Close the box, every clip shut', '', 'done'], ['Take a still and click each clip', '4 clips: top, right, bottom, left', 'done'],
        ['Open every clip and take a second still', 'So I know open from shut on your box', 'now']]) +
        marked([['Clip 1 · top', 'Shut still', true], ['Clip 2 · right', 'Shut still', true], ['Clip 3 · bottom', 'Shut still', true], ['Clip 4 · left', 'Shut still', true], ['Every clip open', 'The second still', false]]) +
        acts(btn('Take the open still', 'primary'), btn('Save')) + '<p class="sfine">A clip too small in the picture is refused: bring the box closer, or use the camera’s main stream.</p>',
    },
    batter: {
      title: 'Batter jar 1',
      pic: () => still(PIC.jar(0.35), [
        { kind: 'line', x: 36, y: 25, w: 30, tag: 'Top', cls: 'top' }, { kind: 'line', x: 36, y: 61.5, w: 30, tag: 'Start · today', cls: 'now' },
        { kind: 'line', x: 36, y: 82, w: 30, tag: 'Bottom' },
      ], 'Still · 21:40 · the jar on its spot'),
      side: () => steps([['Put the jar on its spot', '', 'done'], ['Click the inside bottom of the jar', 'Bottom marked', 'done'], ['Click the batter’s top today', 'Start: 35 % of the jar', 'done'], ['Click the jar’s top', 'Top marked', 'done']]) +
        `<fieldset class="r9-fs"><legend class="hp-h">Tell me when it has risen</legend>${seg('Target', ['+50 %', '+100 %', '+150 %', '+200 %'], 1, 'r9-four')}</fieldset>` +
        '<p class="sfine">The rise is the batter’s top between Start and Top, checked every 5 minutes. Keep the jar on its spot.</p>' + acts(btn('Save jar 1', 'primary'), btn('Take a new still')),
    },
    pot: {
      title: 'Pot 1',
      pic: () => still(PIC.stove(), [{ kind: 'rim', x: 15.6, y: 33, w: 37.6, h: 32, tag: 'Rim · pot 1' }], 'Still · 07:22 · the pot on its burner'),
      side: () => steps([['Put the pot on its burner, lid off', '', 'done'], ['Drag a box round its rim', 'Rim marked', 'done'], ['Optional: put the lid on and take a lid-on still', 'So I say “Lid on” instead of guessing', 'now']]) +
        extra() + '<p class="sfine">Keep the camera at least a metre from the flame. I watch the rim for rising foam; I never control the stove.</p>' +
        acts(btn('Save pot 1', 'primary'), btn('Take a lid-on still')),
    },
  };
  const PAGE_TABS = [['tiffin', 'Tiffin box'], ['lid', 'Clips'], ['prep', 'Prep bowls'], ['pot', 'Pot'], ['batter', 'Batter jar']];
  /** Screen 2: the home laptop's own page, one kind of set-up (tiffin | lid | batter | pot). */
  function setupPage(kind) {
    const s = SETUPS[kind];
    const tabs = PAGE_TABS.map(([id, t]) => `<button class="hp-tab" type="button" role="tab" aria-selected="${id === kind}" tabindex="${id === kind ? 0 : -1}">${t}</button>`).join('');
    return '<div class="r9-kit r91-kit r91-page">' +
      promise('This still stays on this laptop.', 'It is held in memory while you mark it, never saved or sent anywhere, and dropped when you save. Only your marks are kept here, as numbers.') +
      `<div class="hp-tabs r91-ptabs" role="tablist" aria-label="Set-ups">${tabs}</div>` +
      `<div class="r91-cols"><div class="r91-colL">${s.pic()}${KEYS}</div><div class="r91-colR"><h3 class="r91-sh">${s.title}</h3>${s.side()}</div></div></div>`;
  }
  /** Screen 2, the list: Helpers -> Kitchen -> Tiffin lists (plan 4.9): what goes where, ticked once. */
  function tiffinList() {
    const sel = (what, n) => `<select class="minput" aria-label="Where ${what} goes">${['Not packed', 'Compartment 1', 'Compartment 2', 'Compartment 3', 'Compartment 4', 'Beside spot 1'].map((t, i) => `<option${i === n ? ' selected' : ''}>${t}</option>`).join('')}</select>`;
    const opt = (id, title, sub, n, on) => `<label class="vopt" for="${id}"><input class="vin" type="checkbox" id="${id}"${on ? ' checked' : ''}><span class="vlab"><b>${title}</b>${sub ? `<small>${sub}</small>` : ''}</span>${sel(title.toLowerCase(), n)}</label>`;
    return '<div class="hp-kitchen r91-kit">' +
      '<section class="hp-sec" id="r91-lists"><h3 class="hp-h">Tiffin lists</h3>' +
      '<div class="r91-listhead"><label class="hp-field"><span class="snote">List</span><input class="minput" type="text" value="School tiffin" autocomplete="off"></label>' +
      `<label class="hp-field"><span class="snote">Box</span><select class="minput"><option>Box 1</option></select></label></div>` +
      '<p class="sfine">Tick what goes in the box and where. Pick from the list or type your own words.</p>' +
      `<div class="vlist">${opt('r91-l1', 'Rice', 'From the list', 1, true)}${opt('r91-l2', 'Dal', 'From the list', 2, true)}${opt('r91-l3', 'Cabbage thoran', 'Your words', 3, true)}` +
      `${opt('r91-l4', 'Curd', 'From the list', 4, true)}${opt('r91-l5', 'Spoon', 'From the list · found by name too', 5, true)}${opt('r91-l6', 'Pickle', 'From the list', 0, false)}${opt('r91-l7', 'Water bottle', 'From the list', 0, false)}</div>` +
      '<label class="hp-field"><span class="snote">Add an item</span><input class="minput" type="text" placeholder="napkin, fruit, a sweet" autocomplete="off"></label>' +
      acts(btn('Save list', 'primary'), btn('Check the tiffin now')) +
      '<p class="sfine">Your words stay sealed in JARVIS. The home laptop gets only the numbers: which compartments to check.</p></section>' +
      '<section class="hp-sec"><h3 class="hp-h">Pantry</h3><p class="sfine hp-empty">9 items · 2 running low · 1 to use soon.</p></section></div>';
  }

  window.R9K = Object.freeze({ pane, kitchenCamera, results, tiffinCard, latchCard, prepCard, batterCard, boilCard, stepsCard, alarm, setupPage, tiffinList, EXTRA, SAID });
}());
