# tests/browser/test_r10_care_pane.py -- R10 builder D (docs/plans/r10-care.md v10.0.2 sections 4.3, 6, 7.2 row D, 9; D1
# the approved mockups r10-mockups @ 6c49f5d (screens 1-4) and r10-mockups-b @ fc8f489 (screens 5-8)) in a real Chromium
# with its fake camera:
#   - Camera -> Care is the eighth tab, the tabs laid 4 + 4 at 390 px and 1920 px; Care's home starts nothing; ?do=care
#     opens Care and never the camera
#   - a check keeps NOTHING before Confirm and no picture ever leaves (every request's bytes read)
#   - skin asks the passkey first every time it opens (for "Me" too) and every skin request carries its view token
#   - every state of section 9 (the 8 screens' 56 states; v10.0.1 adds a reading's question) passes the visual gate (ui_checks.DOM_CHECKS_JS and the audit's
#     own probes, tests/browser/test_ui_audit.py) at 390 x 844 and 1920 x 1080, Night and Day; with JARVIS_SHOTS_DIR set,
#     each is saved there as a PNG (builder D's, looked at against the mockups: /home/claude/notes/r10/screens-d/)
# The use cases are stand-ins in the page (A, B and C build the real ones in parallel; the I1 join wires them and runs the
# smoke run): JarvisVision is wrapped so still() records and tally() answers each state, and run() answers R13's face and
# objects (the blur) and measure; JarvisPasskey is a stand-in that records each proof asked; the tilt rule (B's) is
# served as a small stand-in module. Route callbacks never call page.evaluate; every route is unrouted before a page closes.
# ruff: noqa: E501 -- JavaScript strings
from __future__ import annotations

import json
import os
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
import test_r81_workout_pane as wo
from test_console import PHONE, Console
from test_ui_audit import NAMELESS_JS, WRAP_JS, _problems
from ui_checks import DOM_CHECKS_JS, FINISH_ANIMATIONS_JS, install_mocks

pytestmark = pytest.mark.browser
browser = wo.browser  # the module's Chromium with the fake camera (one per file)
WIDE = {"width": 1920, "height": 1080}
until = wo.until
NOW = datetime.now(UTC)
AMMA, ACHAN, ANU = "cp_0000000000a1", "cp_0000000000a2", "cp_0000000000a3"
LOOKS = [{"look": w, "bands": [[60.0, 8.0, 12.0]] * 4} for w in ("off", "on")]
SIGS = [
    {"part": p, "shares": [0.1] * 13, "lab": [60.0, 8.0, 12.0]}
    for p in ("cup", "mask", "tubing", "compressor")
]


def _person(pid: str, name: str, age: str = "adult", **kw: Any) -> dict[str, Any]:
    child = age != "adult"
    p = {"id": pid, "name": name, "relation": "family", "age_group": age, "child": child, "given_by": "parent_guardian" if child else "self",
         "consent_version": "cc1", "consent_at": (NOW - timedelta(days=kw.pop("days", 320))).isoformat(), "face": None, "clinician": None,
         "references": {"parts": [], "mask": []}}  # fmt: skip
    p.update(kw)
    return p


def _people() -> list[dict[str, Any]]:
    return [
        _person(
            AMMA,
            "Amma",
            clinician={"bed_from": 30, "bed_to": 45},
            references={"parts": SIGS, "mask": LOOKS},
        ),
        _person(ACHAN, "Achan"),
        _person(ANU, "Anu", "baby_3_6m", days=60),
    ]


URGENT = "The NHS (High temperature (fever) in children, 2024) says a baby this age with this temperature needs urgent medical advice. Talk to your doctor now."
SOURCES = [
    {"use": "thermo", "ages": "baby_under_3m", "from_c10": "380", "urgent": "yes", "line": URGENT},
    {"use": "thermo", "ages": "baby_3_6m", "from_c10": "390", "urgent": "yes", "line": URGENT},
    {"use": "thermo", "ages": "adult", "from_c10": "380", "urgent": "no", "line": "38 °C or above: a high temperature (by NHS, High temperature (fever) in adults, 2026)."},
    {"use": "thermo", "ages": "child baby_3_6m baby_under_3m", "from_c10": "380", "urgent": "no", "line": "38 °C or more: a high temperature (by NHS, High temperature (fever) in children, 2024)."},
    {"use": "fall-survey", "id": "rugs", "rooms": "all", "question": "Do you have throw rugs on the floor?", "tip": "Remove the rugs, or use double-sided tape or a non-slip backing so the rugs won’t slip."},
    {"use": "fall-survey", "id": "floor", "rooms": "all", "question": "Are there papers, shoes, books, or other objects on the floor?", "tip": "Pick up things that are on the floor. Always keep objects off the floor."},
    {"use": "fall-survey", "id": "cords", "rooms": "all", "question": "Do you have to walk over or around wires or cords (like lamp, telephone, or extension cords)?", "tip": "Coil or tape cords and wires next to the wall so you can’t trip over them. If needed, have an electrician put in another outlet."},
    {"use": "fall-survey", "id": "lamp", "rooms": "bedroom", "question": "Is the light near the bed hard to reach?", "tip": "Place a lamp close to the bed where it’s easy to reach."},
    {"use": "fall-survey", "id": "night", "rooms": "bedroom", "question": "Is the path from your bed to the bathroom dark?", "tip": "Put in a nightlight so you can see where you’re walking. Some nightlights go on by themselves after dark."},
]  # fmt: skip


def _at(days: float, hour: int = 20) -> str:
    return (
        (NOW - timedelta(days=days))
        .replace(hour=hour - 5, minute=40, second=0, microsecond=0)
        .isoformat()
    )


def _readings() -> list[dict[str, Any]]:
    temps = [368, 370, 374, 379, 384, 378, 373, 370, 369, 372]
    rows = [{"id": f"cr_00000000001{i}", "at": _at(9 - i), "use": "thermo", "who": AMMA,
             "tally": {"started_at": 1, "ended_at": 2, "temp_c10": t, "unit": "C", "read": "camera", "corrected": False, "score": 92}} for i, t in enumerate(temps)]  # fmt: skip
    rows += [
        {"id": "cr_000000000021", "at": _at(0, 18), "use": "nebuliser", "who": AMMA, "tally": {"parts_seen": 3, "parts_ticked": 1, "joins": 3, "mask": "covers", "mode": "live"}},
        {"id": "cr_000000000022", "at": _at(1), "use": "bed-incline", "who": AMMA, "tally": {"angle_d10": 320, "way": "sensor", "zeroed": True, "inside": "yes"}},
        {"id": "cr_000000000023", "at": _at(5, 11), "use": "fall-survey", "who": AMMA, "tally": {"room": "bedroom", "seen": {"furniture": 1, "floor": 1, "pet": 0, "dim": False}, "said_not": 1, "ticks": ["rugs", "cords", "night", "lamp"], "photos": 1}},
    ]  # fmt: skip
    return rows


