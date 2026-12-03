# src/jarvis/api/care.py
"""R10 I0 seam S5 (docs/plans/r10-care.md v10.0.1 4.5, 4.9, D2, D4, D5; ADR-75, ADR-77): Care's
routes. Owner-only (`require_auth` + `current_user`; cookie writes need `X-Requested-With:
JARVIS`), `no-store`, JSON object bodies of at most 16 KB, every write spending from the owner's
`care` bucket (R8's `write_limit`). Errors are `{error, detail}` in plain words, never library
text. Care is on the console only: no AI tool, Telegram, brief, push or nudge reads these.

    GET    /v1/care                    his people (their yes), `me` (his own set-up: R10 I1),
                                       the statements, his settings, the checks shown (D3's two
                                       groups), the named sources and
                                       (R10 B, S5's contract line) `checklist`: the CDC's
                                       questions and tips for each room, by id (B's `Checklist`;
                                       None until wired), so the console never holds its own copy
    POST   /v1/care/people             add a person with their own yes (A's `People`)
    PUT    /v1/care/people/{pid}       name, relation, age group, clinician range, renewal, refs;
                                       `me` (R10 I1): his own refs and clinician range -> {me}
    DELETE /v1/care/people/{pid}       {proof}: the person and ALL their data (the passkey:
                                       `privacy_delete`, target `care:<pid>`)
    GET    /v1/care/readings?who=&days= a person's readings, newest first (A's `Readings`)
    POST   /v1/care/readings           {use, who, tally, confirmed: true}: nothing before Confirm
    DELETE /v1/care/readings/{rid}
    POST   /v1/care/skin/open          {who, proof}: the console only (a bearer token: 403), a
                                       fresh passkey check each time (`care_open`, bound to "me"
                                       or the person: R10 C's contract line on S5) -> a view
                                       token for 5 minutes (C's `Skin`; audited)
    GET    /v1/care/skin?who=          the view token in `X-Care-View`
    POST   /v1/care/skin               {who, tally}: the view token in `X-Care-View`
    DELETE /v1/care/skin/{sid}?who=    one result (R10 I1): the view token in `X-Care-View`
    PUT    /v1/care/settings           keep days per kind, the unit (A's `People.settings`)

`app.state.care` is a `CareApp` (wired by `api/r10_wiring.py`); without it, or with
`care_enabled` off, every route answers 404 `care_off`. A route whose builder's port is not wired
answers 501 `not_built`, never a made-up answer; 409 `not_sealed` without the token key; 409
`full`; 422 `bad_request` (a builder's `Refused` in its own plain words) or the yes's own code
(`consent_missing`, `child_needs_guardian`, `no_consent`); 403 for a passkey refused; 503
`unavailable`. Every route reaches its builder through a port (`jarvis.coach.care.ports`): no
builder edits this file after I0. Names are his words: shown with textContent, never followed.
"""

from __future__ import annotations

import json
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from typing import Any, get_args

from fastapi import APIRouter, Depends, Header, Path, Query, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from jarvis.api.auth import fresh_sign_in_left, require_auth, session_email
from jarvis.api.body import BodyTooLarge, read_capped
from jarvis.api.coach import write_limit
from jarvis.api.identity import current_user
from jarvis.coach.care.consent import STATEMENTS, ConsentRejected
from jarvis.coach.care.models import (
    CONSENT_VERSION,
    KEEP_DAYS_RANGE,
    ME,
    PERSON_ID,
    READING_ID,
    SKIN_ID,
    SKIN_WHO,
    is_who,
)
from jarvis.coach.care.ports import (
    NOT_BUILT,
    VIEW_S,
    Bands,
    Checklist,
    MaskGate,
    NotBuilt,
    People,
    Readings,
    Refused,
    Skin,
)
from jarvis.coach.care.store import CareFull, CareOff, CareStore, CareUnavailable
from jarvis.coach.usecases import ROOMS
from jarvis.config import AuthMode
from jarvis.logging import get_logger
from jarvis.permissions.errors import (
    PasskeyDataUnreadable,
    PasskeyRejected,
    PasskeyRequired,
    ProofRequired,
)
from jarvis.permissions.models import PasskeyProof

log = get_logger(__name__)

