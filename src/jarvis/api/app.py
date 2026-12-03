# src/jarvis/api/app.py
"""FastAPI application factory (Layer 1 surface: web/desktop clients hit this).

Build with `create_app()` so tests can inject a mock provider and an in-memory store. A short
list of named steps: the lifespan wires the core (`_wire_core`), slices 10–12 (web search,
files, Recently deleted, Maps + YouTube, Drive: `api/feature_wiring.py`), R2's personal data
(`api/personal.py`), R3's home, camera and faces (`api/home_wiring.py`; its alert policy in the
core, before anything takes the alert sink), R4's vitals and no-AI switch (`api/r4_wiring.py`),
then each release's own step (`api/r6_wiring.py`, `r11_1_`, `r7_`, `r11_`, `r14_`, `r13_`,
`r18_`, R8's coaches and cameras `r8_wiring.py`), the gateway with the owner's rules and the
Brain, the privacy dashboard, the tick jobs and the 5-minute clock (`api/tick_wiring.py`); then
the middleware (R7's app lock inside R6's guest show lock, both inside the sign-in session),
the error mapping and the routers. The "jarvis up" line is `api/startup_log.py`.
"""

from __future__ import annotations

import asyncio
import contextlib
from collections.abc import AsyncIterator, Awaitable, Callable
from dataclasses import dataclass
from typing import Any

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.middleware.sessions import SessionMiddleware

import jarvis.api.r7_wiring as r7
import jarvis.api.r8_wiring as r8
import jarvis.api.r9_wiring as r9
import jarvis.api.r10_wiring as r10
import jarvis.api.r13_wiring as r13
import jarvis.api.r14_wiring as r14
import jarvis.api.r18_wiring as r18
import jarvis.api.r52_wiring as r52
import jarvis.api.r91_wiring as r91
from jarvis import __version__ as VERSION
from jarvis.activity.service import ActivityService
from jarvis.activity.store import ActivityStore
from jarvis.alerts import AlertSink
from jarvis.api.activity import install_activity
from jarvis.api.auth import CSRFRejected, auth_router, build_oauth
from jarvis.api.belongings import install_belongings
from jarvis.api.body import MAX_BODY_BYTES, BodySizeLimit, BodyTooLarge, too_large_body
from jarvis.api.brief import internal_router as brief_internal_router
from jarvis.api.brief import router as brief_router
from jarvis.api.calls_routes import install_calls_routes
from jarvis.api.camera import install_camera
from jarvis.api.console import router as console_router
from jarvis.api.deleted import router as deleted_router
from jarvis.api.documents import ATTACH_BODY_BYTES, ATTACH_PATH, install_documents
from jarvis.api.drive import install_drive
from jarvis.api.faces import install_faces
from jarvis.api.family import install_family
from jarvis.api.feature_wiring import wire_features, wire_slice12
from jarvis.api.home import install_home
from jarvis.api.home_wiring import wire_home, wire_notify
from jarvis.api.identity import LEGACY_USER_ID, adopt_legacy_sessions, user_id_for_email
from jarvis.api.integrations import router as integrations_router
from jarvis.api.media import router as media_router
from jarvis.api.memory import router as memory_router
from jarvis.api.notes import install_notes
from jarvis.api.notify import install_notify
from jarvis.api.offline import install_offline
from jarvis.api.permissions import build_permissions, install_permissions
from jarvis.api.personal import wire_personal, wire_privacy
from jarvis.api.privacy import install_privacy
from jarvis.api.r4_wiring import install_r4_routes, vitals_brief, wire_r4
from jarvis.api.r6_wiring import install_r6_routes, install_show_lock, wire_r6
from jarvis.api.r11_1_wiring import fix_tools, install_r11_1_routes, wire_r11_1
from jarvis.api.r11_wiring import helpers_brief, install_r11_routes, wire_r11
from jarvis.api.ratelimit import RateLimiter, make_middleware
from jarvis.api.routes import conflict_body
from jarvis.api.routes import router as v1_router
from jarvis.api.scheduler_auth import GoogleOIDCVerifier, SchedulerUnauthorized
from jarvis.api.startup_log import log_up
from jarvis.api.telegram import build_telegram, install_telegram
from jarvis.api.tick_wiring import finish_wiring
from jarvis.api.usage import router as usage_router
from jarvis.api.vault import VAULT_BODY_BYTES, VAULT_UPLOAD_PATH, install_vault
from jarvis.api.vault_inbox import install_vault_inbox
from jarvis.api.voice import install_voice
from jarvis.api.web import router as web_router
from jarvis.billing import (
    Billing,
    BudgetReached,
    BudgetRejected,
    BudgetUnavailable,
    build_billing,
    fx_client,
)
from jarvis.brief.deliveries import DeliveriesBrief
from jarvis.brief.family_day import FamilyBrief
from jarvis.brief.home_overnight import HomeOvernightBrief
from jarvis.brief.service import BriefLimitReached, BriefService, SettingsRejected
from jarvis.brief.store import BriefStore
from jarvis.brief.vault_due import VaultDueBrief
from jarvis.config import AuthMode, SessionBackend, Settings, get_settings
from jarvis.core.brain import Brain
from jarvis.core.guardrails import ApprovalStore, InputRejected
from jarvis.drive.service import DriveService
from jarvis.home.ports import MAX_WEBHOOK_BYTES, WEBHOOK_PATH
from jarvis.integrations.google import (
    build_google_connector,
    google_tools_configured,
    google_tools_startup_note,
    register_tools_oauth,
)
from jarvis.integrations.vault import MemoryTokenStore
from jarvis.llm.base import (
    LLMAuthError,
    LLMDeclined,
    LLMError,
    LLMOutOfCredit,
    LLMProvider,
    LLMTransientError,
)
from jarvis.llm.brains import BrainRegistry
from jarvis.llm.fallback import FallbackFailed
from jarvis.llm.router import NO_AI_REFUSAL, BrainOff
from jarvis.logging import configure_logging, get_logger, new_trace_id, set_trace_id
from jarvis.memory import SessionConflict, SessionNotFound, SessionStore
from jarvis.offline.rules import wrap_offline
from jarvis.offline.service import build_local_fallback
from jarvis.packages.tools import PackageScanner
from jarvis.picture.turnguard import app_guard
from jarvis.recall.errors import (
    ConsentRequired,
    ImportTooLarge,
    InvalidMemoryInput,
    MemoryFull,
    MemoryUnavailable,
    SensitiveRejected,
)
from jarvis.recall.service import MemoryService, build_memory_service
from jarvis.storage import Storage, build_storage
from jarvis.storage.docs import Docs, MemoryDocs
from jarvis.telegram.alerts import ALERT_TEXT
from jarvis.telegram.rules import wrap_rules
from jarvis.tools.audit import AuditLog, AuditTrail
from jarvis.tools.background import BackgroundReads
from jarvis.tools.gateway import Gateway
from jarvis.tools.r1_tools import build_family_service
from jarvis.tools.setup import attach_activity, build_gateway
from jarvis.undo.service import UndoBin
from jarvis.voice.service import VoiceEngines

