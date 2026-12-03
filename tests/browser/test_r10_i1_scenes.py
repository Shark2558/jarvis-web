# tests/browser/test_r10_i1_scenes.py -- R10 I1 join, phase 3 (docs/plans/r10-integration/I1-NOTES.md
# section 9): the four screens the vision models can't see on drawn photos, through the REAL Care pane
# and the REAL use-case modules (B's fall survey, sleep set-up and bed incline, C's nebuliser) against
# a real server with a made-up token key. Only the vision engine's TASK RESULTS are injected, at its
# boundary (the way the browser tests stub the engine): `JarvisVision.use` is wrapped so each module
# registers as it does on the phone, and `still`/`run` hand each module the made-up results of the
# tests/fixtures/r10 scenes (a held-out room's objects and light from rooms.mjs, a sleep set-up's
# bed, person, light and cells from sleep.mjs, a part's colour bands, a fake tilt stream). COCO can't
# see a drawn room, so the room is drawn from the scene's own boxes and the blur shows on them. At 390
# x 844 Night and 1920 x 1080 Day; with JARVIS_SHOTS_DIR set each state is saved as a PNG.
# ruff: noqa: E501 -- JavaScript strings
from __future__ import annotations

import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pytest
import test_r81_workout_pane as wo
from conftest import ROOT, TOKEN
from test_console import PHONE, Console
from test_r10_i1_smoke import WIDE, Smoke, keyed_url  # noqa: F401 -- the keyed server fixture
from ui_checks import install_mocks

