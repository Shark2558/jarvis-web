// tests/fixtures/r9/labels.mjs -- R9 I0 seam S15 (docs/plans/r9-kitchen.md row 242, 4.5, section 8): FSSAI-style
// nutrition tables (Food Safety and Standards (Labelling and Display) Regulations, 2020) as the `text` task would read
// them, with OCR noise: O for 0, l for 1, a broken line, two columns (per 100 g and per serve), kJ beside kcal, mg and
// g. Made-up products, never a real packet's photo. Builder B adds 30 fixtures beside it. ASCII only.
//   ROWS                           the rows in the table's order, each {key, words, unit}
//   table(values, opts) -> string  values: {key: per-100 value}; opts {per: 'g'|'ml', serve: grams, kj: bool,
//                                  noise: 0..1, seed, twoColumns: bool, broken: bool}
//   truth(values, opts) -> {per_100: {...}, per_serve: {...} | null}   what a right reading gives
import { rng } from './dishes.mjs';
export const ROWS = Object.freeze([
  { key: 'energy_kcal', words: 'Energy', unit: 'kcal' },
  { key: 'protein_g', words: 'Protein', unit: 'g' },
  { key: 'carbohydrate_g', words: 'Carbohydrate', unit: 'g' },
  { key: 'sugars_g', words: 'Total Sugars', unit: 'g' },
  { key: 'added_sugars_g', words: 'Added Sugars', unit: 'g' },
  { key: 'fat_g', words: 'Total Fat', unit: 'g' },
  { key: 'saturated_g', words: 'Saturated Fat', unit: 'g' },
  { key: 'trans_g', words: 'Trans Fat', unit: 'g' },
  { key: 'sodium_mg', words: 'Sodium', unit: 'mg' },
]);
const KJ = 4.184;
const round1 = (v) => Math.round(v * 10) / 10;
function noisy(s, r, noise) {
  return s.split('').map((ch) => (noise && r() < noise ? ({ 0: 'O', 1: 'l', 5: 'S', 8: 'B' }[ch] || ch) : ch)).join('');
}
export function table(values, opts) {
  const o = Object.assign({ per: 'g', serve: 30, kj: true, noise: 0, seed: 1, twoColumns: true, broken: false }, opts || {});
  const r = rng(o.seed), lines = ['NUTRITIONAL INFORMATION', 'Per 100 ' + o.per + (o.twoColumns ? '   Per serve (' + o.serve + ' ' + o.per + ')' : '')];
  ROWS.forEach((row) => {
    if (values[row.key] === undefined) return;
    const v = values[row.key], s = round1(v * o.serve / 100);
    let cell = row.key === 'energy_kcal' && o.kj ? round1(v * KJ) + ' kJ / ' + v + ' kcal' : v + ' ' + row.unit;
    if (o.twoColumns) cell += '   ' + (row.key === 'energy_kcal' && o.kj ? round1(s * KJ) + ' kJ / ' + s + ' kcal' : s + ' ' + row.unit);
    const line = row.words + '   ' + noisy(cell, r, o.noise);
    lines.push(...(o.broken && row.key === 'fat_g' ? [row.words, '   ' + noisy(cell, r, o.noise)] : [line]));
  });
  return lines.join('\n');
}
export function truth(values, opts) {
  const o = Object.assign({ serve: 30, twoColumns: true }, opts || {});
  const per100 = Object.assign({}, values);
  const perServe = o.twoColumns ? Object.fromEntries(Object.entries(values).map(([k, v]) => [k, round1(v * o.serve / 100)])) : null;
  return { per_100: per100, per_serve: perServe };
}
