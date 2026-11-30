# src/jarvis/vitals/own.py
"""JARVIS's own keys and connections on the Vitals board (R5.1 D2: "Vitals tracks itself").

One automatic item per thing JARVIS itself uses: the Claude and Gemini keys, the Google sign-in,
the Telegram bot, the web-search credits, the GitHub token, the home laptop link and (R5.2) the
laptop speech kit (which engine served the owner's voice; the laptop's ₹0). Each is left out
when that thing is not set up at all. Reads are cheap and free: in-process state (the LLM
router's own record of its last call), stored records, the LAST stored systems-check report, and
the web vendor's free usage report (cached 10 minutes per process). No model call, no new vendor
call, no key value. Every reason here is fixed words; a source that fails or is slow makes its
item "unknown" (its error text never reaches the board). Wired through the Protocols below.
"""

from __future__ import annotations

import asyncio
import math
import re
from collections.abc import Awaitable, Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Protocol
from zoneinfo import ZoneInfo

from jarvis.config import Settings
from jarvis.hardening.ports import VITALS_IDS, VITALS_QUIET
from jarvis.logging import get_logger
from jarvis.vitals import words
from jarvis.vitals.auto import UNREADABLE, next_month_start
from jarvis.vitals.models import Group, Kind, Provider, Status
from jarvis.vitals.own_cache import CachedUsage
from jarvis.vitals.words import NO_CREDIT

log = get_logger(__name__)

SOURCE_TIMEOUT_S = 3.0  # each source's deadline: a slow one is "unknown", never a slow board
LABEL_CHARS = 60
SECONDS_PER_MINUTE = MINUTES_PER_HOUR = 60  # the board's age words: minutes, then hours

LABELS: Mapping[str, str] = {
    "brain_claude": "Claude (paid AI) key",
    "brain_gemini": "Gemini (free AI) key",
    "google_link": "Google sign-in",
    "telegram_bot": "Telegram bot",
    "web_credits": "Web search allowance",
    "github_token": "GitHub token",
    "home_link": "Home laptop link",
    "voice_laptop": "Laptop speech kit",  # R5.2: only when it is set up
    "build_book": "Build book",  # R6 review L2: only when it could not start on this server
    "screen_time": "Screen time (ActivityWatch)",  # R8 row 183: only once screen time is wired
    **VITALS_IDS,  # R14: backups, the drill, the database size, the clocks, the AI money by part
}
# R8 S13: screen time's source is builder C's (wired at I1); its id is reserved by its prefix in
# vitals.service, so it is kept out of the ids every wired board must show
R8_IDS = frozenset({"screen_time"})
OWN_IDS = frozenset(LABELS) - R8_IDS
# Rung elsewhere already, so quiet here; the health brain probe reads only the DEFAULT brain.
QUIET_IDS = frozenset({"google_link", "telegram_bot", "home_link"})
# R5.2: a laptop asleep is normal and voice falls back by itself: shown, never alerted
VOICE_QUIET = frozenset({"voice_laptop"})
# R8 (docs/plans/r8-vision.md 4.5, rows 217 and 183; seam S13): one item per registered camera
# (`camera_<its id>`, its label his words) and the screen-time line; shown, never alerted (a
# camera nobody used today is normal)
CAMERA_PREFIX = "camera_"
QUIET_PREFIXES = (CAMERA_PREFIX,)  # R8 review: ids made per camera, quiet by their prefix
CAMERA_UNSEEN_S = 24 * 3600.0  # a switched-on camera unseen this long is amber
CAMERA_STATES = {
    "ok": ("ok", ""),
    "unseen": ("amber", "hasn't been seen for a day"),
    "never": ("amber", "hasn't been seen yet"),
    "off": ("ok", "is switched off"),
}
SCREEN_STATES: Mapping[str, tuple[Status, str]] = {
    "ok": ("ok", ""),
    "not_installed": ("ok", "is off until ActivityWatch is installed"),
    "unreachable": ("amber", "couldn't be read from the laptop"),
}
DEFAULT_BRAIN_ITEM: Mapping[str, str] = {"anthropic": "brain_claude", "gemini": "brain_gemini"}
TELEGRAM_MAX_AGE_S = 2 * 3600.0  # an older stored systems-check result is not trusted
UNKNOWN_REASON = "can't be read now"
RUN_CHECK = "Run a systems check to test it."
NEXT_USE = "JARVIS sees its limits the next time it reads GitHub."
# R11.1 D19: a connected token whose facts are missing is read by the refresh itself
CHECKING_REASON = "is being checked"
CHECKING_NOTE = "Checking… JARVIS is asking GitHub for its limits; they show on the next refresh."
UNREAD_REASON = "couldn't be read from GitHub"
UNREAD_NOTE = "JARVIS asks GitHub again within 6 hours; its limits show here once GitHub answers."
NO_EXPIRY = "This token doesn't expire."
GITHUB_REFUSED = "the token was refused"
EXPIRY_UNREADABLE = "its expiry date couldn't be read"
STALE_CHECK = "hasn't been checked lately"
HOME_PROBLEM = "reports a problem"  # a problem the laptop reported without a part JARVIS knows
BRAIN_STATES: Mapping[str, tuple[Status, str]] = {
    "refused": ("red", "was refused"),
    "no_credit": ("red", NO_CREDIT),  # R5.1 I1: the vendor's "credit balance is too low"
    "busy": ("amber", "is busy right now"),
    "odd": ("amber", "answered oddly"),
    "unreachable": ("amber", "could not be reached"),
    "ok": ("ok", ""),
    "unknown": ("ok", ""),
}
BRAIN_NOTES = {
    "ok": "The last AI call worked.",
    "unknown": "No AI call has failed since JARVIS started.",
}
VOICE_STATES: Mapping[str, tuple[Status, str]] = {
    "ready": ("ok", ""),
    "unknown": ("unknown", "hasn't been checked yet"),
    "slow": ("amber", "is slow just now; Google's speech is used"),
    "old": ("amber", "needs updating; Google's speech is used"),
    "down": ("amber", "isn't answering; Google's speech is used"),
}
PROBE_STATES: Mapping[str, tuple[Status, str]] = {
    "ok": ("ok", ""),
    "degraded": ("amber", "is slow or limited"),
    "down": ("red", "is not answering"),
}