SKIN = [{"id": f"sk_00000000000{i}", "at": _at(d, 10), "who": ACHAN, "tally": {"reach_d10": r, "change_d10": c, "white": True, "reviewer": w, "matches": m}}
        for i, (d, r, c, w, m) in enumerate([(0, [14, 19, 16, 12, 10, 10, 11, 13], 68, "nurse", True), (7, [13, 16, 14, 11, 10, 10, 10, 12], 51, "person", True),
                                              (14, [12, 15, 14, 11, 10, 10, 10, 11], 49, "nurse", False), (21, [11, 13, 12, 10, 10, 10, 10, 10], 32, "owner", True)])]  # fmt: skip
TILT = """export const SAMPLE_S = 2; export const STILL_SPREAD = 0.3; export const NOT_BUILT = '';
const tenths = (r) => Math.round(r * 1800 / Math.PI), len = (g) => Math.hypot(g.x, g.y, g.z);
export function gravityOf(s) { if (!s || !s.length) return null; const g = s[s.length - 1]; return { x: g.x, y: g.y, z: g.z }; }
export function angleOf(s) { const g = gravityOf(s); return g ? tenths(Math.acos(Math.abs(g.z) / len(g))) : null; }
export function between(zero, back) { if (!zero || !back) return null; return tenths(Math.acos(Math.max(-1, Math.min(1, (zero.x * back.x + zero.y * back.y + zero.z * back.z) / (len(zero) * len(back)))))); }"""
# R10 review: I1 phase 3 hands B's rule the two gravity readings (gravityOf, then between of the two vectors), as the real
# console-coach-tilt.js takes them; this stand-in kept the angles and every sensor measurement stopped at "zeroed"
FAKES = """async () => {
  const W = window, real = W.JarvisVision, C = W.__care = { thermo: 'confirm', mask: 'covers', pose: 'in', slow: 0, survey: 'three', sleep: 'usable', incline: 480, reach: null, blur: 'ok' };
  W.__stills = []; W.__runs = []; W.__proves = [];
  const T = (o) => Object.assign({ started_at: 1764768900, ended_at: 1764768960 }, o), last = {};
  const THERMO = { confirm: [378, []], kept: [384, []], baby: [392, []],
    unread: [0, [{ kind: 'tip', text: 'I can\\u2019t read that screen. Please type the number, or hold it steady and retake.' }, { kind: 'line', text: 'A lamp\\u2019s glare covers the screen.' }]],
    letters: [0, [{ kind: 'tip', text: 'The screen shows letters, not a number. Measure again, then retake.' }, { kind: 'line', text: 'It shows \\u201cLo\\u201d.' }]],
    implausible: [0, [{ kind: 'tip', text: 'That doesn\\u2019t look like a body temperature. Check the screen, then retake or type it.' }, { kind: 'line', text: 'It shows 25.4 \\u00b0C, the room\\u2019s air, not a body.' }]] };
  const FINDS = [{ text: 'Furniture in the way', why: 'A chair covers part of the path.', x: 0.415, y: 0.66 }, { text: 'Something on the floor', why: 'A bag on the floor, by the bed.', x: 0.55, y: 0.8 },
    { text: 'A pet in the way', why: 'A cat on the path.', x: 0.43, y: 0.86 }];
  const NEB = { cup: 'The cup', mask: 'The mask (or mouthpiece)', tubing: 'The tubing', compressor: 'The compressor' }; // C's partsList words
  const tallies = {
    'thermo': () => { const [c, view] = THERMO[C.thermo]; return c ? { view, tally: T({ temp_c10: c, unit: 'C', read: 'camera', corrected: false, score: 93 }) } : { view, tally: null }; },
    'fall-survey': (s) => ({ view: [{ kind: 'checklist', items: FINDS.slice(0, C.survey === 'three' ? 3 : 1).map((f) => Object.assign({ ok: null }, f)) }],
      tally: T({ room: s.room || 'bedroom', seen: { furniture: 1, floor: 1, pet: C.survey === 'three' ? 1 : 0, dim: true }, said_not: 0, ticks: [], photos: s.photo || 1 }) }),
    'sleep-setup': () => ({ view: [], tally: C.sleep === 'usable' ? T({ usable: true, reasons: [], retakes: 0, night: true }) : T({ usable: false, reasons: ['bed_left', 'night_unseen'], retakes: 0, night: true }) }),
    'bed-incline': () => ({ view: [], tally: T({ angle_d10: C.incline, way: 'photo', zeroed: false, inside: 'above' }) }),
    'nebuliser': (s) => (s.step === 'part' ? { view: [{ kind: 'checklist', items: [{ text: NEB[s.part] + (s.part !== 'compressor' ? ': seen' : ': not sure'), ok: s.part !== 'compressor' }] }], tally: null } // review: C's item names
      : { view: [], tally: T({ parts_seen: 3, parts_ticked: 0, joins: 3, mask: C.mask, mode: 'live' }) }),
    'skin': () => ({ view: [], tally: T({ reach_d10: C.reach || [14, 19, 16, 12, 10, 10, 11, 13], change_d10: 68, white: true, reviewer: 'nurse', matches: true }) }),
  };
  const pt = (x, y) => ({ x, y, z: 0, visibility: 0.95 });
  const pose = () => { const dx = C.pose === 'out' ? 0.2 : 0, dy = C.pose === 'out' ? -0.12 : 0, j = C.pose === 'jitter' ? (Math.random() < 0.5 ? 0.03 : -0.03) : 0;
    const p = Array.from({ length: 33 }, () => ({ x: 0, y: 0, z: 0, visibility: 0 }));
    p[0] = pt(0.5 + dx + j, 0.5 + dy); p[2] = pt(0.465 + dx, 0.33 + dy); p[5] = pt(0.535 + dx, 0.33 + dy); p[9] = pt(0.48 + dx, 0.55 + dy); p[10] = pt(0.52 + dx, 0.55 + dy);
    return { ok: true, task: 'pose', data: { points: p } }; };
  W.JarvisVision = Object.freeze(Object.assign({}, real, {
    still: async (ids, photo, o) => { W.__stills.push({ ids, uses: o.uses, setup: o.setup === undefined ? null : JSON.parse(JSON.stringify(o.setup)) }); last[o.uses[0]] = o.setup || {}; if (C.slow) await new Promise((r) => setTimeout(r, C.slow)); },
    tally: (id) => (tallies[id] ? tallies[id](last[id] || {}) : { view: [], tally: null }), reset: () => true,
    run: async (task, photo, o) => { W.__runs.push(task);
      if (task === 'face') { W.__orig = photo; return C.blur === 'fails' ? { ok: false, error: { code: 'not_installed' } } : { ok: true, data: { found: true, count: 1, boxes: [{ x: 0.42, y: 0.12, w: 0.14, h: 0.2 }] } }; } // v10.0.1: the photo the blur ran on
      if (task === 'pose') return pose(); // I1: the sleep set-up runs the pane's own pose (B's protocol)
      if (task === 'objects') return { ok: true, data: { objects: [{ label: 'handbag', score: 0.9, box: { x: 0.64, y: 0.6, w: 0.14, h: 0.16 } }] } };
      if (task === 'measure') return { ok: true, data: o && o.setup && o.setup.mode === 'bands' ? { shares: [{ band: 'white', share: 0.6 }, { band: 'other', share: 0.4 }] } : { lab: { l: 60, a: 8, b: 12 } } };
      return real.run(task, photo, o); },
    stream: (task, o, cb) => { const id = setInterval(() => cb(pose()), 200); return { stop: () => clearInterval(id) }; },
  }));
  W.JarvisPasskey = { supported: () => true, message: () => 'The passkey check was stopped.', prove: async (p, t) => { W.__proves.push([p, t]); return { challenge_id: 'ch_1', credential: { id: 'c1' } }; } };
  if (W.DeviceMotionEvent && typeof W.DeviceMotionEvent.requestPermission === 'function') Object.defineProperty(W.DeviceMotionEvent, 'requestPermission', { configurable: true, value: async () => 'granted' }); // his Allow
  W.__tilt = 1.5;
  W.__motion = setInterval(() => { const a = W.__tilt * Math.PI / 180; W.dispatchEvent(new DeviceMotionEvent('devicemotion', { accelerationIncludingGravity: { x: 0, y: 9.81 * Math.sin(a), z: 9.81 * Math.cos(a) } })); }, 30);
}"""


