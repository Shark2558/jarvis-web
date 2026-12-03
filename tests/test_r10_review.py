# tests/test_r10_review.py -- R10's combined security and code review
# (docs/plans/r10-integration/REVIEW.md): each finding fixed by the review, its test written red
# first. Every name and number here is made up.
from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import SecretStr
from r10_fakes import UID, Clock, FakeSkin, care_store, tally

from jarvis.api.care import CareApp
from jarvis.api.r10_wiring import install_r10_routes
from jarvis.coach.care.ports import Refused
from jarvis.coach.care.skin import SkinService
from jarvis.config import Settings
from jarvis.keyring import Keyring
from jarvis.tools.audit import AuditLog

TOKEN = "r10-review-made-up-token"
AUTH = {"Authorization": f"Bearer {TOKEN}"}
KEY = bytes(range(121, 153))  # a made-up token key: never a real one
PICTURE = "data:image/jpeg;base64,AAAA"


class Perms:
    """A passkey check that always passes (the route's own checks are under test)."""

    async def check_purpose(self, uid: str, purpose: str, target: str, proof: Any) -> str:
        return "passkey ab12cd34"


def _client(settings: Settings, care: CareApp) -> TestClient:
    app = FastAPI()
    app.state.settings = settings.model_copy(update={"env": "prod", "api_token": SecretStr(TOKEN)})
    app.state.permissions = Perms()
    install_r10_routes(app)
    app.state.care = care
    return TestClient(app)


# ---- LOW: skin's two writes take their own keys only, as a reading does --------------------------
async def test_a_skin_result_with_anything_but_who_and_its_tally_is_refused_whole() -> None:
    skin = SkinService(care_store(Keyring(KEY)), audit=AuditLog(), now=Clock())
    door = await skin.open(UID, "me")
    for extra in ({"photo": PICTURE}, {"points": [[0.4, 0.5]]}, {"note": "his words"}):
        with pytest.raises(Refused):
            await skin.keep(UID, "me", door, {"who": "me", "tally": tally("skin"), **extra})
    assert await skin.list(UID, "me", door) == []  # nothing kept, not even the numbers
    kept = await skin.keep(UID, "me", door, {"who": "me", "tally": tally("skin")})
    assert [r.id for r in await skin.list(UID, "me", door)] == [kept.id]


def test_skins_door_takes_whose_skin_and_the_proof_only(settings: Settings) -> None:
    store = care_store(Keyring(KEY))
    with _client(settings, CareApp(store, skin=FakeSkin(store))) as c:
        bad = c.post("/v1/care/skin/open", headers=AUTH, json={"who": "me", "photo": PICTURE})
        assert (bad.status_code, bad.json()["error"]) == (422, "bad_request")
        good = c.post("/v1/care/skin/open", headers=AUTH, json={"who": "me"})
        assert good.status_code == 200, good.text


# ---- MEDIUM: every source file R10 changed stays under the 800-line ceiling ----------------------
ROOT = Path(__file__).resolve().parents[1]
STATIC = "src/jarvis/api/static/"
CARE = "src/jarvis/coach/care/"
R10_SOURCES = (  # `git diff --name-only origin/main...HEAD`, its source files (R9's lesson)
    "deploy/home/setup-windows.ps1", "scripts/docs/adds_traceability.py", "src/jarvis/__init__.py",
    *(f"src/jarvis/api/{n}.py" for n in ("app", "camera_spots", "care", "console",
                                          "console_r10_assets", "personal", "r10_wiring",
                                          "tick_wiring")),
    *(STATIC + n for n in ("console-camera-panel.js", "console-care.css", "console-coach-bp.js",
                           "console-coach-care-checks.js", "console-coach-care-people.js",
                           "console-coach-care.js", "console-coach-fallsurvey.js",
                           "console-coach-incline.js", "console-coach-kitchen-camera.js",
                           "console-coach-nebuliser.js", "console-coach-skin.js",
                           "console-coach-sleepcam.js", "console-coach-thermo.js",
                           "console-coach-tilt.js", "console-permissions.js",
                           "console-r7-links.js", "console-r7.js", "console-vision-r8.js",
                           "console-vision.js")),
    *(f"{CARE}{n}.py" for n in ("__init__", "consent", "falls", "models", "nebuliser", "people",
                                "ports", "privacy", "readings", "setups", "skin", "store",
                                "thermo", "words")),
    "src/jarvis/buildbook/gen/modules.py", "src/jarvis/coach/bp.py",
    "src/jarvis/coach/kitchen/sessions.py", "src/jarvis/coach/store.py",
    "src/jarvis/coach/tools.py", "src/jarvis/coach/usecases.py", "src/jarvis/config_coach.py",
    "src/jarvis/homebridge/camcheck.py", "src/jarvis/keyring.py", "src/jarvis/mobile/ports.py",
    "src/jarvis/permissions/models.py", "src/jarvis/permissions/service.py",
    "src/jarvis/vision/results.py",
)  # fmt: skip
CEILING = 800


