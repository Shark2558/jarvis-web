# tests/browser/test_r9_kitchen_pane.py -- R9 builder E (docs/plans/r9-kitchen.md v9.0.2 sections 1, 4.8, 6, 7.2;
# D2 the approved mockups on r9-mockups @ c2684ef; seams S11 and S16) in a real Chromium with its fake camera:
#   - row 400 (G58): with Voice off the Workout pane still says "Come down now." and says no count and no tip
#     (written red first against R8.1's pane, then the pane's speak() went through console-voice-safety.js)
#   - Camera -> Kitchen: eight tabs 4 + 4 (R10); the picker's eleven coaches; a photo coach keeps NOTHING before its
#     Confirm (no POST, PUT or DELETE before the tap) and no picture ever leaves but the paid check's one JPEG; the paid
#     check shows the COMPUTED price (GET /v1/kitchen/ask) before anything is sent and sends only after its confirm;
#     "Can't read it" states; the label, pantry, basket, plate and the five measure coaches keep only on their tap;
#     the jar says the label's words aloud and keeps nothing
#   - Helpers -> Kitchen: meals today with "about" values and the USDA label, the plate beside ICMR-NIN's guide with
#     its source, the pantry's "Running low" / "Use soon" markers; "Log a meal" opens the pane, never the camera
#   - the visual gate (ui_checks.DOM_CHECKS_JS) on every new screen, 390 x 844 and 1920 x 1080, Night and Day; with
#     JARVIS_SHOTS_DIR set, each is saved there as a PNG (builder E's were looked at in /home/claude/notes/r9/screens-e/)
# The use cases are stand-ins on `quality` (A-D build the real ones in parallel; the I1 join wires them); `measure`
# and `embed` answer through a wrapper of JarvisVision.run (C's measure is "not installed" at I0).
# ruff: noqa: E501 -- JavaScript strings
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

import pytest
import test_r81_workout_pane as wo
from test_console import PHONE, Console
from test_ui_audit import NAMELESS_JS, WRAP_JS, _assert_clean
from ui_checks import DOM_CHECKS_JS, FINISH_ANIMATIONS_JS, install_mocks

pytestmark = pytest.mark.browser
browser = wo.browser  # the module's Chromium with the fake camera (one per file)
WIDE = {"width": 1920, "height": 1080}
until = wo.until

# ---- row 400 (G58): safety lines spoken even with Voice off ----------------------------------------------------
COME_DOWN = "Come down now."
TIP = "Hips drifting. Push tall through your shoulders."
HANDSTAND_COUNTS = """  V.use({ id: 'handstand', tasks: ['quality'], onResult: (r, s) => n(s, r), summary: (s) => ({ view: [{ kind: 'big', n: (s && s.n) || 0, word: 'seconds' }].concat(
    s && s.n >= 14 ? [{ kind: 'paused', why: 'Come down now.' }] : [{ kind: 'tip', text: 'Hips drifting. Push tall through your shoulders.' }]),
    tally: null }) });"""


def test_row_400_voice_off_still_says_come_down_now_and_never_a_count_or_a_tip(
    browser: Any, server_url: str, token: str
) -> None:
    assert wo.HANDSTAND_FAKE in wo.FAKES
    r = wo.rig(browser, server_url, token)
    try:
        r.workout(wo.FAKES.replace(wo.HANDSTAND_FAKE, HANDSTAND_COUNTS))
        r.page.locator("#p-camera label.seg-opt", has_text="Dynamic").click()
        r.start("Handstand")
        r.page.locator("#p-camera").get_by_role("button", name="A wall behind me").click()
        voice = r.page.locator("#p-camera").get_by_role("button", name="Voice on")
        voice.click()  # Voice off, before the cue comes
        r.page.evaluate("window.__said.length = 0")
        assert (
            r.page.locator("#p-camera")
            .get_by_role("button", name="Voice off")
            .get_attribute("aria-pressed")
            == "false"
        )
        wo.until(r.page, lambda: COME_DOWN in r.text(), "the cue on screen")
        wo.until(
            r.page, lambda: COME_DOWN in r.page.evaluate("window.__said"), "the cue said aloud", 10
        )
        tile = r.page.locator("#p-camera .r8-num.reps b")
        wo.until(r.page, lambda: int(tile.inner_text() or 0) >= 16, "the count going on")
        said = r.page.evaluate("window.__said")
        assert said == [COME_DOWN]  # the safety line once; no count, no tip
        wo._stop(r)
        assert r.c.errors == [] and r.c.csp_violations() == []
    finally:
        r.c.close()


def test_row_400_voice_on_still_says_counts_tips_and_the_cue(
    browser: Any, server_url: str, token: str
) -> None:
    r = wo.rig(browser, server_url, token)
    try:
        r.workout(wo.FAKES.replace(wo.HANDSTAND_FAKE, HANDSTAND_COUNTS))
        r.page.locator("#p-camera label.seg-opt", has_text="Dynamic").click()
        r.start("Handstand")
        r.page.locator("#p-camera").get_by_role("button", name="A wall behind me").click()
        wo.until(
            r.page, lambda: COME_DOWN in r.page.evaluate("window.__said"), "the cue said aloud"
        )
        said = r.page.evaluate("window.__said")
        assert TIP in said and any(s.isdigit() for s in said) and said.count(COME_DOWN) == 1
        wo._stop(r)
    finally:
        r.c.close()


# ---- Camera -> Kitchen: the rig ----------------------------------------------------------------------------------------
KITCHEN = (
    "dish",
    "plate",
    "label",
    "fridge",
    "fill",
    "basket",
    "ripeness",
    "jar",
    "gasket",
    "trim",
    "browning",
)
USECASES = {"usecases": [
    {"id": u, "row": 0, "release": "R9", "spot": "kitchen", "source": "phone", "tasks": [] if u == "gasket" else ["quality"],
     "rate": 2 if u == "jar" else 0, "health": u in ("dish", "plate"), "keeps": u != "jar", "module": "", "mode": "live" if u == "jar" else "still",
     "offered": True, "waits": ""} for u in KITCHEN
], "views": ["big", "line", "tip", "timer", "pacer", "targets", "checklist", "bar", "paused"]}  # fmt: skip
T0 = 1764570000
MEALS = [
    {"id": "ml_00000000000a", "at": "2026-12-01T02:40:00Z", "slot": "breakfast", "dishes": [{"name": "Idli and sambar", "portion": 1, "source": "starter", "values": {"kcal": 380, "protein": 12, "fat": 6, "carbohydrate": 68, "fibre": 5, "sodium": 600}}], "plate": None, "cooked_from": None},
    {"id": "ml_00000000000b", "at": "2026-12-01T05:35:00Z", "slot": "snack", "dishes": [{"name": "Tea with milk, 2 biscuits", "portion": 0.5, "source": "own", "values": {"kcal": 150, "protein": 3, "fat": 4, "carbohydrate": 24, "fibre": 0, "sodium": 90}}], "plate": None, "cooked_from": None},
    {"id": "ml_00000000000c", "at": "2026-12-01T07:54:00Z", "slot": "lunch", "dishes": [{"name": "Rice, dal and cabbage thoran", "portion": 1, "source": "starter", "values": {"kcal": 650, "protein": 22, "fat": 15, "carbohydrate": 106, "fibre": 9, "sodium": 900}}], "plate": None, "cooked_from": None},
]  # fmt: skip
REFERENCE = {"shares": {"veg_fruit": 0.42, "cereals": 0.21, "pulses_meat": 0.07, "milk_curd": 0.25, "fats": 0.05},
             "source": "My Plate for the Day, ICMR-NIN, Dietary Guidelines for Indians, 2024", "url": "https://www.nin.res.in/"}  # fmt: skip