class Rig:
    def __init__(self, c: Console, people: list[dict[str, Any]] | None = None) -> None:
        self.c, self.page = c, c.page
        self.reqs: list[tuple[str, str, bytes]] = []
        self.sent: list[tuple[str, str, Any]] = []
        self.people = _people() if people is None else people
        self.readings: list[dict[str, Any]] = _readings() if self.people else []
        self.skin = list(SKIN)
        self.mask_live = True
        self.page.on("request", self._on)

    def _on(self, req: Any) -> None:
        try:
            body = req.post_data_buffer or b""
        except Exception:  # noqa: BLE001 - a body the browser can't hand over counts as binary
            body = b"\x89PNG?"
        self.reqs.append((req.method, req.url, body))

    def pictures(self) -> list[str]:
        return [
            f"{m} {u}"
            for m, u, b in self.reqs
            if any(k in b for k in wo.IMAGE_MARKS) or len(b) > 64 * 1024
        ]

    def writes(self, path: str = "") -> list[tuple[str, str, Any]]:
        return [w for w in self.sent if w[0] != "GET" and path in w[1]]

    def _care(
        self, route: Any
    ) -> None:  # every /v1/care route, answered from this rig's own lists (no page.evaluate here)
        req = route.request
        path = "/" + req.url.split("//", 1)[-1].split("/", 1)[-1]
        body: Any = None
        if req.method != "GET":
            try:
                body = json.loads(req.post_data or "null")
            except (ValueError, UnicodeDecodeError):
                body = {"bytes": len(req.post_data_buffer or b"")}
        self.sent.append((req.method, path, body))
        base, _, query = path.partition("?")
        who = dict(p.split("=") for p in query.split("&") if "=" in p).get("who", "")
        if base == "/v1/care" and req.method == "GET":
            out = {"sealed": True, "rev": 3, "people": self.people, "settings": {"keep_days": {"readings": 90, "skin": 30}, "unit": "C"},
                   "statements": {"version": "cc1", "adult": "{name} agreed that JARVIS may keep their care readings and checks on my account, as numbers only and never a picture; it is not medical advice; they can ask me to delete them at any time",
                                  "child": "{name} is under 18 and I am their parent or legal guardian (or have their parent's agreement); JARVIS keeps their care readings and checks as numbers only, never a picture"},
                   "checks": {"everyone": ["thermo", "fall-survey"], "for_someone": ["sleep-setup", "bed-incline", "nebuliser", "skin"]},
                   "mask_live": self.mask_live, "sources": SOURCES}  # fmt: skip
            route.fulfill(status=200, json=out)
        elif base == "/v1/care/readings" and req.method == "GET":
            route.fulfill(
                status=200, json={"readings": [r for r in self.readings if r["who"] == who]}
            )
        elif base == "/v1/care/readings":
            route.fulfill(
                status=201,
                json={
                    "kept": {
                        "id": "cr_0000000000ff",
                        "at": NOW.isoformat(),
                        "use": body["use"],
                        "who": body["who"],
                        "tally": body["tally"],
                    }
                },
            )
        elif base.startswith("/v1/care/readings/"):
            self.readings = [r for r in self.readings if r["id"] != base.rsplit("/", 1)[-1]]
            route.fulfill(status=200, json={"deleted": True})
        elif base == "/v1/care/people":
            route.fulfill(
                status=201,
                json={
                    "person": _person(
                        "cp_0000000000a9",
                        body.get("name") or "Amma",
                        body.get("age_group", "adult"),
                    )
                },
            )
        elif base.startswith("/v1/care/people/"):
            route.fulfill(
                status=200,
                json={"deleted": True}
                if req.method == "DELETE"
                else {"person": self.people[0] if self.people else {}},
            )
        elif base == "/v1/care/settings":
            route.fulfill(status=200, json={"settings": body})
        elif base == "/v1/care/skin/open":
            route.fulfill(status=200, json={"token": "view-token-1", "expires_in": 300})
        elif base == "/v1/care/skin" and req.method == "GET":
            route.fulfill(status=200, json={"skin": [s for s in self.skin if s["who"] == who]})
        elif base == "/v1/care/skin":
            route.fulfill(
                status=201,
                json={
                    "kept": {
                        "id": "sk_0000000000ff",
                        "at": NOW.isoformat(),
                        "who": body["who"],
                        "tally": body["tally"],
                    }
                },
            )
        else:
            route.fulfill(status=404, json={"error": "not_found", "detail": "Not here."})

    def routes(self) -> None:
        self.page.route("**/v1/care**", self._care)
        self.page.route(
            "**/v1/faces",
            lambda route: route.fulfill(
                status=200,
                json={"people": [{"id": "fp_0000000000f1", "name": "Amma", "state": "active"}]},
            ),
        )
        self.page.route(
            "**/static/console-coach-tilt.js",
            lambda route: route.fulfill(status=200, content_type="text/javascript", body=TILT),
        )

    def care(self, day: bool = False, path: str = "/") -> None:
        if path == "/":
            self.c.open(path)
        else:  # on a phone the Camera panel replaces the Conversation, so sign in by hand (tests/browser/test_r7_a_links.py)
            self.page.goto(self.c.url + path)
            self.page.locator("#tokIn").fill(self.c.token)
            self.page.locator("#tokBtn").click()
            self.page.locator("#p-camera").wait_for(state="visible", timeout=10_000)
        if day:
            self.c.choose_day()
        if path == "/":
            self.c.open_panel("camera")
            self.page.locator("#p-camera").get_by_role("tab", name="Care").click()
        self.page.locator("#p-camera .r10-care #r10-who").wait_for()
        self.page.evaluate(FAKES)

    def text(
        self,
    ) -> (
        str
    ):  # the words as written (inner_text would give the CSS's upper case), hidden ones left out
        return str(
            self.page.evaluate("""() => { const root = document.querySelector('#p-camera .r10-care'); if (!root) return '';
          const out = []; const walk = (n) => { for (const c of n.childNodes) { if (c.nodeType === 3) out.push(c.data); else if (c.nodeType === 1 && !c.hidden && getComputedStyle(c).display !== 'none') walk(c); } };
          walk(root); return out.join(' ').replace(/\\s+/g, ' '); }""")
        )

    def live(self) -> bool:
        return bool(self.page.evaluate("window.JarvisCamera.live()"))

    def button(self, name: str, exact: bool = True) -> Any:
        return self.page.locator("#p-camera").get_by_role("button", name=name, exact=exact)

    def start(self, check: str) -> None:
        self.page.locator(f'#p-camera button[data-check="{check}"]').click()

    def who(self, name: str) -> None:
        self.page.locator("#p-camera .r10-people label.seg-opt", has_text=name).first.click()
        until(
            self.page,
            lambda: f"Checks for {name if name != 'Me' else 'you'}" in self.text() or name == "Me",
            "whose care",
        )

    def snap(self) -> None:
        until(self.page, self.live, "the camera")
        self.page.locator("#p-camera .r9-video").wait_for()
        self.page.wait_for_timeout(250)
        self.button("Take the photo").click()

    def back(self) -> None:
        self.page.locator("#p-camera .r9-head .r9-back").first.click()
        self.page.locator("#p-camera #r10-who").wait_for()

    def set(self, js: str) -> None:
        self.page.evaluate(f"() => {{ const C = window.__care; {js}; }}")

    def close(self) -> None:
        self.page.unroute_all(behavior="ignoreErrors")
        self.c.close()


