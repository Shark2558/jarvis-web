# tests/test_r51_console_assets_linked.py -- R5.1 I1 (Part A review): every console stylesheet and
# script in the static folder is BOTH linked from console.html AND served by the /static
# allow-list (`api/console.APP_ASSETS`). R4 shipped four panel scripts whose CSS was never linked;
# this fails the build the next time a file is added to the folder but not wired.
from __future__ import annotations

import re
from pathlib import Path

import pytest

from jarvis.api.book_read import READ_ASSETS
from jarvis.api.console import APP_ASSETS

STATIC = Path(__file__).resolve().parents[1] / "src" / "jarvis" / "api" / "static"
HTML = (STATIC / "console.html").read_text(encoding="utf-8")
BOOK_HTML = (STATIC / "book.html").read_text(encoding="utf-8")  # R6: the show page, /book/show
READ_HTML = (STATIC / "book-read.html").read_text(encoding="utf-8")  # R6.4: the full book's page
# Loaded by other code, never by a tag in the page (each still has to be allow-listed):
NOT_IN_PAGE = {
    "console-3d-scenes.js": ("console-3d.js", "import('./console-3d-scenes.js')"),
    "console-sw.js": ("console-alerts.js", "'/static/console-sw.js'"),  # the service worker
    # R6 D15: the show's scene modules, imported by its 3D engine
    "console-book-scenes.js": ("console-book-3d.js", "import('./console-book-scenes.js')"),
    "console-book-scenes-flow.js": (
        "console-book-3d.js",
        "import('./console-book-scenes-flow.js')",
    ),
    "console-book-scenes-data.js": (
        "console-book-3d.js",
        "import('./console-book-scenes-data.js')",
    ),
    # R11 D19: the Helpers panel's shell loads its stylesheet and the four parts' tab modules
    "console-helpers.css": ("console-helpers.js", "'/static/console-helpers.css'"),
    "console-helpers-today.js": ("console-helpers.js", "import('./console-helpers-today.js')"),
    "console-helpers-house.js": ("console-helpers.js", "import('./console-helpers-house.js')"),
    "console-helpers-nudges.js": ("console-helpers.js", "import('./console-helpers-nudges.js')"),
    "console-helpers-kitchen.js": ("console-helpers.js", "import('./console-helpers-kitchen.js')"),
    # R11.1: one loader in the page brings the four parts' modules and stylesheets
    "console-r111-plan.js": ("console-r111.js", "import('./console-r111-plan.js')"),
    "console-r111-files.js": ("console-r111.js", "import('./console-r111-files.js')"),
    "console-r111-photos.js": ("console-r111.js", "import('./console-r111-photos.js')"),
    "console-r111-look.js": ("console-r111.js", "import('./console-r111-look.js')"),
    "console-r111-plan.css": ("console-r111.js", "'/static/console-r111-plan.css'"),
    "console-r111-files.css": ("console-r111.js", "'/static/console-r111-files.css'"),
    "console-r111-photos.css": ("console-r111.js", "'/static/console-r111-photos.css'"),
    "console-r111-look.css": ("console-r111.js", "'/static/console-r111-look.css'"),
    # R7 I0: the loader console-r7.js (one line in the page) brings the parts' modules and styles
    "console-r7-send.js": ("console-r7.js", "import('./console-r7-send.js')"),
    "console-vision.js": ("console-r7.js", "import('./console-vision.js')"),
    "console-r7-links.js": ("console-r7.js", "import('./console-r7-links.js')"),
    "console-r7-share.js": ("console-r7.js", "import('./console-r7-share.js')"),
    "console-camera.js": ("console-r7.js", "import('./console-camera.js')"),
    "console-camera-panel.js": ("console-r7.js", "import('./console-camera-panel.js')"),
    "console-r7-phone.js": ("console-r7.js", "import('./console-r7-phone.js')"),
    "console-r7-lock.js": ("console-r7.js", "import('./console-r7-lock.js')"),
    "console-r7-sos.js": ("console-r7.js", "import('./console-r7-sos.js')"),
    "console-r7-share.css": ("console-r7.js", "'/static/console-r7-share.css'"),
    "console-camera.css": ("console-r7.js", "'/static/console-camera.css'"),
    "console-r7-phone.css": ("console-r7.js", "'/static/console-r7-phone.css'"),
    "console-r7-sos.css": ("console-r7.js", "'/static/console-r7-sos.css'"),
    "console-helpers-watch.js": ("console-helpers.js", "import('./console-helpers-watch.js')"),
    # R13 I0 (docs/plans/r13-wardrobe.md seam 12): the Helpers frame, the tab and the R7 loader
    "console-helpers-wardrobe.js": (
        "console-helpers.js",
        "import('./console-helpers-wardrobe.js')",
    ),
    "console-wardrobe-pieces.js": (
        "console-helpers-wardrobe.js",
        "import('./console-wardrobe-pieces.js')",
    ),
    "console-wardrobe-scan.js": ("console-r7.js", "import('./console-wardrobe-scan.js')"),
    "console-vision-r13.js": ("console-vision.js", "import('./console-vision-r13.js')"),
    "console-wardrobe-words.js": (
        "console-wardrobe-scan.js",
        "import('./console-wardrobe-words.js')",
    ),
    "console-wardrobe.css": ("console-r7.js", "'/static/console-wardrobe.css'"),
    # R13.1 I0 (docs/plans/r13-1-try-on.md seam 9): Try it on, from the Wardrobe tab; B and D keep
    # these loads when they replace I0's stubs (a static import or a dynamic one: the path quoted)
    "console-tryon.js": ("console-helpers-wardrobe.js", "import('./console-tryon.js')"),
    "console-tryon-list.js": ("console-tryon.js", "'./console-tryon-list.js'"),
    "console-tryon-form.js": ("console-tryon.js", "'./console-tryon-form.js'"),  # I1's split
    "console-tryon-me.js": ("console-tryon.js", "'./console-tryon-me.js'"),
    "console-tryon-3d.js": ("console-tryon.js", "'./console-tryon-3d.js'"),
    "console-tryon-photo.js": ("console-tryon-me.js", "'./console-tryon-photo.js'"),
    "console-tryon-glb.js": ("console-tryon-3d.js", "'./console-tryon-glb.js'"),
    "console-tryon-cloth.js": ("console-tryon-3d.js", "'./console-tryon-cloth.js'"),
    "console-tryon.css": ("console-r7.js", "'/static/console-tryon.css'"),
    "console-tryon-card.js": ("console-r7.js", "import('./console-tryon-card.js')"),  # row 388
    # R6.3.1 F: the Full book's flowcharts; R6.4 A: imported by the full book's page (/book/read)
    "console-book-flow.js": ("console-book-read-page.js", "from './console-book-flow.js'"),
    "console-book-flow-layout.js": ("console-book-flow.js", "'./console-book-flow-layout.js'"),
    # R6.4 (docs/plans/r6-4-integration/I0-NOTES.md section 7): the reader's modules (A) and the
    # player's effects (B), imported by the two modules book-read.html loads
    "console-book-read-app.js": ("console-book-read.js", "from './console-book-read-app.js'"),
    "console-book-read-data.js": ("console-book-read-app.js", "from './console-book-read-data.js'"),
    "console-book-read-page.js": ("console-book-read-app.js", "from './console-book-read-page.js'"),
    "console-book-read-rail.js": ("console-book-read-app.js", "from './console-book-read-rail.js'"),
    "console-book-read-search.js": (
        "console-book-read-app.js",
        "from './console-book-read-search.js'",
    ),
    "console-book-fx.js": ("console-book-chapter.js", "from './console-book-fx.js'"),
    # R6.4 B, joined at I1: the player's view and the effects engine's parts (ES modules)
    "console-book-chapter-view.js": (
        "console-book-chapter.js",
        "from './console-book-chapter-view.js'",
    ),
    "console-book-fx-plan.js": ("console-book-fx.js", "from './console-book-fx-plan.js'"),
    "console-book-fx-chart.js": ("console-book-fx.js", "from './console-book-fx-chart.js'"),
    "console-book-fx-cards.js": ("console-book-fx.js", "from './console-book-fx-cards.js'"),
    # R18 E: the Calls panel, loaded by the R7 loader; it brings its stylesheet and its parts
    "console-calls.js": ("console-r7.js", "import('./console-calls.js')"),
    "console-calls.css": ("console-calls.js", "'/static/console-calls.css'"),
    "console-calls-api.js": ("console-calls.js", "from './console-calls-api.js'"),
    "console-calls-shapes.js": ("console-calls.js", "from './console-calls-shapes.js'"),
    "console-calls-card.js": ("console-calls.js", "from './console-calls-card.js'"),
    "console-calls-list.js": ("console-calls.js", "from './console-calls-list.js'"),
    "console-calls-form.js": ("console-calls.js", "from './console-calls-form.js'"),
    "console-calls-live.js": ("console-calls.js", "from './console-calls-live.js'"),
    "console-calls-langs.js": ("console-calls.js", "from './console-calls-langs.js'"),
    "console-calls-settings.js": ("console-calls.js", "from './console-calls-settings.js'"),
    "console-calls-vitals.js": ("console-calls.js", "from './console-calls-vitals.js'"),
    "console-calls-audio.js": ("console-calls-live.js", "from './console-calls-audio.js'"),
    # R5.2 V3: Voice -> Your voice and the voice session, brought by the R7 loader
    "console-voice-session.js": ("console-r7.js", "import('./console-voice-session.js')"),
    "console-voice-session.css": ("console-r7.js", "'/static/console-voice-session.css'"),
    # R8 I0 (docs/plans/r8-vision.md S3): pose v2's and hands' bodies, imported by the engine
    "console-vision-r8.js": ("console-vision.js", "import('./console-vision-r8.js')"),
    "console-coach-desk.js": ("console-r7.js", "import('./console-coach-desk.js')"),
    "console-coach-workout.js": ("console-r7.js", "import('./console-coach-workout.js')"),
    "console-camera-setup.js": ("console-r7.js", "import('./console-camera-setup.js')"),
    "console-dock-edit.js": ("console-r7.js", "import('./console-dock-edit.js')"),
    "console-coach.css": ("console-r7.js", "'/static/console-coach.css'"),
    "console-camera-setup.css": ("console-camera-setup.js", "'/static/console-camera-setup.css'"),
    "console-dock-edit.css": ("console-dock-edit.js", "'/static/console-dock-edit.css'"),
    "console-dock-layout.js": ("console-dock-edit.js", "from './console-dock-layout.js'"),
    "console-vision-check.js": ("console-camera-setup.js", "import('./console-vision-check.js')"),
    # R8 I0: the panes' renderer, the shared geometry, the reading rule and the use cases
    "console-coach-geom.js": ("console-coach-desk.js", "import('./console-coach-geom.js')"),
    "console-coach-view.js": ("console-coach-desk.js", "import('./console-coach-view.js')"),
    "console-coach-bp.js": ("console-coach-desk.js", "import('./console-coach-bp.js')"),
    "console-coach-bpcard.js": ("console-coach-desk.js", "import('./console-coach-bpcard.js')"),
    "console-coach-reaction.js": ("console-coach-desk.js", "import('./console-coach-reaction.js')"),
    "console-coach-breath.js": ("console-coach-desk.js", "import('./console-coach-breath.js')"),
    "console-coach-water.js": ("console-coach-desk.js", "import('./console-coach-water.js')"),
    "console-coach-handrehab.js": (
        "console-coach-desk.js",
        "import('./console-coach-handrehab.js')",
    ),
    "console-coach-reach.js": ("console-coach-desk.js", "import('./console-coach-reach.js')"),
    "console-coach-reps.js": ("console-coach-workout.js", "import('./console-coach-reps.js')"),
    "console-coach-warmup.js": ("console-coach-workout.js", "import('./console-coach-warmup.js')"),
    "console-coach-band.js": ("console-coach-workout.js", "import('./console-coach-band.js')"),
    "console-coach-form.js": ("console-coach-workout.js", "import('./console-coach-form.js')"),
    "console-coach-yoga.js": ("console-coach-workout.js", "import('./console-coach-yoga.js')"),
    "console-coach-plank.js": ("console-coach-workout.js", "import('./console-coach-plank.js')"),
    "console-coach-space.js": ("console-coach-workout.js", "import('./console-coach-space.js')"),
    "console-coach-balance.js": (
        "console-coach-workout.js",
        "import('./console-coach-balance.js')",
    ),
    "console-coach-boxing.js": ("console-coach-workout.js", "import('./console-coach-boxing.js')"),
    "console-coach-agility.js": (
        "console-coach-workout.js",
        "import('./console-coach-agility.js')",
    ),
    "console-coach-pilates.js": (
        "console-coach-workout.js",
        "import('./console-coach-pilates.js')",
    ),
    "console-coach-taichi.js": ("console-coach-workout.js", "import('./console-coach-taichi.js')"),
    "console-coach-jump.js": ("console-coach-workout.js", "import('./console-coach-jump.js')"),
    "console-coach-dance.js": ("console-coach-workout.js", "import('./console-coach-dance.js')"),
    "console-coach-handstand.js": (
        "console-coach-workout.js",
        "import('./console-coach-handstand.js')",
    ),
    "console-coach-kettlebell.js": (
        "console-coach-workout.js",
        "import('./console-coach-kettlebell.js')",
    ),
    "console-coach-partner.js": (
        "console-coach-workout.js",
        "import('./console-coach-partner.js')",
    ),
    "console-coach-walk.js": ("console-coach-workout.js", "import('./console-coach-walk.js')"),
    "console-coach-sitstand.js": (
        "console-coach-workout.js",
        "import('./console-coach-sitstand.js')",
    ),
    "console-coach-meal.js": ("console-coach-workout.js", "import('./console-coach-meal.js')"),
    # R9 I0 (docs/plans/r9-kitchen.md S3, S11): measure's body, the Kitchen pane, its parts, its
    # stylesheet, the use cases and the seal's pure rule (E keeps these loads in the pane)
    "console-vision-r9.js": ("console-vision.js", "import('./console-vision-r9.js')"),
    "console-coach-kitchen.js": ("console-r7.js", "import('./console-coach-kitchen.js')"),
    **{
        name: ("console-coach-kitchen.js", f"import('./{name}')")
        for name in (
            *("console-coach-kitchen-meal.js", "console-coach-kitchen-measure.js"),
            *("console-coach-dish.js", "console-coach-plate.js", "console-coach-label.js"),
            *("console-coach-fridge.js", "console-coach-fill.js", "console-coach-ripe.js"),
            *("console-coach-trim.js", "console-coach-browning.js", "console-coach-gasket.js"),
            *("console-coach-basket.js", "console-coach-jar.js"),
        )
    },
    "console-kitchen.css": ("console-coach-kitchen.js", "'/static/console-kitchen.css'"),
    # R9 I0 (S16, row 400): the one speak(); the Workout pane imports it too from builder E's change
    "console-voice-safety.js": ("console-coach-kitchen.js", "import('./console-voice-safety.js')"),
    # R9.1 I0 (S13): the Kitchen camera section (E) and its places
    "console-coach-kitchen-camera.js": (
        "console-coach-kitchen.js",
        "import('./console-coach-kitchen-camera.js')",
    ),
    "console-kitchen-camera.css": (
        "console-coach-kitchen-camera.js",
        "'/static/console-kitchen-camera.css'",
    ),
    # R10 I0 (docs/plans/r10-care.md S7, S11): the Care pane, its parts, its stylesheet, the six
    # use cases and the tilt's pure rule (D keeps these loads in the pane)
    "console-coach-care.js": ("console-r7.js", "import('./console-coach-care.js')"),
    **{
        name: ("console-coach-care.js", f"import('./{name}')")
        for name in (
            *("console-coach-care-people.js", "console-coach-care-checks.js"),
            *("console-coach-thermo.js", "console-coach-fallsurvey.js", "console-coach-skin.js"),
            *("console-coach-sleepcam.js", "console-coach-incline.js", "console-coach-tilt.js"),
            "console-coach-nebuliser.js",
        )
    },
    "console-care.css": ("console-coach-care.js", "'/static/console-care.css'"),
}
# R6.4: linked from the full book's page (book-read.html), served by api/book_read.READ_ASSETS
ON_READ_PAGE = {"console-book-read.js", "console-book-chapter.js"}
# R6: linked from the show page (book.html), not the deck
ON_BOOK_PAGE = {
    "console-book-show.js",
    "console-book-voice.js",
    "console-book-3d.js",
    "console-book-2d.js",
    "console-book-talk.js",
    "console-book-script.js",  # R6.3 I0 (seam 9)
    "console-book-tour.js",  # R6.3 D
}
ASSETS = sorted(p.name for p in [*STATIC.glob("console-*.css"), *STATIC.glob("console-*.js")])


