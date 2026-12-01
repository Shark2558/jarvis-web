// src/jarvis/api/static/console-coach-label.js -- R9 builder B, row 242 (docs/plans/r9-kitchen.md v9.0.1 sections 2.1,
// 4.5, D6): the packaged-food nutrition-label scanner. Use case `label`: the tasks text, code and quality, once on one
// photo (the Kitchen pane runs JarvisVision.still(['text', 'code', 'quality'], photo, {uses: ['label'], setup})).
// It reads the packet's FSSAI nutrition table (Food Safety and Standards (Labelling and Display) Regulations, 2020) as
// the text task read it, OCR mistakes and all (O for 0, l or I for 1, S for 5, B for 8; a row broken over two lines):
//   - the rows by name: energy, protein, carbohydrate, total sugars, added sugars, total fat, saturated fat, trans fat,
//     sodium, and cholesterol when printed (fibre, the fat kinds, salt and the vitamins are left out);
//   - the columns: per 100 g (or 100 ml) and per serve are NEVER swapped: the header's own words decide; with no
//     header, the serving size and the ratio of the two columns decide; with neither, the first column is taken as per
//     100 and every row is marked "check";
//   - the units: kcal kept, kJ converted (4.184 kJ a kcal); g rows in g (a value printed in mg is divided by 1,000),
//     sodium and cholesterol in mg (a value printed in g is multiplied by 1,000); a %RDA column is never a value;
//   - the barcode (EAN-13, EAN-8, UPC-A, ITF-14) with its GS1 check digit (a code that fails it is dropped), matched
//     to a product he scanned before (setup.products, offline: no product database is asked, D6);
//   - a best-before day (best before, use by, expiry, BB) as YYYY-MM-DD; a made-on day is never taken for it.
// A row whose per-serve number disagrees with per 100 x the serve, or a photo read with low confidence, is marked
// "check". It says what it can't do: "I can't read this label: too much glare. Retake or type it." when fewer than
// three rows were read. Every field can be corrected on the card; nothing is kept before Confirm.
// Its setup (plain data on every Result, r.setup): {products: [{barcode, name}]}. Its view widgets: line, checklist
// ({items: [{text, ok, row}], product: {per, serve, per_100, per_serve, barcode}, best_before, basis, check: [row]}:
// `product` is exactly what PUT /v1/kitchen/products takes once he names it (I1: the server's Product model allows no
// other key; the day goes to the pantry's stock), tip. Its tally: LabelTally (jarvis.coach.usecases): fields_read, per_serve, barcode, and fields_corrected and kept
// (0 and false here: the pane sets them when he corrects or confirms). A use case, held to the guard
// (tests/r7_jsguard.py): Results in, a view and a tally out; it reads no pixels, sends nothing, keeps nothing and reads
// no clock; its words pass the kitchen's not-medical scan (jarvis.meals.words).
const MG = 'mg';
const KJ_PER_KCAL = 4.184;
const DARK = 0.2; // the quality task's light below this: too dark (the camera panel's own figure)
const BLUR = 0.08; // its sharpness below this: blurred
const GLARE = 0.85; // its light above this, with little read: the pack shines
const MIN_ROWS = 3; // fewer rows read than this: the label is not read
const SURE_TEXT = 0.6; // the text task's confidence below this: every row is marked "check"
const REL = 0.06; // per serve within 6 % (or the unit's slack) of per 100 x the serve
const SLACK = Object.freeze({ kcal: 2, g: 0.6, mg: 5 });
const CODE_FORMATS = Object.freeze(['ean_13', 'ean_8', 'upc_a', 'itf']);
const ROWS = Object.freeze([ // the order rows are recognised in (added sugars before sugars, the fat kinds before fat)
  { id: 'energy', unit: 'kcal', words: 'Energy', find: /\b(energy|calories?)\b/ },
  { id: 'protein', unit: 'g', words: 'Protein', find: /\bproteins?\b/ },
  { id: 'carbohydrate', unit: 'g', words: 'Carbohydrate', find: /\bcarbo?hydrates?\b/ },
  { id: 'added_sugars', unit: 'g', words: 'Added Sugars', find: /\badded\s*sugars?\b/ },
  { id: 'sugars', unit: 'g', words: 'Total Sugars', find: /\bsugars?\b/ },
  { id: 'saturated', unit: 'g', words: 'Saturated Fat', find: /\b(saturated|sat\.)/ },
  { id: 'trans', unit: 'g', words: 'Trans Fat', find: /\btrans\b/ },
  { id: 'fat', unit: 'g', words: 'Total Fat', find: /\bfats?\b/ },
  { id: 'sodium', unit: MG, words: 'Sodium', find: /\bsodium\b/ },
  { id: 'cholesterol', unit: MG, words: 'Cholesterol', find: /\bcholesterol\b/ },
]);
const ORDER = Object.freeze(['energy', 'protein', 'carbohydrate', 'sugars', 'added_sugars', 'fat', 'saturated', 'trans',
  'sodium', 'cholesterol']);