def rig(
    browser: Any,
    url: str,
    token: str,
    viewport: dict[str, int] = PHONE,
    people: list[dict[str, Any]] | None = None,
) -> Rig:
    c = Console(browser, url, token, viewport)
    c.page.add_init_script(wo.VOICE)
    install_mocks(c.page)
    r = Rig(c, people)
    r.routes()
    return r


TABS_JS = """() => [...document.querySelectorAll('#p-camera .hp-tabs .hp-tab')].map((b) => { const r = b.getBoundingClientRect();
  return { t: b.textContent, top: Math.round(r.top), wide: b.scrollWidth <= b.clientWidth + 1 }; })"""


# ---- Camera -> Care: the tab, the home, the deep link ---------------------------------------------------------------------
@pytest.mark.parametrize("vp", [PHONE, WIDE], ids=["phone", "wide"])
def test_care_is_the_eighth_tab_four_and_four_and_its_home_starts_nothing(
    browser: Any, server_url: str, token: str, vp: dict[str, int]
) -> None:
    r = rig(browser, server_url, token, vp)
    try:
        r.care()
        tabs = r.page.evaluate(TABS_JS)
        assert [t["t"] for t in tabs] == [
            "Look",
            "Results",
            "Cameras",
            "Wardrobe",
            "Desk",
            "Workout",
            "Kitchen",
            "Care",
        ]
        tops = [t["top"] for t in tabs]
        assert (
            len(set(tops)) == 2
            and tops.count(min(tops)) == 4
            and tops.count(max(tops)) == 4
            and all(t["wide"] for t in tabs)
        )
        text = r.text()
        for words in ("Pictures stay on this device. Only the numbers you confirm are kept.", "Not medical advice. Talk to your doctor about any care decision.",
                      "In an emergency, call 112 (India’s Emergency Response Support System).", "Thermometer reading", "Fall hazards at home",
                      "For someone at home who uses one.", "Sleep-study camera", "Bed incline", "Nebuliser", "Skin", "Readings", "Settings"):  # fmt: skip
            assert words in text, words
        assert r.page.locator("#p-camera button[data-check]").count() == 6
        assert (
            r.live() is False
            and r.writes() == []
            and r.c.errors == []
            and r.c.csp_violations() == []
        )
    finally:
        r.close()


def test_the_deep_link_opens_care_and_never_the_camera(
    browser: Any, server_url: str, token: str
) -> None:
    r = rig(browser, server_url, token)
    try:
        r.care(path="/?do=care")
        assert (
            r.page.locator("#p-camera")
            .get_by_role("tab", name="Care")
            .get_attribute("aria-selected")
            == "true"
        )
        r.page.wait_for_timeout(500)
        assert r.live() is False and r.writes() == [] and r.c.errors == []
    finally:
        r.close()


# ---- nothing kept before Confirm, never a picture ------------------------------------------------------------------------------
def test_the_thermometer_keeps_nothing_before_confirm_and_no_picture_leaves(
    browser: Any, server_url: str, token: str
) -> None:
    r = rig(browser, server_url, token)
    try:
        r.care()
        r.start("thermo")
        assert r.page.evaluate("document.getElementById('p-camera').classList.contains('r8-full')")
        r.snap()
        until(r.page, lambda: "37.8" in r.text() and "Is this right?" in r.text(), "the proposal")
        assert r.live() is False  # the camera stops with the photo taken
        still = r.page.evaluate("window.__stills")[0]
        assert (
            still["ids"] == ["digits", "quality"]
            and still["uses"] == ["thermo"]
            and still["setup"]["box"] == {"x": 0.25, "y": 0.3, "w": 0.52, "h": 0.42}
        )
        r.page.wait_for_timeout(400)
        assert r.writes() == []  # nothing kept before Confirm
        r.button("Confirm").click()
        until(r.page, lambda: "Your reading is kept." in r.text(), "the kept card")
        [(method, path, body)] = r.writes()
        assert (
            method == "POST"
            and path == "/v1/care/readings"
            and body["confirmed"] is True
            and body["tally"]["temp_c10"] == 378
        )
        assert r.page.evaluate(
            "[...document.querySelectorAll('#p-camera canvas')].every((c) => c.width === 0)"
        )
        assert r.pictures() == [] and r.c.errors == [] and r.c.csp_violations() == []
    finally:
        r.close()