PLATE_TALLY = {
    "started_at": T0,
    "ended_at": T0 + 30,
    "veg_fruit": 25,
    "cereals": 48,
    "pulses_meat": 15,
    "milk_curd": 8,
    "fats": 4,
    "edited": False,
    "unlisted": 0,
}
KITCHEN_VIEW = {"sealed": True, "pantry": ["Milk", "Toor dal", "Eggs", "Curd", "Tomatoes", "Rice", "Onions"], "prefs": {"diet": "egg", "spice": 1, "oil": 1, "cuisines": [], "note": ""},
                "recipes": [], "nutrition": {"installed": True, "label": "Nutrition: about, from USDA FoodData Central.", "credit": "USDA FoodData Central (public domain)."},
                "spend": {"on": False, "can_scan": False, "months": []}, "blocks": {}, "calendar": False}  # fmt: skip
STOCK = {"stock": [{"name": "Milk", "level": None, "grams": None, "best_before": "2026-12-03"}, {"name": "Toor dal", "level": "low", "grams": None, "best_before": None},
                   {"name": "Eggs", "level": "low", "grams": None, "best_before": None}], "low": ["Toor dal", "Eggs"], "soon": ["Milk"]}  # fmt: skip
GASKET_MODULE = """export const SIDES = Object.freeze(['top', 'bottom', 'hinge', 'handle']);
export const RESULTS = Object.freeze(['firm', 'loose', 'falls', 'skipped']);
export function result(s) { const bad = Object.values(s).filter((v) => v === 'loose' || v === 'falls').length; return { top: s.top, bottom: s.bottom, hinge: s.hinge, handle: s.handle, technician: bad >= 2 }; }
export function trend() { return { sides: {}, worse: ['hinge'] }; }"""
FAKES = """async () => { const V = window.JarvisVision, at = (s, r) => ({ n: ((s && s.n) || 0) + 1, first: s ? s.first : r.at, last: r.at, setup: r.setup || null,
    before: (s && s.before) || (r.setup && r.setup.step === 'before') });
  const span = (s) => ({ started_at: s.first, ended_at: s.last });
  const cant = (id) => window.__cant === id;
  const one = (id, summary) => V.use({ id, tasks: ['quality'], onResult: (r, s) => at(s, r), summary: (s) => (!s ? { view: [], tally: null }
    : cant(id) ? { view: [{ kind: 'tip', text: window.__cantWords || 'The photo is too dark.' }, { kind: 'line', text: 'Nothing is kept until you confirm.' }], tally: null }
    : summary(s, s.setup || {})) });
  const DISHES = ['Rice, dal and cabbage thoran', 'Rice, sambar and beans poriyal', 'Chapati, dal and mixed vegetables', 'Curd rice', 'Idli and sambar'];
  one('dish', (s, u) => (u.picks ? { view: [{ kind: 'line', text: 'Kept.' }], tally: Object.assign(span(s), { dishes: 1, first_right: u.picks[0] === DISHES[0] ? 1 : 0,
      in_top5: DISHES.includes(u.picks[0]) ? 1 : 0, corrected: u.picks[0] === DISHES[0] ? 0 : 1, named: 0, taps: u.taps || 0, asked: !!u.asked }) }
    : { view: [{ kind: 'line', text: 'Your own meals that look most like this photo.' }, { kind: 'checklist', items: DISHES.map((t, i) => ({ text: t, ok: i === 0 ? true : null })) }], tally: null }));
  const GUIDE = { veg_fruit: 42, cereals: 21, pulses_meat: 7, milk_curd: 25, fats: 5 }, WORD = { veg_fruit: 'Vegetables and fruit', cereals: 'Cereals and millets', pulses_meat: 'Pulses, egg, meat, fish', milk_curd: 'Milk and curd', fats: 'Nuts, seeds, fats, oils' };
  const split = (edits) => { const base = { veg_fruit: 25, cereals: 48, pulses_meat: 15, milk_curd: 8, fats: 4 }, set = Object.keys(edits || {});
    if (!set.length) return base; const g = set[set.length - 1], v = edits[g], rest = Object.keys(base).filter((k) => k !== g), sum = rest.reduce((a, k) => a + base[k], 0);
    const out = { [g]: v }; let left = 100 - v; rest.forEach((k, i) => { out[k] = i === rest.length - 1 ? left : Math.round(base[k] * (100 - v) / sum); left -= i === rest.length - 1 ? 0 : out[k]; }); return out; };
  one('plate', (s, u) => { const sh = split(u.edits); return { view: [{ kind: 'line', text: 'More rice, fewer vegetables and less curd than the guide\\u2019s day.' },
    ...Object.keys(GUIDE).map((g) => ({ kind: 'bar', n: sh[g], word: WORD[g], group: g, guide: GUIDE[g] }))],
    tally: u.saved ? Object.assign(span(s), sh, { edited: Object.keys(u.edits || {}).length > 0, unlisted: 0 }) : null }; });
  one('label', (s) => ({ view: [{ kind: 'line', text: 'Per 100 g and per serve, from the table\u2019s own header.' }, { kind: 'checklist',
    items: [{ text: 'Energy: 452 kcal per 100 g, 113 kcal per serve', ok: true, row: 'energy' }, { text: 'Protein: 6.5 g per 100 g, 1.6 g per serve', ok: true, row: 'protein' },
      { text: 'Total Sugars: 22 g per 100 g', ok: null, row: 'sugars' }, { text: 'Sodium: 310 mg per 100 g', ok: true, row: 'sodium' }],
    product: { per: 'g', serve: 25, per_100: { energy_kcal: 452, protein_g: 6.5, sugars_g: 22, sodium_mg: 310 }, per_serve: { energy_kcal: 113, protein_g: 1.6 },
      barcode: '8901234567893', best_before: null, basis: 'header' }, check: ['sugars'] }],
    tally: Object.assign(span(s), { fields_read: 4, fields_corrected: 0, per_serve: true, barcode: true, kept: false }) }));
  one('fridge', (s) => ({ view: [{ kind: 'line', text: 'Rice and onions are in your pantry already.' }, { kind: 'checklist', items: [{ text: 'Milk, toned, 500 ml', ok: null }],
    proposals: [{ name: 'Milk, toned, 500 ml', how: 'barcode', why: 'Barcode of a product you scanned \u00b7 best before 3 Dec', sure: true, best_before: '2026-12-03' },
      { name: 'Curd', how: 'seen', why: 'Seen: looks like a tub of curd', sure: true }, { name: 'Eggs', how: 'seen', why: 'Seen: looks like eggs', sure: true },
      { name: 'Toor dal', how: 'read', why: 'Read on the pack', sure: true }, { name: 'A green bottle', how: 'seen', why: 'Its label wasn\u2019t read: tick it to add it', sure: false },
      ...((s.setup && s.setup.receipts) || []).map((n) => ({ name: n, how: 'receipt', why: 'From your grocery receipt', sure: false }))] }],
    tally: Object.assign(span(s), { proposed: 6, ticked: 0, from_words: 1, from_codes: 1, from_objects: 3, from_receipts: 1 }) }));
  const BASKET = [['spinach', 'Spinach', 'veg_fruit'], ['banana', 'Bananas', 'veg_fruit'], ['atta', 'Atta, 5 kg', 'cereals'], ['moong dal', 'Moong dal', 'pulses_meat'], ['curd', 'Curd', 'milk_curd'], ['washing soap', 'Washing soap', null]];
  one('basket', (s, u) => { const ed = new Map((u.edits || []).map((e) => [e.key, e]));
    const its = BASKET.map(([key, name, group]) => { const e = ed.get(key) || {}; return { key, name, text: name, group: e.group || group || 'other', ticked: e.ticked !== false, ask: !group && !e.group, ok: group ? true : null,
      why: group ? 'Read on the pack' : 'Which group is it?' }; });
    const on = its.filter((x) => x.ticked), keys = ['veg_fruit', 'cereals', 'pulses_meat', 'milk_curd', 'fats', 'other'], sh = {};
    keys.forEach((k) => { sh[k] = on.length ? Math.round(100 * on.filter((x) => x.group === k).length / on.length) : 0; });
    const fix = 100 - keys.reduce((a, k) => a + sh[k], 0); if (on.length) sh[keys.find((k) => sh[k] > 0)] += fix;
    return { view: [...keys.map((k) => ({ kind: 'bar', n: sh[k], word: k === 'other' ? 'Other' : WORD[k] })), { kind: 'checklist', items: its }],
      tally: on.length ? Object.assign(span(s), sh, { items: on.length, corrected: ed.size, from_receipt: false }) : null }; });
  one('fill', (s) => ({ view: [{ kind: 'big', n: 450, word: 'ml left' }, { kind: 'bar', n: 60, word: 'Left' }, { kind: 'line', text: 'About 450 ml of 750 ml, give or take 50 ml.' }],
    tally: Object.assign(span(s), { container: 1, ml: 450, level: 60, logged: false, corrected: false, refused: false }) }));
  one('ripeness', (s, u) => ({ view: [{ kind: 'line', text: 'Ripe: eat in 1 to 2 days. Step 3 of 5.' }, { kind: 'big', n: 3, word: 'Steps: Ripe' }, { kind: 'big', n: 8, word: 'Dark spots' }],
    tally: Object.assign(span(s), { fruit: u.fruit || 'banana', stage: 'ripe', spots: 8, white_ref: !!u.white_box }) }));
  one('trim', (s, u) => (u.step === 'after' && s.before ? { view: [{ kind: 'line', text: 'Kept 68 % of the bunch.' }, { kind: 'big', n: 68, word: 'kept' }],
      tally: Object.assign(span(s), { before_area: 40, after_area: 27, kept: 68, before_g: null, after_g: null }) }
    : { view: [{ kind: 'line', text: 'Before: read. Now trim it and take the after photo.' }], tally: null }));
  one('browning', (s) => (s.n >= 2 ? { view: [{ kind: 'line', text: 'Light browning.' }, { kind: 'big', n: 2, word: 'Tenths: light' }], tally: Object.assign(span(s), { delta_e: 6.5, score: 20, minutes: 25, photos: 2 }) }
    : { view: [{ kind: 'line', text: 'First photo read.' }, { kind: 'big', n: 0, word: 'Tenths: fresh' }, { kind: 'tip', text: 'Check again later.' }], tally: null }));
  V.use({ id: 'jar', tasks: ['quality'], onResult: (r, s) => at(s, r), summary: (s) => ({ view: s && s.n >= 2 ? [{ kind: 'line', text: 'The label says: Toor Dal.', say: true, n: 1 }, { kind: 'bar', n: 80, word: 'How clearly' },
    { kind: 'line', text: 'Nothing is kept.' }] : [{ kind: 'tip', text: 'Hold the label up to the camera.' }], tally: null }) });
  window.__stills = [];
  window.__levels = [{ level: 0.05, sure: 0.2 }, { level: 0.93, sure: 0.9 }];
  const real = window.JarvisVision;
  window.JarvisVision = Object.freeze(Object.assign({}, real, {
    still: (ids, photo, o) => { window.__stills.push(JSON.parse(JSON.stringify({ ids, uses: o.uses, setup: o.setup === undefined ? null : o.setup }))); return real.still(ids, photo, o); },
    run: async (task, photo, o) => (task === 'measure' ? { ok: true, data: window.__levels.shift() || { level: 0.5, sure: 0.9 } }
      : task === 'embed' ? { ok: true, data: { v: 'A'.repeat(1708), dims: 1280, model: 'mobilenet_v2' } } : real.run(task, photo, o)),
  }));
}"""


