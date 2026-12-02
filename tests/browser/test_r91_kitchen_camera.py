# tests/browser/test_r91_kitchen_camera.py -- R9.1 builder E (docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 4.7,
# 4.9, 6, 9; D7, D8, D15; the approved mockups on r9-1-mockups @ a89e52f) in a real Chromium:
#   - D15: R9's Kitchen pane draws its amber chips with the console's data-status, so they show amber (red first)
#   - Camera -> Kitchen opens on the Kitchen camera (Photo coaches = R9's pane); the mockups' words in each state; every
#     place named from his list, never by the laptop; nothing that could hold a picture; his answers kept on his tap
#   - the boil-over banner said with Voice off and "Not boiling over" counted; the 10 s watchdog; cooking steps by voice
#     (Back, Next, "Jarvis, next"; "next" alone is no command); Helpers' tiffin lists and step tags
#   - the visual gate on every new screen, 390 x 844 and 1920 x 1080, Night and Day; with JARVIS_SHOTS_DIR set, each is
#     saved there as a PNG (builder E's were looked at beside the mockups)
# ruff: noqa: E501 -- JavaScript strings
from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any

import pytest
import test_r9_kitchen_pane as r9
from test_console import PHONE, Console
from test_r9_kitchen_pane import WIDE, wo
from test_ui_audit import NAMELESS_JS, WRAP_JS, _assert_clean
from ui_checks import DOM_CHECKS_JS, FINISH_ANIMATIONS_JS, install_mocks

pytestmark = pytest.mark.browser
browser = r9.browser  # R9's Chromium with the fake camera (one per file)

# the colour a chip shows, beside the colour the console's own token gives (a probe span styled with the token)
COLOUR_JS = """([sel, token]) => { const el = document.querySelector(sel); if (!el) return null;
  const probe = document.createElement('span'); probe.style.color = 'var(' + token + ')'; el.parentNode.append(probe);
  const out = { chip: getComputedStyle(el).color, token: getComputedStyle(probe).color, plain: getComputedStyle(el.parentNode).color };
  probe.remove(); return out; }"""


def colour(page: Any, sel: str, token: str) -> dict[str, str]:
    got = page.evaluate(COLOUR_JS, [sel, token])
    assert got is not None, sel
    return dict(got)


# ---- D15: R9's amber chips --------------------------------------------------------------------------------------------
def test_d15_the_kitchen_panes_amber_chip_uses_data_status_and_shows_amber(
    browser: Any, server_url: str, token: str
) -> None:
    k = r9.kit(browser, server_url, token)
    try:
        r9._to_state(k, "cant")  # "Can't read this one": an amber card, its chip amber
        sel = "#p-camera .r9-body .vt-card.r8-warn .rhead .vt-chip"
        k.page.locator(sel).first.wait_for()
        assert k.page.locator(sel).first.get_attribute("data-status") == "amber"
        got = colour(k.page, sel, "--amber-ink")
        assert got["chip"] == got["token"], got
        assert k.c.errors == [] and k.c.csp_violations() == []
    finally:
        k.c.close()


def test_d15_the_pantrys_running_low_and_use_soon_chips_show_amber_too(
    browser: Any, server_url: str, token: str
) -> None:
    k = r9.kit(browser, server_url, token)
    try:
        r9.helpers_kitchen(k)  # R9's pantry markers: "2 running low", "Use soon", "Running low"
        for sel in ("#p-helpers .r9-sum .vt-chip", "#p-helpers .r8-sess .hp-txt b .vt-chip"):
            k.page.locator(sel).first.wait_for()
            assert k.page.locator(sel).first.get_attribute("data-status") == "amber", sel
            got = colour(k.page, sel, "--amber-ink")
            assert got["chip"] == got["token"], (sel, got)
        assert k.c.errors == []
    finally:
        k.c.close()


