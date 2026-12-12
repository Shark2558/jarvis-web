// src/jarvis/api/static/console-coach-care-people.js -- R10 builder D (docs/plans/r10-care.md v10.0.2 sections 4.3, 4.4,
// 4.5, 9 screens 2, 7 and 8; seam S11; the approved mockups: r10-mockups add-person.html, r10-mockups-b skin.html and
// readings-settings.html, with M1's person chips): the Care pane's part for the person, imported by console-coach-care.js
// (D's split so no file passes 800 lines). mount(host, P, K) draws the sub-view K.view names:
//   add        Add a person and their yes: name (his words), relation, age group (never a birth date), a link to someone
//              in Faces (it fills in the name, never the yes); the adult statement ticked BY the person, the child
//              statement by a parent or guardian; refusals in plain words (the server's own when it refuses)
//   edit       the same form, and Remove: the console's confirm dialog, then the passkey (privacy_delete, care:<id>)
//   readings   the chosen person's last 30 days: the thermometer's line (the BP card's chart), the latest NHS band line
//              with its source, every reading and each check, each with Delete, asked first (v10.0.1: a reading's too)
//   settings   how long each kind is kept (7 to 365 days), the thermometer's unit, each person's clinician bed angle
// and skin(host, P, K) draws the skin check (row 265), the strictest, beside the person's yes: below.
// It asks the server only through the pane's kit (K.api: /v1/care, and /v1/faces for the names to link to; skin only
// through its door, K.skinDoor); names are his words, shown with textContent. Skin's photo is drawn only for his taps,
// on this page's own canvas, and dropped when measuring ends; a result is numbers and a ring drawn from them.
//   mount(host, P, K) -> {stop()}   skin(host, P, K) -> {stop()}   host: the pane's root; K: the Care pane's kit
const RELATIONS = Object.freeze([['family', 'family'], ['friend', 'friend'], ['helper', 'helper'], ['other', 'other']]);
const AGE_OPTS = Object.freeze([['adult', 'Adult'], ['child', 'Child'], ['baby_3_6m', 'Baby, 3 to 6 months'], ['baby_under_3m', 'Baby, under 3 months']]);
const KEEP_OPTS = Object.freeze([7, 30, 90, 180, 365]);
const FACE = /^fp_[0-9a-f]{12}$/;
export const NOT_BUILT = 'People, readings and settings are not built yet.';

export function mount(host, P, K) {
  if (!host || !K) return Object.freeze({ stop() {} });
  const st = { alive: true, dlg: null };
  const draw = { add: () => person(host, K, null, st), edit: () => person(host, K, K.person(), st), readings: () => readings(host, K, st), settings: () => settings(host, K) }[K.view];
  if (draw) draw(); else host.replaceChildren(K.mk('p', 'snote', NOT_BUILT));
  return Object.freeze({ stop() { st.alive = false; if (st.dlg) { if (st.dlg.open) st.dlg.close(); st.dlg.remove(); } } });
}