log = get_logger(__name__)


def _err(status: int, body: dict[str, Any]) -> JSONResponse:
    return JSONResponse(status_code=status, content=body)


def app_docs(built: Storage | None) -> Docs:
    """The document store the brief and billing share: Firestore when configured, else
    in-process documents (dev, tests)."""
    return built.docs if built is not None and built.docs is not None else MemoryDocs()


def build_brief_service(
    app: FastAPI, s: Settings, built: Storage | None, *, docs: Docs | None = None
) -> BriefService:
    """Same storage, Google link, brains, approvals, audit chain and billing (the monthly limit
    and meter) as the rest of the app."""
    gw: Gateway | None = app.state.gateway
    docs = docs if docs is not None else app_docs(built)
    approvals: ApprovalStore | None
    audit: AuditTrail
    if gw is not None:
        approvals, audit = gw.gate.store, gw.audit
    else:
        approvals = built.approvals if built is not None else None
        audit = built.audit if built is not None else AuditLog()
    reads = BackgroundReads(lambda: getattr(app.state, "gateway", None), audit=audit)
    return BriefService(
        store=BriefStore(docs, prefix=s.firestore_prefix),
        google=app.state.google,
        brains=app.state.brains,
        approvals=approvals,
        audit=audit,
        owners=[user_id_for_email(e) for e in s.owner_emails] or [LEGACY_USER_ID],
        default_tz=s.user_timezone,
        ai_daily_cap=s.brief_ai_daily_cap,
        retention_days=s.brief_retention_days,
        billing=getattr(app.state, "billing", None),
        reads=reads,  # R11.1 D20 / I1 M1: these reads obey the "Search and read email" row
        mail_max_reads=s.mail_summary_max_reads,
        # R1 D: Deliveries and Family today (only with the Google link they read through)
        deliveries=DeliveriesBrief(PackageScanner(app.state.google), reads=reads)
        if getattr(app.state, "google", None) is not None
        else None,
        family_day=FamilyBrief(family) if (family := getattr(app.state, "family", None)) else None,
        # R2 D5: the Documents section (deterministic, never in the AI input)
        vault_due=VaultDueBrief(vault) if (vault := getattr(app.state, "vault", None)) else None,
        # R3 B: Home overnight (held alerts, parcels, visitors; counts and times)
        home_overnight=HomeOvernightBrief(cam.feed, cam.config)
        if (cam := getattr(app.state, "camera", None))
        else None,
        vitals=vitals_brief(app),  # R4 I1 W10: red / amber lines + AI spend; never in the AI input
        helpers=helpers_brief(app),  # R11: the helpers' fixed lines; never in the AI input
        sleep=r7.mobile_sleep(app),  # R7 D18 (I1): the console's sleep line; never e-mailed
    )


