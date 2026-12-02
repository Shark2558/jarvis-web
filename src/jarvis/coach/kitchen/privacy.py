# src/jarvis/coach/kitchen/privacy.py
"""R9.1 I0 seam S8 (docs/plans/r9-1-kitchen-camera.md v9.1.1 4.9, section 6.5): Privacy's two
R9.1 rows, in "Helpers" beside R11's kitchen rows. I1 registers them where the dashboard's sources
are listed (`r91_wiring.r91_privacy_sources`). The kitchen camera's tallies are in R8's "Your
coach results" (`coach_me`): they are his, kept 90 days.

- `kitchen_camera`   "Your kitchen camera lists": his tiffin lists, prep plans and the steps'
                     camera events (and any running session); count, export as JSON, delete with
                     the passkey.
- `kitchen_setups`   "Kitchen set-ups on the home laptop": the counts the laptop reports (boxes,
                     prep spots, pots, jars); the marks themselves never leave the laptop. Forget
                     (the passkey) tells the laptop to delete its file (`CoachState.forget_rev`).

Each row says what is never kept: a picture (the set-up still lives on the laptop's own screen,
in memory, and is never written or sent). Without a keyring the lists row shows nothing kept.
"""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from typing import Any

from jarvis.coach.kitchen.store import KitchenCameraStore
from jarvis.helpers.kinds import PRIVACY_SECTION as HELPERS
from jarvis.home.ports import SetupCount
from jarvis.privacy.sources import OURS_ENC, CallbackSource, Look, Spec

LISTS_ID, SETUPS_ID = "kitchen_camera", "kitchen_setups"
ROW_IDS: tuple[str, ...] = (LISTS_ID, SETUPS_ID)
OFF_NOTE = "Off: JARVIS has no token key, so nothing is kept."
NO_PICTURE = (
    "Never kept: a picture. The kitchen camera is looked at on your home laptop only, and the "
    "set-up still is shown on its screen and let go."
)
LISTS_WHAT = (
    "Your tiffin lists (each item in your own words or from the fixed list, and its compartment "
    "or spot), the prep spots of your saved recipes, what the camera looks for in each step, and "
    "any kitchen session running now."
)
SETUPS_WHAT = (
    "How many boxes, prep spots, pots and jars you marked on the home laptop. The marks stay on "
    "the laptop as numbers; JARVIS's cloud sees only these counts."
)
ON_LAPTOP = "Your home laptop (only the counts reach JARVIS)"
Counts = Callable[[str], Awaitable[tuple[SetupCount, ...]]]  # the newest heartbeat's
Forget = Callable[[str], Awaitable[int]]  # bumps `forget_rev`; the laptop deletes its file


def lists_row(store: KitchenCameraStore) -> CallbackSource:
    async def look(uid: str) -> Look:
        if not store.sealed:
            return Look(0, deletable=False, note=OFF_NOTE)
        lists, plans, tags = await store.count(uid)
        n = lists + plans + tags
        return Look(n, [lists, plans, tags], deletable=n > 0)

    async def export(uid: str) -> dict[str, Any]:
        return await store.export(uid)

    spec = Spec(
        LISTS_ID,
        HELPERS,
        "Your kitchen camera lists",
        LISTS_WHAT,
        "lists",
        "Until you delete them.",
        OURS_ENC,
        encrypted_by_jarvis=True,
        delete="passkey",
        note=NO_PICTURE,
    )
    return CallbackSource(spec, look, export, store.delete_all)


def setups_row(counts: Counts | None, forget: Forget | None) -> CallbackSource:
    async def look(uid: str) -> Look:
        found = await counts(uid) if counts is not None else ()
        if not found:
            return Look(0, deletable=False, note="Nothing is set up on the home laptop.")
        parts = sum(c.parts + c.beside + c.clips for c in found)
        return Look(len(found), [len(found), parts], deletable=forget is not None)

    async def export(uid: str) -> dict[str, Any]:
        found = await counts(uid) if counts is not None else ()
        return {"setups": [c.model_dump(mode="json") for c in found]}

    spec = Spec(
        SETUPS_ID,
        HELPERS,
        "Kitchen set-ups on the home laptop",
        SETUPS_WHAT,
        "set-ups",
        "On the laptop until you forget them.",
        ON_LAPTOP,
        delete="passkey",
        note=NO_PICTURE,
    )
    return CallbackSource(spec, look, export, forget)


def kitchen_camera_privacy(
    store: KitchenCameraStore, counts: Counts | None = None, forget: Forget | None = None
) -> tuple[CallbackSource, ...]:
    """The two rows, in the dashboard's order."""
    return (lists_row(store), setups_row(counts, forget))


__all__ = [
    "LISTS_ID",
    "ROW_IDS",
    "SETUPS_ID",
    "kitchen_camera_privacy",
    "lists_row",
    "setups_row",
]