// ---- Add a person, and Edit (with Remove) --------------------------------------------------------------------------------
function person(host, K, was, st) {
  if (K.view === 'edit' && !was) { K.back(); return; }
  const { mk, fine } = K, d = K.data(), f = { name: was ? was.name : '', relation: was ? was.relation : 'family', age: was ? was.age_group : 'adult', face: was && FACE.test(was.face) ? was.face : '', ticked: false, err: '' };
  const h = K.head(was ? 'Edit \u00b7 ' + was.name : 'Add a person');
  const nameIn = mk('input', 'minput');
  nameIn.type = 'text'; nameIn.maxLength = 40; nameIn.autocomplete = 'off'; nameIn.value = f.name; nameIn.id = 'r10-name';
  const rel = K.select(RELATIONS, f.relation), link = K.select([['', 'Not linked']], f.face), linkNote = fine('', 'r10-linknote');
  rel.id = 'r10-rel'; link.id = 'r10-link';
  const ages = mk('fieldset', 'r10-fs'), legend = mk('legend', ''); // the legend's words in the field labels' own look
  legend.append(mk('span', 'snote', 'Age group '), mk('span', 'r10-soft', '(the NHS\u2019s rows need it; never a birth date)'));
  ages.append(legend, K.seg({ name: 'Age group', cls: 'r10-ages', value: f.age, options: AGE_OPTS, onPick: (v) => { f.age = v; f.ticked = false; f.err = ''; yes(); } }));
  const yesBox = mk('div', ''), foot = mk('div', ''), state = mk('p', 'snote');
  state.setAttribute('role', 'status');
  const crossing = () => !!was && (was.age_group === 'adult') !== (f.age === 'adult');
  const needsYes = () => !was || crossing();
  const n = () => (nameIn.value.trim() || (link.value && link.selectedOptions[0] ? link.selectedOptions[0].textContent.replace(/ \(in Faces\)$/, '') : '') || 'this person');
  function statement(child) {
    const raw = (child ? d.statements.child : d.statements.adult) || '';
    const t = raw.split('{name}').join(n()).trim();
    return t && !/[.!?]$/.test(t) ? t + '.' : t;
  }
  function yes() { // the statement, ticked by the right person (Faces' rule)
    linkNote.textContent = link.value ? 'The name comes from Faces. A yes to face recognition is not a yes to care readings: it is asked here.' : 'Linking only fills in the name. It never skips the yes.';
    foot.replaceChildren(...(f.err ? [mk('p', 'bnote r10-rules', 'An adult agrees for themselves; a parent or guardian can\u2019t agree for them. A child\u2019s yes is a parent\u2019s or legal guardian\u2019s.')] : []));
    if (!needsYes()) { yesBox.replaceChildren(); return; }
    const child = f.age !== 'adult', s = K.sec(child ? 'A parent\u2019s or guardian\u2019s yes' : n() + '\u2019s own yes', 'r10-yes', 'r10-yes');
    s.append(fine(child ? 'You tick this as ' + n() + '\u2019s parent or legal guardian.' : 'Read this to ' + n() + '. ' + cap1(n()) + ' ticks it.'), mk('blockquote', 'r10-stmt', statement(child)));
    const t = K.tick('r10-yes-tick', child ? 'I confirm this' : cap1(n()) + ' agrees', child ? 'Parent or legal guardian' : 'Ticked by ' + n(), f.ticked, (on) => { f.ticked = on; if (on && f.err) { f.err = ''; yes(); } });
    t.el.classList.add('r10-tick');
    t.el.append(mk('span', ''));
    s.append(t.el);
    if (f.err) {
      const e = mk('p', 'lerr', f.err);
      e.id = 'r10-yes-err'; e.setAttribute('role', 'alert');
      t.el.classList.add('r10-bad'); t.box.setAttribute('aria-invalid', 'true'); t.box.setAttribute('aria-describedby', e.id);
      s.append(e);
    }
    yesBox.replaceChildren(s);
  }
  nameIn.addEventListener('input', () => { if (needsYes()) yes(); });
  link.addEventListener('change', () => yes());
  const save = K.button('Save', 'primary', async () => {
    const name = nameIn.value.trim();
    if (!name && !link.value) { state.className = 'snote bad'; state.textContent = 'Type their name in plain words, up to 40 letters.'; nameIn.focus(); return; }
    if (needsYes() && !f.ticked) { f.err = 'Tick the statement first: Care keeps nothing for ' + n() + ' without ' + n() + '\u2019s yes.'; yes(); const b = host.querySelector('#r10-yes-tick'); if (b) b.focus(); return; }
    const body = was ? {} : { relation: rel.value, age_group: f.age };
    if (was) {
      if (name && name !== was.name) body.name = name;
      if (rel.value !== was.relation) body.relation = rel.value;
      if (f.age !== was.age_group) body.age_group = f.age;
      if ((link.value || '') !== (was.face || '')) body.face = link.value || null;
    } else {
      if (name) body.name = name;
      if (link.value) body.face = link.value;
    }
    if (needsYes()) Object.assign(body, { given_by: f.age === 'adult' ? 'self' : 'parent_guardian', consent_version: d.statements.version, confirm: true });
    save.disabled = true; state.className = 'snote'; state.textContent = 'Saving\u2026';
    try {
      const r = was ? await K.api('/v1/care/people/' + was.id, { method: 'PUT', body }) : await K.api('/v1/care/people', { method: 'POST', body });
      const id = r && r.person && typeof r.person.id === 'string' ? r.person.id : was ? was.id : '';
      if (id) K.pick(id);
      K.back();
    } catch (e) {
      save.disabled = false;
      const words = K.said(e);
      if (e && ['consent_missing', 'child_needs_guardian', 'no_consent'].includes(e.code)) { f.err = words; f.ticked = false; yes(); state.textContent = ''; return; }
      state.className = 'snote bad'; state.textContent = words;
    }
  });
  const kept = fine('');
  const keptLine = () => { kept.textContent = needsYes() ? 'Nothing is kept for ' + n() + ' until this is ticked and saved.' : ''; };
  nameIn.addEventListener('input', keptLine);
  const form = [K.field('Name', nameIn, '(your words, up to 40 letters)'), K.field('Relation', rel), ages,
    fine('A child is under 18. A baby\u2019s age group is asked again at each reading.', 'r10-agenote'),
    K.field('Link to someone in Faces', link, '(optional)'), linkNote];
  const out = [h.el, K.promise(), ...form, yesBox, foot, K.acts(save, K.button('Cancel', '', () => K.back())), kept, state];
  if (was) out.push(removeSec(host, K, was, st));
  host.replaceChildren(...out);
  yes(); keptLine();
  faces(K, link, f.face, () => yes());
  if (was && K.opts.remove) setTimeout(() => { const b = host.querySelector('#r10-remove button'); if (b) b.click(); }, 0);
  else h.back.focus();
}
const cap1 = (t) => String(t).charAt(0).toUpperCase() + String(t).slice(1);
async function faces(K, link, chosen, done) { // the names he can link to: GET /v1/faces (Faces' own list), never required
  try {
    const v = await K.api('/v1/faces'), list = Array.isArray(v && v.people) ? v.people : [];
    list.filter((p) => p && FACE.test(p.id) && typeof p.name === 'string' && p.state !== 'deleting').slice(0, 30).forEach((p) => {
      const o = K.mk('option', '', p.name.slice(0, 40) + ' (in Faces)'); o.value = p.id; o.selected = p.id === chosen; link.append(o);
    });
    done();
  } catch (_) { /* Faces isn't here: "Not linked" stays the only choice */ }
}
function removeSec(host, K, was, st) {
  const s = K.sec('Remove', 'r10-remove', 'r10-remove'), go = K.button('Remove ' + was.name, '', () => ask());
  go.setAttribute('aria-haspopup', 'dialog');
  s.append(K.fine('Deletes ' + was.name + ' and everything of ' + was.name + '\u2019s in Care: the yes, the readings, the checks and the skin results. You will be asked for your passkey.'), K.acts(go));
  const state = K.mk('p', 'snote');
  state.setAttribute('role', 'status');
  s.append(state);
  function ask() { // the console's confirm dialog (as Faces and Privacy confirm), named buttons
    const { mk } = K, dlg = mk('dialog', 'bdialog r10-dlg'), h = mk('h2', '', 'Remove ' + was.name + '?');
    const p = mk('p', 'strong', was.name + '\u2019s yes, readings, checks and skin results are deleted now. This can\u2019t be undone.');
    h.id = 'r10-dlg-h'; p.id = 'r10-dlg-p';
    dlg.setAttribute('role', 'alertdialog'); dlg.setAttribute('aria-labelledby', h.id); dlg.setAttribute('aria-describedby', p.id);
    const row = mk('div', 'actions'), keepIt = mk('button', 'btn', 'Keep ' + was.name), rm = mk('button', 'btn danger', 'Remove ' + was.name);
    keepIt.type = 'button'; rm.type = 'button';
    row.append(keepIt, rm);
    dlg.append(h, p, mk('p', '', 'You will be asked for your passkey.'), row);
    document.body.append(dlg);
    st.dlg = dlg;
    const shut = () => { if (dlg.open) dlg.close(); dlg.remove(); st.dlg = null; if (document.contains(go)) go.focus(); };
    keepIt.addEventListener('click', shut);
    dlg.addEventListener('cancel', (e) => { e.preventDefault(); shut(); });
    rm.addEventListener('click', async () => {
      rm.disabled = true;
      try { await remove(K, was); shut(); K.pick('me'); K.back(); } catch (e) { shut(); state.className = 'snote bad'; state.textContent = K.said(e); }
    });
    if (typeof dlg.showModal === 'function') dlg.showModal(); else dlg.setAttribute('open', '');
    keepIt.focus();
  }
  return s;
}
async function remove(K, was) { // DELETE, then the passkey only when the server asks for it (Faces' way)
  const path = '/v1/care/people/' + was.id;
  try { return await K.api(path, { method: 'DELETE', body: {} }); } catch (e) {
    if (!(e && e.code === 'passkey_required')) throw e;
    const P = window.JarvisPasskey;
    if (!P || typeof P.prove !== 'function' || (typeof P.supported === 'function' && !P.supported())) throw K.plainErr('This needs your passkey, and this browser can\u2019t use passkeys.');
    let proof;
    try { proof = await P.prove('privacy_delete', 'care:' + was.id); } catch (pe) { throw K.plainErr((typeof P.message === 'function' && P.message(pe)) || 'The passkey check didn\u2019t finish, so nothing was deleted.'); }
    return K.api(path, { method: 'DELETE', body: { proof } });
  }
}