def build_app_memory(
    s: Settings, docs: Docs, brains: BrainRegistry, billing: Billing, audit: AuditTrail
) -> MemoryService | None:
    """Long-term memory on the same documents, billing gate and audit chain (None when off)."""
    if not s.memory_enabled:
        return None
    return build_memory_service(
        docs=docs,
        brains=brains,
        billing=billing,
        audit=audit,
        prefix=s.firestore_prefix,
        tz=s.user_timezone,
        max_runs=s.memory_learn_daily_cap,
    )


DRAIN_TIMEOUT_S = 5.0
HOME_LINK_PATH = "/home/link"
HOME_LINK_BYTES = 4096
SERVICE_ACCOUNT_SUFFIX = ".iam.gserviceaccount.com"


def _mount_scheduler(app: FastAPI, s: Settings, verifier: GoogleOIDCVerifier | None) -> None:
    """POST /internal/brief/tick exists only when a scheduler service account is configured,
    the public URL (the token's audience) is known, and the brief store is persistent: the
    at-most-once generation claim and inbox mark live there, so with in-process storage two
    instances (or a restart) could each put a brief in the inbox."""
    if not s.brief_scheduler_sa:
        return
    if not s.public_base_url:
        log.warning(
            "JARVIS_BRIEF_SCHEDULER_SA is set without JARVIS_PUBLIC_BASE_URL: no tick route"
        )
        return
    if s.session_backend is not SessionBackend.FIRESTORE:
        log.error(
            "JARVIS_BRIEF_SCHEDULER_SA is set but storage is not persistent "
            "(JARVIS_SESSION_BACKEND=firestore is required): no tick route"
        )
        return
    if not s.brief_scheduler_sa.endswith(SERVICE_ACCOUNT_SUFFIX):
        log.warning(
            "JARVIS_BRIEF_SCHEDULER_SA does not end with .iam.gserviceaccount.com: Cloud "
            "Scheduler signs as a service account; check the value"
        )
    app.state.scheduler_verifier = verifier or GoogleOIDCVerifier(
        base_url=s.public_base_url, email=s.brief_scheduler_sa
    )  # R3 I0: one exact audience per scheduler route (the tick; the home watchdog at I1)
    app.include_router(brief_internal_router)


def friendly_llm_error(exc: LLMError) -> str:
    """Owner-facing wording. Raw vendor error bodies never reach the browser."""
    if isinstance(exc, BrainOff):  # R4 D7: the owner switched the AI off; say exactly that
        return NO_AI_REFUSAL
    if isinstance(exc, FallbackFailed):  # R1 C: the laptop's own plain-words message
        return str(exc)
    # R5.1: typed errors only; the vendor's own words are never read to choose a message
    if isinstance(exc, LLMOutOfCredit):
        return "The AI provider account has no credit or quota left. Add credit, or switch brain."
    if isinstance(exc, LLMTransientError):
        return "The AI service is busy or rate-limited right now. Please try again in a minute."
    if isinstance(exc, LLMDeclined):
        return "The AI provider declined to answer that message."
    return "The AI service could not answer. Please try again."


@dataclass(frozen=True)
class _Injected:
    """What a test (or another host) hands `create_app` instead of having it built."""

    provider: LLMProvider | None = None
    store: SessionStore | None = None
    gateway: Gateway | None = None
    brains: BrainRegistry | None = None
    billing: Billing | None = None
    voice_engines: VoiceEngines | None = None
    undo: UndoBin | None = None
    drive: DriveService | None = None