def test_the_survey_runs_the_blur_before_the_photo_shows(
    browser: Any, server_url: str, token: str
) -> None:
    r = rig(browser, server_url, token)
    try:
        r.care()
        r.start("fall-survey")
        r.button("Start the camera for the bedroom").click()
        r.snap()
        r.page.locator("#p-camera .r10-still canvas").wait_for()
        assert r.page.evaluate("window.__runs.slice(0, 2)") == ["face", "objects"]
        assert "This is not a safety inspection." in r.text() and "Furniture in the way" in r.text()
        r.page.wait_for_timeout(300)
        assert r.writes() == [] and r.pictures() == []
    finally:
        r.close()


def test_skin_asks_the_passkey_first_each_time_it_opens_and_sends_its_token(
    browser: Any, server_url: str, token: str
) -> None:
    r = rig(browser, server_url, token)
    try:
        r.care()
        r.start("skin")
        until(r.page, lambda: "open it with your passkey" in r.text(), "the door")
        assert [w for w in r.sent if "/skin" in w[1]] == []
        r.button("Open with your passkey").click()
        until(r.page, lambda: "Only with your agreement." in r.text(), "the agreement")
        assert r.page.evaluate("window.__proves") == [["care_open", "me"]]
        r.button("Earlier results").click()
        until(r.page, lambda: "last 30 days" in r.text(), "the history")
        r.button("Close skin tracking now").click()
        until(r.page, lambda: "Open with your passkey" in r.text(), "the door again")
        r.button("Open with your passkey").click()
        until(r.page, lambda: "Only with your agreement." in r.text(), "opened again")
        assert r.page.evaluate("window.__proves") == [
            ["care_open", "me"],
            ["care_open", "me"],
        ]  # a fresh passkey every time
        opens = [w for w in r.sent if w[1] == "/v1/care/skin/open"]
        assert len(opens) == 2 and all(w[2]["proof"]["challenge_id"] == "ch_1" for w in opens)
        assert r.pictures() == [] and r.c.errors == []
    finally:
        r.close()


def test_a_readings_delete_asks_first_as_a_checks_does(
    browser: Any, server_url: str, token: str
) -> None:
    """v10.0.1: Readings -> Every reading's Delete deleted a thermometer reading at once; a
    check's Delete in the same screen asks first. A reading's asks the same question now."""
    r = rig(browser, server_url, token)
    try:
        r.care()
        r.who("Amma")
        r.page.locator("#p-camera button[data-view='readings']").click()
        until(r.page, lambda: "Bed incline" in r.text(), "the readings")
        table = r.page.locator("#p-camera .r8-bp-table")
        r.page.locator("#p-camera .r8-bp-every summary").click()
        label = table.get_by_role("button", name="Delete the reading of", exact=False).first
        newest = table.locator(f'button[aria-label="{label.get_attribute("aria-label")}"]')
        newest.click()
        until(
            r.page, lambda: "Delete this reading? It can’t be undone." in r.text(), "the question"
        )
        r.page.wait_for_timeout(300)
        assert r.writes() == []  # nothing is deleted before he says yes
        ask = table.get_by_role("alertdialog")
        assert ask.count() == 1 and ask.is_visible() and not newest.is_visible()
        assert r.page.evaluate("document.activeElement.textContent") == "Keep it"
        table.get_by_role("button", name="Keep it").click()
        assert not ask.is_visible() and newest.is_visible() and r.writes() == []
        assert r.page.evaluate("document.activeElement.getAttribute('aria-label')").startswith(
            "Delete the reading of"
        )
        newest.click()
        table.get_by_role("button", name="Delete", exact=True).click()
        until(r.page, lambda: "Deleted." in r.text(), "deleted")
        assert r.writes() == [("DELETE", "/v1/care/readings/cr_000000000019", None)]
        assert table.get_by_role("alertdialog").count() == 0
        assert table.get_by_role("button", name="Delete the reading of", exact=False).count() == 9
        assert r.c.errors == [] and r.c.csp_violations() == []
    finally:
        r.close()


# v10.0.1 (G120): every drawImage into the side photo's canvas, and whether its source was the photo itself
DRAWS_JS = """() => { const P = CanvasRenderingContext2D.prototype, draw = P.drawImage; window.__tapDraws = [];
  P.drawImage = function (src, ...rest) { const c = this.canvas;
    if (c && c.classList && c.classList.contains('r10-tapc')) window.__tapDraws.push(src === window.__orig ? 'photo' : 'copy');
    return draw.call(this, src, ...rest); }; }"""


def _side_photo(r: Rig) -> None:
    r.care()
    r.page.evaluate(DRAWS_JS)
    r.who("Amma")
    r.start("bed-incline")
    r.page.locator("#p-camera .r10-ways label.seg-opt", has_text="Side photo").click()
    r.page.evaluate("window.__runs.length = 0")
    r.snap()


def test_the_bed_inclines_side_photo_is_blurred_before_it_shows(
    browser: Any, server_url: str, token: str
) -> None:
    """v10.0.1 (G120): the side photo of the bed (a person may lie on it) was drawn unblurred
    while he tapped. Faces and personal things are blurred first, as the survey's and the sleep
    set-up's photos are; only that copy is drawn, and the taps still measure the photo itself."""
    r = rig(browser, server_url, token)
    try:
        _side_photo(r)
        r.page.locator("#p-camera .r10-tapc").wait_for()
        assert r.page.evaluate("window.__runs.slice(0, 2)") == ["face", "objects"]
        draws = r.page.evaluate("window.__tapDraws")
        assert draws and set(draws) == {"copy"}, draws  # never the photo itself
        assert "Faces and personal things are blurred on this screen." in r.text()
        label = r.page.locator("#p-camera .r10-tapc").get_attribute("aria-label") or ""
        assert "blurred" in label
        box = r.page.locator("#p-camera .r10-tapc").bounding_box()
        for fx, fy in ((0.2, 0.62), (0.34, 0.36), (0.55, 0.62), (0.85, 0.62)):
            r.page.mouse.click(box["x"] + box["width"] * fx, box["y"] + box["height"] * fy)
        until(r.page, lambda: "Backrest: about 48" in r.text(), "the photo way")
        r.button("Retake").click()  # the photo and its blurred copy go
        assert r.page.evaluate(
            "[...document.querySelectorAll('#p-camera canvas.r10-tapc')].every((c) => c.width === 0)"
        )
        assert r.writes() == [] and r.pictures() == [] and r.c.errors == []
    finally:
        r.close()


