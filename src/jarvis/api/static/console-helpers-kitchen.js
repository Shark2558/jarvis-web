// src/jarvis/api/static/console-helpers-kitchen.js -- R11 Part D's tab in the Helpers panel
// (docs/plans/r11-free-helpers.md D15, D19): your pantry, your tastes (diet, spice, oil, cuisines), saved recipes
// with rough nutrition, grocery spend a month from your e-mailed receipts, and cooking / washing-up times that go
// to your calendar only through an approval card. An ES module loaded by console-helpers.js (never linked); it
// uses only window.JarvisHelpers' builders and existing components (.btn.sact, .sacts, .minput, .bsw, .snote);
// server strings reach the page through textContent only. Talks to /v1/helpers/kitchen (api/helpers_kitchen.py).
// New recipe ideas come from the chat ("what can I cook?"): this tab never calls the AI.
// R9 builder E (docs/plans/r9-kitchen.md v9.0.2 4.8, D7-D9; the approved mockups meals-plate.html and pantry-photo.html):
// new sections from /v1/kitchen and /v1/coach/results: "Meals today" (each meal's rough values, "about", with R11's
// honest USDA label; Log a meal opens Camera, Kitchen and never takes a photo; Type a meal keeps a meal he types),
// "Plate balance" (his newest plate check beside ICMR-NIN's "My Plate for the Day", the source named, sliders to fix
// the split: console-coach-kitchen-meal.js's plateCard), the pantry's "Running low" and "Use soon" markers with each
// item's level and best-before date (PUT /v1/kitchen/stock). A route that is off or not built leaves its section out.
const H = window.JarvisHelpers;
if (H) {
  const P = '/v1/helpers/kitchen';
  const DIETS = [['veg', 'Vegetarian (no meat, fish or egg)'], ['egg', 'Vegetarian with eggs'], ['nonveg', 'Non-vegetarian']];
  const SPICE = ['Not spicy', 'Mild', 'Medium', 'Hot'];
  const OIL = ['Very little oil', 'Normal oil', 'Rich'];
  const SHORT = { veg: 'vegetarian', egg: 'with eggs', nonveg: 'non-veg' };
  const UI = { host: null, body: null, note: null, view: null, busy: false, kv: null, kc: null, listNo: null }; // R9.1 E: kc, listNo
  const KV = '/v1/kitchen';
  const PLATE = () => import('./console-coach-kitchen-meal.js'); // the plate card (the Camera pane's own)
  const USDA = 'US reference values (USDA FoodData Central); Indian recipes differ.';
  const SLOT_WORDS = { breakfast: 'Breakfast', lunch: 'Lunch', snack: 'Snack', dinner: 'Dinner' };
  const LEVELS = [['', 'Not set'], ['full', 'Full'], ['half', 'Half'], ['low', 'Low'], ['out', 'Out']];
  const EVERY_DAY = /^(|daily|every ?day|all|all days)$/;

  function btn(label, onClick, cls) {
    const b = H.mk('button', 'btn sact' + (cls ? ' ' + cls : ''), label);
    b.type = 'button';
    b.addEventListener('click', () => { if (!UI.busy) onClick(b); });
    return b;
  }
  function named(b, label) { b.setAttribute('aria-label', H.txt(label, 120)); return b; }
  function acts(...els) { const a = H.mk('div', 'sacts'); els.forEach((e) => a.append(e)); return a; }
  function field(label, input) {
    const l = H.mk('label', 'hp-field');
    l.append(H.mk('span', 'snote', label), input);
    return l;
  }
  function input(type, value, max) {
    const i = H.mk('input', 'minput');
    i.type = type;
    if (max) i.maxLength = max;
    i.value = value == null ? '' : String(value);
    i.autocomplete = 'off';
    return i;
  }
  function select(options, value) {
    const s = H.mk('select', 'minput');
    options.forEach(([v, text]) => { const o = H.mk('option', '', text); o.value = String(v); s.append(o); });
    s.value = String(value);
    return s;
  }
  function say(kind, text) { H.note(UI.note, kind, text); }
  function failed(e) {
    say('bad', e && e.name === 'TypeError' ? 'Can\u2019t reach JARVIS. Check your connection.' : (e && e.message) || 'That didn\u2019t work.');
  }
  async function send(path, method, body, done) {
    UI.busy = true;
    try {
      const v = await H.api(P + path, { method, body });
      if (v && v.sealed !== undefined) draw(v);
      say('ok', done || 'Saved.');
      return v;
    } catch (e) { failed(e); return null; } finally { UI.busy = false; }
  }

  // ---- the sections ------------------------------------------------------------------------------------------
  function pantry(v) {
    const s = H.section('Pantry');
    const items = Array.isArray(v.pantry) ? v.pantry : [];
    if (!items.length) s.append(H.empty('Nothing yet. Add what you have, or tell JARVIS "add rice and dal to my pantry".'));
    const marks = stockMarks(items);
    if (marks) s.append(marks.sum, H.mk('p', 'sfine', 'Running low: a quarter or less, or marked low or out. Use soon: its best-before date is 2 days away or less. If in doubt, throw it out.'));
    items.forEach((name) => {
      const r = H.row(name, marks ? marks.sub(name) : '', [named(btn('Remove', () => send('/pantry', 'POST', { remove: [name] }, 'Taken out.')), 'Remove ' + name)]);
      if (marks) { r.classList.add('r8-sess'); marks.chips(name).forEach((c) => r.querySelector('.hp-txt b').append(c)); }
      s.append(r);
    });
    const add = input('text', '', 200);
    add.placeholder = 'rice, toor dal, onions';
    s.append(field('Add to your pantry', add), acts(btn('Add', () => {
      const names = add.value.split(',').map((x) => x.trim()).filter(Boolean);
      if (names.length) send('/pantry', 'POST', { add: names }, 'Added.');
    }), btn('Take a pantry photo', openKitchen)));
    if (marks && items.length) s.append(stockForm(items));
    return s;
  }
  function tastes(v) {
    const p = v.prefs || {};
    const s = H.section('Your tastes');
    const diet = select(DIETS, p.diet || 'veg');
    const spice = select(SPICE.map((t, i) => [i, t]), p.spice == null ? 1 : p.spice);
    const oil = select(OIL.map((t, i) => [i, t]), p.oil == null ? 1 : p.oil);
    const cuisines = input('text', (p.cuisines || []).join(', '), 200);
    cuisines.placeholder = 'North Indian, Gujarati, Bengali';
    const note = input('text', p.note || '', 200);
    note.placeholder = 'no mushrooms, less salt';
    s.append(field('Diet', diet), field('Spice', spice), field('Oil', oil), field('Cuisines you like', cuisines),
      field('A note for recipe ideas', note));
    s.append(acts(btn('Save tastes', () => send('/prefs', 'PUT', {
      diet: diet.value, spice: Number(spice.value), oil: Number(oil.value),
      cuisines: cuisines.value.split(',').map((x) => x.trim()).filter(Boolean).slice(0, 6), note: note.value,
    }))));
    s.append(H.mk('p', 'snote', 'JARVIS checks every recipe idea against your diet itself: one that breaks it is never shown.'));
    s.append(H.mk('p', 'snote', 'Camera, Kitchen\u2019s meal photo lists dishes from these cuisines first, until it has learned your own.'));
    return s;
  }
  function recipes(v) {
    const s = H.section('Saved recipes');
    const list = Array.isArray(v.recipes) ? v.recipes : [];
    if (!list.length) s.append(H.empty('No saved recipes yet. Ask JARVIS "what can I cook?" and say "save it".'));
    list.forEach((r) => {
      const words = [r.minutes + ' min', SHORT[r.diet] || '', r.nutrition || ''].filter(Boolean).join(' \u00b7 ');
      const rm = btn('Remove', () => send('/recipes/' + encodeURIComponent(r.id), 'DELETE', undefined, 'Removed.'));
      s.append(H.row(r.title, words, [named(rm, 'Remove ' + r.title)]));
      if (Array.isArray(r.nutrition_full) && r.nutrition_full.length) s.append(fullPanel(r));
    });
    const n = v.nutrition || {};
    if (n.installed) s.append(H.mk('p', 'snote', H.txt(n.label, 200)), H.mk('p', 'snote', H.txt(n.credit, 200)));
    else s.append(H.mk('p', 'snote', 'Nutrition data isn\u2019t installed yet (USDA FoodData Central).'));
    s.append(H.mk('p', 'snote', 'New ideas use the AI from the chat, metered like a reply; with the AI off you get your saved recipes.'));
    return s;
  }
  function fullPanel(r) { // I1: every nutrient of the dish, folded away until he opens it
    const d = H.mk('details', 'hp-full');
    d.append(H.mk('summary', 'snote', 'Full nutrition of ' + H.txt(r.title, 60) + ' (' + r.nutrition_full.length + ' values)'));
    r.nutrition_full.slice(0, 200).forEach((x) => {
      if (Array.isArray(x) && x.length === 2) d.append(H.row(H.txt(String(x[0]), 80), H.txt(String(x[1]), 40)));
    });
    return d;
  }
  function spend(v) {
    const sp = v.spend || {};
    const s = H.section('Grocery spend');
    s.append(H.row('Read my grocery receipts', sp.can_scan ? 'Each morning, from BigBasket, Blinkit, Zepto, Instamart and similar shops.'
      : 'Needs Google linked in Integrations.', [H.toggle('Read my grocery receipts', !!sp.on, (on) => send('/spend', 'PUT', { on }))]));
    (sp.months || []).forEach((m) => {
      const odd = m.flagged ? ' \u00b7 ' + m.flagged + ' too large to count' : '';
      s.append(H.row(m.label, m.total + ' from ' + m.orders + (m.orders === 1 ? ' order' : ' orders') + odd, []));
    });
    if (sp.on && !(sp.months || []).length) s.append(H.empty('No grocery receipts found yet.'));
    if (sp.on && sp.can_scan) s.append(acts(btn('Check now', () => send('/spend/scan', 'POST', undefined, 'Checked.'))));
    s.append(H.mk('p', 'snote', 'Only the shop, the day and the amount are kept, sealed. Never the mail, the items or a card number.'));
    return s;
  }
  function blocks(v) {
    const b = v.blocks || {};
    const s = H.section('Cooking and washing-up');
    const ca = input('time', b.cooking_at || '19:00');
    const cm = input('number', b.cooking_minutes || 45);
    const wa = input('time', b.washing_at || '20:30');
    const wm = input('number', b.washing_minutes || 15);
    const days = input('text', (b.days || []).join(', '), 40);
    days.placeholder = 'every day, or mon, wed, fri';
    s.append(field('Cooking starts', ca), field('Cooking minutes', cm), field('Washing-up starts', wa),
      field('Washing-up minutes', wm), field('Days (empty: every day)', days));
    const dayList = () => {
      const raw = days.value.trim().toLowerCase().replace(/\s+/g, ' ');
      if (EVERY_DAY.test(raw)) return [];
      return raw.split(/[\s,]+/).map((x) => x.trim().slice(0, 3)).filter(Boolean);
    };
    const plan = () => ({
      cooking_at: ca.value, cooking_minutes: Number(cm.value), washing_at: wa.value, washing_minutes: Number(wm.value),
      days: dayList(),
    });
    const ask = btn('Ask to add to my calendar', async () => {
      if (!(await send('/blocks', 'PUT', plan(), 'Saved.'))) return;
      const got = await send('/blocks/propose', 'POST', undefined, 'The card is waiting in Approvals.');
      if (got && got.message) say('ok', 'Waiting in Approvals: ' + got.message);
    });
    if (!v.calendar) ask.disabled = true;
    s.append(acts(btn('Save times', () => send('/blocks', 'PUT', plan())), ask));
    s.append(H.mk('p', 'snote', v.calendar ? 'Nothing is added until you approve the card.' : 'Link Google in Integrations to add calendar blocks.'));
    return s;
  }

  // ---- R9 E: meals today, the plate, the pantry's markers (from /v1/kitchen; a section is left out when it is off) -----
  function openKitchen() { // Camera, Kitchen: it opens the pane, never the camera
    if (window.JarvisDeck) window.JarvisDeck.open('camera', { focus: true });
    const p = window.JarvisMobile && window.JarvisMobile.parts && window.JarvisMobile.parts.panel;
    if (p && typeof p.choose === 'function') p.choose('kitchen');
    document.dispatchEvent(new CustomEvent('jarvis:kitchen-photos')); // R9.1 E: the pane's Photo coaches (a meal, a plate, the pantry)
  }
  async function kitchenVision() {
    const get = (path) => H.api(path).catch(() => null);
    const meals = await get(KV + '/meals?days=1'); // off or not wired: nothing more is asked, the R9 sections are left out
    if (!meals) return { meals: null, reference: null, stock: null, plate: null };
    const [stock, results] = await Promise.all([get(KV + '/stock'), get('/v1/coach/results?days=1')]);
    const plates = (results && Array.isArray(results.results) ? results.results : []).filter((r) => r && r.use === 'plate' && r.tally);
    return {
      meals: meals && Array.isArray(meals.meals) ? meals.meals : null,
      reference: meals && meals.reference && typeof meals.reference === 'object' ? meals.reference : null,
      stock: stock && Array.isArray(stock.stock) ? stock : null,
      plate: plates[0] || null,
    };
  }
  const round = (x) => Math.round(Number(x) || 0);
  const hm = (iso) => { const d = new Date(iso); return isNaN(d) ? '' : String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'); };
  function sumOf(meals) {
    const t = { kcal: 0, protein: 0, carbohydrate: 0, fat: 0 };
    meals.forEach((m) => (m.dishes || []).forEach((d) => { if (d && d.values) Object.keys(t).forEach((k) => { t[k] += Number(d.values[k]) || 0; }); }));
    return t;
  }
  function about(v) { return 'About ' + round(v.kcal) + '\u00a0kcal \u00b7 protein ' + round(v.protein) + '\u00a0g \u00b7 carbs ' + round(v.carbohydrate) + '\u00a0g \u00b7 fat ' + round(v.fat) + '\u00a0g'; }
  function usda(more) { const p = H.mk('p', 'r9-src'); p.append(H.mk('b', '', USDA)); if (more) p.append(document.createTextNode(' ' + more)); return p; }
  function mealRow(m) {
    const names = (m.dishes || []).map((d) => H.txt(d.name, 60)).filter(Boolean).join(', ');
    const portion = (m.dishes || [])[0] ? Number(m.dishes[0].portion) : 1;
    const words = { 0.5: 'half portion', 1: 'usual portion', 1.5: 'large portion', 2: 'double portion' }[portion] || portion + ' servings';
    const t = sumOf([m]), known = (m.dishes || []).some((d) => d && d.values);
    const r = H.row(names, [hm(m.at), SLOT_WORDS[m.slot] || '', words].filter(Boolean).join(' \u00b7 '), [named(btn('Remove', () => forgetMeal(m)), 'Remove ' + names)]);
    r.classList.add('r9-meal');
    r.querySelector('.hp-txt').append(H.mk('small', '', known ? about(t) : 'No numbers known for it yet.'));
    return r;
  }
  function mealsToday() {
    const k = UI.kv;
    if (!k || !k.meals) return [];
    const s = H.section('Meals today'), meals = k.meals;
    s.id = 'r9-meals';
    const log = btn('Log a meal', openKitchen, 'primary'), type = btn('Type a meal', () => s.append(typeMeal()));
    if (!meals.length) {
      s.append(H.empty('Nothing logged today. Take a photo of your plate, or type what you ate.'), acts(log, type),
        H.mk('p', 'sfine', 'A meal photo opens Camera, Kitchen. The picture stays on your phone; only the dish, the portion and the numbers come here.'));
      return [s];
    }
    meals.forEach((m) => s.append(mealRow(m)));
    const t = sumOf(meals), c = H.mk('section', 'vt-card r8-card'), head = H.mk('div', 'rhead'), big = H.mk('div', 'r8-big'), tiles = H.mk('div', 'tiles');
    head.append(H.mk('h3', 'k nw', 'Today so far'), H.mk('span', 'vt-chip', meals.length + (meals.length === 1 ? ' meal' : ' meals')));
    big.append(H.mk('span', '', 'About'), H.mk('b', '', round(t.kcal).toLocaleString('en-IN')), H.mk('span', '', 'kcal'));
    [[round(t.protein) + ' g', 'Protein'], [round(t.carbohydrate) + ' g', 'Carbs'], [round(t.fat) + ' g', 'Fat']].forEach(([v, w]) => { const x = H.mk('div', 'tile'); x.append(H.mk('b', '', v), H.mk('span', '', w)); tiles.append(x); });
    c.append(head, big, tiles, usda('No targets: this shows what you ate, not what you should.'));
    s.append(c, acts(log, type));
    return [s];
  }
  async function forgetMeal(m) {
    if (UI.busy || !/^ml_[0-9a-f]{12}$/.test(String(m.id))) return;
    UI.busy = true;
    try { await H.api(KV + '/meals/' + m.id, { method: 'DELETE' }); say('ok', 'Removed.'); } catch (e) { failed(e); } finally { UI.busy = false; }
    load();
  }
  function typeMeal() { // a meal he types: kept only when he taps Keep
    const box = H.mk('div', 'vt-card r8-card'), name = input('text', '', 80), slot = select(Object.entries(SLOT_WORDS), slotNow());
    const portion = select([[0.5, 'Half'], [1, 'Usual'], [1.5, 'Large'], [2, 'Double']], 1);
    name.placeholder = 'rice, dal and thoran';
    const keep = btn('Keep this meal', async () => {
      const dish = name.value.trim().slice(0, 80);
      if (!dish) { say('bad', 'Type the dish first.'); return; }
      UI.busy = true;
      try {
        await H.api(KV + '/meals', { method: 'POST', body: { at: new Date().toISOString(), slot: slot.value, dishes: [{ name: dish, portion: Number(portion.value), source: 'own' }] } });
        say('ok', 'Kept.');
      } catch (e) { failed(e); } finally { UI.busy = false; }
      load();
    }, 'primary');
    box.append(field('The dish, in your words', name), field('Which meal', slot), field('Portion', portion), acts(keep, btn('Cancel', () => box.remove())));
    setTimeout(() => name.focus(), 0);
    return box;
  }
  function slotNow() { const h = new Date().getHours(); return h < 11 ? 'breakfast' : h < 16 ? 'lunch' : h < 19 ? 'snack' : 'dinner'; }
  function plateBalance() {
    const k = UI.kv;
    if (!k || !k.meals) return [];
    const host = H.mk('div', 'r9-platebox');
    if (!k.plate) {
      const s = H.section('Plate balance');
      s.append(H.empty('No plate checked today. Camera, Kitchen, Plate check splits a plate photo into its food groups.'), acts(btn('Check a plate', openKitchen)));
      return [s];
    }
    PLATE().then((m) => host.replaceChildren(plateEl(m, k))).catch(() => host.replaceChildren(H.empty('The plate couldn\u2019t load.')));
    return [host];
  }
  function plateEl(m, k) {
    const t = k.plate.tally, shares = {};
    m.GROUPS.forEach(([g]) => { shares[g] = round(t[g]); });
    const card = m.plateCard({ mk: H.mk, shares, reference: k.reference, chip: hm(k.plate.kept_at) });
    const save = btn('Save', async () => { // his correction: kept as the plate's new result, then the old one goes
      UI.busy = true;
      try {
        const tally = Object.assign({}, t, card.value(), { edited: true });
        await H.api('/v1/coach/results', { method: 'POST', body: { use: 'plate', session: k.plate.session || 'cs_000000000000', track: 0, who: 'me', tally } });
        if (/^[a-z]{2}_[0-9a-f]{12}$/.test(String(k.plate.id))) await H.api('/v1/coach/results/' + k.plate.id, { method: 'DELETE' }).catch(() => null);
        say('ok', 'Saved.');
      } catch (e) { failed(e); } finally { UI.busy = false; }
      load();
    }, 'primary');
    card.acts.append(save, btn('Back to the photo\u2019s', () => card.reset()));
    return card.el;
  }
  function stockMarks(items) { // the pantry's markers from GET /v1/kitchen/stock: words, never colour alone
    const st = UI.kv && UI.kv.stock;
    if (!st) return null;
    const low = new Set((st.low || []).map((x) => String(x).toLowerCase())), soon = new Set((st.soon || []).map((x) => String(x).toLowerCase()));
    const by = new Map((st.stock || []).map((x) => [String(x.name).toLowerCase(), x]));
    const sum = H.mk('div', 'r9-sum'), chip = (kind, t) => { const c = H.mk('span', 'vt-chip', t); if (kind) c.dataset.status = kind; return c; }; // R9.1 D15
    const nLow = items.filter((n) => low.has(n.toLowerCase())).length, nSoon = items.filter((n) => soon.has(n.toLowerCase())).length;
    if (nLow) sum.append(chip('amber', nLow + ' running low'));
    if (nSoon) sum.append(chip('amber', nSoon + ' to use soon'));
    sum.append(chip('', items.length + (items.length === 1 ? ' item' : ' items')));
    return {
      sum,
      chips: (n) => [...(soon.has(n.toLowerCase()) ? [chip('amber', 'Use soon' + (by.get(n.toLowerCase()) && by.get(n.toLowerCase()).best_before ? ' \u00b7 best before ' + dayWords(by.get(n.toLowerCase()).best_before) : ''))] : []),
        ...(low.has(n.toLowerCase()) ? [chip('amber', 'Running low')] : [])],
      sub: (n) => { const x = by.get(n.toLowerCase()); if (!x) return ''; return [x.level ? 'Level: ' + x.level : '', x.grams ? 'About ' + round(x.grams) + ' g' : '', x.best_before ? 'Best before ' + dayWords(x.best_before) : ''].filter(Boolean).join(' \u00b7 '); },
    };
  }
  function dayWords(iso) { const d = new Date(String(iso) + 'T12:00:00'); return isNaN(d) ? '' : d.toLocaleDateString('en-GB', { day: 'numeric', month: 'short' }); }
  function stockForm(items) { // one item's level and best-before date (D7): PUT /v1/kitchen/stock
    const box = H.mk('div', 'r9-stock'), which = select(items.map((n) => [n, n]), items[0]), level = select(LEVELS, ''), date = input('date', '');
    const two = H.mk('div', 'r9-two');
    two.append(field('Level', level), field('Best before', date));
    const save = btn('Save level and date', async () => {
      const body = { name: which.value };
      if (level.value) body.level = level.value;
      if (date.value) body.best_before = date.value;
      UI.busy = true;
      try { await H.api(KV + '/stock', { method: 'PUT', body }); say('ok', 'Saved.'); } catch (e) { failed(e); } finally { UI.busy = false; }
      load();
    });
    box.append(H.mk('h4', 'hp-h r8-sub-h', 'Level and best-before'), field('Item', which), two, acts(save));
    return box;
  }

  // ---- R9.1 E: the kitchen camera's packing lists and what it looks for in a recipe's steps (/v1/kitchen/camera) ---------
  // (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.9; the approved mockups' screen 2, "Tiffin lists"). His words are sealed in
  // JARVIS and shown with textContent; the home laptop gets only numbers. Both are left out when the camera is off here.
  const KC = '/v1/kitchen/camera';
  const FIXED = ['rice', 'chapati', 'dal', 'sabzi', 'curry', 'curd', 'salad', 'fruit', 'sweet', 'snack', 'pickle', 'spoon', 'fork', 'water bottle', 'napkin'];
  const BY_NAME = ['spoon', 'fork', 'water bottle', 'fruit']; // the kitchen camera's object model may find these by name
  const EVENTS = [['none', 'Nothing to watch: say \u201cJarvis, next\u201d'], ['added', 'A bowl goes into the pot'], ['stirring', 'Stirring'],
    ['boiling', 'Boiling'], ['lid_on', 'The lid goes on'], ['lid_off', 'The lid comes off']];
  const cap = (t) => t.charAt(0).toUpperCase() + t.slice(1);
  function camCss() {
    if (document.querySelector('link[href="/static/console-kitchen-camera.css"]')) return;
    const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = '/static/console-kitchen-camera.css'; document.head.append(l);
  }
  function openCamera(detail) { // Camera, Kitchen, Kitchen camera: a check starts there, where its Stop is
    if (window.JarvisDeck) window.JarvisDeck.open('camera', { focus: true });
    const p = window.JarvisMobile && window.JarvisMobile.parts && window.JarvisMobile.parts.panel;
    if (p && typeof p.choose === 'function') p.choose('kitchen');
    document.dispatchEvent(new CustomEvent('jarvis:kitchen-camera'));
    if (detail) document.dispatchEvent(new CustomEvent('jarvis:kitchen-camera-do', { detail }));
  }
  async function sendKc(path, method, body, done) {
    UI.busy = true;
    try { await H.api(KC + path, { method, body }); say('ok', done || 'Saved.'); } catch (e) { failed(e); return; } finally { UI.busy = false; }
    UI.kc = await H.api(KC).catch(() => null);
    draw(UI.view);
  }
  function placeSelect(where, boxSet) { // Not packed, each compartment, each spot beside the box
    const parts = boxSet && boxSet.parts ? boxSet.parts : 8, beside = boxSet && boxSet.parts ? boxSet.beside : 4;
    const opts = [['', 'Not packed']];
    for (let k = 1; k <= parts; k += 1) opts.push(['c' + k, 'Compartment ' + k]);
    for (let k = 1; k <= beside; k += 1) opts.push(['b' + k, 'Beside spot ' + k]);
    return select(opts, where || '');
  }
  function tiffinLists() {
    const d = UI.kc;
    if (!d) return [];
    camCss();
    const lists = Array.isArray(d.lists) ? d.lists : [], boxes = ((d.camera && d.camera.setups) || []).filter((x) => x && x.kind === 'box');
    const cur = UI.listNo === 0 ? null : lists.find((l) => l.n === UI.listNo) || lists[0] || null;
    const n = cur ? cur.n : [1, 2, 3, 4, 5].find((k) => !lists.some((l) => l.n === k));
    const s = H.section('Tiffin lists');
    s.id = 'r91-lists'; s.classList.add('r91-kit', 'r91-lists');
    if (lists.length > 1 || (UI.listNo === 0 && lists.length)) {
      const pick = select([...lists.map((l) => [l.n, H.txt(l.label || 'List ' + l.n, 40)]), ...(n && !cur ? [[n, 'A new list']] : [])], n);
      pick.addEventListener('change', () => { UI.listNo = lists.some((l) => l.n === Number(pick.value)) ? Number(pick.value) : 0; draw(UI.view); });
      s.append(field('Your lists', pick));
    }
    const label = input('text', cur && cur.label ? cur.label : '', 40), boxNos = boxes.length ? boxes.map((b) => b.slot) : [1, 2, 3, 4, 5];
    label.placeholder = 'School tiffin';
    const box = select(boxNos.map((k) => [k, 'Box ' + k]), cur ? cur.box : boxNos[0]), head = H.mk('div', 'r91-listhead');
    head.append(field('List', label), field('Box', box));
    s.append(head, H.mk('p', 'sfine', 'Tick what goes in the box and where. Pick from the list or type your own words.'));
    const rows = [], vlist = H.mk('div', 'vlist'), setOf = () => boxes.find((b) => b.slot === Number(box.value));
    const used = () => new Set(rows.filter((r) => r.on.checked && r.where.value).map((r) => r.where.value));
    const free = () => { const u = used(), b = setOf(); for (let k = 1; k <= (b && b.parts ? b.parts : 8); k += 1) if (!u.has('c' + k)) return 'c' + k; return ''; };
    function row(name, where) {
      if (rows.length >= 12 || rows.some((r) => r.name.toLowerCase() === name.toLowerCase())) return;
      const k = rows.length, id = 'r91-item-' + k, l = H.mk('div', 'vopt'), on = H.mk('input', 'vin'), lab = H.mk('label', 'vlab');
      const fixed = FIXED.includes(name.toLowerCase()), sel = placeSelect(where, setOf());
      lab.htmlFor = id; on.type = 'checkbox'; on.id = id; on.checked = !!where; on.setAttribute('aria-label', 'Pack ' + H.txt(name, 40));
      lab.append(H.mk('b', '', cap(H.txt(name, 40))), H.mk('small', '', fixed ? 'From the list' + (BY_NAME.includes(name.toLowerCase()) ? ' \u00b7 found by name too' : '') : 'Your words'));
      sel.setAttribute('aria-label', 'Where ' + H.txt(name, 40) + ' goes');
      on.addEventListener('change', () => { if (on.checked && !sel.value) sel.value = free(); if (!on.checked) sel.value = ''; });
      sel.addEventListener('change', () => { on.checked = !!sel.value; });
      l.append(on, lab, sel); vlist.append(l);
      rows.push({ name, on, where: sel });
    }
    (cur ? cur.items : []).forEach((it) => row(it.name, it.compartment ? 'c' + it.compartment : 'b' + it.beside));
    const add = input('text', '', 40), list = H.mk('datalist', '');
    list.id = 'r91-fixed'; FIXED.forEach((f) => { const o = H.mk('option', ''); o.value = f; list.append(o); });
    add.placeholder = 'napkin, fruit, a sweet'; add.setAttribute('list', list.id);
    add.addEventListener('change', () => { add.value.split(',').map((x) => x.trim()).filter(Boolean).forEach((x) => row(x.slice(0, 40), free())); add.value = ''; });
    const save = btn('Save list', () => {
      const items = rows.filter((r) => r.on.checked && r.where.value).map((r) => (r.where.value[0] === 'c'
        ? { name: r.name, compartment: Number(r.where.value.slice(1)) } : { name: r.name, beside: Number(r.where.value.slice(1)) }));
      UI.listNo = n;
      sendKc('/lists/' + n, 'PUT', { box: Number(box.value), label: label.value.trim() || null, items }, 'Saved.');
    }, 'primary');
    const check = btn('Check the tiffin now', () => openCamera({ list_no: n }));
    check.disabled = !cur;
    const more = lists.length && lists.length < 5 && cur ? btn('New list', () => { UI.listNo = 0; draw(UI.view); }) : null;
    s.append(vlist, field('Add an item', add), list, acts(save, check, ...(more ? [more] : [])),
      H.mk('p', 'sfine', 'Your words stay sealed in JARVIS. The home laptop gets only the numbers: which compartments to check.'));
    return [s];
  }
  function cameraSteps(v) {
    const d = UI.kc, list = Array.isArray(v.recipes) ? v.recipes : [];
    if (!d || !list.length) return [];
    camCss();
    const s = H.section('What the camera looks for');
    s.id = 'r91-tags'; s.classList.add('r91-kit');
    s.append(H.mk('p', 'sfine', 'For Cooking steps on the kitchen camera: what it watches for at the end of each step. Until watching the pot is reliable enough, it goes step by step when you say \u201cJarvis, next\u201d.'));
    list.forEach((r) => {
      const tag = (d.tags || []).find((t) => t && t.recipe === r.id), det = H.mk('details', 'hp-full'), steps = (r.steps || []).slice(0, 10);
      det.append(H.mk('summary', 'snote', H.txt(r.title, 60) + (tag ? ' \u00b7 set' : ' \u00b7 not set yet')));
      const sels = steps.map((st, i) => {
        const sel = select(EVENTS, tag && tag.events && tag.events[i] ? tag.events[i] : 'none');
        sel.setAttribute('aria-label', 'Step ' + (i + 1) + ': what the camera looks for');
        det.append(field('Step ' + (i + 1) + ': ' + H.txt(st, 80), sel));
        return sel;
      });
      if (sels.length) det.append(acts(named(btn('Save', () => sendKc('/steps/' + encodeURIComponent(r.id), 'PUT', { events: sels.map((x) => x.value) })), 'Save what the camera looks for in ' + r.title)));
      s.append(det);
    });
    return [s];
  }

  function draw(v) {
    UI.view = v;
    if (!UI.body) return;
    if (v && v.sealed === false) { UI.body.replaceChildren(H.empty(v.detail || 'The kitchen is off on this server.')); return; }
    UI.body.replaceChildren(...mealsToday(), ...plateBalance(), ...tiffinLists(), pantry(v), tastes(v), recipes(v), ...cameraSteps(v), spend(v), blocks(v)); // R9.1 E: + 2
  }
  async function load() {
    UI.kv = await kitchenVision();
    UI.kc = await H.api(KC).catch(() => null); // R9.1 E: off or not wired: its two sections are left out
    try { draw(await H.api(P)); } catch (e) {
      if (e && e.status === 404) { UI.body.replaceChildren(H.empty('The kitchen helper is off on this server.')); return; }
      failed(e);
    }
  }

  H.register('kitchen', {
    mount(host) {
      UI.host = host;
      UI.note = H.mk('p', 'sfine hp-note');
      UI.note.setAttribute('role', 'status');
      UI.body = H.mk('div', 'hp-kitchen r9-pan');
      if (!document.querySelector('link[href="/static/console-kitchen.css"]')) { // R9 E: the new sections' places
        const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = '/static/console-kitchen.css'; document.head.append(css);
      }
      UI.body.append(H.empty('Loading your kitchen\u2026'));
      host.append(UI.note, UI.body);
      load();
    },
    refresh() { if (!UI.busy) load(); },
  });
}