def test_every_source_file_r10_changed_stays_under_the_800_line_ceiling() -> None:
    assert len(R10_SOURCES) == len(set(R10_SOURCES)) == 57
    sizes = {n: len((ROOT / n).read_text("utf-8").splitlines()) for n in R10_SOURCES}
    assert {n: s for n, s in sizes.items() if s > CEILING} == {}


# ---- LOW (the Book writer's note): the roadmap names no next build until he chooses -------------
GUIDE = ROOT / "docs" / "architecture" / "JARVIS-Architecture.md"
BOOK = ROOT / "src" / "jarvis" / "buildbook" / "book"
PLANNED = (
    BOOK / "pages" / "pg_chapter_planned.md",
    BOOK / "narration" / "story_planned.md",
    BOOK / "flows" / "pg_chapter_planned.json",
)
WAITS = ("rows 279 and 280", "list of devices", "gesture control", "3D maps", "wardrobe extras")
NAMED_NEXT = (  # the words that named it next (the Book step's)
    "next the medicine station", "next comes the medicine station", "next: the medicine",
    "right after", "first on the roadmap now comes", "at the top of the list",
)  # fmt: skip


def test_the_roadmap_names_no_next_build_until_the_owner_chooses() -> None:
    from jarvis.buildbook.gen import facts_guide

    text = GUIDE.read_text("utf-8")
    assert facts_guide.roadmap(text)[:2] == ("Nothing decided yet", "Later")
    first = next(ln for ln in text[text.index("## 11. Roadmap") :].splitlines() if ln.startswith(
        "| Nothing decided yet |"))  # fmt: skip
    assert all(w in first for w in WAITS), first
    for path in PLANNED:  # the planned chapter, its narration and its flowchart say the same
        words = " ".join(path.read_text("utf-8").lower().split())
        assert not [s for s in NAMED_NEXT if s in words], path.name


# ---- LOW (the Book writer's note): the releases merged before R9.1 went live are called live -----
LIVE = ("R5.2", "R7", "R11.1", "R13", "R13.1", "R14", "R18")  # their cards (PRs #30 to #45)
OPENING = (*LIVE, "R6.3.1")  # and the guide's opening (PR #41)


def test_no_card_of_a_live_release_says_not_yet_deployed() -> None:
    text = GUIDE.read_text("utf-8")
    body = text[: text.index("## Change log")]  # the change log is history
    cards = [ln for ln in body.splitlines() if ln.startswith("| What it does | Built in R")]
    for label in LIVE:
        heads = (f"| What it does | Built in {label} (", f"| What it does | Built in {label},")
        mine = [ln for ln in cards if ln.startswith(heads)]
        assert mine and not [ln[:70] for ln in mine if "not yet deployed" in ln], label
    opening = " ".join(body[: body.index("For engineers")].split())
    for part in opening.split(", and release ")[1:]:  # "R18, "Calls from your laptop" ... live"
        if part.split(",")[0] in OPENING:
            assert "not yet deployed" not in part, part[:70]