def test_when_the_blur_cant_run_the_side_photo_is_never_shown(
    browser: Any, server_url: str, token: str
) -> None:
    r = rig(browser, server_url, token)
    try:
        r.care()
        r.set("C.blur = 'fails'")
        r.page.evaluate(DRAWS_JS)
        r.who("Amma")
        r.start("bed-incline")
        r.page.locator("#p-camera .r10-ways label.seg-opt", has_text="Side photo").click()
        r.snap()
        until(r.page, lambda: "couldn’t be blurred" in r.text(), "fail closed")
        assert r.page.evaluate("window.__tapDraws") == []
        assert r.page.locator("#p-camera .r10-tapc").count() == 0
        assert r.button("Retake").is_visible()
        r.page.locator("#p-camera .r10-ways label.seg-opt", has_text="Phone on the bed").click()
        r.button("Zero").wait_for()  # the sensor way needs no photo
        assert r.writes() == [] and r.pictures() == [] and r.c.errors == []
    finally:
        r.close()


def test_the_where_tile_shows_its_whole_direction_at_phone_width(
    browser: Any, server_url: str, token: str
) -> None:
    """R10 review: the skin result's "Where" tile cut "Bottom right" to "Bottom r..." at 390 px (the smoke run's
    real measures); the mockup's "Top right" fitted. The tile's words now wrap inside it."""
    r = rig(browser, server_url, token)
    try:
        r.care()
        r.set("C.reach = [10, 10, 10, 24, 10, 10, 10, 10]")  # the furthest reach: bottom right
        r.start("skin")
        until(r.page, lambda: "open it with your passkey" in r.text(), "the door")
        r.button("Open with your passkey").click()
        until(r.page, lambda: "Only with your agreement." in r.text(), "the agreement")
        r.page.locator("label[for='r10-ag']").click()
        r.button("Take the photo").click()
        r.snap()
        box = r.page.locator("#p-camera .r10-tapc").bounding_box()
        for fx, fy in ((0.82, 0.3), (0.38, 0.55), (0.54, 0.55)):
            r.page.mouse.click(box["x"] + box["width"] * fx, box["y"] + box["height"] * fy)
        r.button("Measure").click()
        until(r.page, lambda: "Numbers only: the photo is gone." in r.text(), "the result", 20)
        where = r.page.evaluate("""() => { const b = document.querySelector('#r10-res .tiles .tile:last-child b');
          return [b.textContent, b.scrollWidth <= b.clientWidth + 1]; }""")
        assert where == ["Bottom right", True]
        assert r.c.errors == []
    finally:
        r.close()


# ---- every state of section 9: the visual gate, 390 x 844 and 1920 x 1080, Night and Day ----------------------------------------
PANE = "#p-camera .hp-pane:not([hidden])"
# v10.0.1: a reading's question is gated on its own: the open "Every reading" table (R8's, unchanged)
# has cells whose boxes touch by design, which the run-together probe reads as texts run together
ASK = "#p-camera .r8-bp-table .r10-del:not([hidden])"
SELECTORS = {"remove": (PANE, "dialog.r10-dlg[open]"), "reading-delete": (ASK,)}


def _home(r: Rig, shot: Callable[[str], None]) -> None:
    shot("me")
    r.who("Amma")
    shot("person")
    r.page.locator("#r10-sos").scroll_into_view_if_needed()
    shot("footer")
    r.people[0]["consent_at"] = (NOW - timedelta(days=368)).isoformat()
    r.page.locator("#p-camera").get_by_role("tab", name="Look").click()
    r.page.locator("#p-camera").get_by_role("tab", name="Care").click()
    r.page.locator("#r10-due").wait_for()
    r.page.locator("#r10-who").scroll_into_view_if_needed()
    shot("due")


def _add(r: Rig, shot: Callable[[str], None]) -> None:
    r.button("Add a person").click()
    r.page.locator("#r10-link option[value='fp_0000000000f1']").wait_for(state="attached")
    r.page.select_option(
        "#r10-link", "fp_0000000000f1"
    )  # linked to Amma in Faces: it fills in the name, never the yes
    r.page.locator("#r10-name").fill("Amma")
    r.page.locator("label[for='r10-yes-tick']").click()
    shot("adult")
    r.page.select_option("#r10-link", "")
    r.page.locator("#r10-name").fill("Anu")
    r.page.locator("#p-camera .r10-ages label.seg-opt", has_text="Baby, 3 to 6 months").click()
    r.page.locator("label[for='r10-yes-tick']").click()
    r.page.locator("#r10-yes").scroll_into_view_if_needed()
    shot("child")
    r.page.locator("#p-camera .r10-ages label.seg-opt", has_text="Adult").click()
    r.page.locator("#r10-name").fill("Amma")
    r.button("Save").click()
    r.page.locator("#r10-yes-err").wait_for()
    r.page.locator("#r10-yes").scroll_into_view_if_needed()
    shot("refused")
    r.button("Cancel").click()
    r.page.locator("#p-camera #r10-who").wait_for()
    r.who("Amma")
    r.button("Edit Amma, or remove Amma").click()
    r.button("Remove Amma").click()
    r.page.locator("dialog.r10-dlg[open]").wait_for()
    shot("remove")


def _thermo(r: Rig, shot: Callable[[str], None]) -> None:
    r.who("Amma")
    r.start("thermo")
    until(r.page, r.live, "the camera")
    r.page.locator("#p-camera .r9-video").wait_for()
    shot("take")
    r.snap()
    until(r.page, lambda: "37.8" in r.text(), "the proposal")
    shot("confirm")
    r.button("Correct").click()
    shot("correct")
    r.button("Cancel").click()  # back to the proposal, its photo still in memory
    for state, words in (
        ("unread", "type the number"),
        ("letters", "letters, not a number"),
        ("implausible", "look like a body temperature"),
    ):
        r.set(f"C.thermo = '{state}'")
        r.button("Retake").click()
        r.snap()
        until(r.page, lambda w=words: w in r.text(), state)
        shot(state)
    r.set("C.thermo = 'kept'")
    r.button("Retake").click()
    r.snap()
    until(r.page, lambda: "38.4" in r.text(), "38.4")
    r.button("Confirm").click()
    until(r.page, lambda: "reading is kept" in r.text(), "kept")
    shot("kept")
    r.button("Done").click()
    r.page.locator("#p-camera #r10-who").wait_for()
    r.who("Anu")
    r.set("C.thermo = 'baby'")
    r.start("thermo")
    r.snap()
    until(r.page, lambda: "urgent medical advice" in r.text(), "the urgent row")
    shot("baby")