// ---- Readings: the chosen person's last 30 days ----------------------------------------------------------------------------
const MASK_CHIP = Object.freeze({ covers: ['ok', 'Covers'], low: ['amber', 'Low'], high: ['amber', 'High'], not_sure: ['amber', 'Not sure'], checklist: ['', 'Checklist'] });
const INSIDE_CHIP = Object.freeze({ yes: ['ok', 'Inside'], below: ['amber', 'Below'], above: ['amber', 'Above'], none: ['', 'Not set'] });
const ROOM_WORDS = Object.freeze({ living_room: 'living room' });
function readings(host, K, st) {
  const { mk, fine } = K, who = K.who, h = K.head('Readings'), d = K.data();
  host.classList.add('r10-view');
  const chips = K.seg({ name: 'Whose readings', cls: 'r10-people r10-who3', value: who, options: [['me', 'Me'], ...d.people.map((p) => [p.id, p.name])],
    onPick: (v) => { K.pick(v); K.reopen('readings'); } });
  const body = mk('div', ''), state = mk('p', 'snote', 'Loading\u2026');
  state.setAttribute('role', 'status');
  host.replaceChildren(h.el, K.promise(), ...(d.people.length ? [chips] : []), body, state);
  K.api('/v1/care/readings?who=' + who + '&days=30').then((v) => {
    if (!st.alive) return;
    const rows = (Array.isArray(v && v.readings) ? v.readings : []).filter((r) => r && typeof r.id === 'string' && r.tally && typeof r.tally === 'object');
    state.textContent = '';
    paintReadings(body, K, rows, state);
  }).catch((e) => { if (st.alive) state.textContent = K.said(e); });
  h.back.focus();
}
function paintReadings(body, K, rows, state) {
  const { mk, fine } = K, who = K.who, unit = K.data().settings.unit;
  const temps = rows.filter((r) => r.use === 'thermo' && Number.isInteger(r.tally.temp_c10)).sort((a, b) => Date.parse(a.at) - Date.parse(b.at));
  const s1 = K.sec(K.titleName(who) + ' \u00b7 last 30 days', 'r10-thermo-sec', 'r8-add');
  if (!temps.length) s1.append(fine('No thermometer readings in the last 30 days.'));
  else {
    const last = temps[temps.length - 1], ten = temps.slice(-10), u = last.tally.unit === 'F' || unit === 'F' ? unit : 'C';
    const c = K.card('Thermometer', K.chip('', 'Last 10'));
    c.id = 'r10-thermo';
    const vals = ten.map((r) => r.tally.temp_c10), lo = K.shownTemp(Math.min(...vals), u), hi = K.shownTemp(Math.max(...vals), u);
    c.append(K.big(K.shownTemp(last.tally.temp_c10, u) + ' \u00b0' + u, K.today(last.at)), K.sub(ten.length === 1 ? 'Last reading' : 'Last ' + ten.length + ' readings'),
      K.tempChart(ten.map((r) => ({ at: r.at, c10: r.tally.temp_c10 })), { unit: u, whole: true, label: K.possessive(who) + (ten.length === 1 ? ' last temperature: ' : ' last ' + ten.length + ' temperatures: ') + lo + ' to ' + hi + ' \u00b0' + u + ', ' + K.shownTemp(last.tally.temp_c10, u) + ' the latest' }));
    const key = mk('ul', 'r8-bp-key'), li = mk('li', ''), sw = mk('i', 'r8-bp-sw');
    sw.setAttribute('aria-hidden', 'true'); li.append(sw, document.createTextNode('Temperature, each reading you confirmed')); key.append(li);
    c.append(key);
    const banded = temps.slice().reverse().find((r) => K.bandLines(r.tally.temp_c10, K.ageOf(who)).band.length || K.bandLines(r.tally.temp_c10, K.ageOf(who)).urgent.length);
    if (banded) {
      const lines = K.bandLines(banded.tally.temp_c10, K.ageOf(who)), box = mk('div', 'bnote r10-band-line');
      const top = mk('p', ''); top.append(mk('b', '', K.dayTime(banded.at) + ' \u00b7 ' + K.shownTemp(banded.tally.temp_c10, u) + ' \u00b0' + u));
      box.append(top, ...[...lines.urgent, ...lines.band].map((t) => mk('p', '', t)));
      c.append(box);
    }
    c.append(everyReading(K, temps, u, state));
    s1.append(c);
  }
  const others = rows.filter((r) => r.use !== 'thermo').sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
  const s2 = K.sec('Checks', 'r10-checks', 'r8-add');
  if (!others.length) s2.append(fine('No checks in the last 30 days.'));
  others.forEach((r) => s2.append(...checkRow(K, r, state)));
  s2.append(fine('Kept ' + K.data().settings.readings + ' days (Settings). Delete removes one at once, after you say yes.'));
  body.replaceChildren(s1, s2);
}
function everyReading(K, temps, u, state) {
  const { mk } = K, det = mk('details', 'r8-bp-every'), table = mk('table', 'r8-bp-table'), headRow = mk('tr', '');
  det.append(mk('summary', '', 'Every reading (' + temps.length + ')'));
  ['Date', '\u00b0' + u, 'How', ''].forEach((t, i) => { const th = mk('th', '', t); th.scope = 'col'; if (i === 3) th.append(mk('span', 'sr-only', 'Delete')); headRow.append(th); });
  const thead = mk('thead', ''), tbody = mk('tbody', '');
  thead.append(headRow);
  temps.slice().reverse().forEach((r) => { // v10.0.1: a reading's Delete asks first, as a check's does
    const tr = mk('tr', ''), more = mk('tr', 'r10-del-row'), wide = mk('td', '');
    const { ask, keep } = deleteAsk(K, r.id, 'reading', () => forget(K, r.id, [tr, more], state), () => { ask.hidden = true; more.hidden = true; del.hidden = false; del.focus(); });
    const del = K.button('Delete', '', () => { more.hidden = false; ask.hidden = false; del.hidden = true; keep.focus(); });
    del.setAttribute('aria-label', 'Delete the reading of ' + K.dayTime(r.at));
    const cell = mk('td', ''); cell.append(del);
    tr.append(mk('td', '', K.dayTime(r.at)), mk('td', '', K.shownTemp(r.tally.temp_c10, u)), mk('td', '', r.tally.read === 'typed' ? 'Typed' : 'Camera'), cell);
    wide.colSpan = 4; wide.append(ask); more.hidden = true; more.append(wide);
    tbody.append(tr, more);
  });
  table.append(thead, tbody);
  det.append(table);
  return det;
}
function checkLine(K, r) {
  const t = r.tally, at = K.dayTime(r.at);
  if (r.use === 'nebuliser') return ['Nebuliser', MASK_CHIP[t.mask] || ['', 'Kept'], at + ' \u00b7 parts ' + t.parts_seen + ' seen, ' + t.parts_ticked + ' ticked \u00b7 joins ' + t.joins + ' of 3'];
  if (r.use === 'bed-incline') return ['Bed incline', INSIDE_CHIP[t.inside] || ['', 'Kept'], at + ' \u00b7 about ' + Math.round(t.angle_d10 / 10) + '\u00b0 \u00b7 ' + (t.way === 'photo' ? 'side photo' : 'phone on the bed')];
  if (r.use === 'sleep-setup') { const n = Array.isArray(t.reasons) ? t.reasons.length : 0; return ['Sleep-study camera', t.usable ? ['ok', 'Usable'] : ['amber', n + ' to fix'], at + ' \u00b7 ' + (t.retakes || 0) + ' retakes']; }
  if (r.use === 'fall-survey') {
    const s = t.seen || {}, seen = (s.furniture || 0) + (s.floor || 0) + (s.pet || 0), ticks = Array.isArray(t.ticks) ? t.ticks.length : 0;
    return ['Fall hazards \u00b7 ' + (ROOM_WORDS[t.room] || t.room || 'a room'), seen ? ['amber', seen + ' found'] : ['ok', 'None found'], at + ' \u00b7 ' + seen + ' seen, ' + (t.said_not || 0) + ' not a hazard \u00b7 ' + ticks + ' ticks'];
  }
  return [K.CHECKS[r.use] ? K.CHECKS[r.use][0] : 'Check', ['', 'Kept'], at];
}
function deleteAsk(K, id, what, yes, no) { // the question a Delete asks first (a check's, a reading's): Delete, or Keep it
  const { mk } = K, ask = mk('div', 'bnote r10-del'), q = mk('p', ''), keep = K.button('Keep it', '', no);
  ask.hidden = true; ask.setAttribute('role', 'alertdialog');
  q.id = 'r10-q-' + id; ask.setAttribute('aria-labelledby', q.id);
  q.append(mk('b', '', 'Delete this ' + what + '?'), document.createTextNode(' It can\u2019t be undone.'));
  ask.append(q, K.acts(K.button('Delete', 'danger', yes), keep));
  return { ask, keep };
}
function checkRow(K, r, state) {
  const { mk } = K, [name, [cs, cw], line] = checkLine(K, r), row = mk('div', 'hp-row r8-sess r10-rd'), txt = mk('div', 'hp-txt'), b = mk('b', '', name), a = mk('div', 'hp-acts');
  b.append(K.chip(cs, cw));
  txt.append(b, mk('small', '', line));
  const { ask, keep } = deleteAsk(K, r.id, 'check', () => forget(K, r.id, [row, ask], state), () => { ask.hidden = true; row.classList.remove('r10-asking'); a.hidden = false; del.focus(); });
  const del = K.button('Delete', '', () => { ask.hidden = false; row.classList.add('r10-asking'); a.hidden = true; keep.focus(); });
  del.setAttribute('aria-label', 'Delete ' + name + ', ' + line.split(' \u00b7 ')[0]);
  a.append(del);
  row.append(txt, a);
  return [row, ask];
}
async function forget(K, rid, els, state) {
  try {
    await K.api('/v1/care/readings/' + rid, { method: 'DELETE' });
    (Array.isArray(els) ? els : [els]).forEach((e) => e.remove());
    state.className = 'snote ok'; state.textContent = 'Deleted.';
  } catch (e) { state.className = 'snote bad'; state.textContent = K.said(e); }
}