pytestmark = pytest.mark.browser
browser = wo.browser
until = wo.until
FIX = ROOT / "tests" / "fixtures" / "r10"
SCENES = """
const base = %s, R = await import(new URL('rooms.mjs', base)), Z = await import(new URL('sleep.mjs', base));
const room = R.rooms('held-out', 60).find((r) => r.truth.length >= 2 && !r.dim && r.objects.length <= 8);
const pick = (sc) => ({ person: sc.person, photos: sc.photos, truth: sc.truth });
process.stdout.write(JSON.stringify({ room, usable: pick(Z.scene(5150, '')), cut: pick(Z.scene(5151, 'bed_left')) }));
"""
INJECT_JS = """(() => {
  const U = new Map(), I = window.__inj = { objects: [], faces: [], quality: { light: 0.6, sharp: 0.4 }, sleep: null, part: '', parts: {}, aspect: 4 / 3 };
  const plain = (v) => (v === undefined ? undefined : JSON.parse(JSON.stringify(v)));
  const shotOf = (s) => (I.sleep && s && I.sleep.photos[s.shot]) || null;
  const data = (task, s) => {
    const sh = shotOf(s);
    if (task === 'objects') return { objects: sh ? sh.objects : I.objects };
    if (task === 'face') return { found: I.faces.length > 0, count: I.faces.length, boxes: I.faces };
    if (task === 'pose') return { points: I.sleep ? I.sleep.person : [] };
    if (task === 'quality') return sh ? sh.quality : I.quality;
    if (task === 'measure') {
      if (sh && s.key) return sh.measures[s.key] || { lab: { l: 50, a: 0, b: 0 } };
      const p = I.parts[I.part] || I.parts.surface;
      if (p) return s && s.mode === 'bands' ? { shares: p.shares } : { lab: p.lab };
      return { lab: { l: 60, a: 4, b: 8 } };
    }
    return {};
  };
  const result = (task, s) => { const d = data(task, s), q = task === 'quality' ? d : (shotOf(s) || {}).quality || I.quality;
    return Object.freeze({ task, v: 1, at: Math.floor(Date.now() / 1000), ms: 5, ok: true, data: d, quality: { light: q.light, sharp: q.sharp }, aspect: I.aspect, setup: s }); };
  const wrap = (api) => Object.freeze(Object.assign({}, api, {
    use(u) { U.set(u.id, { u, state: undefined }); return api.use(u); },
    reset(id) { const x = U.get(id); if (x) x.state = undefined; try { return api.reset(id); } catch (_) { return true; } },
    async run(task, photo, o) { return result(task, plain(o && o.setup)); },
    async still(ids, photo, o) { const opts = o || {}, s = plain(opts.setup);
      for (const task of ids) for (const name of opts.uses || []) { const x = U.get(name); if (!x || !x.u.tasks.includes(task)) continue;
        try { x.state = x.u.onResult(result(task, s), x.state); } catch (e) { window.__injErr = String(e); } } },
    tally(id) { const x = U.get(id), out = (x && x.u.summary ? x.u.summary(x.state) : null) || {};
      return Object.freeze({ view: plain(Array.isArray(out.view) ? out.view : []), tally: out.tally ? plain(out.tally) : null, who: '' }); },
  }));
  let wrapped = null;
  Object.defineProperty(window, 'JarvisVision', { configurable: true, get: () => wrapped, set: (v) => { wrapped = wrap(v); } });
  window.__tilt = 0;
  setInterval(() => { const a = window.__tilt * Math.PI / 180; window.dispatchEvent(new DeviceMotionEvent('devicemotion', { accelerationIncludingGravity: { x: 0, y: 9.81 * Math.sin(a), z: 9.81 * Math.cos(a) } })); }, 30);
  if (window.DeviceMotionEvent && typeof DeviceMotionEvent.requestPermission === 'function') Object.defineProperty(DeviceMotionEvent, 'requestPermission', { configurable: true, value: async () => 'granted' });
})();"""
DRAW_ROOM_JS = """(room) => { // the scene's own boxes drawn as shapes, a face on the wall: what the blur covers is real
  const c = document.createElement('canvas'); c.width = 1024; c.height = 768; const g = c.getContext('2d');
  g.fillStyle = '#c9c3b6'; g.fillRect(0, 0, 1024, 768); g.fillStyle = '#8a7a64'; g.fillRect(0, room.floor * 768, 1024, 768);
  const col = { chair: '#5b3a1e', couch: '#4a5a7a', dining_table: '#6b4a2a', bed: '#d8d8e8', potted_plant: '#2f7a3a', bench: '#6a5a3a', cat: '#e0a040', dog: '#a06030' };
  room.objects.forEach((o) => { g.fillStyle = col[o.label] || '#304060'; g.fillRect(o.box.x * 1024, o.box.y * 768, o.box.w * 1024, o.box.h * 768); });
  g.fillStyle = '#e0b090'; g.beginPath(); g.arc(512, 150, 50, 0, 7); g.fill(); g.fillStyle = '#222'; g.fillRect(490, 140, 10, 6); g.fillRect(524, 140, 10, 6);
  return c.toDataURL('image/png');
}"""
PARTS = {  # made-up colour bands of each part (C's parts.mjs kit: coloured shapes on a plain surface)
    "cup": {
        "shares": [
            {"band": "purple", "share": 0.55},
            {"band": "white", "share": 0.35},
            {"band": "other", "share": 0.1},
        ],
        "lab": {"l": 45, "a": 20, "b": -30},
    },
    "mask": {
        "shares": [
            {"band": "green", "share": 0.6},
            {"band": "white", "share": 0.3},
            {"band": "other", "share": 0.1},
        ],
        "lab": {"l": 60, "a": -30, "b": 20},
    },
    "tubing": {
        "shares": [
            {"band": "cream", "share": 0.5},
            {"band": "white", "share": 0.3},
            {"band": "yellow", "share": 0.2},
        ],
        "lab": {"l": 82, "a": 2, "b": 18},
    },
    "compressor": {
        "shares": [
            {"band": "dark", "share": 0.6},
            {"band": "brown", "share": 0.25},
            {"band": "white", "share": 0.15},
        ],
        "lab": {"l": 28, "a": 4, "b": 6},
    },
    "surface": {
        "shares": [{"band": "white", "share": 0.97}, {"band": "cream", "share": 0.03}],
        "lab": {"l": 92, "a": 0, "b": 2},
    },
}


def scenes() -> dict[str, Any]:
    node = shutil.which("node")
    if node is None:
        pytest.skip("node is not installed")
    out = subprocess.run([node, "--input-type=module", "-e", SCENES % json.dumps(FIX.as_uri() + "/")],
                         capture_output=True, text=True, check=True, timeout=60).stdout  # fmt: skip
    return json.loads(out)  # type: ignore[no-any-return]


