// kit/kit.js -- made by tools/kit.py from tools/deck.js, tools/hands.js, tools/gesture.js; edit those, never this file.
// docs/plans/r8-2-mockups/tools/deck.js -- R8.2's copy of R10's deck stand-in (docs/plans/r10-mockups/tools/deck.js on
// r10-mockups, itself R9.1's, R9's and R8's): top bar, 24-hour ruler, rails, the 2D Core, floating panels, the dock
// (laptop) or tab bar (phone). It only draws markup with the console's own classes (kit/kit.css styles it), with fixed
// example numbers: nothing here is product code. R8.2 changes: the date and time (Mon 7 Dec 2026, 19:40, an evening at
// home), the laptop frame at 1440 x 900 (the panels placed from the window's width), and the gesture chip (opts.gest)
// drawn beside the console's own "Camera on" chip. The Camera panel keeps R10's eight tabs, 4 + 4: R8.2 adds no tab.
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
  const CLOCK = '19:40', DATE = 'Mon Dec 07 2026';
  const NOW_H = Number(CLOCK.slice(0, 2)) + Number(CLOCK.slice(3)) / 60;
  const promise = (bold, rest) => `<p class="r8-promise">${icon('eye')}<span><b>${bold}</b> ${rest}</span></p>`;
  function panel(p) {
    const style = P.v === 'laptop' && !p.full ? ` style="left:${p.x}px;top:${p.y}px;width:${p.w}px;${p.h ? 'height:' + p.h + 'px' : ''}"` : '';
    const acts = p.full || p.bare ? '' : `<div class="pacts">${p.edit ? `<button class="pbtn" type="button" aria-label="New conversation">${icon('edit')}</button>` : ''}<button class="pbtn grip" type="button" aria-label="Move ${esc(p.title)} panel with arrow keys">${icon('grip')}</button><button class="pbtn" type="button" aria-label="Close ${esc(p.title)} panel">${icon('close', 1.8)}</button></div>`;
    const head = p.head || `<svg class="pico" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[p.icon] || ''}</svg><h2 id="t-${p.id}">${esc(p.title)}</h2><span class="pmeta${p.metaCls ? ' ' + p.metaCls : ''}">${esc(p.meta || '')}</span>${acts}`;
    return `<section class="panel card${p.front ? ' front' : ''}${p.full ? ' r8-full' : ''}${p.cls ? ' ' + p.cls : ''}" id="p-${p.id}" aria-labelledby="t-${p.id}"${style}><header class="ptitle">${head}</header><div class="pbody${p.flush ? ' flush' : ''}"${p.bodyId ? ` id="${p.bodyId}"` : ''}>${p.body}</div></section>`;
  }
  const CHAT_W = 420;
  const chatX = () => Math.max(560, window.innerWidth - CHAT_W - 230);
  const composer = () => '<div class="composer-wrap"><div class="composer"><button class="icon-btn" type="button" aria-label="Attach">' + icon('clip') + '</button>' +
      '<button class="icon-btn" type="button" aria-label="Files">' + icon('folder') + '</button><textarea rows="1" aria-label="Message JARVIS" placeholder="Message JARVIS"></textarea>' +
      '<button class="icon-btn" type="button" aria-label="Talk">' + icon('mic') + '</button><button class="send" type="button" aria-label="Send" disabled>' + icon('up', 1.8) + '</button></div>' +
      '<p class="hint">Enter to send, Shift + Enter for a new line. Anything that sends, pays or can’t be undone waits for your approval.</p></div>';
  const chat = (conv) => panel({ id: 'chat', title: 'Conversation', icon: 'chat', edit: true, x: chatX(), y: 92, w: CHAT_W, h: Math.min(680, window.innerHeight - 196), flush: true,
    body: (conv || '<div class="r9-empty"></div>') + composer() });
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
      `<div class="pair"><div class="ri"><span class="k nw">Events 5m</span><span class="v">3</span></div><div class="ri"><span class="k nw">Last</span><span class="v">${CLOCK.slice(0, 3)}04</span></div></div></div>` +
      `<div class="rgroup"><div class="ri"><span class="k nw">Latency · last 20</span>${spark}</div><div class="ri"><span class="k nw">Turns</span><span class="v">6</span></div><span class="foot">Private by default</span></div></aside>` +
      `<aside class="rail rail-r" aria-label="Brain, approvals and time"><div class="rgroup"><div class="ri"><span class="k">Brain</span><span class="v acc">Auto</span></div><div class="ri"><span class="k">Last reply by</span><span class="v">Gemini</span></div>` +
      `<div class="ri"><span class="k">Approvals</span><span class="v">0 waiting</span></div><div class="ri"><span class="k">Google</span><span class="v up">Linked</span></div></div>` +
      `<div><div class="rhead"><span class="k">Time zone</span><span class="k live">Asia</span></div><div class="instrument">${globe}</div>` +
      `<div class="pair"><div class="ri"><span class="k nw">Zone</span><span class="v">Calcutta</span></div><div class="ri"><span class="k nw">Offset</span><span class="v">UTC+05:30</span></div></div></div>` +
      `<div class="rgroup"><div class="ri"><span class="k">Session uptime</span><span class="v">01:12:40</span></div><div class="ri"><span class="k">Connection</span><span class="v ok">Online</span></div><span class="foot">${DATE}</span></div></aside>`;
  }
  function stage(log, alert) {
    return `<div class="stage"><div class="core-wrap" aria-hidden="true"><div class="core-top"><div class="logline"><span class="k">Log</span><time>${CLOCK}:02</time><span>${esc(log || 'Console online')}</span></div></div>` +
      `<div class="core-fallback"><span class="core xl${alert ? ' alert' : ''}" aria-hidden="true">${coreSVG('xl')}</span></div><div class="core-label"><b>JARVIS</b><i class="line"></i><span>${alert ? 'Attention' : 'Standing by'}</span></div>` +
      `<div class="core-read l"><span class="k">Last reply</span><span class="v">1.4 s</span></div><div class="core-read r"><span class="k">Turns</span><span class="v">6</span></div>` +
      `<div class="core-bottom"><div class="ri"><span class="k">Waiting</span><span class="v">0</span></div><div class="ri"><span class="k">Avg reply</span><span class="v">1.6 s</span></div><div class="ri"><span class="k">Audit</span><span class="v">OK</span></div></div></div></div>`;
  }
  function dock(pressed, phone) {
    // R8.2: at 1440 px the console's dock moves what doesn't fit into More (console-dock.js); about 82 px a tab
    const room = Math.max(6, Math.floor((window.innerWidth - 130) / 82));
    const list = phone ? DOCK.filter((d) => ['chat', 'brief', 'approvals', 'activity', 'history', 'memory'].includes(d[0]))
      : DOCK.length > room ? DOCK.slice(0, room).filter((d, i, a) => !(d[0] === '|' && i === a.length - 1)) : DOCK;
    const more = phone || list.length < DOCK.length ? `<button class="dk more${pressed.some((p) => !list.find((d) => d[0] === p)) ? ' on' : ''}" type="button" aria-label="More panels">${icon('more')}<span>More</span></button>` : '';
    return `<nav class="dock card" aria-label="Panels">` + list.map((d) => d[0] === '|' ? '<span class="sep" aria-hidden="true"></span>'
      : `<button class="dk${d[3] ? ' ' + d[3] : ''}" type="button" aria-pressed="${pressed.includes(d[0])}">${icon(d[0])}${d[0] === 'integrations' ? '<span class="full">Integrations</span><span class="short" aria-hidden="true">Links</span>' : `<span>${d[1]}</span>`}</button>`).join('') + more + '</nav>';
  }
  const camChip = (text) => text ? `<button class="status alert cam-chip" type="button" aria-label="${esc(text)}. Stop the camera"><i aria-hidden="true"></i>${esc(text)} · Stop</button>` : '';
  /** The conversation's thread (console.html #log): [[role 'user'|'jarvis'|'sys', text, meta?], ...]. */
  const thread = (rows) => '<main class="scroll" id="scroll"><div class="thread" id="log" aria-live="polite">' + rows.map(([role, text, meta]) => role === 'sys'
    ? `<div class="sys" role="status">${esc(text)}</div>`
    : `<div class="row ${role}"><div class="bubble">${esc(text)}</div>${meta ? `<div class="meta"><span>${esc(meta)}</span></div>` : ''}</div>`).join('') + '</div></main>';

  /** The laptop deck (1440 x 900 in R8.2): opts.panels [{id,title,icon,meta,metaCls,x,y,w,h,body,front}], opts.chip, opts.gest (the gesture chip), opts.conv (the conversation's thread), opts.log,
   *  opts.alarm (a page-level banner's markup, above every panel), opts.alert (the Cores' own alert state). */
  function laptop(opts) {
    const ids = opts.panels.map((p) => p.id);
    document.body.innerHTML = '<div class="aurora a1" aria-hidden="true"></div><div class="aurora a2" aria-hidden="true"></div><div class="r9-field" aria-hidden="true"></div>' +
      `<div class="deck">${topbar(false, opts.alert)}${ruler()}${rails()}${stage(opts.log, opts.alert)}</div>` + (opts.noChat ? '' : chat(opts.conv)) + opts.panels.map(panel).join('') +
      dock(['chat', ...ids], false) + camChip(opts.chip) + (opts.gest || '') + (opts.alarm || '');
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
      (opts.gest || '') + (opts.alarm || '');
    ready();
  }
  function ready() { requestAnimationFrame(() => requestAnimationFrame(() => { root.dataset.ready = '1'; })); }

  // ---- the Camera panel's frame (console-camera-panel.js): intro line, the tab strip (eight tabs, 4 + 4), one pane -------
  const CAM_TABS = [['look', 'Look'], ['results', 'Results'], ['cameras', 'Cameras'], ['wardrobe', 'Wardrobe'], ['desk', 'Desk'], ['workout', 'Workout'], ['kitchen', 'Kitchen'], ['care', 'Care']]; // R10 D1: 4 + 4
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

  window.R9 = Object.freeze({ P, esc, icon, promise, laptop, phone, coreSVG, camFrame, helpersFrame, chip, btn, sw, mark, scrollTo, CLOCK, thread, chatX, CHAT_W, composer });
}());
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
// docs/plans/r8-2-mockups/tools/gesture.js -- the R8.2 gesture screens' pieces for the three mockup pages, drawn with
// the console's own classes (the Camera panel's .hp-sec, .hp-h, .hp-row, .bopt/.btxt/.bsw, .r8-promise, .seg.two,
// label.hp-field, .tiles, .bnote, .btn.sact, the status pill .status and the "Camera on" chip; the Kitchen camera's
// Cooking steps card .vt-card.r8-card, .r91-step, .r9-say, .r9-steps; the Book player's .bk-* from book-read.css) and
// tools/r82-common.css. It follows the R8.2 plan (docs/plans/r8-2-gesture-control.md v8.2.1 on r8-2-plan): Gestures in
// Camera -> Cameras, off by default and on per device (D6), the eight gestures and the two-step wake (D3, D4), the
// chip's words (section 6.2), counts only on this device (D10), Hold time and Swap left and right (D11), the Book's
// Gestures button (D14). Fixed example data for Mon 7 Dec 2026, 19:40 IST, an evening at home. Mockups only: nothing
// here is product code. Needs tools/deck.js (window.R9) and tools/hands.js (window.R82H).
(function () {
  'use strict';
  const { icon, promise, btn, sw, esc } = window.R9;
  const H = window.R82H;

  const GESTURES = [
    ['wake', 'Wake', 'Open hand, hold still, then a fist', 'Listens for 8 s'],
    ['stop', 'Stop', 'Open hand, half a second', 'JARVIS stops talking; no wake needed'],
    ['yes', 'Yes', 'Thumb up', 'Answers JARVIS’s own question'],
    ['no', 'No', 'Thumb down', 'Answers it no'],
    ['next', 'Next', 'Swipe your hand left', 'Next step or page'],
    ['back', 'Back', 'Swipe your hand right', 'The step or page before'],
    ['up', 'Louder', 'Point up', 'JARVIS’s voice, one step'],
    ['down', 'Softer', 'Point down', 'One step softer'],
  ];
  const NEVER = 'A gesture never approves, pays, sends or deletes anything.';
  const seg = (name, opts, sel) => `<div class="seg two" role="radiogroup" aria-label="${name}">` + opts.map((o, i) =>
    `<input class="opt-in" type="radio" name="r82-${name.replace(/\W+/g, '')}" id="r82-${name.replace(/\W+/g, '')}-${i}"${i === sel ? ' checked' : ''}><label class="seg-opt" for="r82-${name.replace(/\W+/g, '')}-${i}">${o}</label>`).join('') + '</div>';
  const acts = (...b) => `<div class="sacts">${b.join('')}</div>`;
  const tiles = (list) => `<div class="tiles">${list.map(([v, k]) => `<div class="tile"><b>${v}</b><span>${k}</span></div>`).join('')}</div>`;

  // ---- screen 1: Camera -> Cameras -> Gestures ------------------------------------------------------------------------
  /** The Camera panel's own "This device" section (console-camera-panel.js), above the Gestures card. */
  const thisDevice = () => '<section class="hp-sec"><h3 class="hp-h">This device</h3><div class="hp-row"><div class="hp-txt"><b>This device’s camera</b>' +
    '<small>Allowed. It starts only when you tap Start the camera, and stops when you leave.</small></div><div class="hp-acts">' + btn('Switch off') + '</div></div>' +
    '<label class="hp-field"><span class="snote">Camera to use</span><select class="minput"><option>Front camera</option></select></label></section>';
  function gestureList() {
    return '<ul class="r82-gx" aria-label="The eight gestures">' + GESTURES.map(([id, name, how, does]) =>
      `<li><span class="r82-gi">${H.glyph(id)}</span><span class="r82-gt"><b>${name}</b><small>${how}</small><small class="r82-does">${does}</small></span></li>`).join('') + '</ul>';
  }
  function gesturesCard(state) {
    const on = state !== 'off';
    const head = '<section class="hp-sec r8-add r82-sec" id="r82-gest"><h3 class="hp-h">Gestures</h3>' +
      promise('Off by default.', 'JARVIS looks only while Gesture mode is on, and only on this device. Pictures and hand points stay on this device and are never kept. Only counts are kept, in this browser.') +
      `<div class="bopt r82-switch"><div class="btxt"><span class="bl">Gestures on this device</span><small>${on ? 'On. Start gesture mode when you want to use them.' : 'Control JARVIS with your hand, in front of this camera. Uses the hand model JARVIS already has: ₹0.'}</small></div>${sw(on, 'Gestures on this device')}</div>`;
    if (!on) {
      return head + gestureList() + `<p class="bnote r82-never">${icon('check', 1.8)}<span>${NEVER}</span></p></section>`;
    }
    if (state === 'practice' || state === 'practice-none') return head + practice(state === 'practice') + '</section>';
    const start = acts(btn('Start gesture mode', 'primary'), btn('Practice')) +
      '<p class="sfine">The camera starts only from your tap. Gesture mode stops when you leave this page, say “Jarvis, cameras off” or show no hand for 10 minutes.</p>';
    const settings = '<h4 class="r8-sub-h" id="r82-set">Settings on this device</h4>' +
      `<div class="r82-field"><span class="snote">Hold time</span>${seg('Hold time', ['Normal', 'Longer'], 0)}<small class="sfine">Longer gives a slower or shakier hand more time: 1 second instead of 0.6.</small></div>` +
      `<div class="bopt"><div class="btxt"><span class="bl">Swap left and right</span><small>Off: move your hand to the left for Next, as on a phone’s screen.</small></div>${sw(false, 'Swap left and right')}</div>` +
      '<p class="sfine">Louder and softer change JARVIS’s voice only, not your device’s. The same choice is in Voice, On this device, Volume.</p>';
    const counts = '<h4 class="r8-sub-h" id="r82-counts">Today on this device</h4>' + tiles([['14', 'Worked'], ['3', 'Not now'], ['1', 'That was wrong']]) +
      '<p class="sfine">Counts only, by day, kept 30 days in this browser. Never a picture, a hand point or what a gesture did. Nothing is sent.</p>' + acts(btn('Clear'));
    return head + start + '<h4 class="r8-sub-h">The eight gestures</h4>' + gestureList() + settings + counts +
      `<p class="bnote r82-never">${icon('check', 1.8)}<span>${NEVER}</span></p></section>`;
  }
  function practice(seen) {
    const stage = `<div class="r82-prac" role="img" aria-label="${seen ? 'Practice: the hand points JARVIS sees, drawn as lines' : 'Practice: no hand seen'}">` +
      (seen ? H.skeleton('yes') : '') + `<span class="r82-prac-tag">${seen ? 'Thumb up' : 'No hand seen'}</span></div>`;
    const words = seen
      ? `<p class="r82-saw"><span class="r82-gi">${H.glyph('yes')}</span><span><b>Yes · thumb up</b><small>Seen for 0.6 s: this would answer a question. In Practice nothing happens.</small></span></p>`
      : '<p class="r82-saw none"><span><b>No hand seen.</b><small>Come closer, about an arm’s length from the camera.</small></span></p>';
    return '<p class="bnote r82-prac-note"><b>Practice: nothing happens, JARVIS only shows what it sees.</b></p>' + stage + words +
      acts(btn('Stop practice', 'primary')) + '<p class="sfine">The lines are drawn from the hand’s 21 points on this device and never kept.</p>';
  }

  // ---- screen 2: the gesture chip over the console --------------------------------------------------------------------
  // [pill class, pill words, the caption (or ''), ring: 0..1 or -1, a "That was wrong" link]
  const CHIP = {
    ready: ['status', 'Gestures · Ready', 'Show an open hand to wake gestures', -1, false],
    waking: ['status', 'Gestures · Hold still', 'Hold still…', 0.65, false],
    fist: ['status', 'Gestures · Now a fist', 'Now make a fist', 1, false],
    listening: ['status', 'Gestures · Listening', 'Listening for a gesture · 6 s', -1, false],
    stop: ['status', 'Gestures · Stop ✓', 'JARVIS stopped talking.', -1, true],
    next: ['status', 'Gestures · Next ✓', 'Next step.', -1, true],
    notnow: ['status', 'Gestures · Not now', 'Nothing to say yes to now.', -1, false],
    typing: ['status', 'Gestures · Paused', 'Paused while you type', -1, false],
    stopped: ['status alert', 'Gestures stopped', 'Gestures stopped: cameras off.', -1, false],
    pause: ['status', 'Gestures · Pause ✓', 'The narration is paused.', -1, true],
    bookready: ['status', 'Gestures · Listening', 'Open hand: pause. Swipe left: next page. Swipe right: back.', -1, false],
  };
  const RING = (k) => `<svg class="r82-ring" viewBox="0 0 24 24" aria-hidden="true"><circle class="t" cx="12" cy="12" r="10"/>` +
    (k > 0 ? `<circle class="f" cx="12" cy="12" r="10" stroke-dasharray="${(62.83 * k).toFixed(2)} 62.83" transform="rotate(-90 12 12)"/>` : '') + '</svg>';
  /** The gesture chip under "Camera on": the pill (a button: Stop) and its one-line caption (aria-live polite). */
  function gestChip(state, opts) {
    const c = CHIP[state] || CHIP.ready, o = opts || {};
    const glyph = state === 'fist' ? H.glyph('fist') : state === 'stopped' ? '' : H.glyph(state === 'next' ? 'next' : 'stop');
    const lead = c[3] >= 0 ? `<span class="r82-ico">${RING(c[3])}${glyph}</span>` : (glyph ? `<span class="r82-ico">${glyph}</span>` : '<i aria-hidden="true"></i>');
    const stopWord = state === 'stopped' ? '' : ' · Stop';
    const pill = `<button class="${c[0]} r82-chip" type="button" aria-label="${esc(c[1])}.${stopWord ? ' Stop gesture mode' : ''}">${lead}<span>${esc(c[1])}${stopWord}</span></button>`;
    const cap = c[2] ? `<p class="r82-cap" role="status" aria-live="polite"><span>${esc(c[2])}</span>${c[4] ? '<a href="#" class="r82-wrong">That was wrong</a>' : ''}</p>` : '';
    return `<div class="r82-gest${o.alone ? ' alone' : ''}${o.book ? ' book' : ''}">${pill}${cap}</div>`;
  }

  /** Chat while JARVIS answers (a spoken reply), or after a stop. */
  function conversation(state) {
    const rows = [['user', 'What’s on my calendar tomorrow?', '19:39'],
      ['jarvis', 'Tomorrow, Sir: the team stand-up at 9:30, a site visit at 2, and the dentist at 6. Shall I set a reminder an hour before the visit…', state === 'stop' ? 'Stopped by a gesture · 19:40' : 'Speaking · 19:40']];
    if (state === 'notnow') rows.push(['sys', 'Nothing to answer yes to: no question is open.']);
    return window.R9.thread(rows);
  }

  // the Kitchen camera's Cooking steps (R9.1's card, as built in console-coach-kitchen-camera.js:stepsCard)
  const STEP_LIST = [
    ['Heat the oil; add mustard seeds', 'Done 19:31', 'done'],
    ['Add onion, green chillies, ginger and curry leaves; fry 2 minutes', 'Done 19:35', 'done'],
    ['Add the carrot and beans; cook 3 minutes', 'Done 19:40', 'done'],
    ['Add 2 cups of water and salt; bring it to a boil', 'Now', 'now'],
    ['Pour in the rava slowly, stirring', '', ''],
    ['Cover; rest 2 minutes off the heat', '', ''],
  ];
  const card = (id, title, chipHtml, body) => `<section class="vt-card r8-card" id="${id}" aria-labelledby="${id}-h"><div class="rhead"><h3 class="k nw" id="${id}-h">${title}</h3>${chipHtml || ''}</div>${body}</section>`;
  const steps = (list) => `<ol class="r9-steps">${list.map(([t, s, st]) => `<li class="${st === 'done' ? 'done' : st === 'now' ? 'r91-now' : ''}"${st === 'now' ? ' aria-current="step"' : ''}><b>${t}</b>${s ? `<small>${s}</small>` : ''}</li>`).join('')}</ol>`;
  function cookingSteps() {
    return '<div class="r9-kit kitchen-pane r91-kit"><section class="hp-sec r8-add r91-found"><h3 class="hp-h">What they found</h3>' +
      card('r91-steps', 'Cooking steps', '<span class="vt-chip">Voice-guided</span>',
        `<p class="r91-step"><b>Step 4 of 6</b> <span>· say “Jarvis, next” or swipe left</span></p><p class="r9-say">Add 2 cups of water and salt. Bring it to a boil.</p>` +
        `<div class="r91-ctl">${btn(icon('back') + 'Back')}${btn('Next' + icon('next'), 'primary')}</div>` + acts(btn(icon('speak') + 'Repeat the step')) +
        `<h4 class="r8-sub-h">Vegetable upma · 6 steps</h4>${steps(STEP_LIST)}`) + '</section></div>';
  }

  // ---- screen 3: the Book's chapter player (console-book-chapter-view.js's markup) --------------------------------------
  const BI = {
    prevp: '<path d="M5 4v12M15 4l-7 6 7 6"/>', prev: '<path d="m12.5 4-6 6 6 6"/>', next: '<path d="m7.5 4 6 6-6 6"/>', nextp: '<path d="M15 4v12M5 4l7 6-7 6"/>',
  };
  const bsvg = (d) => `<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${d}</svg>`;
  const PLAY = '<svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><path d="M6 4.2v11.6L15.5 10z"/></svg>';
  const PAUSE = '<svg viewBox="0 0 20 20" fill="currentColor" aria-hidden="true"><rect x="5" y="4" width="3.4" height="12" rx="1"/><rect x="11.6" y="4" width="3.4" height="12" rx="1"/></svg>';
  const CLOSE = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="m5 5 10 10M15 5 5 15"/></svg>';
  const MENU = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M3.5 6h13M3.5 10h13M3.5 14h13"/></svg>';
  const SEARCH = '<svg class="ic" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><circle cx="9" cy="9" r="5.5"/><path d="m13.2 13.2 3.8 3.8"/></svg>';
  /** A simple drawn stage (the flowchart the player draws: boxes and arrows, the one being told lit). */
  function flow() {
    const box = (x, y, w, t, cls) => `<g class="${cls || ''}"><rect x="${x}" y="${y}" width="${w}" height="34" rx="6"/><text x="${x + w / 2}" y="${y + 22}">${t}</text></g>`;
    return '<svg class="r82-flow" viewBox="0 0 520 300" role="img" aria-label="The chapter’s flowchart: the gesture’s way from the camera to a command">' +
      '<defs><marker id="r82a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 10 5 0 10z" fill="currentColor"/></marker></defs>' +
      '<g class="ln"><path d="M150 52h60" marker-end="url(#r82a)"/><path d="M330 52h40" marker-end="url(#r82a)"/><path d="M430 70v60" marker-end="url(#r82a)"/><path d="M370 150h-40" marker-end="url(#r82a)"/><path d="M210 150h-60" marker-end="url(#r82a)"/><path d="M90 170v50" marker-end="url(#r82a)"/></g>' +
      box(30, 35, 120, 'Your hand', 'done') + box(210, 35, 120, 'Hand points', 'done') + box(370, 35, 120, 'Shape or swipe', 'done') +
      box(370, 133, 120, 'The wake', 'now') + box(210, 133, 120, 'Closed list') + box(30, 133, 120, 'Command') + box(30, 222, 120, 'Chip and tone') + '</svg>';
  }
  function bookPlayer(state, phone) {
    const gOn = state !== 'button';
    const top = `<header class="bk-top">${phone ? `<button class="bk-btn icon" type="button" aria-label="Contents">${MENU}</button>` : ''}<div class="bk-brand"><span class="bk-word">JARVIS</span>${phone ? '' : '<span class="k bk-sub">Build book</span>'}</div>` +
      (phone ? '<span class="r82-fill"></span>' : `<div class="bk-search">${SEARCH}<input type="search" aria-label="Search the book" placeholder="Search the book"><span class="bk-kbd" aria-hidden="true">/</span></div>`) +
      `<div class="bk-tright">${phone ? '' : '<span class="bk-chip">R8.2 · v8.2.0</span><button class="bk-btn" type="button">Short tour</button>'}<button class="bk-btn icon" type="button" aria-label="Close the book">${CLOSE}</button></div></header>`;
    const said = state === 'paused' ? 'Paused · line 6 of 14' : 'How it works · line 6 of 14';
    const side = `<aside class="bk-side" aria-label="This chapter"><span class="k lp">Chapter · narrated</span><span class="k ph">Gestures chapter · page 2 of 4</span><h2 id="brPTitle">Gesture control</h2>` +
      `<p class="sub lp">4 pages · about 7 minutes · your browser’s voice, ₹0</p><p class="sub ph">${said}</p>` +
      '<ol class="bk-steps lp"><li class="done"><button class="step" type="button"><span class="no">1</span><span class="tt"><b>Gesture control</b><small>2 min</small></span></button></li>' +
      `<li class="now"><button class="step" type="button"><span class="no">2</span><span class="tt"><b>How a gesture is read</b><small>${said}</small></span></button></li>` +
      '<li><button class="step" type="button"><span class="no">3</span><span class="tt"><b>The closed list</b><small>2 min</small></span></button></li>' +
      '<li><button class="step" type="button"><span class="no">4</span><span class="tt"><b>Gestures card</b><small>1 min</small></span></button></li></ol></aside>';
    const cap = '<div class="bk-cap"><p aria-live="polite"><span class="w on">Before any command, JARVIS waits for the wake:</span> <span class="w">an open hand held still, then a fist.</span></p></div>';
    const playBtn = state === 'paused' ? `<button class="play" type="button" aria-label="Play (Space)">${PLAY}</button>` : `<button class="play" type="button" aria-label="Pause (Space)">${PAUSE}</button>`;
    const gBtn = `<button class="bk-btn r82-bkg" type="button" aria-pressed="${gOn}" aria-label="Gestures (control the player with your hand)"><span class="r82-gi">${H.glyph('stop')}</span><span>Gestures</span></button>`;
    const ctl = '<nav class="bk-ctl" aria-label="Chapter controls">' +
      `<div class="grp"><button class="bk-btn icon lp" type="button" aria-label="Previous page (Page Up)">${bsvg(BI.prevp)}</button><button class="bk-btn icon" type="button" aria-label="Previous line (Left arrow)">${bsvg(BI.prev)}</button></div>` +
      `<div class="grp main">${playBtn}</div>` +
      `<div class="grp"><button class="bk-btn icon" type="button" aria-label="Next line (Right arrow)">${bsvg(BI.next)}</button><button class="bk-btn icon lp" type="button" aria-label="Next page (Page Down)">${bsvg(BI.nextp)}</button></div>` +
      '<div class="bk-prog" role="progressbar" aria-label="Chapter progress" aria-valuemin="0" aria-valuemax="100" aria-valuenow="38"><div class="bk-segs" aria-hidden="true"><i class="done"></i><i class="now" style="--p:40%"></i><i></i><i></i></div><div class="bk-time"><span>2:40 / 7:05</span><span>Page 2 of 4</span></div></div>' +
      `<div class="grp">${gBtn}<button class="bk-btn" type="button" aria-pressed="true" aria-label="Captions (C)">CC</button><button class="bk-btn" type="button" aria-pressed="true" aria-label="Sound (M)">Sound</button><button class="bk-btn lp" type="button" aria-label="Speed 1×">1×</button><button class="bk-btn" type="button" aria-label="Stop and go back to reading (Esc)"><span class="lp">Stop · read</span><span class="ph">Stop</span></button></div></nav>`;
    const player = `<section class="bk-player" id="brPlayer" aria-label="Chapter player"><div class="bk-stage" id="brPStage"><div class="r82-stage">${flow()}</div></div>${side}${cap}${ctl}</section>`;
    const chips = gOn ? '<button class="status alert cam-chip" type="button" aria-label="Camera on. Stop the camera"><i aria-hidden="true"></i>Camera on · Stop</button>' +
      gestChip(state === 'paused' ? 'pause' : 'bookready', { book: true }) : '';
    return `<div class="bk-app" id="bookRead" data-state="ready" data-mode="player">${top}<div class="bk-body" hidden></div>${player}</div>${chips}`;
  }

  window.R82 = Object.freeze({ thisDevice, gesturesCard, gestChip, conversation, cookingSteps, bookPlayer, GESTURES });
}());
