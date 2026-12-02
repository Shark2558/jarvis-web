# src/jarvis/notify/ports.py
"""The notify ports (R3 D10; Layer 8 notifications). Deterministic, no model call anywhere.

- `Signal`: what happened, as the policy sees it: where it came from, the alert kind, an optional
  person reference (a face id now; a phone number or address in R12), whether the Faces registry
  marks that person VIP or a child, the camera (for storm control and held items) and optional
  words to scan for emergency terms (an R12 call transcript; never sent, never stored).
- `DEFAULT_URGENCY`: the level of every alert kind before any rule raises it. Recognition only
  ever raises a level (a VIP rings), never lowers one.
- `Decision`: ring | silent | hold | drop, the reason (a short word) and the level it used. "Feed
  only" is `drop` with reason `feed_only`: nothing is sent, the home feed still lists it.
- `Delivery`: what was done (the decision, Telegram sent or not, how many browsers got it, whether
  a photo went); `feed_decision` is the word the home feed stores.
- `NotifyPolicy.decide(signal, settings, now)`: pure; `settings` is D's notify settings model.
- `Notifier.notify(uid, signal, message, *, named_message=None, photo=None)`: `message` is a
  fixed-template text (<= 300 characters) that names nobody; `named_message` is the same text with
  a name from the consent registry, used only when the owner switched names in alerts on and the
  person is not a child; `photo` (D12) only reaches Telegram for a burglar alert he opted in to.
- `DirectNotifier`: straight to an `AlertSink` (B and C tests until D lands): rings (silent for
  info kinds), never names anyone, never forwards a photo.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import datetime
from types import MappingProxyType
from typing import Any, Literal, Protocol, runtime_checkable

from pydantic import BaseModel, ConfigDict, Field, StrictBool

from jarvis.alerts import AlertKind, AlertSink
from jarvis.home.ports import LABEL_ID

Urgency = Literal["urgent", "important", "info"]
SignalSource = Literal["home", "nudge", "call", "message", "system"]  # R4: vitals + self-health
Action = Literal["ring", "silent", "hold", "drop"]
FeedDecision = Literal["ring", "silent", "held", "dropped"]
MAX_PUSH_DEVICES = 5  # D11

DEFAULT_URGENCY: Mapping[str, Urgency] = MappingProxyType(
    {
        # urgent: rings through quiet hours. home_summary is the storm summary ("12 more
        # detections at the Gate") that follows urgent rings. A laptop that stopped answering
        # while armed, and an alarm that could not arm or lost its camera link, mean burglar
        # alerts can't arrive: never held through the night (integrated review H5).
        "home_intruder": "urgent",
        "home_hazard": "urgent",
        "home_summary": "urgent",
        "home_offline": "urgent",
        "home_arm_failed": "urgent",
        # important: held in quiet hours; rings unless "Only urgent things ring"
        "home_package": "important",
        "approval_waiting": "important",
        "vault_expiry": "important",
        "test": "important",  # D10 rule 1 rings a test whatever its level
        # R5.1 D3: the laptop stopped answering while disarmed. Held in quiet hours (a laptop
        # that sleeps at night never rings at 2 am); rings in waking hours even when only urgent
        # things ring (notify.policy DAYTIME_RING_KINDS), because the owner asked to be told.
        "home_offline_idle": "important",
        # info: silent or feed only
        "home_greeting": "info",
        "home_online": "info",
        "offline_on": "info",
        "offline_off": "info",
        "brief_ready": "info",
        # R5.1 D13 (was urgent in R4): the systems check runs 24/7, so a red vitals line and a
        # self-health fault are "important" daytime rings (notify.policy DAYTIME_RING_KINDS):
        # they ring in waking hours and are held for the morning summary in quiet hours. The
        # storm's soft caps (storm.SOFT_URGENT_KINDS) still bound them. An amber warning and a
        # recovery are info (silent / feed only).
        "vitals_critical": "important",
        "health_fault": "important",
        "vitals_warn": "info",
        "health_recovered": "info",
        "health_degraded": "info",  # a degraded integration is a note, never a ring
        # R6 D7, D14: the build book was sealed / could not be sealed, a book session closed and
        # its conversation was deleted. "important" daytime rings, like D13's: the owner hears in
        # waking hours even when only urgent things ring, and never at night (held).
        "book_sealed": "important",
        "book_seal_failed": "important",
        "book_session_closed": "important",
        # R11 D5 (docs/plans/r11-free-helpers.md): a disaster near him rings through the night
        # (the owner's rule); reminders, weather warnings and breach notices are daytime rings,
        # held in quiet hours; the nudges are daytime rings dropped in quiet hours (policy
        # EPHEMERAL_KINDS); a minor weather note is feed / silent only.
        "disaster_alert": "urgent",
        "bill_due": "important",
        "birthday": "important",
        "chore_due": "important",
        "maintenance_due": "important",
        "weather_warning": "important",
        "breach_notice": "important",
        "nudge_standup": "important",
        "nudge_hydrate": "important",
        "nudge_activity": "important",
        "nudge_free_time": "important",
        "nudge_focus": "important",
        "nudge_posture": "important",  # R8 S15
        "nudge_expiry": "important",  # R9 S13
        "weather_note": "info",
        # R11.1: the study-plan check-in (daytime ring, held at night) and "faces to name"
        "series_checkin": "important",
        "faces_to_name": "info",
        # R7 D25: an SOS and a new phone ring at night; a contact who left rings by day
        "sos_sent": "urgent",
        "kitchen_boil_over": "urgent",  # R9.1 S11 (D7): rings, every warning, even at night
        "phone_linked": "urgent",
        "sos_contact_left": "important",
        "phone_unlinked": "info",
        "watch_stale": "info",
        # R14 D6: self-health and backups ring by day (held at night); recovered and a passed
        # drill are feed only
        "job_failing": "important",
        "clock_stopped": "important",
        "brief_missed": "important",
        "errors_piling": "important",
        "spend_spike": "important",
        "deploy_changed": "important",
        "backup_problem": "important",
        "selfwatch_ok": "info",
        "backup_ok": "info",
        # R13 D19: the wardrobe rings by day (held at night); its review queue is feed only
        "outfit_ready": "important",
        "outfit_changed": "important",
        "laundry_overdue": "important",
        "wardrobe_review": "info",
    }
)
_FEED: dict[str, FeedDecision] = {
    "ring": "ring",
    "silent": "silent",
    "hold": "held",
    "drop": "dropped",
}


class _Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Signal(_Frozen):
    source: SignalSource
    kind: AlertKind
    person_ref: str | None = Field(default=None, min_length=1, max_length=200)
    vip: StrictBool = False  # set only from faces.ports.Resolved.vip
    child: StrictBool = False  # set only from faces.ports.Resolved.child: never named
    camera: str | None = Field(default=None, pattern=LABEL_ID)
    text: str | None = Field(default=None, max_length=4000)
    subject: str | None = Field(default=None, max_length=120)  # what a health/vitals alert is about


class Decision(_Frozen):
    action: Action
    reason: str = Field(min_length=1, max_length=40, pattern=r"^[a-z_]+$")
    urgency: Urgency


class Delivery(_Frozen):
    action: Action
    reason: str = Field(min_length=1, max_length=40)
    telegram: StrictBool = False
    push: int = Field(default=0, ge=0, le=MAX_PUSH_DEVICES)
    photo_sent: StrictBool = False

    @property
    def feed_decision(self) -> FeedDecision:
        return _FEED[self.action]


# His own settings that end an alert's retry: nothing to send again (a kind switched off, or
# kept to the feed only).
OWNER_SETTLED = frozenset({"switched_off", "feed_only"})


def took(delivery: object) -> bool:
    """THE rule for "the owner has this alert, or chose not to" (R13 I1: one rule for Self-health's
    `reached`, Home's idle `took` and the laundry job): a channel took it, it waits in the held
    summary (it goes out in the morning), or his own setting dropped it. Else it is retried."""
    if not isinstance(delivery, Delivery):
        return False
    if delivery.telegram or delivery.push or delivery.action == "hold":
        return True
    return delivery.action == "drop" and delivery.reason in OWNER_SETTLED


@runtime_checkable
class NotifyPolicy(Protocol):
    def decide(self, signal: Signal, settings: Any, now: datetime) -> Decision: ...


@runtime_checkable
class Notifier(Protocol):
    async def notify(
        self,
        uid: str,
        signal: Signal,
        message: str,
        *,
        named_message: str | None = None,
        photo: bytes | None = None,
    ) -> Delivery: ...


class DirectNotifier:
    """Every signal straight to one sink: no quiet hours, no storm control, no names, no photo."""

    def __init__(self, sink: AlertSink) -> None:
        self._sink = sink

    async def notify(
        self,
        uid: str,
        signal: Signal,
        message: str,
        *,
        named_message: str | None = None,
        photo: bytes | None = None,
    ) -> Delivery:
        silent = DEFAULT_URGENCY.get(signal.kind, "important") == "info"
        res = await self._sink.send(uid, message, kind=signal.kind, silent=silent)
        return Delivery(action="silent" if silent else "ring", reason="direct", telegram=res.sent)


__all__ = [
    "DEFAULT_URGENCY",
    "MAX_PUSH_DEVICES",
    "OWNER_SETTLED",
    "took",
    "Action",
    "Decision",
    "Delivery",
    "DirectNotifier",
    "FeedDecision",
    "Notifier",
    "NotifyPolicy",
    "Signal",
    "SignalSource",
    "Urgency",
]