# ---- Camera -> Kitchen -> Kitchen camera: the rig ----------------------------------------------------------------------------
# A made-up kitchen (the mockups' morning): no real person's data. Times are relative to the browser's own clock.
BOIL_OVER = "Your pot may boil over. Check the stove."
LOST_POT = "I can't see the pot now. Please watch it yourself."
EXTRA = "This is an extra warning only. It is not a fire or gas detector."
VOICE_GUIDED = (
    "Watching the pot isn't reliable enough yet, so I go step by step when you say 'Jarvis, next'."
)
SETUPS = [{"kind": "box", "slot": 1, "parts": 4, "beside": 1, "clips": 4, "small": 0, "lid": False}, {"kind": "prep", "slot": 1, "parts": 6, "beside": 0, "clips": 0, "small": 0, "lid": False},
          {"kind": "pot", "slot": 1, "parts": 0, "beside": 0, "clips": 0, "small": 0, "lid": False}, {"kind": "jar", "slot": 1, "parts": 0, "beside": 0, "clips": 0, "small": 0, "lid": False}]  # fmt: skip
LIST = {"n": 1, "box": 1, "label": "School tiffin", "items": [{"name": "Rice", "compartment": 1}, {"name": "Dal", "compartment": 2},
        {"name": "Cabbage thoran", "compartment": 3}, {"name": "Curd", "compartment": 4}, {"name": "Spoon", "beside": 1}]}  # fmt: skip
UPMA = {"id": "upma0001", "title": "Vegetable upma", "cuisine": "", "diet": "veg", "minutes": 25,
        "ingredients": [{"name": n, "grams": 50, "have": True} for n in ("Rava", "Onion", "Green chillies", "Ginger", "Carrot and beans", "Mustard seeds", "Curry leaves")],
        "steps": ["Heat the oil; add mustard seeds", "Add onion, green chillies, ginger and curry leaves; fry 2 minutes", "Add the carrot and beans; cook 3 minutes",
                  "Add 2 cups of water and salt; bring it to a boil", "Pour in the rava slowly, stirring", "Cover; rest 2 minutes off the heat"]}  # fmt: skip
PLAN = {"recipe": "upma0001", "spots": [1, 2, 3, 4, 5, 0, 6], "things": []}
TIFFIN_VIEW = [
    {"kind": "checklist", "item": i, "state": "warn" if i == "c4" else "ok", "text": "Paneer"}
    for i in ("c1", "c2", "c3", "c4", "b1")
]
VIEWS = {
    "tiffin": TIFFIN_VIEW,
    "latch": [{"kind": "checklist", "item": f"k{k}", "state": "warn" if k == 2 else "ok"} for k in (1, 2, 3, 4)],
    "prep": [{"kind": "checklist", "item": f"s{k}", "state": "ok" if k <= 5 else "wait"} for k in (1, 2, 3, 4, 5, 6)],
    "batter": [{"kind": "big", "n": 38, "word": "rise"}, {"kind": "big", "n": 46, "word": "bubbles"}, {"kind": "big", "n": 1, "word": "per hour"}],
    "boil-over": [{"kind": "line", "text": EXTRA}],
    "cook-steps": [{"kind": "tip", "text": VOICE_GUIDED}],
}  # fmt: skip
UNSURE = [
    {"kind": "checklist", "item": f"k{k}", "state": "wait" if k == 3 else "ok"}
    for k in (1, 2, 3, 4)
]
NOW_JS = "() => Date.now() / 1000"