class Kit:
    def __init__(self, c: Console) -> None:
        self.c, self.page = c, c.page
        self.reqs: list[tuple[str, str, str, bytes]] = []
        self.sent: list[tuple[str, str, Any]] = []  # writes: (method, path, body)
        self.meals: list[dict[str, Any]] = list(MEALS)
        self.results: list[dict[str, Any]] = [
            {
                "id": "ct_00000000000p",
                "use": "plate",
                "session": "cs_00000000000p",
                "who": "me",
                "kept_at": "2026-12-01T07:56:00Z",
                "tally": PLATE_TALLY,
            }
        ]
        self.containers: list[dict[str, Any]] = []
        self.ask_status = 200
        self.page.on("request", self._on)

    def _on(self, req: Any) -> None:
        try:
            body = req.post_data_buffer or b""
        except Exception:  # noqa: BLE001 - a body the browser can't hand over counts as binary
            body = b"\x89PNG?"
        self.reqs.append((req.method, req.url, req.headers.get("content-type", ""), body))

    def writes(self, path: str = "") -> list[tuple[str, str, Any]]:
        return [w for w in self.sent if path in w[1]]

    def _glasses(self) -> int:  # the glasses posted so far (this one included)
        return len([w for w in self.sent if w[0] == "POST" and w[1].endswith("/v1/kitchen/water")])

    def pictures(self) -> list[str]:
        return [
            f"{m} {u}"
            for m, u, _, b in self.reqs
            if any(k in b for k in wo.IMAGE_MARKS) or len(b) > 64 * 1024
        ]

    def _route(self, pattern: str, answers: dict[str, Any]) -> None:
        def handle(route: Any) -> None:
            req = route.request
            path = req.url.split("//", 1)[-1].split("/", 1)[-1]
            if req.method != "GET":
                try:
                    body: Any = json.loads(req.post_data or "null")
                except (ValueError, UnicodeDecodeError):
                    body = {
                        "bytes": len(req.post_data_buffer or b""),
                        "type": req.headers.get("content-type", ""),
                    }
                self.sent.append((req.method, "/" + path, body))
            got = answers.get(req.method)
            status, reply = got(req) if callable(got) else (200, got if got is not None else {})
            route.fulfill(status=status, json=reply)

        self.page.route(pattern, handle)

    def routes(self) -> None:
        r = self._route
        r("**/v1/coach/usecases", {"GET": USECASES})
        r(
            "**/v1/kitchen/meals?*",
            {
                "GET": lambda _: (
                    200,
                    {"sealed": True, "keep_days": 90, "meals": self.meals, "reference": REFERENCE},
                )
            },
        )
        r(
            "**/v1/kitchen/meals",
            {"POST": lambda req: (201, {"meal": self._meal(json.loads(req.post_data or "{}"))})},
        )
        r("**/v1/kitchen/meals/*", {"DELETE": {"deleted": True}})
        r("**/v1/kitchen/dishes", {"GET": {"pages": [{"page": 0, "dishes": [{"name": "Rice, dal and cabbage thoran", "link": "starter:dal_rice", "prints": [], "updated_at": ""}]}]},
                                   "PUT": {"dish": {"name": "x", "link": None, "prints": 1}}})  # fmt: skip
        r(
            "**/v1/kitchen/products",
            {
                "GET": lambda _: (
                    200,
                    {"sealed": True, "products": [], "containers": self.containers},
                ),
                "PUT": {"product": {"id": "pr_000000000001"}},
            },
        )
        r(
            "**/v1/kitchen/containers/*",
            {"PUT": lambda req: (200, {"container": self._container(req)})},
        )
        r("**/v1/kitchen/stock", {"GET": STOCK, "PUT": {"stock": STOCK["stock"]}})
        r(
            "**/v1/kitchen/proposals",
            {
                "GET": {
                    "proposals": [
                        {
                            "name": "Basmati rice, 1 kg",
                            "merchant": "a grocery app",
                            "day": "2026-11-30",
                        }
                    ]
                }
            },
        )
        r("**/v1/kitchen/ask?*", {"GET": lambda _: (self.ask_status, {"words": "About \u20b90.03 on the fast brain, inside your \u20b93,000 limit.", "rupees": "0.03", "token": "tk_0123456789abcdef"} if self.ask_status == 200 else {"error": "cant_look", "detail": "No-AI mode is on."}),
                                  "POST": {"names": ["Rice and sambar", "Lemon rice"], "words": ""}})  # fmt: skip
        r(
            "**/v1/coach/results?*",
            {"GET": lambda _: (200, {"sealed": True, "keep_days": 90, "results": self.results})},
        )
        r(
            "**/v1/coach/results",
            {"POST": lambda req: (201, {"kept": {"id": "ct_000000000001", "who": "me"}})},
        )
        r("**/v1/coach/results/*", {"DELETE": {"deleted": True}})
        # I1: the fill level's glasses into R8's water log, one a call, each with Undo
        r(
            "**/v1/kitchen/water",
            {"POST": lambda _: (201, {"undo": f"wu_{self._glasses() - 1:012x}"})},
        )
        r("**/v1/kitchen/water/*", {"DELETE": {"undone": True}})
        r("**/v1/helpers/kitchen", {"GET": KITCHEN_VIEW})
        r("**/v1/helpers/kitchen/pantry", {"POST": KITCHEN_VIEW})
        self.page.route(
            "**/static/console-coach-gasket.js",
            lambda route: route.fulfill(
                status=200, content_type="text/javascript", body=GASKET_MODULE
            ),
        )

    def _meal(self, body: dict[str, Any]) -> dict[str, Any]:
        d = dict(
            body["dishes"][0],
            values={
                "kcal": 650,
                "protein": 22,
                "fat": 15,
                "carbohydrate": 106,
                "fibre": 9,
                "sodium": 900,
            },
        )
        return {
            "id": "ml_00000000000d",
            "at": body["at"],
            "slot": body["slot"],
            "dishes": [d],
            "plate": None,
            "cooked_from": None,
        }

    def _container(self, req: Any) -> dict[str, Any]:
        body = json.loads(req.post_data or "{}")
        c = dict(body, slot=int(req.url.rsplit("/", 1)[-1]))
        self.containers.append(c)
        return c

    def kitchen(self, empty: bool = False) -> None:
        if empty:
            self.meals = []
        self.c.open()
        self.c.open_panel("camera")
        self.page.locator("#p-camera").get_by_role("tab", name="Kitchen").click()
        self.page.locator("#p-camera .r9-pick .hp-row").first.wait_for()
        self.page.evaluate(FAKES)

    def start(self, name: str) -> None:
        self.page.locator("#p-camera").get_by_role("button", name="Start " + name).click()

    def live(self) -> bool:
        return bool(self.page.evaluate("window.JarvisCamera.live()"))

    def text(self) -> str:
        return str(self.page.locator("#p-camera .r9-kit").inner_text())

    def snap(self) -> None:  # the camera is on: take the photo
        until(self.page, self.live, "the camera")
        self.page.locator("#p-camera .r9-video").wait_for()
        self.page.wait_for_timeout(300)
        self.page.locator("#p-camera").get_by_role("button", name="Take the photo").click()

    def back(self) -> None:  # the coach's head row's Back
        self.page.locator("#p-camera .r9-head .r9-back").click()
        self.page.locator("#p-camera .r9-pick").wait_for()

    def button(self, name: str, exact: bool = False) -> Any:
        return self.page.locator("#p-camera").get_by_role("button", name=name, exact=exact)