// ---- Settings: how long each kind is kept, the unit, each person's clinician bed angle -----------------------------------
function settings(host, K) {
  const { mk, fine } = K, d = K.data(), s = d.settings, h = K.head('Settings'), v = { unit: s.unit };
  host.classList.add('r10-view');
  const keepRow = (id, label, small, value) => {
    const opts = KEEP_OPTS.includes(value) ? KEEP_OPTS : [...KEEP_OPTS, value].sort((a, b) => a - b);
    const sel = K.select(opts.map((n) => [n, n + ' days']), value), l = mk('label', 'hp-row r10-set'), t = mk('span', 'hp-txt');
    sel.id = id; l.htmlFor = id; t.append(mk('b', '', label), mk('small', '', small)); l.append(t, sel);
    return { row: l, sel };
  };
  const r1 = keepRow('r10-k1', 'Readings and checks', 'Thermometer, fall hazards, sleep-study camera, bed incline, nebuliser', s.readings);
  const r2 = keepRow('r10-k2', 'Skin tracking', 'Opened with your passkey', s.skin);
  const keepSec = K.sec('How long to keep', '', 'r8-add');
  keepSec.append(r1.row, r2.row, fine('From 7 to 365 days for each. Older ones are deleted each morning.'));
  const unitSec = K.sec('Thermometer unit', '', 'r8-add');
  unitSec.append(K.seg({ name: 'Thermometer unit', cls: 'two', value: s.unit, options: [['C', '\u00b0C'], ['F', '\u00b0F']], onPick: (u) => { v.unit = u; } }),
    fine('Used when the thermometer\u2019s screen shows no unit. A reading in \u00b0F is kept as \u00b0C and shown your way.'));
  const angles = K.sec('Clinician\u2019s bed angle', 'r10-angles', 'r8-add'), inputs = new Map();
  [{ id: 'me', name: 'You', clinician: d.me ? d.me.clinician : null }, ...d.people].forEach((p) => angles.append(angleRow(K, p, inputs))); // I1: Me's range too
  const err = mk('p', 'lerr'), state = mk('p', 'snote');
  err.setAttribute('role', 'alert'); state.setAttribute('role', 'status');
  const save = K.button('Save', 'primary', async () => {
    err.textContent = '';
    const changes = [];
    for (const [p, box] of inputs) {
      const from = box.from.value.trim(), to = box.to.value.trim();
      if (!from && !to) { if (p.clinician) changes.push([p, null]); continue; }
      const a = Number(from), b = Number(to);
      if (!/^\d{1,2}$/.test(from) || !/^\d{1,2}$/.test(to) || a >= b || b > 90) { err.textContent = p.name + ': type the clinician\u2019s two whole degrees, from below to, 0 to 90.'; box.from.focus(); return; }
      if (!p.clinician || p.clinician.from !== a || p.clinician.to !== b) changes.push([p, { bed_from: a, bed_to: b }]);
    }
    save.disabled = true; state.textContent = 'Saving\u2026';
    try {
      await K.api('/v1/care/settings', { method: 'PUT', body: { keep_days: { readings: Number(r1.sel.value), skin: Number(r2.sel.value) }, unit: v.unit } });
      for (const [p, clin] of changes) await K.api('/v1/care/people/' + p.id, { method: 'PUT', body: { clinician: clin } });
      state.className = 'snote ok'; state.textContent = 'Saved.';
      await K.reload();
    } catch (e) { state.className = 'snote bad'; state.textContent = K.said(e); }
    save.disabled = false;
  });
  angles.append(fine('Only the angle a clinician gave, typed once for you and each person: the bed incline check says inside, below or above it.'), err, K.acts(save), state);
  host.replaceChildren(h.el, K.promise(), keepSec, unitSec, angles);
  if (K.opts.angle) setTimeout(() => angles.scrollIntoView({ block: 'start' }), 0); else h.back.focus();
}
function angleRow(K, p, inputs) {
  const { mk } = K, row = mk('div', 'hp-row r10-angle'), txt = mk('div', 'hp-txt');
  txt.append(mk('b', '', p.name), mk('small', '', p.clinician ? 'From the clinician\u2019s note' : 'Not set. JARVIS never suggests one.'));
  row.append(txt);
  const range = () => {
    const box = mk('div', 'r10-range'), from = mk('input', 'minput'), to = mk('input', 'minput');
    [[from, 'from', p.clinician ? p.clinician.from : ''], [to, 'to', p.clinician ? p.clinician.to : '']].forEach(([i, w, val]) => {
      i.type = 'text'; i.inputMode = 'numeric'; i.maxLength = 2; i.autocomplete = 'off'; i.value = String(val); i.setAttribute('aria-label', p.name + ': ' + w + ', degrees');
    });
    box.append(from, mk('span', '', 'to'), to, mk('span', '', '\u00b0'));
    inputs.set(p, { from, to });
    return box;
  };
  if (p.clinician) row.append(range());
  else {
    const a = mk('div', 'hp-acts'), set = K.button('Set', '', () => { a.replaceWith(range()); const i = inputs.get(p); if (i) i.from.focus(); });
    set.setAttribute('aria-label', 'Set ' + p.name + '\u2019s clinician angle');
    a.append(set); row.append(a);
  }
  return row;
}