const MUST = 9; // FSSAI's nine rows; cholesterol only when the packet prints it
const SKIP = /fib(re|er)|mono|poly|unsaturat|mufa|pufa|omega|\bsalt\b|calcium|\biron\b|vitamin|potassium/;
const NUM = /(^|[\s/(:=])([0-9OoIlSB][0-9OoIlSB.,]*)\s*(kcal|Kcal|KCAL|kJ|KJ|kj|mg|MG|Mg|g|G|ml|ML|mL)(?![A-Za-z])/g;
const BARE = /(^|[\s/(:=])([0-9OoIlSB]*[0-9][0-9OoIlSB.,]*)(?=\s|$)/g;
const LABEL_UNIT = /^[\sA-Za-z]{0,20}\(\s*(kcal|kj|g|gm|gms|mg)\s*\)/i;
const BEST = /(best\s*before|best\s*by|use\s*by|expiry|exp\b|exp\.|\bbb\b)/;
const MONTHS = Object.freeze(['jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec']);
const MONTH_WORDS = Object.freeze(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']);
const WORDS = Object.freeze({
  cant: "I can't read this label: ", retake: '. Retake or type it.', glare: 'too much glare', dark: 'too dark',
  blurred: 'blurred', noTable: 'no nutrition table found',
  how: 'Hold the table flat and steady, in good light, the whole table in view.',
  check: 'Check the rows marked: tap one to correct it.', hard: 'The photo was hard to read: check each number.',
  notRead: 'not read (type it)', nothing: 'Nothing is kept until you confirm.', here: 'Read on this phone. ',
  perServe: 'per serve', per100: 'per 100', barcode: 'Barcode ', known: ': a product you scanned before (',
  fresh: ': new to JARVIS. Name it when you confirm.', badCode: "A barcode didn't read cleanly: retake it, or type the numbers.",
  best: 'Best before ', onPack: ', read on the pack.', guess: 'Which column is per 100 is a guess: check it.',
});

const round = (x, d) => Math.round(x * Math.pow(10, d)) / Math.pow(10, d);
const round1 = (x) => round(x, 1);
const fixChar = (c) => { const i = 'OoIlSB'.indexOf(c); return i < 0 ? c : '001158'.charAt(i); };
const unitOf = (id) => { const r = ROWS.find((x) => x.id === id); return r ? r.unit : 'g'; };
const wordsOf = (id) => { const r = ROWS.find((x) => x.id === id); return r ? r.words : id; };
const keyOf = (id) => id + '_' + unitOf(id);

function numOf(tok) { // an OCR'd number ('lS9O', '0,5', '1,590') -> 1590, 0.5, 1590; NaN when it isn't one
  let s = tok.split('').map(fixChar).join('');
  s = /^\d{1,3},\d{3}$/.test(s) ? s.replace(',', '') : s.replace(',', '.');
  return /^\d+(\.\d+)?$/.test(s) ? parseFloat(s) : NaN;
}
const lowNum = (tok) => numOf(tok.replace(/i/g, 'I').replace(/s/g, 'S').replace(/b/g, 'B')); // from a lower-cased line
const unsure = (s) => typeof s.confidence === 'number' && s.confidence < SURE_TEXT;

function tokensOf(seg) { // the numbers that carry a unit, in the order printed
  return Array.from(seg.matchAll(NUM)).map((m) => ({ value: numOf(m[2]), unit: m[3].toLowerCase() }))
    .filter((t) => Number.isFinite(t.value));
}

function massOf(t, unit) { // a mass in the row's own unit
  if (unit === MG) return round1(t.unit === MG ? t.value : t.value * 1000);
  return t.unit === MG ? round(t.value / 1000, 3) : t.value;
}

function valuesOf(id, seg) { // a row's numbers, column by column, in its own unit
  const toks = tokensOf(seg);
  const kcal = toks.filter((t) => t.unit === 'kcal'), kj = toks.filter((t) => t.unit === 'kj');
  if (id === 'energy' && (kcal.length || kj.length)) {
    return kcal.length ? kcal.map((t) => t.value) : kj.map((t) => round1(t.value / KJ_PER_KCAL));
  }
  const mass = toks.filter((t) => t.unit === 'g' || t.unit === MG);
  if (id !== 'energy' && mass.length) return mass.map((t) => massOf(t, unitOf(id)));
  const named = LABEL_UNIT.exec(seg); // "Protein (g)   11.0   4.4": the unit is in the row's name
  if (!named) return [];
  const unit = named[1].toLowerCase().startsWith('g') ? 'g' : named[1].toLowerCase();
  const rest = seg.slice(named.index + named[0].length);
  const bare = Array.from(rest.matchAll(BARE)).map((m) => numOf(m[2])).filter((x) => Number.isFinite(x));
  if (id === 'energy') return unit === 'kj' ? bare.map((x) => round1(x / KJ_PER_KCAL)) : (unit === 'kcal' ? bare : []);
  return unit === 'kcal' || unit === 'kj' ? [] : bare.map((x) => massOf({ value: x, unit }, unitOf(id)));
}

function rowOf(line) { // {id, end} of the row a line names, or null
  const low = line.toLowerCase();
  const sodium = /\bsodium\b/.exec(low);
  if (sodium) return { id: 'sodium', end: sodium.index + sodium[0].length };
  if (SKIP.test(low)) return null;
  for (const r of ROWS) {
    const m = r.find.exec(low);
    if (m) return { id: r.id, end: m.index + m[0].length };
  }
  return null;
}

function rowsOf(lines) { // [{id, values}] for each row the first time it is printed (a broken row: the next line)
  const out = [];
  lines.forEach((line, i) => {
    const row = rowOf(line);
    if (!row || out.some((x) => x.id === row.id)) return;
    let values = valuesOf(row.id, line.slice(row.end));
    const next = lines.slice(i + 1, i + 2).join('');
    if (!values.length && next && !rowOf(next)) values = valuesOf(row.id, ' ' + next);
    if (values.length) out.push({ id: row.id, values: values.slice(0, 3) });
  });
  return out;
}

function headerOf(lines) { // {per, serve, first: '100' | 'serve' | '', has100, hasServe} from the lines that aren't rows
  const h = { per: '', serve: null, first: '', has100: false, hasServe: false };
  lines.filter((l) => !rowOf(l)).forEach((line) => {
    const low = line.toLowerCase();
    const marks = [];
    Array.from(low.matchAll(/per\s*([0-9olisb][0-9olisb.,]*)\s*(g|ml)(?![a-z])/g)).forEach((m) => {
      const n = lowNum(m[1]);
      if (n === 100) { marks.push(['100', m.index]); h.per = h.per || m[2]; } else if (n > 0) { marks.push(['serve', m.index]); h.serve = h.serve || n; }
    });
    Array.from(low.matchAll(/per\s*serv(e|ing)s?\s*(\(\s*([0-9olisb][0-9olisb.,]*)\s*(g|ml)\s*\))?/g)).forEach((m) => {
      marks.push(['serve', m.index]);
      if (m[3] && !h.serve) h.serve = lowNum(m[3]);
    });
    const size = /serv(ing)?\s*size[^0-9a-z]{0,6}([0-9olisb][0-9olisb.,]*)\s*(g|ml)/.exec(low);
    if (size && !h.serve) h.serve = lowNum(size[2]);
    marks.sort((a, b) => a[1] - b[1]).forEach((mk) => {
      if (!h.first) h.first = mk[0];
      if (mk[0] === '100') h.has100 = true; else h.hasServe = true;
    });
  });
  if (!(h.serve > 0)) h.serve = null;
  return h;
}

function ratioBasis(rows, serve) { // with no column header: which column is per 100, from the serving size
  const two = rows.filter((r) => r.values.length >= 2 && r.values[0] > 0 && r.values[1] > 0);
  if (!serve || !two.length) return '';
  const k = serve / 100, near = (a, b) => Math.abs(a - b) <= Math.max(0.05, 0.12 * b);
  const forward = two.filter((r) => near(r.values[1] / r.values[0], k)).length;
  const back = two.filter((r) => near(r.values[0] / r.values[1], k)).length;
  if (forward === back) return '';
  return forward > back ? 'first' : 'second';
}

function columns(rows, h) { // {per100: [{id, v}], perServe: [{id, v}] | null, basis}
  const two = rows.some((r) => r.values.length >= 2);
  let basis = 'one', hundredFirst = true;
  if (two && h.has100 && h.hasServe) { basis = 'header'; hundredFirst = h.first === '100'; } else if (two) {
    const r = ratioBasis(rows, h.serve);
    basis = r ? 'ratio' : 'guess';
    hundredFirst = r !== 'second';
  } else if (h.first === 'serve' && !h.has100) {
    return { per100: [], perServe: rows.map((r) => ({ id: r.id, v: r.values[0] })), basis: 'serve-only' };
  }
  const pick = (r, first) => {
    if (r.values.length >= 2) return first ? r.values[0] : r.values[1];
    return first ? r.values[0] : undefined;
  };
  const per100 = rows.map((r) => ({ id: r.id, v: pick(r, hundredFirst) })).filter((x) => x.v !== undefined);
  const perServe = two ? rows.filter((r) => r.values.length >= 2).map((r) => ({ id: r.id, v: pick(r, !hundredFirst) })) : null;
  return { per100, perServe, basis };
}

function serveOf(cols, h) { // the serve size: printed, or (marked "check") from the two columns' energy
  if (h.serve) return { serve: h.serve, inferred: false };
  if (!cols.perServe) return { serve: null, inferred: false };
  const e100 = cols.per100.find((x) => x.id === 'energy'), es = cols.perServe.find((x) => x.id === 'energy');
  if (!e100 || !es || !(e100.v > 0)) return { serve: null, inferred: false };
  return { serve: Math.round((es.v / e100.v) * 100), inferred: true };
}

function disagree(id, a, b, serve) { // per serve b against per 100 a x the serve
  const want = (a * serve) / 100, slack = Object.entries(SLACK).find((e) => e[0] === unitOf(id));
  return Math.abs(b - want) > Math.max(slack ? slack[1] : 0.6, REL * want);
}

function checks(cols, serve, sureText, basis) { // the rows marked "check"
  if (!sureText || basis === 'guess') return cols.per100.map((x) => x.id);
  if (!cols.perServe || !serve) return [];
  return cols.perServe.filter((s) => {
    const a = cols.per100.find((x) => x.id === s.id);
    return !a || disagree(s.id, a.v, s.v, serve);
  }).map((s) => s.id);
}

function gs1(d) { // the GS1 check digit holds (EAN-8, UPC-A, EAN-13, ITF-14)
  const body = d.slice(0, -1).split('').reverse();
  const sum = body.reduce((t, c, i) => t + Number(c) * (i % 2 ? 1 : 3), 0);
  return (10 - (sum % 10)) % 10 === Number(d.slice(-1));
}

function barcodeOf(codes) { // {value, bad}: the first good product code; bad when one was read but none held
  const found = (codes || []).filter((c) => c && CODE_FORMATS.includes(c.format) && typeof c.value === 'string');
  const good = found.map((c) => c.value).filter((x) => /^(\d{8}|\d{12,14})$/.test(x) && gs1(x));
  return { value: good.length ? good.slice(0, 1)[0] : null, bad: found.length > 0 && !good.length };
}

function leap(y) { return (y % 4 === 0 && y % 100 !== 0) || y % 400 === 0; }
function dayOf(y, m, d) { // 'YYYY-MM-DD' for a day in the calendar, else null (no clock is read)
  const year = y < 100 ? 2000 + y : y;
  const days = [31, leap(year) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  if (!(year >= 2000 && year <= 2099) || !(m >= 1 && m <= 12)) return null;
  const last = days.slice(m - 1, m)[0];
  const day = d === 0 ? last : d;
  if (!(day >= 1 && day <= last)) return null;
  return String(year) + '-' + String(m).padStart(2, '0') + '-' + String(day).padStart(2, '0');
}

function dateIn(text) { // the first day written in text: 03/12/2026, 3O.l2.26, 15 Jan 2027, 06/2027 (the month's end)
  const fixed = text.replace(/[0-9OoIlSB]+(?:[./-][0-9OoIlSB]+){1,2}/g, (t) => (/\d/.test(t) ? t.split('').map(fixChar).join('') : t));
  const full = /\b(\d{1,2})[./-](\d{1,2})[./-](\d{4}|\d{2})\b/.exec(fixed);
  if (full) return dayOf(Number(full[3]), Number(full[2]), Number(full[1]));
  const named = /\b(\d{1,2})\s*([a-z]{3})[a-z]*[\s.,-]*(\d{4}|\d{2})\b/i.exec(fixed);
  if (named && MONTHS.includes(named[2].toLowerCase())) return dayOf(Number(named[3]), MONTHS.indexOf(named[2].toLowerCase()) + 1, Number(named[1]));
  const month = /\b(\d{1,2})[./-](\d{4})\b/.exec(fixed) || /\b([a-z]{3})[a-z]*[\s.,-]*(\d{4})\b/i.exec(fixed);
  if (!month) return null;
  const m = /^\d+$/.test(month[1]) ? Number(month[1]) : MONTHS.indexOf(month[1].toLowerCase()) + 1;
  return m >= 1 ? dayOf(Number(month[2]), m, 0) : null;
}

function bestBefore(lines) { // the day after a best-before word (that line, else the next); a made-on day never
  for (let i = 0; i < lines.length; i += 1) {
    const low = lines.slice(i, i + 1)[0].toLowerCase(), hit = BEST.exec(low);
    if (!hit) continue;
    const after = lines.slice(i, i + 1)[0].slice(hit.index + hit[0].length);
    const day = dateIn(after) || (/\d/.test(after) ? null : dateIn(lines.slice(i + 1, i + 2).join('')));
    if (day) return day;
  }
  return null;
}

function said(day) { // '2026-12-03' -> '3 Dec 2026'
  const p = day.split('-').map(Number);
  return String(p[2]) + ' ' + MONTH_WORDS.slice(p[1] - 1, p[1])[0] + ' ' + String(p[0]);
}

function readOf(s) { // everything the coach made of the Results
  const lines = String(s.text || '').split('\n').map((l) => l.replace(/\t/g, ' '));
  const rows = rowsOf(lines), h = headerOf(lines);
  const cols = columns(rows, h);
  const sv = serveOf(cols, h);
  const check = checks(cols, sv.serve, !unsure(s), cols.basis);
  return { rows, h, cols, serve: sv.serve, inferred: sv.inferred, check, code: barcodeOf(s.codes), best: bestBefore(lines) };
}

function trouble(s, read) { // why the label isn't read ('' when it is)
  if (read.rows.length >= MIN_ROWS) return '';
  const q = s.quality;
  if (q && q.light < DARK) return WORDS.dark;
  if (q && q.sharp < BLUR) return WORDS.blurred;
  if (q && q.light > GLARE) return WORDS.glare;
  return WORDS.noTable;
}

function itemOf(id, read, per) { // one checklist row: what was read, both columns, or "not read"
  const a = read.cols.per100.find((x) => x.id === id), b = (read.cols.perServe || []).find((x) => x.id === id);
  if (!a && !b) return { text: wordsOf(id) + ': ' + WORDS.notRead, ok: false, row: id };
  const u = unitOf(id), parts = [];
  if (a) parts.push(a.v + ' ' + u + ' ' + WORDS.per100 + ' ' + per);
  if (b) parts.push(b.v + ' ' + u + ' ' + WORDS.perServe);
  return { text: wordsOf(id) + ': ' + parts.join(', '), ok: read.check.includes(id) ? null : true, row: id };
}

function productOf(read, per) { // what the pane puts to /v1/kitchen/products once he confirms (his name added)
  const col = (list) => Object.fromEntries(list.map((x) => [keyOf(x.id), x.v]));
  return { per, serve: read.serve, per_100: col(read.cols.per100),
    per_serve: read.cols.perServe && read.serve ? col(read.cols.perServe) : null, barcode: read.code.value };
}

function codeLine(read, products) {
  if (!read.code.value) return read.code.bad ? WORDS.badCode : '';
  const known = (products || []).find((p) => p && p.barcode === read.code.value && typeof p.name === 'string');
  return WORDS.barcode + read.code.value + (known ? WORDS.known + known.name.slice(0, 60) + ').' : WORDS.fresh);
}

function viewOf(s, read) {
  const per = read.h.per || 'g', why = trouble(s, read), keep = { kind: 'line', text: WORDS.nothing };
  const code = codeLine(read, s.products);
  if (why) {
    return [{ kind: 'tip', text: WORDS.cant + why + WORDS.retake }, { kind: 'line', text: WORDS.how }]
      .concat(code ? [{ kind: 'line', text: code }] : [], [keep]);
  }
  const ids = ORDER.filter((id, i) => i < MUST || read.rows.some((r) => r.id === id));
  const head = WORDS.here + (read.cols.perServe && read.serve ? 'Per 100 ' + per + ' and per serve (' + read.serve + ' ' + per + ').' : 'Per 100 ' + per + '.');
  const view = [{ kind: 'line', text: head },
    { kind: 'checklist', items: ids.map((id) => itemOf(id, read, per)), product: productOf(read, per),
      best_before: read.best, basis: read.cols.basis, check: read.check }];
  if (read.cols.basis === 'guess') view.push({ kind: 'tip', text: WORDS.guess });
  else if (read.check.length) view.push({ kind: 'tip', text: unsure(s) ? WORDS.hard : WORDS.check });
  if (code) view.push({ kind: 'line', text: code });
  if (read.best) view.push({ kind: 'line', text: WORDS.best + said(read.best) + WORDS.onPack });
  return view.concat([keep]);
}

function onResult(r, state) {
  if (!r || !r.ok || !r.data || !['text', 'code', 'quality'].includes(r.task)) return state;
  const at = Number.isInteger(r.at) ? r.at : 0;
  const s = Object.assign({ began: at, at, text: '', confidence: null, codes: [], quality: null, products: [] }, state || {});
  const next = Object.assign({}, s, { at: Math.max(s.at, at) });
  const setup = r.setup && Array.isArray(r.setup.products) ? r.setup.products.slice(0, 300) : null;
  if (setup) next.products = setup;
  if (r.task === 'text') return Object.assign(next, { text: String(r.data.text || '').slice(0, 2000), confidence: r.data.confidence });
  if (r.task === 'code') return Object.assign(next, { codes: Array.isArray(r.data.codes) ? r.data.codes.slice(0, 20) : [] });
  return Object.assign(next, { quality: { light: Number(r.data.light), sharp: Number(r.data.sharp) } });
}

function summary(s) {
  if (!s) return { view: [{ kind: 'line', text: WORDS.how }, { kind: 'line', text: WORDS.nothing }], tally: null };
  const read = readOf(s);
  const fields = trouble(s, read) ? 0 : Math.min(20, read.cols.per100.length);
  const tally = { started_at: s.began, ended_at: Math.max(s.began, s.at), fields_read: fields, fields_corrected: 0,
    per_serve: !!(fields && read.cols.perServe && read.serve), barcode: !!read.code.value, kept: false };
  return { view: viewOf(s, read), tally };
}

JarvisVision.use({ id: 'label', tasks: ['text', 'code', 'quality'], onResult, summary });