def kit(browser: Any, url: str, token: str, viewport: dict[str, int] = PHONE) -> Kit:
    c = Console(browser, url, token, viewport)
    c.page.add_init_script(wo.VOICE)
    install_mocks(c.page)
    k = Kit(c)
    k.routes()
    return k


# ---- Camera -> Kitchen: the tests ---------------------------------------------------------------------------------------
TABS_JS = """() => [...document.querySelectorAll('#p-camera .hp-tabs .hp-tab')].map((b) => { const r = b.getBoundingClientRect();
  return { t: b.textContent, top: Math.round(r.top), left: Math.round(r.left), right: Math.round(r.right), wide: b.scrollWidth <= b.clientWidth + 1 }; })"""


@pytest.mark.parametrize("vp", [PHONE, WIDE], ids=["phone", "wide"])
def test_the_eight_tabs_are_four_and_four_and_the_picker_starts_nothing(
    browser: Any, server_url: str, token: str, vp: dict[str, int]
) -> None:
    k = kit(browser, server_url, token, vp)
    try:
        k.kitchen(empty=True)
        tabs = k.page.evaluate(TABS_JS)
        assert [t["t"] for t in tabs] == [
            "Look",
            "Results",
            "Cameras",
            "Wardrobe",
            "Desk",
            "Workout",
            "Kitchen",
            "Care",  # R10 I0 (S7, docs/plans/r10-care.md D1): the eighth tab
        ]
        rows = sorted({t["top"] for t in tabs})
        assert (
            len(rows) == 2
            and [t["top"] for t in tabs].count(rows[0]) == 4
            and [t["top"] for t in tabs].count(rows[1]) == 4
        )
        assert all(t["wide"] for t in tabs)  # WARDROBE fits at 390 px
        assert k.page.locator("#p-camera .r9-pick button[data-coach]").count() == 11
        text = k.text()
        for words in ("Pictures stay on this device.", "Indian regional cuisines", "Log a meal", "Scan a label", "Fridge or pantry photo", "Basket mix",
                      "Live · spoken".upper(), "Fill level", "Ripeness", "Trim yield", "Browning", "Door seal check"):  # fmt: skip
            assert words.lower() in text.lower(), words
        assert (
            k.live() is False and k.sent == [] and k.c.errors == [] and k.c.csp_violations() == []
        )
    finally:
        k.c.close()