def _linked(name: str, html: str = HTML) -> bool:
    if name.endswith(".css"):
        return (
            re.search(rf'<link rel="stylesheet" href="/static/{re.escape(name)}">', html)
            is not None
        )
    return re.search(rf'<script (type="module" )?src="/static/{re.escape(name)}"', html) is not None


def test_the_folder_has_the_r51_files() -> None:  # a sanity floor: the glob found the folder
    for name in ("console-vitals.css", "console-systems.css", "console-systems-modal.js"):
        assert name in ASSETS


@pytest.mark.parametrize("name", ASSETS)
def test_every_console_asset_is_allow_listed(name: str) -> None:
    # R6.4: the full book's page serves its own (READ_ASSETS); the flowcharts stay the console's
    assert name in APP_ASSETS or name in READ_ASSETS, f"{name} is in static/ but would 404"


@pytest.mark.parametrize("name", [n for n in ASSETS if n not in NOT_IN_PAGE])
def test_every_console_asset_is_linked_from_the_page(name: str) -> None:
    if name in ON_BOOK_PAGE:  # R6: the show page loads it, the deck never does
        assert _linked(name, BOOK_HTML) and not _linked(name), name
        return
    if name in ON_READ_PAGE:  # R6.4: the full book's page loads it, the deck never does
        assert _linked(name, READ_HTML) and not _linked(name), name
        return
    assert _linked(name), f"{name} is in static/ but console.html does not load it"


@pytest.mark.parametrize("name", sorted(NOT_IN_PAGE))
def test_the_assets_loaded_by_code_are_really_loaded_there(name: str) -> None:
    owner, needle = NOT_IN_PAGE[name]
    assert needle in (STATIC / owner).read_text(encoding="utf-8")
    assert not _linked(name) and not _linked(name, BOOK_HTML) and not _linked(name, READ_HTML)


def test_new_stylesheets_come_after_the_older_ones() -> None:
    """D1: the R5.1 sheets are linked after every older sheet, so they never restyle old panels
    by cascade order."""
    links = re.findall(r'<link rel="stylesheet" href="/static/(console[^"]*\.css)">', HTML)
    first_new = min(links.index(n) for n in ("console-connectors.css", "console-people.css"))
    assert links.index("console-alerts.css") < first_new
    # R6: the Book panel's sheet comes after every older one
    assert links[-3:] == ["console-vitals.css", "console-systems.css", "console-book.css"]
