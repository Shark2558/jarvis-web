// tests/fixtures/r9/labels_b.mjs -- R9 builder B, row 242 (docs/plans/r9-kitchen.md 2.1, section 8): 30 made-up
// packaged foods as the `text` task would read their FSSAI nutrition tables (I0's labels.mjs `table`: OCR noise O for 0,
// l for 1, S for 5, B for 8, a broken line, one or two columns, kJ beside kcal, per 100 g or 100 ml), and the edge cases
// the scanner must get right: a per-serve column printed FIRST, no column header (the serving size decides), units in
// the row names, kJ only, trans fat in mg, sodium in g, a %RDA column, best-before days in four forms, a photo too
// bright, too dark or blurred, a page with no table, and barcodes (a good one, one with a wrong check digit). Never a
// real packet's photo or a real product. ASCII only.
//   cases() -> [{id, results: [Result], setup, truth: {per, serve, per_100, per_serve, barcode, best_before} | null,
//                refuse: '' | 'glare' | 'dark' | 'blurred' | 'table'}]
//   ean(digits12) -> the 13-digit EAN with its GS1 check digit
import { code, quality, text } from './results.mjs';
import { table, truth } from './labels.mjs';

const KEYS = ['energy_kcal', 'protein_g', 'carbohydrate_g', 'sugars_g', 'added_sugars_g', 'fat_g', 'saturated_g',
  'trans_g', 'sodium_mg'];
const v = (...n) => Object.fromEntries(KEYS.map((k, i) => [k, n[i]]));

export function ean(d12) {
  const sum = d12.split('').reduce((t, c, i) => t + Number(c) * (i % 2 ? 3 : 1), 0);
  return d12 + String((10 - (sum % 10)) % 10);
}

// [id, values per 100, table options] -- every sum stays inside a real food's (fat + protein + carbohydrate <= 100)
const FOODS = [
  ['masala-oats', v(380, 11, 62, 3.2, 1.5, 9.5, 2.9, 0.1, 820), { serve: 40, noise: 0 }],
  ['glucose-biscuits', v(450, 7, 76, 26, 24, 13, 6.2, 0.2, 310), { serve: 25, noise: 0.1, seed: 2 }],
  ['bhujia', v(560, 16, 40, 2, 0.5, 38, 15, 0.1, 980), { serve: 30, noise: 0.2, seed: 3, broken: true }],
  ['instant-noodles', v(440, 9, 60, 3, 1, 18, 8.5, 0.1, 1300), { serve: 70, noise: 0.15, seed: 4 }],
  ['toned-milk', v(58, 3.1, 4.7, 4.7, 0, 3, 1.9, 0, 45), { per: 'ml', serve: 200, noise: 0.1, seed: 5 }],
  ['mango-drink', v(62, 0, 15.4, 15, 14, 0, 0, 0, 12), { per: 'ml', serve: 250, noise: 0.25, seed: 6 }],
  ['ghee', v(897, 0, 0, 0, 0, 99.7, 62, 2.8, 0), { serve: 10, noise: 0.1, seed: 7 }],
  ['peanut-butter', v(610, 25, 20, 9, 6, 49, 9.5, 0, 420), { serve: 32, noise: 0.2, seed: 8, broken: true }],
  ['dark-chocolate', v(560, 7.8, 46, 36, 35, 38, 23, 0.1, 20), { serve: 20, twoColumns: false, seed: 9 }],
  ['cornflakes', v(380, 7.5, 84, 8, 7.5, 1, 0.3, 0, 680), { serve: 30, noise: 0.3, seed: 10 }],
  ['paneer', v(290, 18, 3, 3, 0, 23, 14, 0.4, 25), { serve: 50, kj: false, seed: 11 }],
  ['curd', v(63, 3.5, 4.5, 4.5, 0, 3.4, 2.1, 0, 46), { serve: 100, noise: 0.1, seed: 12 }],
  ['atta', v(340, 12, 69, 0.4, 0, 1.7, 0.3, 0, 2), { serve: 50, twoColumns: false, seed: 13 }],
  ['rusk', v(410, 11, 74, 14, 12, 7.5, 3.2, 0.1, 380), { serve: 20, noise: 0.2, seed: 14 }],
  ['papad', v(330, 22, 56, 1, 0, 1.4, 0.3, 0, 2900), { serve: 12, noise: 0.1, seed: 15 }],
  ['mango-pickle', v(220, 1.5, 9, 4, 2, 20, 2.5, 0, 3300), { serve: 15, broken: true, seed: 16 }],
  ['mixed-fruit-jam', v(270, 0.3, 67, 62, 54, 0, 0, 0, 25), { serve: 20, noise: 0.3, seed: 17 }],
  ['tomato-ketchup', v(120, 1.2, 28, 24, 22, 0.1, 0, 0, 1100), { serve: 15, kj: false, noise: 0.2, seed: 18 }],
  ['orange-juice', v(45, 0.5, 10.4, 10, 0, 0.1, 0, 0, 5), { per: 'ml', serve: 200, twoColumns: false, seed: 19 }],
  ['cola-style-drink', v(44, 0, 11, 11, 11, 0, 0, 0, 10), { per: 'ml', serve: 300, noise: 0.15, seed: 20 }],
  ['protein-bar', v(380, 30, 40, 12, 9, 12, 5, 0.1, 210), { serve: 60, noise: 0.25, seed: 21, broken: true }],
  ['sev', v(540, 15, 45, 1.2, 0.5, 33, 12, 0.2, 870), { serve: 25, seed: 22 }],
  ['potato-chips', v(545, 6.5, 52, 1.5, 0.8, 34, 14, 0.1, 680), { serve: 28, noise: 0.3, seed: 23 }],
  ['muesli', v(390, 9, 68, 18, 12, 8, 1.8, 0, 120), { serve: 45, kj: false, seed: 24 }],
  ['idli-mix', v(345, 9, 74, 1, 0, 1.2, 0.2, 0, 1050), { serve: 50, twoColumns: false, noise: 0.2, seed: 25 }],
  ['dosa-batter', v(150, 4.5, 31, 0.5, 0, 0.8, 0.2, 0, 420), { serve: 100, broken: true, seed: 26 }],
  ['coconut-oil', v(828, 0, 0, 0, 0, 92, 85, 0, 0), { per: 'ml', serve: 15, noise: 0.1, seed: 27 }],
  ['sugar', v(400, 0, 100, 100, 100, 0, 0, 0, 1), { serve: 5, noise: 0.2, seed: 28 }],
  ['iodised-salt', v(0, 0, 0, 0, 0, 0, 0, 0, 38700), { serve: 1, noise: 0.1, seed: 29 }],
  ['green-tea', v(2, 0.1, 0.3, 0, 0, 0, 0, 0, 1), { serve: 2, noise: 0.3, seed: 30 }],
];