def test_log_a_meal_keeps_nothing_before_confirm_and_never_a_picture(
    browser: Any, server_url: str, token: str
) -> None:
    k = kit(browser, server_url, token)
    try:
        k.kitchen()
        until(
            k.page, lambda: "Today: 3 meals, about 1,180 kcal." in k.text(), "today's line"
        )  # asked only once the tab shows
        k.start("Log a meal")
        assert k.page.evaluate("document.getElementById('p-camera').classList.contains('r8-full')")
        k.snap()
        until(k.page, lambda: "IS THIS RIGHT?" in k.text().upper(), "the check")
        assert k.live() is False  # the camera stops with the photo taken
        still = k.page.evaluate("window.__stills")[0]
        assert (
            still["ids"] == ["quality"]
            and still["uses"] == ["dish"]
            and still["setup"]["library"]
            == [{"name": "Rice, dal and cabbage thoran", "prints": []}]
        )
        for words in (
            "Rice, dal and cabbage thoran",
            "Idli and sambar",
            "Looked at on this phone.",
            "The photo is dropped when you confirm.",
        ):
            assert words in k.text(), words
        k.page.wait_for_timeout(500)
        assert [w for w in k.sent if w[0] != "GET"] == []  # nothing kept before Confirm
        k.button("Confirm").click()
        until(k.page, lambda: "Kept: Rice, dal and cabbage thoran" in k.text(), "the kept card")
        meal = k.writes("/v1/kitchen/meals")[0]
        assert (
            meal[0] == "POST"
            and meal[2]["confirmed"] is True
            and meal[2]["dishes"] == [{"name": "Rice, dal and cabbage thoran", "portion": 1}]
        )
        learn = k.writes("/v1/kitchen/dishes")[0]
        assert (
            learn[0] == "PUT"
            and learn[2]["name"] == "Rice, dal and cabbage thoran"
            and len(learn[2]["print"]["v"]) == 1708
        )
        again = k.page.evaluate("window.__stills")[
            -1
        ]  # A's rule: the tally comes from his picks, on the same photo
        assert (
            again["setup"]["picks"] == ["Rice, dal and cabbage thoran"]
            and again["setup"]["asked"] is False
        )
        tally = k.writes("/v1/coach/results")[0][2]
        assert (
            tally["use"] == "dish"
            and tally["tally"]["first_right"] == 1
            and tally["tally"]["corrected"] == 0
            and tally["tally"]["taps"] <= 3
        )
        assert (
            "About 650 kcal" in k.text()
            and "US reference values (USDA FoodData Central)" in k.text()
        )
        assert k.pictures() == [] and k.c.errors == [] and k.c.csp_violations() == []
    finally:
        k.c.close()


def test_the_paid_check_shows_the_computed_price_first_and_sends_only_after_its_confirm(
    browser: Any, server_url: str, token: str
) -> None:
    k = kit(browser, server_url, token)
    try:
        k.kitchen()
        k.start("Log a meal")
        k.snap()
        ask = k.button("Ask Claude about this dish · about ₹0.03")
        ask.wait_for()
        assert "₹2" not in k.text()  # the mockup's placeholder never shows
        assert k.writes("/v1/kitchen/ask") == []
        ask.click()
        until(k.page, lambda: "SEND THIS PHOTO TO CLAUDE?" in k.text().upper(), "the confirm card")
        assert (
            "About ₹0.03, counted in Vitals like any reply." in k.text()
            and "It is not kept." in k.text()
        )
        k.page.wait_for_timeout(400)
        assert k.writes("/v1/kitchen/ask") == []  # the price card first: nothing sent yet
        # I1: through R7's one picture door, so the card shows its count and the send is counted
        assert "Pictures sent from this device today: 0" in k.text()
        k.button("Send once · about ₹0.03").click()
        until(k.page, lambda: len(k.writes("/v1/kitchen/ask")) == 1, "the one send")
        assert k.page.evaluate("window.JarvisMobile.parts.send.sentToday()") == 1
        sent = [r for r in k.reqs if r[0] == "POST" and "/v1/kitchen/ask" in r[1]][0]
        assert (
            "token=tk_0123456789abcdef" in sent[1]
            and "kind=dish" in sent[1]
            and sent[2] == "image/jpeg"
        )
        assert sent[3][:3] == b"\xff\xd8\xff" and len(sent[3]) <= 1024 * 1024
        until(k.page, lambda: "Rice and sambar" in k.text(), "the suggestion")
        assert (
            "Suggested by Claude" in k.text() and k.writes("/v1/kitchen/meals") == []
        )  # a suggestion he confirms
        k.button("Confirm").click()
        until(k.page, lambda: len(k.writes("/v1/coach/results")) == 1, "the tally")
        assert k.writes("/v1/kitchen/meals")[0][2]["dishes"][0]["name"] == "Rice and sambar"
        assert k.writes("/v1/coach/results")[0][2]["tally"]["asked"] is True
        assert [p for p in k.pictures() if "/v1/kitchen/ask" not in p] == [] and k.c.errors == []
    finally:
        k.c.close()


def test_the_paid_check_is_not_offered_when_the_server_refuses(
    browser: Any, server_url: str, token: str
) -> None:
    k = kit(browser, server_url, token)
    k.ask_status = 409
    try:
        k.kitchen()
        k.start("Log a meal")
        k.snap()
        until(k.page, lambda: "No-AI mode is on." in k.text(), "the refusal in its own words")
        assert k.button("Ask Claude about this dish", exact=False).count() == 0
    finally:
        k.c.close()


@pytest.mark.parametrize(("coach", "cant", "words"), [
    ("Scan a label", "label", "I can’t read this label: too much glare. Retake or type it."),
    ("Log a meal", "dish", "The photo is too dark, and half the plate is outside it."),
])  # fmt: skip
def test_cant_read_says_why_offers_the_ways_on_and_keeps_nothing(
    browser: Any, server_url: str, token: str, coach: str, cant: str, words: str
) -> None:
    k = kit(browser, server_url, token)
    try:
        k.kitchen()
        k.page.evaluate(
            f"window.__cant = {json.dumps(cant)}; window.__cantWords = {json.dumps(words)}"
        )
        k.start(coach)
        k.snap()
        until(k.page, lambda: "CAN’T READ THIS ONE" in k.text().upper(), "the can't-read card")
        assert words in k.text() and "Nothing was kept from this photo." in k.text()
        assert (
            k.button("Retake", exact=True).count() == 1 and k.button("Choose a photo").count() == 1
        )
        if cant == "dish":
            k.button("Ask Claude about this dish · about ₹0.03").wait_for()  # offered, never pushed
        k.page.evaluate("window.__cant = ''")
        k.button("Retake", exact=True).click()
        k.snap()
        until(k.page, lambda: "IS THIS RIGHT?" in k.text().upper(), "the check after a retake")
        assert [w for w in k.sent if w[0] != "GET"] == [] and k.pictures() == []
    finally:
        k.c.close()


