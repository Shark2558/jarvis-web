# src/jarvis/coach/care/consent.py
"""R10 I0 seam S2 (docs/plans/r10-care.md v10.0.1 4.4, D2, ADR-75): each person's own yes to Care.

Faces' rule (R3, `jarvis.faces.consent`) with statements of its own: a yes to face recognition is
not a yes to keeping care readings. An adult agrees for themselves; a child (any age group but
adult) through a parent or legal guardian. Refusals reuse Faces' codes (`consent_missing`,
`child_needs_guardian`); a reading for someone without a yes on record is `no_consent`. "Me" (the
owner) needs none. A yes older than a year shows Faces' yearly question; it stops nothing.

The statements are fixed text with a version (`cc1`); builder A may set their final words by a
contract line, held by the care scan (tests/test_r8_not_medical.py).
"""

from __future__ import annotations

from datetime import datetime, timedelta

from jarvis.coach.care.models import CONSENT_VERSION, ME, CarePeople, CarePerson, is_person
from jarvis.faces.consent import ConsentRejected

YEARLY = timedelta(days=365)
_ADULT = (
    "{name} agreed that JARVIS may keep their care readings and checks on my account, as numbers "
    "only and never a picture; it is not medical advice; they can ask me to delete them at any time"
)
_CHILD = (
    "{name} is under 18 and I am their parent or legal guardian (or have their parent's "
    "agreement); JARVIS keeps their care readings and checks as numbers only, never a picture"
)
STATEMENTS = {CONSENT_VERSION: (_ADULT, _CHILD)}
NO_YES = "Tick the statement first: Care keeps nothing for anyone without their own yes."
CHILD_YES = "A child needs a parent's or legal guardian's yes."
ADULT_YES = "An adult has to agree for themselves; a guardian can't agree for them."
NO_CONSENT = "That person has no yes on record in Care, so nothing is kept for them."


class NoConsent(ConsentRejected):
    def __init__(self) -> None:
        super().__init__("no_consent", NO_CONSENT)


def statement(version: str, child: bool, name: str = "<name>") -> str:
    found = STATEMENTS.get(version)
    if found is None:
        raise ConsentRejected("consent_missing", "That statement is out of date.")
    return found[1 if child else 0].format(name=name)


def check(*, child: bool, given_by: str, version: str, confirm: object) -> None:
    """Raises `ConsentRejected` unless the right statement was ticked by the right person."""
    if confirm is not True or version not in STATEMENTS:
        raise ConsentRejected("consent_missing", NO_YES)
    if child and given_by != "parent_guardian":
        raise ConsentRejected("child_needs_guardian", CHILD_YES)
    if not child and given_by != "self":
        raise ConsentRejected("consent_missing", ADULT_YES)


def may_keep(people: CarePeople, who: str) -> None:
    """Raises `NoConsent` unless `who` is him or a person in Care with a current statement."""
    if who == ME:
        return
    found = people.person(who) if is_person(who) else None
    if found is None or found.consent_version not in STATEMENTS:
        raise NoConsent()


def renewal_due(person: CarePerson, now: datetime) -> bool:
    """Faces' yearly question (it does not stop anything)."""
    return now - datetime.fromisoformat(person.consent_at) > YEARLY


__all__ = [
    "STATEMENTS",
    "YEARLY",
    "ConsentRejected",
    "NoConsent",
    "check",
    "may_keep",
    "renewal_due",
    "statement",
]
