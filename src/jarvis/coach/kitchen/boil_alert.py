# src/jarvis/coach/kitchen/boil_alert.py
"""R9.1 builder H (docs/plans/r9-1-kitchen-camera.md v9.1.2 4.7, D7; ADR-73; seam S8's `BoilAlert`
port): the boil-over warning pushed to his phone. **An extra warning only, never a fire or gas
detector; JARVIS never controls the stove** (this module sends an alert and nothing else).

    laptop: boil_over rule -> urgent view (the safety line) -> signed event -> cloud HomeLive
      -> BoilAlerts.warn (I1: on the coach event path) -> AlertSink, kind `kitchen_boil_over`
         (urgent: Web Push to the R7 app or Chrome, opening Camera -> Kitchen; Telegram's urgent
         bucket when paired; no off switch while a watch he started runs, `notify.models.NO_SWITCH`)

- Only a `boil-over` report whose view holds the safety line word for word (`kitchen_words.
  BOIL_OVER`) is pushed, and its text is that line, word for word.
- **One alert per warning:** the laptop sends the urgent view again every 10 s while the warning
  lasts; the warning's number (the view's `big` "warnings") makes each warning one alert. A view
  without the number is one alert per `FALLBACK_S`.
- A push that failed is tried again with the next urgent view (it is not marked sent).
"""

from __future__ import annotations

import time
from collections.abc import Callable, Mapping
from typing import Any

from jarvis.alerts import AlertSink
from jarvis.coach.home.kitchen_words import BOIL_OVER
from jarvis.home.ports import CoachReport
from jarvis.logging import get_logger

log = get_logger(__name__)

KIND = "kitchen_boil_over"
USE = "boil-over"
KEEP_S = 6 * 3600.0  # a warning's key is remembered this long (a watch lasts at most 3 hours)
FALLBACK_S = 30.0  # a view without its warning's number: one alert per this long


def _number(view: tuple[Mapping[str, Any], ...]) -> int | None:
    for w in view:
        n = w.get("n")
        if w.get("kind") == "big" and w.get("word") == "warnings" and isinstance(n, int):
            return n
    return None


def _holds_line(view: tuple[Mapping[str, Any], ...]) -> bool:
    return any(w.get("kind") == "line" and w.get("text") == BOIL_OVER for w in view)


class BoilAlerts:
    """The `BoilAlert` port (`jarvis.coach.kitchen.ports`): one urgent alert per warning."""

    def __init__(self, alerts: AlertSink, *, clock: Callable[[], float] = time.time) -> None:
        self._alerts = alerts
        self._clock = clock
        self._sent: dict[tuple[str, str, int], float] = {}

    def _key(self, uid: str, report: CoachReport) -> tuple[str, str, int]:
        n = _number(report.view)
        return (uid, report.session, n if n is not None else -int(report.at // FALLBACK_S))

    async def warn(self, uid: str, report: CoachReport) -> bool:
        if report.use != USE or not _holds_line(report.view):
            return False
        now = self._clock()
        self._sent = {k: at for k, at in self._sent.items() if now - at < KEEP_S}
        key = self._key(uid, report)
        if key in self._sent:
            return False
        self._sent[key] = now
        try:
            result = await self._alerts.send(uid, BOIL_OVER, kind=KIND)  # type: ignore[arg-type]
        except Exception as exc:  # noqa: BLE001 - tried again with the next urgent view
            del self._sent[key]
            log.warning("the boil-over push failed", extra={"error": type(exc).__name__})
            return False
        return bool(result.sent or result.queued)


__all__ = ["FALLBACK_S", "KIND", "BoilAlerts"]