# ---- what the integrator hands in (structural: no import of the features themselves) ----------
class BrainHealthLike(Protocol):
    @property
    def state(self) -> str: ...

    @property
    def on_laptop(self) -> bool: ...


BrainReader = Callable[[], BrainHealthLike]  # `ModelRouter.health` of that brain: free, no call


class StatusReader(Protocol):  # GoogleConnector / GithubClient: {connected, needs_reconnect, ...}
    async def status(self, uid: str) -> Mapping[str, Any]: ...


class ProbeResultLike(Protocol):
    @property
    def key(self) -> str: ...

    @property
    def status(self) -> str: ...

    @property
    def at(self) -> float: ...


class HealthReportLike(Protocol):
    @property
    def results(self) -> Sequence[ProbeResultLike]: ...


class HealthReader(Protocol):  # HealthService.last: the LAST stored report, no new check
    async def last(self, uid: str) -> HealthReportLike | None: ...


class VendorUsageLike(Protocol):
    @property
    def used(self) -> int: ...

    @property
    def limit(self) -> int | None: ...

    @property
    def exhausted(self) -> bool: ...


class UsageReporterLike(Protocol):  # the web vendor's free usage report (no search is made)
    async def usage(self) -> VendorUsageLike: ...


class TokenMetaLike(Protocol):  # jarvis.integrations.github_meta.TokenMeta
    @property
    def expires_at(self) -> float | None: ...

    @property
    def rate_limit(self) -> int | None: ...

    @property
    def rate_used(self) -> int | None: ...

    @property
    def rate_reset(self) -> float | None: ...

    @property
    def rejected_at(self) -> float | None: ...

    @property
    def expiry_unreadable(self) -> bool: ...


class GithubLike(StatusReader, Protocol):
    """`GithubClient`. Its `learn_token_facts(uid)` (R11.1 D19: one read of missing facts, at most
    every 6 hours; answers "known" | "checking" | "waiting") is looked up with getattr: a reader
    without it keeps the R5.1 words."""

    async def token_meta(self, uid: str) -> TokenMetaLike | None: ...


class HomeStatusLike(Protocol):
    """`HomeStatus`. Its `parts` (what the laptop's last heartbeat said of each part; R11.1 D18)
    are read with getattr: a status without them is a problem with no part named."""

    @property
    def state(self) -> str: ...

    @property
    def last_seen_at(self) -> float | None: ...