def _wire_core(
    app: FastAPI, s: Settings, inj: _Injected, built: Storage | None
) -> tuple[Docs, AuditTrail]:
    """Sessions, brains, the Google link, billing, memory and voice; returns the shared document
    store and audit chain the rest is built on."""
    app.state.settings = s
    app.state.store = inj.store or (built.sessions if built else None)
    docs = app_docs(built)
    # Offline mode (R1 C) needs the alert sink, which needs Telegram: build those first (no
    # network here), then the brains that share the local fallback
    audit: AuditTrail = (
        inj.gateway.audit if inj.gateway is not None else built.audit if built else AuditLog()
    )
    app.state.telegram = build_telegram(s, docs, audit=audit)
    # R3 D10: every alert goes through the one policy (quiet hours, storm control, Telegram and
    # browser notifications); without the token key, R1's Telegram alerts as before
    alerts: AlertSink = wire_notify(app, s, docs, audit)
    app.state.alerts = alerts
    app.state.offline = build_local_fallback(s, docs, alerts)  # None without JARVIS_TOKEN_KEY
    app.state.brains = inj.brains or BrainRegistry.from_settings(
        s, inj.provider, local=app.state.offline
    )
    app.state.router = app.state.brains.router_for(app.state.brains.default.id)
    tokens = built.tokens if built else MemoryTokenStore()
    app.state.google = build_google_connector(s, tokens)
    # Family calendars (R1 D): None without the Google link
    app.state.family = (
        build_family_service(app.state.google, docs, s) if app.state.google is not None else None
    )
    app.state.fx_http = fx_client(s)
    app.state.billing = inj.billing or build_billing(
        s, docs, app.state.brains, http=app.state.fx_http
    )
    app.state.memory = build_app_memory(s, docs, app.state.brains, app.state.billing, audit)
    # Voice (slice 9): settings + wit always; Google speech only when on; credentials at first use
    app.state.voice = r52.voice_service(app, s, docs, inj.voice_engines)  # + R5.2: kit, profile
    return docs, audit


def _wire_gateway(
    app: FastAPI, s: Settings, inj: _Injected, built: Storage | None, docs: Docs, audit: AuditTrail
) -> None:
    """The tool gateway with every tool family, and (slice 10 D) the owner's Allow / Ask first /
    Never rules and passkeys on the same documents: the gateway reads the rules on every call
    (one built elsewhere gets them too)."""
    gw: Gateway | None = inj.gateway
    if gw is None and s.tools_enabled:
        gw = _build_tool_gateway(app, s, built, docs, audit)
    app.state.permissions = build_permissions(
        s, docs, audit=gw.audit if gw is not None else audit, google=app.state.google
    )
    if gw is not None:
        _wrap_rules(app, gw)
    # Activity (R1 B): a per-day store and the observer that fills it, on every gateway
    app.state.activity_store = ActivityStore(docs, prefix=s.firestore_prefix)
    if gw is not None:
        attach_activity(gw, app.state.activity_store, s)
    app.state.activity = ActivityService(
        app.state.activity_store,
        app.state.undo,
        timezone=s.user_timezone,
        retention_days=s.activity_retention_days,
    )
    if app.state.documents.rules is None:  # Documents "Never": no upload, no file sent
        app.state.documents.rules = app.state.permissions
    app.state.gateway = gw


def _build_tool_gateway(
    app: FastAPI, s: Settings, built: Storage | None, docs: Docs, audit: AuditTrail
) -> Gateway:
    return build_gateway(
        s,
        approvals=built.approvals if built else None,
        audit=audit,
        google=app.state.google,
        memory=app.state.memory,
        web=app.state.web,
        documents=app.state.documents,
        undo=app.state.undo,
        # D8: to-dos JARVIS wrote from outside content, on the same documents
        marks=app.state.outside_tasks,
        drive=app.state.drive,
        media=app.state.media,
        docs=docs,  # R1 D: groceries, family, packages, digest
        # R2: each only when on (the server's token key; api/personal.py)
        vault=app.state.vault,
        notes=app.state.notes,
        belongings=app.state.belongings,
        home=app.state.home_parts,  # R3: home, camera and faces tools (only when on)
        r4=app.state.r4_parts,  # R4: vitals, systems check, connectors, people (each when on)
        r11=app.state.r11_parts,  # R11: the helpers' tools (each part's own families)
        r111=fix_tools(app.state.r111_parts),  # R11.1: the four parts' tools
        r7=r7.mobile_tools(app.state.r7_parts),  # R7: the mobile parts' tools
        r14=r14.r14_tools(app.state.r14_parts),  # R14: backups and the skill register's tools
        r13=r13.r13_tools(app.state.r13_parts),  # R13: the wardrobe's 18 tools
        r18=r18.r18_tools(app.state.r18_parts),  # R18: calls_place (R3), calls_answer_mode
        r8=r8.coach_tools(app),  # R8: coach_results (R1, read-only)
        r9=r9.r9_tools(app),  # R9 I1: meals (R1, read-only)
        pictures=app_guard(lambda name: getattr(app.state, name, None)),  # R11.1 D21-D
    )