// ==== row 265: skin, the strictest (ADR-77): behind the passkey EVERY time, the door shut after 5 minutes ===============
// skin(host, P, K) -> {stop()}: the door (JarvisPasskey first, then POST /v1/care/skin/open: K.skinDoor), the person's
// agreement asked at every check, the photo with a plain white paper, his three taps (the paper, the stoma's centre, its
// edge), 80 small boxes measured (the measure protocol: one still() a box), the photo dropped when measuring ends, the
// result as numbers and the ring drawn from them (never the photo), the reviewer's answer, Save; the history behind the
// same door. Nothing of the skin is on screen once the door shuts.
const DIRS = Object.freeze(['Top', 'Top right', 'Right', 'Bottom right', 'Bottom', 'Bottom left', 'Left', 'Top left']);
const SKIN_TAPS = Object.freeze(['Tap the white paper.', 'Tap the stoma\u2019s centre.', 'Tap its edge.']);
export function skin(host, P, K) {
  const { mk, fine, L } = K, who = K.who, name = who === 'me' ? 'you' : K.nameOf(who), st = { alive: true, photo: null, taps: [], t0: K.unix(), cur: null, gen: 0 };
  const h = K.head('Skin tracking'), body = mk('div', 'r10-body'), bar = mk('div', 'r10-open');
  const clear = () => { K.drop(st.photo); st.photo = null; st.taps = []; body.querySelectorAll('canvas').forEach((c) => { c.width = 0; c.height = 0; }); };
  const door = K.skinDoor(who, { onChange: (why) => { if (!st.alive) return; if (why === 'tick') paintBar(); else if (why === 'timeout' || why === 'closed') shut(why); } });
  host.replaceChildren(h.el, K.promise(), K.whoLine(who), bar, body);
  const colour = () => K.bold('bnote r10-colour', L.colour[0], L.colour[1]);
  function paintBar() {
    if (!door.isOpen()) { bar.replaceChildren(); bar.hidden = true; return; }
    const s = door.left(), close = K.button('Close now', '', () => door.close('closed'));
    close.setAttribute('aria-label', 'Close skin tracking now');
    bar.hidden = false;
    bar.replaceChildren(K.chip('ok', 'Open \u00b7 ' + Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0') + ' left'), mk('span', 'r10-closes', 'Closes by itself after 5 minutes.'), close);
  }
  function shut(why) { // the door shut: the photo and every number of the skin leave the screen at once
    if (st.cur) st.cur.stop();
    clear(); st.gen += 1; paintBar();
    doorCard(why === 'timeout');
  }
  function doorCard(timedOut) {
    const c = mk('section', 'vt-card r8-card r10-door'), lock = mk('div', 'r10-lock'), hd = mk('h3', 'r10-door-h', timedOut ? 'Closed after 5 minutes' : 'Locked'), state = mk('p', 'snote');
    lock.setAttribute('aria-hidden', 'true'); lock.append(K.icon('lock', 1.6)); hd.id = 'r10-door-h'; c.setAttribute('aria-labelledby', hd.id); state.setAttribute('role', 'status');
    const ctl = mk('div', 'r9-ctl r10-one'), go = K.iconButton('key', timedOut ? 'Open again with your passkey' : 'Open with your passkey', 'primary', async () => {
      go.disabled = true; state.textContent = '';
      try { await door.open(); if (st.alive) { paintBar(); agree(); } } catch (e) { go.disabled = false; state.className = 'snote bad'; state.textContent = K.said(e); }
    });
    ctl.append(go);
    c.append(lock, hd, mk('p', 'r8-lead', L.door), ctl, state, fine(timedOut ? 'It closed after 5 minutes, so nothing of ' + (who === 'me' ? 'your' : name + '\u2019s') + ' skin tracking is on this screen now.' : 'It opens for 5 minutes, on this device only. Each opening is written to the audit: when, and for whom. Never a number.'));
    body.replaceChildren(c, fine('The photo is looked at on this phone, then dropped. It is never kept, never sent and never shown on a result.'));
    go.focus();
  }
  function agree() {
    const c = K.card('Agreement', K.chip('', 'Every check')), err = mk('p', 'lerr'), t = K.tick('r10-ag', (who === 'me' ? 'You agree' : K.cap(name) + ' agrees') + ' to this check today', 'Asked at every check', false, (on) => { if (on) err.textContent = ''; });
    t.el.classList.add('r10-agree'); err.setAttribute('role', 'alert');
    const ctl = mk('div', 'r9-ctl r10-one'), go = K.iconButton('shutter', K.WORDS.take, 'primary', () => { if (!t.box.checked) { err.textContent = 'Tick the agreement first: skin tracking runs only with ' + (who === 'me' ? 'your' : name + '\u2019s') + ' agreement, every time.'; t.box.focus(); return; } shoot(); });
    ctl.append(go, K.button('Earlier results', '', history));
    c.append(mk('p', 'r8-lead', who === 'me' ? 'Only with your agreement.' : L.agree(name)), t.el, err,
      K.steps([['Put a plain white paper beside the area', 'It lets the colours be compared fairly in any light', ''], ['Take the photo, as the stoma nurse shows you', 'On this phone only', ''], ['Tap the paper, then the stoma\u2019s centre, then its edge', 'Then JARVIS measures', '']]), ctl);
    body.replaceChildren(c, colour());
  }
  function shoot() {
    if (st.cur) st.cur.stop();
    st.cur = K.shoot({ hint: 'Put a plain white paper beside the area, then take the photo, as the stoma nurse shows you.', head: h, onPhoto: (p) => { st.photo = p; st.taps = []; taps(); } });
    body.replaceChildren(st.cur.el, colour());
  }
  function taps() {
    const stage = K.stageEl({ cap: 'Photo \u00b7 on this phone only' }), cv = document.createElement('canvas'), marks = mk('div', 'r10-marks'), say = mk('p', 'r9-hint', SKIN_TAPS[0]);
    stage.classList.add('r10-photo');
    cv.className = 'r10-tapc'; cv.width = st.photo.width; cv.height = st.photo.height; cv.getContext('2d').drawImage(st.photo, 0, 0);
    cv.setAttribute('role', 'img'); cv.setAttribute('aria-label', 'The photo, on this phone only, until it is measured');
    stage.prepend(cv); stage.append(marks);
    const list = mk('div', ''), measure = K.button('Measure', 'primary', () => run(st.gen)), again = K.button('Retake', '', () => { clear(); shoot(); });
    measure.disabled = true;
    const paint = () => {
      const W = cv.clientWidth || 1, H = cv.clientHeight || 1, [w, c, e] = st.taps, out = [];
      if (w) { const b = mk('span', 'r10-box' + (w.x > 0.6 ? ' r10-end' : '')); Object.assign(b.style, { left: (Math.max(0, w.x - 0.06) * 100) + '%', top: (Math.max(0, w.y - 0.06) * 100) + '%', width: '12%', height: '12%' }); b.append(mk('em', 'r10-tag', 'White paper')); out.push(b); }
      if (c && e) { const r = Math.hypot((e.x - c.x) * W, (e.y - c.y) * H), ring = mk('span', 'r10-circle'); Object.assign(ring.style, { left: c.x * 100 + '%', top: c.y * 100 + '%', width: (2 * r / W * 100) + '%', height: (2 * r / H * 100) + '%' }); out.push(ring); }
      [c, e].forEach((t, i) => { if (!t) return; const s = mk('span', 'r10-spot' + (i === 1 || !e ? ' now' : '') + (i === 0 ? ' r10-lead' : '')); /* the centre's number on its left, the edge's on its right */ Object.assign(s.style, { left: t.x * 100 + '%', top: t.y * 100 + '%' }); s.append(mk('i', 'r10-badge', String(i + 1))); out.push(s); });
      marks.replaceChildren(...out);
      say.textContent = SKIN_TAPS[st.taps.length] || 'Measure when the taps are right, or Retake.';
      list.replaceChildren(K.checks([[w ? 'ok' : '', w ? '\u2713' : '\u00b7', 'The white paper', w ? 'Tapped' : '', w ? 'Done' : 'Next'], [c ? 'ok' : '', c ? '\u2713' : '\u00b7', 'The stoma\u2019s centre', 'Tap 1', c ? 'Done' : 'Next'], [e ? 'ok' : '', e ? '\u2713' : '\u00b7', 'Its edge', 'Tap 2: the radius', e ? 'Done' : 'Next']]));
      measure.disabled = st.taps.length < 3;
    };
    stage.addEventListener('pointerdown', (ev) => {
      if (st.taps.length >= 3) return;
      const r = cv.getBoundingClientRect();
      st.taps.push({ x: Math.min(1, Math.max(0, (ev.clientX - r.left) / r.width)), y: Math.min(1, Math.max(0, (ev.clientY - r.top) / r.height)) });
      paint();
    });
    body.replaceChildren(stage, say, list, K.acts(measure, again), fine('The photo stays in this phone\u2019s memory only until it is measured. Then it is gone.'));
    paint();
  }
  async function run(gen) { // 80 small boxes on 8 directions at 1.1 to 2.9 radii, each one still(): numbers only
    const [w, c, e] = st.taps, ph = st.photo, W = ph.width, H = ph.height, r = Math.hypot((e.x - c.x) * W, (e.y - c.y) * H), side = 0.15 * r;
    const white = { x: Math.max(0, w.x - 0.06), y: Math.max(0, w.y - 0.06), w: Math.min(0.12, 1 - Math.max(0, w.x - 0.06)), h: Math.min(0.12, 1 - Math.max(0, w.y - 0.06)) };
    const card = K.card('Measuring\u2026', K.chip('', 'About a second'), '', 'status'), m = mk('div', '');
    card.append(m, ring(K, null), fine('Each small area is compared with ' + (who === 'me' ? 'your' : name + '\u2019s') + ' own skin further out, never a fixed colour, so every skin tone is measured the same way.'));
    body.replaceChildren(card, colour());
    let res = null;
    try {
      for (let i = 0; i < 80; i += 1) {
        if (gen !== st.gen || !door.isOpen()) return;
        const dir = Math.floor(i / 10), k = 1.1 + 0.2 * (i % 10), a = (dir * 45 - 90) * Math.PI / 180;
        const px = c.x * W + k * r * Math.cos(a), py = c.y * H + k * r * Math.sin(a), clamp = (v) => Math.min(1, Math.max(0, v));
        const box = { x: clamp((px - side / 2) / W), y: clamp((py - side / 2) / H), w: Math.min(1, side / W), h: Math.min(1, side / H) };
        res = await K.look('skin', ph, { mode: 'mean', box, white_box: white, taps: { centre: { x: c.x, y: c.y }, edge: { x: e.x, y: e.y } }, cell: { d: dir, k: i % 10 } }, { fresh: i === 0, tasks: ['measure'] }); // I1: C's setup
        if (i % 4 === 3) m.replaceChildren(meter(K, i + 1));
      }
    } catch (err) { res = { view: [], tally: null, error: err }; }
    clear(); // measuring ended: the photo is gone
    if (gen !== st.gen || !st.alive) return;
    const t = res && res.tally;
    if (!t || !Array.isArray(t.reach_d10) || t.reach_d10.length !== 8 || !Number.isInteger(t.change_d10)) {
      const c2 = K.card('Can\u2019t measure this one', K.chip('amber', 'Can\u2019t read'), 'r8-warn', 'status');
      c2.append(fine(K.texts(res && res.view, ['tip', 'line'])[0] || (res && res.error ? K.said(res.error) : K.WORDS.failed)), fine('Nothing was kept from this photo.'), K.acts(K.button('Retake', 'primary', shoot)));
      body.replaceChildren(c2, colour()); return;
    }
    result(t);
  }
  function result(t) {
    K.say(L.right + ' Colour change ' + (t.change_d10 / 10).toFixed(1) + '.'); // D13: Voice on only, never a picture
    const reach = t.reach_d10.map((x) => x / 10), far = Math.max(...reach), where = DIRS[reach.indexOf(far)], c = K.card(L.right, K.chip('', 'Not kept yet')), gone = mk('p', 'r10-gone');
    c.id = 'r10-res';
    gone.append(K.icon('check', 1.8), mk('span', '', L.gone));
    const grid = mk('div', 'r10-reach');
    grid.setAttribute('role', 'list');
    DIRS.forEach((d, i) => { const cell = mk('div', 'r10-rc'); cell.setAttribute('role', 'listitem'); cell.append(mk('span', '', d), mk('b', '', reach[i].toFixed(1) + '\u00d7')); grid.append(cell); });
    c.append(K.tiles([[(t.change_d10 / 10).toFixed(1), 'Colour change'], [far.toFixed(1) + '\u00d7', 'Furthest reach'], [where, 'Where']]), K.sub('How far the change reaches, \u00d7 the stoma\u2019s radius'),
      ring(K, reach), grid, gone, fine('The ring is drawn from these numbers, never from the photo. The colour change is \u0394E against ' + (who === 'me' ? 'your' : name + '\u2019s') + ' own skin further out.'));
    const ans = { reviewer: '', matches: null }, review = K.sec('Who is looking?', 'r10-review', 'r8-add'), q = mk('h3', 'hp-h r10-q', 'Does this match what you see?'), err = mk('p', 'lerr'), state = mk('p', 'snote');
    err.setAttribute('role', 'alert'); state.setAttribute('role', 'status');
    const save = K.button('Save', 'primary', async () => {
      if (!ans.reviewer || ans.matches === null) { err.textContent = 'Say who is looking and whether it matches what they see, then Save.'; return; }
      save.disabled = true;
      const tally = { started_at: st.t0, ended_at: Math.max(st.t0, K.unix()), reach_d10: t.reach_d10.slice(0, 8), change_d10: t.change_d10, white: t.white !== false, reviewer: ans.reviewer, matches: ans.matches };
      try { await door.api('/v1/care/skin', { method: 'POST', body: { who, tally } }); if (st.alive) history('Saved: the eight reaches, the colour change and this answer.'); } catch (e2) { save.disabled = false; state.className = 'snote bad'; state.textContent = K.said(e2); }
    });
    review.append(K.seg({ name: 'Who is looking', cls: 'r10-three', value: '', options: who === 'me' ? [['owner', 'You'], ['nurse', 'Stoma nurse']] : [['person', K.cap(name)], ['nurse', 'Stoma nurse'], ['owner', 'You']], onPick: (v) => { ans.reviewer = v; err.textContent = ''; } }),
      q, K.seg({ name: 'Does it match', cls: 'two r10-match', value: '', options: [['yes', 'Matches what I see'], ['no', 'Doesn\u2019t match']], onPick: (v) => { ans.matches = v === 'yes'; err.textContent = ''; } }),
      err, K.acts(save, K.button('Retake', '', shoot)), fine('Saved: the eight reaches, the colour change and this answer. Never a picture or a point.'), state);
    body.replaceChildren(c, colour(), review);
  }
  async function history(note) { // behind the same door: the last 30 days, numbers and small rings only
    const gen = st.gen, s = K.sec(K.titleName(who) + ' \u00b7 last 30 days', 'r10-hist', 'r8-add'), state = mk('p', 'snote', note || 'Loading\u2026');
    state.setAttribute('role', 'status');
    body.replaceChildren(s, state, colour());
    let rows = [];
    try { const v = await door.api('/v1/care/skin?who=' + who); rows = (Array.isArray(v && v.skin) ? v.skin : []).filter((r) => r && r.tally && Array.isArray(r.tally.reach_d10) && r.tally.reach_d10.length === 8); } catch (e) { if (gen === st.gen) state.textContent = K.said(e); return; }
    if (gen !== st.gen || !st.alive) return;
    rows.sort((a, b) => Date.parse(b.at) - Date.parse(a.at));
    const who2 = { person: K.cap(name), nurse: 'Stoma nurse', owner: 'You' };
    const on = (r) => (r.tally.change_d10 / 10).toFixed(1) + (K.short(r.at) === 'today' ? ' today' : ' on ' + K.short(r.at)); // I1 smoke: never "on today"
    s.append(fine(rows.length ? rows.length + (rows.length === 1 ? ' result' : ' results') + '. Colour change ' + (rows.length === 1 ? on(rows[0]) : on(rows[rows.length - 1]) + ', ' + on(rows[0])) + '. Each with its reviewer\u2019s answer.' : 'No results in the last 30 days.'));
    rows.forEach((r) => {
      const t = r.tally, row = mk('div', 'hp-row r8-sess r10-hist'), mini = mk('span', 'r10-mini'), txt = mk('div', 'hp-txt');
      mini.append(ring(K, t.reach_d10.map((x) => x / 10), true));
      txt.append(mk('b', '', K.dayTime(r.at)), mk('small', '', 'Change ' + (t.change_d10 / 10).toFixed(1) + ' \u00b7 furthest ' + (Math.max(...t.reach_d10) / 10).toFixed(1) + '\u00d7 \u00b7 ' + (who2[t.reviewer] || 'Reviewer') + ': ' + (t.matches ? 'matches' : 'doesn\u2019t match')));
      const del = /^sk_[0-9a-f]{12}$/.test(String(r.id)) ? K.button('Delete', '', async () => { // I1: one result, through the same door
        del.disabled = true; try { await door.api('/v1/care/skin/' + r.id + '?who=' + who, { method: 'DELETE' }); if (gen === st.gen) history('Deleted one result.'); } catch (e) { state.textContent = K.said(e); del.disabled = false; } }) : null;
      if (del) del.setAttribute('aria-label', 'Delete the result of ' + K.dayTime(r.at));
      row.append(mini, txt, ...(del ? [del] : [])); s.append(row);
    });
    s.append(fine('Kept ' + K.data().settings.skin + ' days (Settings). Delete one result here; deleting all of it is in Privacy, with your passkey.'), K.acts(K.button('Another check', 'primary', agree)));
    state.textContent = note || '';
  }
  doorCard(false);
  return Object.freeze({ stop() { st.alive = false; if (st.cur) st.cur.stop(); door.close('back'); clear(); } });
}
function meter(K, n) { // 0..80 small areas measured
  const box = K.mk('div', 'r8-bar'), head = K.mk('div', 'rhead'), bar = K.mk('div', 'mbar'), fill = K.mk('i', '');
  head.append(K.mk('span', 'k nw', 'Small areas measured'), K.mk('span', 'k', n + ' of 80'));
  bar.setAttribute('role', 'meter'); bar.setAttribute('aria-valuemin', '0'); bar.setAttribute('aria-valuemax', '80'); bar.setAttribute('aria-valuenow', String(n)); bar.setAttribute('aria-label', 'Small areas measured');
  fill.style.width = Math.round(n / 80 * 100) + '%';
  bar.append(fill); box.append(head, bar);
  return box;
}
/** The ring drawn from the eight reaches (x the stoma's radius: 1 at the disc, 3 at the edge); never from the photo. */
function ring(K, reach, small) {
  const cx = small ? 30 : 180, cy = small ? 30 : 150, u = small ? 12 : 40, at = (i, r) => { const a = (i * 45 - 90) * Math.PI / 180; return [cx + r * u * Math.cos(a), cy + r * u * Math.sin(a)]; };
  const svg = K.sv('svg', { class: 'r10-ring' + (small ? ' sm' : ''), viewBox: small ? '0 0 60 60' : '0 0 360 300', role: 'img',
    'aria-label': reach ? 'The colour change\u2019s reach in eight directions, as times the stoma\u2019s radius: ' + DIRS.map((d, i) => d.toLowerCase() + ' ' + reach[i].toFixed(1)).join(', ') : 'The ring, waiting for the numbers' });
  if (small) svg.append(K.sv('circle', { class: 'k-grid', cx, cy, r: 2 * u }));
  else {
    [2, 3].forEach((r) => svg.append(K.sv('circle', { class: 'k-grid', cx, cy, r: r * u })));
    DIRS.forEach((d, i) => { const [x, y] = at(i, 3), [tx, ty] = at(i, 3.3); svg.append(K.sv('line', { class: 'k-grid', x1: cx, y1: cy, x2: x.toFixed(1), y2: y.toFixed(1) }), K.sv('text', { x: tx.toFixed(1), y: (ty + 4).toFixed(1), 'text-anchor': Math.abs(tx - cx) < 2 ? 'middle' : tx > cx ? 'start' : 'end' }, d)); });
    svg.append(K.sv('text', { class: 'k-r', x: cx + 4, y: cy - 2 * u + 12 }, '2\u00d7'), K.sv('text', { class: 'k-r', x: cx + 4, y: cy - 3 * u + 12 }, '3\u00d7'));
  }
  if (reach) svg.append(K.sv('polygon', { class: 'k-area', points: reach.map((r, i) => at(i, r).map((v) => v.toFixed(1)).join(',')).join(' ') }));
  svg.append(K.sv('circle', { class: 'k-stoma', cx, cy, r: u }));
  if (reach && !small) reach.forEach((r, i) => { const [x, y] = at(i, r); svg.append(K.sv('circle', { class: 'k-dot', cx: x.toFixed(1), cy: y.toFixed(1), r: 3.5 })); });
  if (!small) svg.append(K.sv('text', { class: 'k-in', x: cx, y: cy + 4, 'text-anchor': 'middle' }, 'Stoma'));
  return svg;
}