class HomeReader(Protocol):  # HomeStore.status
    async def status(self, uid: str) -> HomeStatusLike | None: ...


class VoiceLineLike(Protocol):  # jarvis.voice.laptop.VoiceLine
    @property
    def state(self) -> str: ...

    @property
    def heard_by(self) -> str | None: ...

    @property
    def spoken_by(self) -> str | None: ...

    @property
    def inr_per_minute(self) -> float: ...


class VoiceLineReader(Protocol):  # jarvis.voice.laptop.LaptopVoice: None when no kit is set up
    async def vitals_line(self, uid: str) -> VoiceLineLike | None: ...


class CameraLineLike(Protocol):  # R8 S13: jarvis.coach.ports.CameraLine (builder B)
    @property
    def camera(self) -> str: ...

    @property
    def label(self) -> str: ...

    @property
    def on(self) -> bool: ...

    @property
    def last_seen(self) -> float | None: ...

    @property
    def fps(self) -> float | None: ...


class CameraLineReader(Protocol):  # R8 S13: jarvis.coach.ports.CameraHealth (B)
    async def lines(self, uid: str) -> Sequence[CameraLineLike]: ...


class ScreenTimeReader(Protocol):  # R8 S13: jarvis.coach.ports.ScreenTime (C)
    async def state(self, uid: str) -> str: ...


@dataclass(frozen=True)
class OwnSources:
    """Each None means "not wired": a configured key without its reader shows as unknown."""

    claude: BrainReader | None = None
    gemini: BrainReader | None = None
    google: StatusReader | None = None
    health: HealthReader | None = None
    web: UsageReporterLike | None = None
    github: GithubLike | None = None
    home: HomeReader | None = None
    voice: VoiceLineReader | None = None  # R5.2: the laptop speech kit (`app.state.voice_laptop`)
    cameras: CameraLineReader | None = None  # R8 S13: one item per registered camera (B)
    screen: ScreenTimeReader | None = None  # R8 S13: the screen-time line (C)
    # The brain the systems check's probe watches ("anthropic" or "gemini", the router's id).
    # Its item is quiet here; the other brain's key still rings from Vitals. None: both ring.
    default_brain: str | None = None
    book: Callable[[], str | None] | None = None  # R6: the build book's setup error class, or None
    # R14 seam 7: R14's parts' items, read late (`api/r14_wiring.R14Vitals`), only under
    # `hardening.ports.VITALS_IDS`; None = no reader
    r14: Callable[[], R14Reader | None] | None = None


class R14Reader(Protocol):
    async def items(self, uid: str, now: datetime, tz: ZoneInfo) -> Sequence[OwnItem]: ...


@dataclass(frozen=True)
class OwnItem:
    provider: Provider
    base: tuple[Status, str]  # the thing's own state + its fixed reason
    group: Group = "keys"
    checking: bool = False  # R11.1 D19: its facts are being read right now


def _item(
    pid: str, base: tuple[Status, str], *, note: str = "", checking: bool = False, **kw: Any
) -> OwnItem:
    kind: Kind = "quota" if pid == "web_credits" else "key"
    p = Provider(id=pid, label=LABELS[pid], kind=kind, source="auto", note=note, **kw)
    return OwnItem(p, base, "allowances" if kind == "quota" else "keys", checking)


def own_item(
    pid: str, status: Status, reason: str, *, note: str = "", kind: Kind = "key", **kw: Any
) -> OwnItem:
    """An automatic item for one of `LABELS`' ids (R14's parts build theirs with it)."""
    p = Provider(id=pid, label=LABELS[pid], kind=kind, source="auto", note=note, **kw)
    group: Group = "allowances" if kind in ("quota", "allowance") else "keys"
    return OwnItem(p, (status, reason), "bills" if kind in ("billing", "storage") else group)


def unknown(pid: str, note: str = UNREADABLE, reason: str = UNKNOWN_REASON) -> OwnItem:
    return _item(pid, ("unknown", reason), note=note)


def _span(seconds: float) -> str:
    minutes = max(0, math.floor(seconds / SECONDS_PER_MINUTE))
    if minutes >= MINUTES_PER_HOUR * 2:
        return f"{minutes // MINUTES_PER_HOUR} hours"
    return f"{minutes} minute{'' if minutes == 1 else 's'}" if minutes else "less than a minute"


def _ago(seconds: float) -> str:
    return "just now" if seconds < SECONDS_PER_MINUTE else f"{_span(seconds)} ago"