def _survey(r: Rig, shot: Callable[[str], None]) -> None:
    r.who("Amma")
    r.start("fall-survey")
    shot("room")
    r.button("Start the camera for the bedroom").click()
    r.snap()
    r.page.locator("#p-camera .r10-still canvas").wait_for()
    r.page.locator("#r10-still").scroll_into_view_if_needed()
    shot("photo")
    r.page.locator("#p-camera .r10-finds label.seg-opt", has_text="Yes, a hazard").first.click()
    r.page.locator("#p-camera .r10-finds label.seg-opt", has_text="Not a hazard").nth(1).click()
    r.page.locator("#r10-finds").scroll_into_view_if_needed()
    shot("findings")
    r.button("Tick the rest").click()
    for q in ("rugs", "cords", "night"):
        r.page.locator(f"label[for='r10-q-{q}']").click()
    shot("ticks")
    r.button("Save").click()
    until(r.page, lambda: "survey is kept" in r.text(), "kept")
    shot("kept")


def _sleep_incline(r: Rig, shot: Callable[[str], None]) -> None:
    r.who("Achan")
    r.start("sleep-setup")
    until(r.page, r.live, "the camera")
    r.page.locator("#p-camera .r9-video").wait_for()
    shot("sleep-day")
    r.snap()
    r.snap()
    until(r.page, r.live, "the camera")
    r.page.locator("#p-camera .r9-video").wait_for()
    shot("sleep-night")
    r.snap()
    until(r.page, lambda: "Usable." in r.text(), "usable")
    shot("sleep-usable")
    r.set("C.sleep = 'unusable'")
    r.button("Retake").click()
    for _ in range(3):
        r.snap()
    until(r.page, lambda: "things to fix" in r.text(), "unusable")
    shot("sleep-unusable")
    r.back()
    r.who("Amma")
    r.page.evaluate("window.__tilt = 1.5")
    r.start("bed-incline")
    shot("incline-zero")
    r.button("Zero").click()
    until(r.page, lambda: "Zeroed" in r.text(), "zeroed", 10)
    r.page.evaluate("window.__tilt = 33.5")
    r.button("Measure").click()
    until(r.page, lambda: "backrest, live" in r.text(), "live", 10)
    shot("incline-measure")
    until(r.page, lambda: "Inside the 30" in r.text(), "inside", 10)
    shot("incline-inside")
    r.button("Measure again").click()
    r.page.evaluate("window.__tilt = 1.5")
    r.button("Zero").click()
    until(r.page, lambda: "Zeroed" in r.text(), "zeroed", 10)
    r.page.evaluate("window.__tilt = 25.5")
    r.button("Measure").click()
    until(r.page, lambda: "Below the 30" in r.text(), "below", 10)
    shot("incline-below")
    r.button("Measure again").click()
    r.page.locator("#p-camera .r10-ways label.seg-opt", has_text="Side photo").click()
    r.snap()
    box = r.page.locator("#p-camera .r10-tapc").bounding_box()
    for fx, fy in ((0.2, 0.62), (0.34, 0.36), (0.55, 0.62), (0.85, 0.62)):
        r.page.mouse.click(box["x"] + box["width"] * fx, box["y"] + box["height"] * fy)
    until(r.page, lambda: "Backrest: about 48" in r.text(), "the photo way")
    r.page.locator("#r10-head").scroll_into_view_if_needed()
    shot("incline-photo")
    r.back()
    r.who("Achan")
    r.page.evaluate("window.__tilt = 1.5")
    r.start("bed-incline")
    r.button("Zero").click()
    until(r.page, lambda: "Zeroed" in r.text(), "zeroed", 10)
    r.page.evaluate("window.__tilt = 33.5")
    r.button("Measure").click()
    until(r.page, lambda: "isn’t set" in r.text(), "unset", 10)
    shot("incline-unset")


def _nebuliser(r: Rig, shot: Callable[[str], None]) -> None:
    r.who("Achan")
    r.start("nebuliser")
    until(r.page, r.live, "the camera")
    r.page.locator("#p-camera .r9-video").wait_for()
    r.snap()
    r.snap()
    until(r.page, lambda: "part 3 of 4" in r.text(), "part 3")
    until(r.page, r.live, "the camera")
    shot("setup")
    r.back()
    r.who("Amma")
    r.start("nebuliser")
    for _ in range(4):
        r.snap()
        r.page.wait_for_timeout(200)
    until(r.page, lambda: "Not sure this is the compressor" in r.text(), "not sure")
    shot("part")
    r.button("Tick it: it’s the compressor").click()
    until(r.page, lambda: "Tick each join you checked" in r.text(), "the joins")
    r.page.locator("label[for='r10-j1']").click()
    r.page.locator("label[for='r10-j2']").click()
    shot("joins")
    r.set("C.pose = 'out'")
    r.button("Next: the mask").click()
    until(r.page, lambda: "Face not in the oval".upper() in r.text().upper(), "fit")
    r.page.wait_for_timeout(600)
    shot("mask-fit")
    r.set("C.pose = 'jitter'")
    until(r.page, lambda: "Hold still for a second." in r.text(), "hold still")
    shot("mask-still")
    for mask, words in (
        ("covers", "covers the nose and mouth"),
        ("low", "sits low"),
        ("high", "sits high"),
        ("not_sure", "check the mask in a mirror"),
    ):
        r.set(f"C.mask = '{mask}'; C.pose = 'in'")
        if mask != "covers":
            r.button("Check again").click()
        until(r.page, lambda w=words: w in r.text(), mask)
        shot(
            {
                "covers": "mask-covers",
                "low": "mask-low",
                "high": "mask-high",
                "not_sure": "mask-unsure",
            }[mask]
        )
    r.back()
    r.mask_live = False
    r.page.locator("#p-camera").get_by_role("tab", name="Look").click()
    r.page.locator("#p-camera").get_by_role("tab", name="Care").click()
    r.page.wait_for_timeout(400)
    r.who("Amma")
    r.start("nebuliser")
    for _ in range(4):
        r.snap()
        r.page.wait_for_timeout(200)
    r.button("Tick it: it’s the compressor").click()
    r.button("Next: the mask").click()
    until(r.page, lambda: "checklist you tick" in r.text(), "the checklist")
    r.page.locator("label[for='r10-c-covers']").click()
    r.page.locator("label[for='r10-c-below']").click()
    shot("checklist")
    r.button("Done").click()
    until(r.page, lambda: "Session check kept" in r.text(), "kept")
    shot("kept")