PREFIX = "/v1/care"
BODY_MAX = 16 * 1024
NO_STORE = {"Cache-Control": "no-store"}
OFF = {"error": "care_off", "detail": "Care isn't switched on here."}
UNAVAILABLE = "Care couldn't be reached just now, Sir."
BAD = "That request isn't one JARVIS takes."
CONSOLE_ONLY = "Open the JARVIS console in your browser to do this."
REAUTH = "Sign in with Google again (within 5 minutes) to do this."
PROOF_NEEDED = "This needs a passkey or a recent Google sign-in; this server has neither."
VIEW_HEADER = "X-Care-View"
OPEN_KEYS = frozenset({"who", "proof"})  # R10 review: skin's door takes these only
WRITES_PER_MINUTE = 60
DAYS_MAX = KEEP_DAYS_RANGE[1]
# D3: which checks show, in two groups (thermometer and fall hazards for everyone; the set-up and
# skin checks "For someone at home who uses one"). Q3's answer may move a check: one constant.
CHECK_GROUPS: dict[str, tuple[str, ...]] = {
    "everyone": ("thermo", "fall-survey"),
    "for_someone": ("sleep-setup", "bed-incline", "nebuliser", "skin"),
}

router = APIRouter(
    prefix=PREFIX,
    dependencies=[Depends(require_auth), Depends(write_limit("care", WRITES_PER_MINUTE))],
)


@dataclass
class CareApp:
    """The store (I0) and the builders' ports (None until I1 wires them)."""

    store: CareStore
    people: People | None = None  # A
    readings: Readings | None = None  # A
    bands: Bands | None = None  # A (the NHS's lines)
    checklist: Checklist | None = None  # B (the CDC's questions)
    skin: Skin | None = None  # C
    mask: MaskGate | None = None  # C (D10's gate)


def _answer(status: int, body: dict[str, Any]) -> JSONResponse:
    return JSONResponse(status_code=status, content=body, headers=NO_STORE)


def _err(status: int, error: str, detail: str) -> JSONResponse:
    return _answer(status, {"error": error, "detail": detail})


def _not_built() -> JSONResponse:
    return _err(501, "not_built", NOT_BUILT)


def _app(request: Request) -> CareApp | None:
    found = getattr(request.app.state, "care", None)
    return found if isinstance(found, CareApp) else None


async def _body(request: Request, *, empty_ok: bool = False) -> dict[str, Any]:
    raw = await read_capped(request, BODY_MAX, too_large=lambda: BodyTooLarge(BODY_MAX))
    data = json.loads(raw or (b"{}" if empty_ok else b"null"))
    if not isinstance(data, dict):
        raise ValueError(BAD)
    return data


Work = Callable[[CareApp], Awaitable[JSONResponse]]


async def _do(request: Request, work: Work) -> JSONResponse:
    app = _app(request)
    if app is None:
        return _answer(404, OFF)
    try:
        return await work(app)
    except CareOff as exc:
        return _err(409, "not_sealed", str(exc))
    except CareFull as exc:
        return _err(409, "full", str(exc))
    except CareUnavailable as exc:
        return _err(503, "unavailable", str(exc))
    except NotBuilt:  # an I0 stub wired before its builder's part arrived
        return _not_built()
    except BodyTooLarge:
        raise
    except ConsentRejected as exc:  # the yes's own code (Faces' codes, no_consent)
        return _err(422, exc.code, str(exc))
    except Refused as exc:  # a builder's refusal in its own plain words
        return _err(422, "bad_request", str(exc)[:200] or BAD)
    except (ValueError, ValidationError):
        return _err(422, "bad_request", BAD)
    except Exception as exc:  # noqa: BLE001 - plain words, the class in the log
        log.warning("care route failed", extra={"error": type(exc).__name__})
        return _err(503, "unavailable", UNAVAILABLE)


def _console_only(request: Request) -> JSONResponse | None:
    s = request.app.state.settings
    if s.auth_mode is AuthMode.GOOGLE and session_email(request, s) is None:
        return _err(403, "console_only", CONSOLE_ONLY)
    return None


def _proof_failure(exc: Exception) -> JSONResponse:
    if isinstance(exc, PasskeyRequired):
        return _err(403, "passkey_required", str(exc))
    if isinstance(exc, (PasskeyRejected, ProofRequired)):
        return _err(403, "passkey_rejected", str(exc))
    return _err(503, "passkeys_unreadable", "Your passkeys can't be read right now.")


