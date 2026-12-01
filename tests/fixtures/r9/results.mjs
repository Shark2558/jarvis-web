// tests/fixtures/r9/results.mjs -- R9 I0 seam S15 (docs/plans/r9-kitchen.md section 8): Results as console-vision.js
// makes them (plain data, frozen, never a picture), for the kitchen use cases' tests and evals. Builders add their own
// fixture files beside this one. Synthetic only, never a real person's data. ASCII only.
//   result(task, data, over)  one Result {task, v, at, ms, device, ok, data, quality, aspect}
//   text(t, confidence), code(value, format), objects([[label, score, box?]...]), quality(light, sharp)
//   measure(data) (shares | lab | level+sure | area), embed(v), colour(name, share, second)
const AT = 1764567000; // 1 Dec 2026, 11:00 IST
const freeze = (o) => Object.freeze(o);
export function result(task, data, over) {
  return freeze(Object.assign({ task, v: 1, at: AT, ms: 40, device: 'phone', ok: true, data: freeze(data),
    quality: freeze({ light: 0.6, sharp: 0.5 }), aspect: 0.75 }, over || {}));
}
export const text = (t, confidence) => result('text', { text: String(t), confidence: confidence === undefined ? 0.9 : confidence });
export const code = (value, format) => result('code', { codes: [freeze({ format: format || 'ean_13', value: String(value) })] });
export function objects(list) {
  const box = freeze({ x: 0.2, y: 0.2, w: 0.3, h: 0.3 });
  return result('objects', { objects: list.map(([label, score, b]) => freeze({ label, score, box: b || box })) });
}
export const quality = (light, sharp) => result('quality', { light, sharp });
export const measure = (data) => result('measure', data);
export const embed = (v) => result('embed', { v, dims: 1280, model: 'mnv2-int8-1' });
export const colour = (name, share, second) => result('colour', second ? { name, second, share } : { name, share });