def _skin(r: Rig, shot: Callable[[str], None]) -> None:
    r.who("Achan")
    r.start("skin")
    until(r.page, lambda: "open it with your passkey" in r.text(), "the door")
    shot("door")
    r.button("Open with your passkey").click()
    until(r.page, lambda: "Only with Achan’s agreement." in r.text(), "agree")
    r.page.locator("label[for='r10-ag']").click()
    shot("agree")
    r.button("Take the photo").click()
    r.snap()
    box = r.page.locator("#p-camera .r10-tapc").bounding_box()
    for fx, fy in ((0.82, 0.3), (0.38, 0.55), (0.54, 0.55)):
        r.page.mouse.click(box["x"] + box["width"] * fx, box["y"] + box["height"] * fy)
    r.page.locator("#r10-head").scroll_into_view_if_needed()
    shot("photo")
    r.set("C.slow = 40")
    r.button("Measure").click()
    until(r.page, lambda: "Small areas measured".upper() in r.text().upper(), "measuring")
    r.page.wait_for_timeout(900)
    shot("measuring")
    until(r.page, lambda: "Numbers only: the photo is gone." in r.text(), "the result", 20)
    shot("result")
    r.page.locator("#p-camera #r10-review label.seg-opt", has_text="Stoma nurse").click()
    r.page.locator("#p-camera #r10-review label.seg-opt", has_text="Matches what I see").click()
    r.page.locator("#r10-review").scroll_into_view_if_needed()
    shot("review")
    r.button("Save").click()
    until(r.page, lambda: "4 results" in r.text(), "the history")
    shot("history")
    r.page.evaluate("() => { const n = Date.now; Date.now = () => n() + 301000; }")
    until(r.page, lambda: "Closed after 5 minutes".upper() in r.text().upper(), "timeout", 10)
    shot("timeout")


def _readings_settings(r: Rig, shot: Callable[[str], None]) -> None:
    r.who("Amma")
    r.page.locator("#p-camera button[data-view='readings']").click()
    until(r.page, lambda: "Bed incline" in r.text(), "the readings")
    shot("readings")
    r.page.locator("#p-camera .r10-rd", has_text="Bed incline").get_by_role(
        "button", name="Delete"
    ).click()
    r.page.locator("#r10-checks").scroll_into_view_if_needed()
    shot("readings-delete")
    r.page.locator("#p-camera .r8-bp-every summary").click()  # v10.0.1: a reading's asks too
    r.page.locator("#p-camera .r8-bp-table").get_by_role(
        "button", name="Delete the reading of", exact=False
    ).first.click()
    r.page.locator("#p-camera .r8-bp-table").get_by_role("alertdialog").scroll_into_view_if_needed()
    shot("reading-delete")
    r.back()
    r.page.locator("#p-camera button[data-view='settings']").click()
    r.page.locator("#r10-angles").wait_for()
    shot("settings")
    r.page.locator("#r10-angles").scroll_into_view_if_needed()
    shot("settings-angle")


SCREENS: dict[str, tuple[Callable[[Rig, Callable[[str], None]], None], tuple[str, ...]]] = {
    "1-care-home": (_home, ("me", "person", "footer", "due")),
    "2-add-person": (_add, ("adult", "child", "refused", "remove")),
    "3-thermometer": (_thermo, ("take", "confirm", "correct", "unread", "letters", "implausible", "kept", "baby")),
    "4-fall-survey": (_survey, ("room", "photo", "findings", "ticks", "kept")),
    "5-sleep-incline": (_sleep_incline, ("sleep-day", "sleep-night", "sleep-usable", "sleep-unusable", "incline-zero", "incline-measure", "incline-inside", "incline-below", "incline-photo", "incline-unset")),
    "6-nebuliser": (_nebuliser, ("setup", "part", "joins", "mask-fit", "mask-still", "mask-covers", "mask-low", "mask-high", "mask-unsure", "checklist", "kept")),
    "7-skin": (_skin, ("door", "agree", "photo", "measuring", "result", "review", "history", "timeout")),
    "8-readings-settings": (_readings_settings, ("readings", "readings-delete", "reading-delete", "settings", "settings-angle")),
}  # fmt: skip


@pytest.mark.parametrize("surface", ["night", "day"])
@pytest.mark.parametrize("vp", [PHONE, WIDE], ids=["phone", "wide"])
@pytest.mark.parametrize("screen", [*SCREENS, "1-care-home-empty"])
def test_every_state_passes_the_visual_gate(
    browser: Any, server_url: str, token: str, screen: str, vp: dict[str, int], surface: str
) -> None:
    size = "phone" if vp is PHONE else "wide"
    empty = screen.endswith("-empty")
    r = rig(browser, server_url, token, vp, people=[] if empty else None)
    seen: list[str] = []
    failed: dict[str, Any] = {}
    shots = os.environ.get("JARVIS_SHOTS_DIR", "")

    def shot(state: str) -> None:
        r.page.evaluate(FINISH_ANIMATIONS_JS)
        r.page.wait_for_timeout(150)
        for sel in SELECTORS.get(state, (PANE,)):
            res = r.page.evaluate(DOM_CHECKS_JS, sel)
            found = {
                k: v
                for k, v in _problems(
                    res, r.page.evaluate(NAMELESS_JS, sel), r.page.evaluate(WRAP_JS, sel), size
                ).items()
                if v
            }
            if res.get("missing"):
                found["missing"] = [sel]
            if found:
                failed[f"{state} {sel}"] = found
        if shots:
            Path(shots).mkdir(parents=True, exist_ok=True)
            r.page.screenshot(
                path=str(
                    Path(shots) / f"{screen.replace('-empty', '')}-{size}-{state}-{surface}.png"
                )
            )
        seen.append(state)

    try:
        r.care(day=surface == "day")
        if empty:
            shot("empty")
            assert "Care is for you until you add someone, with their yes." in r.text()
        else:
            drive, states = SCREENS[screen]
            drive(r, shot)
            assert sorted(seen) == sorted(states)
        assert not failed, json.dumps(failed, ensure_ascii=False, indent=1)[:6000]
        assert r.pictures() == [] and r.c.errors == [] and r.c.csp_violations() == []
    finally:
        r.close()