def _wrap_rules(app: FastAPI, gw: Gateway) -> None:
    """The owner's rules (and passkeys for approvals), wrapped by Telegram's, wrapped by
    offline mode's."""
    if gw.rules is None:
        gw.rules = app.state.permissions
    if app.state.telegram is not None:
        # D4: the Telegram privacy rules wrap the owner's rules (the only supported way; the
        # service refuses Telegram turns without them)
        gw.rules = wrap_rules(gw.rules, app.state.telegram.store)
    # R1 C: offline mode's rules are the OUTERMOST layer, outside telegram's (an inner one
    # would be dropped by the channel wrapper); the Telegram marker stays visible through it
    assert gw.rules is not None  # set from the permissions service just above
    gw.rules = wrap_offline(gw.rules)
    if gw.approval_guard is None:
        gw.approval_guard = app.state.permissions


def _wire_brain(app: FastAPI, s: Settings, built: Storage | None, docs: Docs) -> None:
    app.state.brain = Brain(
        brains=app.state.brains,
        store=app.state.store,
        settings=s,
        gateway=app.state.gateway,
        billing=app.state.billing,
        memory=app.state.memory,
        wit=app.state.voice,
        documents=app.state.documents,
        brain_mode=app.state.brain_mode,  # R4 W3: the ONE switch the routes and People share
    )
    if app.state.brain.mode is not app.state.brain_mode:  # one object, or the HUD could lie
        raise RuntimeError("the Brain and the app must share one BrainMode")
    if app.state.telegram is not None:
        app.state.telegram.bind(app.state.brain)
    app.state.brief = build_brief_service(app, s, built, docs=docs)
    alerts: AlertSink = app.state.alerts

    async def brief_ready(uid: str) -> None:  # the alert's own toggle and limits apply
        await alerts.send(uid, ALERT_TEXT["brief_ready"], kind="brief_ready")

    app.state.brief.ready_hook = brief_ready


async def _drain_memory(app: FastAPI) -> None:
    """Let a learning run that is under way finish (bounded)."""
    if app.state.memory is not None:
        with contextlib.suppress(TimeoutError):
            await asyncio.wait_for(app.state.memory.drain(), DRAIN_TIMEOUT_S)


# (state attribute, closer path under it). Resolved when the close runs, so what is closed is
# whatever the app holds at that time. Listed in the order the wiring opens them.
_CLOSABLES: tuple[tuple[str, str], ...] = (
    ("store", "close"),
    ("google", "http.aclose"),
    ("fx_http", "aclose"),
    ("voice", "aclose"),
    ("telegram", "client.aclose"),
    ("web", "aclose"),
    ("drive", "aclose"),
    ("media", "aclose"),
    ("scheduler_verifier", "aclose"),
    ("push", "aclose"),  # R3 D11: Web Push's pinned client
    ("github", "aclose"),  # R4 C: the GitHub client's one httpx client
    ("r18_parts", "aclose"),  # R18: the call hub, the language check, the speech client
    ("kitchen_join", "aclose"),  # R9.1 I1: a held tiffin check is kept as it was
)


def _closer(app: FastAPI, attr: str, path: str) -> Callable[[], Awaitable[None]]:
    async def close() -> None:
        obj = getattr(app.state, attr, None)
        if obj is None:
            return
        for part in path.split("."):
            obj = getattr(obj, part)
        await obj()

    return close


class _Closers:
    """Registers each close on an AsyncExitStack as its resource appears, so a failing close
    never skips the rest and a wiring failure closes what was already opened. The stack runs
    them last-in first-out: the session store, opened first, closes last."""

    def __init__(self, app: FastAPI, stack: contextlib.AsyncExitStack) -> None:
        self._app, self._stack, self._seen = app, stack, set[str]()

    def register_new(self) -> None:
        for attr, path in _CLOSABLES:
            if attr not in self._seen and getattr(self._app.state, attr, None) is not None:
                self._seen.add(attr)
                self._stack.push_async_callback(_closer(self._app, attr, path))