def test_label_pantry_basket_and_plate_keep_only_on_their_tap(
    browser: Any, server_url: str, token: str
) -> None:
    k = kit(browser, server_url, token)
    try:
        k.kitchen()
        k.start("Scan a label")
        k.snap()
        until(k.page, lambda: "Energy: 452 kcal per 100 g" in k.text(), "the label's fields")
        assert "CHECK THIS ONE" in k.text().upper() and "BARCODE 8901234567893" in k.text().upper()
        k.button("Edit Energy").click()
        k.page.get_by_label("Energy, per 100 g").fill("450")
        k.page.get_by_label("Its name").fill("Butter cookies")
        assert [w for w in k.sent if w[0] != "GET"] == []
        k.button("Confirm").click()
        until(k.page, lambda: "Kept: Butter cookies." in k.text(), "the product kept")
        product = k.writes("/v1/kitchen/products")[0][2]
        assert (
            product["name"] == "Butter cookies"
            and product["barcode"] == "8901234567893"
            and product["per_100"]["energy_kcal"] == 450
        )
        assert (
            product["per_serve"] == {"energy_kcal": 113, "protein_g": 1.6}
            and product["per"] == "g"
            and product["serve"] == 25
        )
        assert k.writes("/v1/coach/results")[0][2]["tally"]["fields_corrected"] == 1
        k.back()
        k.start("Fridge or pantry photo")
        k.snap()
        until(k.page, lambda: "Add 4 to the pantry".upper() in k.text().upper(), "the proposals")
        assert "Basmati rice, 1 kg" in k.text() and "RECEIPT" in k.text().upper()
        assert k.page.evaluate("window.__stills")[-1]["setup"]["receipts"] == ["Basmati rice, 1 kg"]
        assert [
            w for w in k.sent if "/pantry" in w[1]
        ] == []  # nothing added before his tick and Add
        k.page.locator("#p-camera .vopt", has_text="Curd").locator("input").uncheck()
        k.button("Add 3 to the pantry").click()
        until(k.page, lambda: "Added 3 to your pantry." in k.text(), "the add")
        added = k.writes("/v1/helpers/kitchen/pantry")[0][2]["add"]
        assert added == ["Milk, toned, 500 ml", "Eggs", "Toor dal"]
        assert k.writes("/v1/kitchen/stock")[0][2] == {
            "name": "Milk, toned, 500 ml",
            "best_before": "2026-12-03",
        }
        fridge = [w for w in k.writes("/v1/coach/results") if w[2]["use"] == "fridge"][0][2][
            "tally"
        ]
        assert (
            fridge["ticked"] == 3
            and fridge["from_codes"] == 1
            and fridge["proposed"] == 6
            and fridge["from_receipts"] == 1
        )
        k.back()
        k.start("Basket mix")
        k.snap()
        until(k.page, lambda: "Washing soap" in k.text(), "the basket")
        k.page.get_by_label("Food group of Washing soap").select_option("fats")
        k.button("Save", exact=True).click()
        until(
            k.page,
            lambda: any(w[2]["use"] == "basket" for w in k.writes("/v1/coach/results")),
            "the basket kept",
        )
        basket = [w for w in k.writes("/v1/coach/results") if w[2]["use"] == "basket"][0][2][
            "tally"
        ]
        assert k.page.evaluate("window.__stills")[-1]["setup"]["edits"] == [
            {"key": "washing soap", "group": "fats"}
        ]
        assert (
            basket["corrected"] == 1
            and basket["other"] == 0
            and sum(
                basket[g]
                for g in ("veg_fruit", "cereals", "pulses_meat", "milk_curd", "fats", "other")
            )
            == 100
        )
        k.back()
        k.start("Plate check")
        k.snap()
        until(k.page, lambda: "PLATE BALANCE" in k.text().upper(), "the plate")
        assert (
            "guide 42 %" in k.text()
            and "ICMR-National Institute of Nutrition" in k.text()
            and "never medical advice" in k.text()
        )
        k.page.locator("#p-camera input.vrange").first.fill("40")
        k.button("Save", exact=True).click()
        until(
            k.page,
            lambda: any(w[2]["use"] == "plate" for w in k.writes("/v1/coach/results")),
            "the plate kept",
        )
        plate = [w for w in k.writes("/v1/coach/results") if w[2]["use"] == "plate"][0][2]["tally"]
        assert (
            plate["edited"] is True
            and plate["veg_fruit"] == 40
            and sum(plate[g] for g in ("veg_fruit", "cereals", "pulses_meat", "milk_curd", "fats"))
            == 100
        )
        assert k.pictures() == [] and k.c.errors == [] and k.c.csp_violations() == []
    finally:
        k.c.close()