async def _prove(
    request: Request, uid: str, purpose: str, target: str, raw: object
) -> JSONResponse | None:
    """A passkey check for exactly (purpose, target); else a Google sign-in under 5 minutes old;
    token-mode dev only: nothing. Fails closed. None when proven, else the refusal."""
    proof = PasskeyProof.model_validate(raw) if raw is not None else None
    perms = getattr(request.app.state, "permissions", None)
    if perms is not None:
        try:
            if await perms.check_purpose(uid, purpose, target, proof) is not None:
                return None
        except (PasskeyRequired, PasskeyRejected, ProofRequired, PasskeyDataUnreadable) as exc:
            return _proof_failure(exc)
    s = request.app.state.settings
    if s.auth_mode is AuthMode.GOOGLE:
        return None if fresh_sign_in_left(request, s) else _err(403, "proof_required", REAUTH)
    return None if s.env == "dev" else _err(403, "proof_required", PROOF_NEEDED)


def _checklist(port: Checklist | None) -> dict[str, Any] | None:
    """R10 B (S5's contract line): each room's questions by id, every question and tip once."""
    if port is None:
        return None
    items: dict[str, dict[str, str]] = {}
    rooms: dict[str, list[str]] = {}
    for room in get_args(ROOMS):
        got = port.room(room)
        rooms[room] = [str(i["id"]) for i in got]
        for i in got:
            items.setdefault(str(i["id"]), {k: str(i[k]) for k in ("id", "question", "tip")})
    return {"items": list(items.values()), "rooms": rooms}


def _who(raw: object) -> str:
    if not is_who(raw):
        raise ValueError(BAD)
    return str(raw)