class Scene(Smoke):
    def set(self, js: str) -> None:
        self.page.evaluate(f"() => {{ {js} }}")

    def keep(self, name: str) -> None:
        """Confirm: the server's own rules (B's and C's refusals) must keep it: a 201."""
        with self.page.expect_response(
            lambda r: r.url.endswith("/v1/care/readings") and r.request.method == "POST"
        ) as got:
            self.page.locator("#p-camera").get_by_role(
                "button", name=name, exact=False
            ).first.click()
        assert got.value.status == 201, (name, got.value.text())

    def snap(self) -> None:
        until(
            self.page, lambda: bool(self.page.evaluate("window.JarvisCamera.live()")), "the camera"
        )
        self.page.locator("#p-camera .r9-video").wait_for()
        self.page.wait_for_timeout(250)
        self.button("Take the photo").click()


def _survey(s: Scene, room: dict[str, Any]) -> None:
    s.set(
        f"window.__inj.objects = {json.dumps(room['objects'])}; window.__inj.faces = [{{ x: 0.45, y: 0.13, w: 0.1, h: 0.13 }}]; window.__inj.quality = {{ light: {room['light']}, sharp: {room['sharp']} }};"
    )
    s.who("Amma")
    s.start("fall-survey")
    s.shot("4-survey-room")
    s.page.locator("#p-camera .r10-rooms label.seg-opt", has_text="Hall").click()
    png_url = str(s.page.evaluate(DRAW_ROOM_JS, room))
    import base64

    with s.page.expect_file_chooser() as fc:
        s.button("Choose a photo").first.click()
    fc.value.set_files(
        {
            "name": "room.png",
            "mimeType": "image/png",
            "buffer": base64.b64decode(png_url.split(",", 1)[1]),
        }
    )
    s.page.locator("#p-camera .r10-still canvas").wait_for()
    s.shot("4-survey-photo")
    finds = s.page.locator("#p-camera .r10-finds li")
    n = finds.count()
    assert n >= 1, s.text()  # B's rule found the scene's planted hazards
    s.page.locator("#p-camera .r10-finds label.seg-opt", has_text="Yes, a hazard").first.click()
    if n >= 2:
        s.page.locator("#p-camera .r10-finds label.seg-opt", has_text="Not a hazard").nth(1).click()
    for i in range(2, n):
        s.page.locator("#p-camera .r10-finds li").nth(i).locator(
            "label.seg-opt", has_text="Yes"
        ).first.click()
    s.page.locator("#r10-finds").scroll_into_view_if_needed()
    s.shot("4-survey-findings")
    s.button("Tick the rest").click()
    s.page.locator("label[for='r10-q-rugs']").click()
    s.page.locator("label[for='r10-q-cords']").click()
    s.shot("4-survey-ticks")
    s.keep("Save")  # B's rule keeps his answers (the "Not a hazard" mismatch the join fixed)
    s.wait(
        "survey is kept", "the survey kept"
    )  # B's refusal would show here (the mismatch the join fixed)
    s.shot("4-survey-kept")
    s.home()


def _sleep(s: Scene, sc: dict[str, Any], name: str, want: str) -> None:
    s.set(f"window.__inj.sleep = {json.dumps(sc)};")
    s.who("Amma")
    s.start("sleep-setup")
    for _ in range(3):
        s.snap()
    s.wait(want, f"the sleep set-up ({name})")
    s.shot(f"5-sleep-{name}")
    s.keep("Confirm: usable" if name == "usable" else "Keep as not usable")
    s.shot(f"5-sleep-{name}-kept")
    s.set("window.__inj.sleep = null;")
    s.home()


def _angle(s: Scene, who: str, zero: float, back: float, want: str, shot: str) -> None:
    s.who(who)
    s.set(f"window.__tilt = {zero};")
    s.start("bed-incline")
    if shot == "inside":
        s.shot("5-incline-zero")
    s.button("Zero").click()
    s.wait("Zeroed", f"zeroed ({shot})", 15)
    s.set(f"window.__tilt = {back};")
    s.button("Measure").click()
    s.wait(want, shot, 15)
    s.shot(f"5-incline-{shot}")
    s.keep("Confirm: about")
    s.home()


def _incline(s: Scene) -> None:
    _angle(s, "Amma", 1.5, 33.5, "Inside the 30", "inside")
    _angle(s, "Amma", 1.5, 52, "Above the 30", "above")
    _angle(s, "Me", 1.5, 33.5, "isn't set", "unset")
    s.who("Amma")
    s.start("bed-incline")
    s.page.locator("#p-camera .r10-ways label.seg-opt", has_text="Side photo").click()
    s.snap()
    box = s.page.locator("#p-camera .r10-tapc").bounding_box()
    for fx, fy in ((0.2, 0.62), (0.34, 0.36), (0.55, 0.62), (0.85, 0.62)):
        s.page.mouse.click(box["x"] + box["width"] * fx, box["y"] + box["height"] * fy)
    s.wait("Backrest: about", "the photo way", 30)
    s.shot("5-incline-photo")
    s.keep("Confirm: about")
    s.home()