def _lifespan(
    s: Settings, inj: _Injected
) -> Callable[[FastAPI], contextlib.AbstractAsyncContextManager[None]]:
    @contextlib.asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        async with contextlib.AsyncExitStack() as stack:
            closers = _Closers(app, stack)
            built = build_storage(s) if inj.store is None else None
            docs, audit = _wire_core(app, s, inj, built)
            closers.register_new()
            wire_features(app, s, inj.undo, built, docs)  # slices 10-11
            closers.register_new()
            wire_slice12(app, s, docs, inj.drive)  # Maps + YouTube, Drive
            closers.register_new()
            wire_personal(app, s, docs)  # R2: vault, notes, things, DigiLocker inbox
            wire_home(app, s, docs, audit)  # R3: home link, camera, faces (tools need them)
            await wire_r4(app, s, docs, audit)  # R4: brain mode (loaded), vitals, health, people
            await wire_r6(app, s, docs, audit)  # R6: the build book (sealed releases, sessions)
            await wire_r11_1(app, s, docs, audit)  # R11.1: before R11 (its jobs ride that clock)
            await r7.wire_r7(app, s, docs, audit)  # R7: the same, for the four mobile parts
            await wire_r11(app, s, docs, audit)  # R11: the free proactive helpers (A-D)
            await r14.wire_r14(app, s, docs, audit)  # R14: backups, self-health, cost, No-AI 2
            stack.callback(r14.remove_log_handler, app)  # R14 I1: its errors handler comes off
            await r13.wire_r13(app, s, docs, audit)  # R13: the wardrobe (A-D), before the gateway
            await r18.wire_r18(app, s, docs, audit)  # R18: calls, before the gateway (its tools)
            r8.join_r8(app, s, docs)  # R8 I1: coaches, cameras, the home views (its tool, rows)
            r9.join_r9(app, s, docs, audit)  # R9 I1: the kitchen (A-D's ports over R11's parts)
            r91.join_r91(app, s, docs)  # R9.1 I1: the kitchen camera (E-H over R8's home path)
            r10.join_r10(app, s, docs, audit)  # R10 I1: Care (its store and A-C's ports)
            closers.register_new()
            _wire_gateway(app, s, inj, built, docs, audit)
            closers.register_new()
            _wire_brain(app, s, built, docs)
            closers.register_new()
            wire_privacy(app, s, docs, audit)  # R2 D14: after the gateway and the brief
            finish_wiring(app)  # the tick jobs, R14's one 5-minute clock, the brain's slots
            stack.push_async_callback(_drain_memory, app)  # runs first on the way out
            await adopt_legacy_sessions(app.state.store, s)
            log_up(app, s)
            yield

    return lifespan