def _when(at: float, tz: ZoneInfo) -> str:
    d = datetime.fromtimestamp(at, tz)
    return f"{d.day} {d:%b}, {d:%H:%M}"


def _utc(at: float | None) -> datetime | None:
    try:
        return None if at is None else datetime.fromtimestamp(at, UTC)
    except (OverflowError, OSError, ValueError):
        return None


def _rate(meta: TokenMetaLike, ts: float) -> dict[str, Any]:
    """The hourly-limit part; an odd value drops only this part, never the whole item."""
    reset = _utc(meta.rate_reset)
    if not meta.rate_limit or meta.rate_used is None or reset is None or reset.timestamp() <= ts:
        return {}
    return {
        "limit": float(meta.rate_limit),
        "used": float(meta.rate_used),
        "unit": "calls this hour",
        "reset_at": reset,
    }


def _github_unread(state: str | None) -> OwnItem:
    """A connected token with no facts yet: being read now, read without an answer this period,
    or (a reader that can't ask GitHub) waiting for its next use."""
    if state is None:
        return unknown("github_token", note=NEXT_USE, reason="hasn't been used yet")
    if state == "checking":
        base: tuple[Status, str] = ("unknown", CHECKING_REASON)
        return _item("github_token", base, note=CHECKING_NOTE, checking=True)
    return unknown("github_token", note=UNREAD_NOTE, reason=UNREAD_REASON)


def camera_item(line: CameraLineLike, now_s: float) -> OwnItem | None:
    """R8 S13: "Desk camera: seen 3 min ago, 1 frame a second" (ok), amber when a switched-on
    camera is unseen for a day, "is switched off" when it is; None for an id Vitals can't hold."""
    pid = CAMERA_PREFIX + str(line.camera)
    if not re.fullmatch(r"[a-z0-9_]{1,24}", str(line.camera)):
        return None
    if not line.on:
        state = "off"
    elif line.last_seen is None:
        state = "never"
    else:
        state = "unseen" if now_s - line.last_seen >= CAMERA_UNSEEN_S else "ok"
    status, reason = CAMERA_STATES[state]
    note = words.camera_note(line.last_seen and max(0.0, now_s - line.last_seen), line.fps, line.on)
    label = " ".join(str(line.label).split())[:LABEL_CHARS] or "Camera"
    p = Provider(id=pid, label=label, kind="key", source="auto", note=note)
    return OwnItem(p, (status, reason), "keys")  # type: ignore[arg-type]