def _nebuliser(s: Scene) -> None:
    s.set(f"window.__inj.parts = {json.dumps(PARTS)};")
    s.who("Me")  # "me" keeps a kit too (I1)
    s.start("nebuliser")
    for part in ("cup", "mask", "tubing", "compressor"):
        s.set(f"window.__inj.part = '{part}';")
        s.snap()
        s.page.wait_for_timeout(300)
    s.wait("Parts", "the review", 30)
    s.shot("6-neb-parts")
    for part in ("cup", "mask", "tubing", "compressor"):
        s.set(f"window.__inj.part = '{'surface' if part == 'mask' else part}';")
        s.snap()
        s.page.wait_for_timeout(400)
        if part == "mask":
            s.wait("Not sure this is the mask", "not sure", 20)
            s.shot("6-neb-notsure")
            s.button("Tick it: it's the mask".replace("'", "’")).click()
    s.wait("Tick each join you checked", "the joins", 20)
    s.page.locator("label[for='r10-j1']").click()
    s.page.locator("label[for='r10-j2']").click()
    s.shot("6-neb-joins")
    s.button("Next: the mask").click()
    s.wait("checklist you tick", "the checklist (D10)")
    s.shot("6-neb-checklist")
    s.page.locator("label[for='r10-c-covers']").click()
    s.keep("Done")  # C's gate keeps a checklist session
    s.wait("Session check kept", "kept")
    assert "3 seen; 1 you ticked" in s.text(), (
        s.text()
    )  # a kit set up now is reviewed by the camera now
    s.shot("6-neb-kept")
    s.home()


@pytest.mark.parametrize(
    ("vp", "surface"), [(PHONE, "night"), (WIDE, "day")], ids=["phone-night", "wide-day"]
)
def test_the_four_screens_run_the_real_modules_on_the_scenes(
    browser: Any,
    keyed_url: str,  # noqa: F811 -- the fixture imported above
    vp: dict[str, int],
    surface: str,
) -> None:
    sc = scenes()
    c = Console(browser, keyed_url, TOKEN, vp)
    c.page.add_init_script(INJECT_JS)
    install_mocks(c.page)
    s = Scene(c, "phone" if vp is PHONE else "wide", surface)
    try:
        c.open()
        if surface == "day":
            c.choose_day()
        auth = {"Authorization": f"Bearer {TOKEN}"}
        r = c.page.request.post(keyed_url + "/v1/care/people", headers=auth, data={
            "name": "Amma", "relation": "family", "age_group": "adult", "given_by": "self", "consent_version": "cc1", "confirm": True})  # fmt: skip
        pid = r.json()["person"]["id"]
        c.page.request.put(
            keyed_url + f"/v1/care/people/{pid}",
            headers=auth,
            data={"clinician": {"bed_from": 30, "bed_to": 45}},
        )
        c.open_panel("camera")
        c.page.locator("#p-camera").get_by_role("tab", name="Care").click()
        c.page.locator("#p-camera #r10-who").wait_for()
        _survey(s, sc["room"])
        _sleep(s, sc["usable"], "usable", "Usable.")
        _sleep(s, sc["cut"], "cut", "Not usable yet")
        _incline(s)
        _nebuliser(s)
        assert c.page.evaluate("window.__injErr || ''") == ""
        assert [w for w in s.writes if w[2].startswith("image/")] == []
        kept = [w[1] for w in s.writes if w[0] == "POST" and w[1] == "/v1/care/readings"]
        assert len(kept) == 8, (
            s.writes
        )  # the survey, two set-ups, four angles, the session: each a 201
        assert c.csp_violations() == []
    finally:
        c.close()


def test_the_scenes_are_held_out_and_planted() -> None:
    sc = scenes()
    assert sc["room"]["split"] == "held-out" and len(sc["room"]["truth"]) >= 2
    assert sc["usable"]["truth"]["usable"] is True and sc["cut"]["truth"]["reasons"] == ["bed_left"]
    assert Path(FIX / "rooms.mjs").is_file() and os.sep