def _install_middleware(app: FastAPI, s: Settings) -> None:
    """In this order (Starlette wraps outward, so the last added runs first): the body cap, the
    rate limit, R7's app lock, R6's guest show lock, the Google sign-in session (with its routes),
    then the trace id. The locks are added just before the session so they run INSIDE it."""
    # Every body is size-capped before it is parsed or authenticated (innermost, so a 413 still
    # gets the trace id); tighter per-route caps first; the 10 MB uploads are checked again.
    app.add_middleware(
        BodySizeLimit,
        max_bytes=MAX_BODY_BYTES,
        routes={
            ATTACH_PATH: ATTACH_BODY_BYTES,
            VAULT_UPLOAD_PATH: VAULT_BODY_BYTES,
            WEBHOOK_PATH: MAX_WEBHOOK_BYTES,  # R3: the bridge's signed events (128 KB)
            HOME_LINK_PATH: HOME_LINK_BYTES,  # R3: a link request is a few hundred bytes
            **r7.BODY_CAPS,  # R7: the phone's inbox (10 MB) and the share target's fallback
            **r13.BODY_CAPS,  # R13 H3: the wardrobe restore (its 30 MB ceiling)
        },
    )
    if s.rate_limit_per_minute > 0:
        app.middleware("http")(make_middleware(RateLimiter(s.rate_limit_per_minute)))
    if s.auth_mode is AuthMode.GOOGLE:
        r7.install_app_lock(app)  # R7 D21: inside the show lock (a slot until Part C's check)
        install_show_lock(app, s)  # R6 D10: every cookie session of the owner (bearer untouched)
        _install_google_sign_in(app, s)

    @app.middleware("http")
    async def trace_middleware(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        incoming = request.headers.get("x-trace-id")
        tid = incoming if incoming and len(incoming) <= 64 else new_trace_id()
        set_trace_id(tid)
        response = await call_next(request)
        response.headers["x-trace-id"] = tid
        response.headers["X-Content-Type-Options"] = "nosniff"
        if s.cookie_secure:  # i.e. not dev: we are behind TLS
            response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
        return response


def _install_google_sign_in(app: FastAPI, s: Settings) -> None:
    s._require_google_auth_config()
    assert s.session_secret is not None
    # Added after the http middlewares so it runs *before* them (Starlette wraps outward).
    app.add_middleware(
        SessionMiddleware,
        secret_key=s.session_secret.get_secret_value(),
        session_cookie="jarvis_session",
        max_age=s.session_cookie_max_age_s,
        same_site="lax",
        https_only=s.cookie_secure,
    )
    app.state.oauth = build_oauth(s)
    app.include_router(auth_router)
    if google_tools_configured(s):  # off (404 → "Not available") without a vault key
        register_tools_oauth(app.state.oauth, s)
        app.include_router(integrations_router)


def _install_core_errors(app: FastAPI) -> None:
    """Error mapping: never leak stack traces, always carry the trace id."""

    @app.exception_handler(RequestValidationError)
    async def _invalid(_: Request, exc: RequestValidationError) -> JSONResponse:
        # FastAPI's default echoes each bad `input` back: a NaN / Infinity in the JSON body (Python
        # reads them) then couldn't be rendered (a 500). Same shape, without echoing what was sent.
        errors = [{k: e[k] for k in ("type", "loc", "msg") if k in e} for e in exc.errors()]
        return _err(422, {"detail": errors})

    @app.exception_handler(SessionNotFound)
    async def _nf(_: Request, exc: SessionNotFound) -> JSONResponse:
        return _err(404, {"error": "session_not_found", "session_id": str(exc)})

    @app.exception_handler(SessionConflict)
    async def _conflict(_: Request, exc: SessionConflict) -> JSONResponse:
        # another window (on another instance) changed this conversation first; the body says
        # whether the owner's message was stored (MessageNotSaved) or only the reply was lost
        return _err(409, conflict_body(exc))

    @app.exception_handler(LookupError)
    async def _lookup(_: Request, exc: LookupError) -> JSONResponse:
        return _err(404, {"error": "not_found", "detail": str(exc)})

    @app.exception_handler(InputRejected)
    async def _bad(_: Request, exc: InputRejected) -> JSONResponse:
        return _err(422, {"error": "input_rejected", "detail": str(exc)})

    @app.exception_handler(LLMAuthError)
    async def _auth(_: Request, exc: LLMAuthError) -> JSONResponse:
        log.error("llm auth error", extra={"detail": str(exc)[:200]})
        return _err(502, {"error": "llm_auth", "detail": "LLM credentials rejected"})

    @app.exception_handler(BrainOff)
    async def _brain_off(_: Request, exc: BrainOff) -> JSONResponse:
        return _err(409, {"error": "brain_off", "detail": NO_AI_REFUSAL})

    @app.exception_handler(LLMError)
    async def _llm(_: Request, exc: LLMError) -> JSONResponse:
        log.error("llm error", extra={"detail": str(exc)[:500]})  # vendor text stays in logs
        return _err(503, {"error": "llm_unavailable", "detail": friendly_llm_error(exc)})

    @app.exception_handler(CSRFRejected)
    async def _csrf(_: Request, exc: CSRFRejected) -> JSONResponse:
        return _err(403, {"error": "csrf", "detail": "missing X-Requested-With header"})

    @app.exception_handler(BodyTooLarge)
    async def _body_too_large(_: Request, exc: BodyTooLarge) -> JSONResponse:
        return _err(413, too_large_body(str(exc.detail)))

    @app.exception_handler(SchedulerUnauthorized)
    async def _scheduler(_: Request, exc: SchedulerUnauthorized) -> Response:
        return Response(status_code=401, headers={"WWW-Authenticate": "Bearer"})


# Plain feature errors: (exception, status, error code); the detail is the exception's own words.
_FEATURE_ERRORS: tuple[tuple[type[Exception], int, str], ...] = (
    (BudgetReached, 402, "budget_reached"),
    (BudgetUnavailable, 503, "budget_unavailable"),
    (BudgetRejected, 422, "invalid_budget"),
    (BriefLimitReached, 429, "brief_limit"),
    (SettingsRejected, 422, "invalid_settings"),
    (ConsentRequired, 409, "consent_required"),
    (SensitiveRejected, 422, "sensitive"),
    (InvalidMemoryInput, 422, "input_rejected"),
    (MemoryFull, 409, "memory_full"),
    (MemoryUnavailable, 503, "memory_unavailable"),
    (ImportTooLarge, 413, "too_large"),
)


def _plain(status: int, code: str) -> Callable[[Request, Exception], Awaitable[JSONResponse]]:
    """A handler answering `status` {error: code, detail: the exception's own words}."""

    async def handler(_: Request, exc: Exception) -> JSONResponse:
        return _err(status, {"error": code, "detail": str(exc)})

    return handler


def _install_feature_errors(app: FastAPI) -> None:
    """Billing, brief and memory errors: {error, detail} with the exception's own words."""
    for exc_type, status, code in _FEATURE_ERRORS:
        app.add_exception_handler(exc_type, _plain(status, code))


def _include_routers(app: FastAPI, s: Settings, verifier: GoogleOIDCVerifier | None) -> None:
    app.include_router(v1_router)
    app.include_router(brief_router)
    app.include_router(usage_router)
    app.include_router(memory_router)
    app.include_router(web_router)
    app.include_router(media_router)
    app.include_router(deleted_router)
    install_voice(app)
    install_permissions(app)
    install_documents(app)
    install_drive(app)
    install_telegram(app)
    install_activity(app)
    install_offline(app)
    install_family(app)
    install_vault_inbox(app)  # R2 (before /v1/vault, whose prefix it shares)
    install_vault(app)
    install_belongings(app)
    install_notes(app)
    install_privacy(app)
    install_home(app)  # R3: /home/link, /home/webhook, the watchdog, /v1/home
    install_camera(app)  # R3: /v1/home/alarm, arm, disarm, cameras, feed, history
    install_faces(app)
    install_notify(app)  # R3: /v1/notify, /v1/push
    install_r4_routes(app)  # R4: /v1/vitals, /v1/health, /v1/connectors, /v1/people, brain mode
    install_r6_routes(app)  # R6: /v1/book (status, open, sections, show, close, resume, settings)
    install_r11_routes(app)  # R11: /v1/helpers (the gate) and the four parts' routes
    install_r11_1_routes(app)  # R11.1: /v1/series, /v1/input, /v1/facegroups, /v1/picture
    r7.install_r7_routes(app)  # R7: /app, /v1/vision, /v1/phone, /v1/watch, /v1/sos
    r14.install_r14_routes(app)  # R14: /v1/r14, /v1/backup, /v1/selfwatch, /v1/skills
    r13.install_r13_routes(app)  # R13: /v1/r13, /v1/wardrobe, /v1/laundry, /v1/outfits
    install_calls_routes(app)  # R18: /v1/calls (501 until I1 wires the parts), its 2 sockets
    r8.install_r8_routes(app)  # R8: /v1/coach (+ /day), /v1/camera (wired at join_r8)
    r9.install_r9_routes(app)  # R9 I0: /v1/kitchen (404 kitchen_off until I1 wires it)
    r91.install_r91_routes(app)  # R9.1 I0: /v1/kitchen/camera (404 kitchen_camera_off until I1)
    r10.install_r10_routes(app)  # R10 I0: /v1/care (404 care_off with care_enabled off)
    _mount_scheduler(app, s, verifier)
    app.include_router(console_router)


def create_app(
    settings: Settings | None = None,
    *,
    provider: LLMProvider | None = None,
    store: SessionStore | None = None,
    gateway: Gateway | None = None,
    brains: BrainRegistry | None = None,
    scheduler_verifier: GoogleOIDCVerifier | None = None,
    billing: Billing | None = None,
    voice_engines: VoiceEngines | None = None,
    undo: UndoBin | None = None,
    drive: DriveService | None = None,
) -> FastAPI:
    s = settings or get_settings()
    configure_logging(s.log_level, s.log_json)
    if provider is None and brains is None:
        s.require_prod_invariants()
    if note := google_tools_startup_note(s):
        log.warning(note)
    inj = _Injected(
        provider=provider,
        store=store,
        gateway=gateway,
        brains=brains,
        billing=billing,
        voice_engines=voice_engines,
        undo=undo,
        drive=drive,
    )
    # no /openapi.json (every route, to anyone), so FastAPI serves no /docs or /redoc either
    app = FastAPI(title="JARVIS", version=VERSION, lifespan=_lifespan(s, inj), openapi_url=None)
    _install_middleware(app, s)
    _install_core_errors(app)
    _install_feature_errors(app)
    _include_routers(app, s, scheduler_verifier)
    return app