def test_the_measure_coaches_keep_only_numbers_on_their_tap(
    browser: Any, server_url: str, token: str
) -> None:
    k = kit(browser, server_url, token)
    try:
        k.kitchen()
        k.start("Fill level")
        until(k.page, lambda: "SET UP A BOTTLE" in k.text().upper(), "the set-up")
        k.button("Take the empty photo").click()
        k.snap()
        until(k.page, lambda: "Done. It reads as empty." in k.text(), "the empty line")
        k.button("Take the full photo").click()
        k.snap()
        until(k.page, lambda: "Done. The line was found at 93 %" in k.text(), "the full line")
        k.page.get_by_label("Holds (ml)").fill("750")
        k.page.get_by_label("Its name").fill("Blue-cap bottle")
        assert [w for w in k.sent if w[0] != "GET"] == []
        k.button("Save this bottle").click()
        until(k.page, lambda: len(k.writes("/v1/kitchen/containers/1")) == 1, "the bottle")
        c = k.writes("/v1/kitchen/containers/1")[0][2]
        assert c == {
            "name": "Blue-cap bottle",
            "ml": 750,
            "box": {"x": 0.2, "y": 0.08, "w": 0.6, "h": 0.84},
            "empty": 0,
            "full": 0.93,
        }
        k.button("Another").click()
        k.button("Read Blue-cap bottle").click()
        k.snap()
        until(k.page, lambda: "of 750 ml" in k.text(), "the reading")
        assert k.page.evaluate("window.__stills").pop()["setup"]["container"] == {
            "slot": 1,
            "ml": 750,
            "empty": 0,
            "full": 0.93,
        }
        k.page.get_by_label("Or type the amount (ml): yours wins").fill("420")
        k.button("Save", exact=True).click()
        until(
            k.page,
            lambda: any(w[2]["use"] == "fill" for w in k.writes("/v1/coach/results")),
            "the fill kept",
        )
        fill = [w for w in k.writes("/v1/coach/results") if w[2]["use"] == "fill"][0][2]["tally"]
        assert fill["ml"] == 420 and fill["corrected"] is True and fill["container"] == 1
        k.back()
        k.start("Ripeness")
        k.page.locator("#p-camera label.seg-opt", has_text="Mango").click()
        k.snap()
        k.button("Skip").click()
        until(k.page, lambda: "Colour only: taste may differ." in k.text(), "the ripeness")
        assert k.page.evaluate("window.__stills").pop()["setup"]["fruit"] == "mango"
        k.button("Save", exact=True).click()
        until(
            k.page,
            lambda: any(w[2]["use"] == "ripeness" for w in k.writes("/v1/coach/results")),
            "the ripeness kept",
        )
        k.back()
        k.start("Trim yield")
        k.button("Take the before photo").click()
        k.snap()
        k.button("Take the after photo").click()
        k.snap()
        until(k.page, lambda: "Kept 68 % of the bunch." in k.text(), "the trim")
        assert [x["setup"]["step"] for x in k.page.evaluate("window.__stills")[-2:]] == [
            "before",
            "after",
        ]
        k.page.get_by_label("Before (g), optional").fill("250")
        k.page.get_by_label("After (g), optional").fill("160")
        assert "By weight: kept 64 %." in k.text()
        k.button("Save", exact=True).click()
        until(
            k.page,
            lambda: any(w[2]["use"] == "trim" for w in k.writes("/v1/coach/results")),
            "the trim kept",
        )
        trim = [w for w in k.writes("/v1/coach/results") if w[2]["use"] == "trim"][0][2]["tally"]
        assert trim["before_g"] == 250 and trim["after_g"] == 160
        k.back()
        k.start("Browning")
        k.button("Take the photo").click()
        k.snap()
        until(k.page, lambda: "First photo read." in k.text(), "the first colour")
        k.button("Check again").click()
        k.snap()
        until(k.page, lambda: "2 of 10" in k.text(), "the score")
        assert "Fresh cut".upper() in k.text().upper()
        k.button("Save", exact=True).click()
        until(
            k.page,
            lambda: any(w[2]["use"] == "browning" for w in k.writes("/v1/coach/results")),
            "the browning kept",
        )
        k.back()
        k.start("Door seal check")
        until(k.page, lambda: "Close the door on a sheet of paper" in k.text(), "the seal test")
        for side, pick in (
            ("Top", "Firm"),
            ("Bottom", "Loose"),
            ("Hinge side", "Falls"),
            ("Handle side", "Firm"),
        ):
            k.page.locator(
                f"#p-camera .seg[aria-label='{side}'] label.seg-opt", has_text=pick
            ).click()
        k.button("Save the check").click()
        until(k.page, lambda: "a technician should look" in k.text(), "the technician line")
        seal = [w for w in k.writes("/v1/coach/results") if w[2]["use"] == "gasket"][0][2]["tally"]
        assert {s: seal[s] for s in ("top", "bottom", "hinge", "handle")} == {
            "top": "firm",
            "bottom": "loose",
            "hinge": "falls",
            "handle": "firm",
        } and seal["technician"] is True
        assert k.pictures() == [] and k.c.errors == [] and k.c.csp_violations() == []
    finally:
        k.c.close()


BOTTLE = {"slot": 1, "name": "Blue-cap bottle", "ml": 750, "box": {"x": 0.2, "y": 0.08, "w": 0.6, "h": 0.84}, "empty": 0, "full": 0.93}  # fmt: skip


def test_the_fill_levels_drink_goes_to_the_water_count_on_his_tick_with_undo(
    browser: Any, server_url: str, token: str
) -> None:
    """I1 (C's note 4, row 250): a second reading of the same bottle offers the drink since the
    first as glasses; only his tick adds them (one POST a glass), the reading's tally says
    `logged`, and Undo takes them off again (one DELETE a glass)."""
    k = kit(browser, server_url, token)
    k.containers = [dict(BOTTLE)]
    try:
        k.kitchen()
        k.start("Fill level")
        k.button("Read Blue-cap bottle").click()
        k.snap()
        until(k.page, lambda: "of 750 ml" in k.text(), "the first reading")
        assert "to my water count" not in k.text()  # no reading before this one: nothing to add
        k.page.get_by_label("Or type the amount (ml): yours wins").fill("750")
        k.button("Save", exact=True).click()
        until(k.page, lambda: "Kept: about 750 ml" in k.text(), "the first kept")
        k.button("Another").click()
        k.snap()
        until(k.page, lambda: "of 750 ml" in k.text(), "the second reading")
        tick = k.page.get_by_label("Add about 1 glass to my water count")  # 750 - 450 ml: 1 glass
        tick.wait_for()
        assert k.writes("/v1/kitchen/water") == []  # nothing before his tick and Save
        tick.check()
        k.button("Save", exact=True).click()
        until(k.page, lambda: "Added 1 glass to your water count." in k.text(), "the glass")
        assert [w[0] for w in k.writes("/v1/kitchen/water")] == ["POST"]
        fills = [w[2]["tally"] for w in k.writes("/v1/coach/results") if w[2]["use"] == "fill"]
        assert [t["logged"] for t in fills] == [False, True] and fills[1]["ml"] == 450
        k.page.get_by_role("button", name="Undo: take the 1 glass off your water count").click()
        until(k.page, lambda: "Taken off your water count again." in k.text(), "the undo")
        assert [w[:2] for w in k.writes("/v1/kitchen/water/")] == [
            ("DELETE", "/v1/kitchen/water/wu_000000000000")
        ]
        assert k.c.errors == [] and k.pictures() == []
    finally:
        k.c.close()


def test_jarvis_log_my_meal_opens_the_kitchen_and_never_the_camera(
    browser: Any, server_url: str, token: str
) -> None:
    """I1 (plan section 5): the spoken words open Camera -> Kitchen with Log a meal's Start
    focused; the camera starts only from his tap."""
    k = kit(browser, server_url, token)
    try:
        k.c.open()
        got = k.page.evaluate(
            "() => window.JarvisVoiceCommands.handle('Jarvis, log my meal', {source: 'voice', state: 'listening'})"
        )
        assert got["handled"] is True and got["id"] == "kitchen.meal"
        assert "the camera starts only then" in got["result"]["say"]
        k.page.locator("#p-camera .r9-pick").wait_for()
        until(
            k.page,
            lambda: (
                k.page.evaluate("document.activeElement && document.activeElement.dataset.coach")
                == "dish"
            ),
            "Start focused",
        )
        assert not k.live() and k.writes() == []
        typed = k.page.evaluate(
            "() => window.JarvisVoiceCommands.handle('log my meal', {source: 'chat', state: 'listening'})"
        )
        assert typed["handled"] is False  # only spoken words are routed (R5 D12)
        assert k.c.errors == []
    finally:
        k.c.close()