class Cam:
    """One signed-in console with the kitchen camera's routes answered from `self.doc` and `self.views`."""

    def __init__(self, c: Console) -> None:
        self.c, self.page = c, c.page
        self.sent: list[tuple[str, str, Any]] = []
        self.reqs: list[tuple[str, str, bytes]] = []
        self.doc: dict[str, Any] = {
            "sealed": True,
            "camera": None,
            "rev": 1,
            "lists": [],
            "plans": [],
            "tags": [],
            "sessions": [],
        }
        self.views: dict[str, list[dict[str, Any]]] = {}
        self.at: dict[str, float] = {}
        self.ticking = True
        self.page.on(
            "request", lambda r: self.reqs.append((r.method, r.url, r.post_data_buffer or b""))
        )

    def route(self, pattern: str, answers: dict[str, Any]) -> None:
        def handle(route: Any) -> None:
            req = route.request
            path = "/" + req.url.split("//", 1)[-1].split("/", 1)[-1]
            if req.method != "GET":
                self.sent.append((req.method, path, json.loads(req.post_data or "null")))
            got = answers.get(req.method)
            status, reply = got(req) if callable(got) else (200, got if got is not None else {})
            route.fulfill(status=status, json=reply)

        self.page.route(pattern, handle)

    def live(self, _: Any) -> tuple[int, dict[str, Any]]:
        if (
            self.ticking and "boil-over" in self.views
        ):  # the laptop's boil-over view refreshes (D8's watchdog stays quiet)
            # PR #54: the machine's own clock (the browser's is the same, never pinned here), not
            # page.evaluate: a poll still in flight when its page closes must not fail the next test
            self.at["boil-over"] = time.time()
        return 200, {
            "views": [
                {
                    "use": u,
                    "track": 0,
                    "who": "me",
                    "camera": "kitchen_cam",
                    "at": self.at.get(u, 0),
                    "view": v,
                }
                for u, v in self.views.items()
            ]
        }

    def routes(self) -> None:
        self.route("**/v1/kitchen/camera", {"GET": lambda _: (200, self.doc)})
        self.route("**/v1/kitchen/camera/live", {"GET": self.live})
        self.route(
            "**/v1/kitchen/camera/sessions",
            {
                "POST": lambda req: (
                    201,
                    {
                        "session": dict(
                            json.loads(req.post_data), started=self.now(), until=self.now() + 60
                        )
                    },
                )
            },
        )
        self.route("**/v1/kitchen/camera/sessions/*", {"DELETE": {"stopped": True}})
        for path in ("answer", "dismiss"):
            self.route(f"**/v1/kitchen/camera/{path}", {"POST": {"kept": True}})
        self.route(
            "**/v1/kitchen/camera/lists/*",
            {"PUT": lambda req: (200, {"list": json.loads(req.post_data)})},
        )
        self.route(
            "**/v1/kitchen/camera/steps/*",
            {"PUT": lambda req: (200, {"steps": json.loads(req.post_data)})},
        )
        self.route(
            "**/v1/kitchen/camera/plans/*",
            {"PUT": lambda req: (200, {"plan": json.loads(req.post_data)})},
        )
        self.route("**/v1/helpers/kitchen", {"GET": dict(r9.KITCHEN_VIEW, recipes=[UPMA])})
        self.route(
            "**/v1/coach/results?*",
            {"GET": lambda _: (200, {"sealed": True, "keep_days": 90, "results": self.results()})},
        )
        self.route("**/v1/camera/spots", {"GET": {"rev": 3, "all_off": False, "rooms": [], "cameras": [{"id": "kitchen_cam", "kind": "home", "on": True, "spot": "kitchen"}]},
                                          "PUT": lambda req: (200, json.loads(req.post_data))})  # fmt: skip

    def now(self) -> float:
        return float(self.page.evaluate(NOW_JS))

    def close(self) -> None:
        """Drop the pretend routes first, so no poll in flight outlives its page (PR #54)."""
        self.page.unroute_all(behavior="ignoreErrors")
        self.c.close()

    def results(self) -> list[dict[str, Any]]:
        if not self.doc["sessions"]:
            return []
        t0 = self.now() - 10 * 3600
        return [{"id": f"ct_{h:012x}", "use": "batter", "session": "cs_000000000001", "who": "me", "kept_at": _iso(t0 + h * 3600),
                 "tally": {"rise": r, "bubbles": 4 * h, "hours": h, "per_hour": 2}} for h, r in enumerate((0, 1, 4, 9, 15, 21, 27, 31, 34, 36, 37))]  # fmt: skip

    def state(self, st: str) -> None:
        """none | ready | live | unsure | warn | steps (the mockups' states)."""
        if st == "none":
            return
        now = self.now()
        self.doc.update(camera={"id": "kitchen_cam", "on": True, "passed": True, "coach": True, "looking": st != "ready", "seen_at": now - 1320, "fps": 2, "setups": SETUPS},
                        lists=[LIST], plans=[PLAN])  # fmt: skip
        if st == "ready":
            return
        self.doc["sessions"] = [
            {
                "use": "prep",
                "slot": 1,
                "started": now - 360,
                "until": now + 3240,
                "recipe": "upma0001",
                "target": 100,
            },
            {
                "use": "batter",
                "slot": 1,
                "started": now - 36000,
                "until": now + 21600,
                "target": 100,
            },
            {
                "use": "boil-over",
                "slot": 1,
                "started": now - 960,
                "until": now + 6240,
                "target": 100,
            },
            {
                "use": "cook-steps",
                "slot": 1,
                "started": now - 540,
                "until": now + 6660,
                "recipe": "upma0001",
                "target": 100,
            },
        ]
        self.views = {u: list(v) for u, v in VIEWS.items()}
        if st == "unsure":
            self.views["latch"] = UNSURE
        if st == "warn":
            self.views["boil-over"] = [{"kind": "line", "text": BOIL_OVER}]
        self.at = {u: now - 30 for u in self.views}

    def open(self, st: str = "none") -> None:
        self.c.open()
        self.state(st)
        self.c.open_panel("camera")
        self.page.locator("#p-camera").get_by_role("tab", name="Kitchen").click()
        self.page.locator("#p-camera #r91-coaches").wait_for()
        if st not in ("none", "ready"):
            r9.until(
                self.page,
                lambda: self.page.locator("#p-camera #r91-found .vt-card").count() >= 4,
                "the cards",
            )

    def text(self) -> str:
        return str(self.page.locator("#p-camera .r91-kit").inner_text())

    def button(self, name: str, exact: bool = False) -> Any:
        return self.page.locator("#p-camera").get_by_role("button", name=name, exact=exact)

    def writes(self) -> list[tuple[str, str, Any]]:
        return [w for w in self.sent if w[0] != "GET"]