# ---- reading -------------------------------------------------------------------------------------
@router.get("", response_model=None)
async def care(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        doc = await a.store.people(uid)
        adult, child = STATEMENTS[CONSENT_VERSION]
        sources = [
            *(a.bands.sources() if a.bands is not None else []),
            *(a.checklist.sources() if a.checklist is not None else []),
        ]
        return _answer(200, {
            "sealed": a.store.sealed,
            "people": [p.model_dump(mode="json") for p in doc.people],
            "settings": doc.settings.model_dump(mode="json"),
            "me": doc.me.model_dump(mode="json"),
            "statements": {"version": CONSENT_VERSION, "adult": adult, "child": child},
            "checks": {k: list(v) for k, v in CHECK_GROUPS.items()},
            "mask_live": a.mask.live() if a.mask is not None else False,
            "sources": sources,
            "checklist": _checklist(a.checklist),
            "rev": doc.rev,
        })  # fmt: skip

    return await _do(request, work)


# ---- people and their yes ------------------------------------------------------------------------
@router.post("/people", response_model=None)
async def care_add(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        if a.people is None:
            return _not_built()
        person = await a.people.add(uid, await _body(request))
        return _answer(201, {"person": person.model_dump(mode="json")})

    return await _do(request, work)


@router.put("/people/{pid}", response_model=None)
async def care_change(
    request: Request, pid: str = Path(pattern=SKIN_WHO.pattern), uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        if a.people is None:
            return _not_built()
        if pid == ME:  # R10 I1: his own set-up (references, bed range); never a name or a yes
            me = await a.people.change_me(uid, await _body(request))
            return _answer(200, {"me": me.model_dump(mode="json")})
        person = await a.people.change(uid, pid, await _body(request))
        return _answer(200, {"person": person.model_dump(mode="json")})

    return await _do(request, work)


@router.delete("/people/{pid}", response_model=None)
async def care_remove(
    request: Request, pid: str = Path(pattern=PERSON_ID.pattern), uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        refused = _console_only(request)
        if refused is not None:
            return refused
        body = await _body(request, empty_ok=True)
        refused = await _prove(request, uid, "privacy_delete", f"care:{pid}", body.get("proof"))
        if refused is not None:
            return refused
        if a.people is None:
            return _not_built()
        gone = await a.people.remove(uid, pid)
        return _answer(200 if gone else 404, {"deleted": gone})

    return await _do(request, work)


@router.put("/settings", response_model=None)
async def care_settings(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        if a.people is None:
            return _not_built()
        got = await a.people.settings(uid, await _body(request))
        return _answer(200, {"settings": got.model_dump(mode="json")})

    return await _do(request, work)


# ---- readings and checks -------------------------------------------------------------------------
@router.get("/readings", response_model=None)
async def care_readings(
    request: Request,
    who: str | None = Query(default=None, max_length=15),
    days: int = Query(default=30, ge=1, le=DAYS_MAX),
    uid: str = Depends(current_user),
) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        whose = None if who is None else _who(who)
        if a.readings is None:
            return _not_built()
        found = await a.readings.list(uid, whose, days)
        return _answer(200, {"readings": [r.model_dump(mode="json") for r in found]})

    return await _do(request, work)


@router.post("/readings", response_model=None)
async def care_keep(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        if a.readings is None:
            return _not_built()
        kept = await a.readings.keep(uid, await _body(request))
        return _answer(201, {"kept": kept.model_dump(mode="json")})

    return await _do(request, work)


@router.delete("/readings/{rid}", response_model=None)
async def care_forget(
    request: Request, rid: str = Path(pattern=READING_ID.pattern), uid: str = Depends(current_user)
) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        if a.readings is None:
            return _not_built()
        gone = await a.readings.delete(uid, rid)
        return _answer(200 if gone else 404, {"deleted": gone})

    return await _do(request, work)


# ---- skin: the strictest (ADR-77) ----------------------------------------------------------------
@router.post("/skin/open", response_model=None)
async def care_skin_open(request: Request, uid: str = Depends(current_user)) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        refused = _console_only(request)
        if refused is not None:
            return refused
        body = await _body(request)
        who = str(body.get("who", ""))
        if not SKIN_WHO.match(who) or not set(body) <= OPEN_KEYS:  # "me" or a person in Care
            raise ValueError(BAD)
        refused = await _prove(request, uid, "care_open", who, body.get("proof"))
        if refused is not None:
            return refused
        if a.skin is None:
            return _not_built()
        return _answer(200, {"token": await a.skin.open(uid, who), "expires_in": VIEW_S})

    return await _do(request, work)


@router.get("/skin", response_model=None)
async def care_skin(
    request: Request,
    who: str = Query(pattern=SKIN_WHO.pattern),
    token: str = Header(default="", alias=VIEW_HEADER, max_length=128),
    uid: str = Depends(current_user),
) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        refused = _console_only(request)
        if refused is not None:
            return refused
        if a.skin is None:
            return _not_built()
        found = await a.skin.list(uid, who, token)
        return _answer(200, {"skin": [r.model_dump(mode="json") for r in found]})

    return await _do(request, work)


@router.post("/skin", response_model=None)
async def care_skin_keep(
    request: Request,
    token: str = Header(default="", alias=VIEW_HEADER, max_length=128),
    uid: str = Depends(current_user),
) -> JSONResponse:
    async def work(a: CareApp) -> JSONResponse:
        refused = _console_only(request)
        if refused is not None:
            return refused
        body = await _body(request)
        who = str(body.get("who", ""))
        if not SKIN_WHO.match(who):
            raise ValueError(BAD)
        if a.skin is None:
            return _not_built()
        kept = await a.skin.keep(uid, who, token, body)
        return _answer(201, {"kept": kept.model_dump(mode="json")})

    return await _do(request, work)


@router.delete("/skin/{sid}", response_model=None)
async def care_skin_forget(
    request: Request,
    sid: str = Path(pattern=SKIN_ID.pattern),
    who: str = Query(pattern=SKIN_WHO.pattern),
    token: str = Header(default="", alias=VIEW_HEADER, max_length=128),
    uid: str = Depends(current_user),
) -> JSONResponse:
    """R10 I1 (D's history): one skin result, behind the same passkey door."""

    async def work(a: CareApp) -> JSONResponse:
        refused = _console_only(request)
        if refused is not None:
            return refused
        if a.skin is None:
            return _not_built()
        gone = await a.skin.delete(uid, who, token, sid)
        return _answer(200 if gone else 404, {"deleted": gone})

    return await _do(request, work)


__all__ = ["CHECK_GROUPS", "PREFIX", "VIEW_HEADER", "CareApp", "router"]