def test_the_jar_says_the_labels_words_aloud_and_keeps_nothing(
    browser: Any, server_url: str, token: str
) -> None:
    k = kit(browser, server_url, token)
    try:
        k.kitchen()
        k.start("What’s in this jar?")
        until(
            k.page,
            lambda: "The label says: Toor Dal." in k.page.evaluate("window.__said"),
            "the spoken words",
            20,
        )
        assert (
            "The label says: Toor Dal." in k.text()
            and k.page.evaluate("window.__said").count("The label says: Toor Dal.") == 1
        )
        k.button("Stop looking").click()
        until(k.page, lambda: not k.live(), "the camera off")
        assert (
            "Stopped. Nothing was kept." in k.text()
            and [w for w in k.sent if w[0] != "GET"] == []
            and k.pictures() == []
        )
    finally:
        k.c.close()


# ---- Helpers -> Kitchen ------------------------------------------------------------------------------------------------
def helpers_kitchen(k: Kit) -> None:
    k.c.open()
    k.c.open_panel("helpers")
    k.page.locator("#p-helpers").get_by_role("tab", name="Kitchen").click()
    k.page.locator("#r9-meals").wait_for()


def test_helpers_kitchen_shows_meals_the_plate_and_the_pantrys_markers(
    browser: Any, server_url: str, token: str
) -> None:
    k = kit(browser, server_url, token)
    try:
        helpers_kitchen(k)
        text = k.page.locator("#p-helpers .hp-kitchen").inner_text()
        for words in ("Idli and sambar", "Rice, dal and cabbage thoran", "About 650 kcal", "US reference values (USDA FoodData Central)",
                      "No targets: this shows what you ate, not what you should.", "guide 42 %", "ICMR-National Institute of Nutrition",
                      "2 running low", "1 to use soon", "Use soon · best before 3 Dec", "Running low"):  # fmt: skip
            assert words.lower() in text.lower(), words
        assert "1,180" in text
        k.page.locator("#p-helpers").get_by_role("button", name="Log a meal").click()
        until(
            k.page,
            lambda: k.page.evaluate("!document.getElementById('p-camera').hidden"),
            "the Camera panel",
        )
        assert (
            k.page.locator("#camt-kitchen").get_attribute("aria-selected") == "true"
            and k.live() is False
        )
        assert k.c.errors == [] and k.c.csp_violations() == []
    finally:
        k.c.close()


# ---- the visual gate and the screenshots ---------------------------------------------------------------------------------
SHOT_STATES = ("picker", "taking", "check", "ask", "cant", "plate", "label", "fridge", "basket", "fill-set", "fill-read", "ripe", "trim", "brown",
               "seal", "jar", "helpers", "pantry")  # fmt: skip


def _to_state(k: Kit, state: str) -> str:  # -> the selector to check
    pane = "#p-camera .hp-pane:not([hidden])"
    if state in ("helpers", "pantry"):
        helpers_kitchen(k)
        if state == "pantry":
            k.page.locator(
                "#p-helpers .hp-kitchen .hp-sec", has_text="Pantry"
            ).first.scroll_into_view_if_needed()
        return "#p-helpers .hp-pane:not([hidden])"
    k.kitchen(empty=state == "picker")
    if state == "picker":
        return pane
    name = {"taking": "Log a meal", "check": "Log a meal", "ask": "Log a meal", "cant": "Log a meal", "plate": "Plate check", "label": "Scan a label",
            "fridge": "Fridge or pantry photo", "basket": "Basket mix", "fill-set": "Fill level", "fill-read": "Fill level", "ripe": "Ripeness", "trim": "Trim yield",
            "brown": "Browning", "seal": "Door seal check", "jar": "What’s in this jar?"}[state]  # fmt: skip
    if state == "cant":
        k.page.evaluate(
            "window.__cant = 'dish'; window.__cantWords = 'The photo is too dark, and half the plate is outside it.'"
        )
    if state == "fill-read":
        k.containers.append(
            {
                "slot": 1,
                "name": "Blue-cap bottle",
                "ml": 750,
                "box": {"x": 0.2, "y": 0.08, "w": 0.6, "h": 0.84},
                "empty": 0.05,
                "full": 0.93,
            }
        )
    k.start(name)
    if state == "taking":
        until(k.page, k.live, "the camera")
        k.page.locator("#p-camera .r9-video").wait_for()
    elif state in ("check", "ask", "cant", "plate", "label", "fridge", "basket"):
        k.snap()
        until(k.page, lambda: k.page.locator("#p-camera .r9-body .vt-card").count() > 0, "the card")
        if state == "ask":
            k.button("Ask Claude about this dish · about ₹0.03").click()
            k.page.locator("#p-camera [role='alertdialog']").wait_for()
    elif state == "fill-set":
        until(k.page, lambda: "SET UP A BOTTLE" in k.text().upper(), "the set-up")
    elif state == "fill-read":
        k.button("Read Blue-cap bottle").click()
        k.snap()
        until(k.page, lambda: "of 750 ml" in k.text(), "the reading")
    elif state == "ripe":
        k.snap()
        k.button("Skip").click()
        until(k.page, lambda: "Colour only" in k.text(), "the ripeness")
    elif state == "trim":
        for b in ("Take the before photo", "Take the after photo"):
            k.button(b).click()
            k.snap()
        until(k.page, lambda: "Kept 68 %" in k.text(), "the trim")
    elif state == "brown":
        k.button("Take the photo").click()
        k.snap()
        k.button("Check again").click()
        k.snap()
        until(k.page, lambda: "2 of 10" in k.text(), "the score")
    elif state == "seal":
        until(k.page, lambda: "Close the door" in k.text(), "the seal")
    elif state == "jar":
        until(k.page, lambda: "Toor Dal" in k.text(), "the words")
    return pane


@pytest.mark.parametrize("surface", ["night", "day"])
@pytest.mark.parametrize("vp", [PHONE, WIDE], ids=["phone", "wide"])
@pytest.mark.parametrize("state", SHOT_STATES)
def test_every_new_screen_passes_the_visual_gate(
    browser: Any, server_url: str, token: str, state: str, vp: dict[str, int], surface: str
) -> None:
    size = "phone" if vp is PHONE else "wide"
    k = kit(browser, server_url, token, vp)
    try:
        if surface == "day":
            k.c.open()
            k.c.choose_day()
        sel = _to_state(k, state)
        if (
            surface == "day"
            and k.page.evaluate("document.documentElement.dataset.surface") != "day"
        ):
            k.c.choose_day()
        k.page.evaluate(FINISH_ANIMATIONS_JS)
        _assert_clean(
            k.page.evaluate(DOM_CHECKS_JS, sel),
            k.page.evaluate(NAMELESS_JS, sel),
            k.page.evaluate(WRAP_JS, sel),
            size,
            f"kitchen {state} {size} {surface}",
        )
        shots = os.environ.get("JARVIS_SHOTS_DIR", "")
        if shots:
            Path(shots).mkdir(parents=True, exist_ok=True)
            k.page.screenshot(path=str(Path(shots) / f"kitchen-{state}-{size}-{surface}.png"))
        assert k.c.errors == [] and k.c.csp_violations() == []
    finally:
        k.c.close()