function want(values, o, extra) {
  const t = truth(values, o);
  const two = o.twoColumns !== false;
  return Object.assign({ per: o.per || 'g', serve: two ? o.serve : null, per_100: t.per_100, per_serve: t.per_serve,
    barcode: null, best_before: null }, extra || {});
}

function food([id, values, o], i) {
  const barcode = i % 3 === 0 ? ean('890' + String(1000000000 + i * 7919).slice(-9)) : null;
  const results = [text(table(values, o), 0.86), quality(0.55, 0.4)];
  if (barcode) results.push(code(barcode));
  return { id, results, setup: { products: [] }, truth: want(values, o, { barcode }), refuse: '' };
}

const MASALA = v(380, 11, 62, 3.2, 1.5, 9.5, 2.9, 0.1, 820);
const lines = (...l) => l.join('\n');
const EDGES = [
  { id: 'per-serve-first', results: [text(lines('Nutrition Facts', 'Per serve (40 g)   Per 100 g',
    'Energy   152 kcal   380 kcal', 'Protein   4.4 g   11 g', 'Carbohydrate   24.8 g   62 g',
    'Total Sugars   1.3 g   3.2 g', 'Added Sugars   0.6 g   1.5 g', 'Total Fat   3.8 g   9.5 g',
    'Saturated Fat   1.2 g   2.9 g', 'Trans Fat   0 g   0.1 g', 'Sodium   328 mg   820 mg')), quality(0.5, 0.4)],
  truth: { per: 'g', serve: 40, per_100: MASALA, per_serve: v(152, 4.4, 24.8, 1.3, 0.6, 3.8, 1.2, 0, 328) } },
  { id: 'no-header-serving-size', results: [text(lines('NUTRITION INFORMATION', 'Serving size: 25 g',
    'Energy   112.5 kcal   450 kcal', 'Protein   1.8 g   7 g', 'Carbohydrate   19 g   76 g', 'Total Sugars   6.5 g   26 g',
    'Added Sugars   6 g   24 g', 'Total Fat   3.3 g   13 g', 'Saturated Fat   1.6 g   6.2 g', 'Trans Fat   0.1 g   0.2 g',
    'Sodium   78 mg   310 mg')), quality(0.5, 0.4)],
  truth: { per: 'g', serve: 25, per_100: v(450, 7, 76, 26, 24, 13, 6.2, 0.2, 310),
    per_serve: v(112.5, 1.8, 19, 6.5, 6, 3.3, 1.6, 0.1, 78) } },
  { id: 'units-in-row-names', results: [text(lines('Nutritional Information per 100 g   per serve (30 g)',
    'Energy (kcal)   380   114', 'Protein (g)   11.0   3.3', 'Carbohydrate (g)   62.0   18.6', 'Total Sugars (g)   3.2   1.0',
    'Added Sugars (g)   1.5   0.5', 'Total Fat (g)   9.5   2.9', 'Saturated Fat (g)   2.9   0.9', 'Trans Fat (g)   0.1   0.0',
    'Sodium (mg)   820   246')), quality(0.5, 0.4)],
  truth: { per: 'g', serve: 30, per_100: MASALA, per_serve: v(114, 3.3, 18.6, 1, 0.5, 2.9, 0.9, 0, 246) } },
  { id: 'kj-only-trans-mg-sodium-g-rda', results: [text(lines('Per 100 g   Per serve (40 g)   %RDA*',
    'Energy   1590 kJ   636 kJ   7%', 'Protein   11 g   4.4 g   8%', 'Carbohydrate   62 g   24.8 g',
    'Total Sugars   3.2 g   1.3 g', 'Added Sugars   1.5 g   0.6 g   1%', 'Total Fat   9.5 g   3.8 g   6%',
    'Saturated Fat   2.9 g   1.2 g', 'Trans Fat   100 mg   40 mg', 'Sodium   0.82 g   0.328 g   16%',
    'Best before 03/12/2026')), quality(0.5, 0.4)],
  truth: { per: 'g', serve: 40, per_100: v(380, 11, 62, 3.2, 1.5, 9.5, 2.9, 0.1, 820),
    per_serve: v(152, 4.4, 24.8, 1.3, 0.6, 3.8, 1.2, 0.04, 328), best_before: '2026-12-03' } },
  { id: 'best-before-month-name', results: [text(table(MASALA, { serve: 40 }) + '\nMfg: 01/11/2026   BEST BEFORE: 15 Jan 2027'),
    quality(0.5, 0.4)], truth: { per: 'g', serve: 40, best_before: '2027-01-15' } },
  { id: 'best-before-month-year', results: [text(table(MASALA, { serve: 40 }) + '\nEXP 06/2027'), quality(0.5, 0.4)],
    truth: { per: 'g', serve: 40, best_before: '2027-06-30' } },
  { id: 'use-by-noisy', results: [text(table(MASALA, { serve: 40 }) + '\nUse by 3O.l2.26'), quality(0.5, 0.4)],
    truth: { per: 'g', serve: 40, best_before: '2026-12-30' } },
  { id: 'no-day-in-the-calendar', results: [text(table(MASALA, { serve: 40 }) + '\nBest before 31/02/2027'),
    quality(0.5, 0.4)], truth: { per: 'g', serve: 40, best_before: null } },
  { id: 'saved-product-barcode', results: [text(table(MASALA, { serve: 40 })), code(ean('890123456789')),
    quality(0.5, 0.4)], setup: { products: [{ barcode: ean('890123456789'), name: 'Masala oats' }] },
  truth: { per: 'g', serve: 40, barcode: ean('890123456789') }, known: 'Masala oats' },
  { id: 'bad-check-digit', results: [text(table(MASALA, { serve: 40 })), code('8901234567891'), quality(0.5, 0.4)],
    truth: { per: 'g', serve: 40, barcode: null } },
  { id: 'glare', refuse: 'glare', results: [text('NUTRI   l   ..   Ener   ', 0.2), quality(0.95, 0.3)] },
  { id: 'dark', refuse: 'dark', results: [text('', 0), quality(0.08, 0.2)] },
  { id: 'blurred', refuse: 'blurred', results: [text('Nutr   Pr t   Fa', 0.3), quality(0.5, 0.03)] },
  { id: 'no-table', refuse: 'table', results: [text(lines('INGREDIENTS: Rolled oats (72%), spices, salt',
    'Allergen: contains gluten', 'Net Wt 500 g   MRP Rs 125'), 0.9), quality(0.5, 0.4)] },
];
if (ean('890123456789') === '8901234567891') throw new Error('the bad-check-digit case must be a bad code');

export function cases() {
  const edges = EDGES.map((e) => Object.assign({ setup: { products: [] }, refuse: '', known: '' }, e, {
    truth: e.truth ? Object.assign({ barcode: null, best_before: null }, e.truth) : null }));
  return FOODS.map(food).map((c) => Object.assign({ known: '' }, c)).concat(edges);
}
export const FOOD_COUNT = FOODS.length;