def _iso(t: float) -> str:
    import datetime as dt

    return dt.datetime.fromtimestamp(t, dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def cam(browser: Any, url: str, token: str, viewport: dict[str, int] = PHONE) -> Cam:
    c = Console(browser, url, token, viewport)
    c.page.add_init_script(wo.VOICE)
    install_mocks(c.page)
    k = Cam(c)
    k.routes()
    return k


# ---- the section: what it shows and does ------------------------------------------------------------------------------------
def test_kitchen_opens_on_the_kitchen_camera_and_photo_coaches_is_r9s_pane(
    browser: Any, server_url: str, token: str
) -> None:
    k = cam(browser, server_url, token)
    try:
        k.open("none")
        assert (
            k.page.locator("#r91-view-camera").is_checked()
            and not k.page.locator("#r91-view-photos").is_checked()
        )
        text = k.text()
        for words in ("The kitchen camera\u2019s pictures stay on the home laptop.", "No kitchen camera yet.", "about \u20b92,000", "Six coaches",
                      "Tiffin check", "Lid clips", "Prep checklist", "Batter rise", "Boil-over watch", "Cooking steps", EXTRA):  # fmt: skip
            assert words.lower() in text.lower(), words
        assert k.page.locator("#r91-coaches .vt-chip", has_text="Waits").count() == 6
        k.page.locator("#p-camera label.seg-opt", has_text="Photo coaches").click()
        k.page.locator("#p-camera .r9-pick .hp-row").first.wait_for()
        assert k.page.locator("#p-camera .r9-pick button[data-coach]").count() == 11
        assert k.page.locator("#p-camera .r91-camhost").is_hidden()
        assert k.writes() == [] and k.c.errors == [] and k.c.csp_violations() == []
    finally:
        k.close()


def test_the_ready_rows_and_set_ups_say_the_mockups_words(
    browser: Any, server_url: str, token: str
) -> None:
    k = cam(browser, server_url, token, WIDE)
    try:
        k.open("ready")
        r9.until(k.page, lambda: "School tiffin" in k.text(), "the rows")
        text = k.text()
        for words in ("Not looking", "Through the home kit \u00b7 Kitchen spot \u00b7 kitchen coaches allowed", "its stream is closed until a coach starts",
                      "Set-ups on the home laptop", "Tiffin box 1", "4 compartments \u00b7 1 beside \u00b7 4 clips", "Prep bowls", "6 spots", "Pot 1", "its rim",
                      "Batter jar 1", "3 marks", "localhost:8098/kitchen", "Box 1 \u00b7 your list \u201cSchool tiffin\u201d: 5 things", "Box 1 \u00b7 4 clips marked",
                      "Pick a saved recipe; 6 prep bowls marked", "Pot 1\u2019s rim marked \u00b7 watches for up to 2 hours", "Runs with Boil-over watch on the same pot",
                      "\u201cJarvis, cameras off\u201d ends them all at once."):  # fmt: skip
            assert words.lower() in text.lower(), words
        for name in (
            "Check Tiffin check",
            "Check Lid clips",
            "Start Prep checklist",
            "Start Batter rise",
            "Start Boil-over watch",
            "Start Cooking steps",
        ):
            assert k.button(name).is_visible(), name
        k.button("Check Tiffin check").click()
        r9.until(
            k.page,
            lambda: any(w[1] == "/v1/kitchen/camera/sessions" for w in k.writes()),
            "the start",
        )
        assert k.writes()[0] == (
            "POST",
            "/v1/kitchen/camera/sessions",
            {"use": "tiffin", "slot": 1, "list_no": 1},
        )
        assert k.c.errors == []
    finally:
        k.close()


def test_what_they_found_names_places_from_his_list_never_from_the_laptop(
    browser: Any, server_url: str, token: str
) -> None:
    k = cam(browser, server_url, token, WIDE)
    try:
        k.open("live")
        r9.until(k.page, lambda: "Missing: curd." in k.text(), "the tiffin card")
        text = k.text()
        for words in ("Camera on", "Watching for 4 coaches \u00b7 2 frames a second", "Missing 1", "compartment 4, curd, looks empty", "Rice", "Cabbage thoran",
                      "Spoon, beside", "3 of 4 clips latched. Clip 2, on the right, is open.", "5 of 7", "Mustard seeds", "No bowl: tick it", "Curry leaves",
                      "Bowl 6 is still empty", "+38 %", "46", "Calm. Watching pot 1", "Step 1 of 6", VOICE_GUIDED):  # fmt: skip
            assert words.lower() in text.lower(), words
        assert (
            "paneer" not in text.lower()
        )  # the laptop's word is never shown: his list names compartment 4
        assert (
            k.page.locator("#p-camera .r91-kit")
            .locator("img, canvas, video, picture, iframe, object, embed")
            .count()
            == 0
        )
        k.button("Confirm: curd is missing").click()
        r9.until(k.page, lambda: any(w[1].endswith("/answer") for w in k.writes()), "the answer")
        assert (
            "POST",
            "/v1/kitchen/camera/answer",
            {"use": "tiffin", "part": "c4", "answer": "missing"},
        ) in k.writes()
        r9.until(k.page, lambda: "Kept your answer." in k.text(), "kept")
        pictures = [
            u for m, u, b in k.reqs if any(x in b for x in wo.IMAGE_MARKS) or len(b) > 64 * 1024
        ]
        assert pictures == [] and k.c.errors == [] and k.c.csp_violations() == []
    finally:
        k.close()


def test_please_look_at_a_clip_asks_him_and_keeps_his_answer(
    browser: Any, server_url: str, token: str
) -> None:
    k = cam(browser, server_url, token)
    try:
        k.open("unsure")
        r9.until(k.page, lambda: "Please look at clip 3." in k.text(), "the question")
        assert k.page.locator("#r91-latch").get_attribute("role") == "alert"
        k.button("Clip 3 is shut").click()
        r9.until(k.page, lambda: any(w[1].endswith("/answer") for w in k.writes()), "the answer")
        assert (
            "POST",
            "/v1/kitchen/camera/answer",
            {"use": "latch", "part": "k3", "answer": "shut"},
        ) in k.writes()
    finally:
        k.close()


def test_the_boil_over_banner_is_said_with_voice_off_and_not_boiling_over_is_counted(
    browser: Any, server_url: str, token: str
) -> None:
    k = cam(browser, server_url, token, WIDE)
    try:
        k.open("live")
        k.button("Voice on").click()  # Voice off before the warning comes
        assert k.button("Voice off").get_attribute("aria-pressed") == "false"
        k.page.evaluate("window.__said.length = 0")
        k.views["boil-over"] = [{"kind": "line", "text": BOIL_OVER}]
        k.at["boil-over"] = k.now()
        alarm = k.page.locator(".r91-alarm[role='alert']")
        alarm.wait_for()
        r9.until(
            k.page, lambda: BOIL_OVER in k.page.evaluate("window.__said"), "the line said aloud"
        )
        words = alarm.inner_text()
        for w in (
            "BOIL-OVER WARNING",
            BOIL_OVER,
            "Said aloud now, even with Voice off, and sent to your phone \u00b7 pot 1.",
            EXTRA,
            "JARVIS never controls the stove.",
        ):
            assert w.lower() in words.lower(), w
        assert k.page.evaluate("window.__said") == [BOIL_OVER]  # once now; again only after 20 s
        assert k.page.locator(
            "#r91-boil .r91-urgent[role='alert']"
        ).is_visible()  # the card says it too, first
        assert k.page.locator("#r91-found > .vt-card").first.get_attribute("id") == "r91-boil"
        alarm.get_by_role("button", name="Not boiling over").click()
        r9.until(k.page, lambda: any(w[1].endswith("/dismiss") for w in k.writes()), "counted")
        assert ("POST", "/v1/kitchen/camera/dismiss", {"use": "boil-over"}) in k.writes()
        r9.until(k.page, lambda: alarm.is_hidden(), "the banner goes")
        assert k.c.errors == []
    finally:
        k.close()


def test_the_watchdog_says_it_cant_see_the_pot_with_voice_off(
    browser: Any, server_url: str, token: str
) -> None:
    k = cam(browser, server_url, token)
    try:
        k.ticking = (
            False  # the laptop's views stop: the same view, never newer (its time never moves)
        )
        k.open("live")
        k.button("Voice on").click()
        k.page.evaluate("window.__said.length = 0")
        r9.until(
            k.page, lambda: LOST_POT in k.page.evaluate("window.__said"), "the lost-pot line", 30
        )
        assert k.page.evaluate("window.__said") == [LOST_POT]
        assert "No view of the pot" in k.text() and LOST_POT in k.text()
    finally:
        k.close()


def test_cooking_steps_go_by_voice_next_back_and_jarvis_next(
    browser: Any, server_url: str, token: str
) -> None:
    k = cam(browser, server_url, token)
    try:
        k.open("steps")
        card = k.page.locator("#r91-steps")
        card.scroll_into_view_if_needed()
        assert "STEP 1 OF 6" in card.inner_text().upper() and VOICE_GUIDED in card.inner_text()
        k.page.evaluate("window.__said.length = 0")
        k.button("Next step").click()
        r9.until(k.page, lambda: "STEP 2 OF 6" in card.inner_text().upper(), "step 2")
        assert k.page.evaluate("window.__said") == [UPMA["steps"][1]]  # Voice on: the step is said
        got = k.page.evaluate(
            "() => window.JarvisVoiceCommands.handle('Jarvis, next', {source: 'voice', state: 'listening'})"
        )
        assert got["handled"] is True and got["id"] == "kitchen.next"
        r9.until(k.page, lambda: "STEP 3 OF 6" in card.inner_text().upper(), "step 3")
        alone = k.page.evaluate(
            "() => window.JarvisVoiceCommands.handle('next', {source: 'voice', state: 'listening'})"
        )
        assert alone["handled"] is False  # "next" alone is never a command
        k.button("Back a step").click()
        r9.until(k.page, lambda: "STEP 2 OF 6" in card.inner_text().upper(), "back")
        assert k.page.locator("#r91-steps .r9-steps li[aria-current='step']").count() == 1
        assert k.writes() == []
    finally:
        k.close()


def test_helpers_tiffin_lists_keep_his_words_and_the_steps_tags(
    browser: Any, server_url: str, token: str
) -> None:
    k = cam(browser, server_url, token)
    try:
        k.state("ready")
        helpers_tiffin(k)
        sec = k.page.locator("#r91-lists")
        text = sec.inner_text()
        for words in (
            "Tiffin lists",
            "Rice",
            "Cabbage thoran",
            "Your words",
            "found by name too",
            "Your words stay sealed in JARVIS.",
        ):
            assert words.lower() in text.lower(), words
        add = sec.get_by_label("Add an item")
        add.fill("napkin")
        add.press("Enter")
        sec.get_by_label("Where napkin goes").select_option("b1")
        sec.get_by_role("button", name="Save list").click()
        r9.until(
            k.page,
            lambda: any(w[1] == "/v1/kitchen/camera/lists/1" for w in k.writes()),
            "the list",
        )
        put = next(w for w in k.writes() if w[1] == "/v1/kitchen/camera/lists/1")
        assert put[2]["box"] == 1 and put[2]["label"] == "School tiffin"
        assert (
            put[2]["items"][-1] == {"name": "napkin", "beside": 1}
            and {"name": "Curd", "compartment": 4} in put[2]["items"]
        )
        tags = k.page.locator("#r91-tags")
        tags.locator("summary").first.click()
        tags.get_by_label("Step 1: what the camera looks for").select_option("added")
        tags.get_by_role("button", name="Save what the camera looks for in Vegetable upma").click()
        r9.until(
            k.page,
            lambda: any(w[1] == "/v1/kitchen/camera/steps/upma0001" for w in k.writes()),
            "the tags",
        )
        tag = next(w for w in k.writes() if w[1] == "/v1/kitchen/camera/steps/upma0001")
        assert tag[2] == {"events": ["added", "none", "none", "none", "none", "none"]}
        assert k.c.errors == []
    finally:
        k.close()


def helpers_tiffin(k: Cam) -> None:
    k.c.open()
    k.c.open_panel("helpers")
    k.page.locator("#p-helpers").get_by_role("tab", name="Kitchen").click()
    k.page.locator("#r91-lists").wait_for()


# ---- the visual gate and the screenshots (compare with the mockups by eye) ----------------------------------------------------
SHOT_STATES = ("none", "ready", "live", "unsure", "warn", "steps", "lists")


def _scroll(k: Cam, css: str) -> None:
    """Scroll a card into view, again if it was redrawn meanwhile (PR #54: the camera's details
    arrive just after the section opens, and the card is redrawn once with them)."""
    from playwright.sync_api import Error as PlaywrightError  # never at the top (test_r131_i1_ci)

    loc = k.page.locator(css)
    for attempt in range(3):
        loc.wait_for()
        try:
            loc.scroll_into_view_if_needed(timeout=5000)
            return
        except PlaywrightError as exc:
            if "not attached" not in str(exc) or attempt == 2:
                raise


def _to(k: Cam, state: str) -> list[str]:
    if state == "lists":
        k.state("ready")
        helpers_tiffin(k)
        _scroll(k, "#r91-lists")
        return ["#p-helpers .hp-pane:not([hidden])"]
    k.open(state)
    if state == "warn":
        k.page.locator(".r91-alarm[role='alert']").wait_for()
        return ["#p-camera .hp-pane:not([hidden])", ".r91-alarm"]
    target = {
        "none": "#r91-cam",
        "ready": "#r91-cam",
        "live": "#r91-found",
        "unsure": "#r91-latch",
        "steps": "#r91-steps",
    }[state]
    _scroll(k, "#p-camera " + target)
    return ["#p-camera .hp-pane:not([hidden])"]


@pytest.mark.parametrize("surface", ["night", "day"])
@pytest.mark.parametrize("vp", [PHONE, WIDE], ids=["phone", "wide"])
@pytest.mark.parametrize("state", SHOT_STATES)
def test_every_new_screen_passes_the_visual_gate(
    browser: Any, server_url: str, token: str, state: str, vp: dict[str, int], surface: str
) -> None:
    size = "phone" if vp is PHONE else "wide"
    k = cam(browser, server_url, token, vp)
    try:
        if surface == "day":
            k.c.open()
            k.c.choose_day()
        sels = _to(k, state)
        if (
            surface == "day"
            and k.page.evaluate("document.documentElement.dataset.surface") != "day"
        ):
            k.c.choose_day()
        k.page.evaluate(FINISH_ANIMATIONS_JS)
        for sel in sels:
            _assert_clean(
                k.page.evaluate(DOM_CHECKS_JS, sel),
                k.page.evaluate(NAMELESS_JS, sel),
                k.page.evaluate(WRAP_JS, sel),
                size,
                f"kitchen camera {state} {size} {surface} {sel}",
            )
        shots = os.environ.get("JARVIS_SHOTS_DIR", "")
        if shots:
            Path(shots).mkdir(parents=True, exist_ok=True)
            k.page.screenshot(path=str(Path(shots) / f"r91-{state}-{size}-{surface}.png"))
        assert k.c.errors == [] and k.c.csp_violations() == []
    finally:
        k.close()
