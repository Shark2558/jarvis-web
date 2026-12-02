# src/jarvis/coach/kitchen/held.py
"""R9.1 I1 join (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.6, 4.8; builder G's join item 4): his
answer to a tiffin check is kept WITH that check. Cloud only; numbers and fixed labels only.

The laptop sends a tiffin check's tally the moment its third look is done (`confirmed` False: the
laptop can't know his answer), while the screen asks him about the first place that looks empty
("Confirm" / "It's there") or that it isn't sure of ("It's there" / "It's missing"). So a check
that asks him is HELD here (its view still goes to the screen at once) and kept when:

- he answers (one answer a check, as the screen asks): `fold` puts it in, `confirmed` True;
- the next tiffin check's tally arrives, or `HOLD_S` passed (the screen polls every 2 s while the
  check runs, the join calls `flush_due` then and on every coach report): kept as it was;
- the server stops (`aclose`, the app's closers): kept as it was.

A check with nothing to ask is never held. Nothing here is a picture or his words; a kept tally is
the registry's `TiffinTally` (`items, missing, unsure, confirmed`).
"""

from __future__ import annotations

import time
from collections.abc import Awaitable, Callable, Mapping
from typing import Any

from jarvis.home.ports import CoachReport
from jarvis.logging import get_logger

log = get_logger(__name__)

USE = "tiffin"
HOLD_S = 90.0  # under the check's 2 minutes (D6), while the open screen still polls
Keep = Callable[[str, CoachReport], Awaitable[None]]


def _state(view: tuple[Mapping[str, Any], ...], place: str) -> str:
    for w in view:
        if w.get("kind") == "checklist" and w.get("item") == place:
            return str(w.get("state", ""))
    return ""


def _n(tally: Mapping[str, Any], key: str) -> int:
    v = tally.get(key)
    return v if isinstance(v, int) and not isinstance(v, bool) else 0


def fold(report: CoachReport, place: str, answer: str) -> dict[str, Any]:
    """The check's tally with his one answer about `place` (as the laptop marked it: `warn` looks
    empty, `wait` unsure): "there" takes a missing or unsure place off; "missing" makes an unsure
    one missing (a looks-empty one stays missing: his Confirm). `confirmed` True."""
    tally = dict(report.tally or {})
    missing, unsure = _n(tally, "missing"), _n(tally, "unsure")
    state = _state(report.view, place)
    if state == "warn" and answer == "there":
        missing -= 1
    elif state == "wait":
        unsure -= 1
        missing += answer == "missing"
    return {**tally, "missing": max(0, missing), "unsure": max(0, unsure), "confirmed": True}


def _asks(report: CoachReport) -> bool:
    tally = report.tally or {}
    return _n(tally, "missing") > 0 or _n(tally, "unsure") > 0


class HeldChecks:
    """Tiffin checks that ask him, held until his answer (one per owner: a check at a time)."""

    def __init__(self, keep: Keep, *, clock: Callable[[], float] = time.time,
                 hold_s: float = HOLD_S) -> None:  # fmt: skip
        self._keep = keep
        self._clock = clock
        self._hold_s = hold_s
        self._held: dict[str, tuple[CoachReport, float]] = {}

    async def take(self, uid: str, report: CoachReport) -> CoachReport:
        """The report HomeLive gets: a tiffin check that asks him without its tally (held)."""
        if report.use != USE or report.tally is None:
            return report
        await self.flush(uid)  # the check before this one: kept as it was
        if not _asks(report):
            return report
        self._held[uid] = (report, self._clock())
        return report.model_copy(update={"tally": None})

    async def answer(self, uid: str, place: str, answer: str) -> bool:
        """His answer to the held check: folded in and kept (True); False when none waits."""
        found = self._held.pop(uid, None)
        if found is None:
            return False
        report = found[0]
        await self._kept(uid, report.model_copy(update={"tally": fold(report, place, answer)}))
        return True

    async def flush(self, uid: str) -> None:
        found = self._held.pop(uid, None)
        if found is not None:
            await self._kept(uid, found[0])

    async def flush_due(self, uid: str | None = None) -> None:
        """Every held check older than `HOLD_S` (his, or everyone's), kept as it was."""
        now = self._clock()
        for who in [k for k, (_, at) in self._held.items() if uid in (None, k)]:
            if now - self._held[who][1] >= self._hold_s:
                await self.flush(who)

    async def aclose(self) -> None:
        for who in list(self._held):
            await self.flush(who)

    async def _kept(self, uid: str, report: CoachReport) -> None:
        try:
            await self._keep(uid, report)
        except Exception as exc:  # noqa: BLE001 - one check lost is logged, never the screen
            log.warning("a held tiffin check was not kept", extra={"error": type(exc).__name__})


__all__ = ["HOLD_S", "HeldChecks", "fold"]