class Own:
    """Builds the automatic items for one owner; each source on its own deadline."""

    def __init__(self, sources: OwnSources, settings: Settings) -> None:
        self._src = sources
        self._s = settings
        self._web = CachedUsage(sources.web) if sources.web is not None else None

    def quiet_ids(self) -> frozenset[str]:
        """Items something else already rings for (never alerted from Vitals)."""
        brain = DEFAULT_BRAIN_ITEM.get(self._src.default_brain or "")
        quiet = QUIET_IDS | VITALS_QUIET | VOICE_QUIET | R8_IDS  # R8: screen time is quiet too
        return quiet | ({brain} if brain else frozenset())

    def is_quiet(self, pid: str) -> bool:
        """Shown, never alerted: the quiet ids, and (R8 review) every camera's own item: a
        camera unseen for a day is an amber line in Vitals, not a warning (row 217)."""
        return pid in self.quiet_ids() or pid.startswith(QUIET_PREFIXES)

    async def items(self, uid: str, now: datetime, tz: ZoneInfo) -> list[OwnItem]:
        s = self._s
        jobs: list[tuple[str, Callable[[], Awaitable[OwnItem | None]]]] = [
            ("brain_claude", lambda: self._brain("brain_claude", s.anthropic_api_key, False)),
            ("brain_gemini", lambda: self._brain("brain_gemini", s.gemini_api_key, True)),
            ("google_link", lambda: self._google(uid)),
            ("telegram_bot", lambda: self._telegram(uid, tz, now.timestamp())),
            ("web_credits", lambda: self._web_credits(now, tz)),
            ("github_token", lambda: self._github(uid, now)),
            ("home_link", lambda: self._home(uid, now)),
            ("voice_laptop", lambda: self._voice(uid)),
            ("build_book", self._book),
        ]
        got = await asyncio.gather(*(self._guard(pid, job) for pid, job in jobs))
        mine = [i for i in got if i is not None] + await self._cameras(uid, now)
        if (screen := await self._guard("screen_time", lambda: self._screen(uid))) is not None:
            mine.append(screen)
        return mine + await self._r14(uid, now, tz)

    async def _cameras(self, uid: str, now: datetime) -> list[OwnItem]:
        """R8 S13: one item per camera he registered, on its own deadline (none when unwired)."""
        reader = self._src.cameras
        if reader is None:
            return []
        try:
            lines = await asyncio.wait_for(reader.lines(uid), SOURCE_TIMEOUT_S)
        except Exception as exc:  # noqa: BLE001 - a failing source is left out, the class logged
            log.warning("vitals: camera lines unreadable", extra={"error": type(exc).__name__})
            return []
        return [item for line in lines[:12] if (item := camera_item(line, now.timestamp()))]

    async def _screen(self, uid: str) -> OwnItem | None:
        reader = self._src.screen
        if reader is None:
            return None
        base = SCREEN_STATES.get(await reader.state(uid), ("unknown", UNKNOWN_REASON))
        return _item("screen_time", base, note=words.SCREEN_TIME_NOTE)

    async def _r14(self, uid: str, now: datetime, tz: ZoneInfo) -> list[OwnItem]:
        """R14's items, on their own deadline; an id outside R14's is dropped (never a clash)."""
        reader = self._src.r14() if self._src.r14 is not None else None
        if reader is None:
            return []
        try:
            got = await asyncio.wait_for(reader.items(uid, now, tz), SOURCE_TIMEOUT_S)
        except Exception as exc:  # noqa: BLE001 - one source never breaks the board
            log.warning("vitals: R14 items unreadable", extra={"error": type(exc).__name__})
            return []
        return [i for i in got if isinstance(i, OwnItem) and i.provider.id in VITALS_IDS]

    @staticmethod
    async def _guard(pid: str, job: Callable[[], Awaitable[OwnItem | None]]) -> OwnItem | None:
        try:
            return await asyncio.wait_for(job(), SOURCE_TIMEOUT_S)
        except Exception as exc:  # noqa: BLE001 - one source never breaks the board
            log.warning(
                "vitals: source unreadable", extra={"item": pid, "error": type(exc).__name__}
            )
            return unknown(pid)

    async def _brain(self, pid: str, key: object, free: bool) -> OwnItem | None:
        if key is None:
            return None  # that key is not configured: not set up at all
        reader = self._src.gemini if free else self._src.claude
        if reader is None:
            return unknown(pid)
        seen = reader()
        state = seen.state if isinstance(seen.state, str) else ""
        if state not in BRAIN_STATES:
            return unknown(pid)
        base = BRAIN_STATES[state]
        if state == "busy" and free:
            base = ("amber", "has reached its free limit for now")
        if state == "unreachable" and seen.on_laptop is True:
            base = ("amber", "could not be reached; the laptop is answering")
        return _item(pid, base, note=BRAIN_NOTES.get(state, ""))

    async def _google(self, uid: str) -> OwnItem | None:
        if self._src.google is None:
            return None
        st = await self._src.google.status(uid)
        if st.get("needs_reconnect") is True:
            return _item("google_link", ("red", "needs reconnecting"))
        if st.get("connected") is not True:
            return None
        return _item("google_link", ("ok", ""), note="Connected.")

    async def _telegram(self, uid: str, tz: ZoneInfo, now_s: float) -> OwnItem | None:
        if self._s.telegram_bot_token is None:
            return None
        if self._src.health is None:
            return unknown("telegram_bot", note=RUN_CHECK, reason="hasn't been checked yet")
        report = await self._src.health.last(uid)
        if report is None:  # no systems check has run yet
            return unknown("telegram_bot", note=RUN_CHECK, reason="hasn't been checked yet")
        found = next((r for r in report.results if r.key == "telegram"), None)
        if found is None:  # the check left it out: not set up (no paired chat, R5.1 D4)
            return None
        if found.status not in PROBE_STATES:
            return unknown("telegram_bot", note=RUN_CHECK, reason="hasn't been checked yet")
        if math.isfinite(found.at) and now_s - found.at > TELEGRAM_MAX_AGE_S:
            return unknown("telegram_bot", note=RUN_CHECK, reason=STALE_CHECK)
        note = f"Last checked {_when(found.at, tz)}." if math.isfinite(found.at) else ""
        return _item("telegram_bot", PROBE_STATES[found.status], note=note)

    async def _web_credits(self, now: datetime, tz: ZoneInfo) -> OwnItem | None:
        if self._web is None:
            return None
        u = await self._web.get(now.timestamp())
        used, limit = float(u.used), None if u.limit is None else float(u.limit)
        spent = limit is not None and used >= limit
        base: tuple[Status, str] = (
            ("red", "is used up") if u.exhausted and not spent else ("ok", "")
        )
        reset = next_month_start(now, tz)
        return _item("web_credits", base, limit=limit, used=used, unit="credits", reset_at=reset)

    async def _github(self, uid: str, now: datetime) -> OwnItem | None:
        gh = self._src.github
        if gh is None:
            return None
        st = await gh.status(uid)
        if st.get("needs_reconnect") is True:
            return _item("github_token", ("red", "needs reconnecting"))
        if st.get("connected") is not True:
            return None
        meta = await gh.token_meta(uid)
        if meta is None:  # R11.1 D19: ask GitHub itself (one read, at most every 6 hours)
            learn = getattr(gh, "learn_token_facts", None)
            state = await learn(uid) if learn is not None else None
            meta = await gh.token_meta(uid) if state == "known" else None
            if meta is None:
                return _github_unread(state)
        if meta.rejected_at is not None:  # GitHub answered 401: revoked or deleted
            return _item("github_token", ("red", GITHUB_REFUSED), note="GitHub refused this token.")
        if meta.expiry_unreadable:  # the header was there; never claim "doesn't expire"
            return unknown("github_token", note="", reason=EXPIRY_UNREADABLE)
        expires = _utc(meta.expires_at)
        rate = _rate(meta, now.timestamp())
        note = "" if expires is not None else NO_EXPIRY
        return _item("github_token", ("ok", ""), note=note, expires_at=expires, **rate)

    async def _home(self, uid: str, now: datetime) -> OwnItem | None:
        if self._src.home is None:
            return None
        st = await self._src.home.status(uid)
        if st is None:
            return None  # no home linked
        if st.last_seen_at is None:
            return _item("home_link", ("red", "has never reported in"))
        age = max(0.0, now.timestamp() - st.last_seen_at)
        if st.state == "offline" or age > self._s.home_offline_after_s:
            return _item("home_link", ("red", f"is offline: no heartbeat for {_span(age)}"))
        base: tuple[Status, str] = ("ok", "")
        if st.state == "degraded":  # R11.1 D18: name the part that failed, in fixed words
            fault = words.home_fault(getattr(st, "parts", None))
            base = ("amber", fault.reason if fault is not None else HOME_PROBLEM)
        return _item("home_link", base, note=f"Last heartbeat {_ago(age)}.")

    async def _voice(self, uid: str) -> OwnItem | None:
        """R5.2: the laptop speech kit, when it is set up: its state and which engine served."""
        reader = self._src.voice
        if reader is None:
            if self._s.local_speech_configured:
                return unknown("voice_laptop")
            return None
        line = await reader.vitals_line(uid)
        if line is None:
            return None  # no kit set up
        base = VOICE_STATES.get(line.state, ("unknown", UNKNOWN_REASON))
        note = words.voice_note(line.heard_by, line.spoken_by, line.inr_per_minute)
        return _item("voice_laptop", base, note=note)

    async def _book(self) -> OwnItem | None:
        """R6 review L2: shown only when the build book could not start (its error class)."""
        failed = self._src.book() if self._src.book is not None else None
        if not failed:
            return None
        note = f"It could not start on this server ({failed}); the server's logs say more."
        return _item("build_book", ("amber", "could not start"), note=note)


__all__ = [
    "CAMERA_PREFIX",
    "QUIET_PREFIXES",
    "CameraLineLike",
    "CameraLineReader",
    "LABELS",
    "R14Reader",
    "ScreenTimeReader",
    "camera_item",
    "own_item",
    "OWN_IDS",
    "QUIET_IDS",
    "BrainReader",
    "CachedUsage",
    "GithubLike",
    "HealthReader",
    "HomeReader",
    "Own",
    "OwnItem",
    "OwnSources",
    "StatusReader",
    "UsageReporterLike",
    "VOICE_QUIET",
    "VoiceLineLike",
    "VoiceLineReader",
]
