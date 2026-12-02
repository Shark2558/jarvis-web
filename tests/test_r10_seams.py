# tests/test_r10_seams.py -- R10 I0 seams (docs/plans/r10-care.md v10.0.1 section 7.1): S3 the
# keyring purpose `care`, S4 the passkey purpose `care_open` bound to one person in Care. Numbers
# and fixed labels only: never a word of his, a box or a picture kept.
from __future__ import annotations

from pathlib import Path
from typing import get_args

import pytest

from jarvis import keyring
from jarvis.permissions.groups import PermissionRejected
from jarvis.permissions.models import CARE_OPEN_TARGET, TARGETED_PURPOSES, Purpose
from jarvis.permissions.service import purpose_binding

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "src" / "jarvis" / "api" / "static"
PERSON = "cp_0123456789ab"


# ---- S3 · the keyring purpose `care` -------------------------------------------------------------
def test_care_is_its_own_key_never_the_coachs() -> None:
    assert keyring.PURPOSES[-1] == "care" and keyring.PURPOSES[-2] == "coach"
    ring = keyring.Keyring(bytes(range(11, 43)))
    blob = ring.cipher("care").encrypt(b"x", aad="care_readings/u/v1")
    with pytest.raises(Exception):  # noqa: B017 - each purpose is its own key
        ring.cipher("coach").decrypt(blob, aad="care_readings/u/v1")
    assert ring.cipher("care").decrypt(blob, aad="care_readings/u/v1") == b"x"


# ---- S4 · the passkey purpose `care_open` --------------------------------------------------------
def test_care_open_is_a_targeted_purpose_bound_to_one_person() -> None:
    assert "care_open" in get_args(Purpose) and "care_open" in TARGETED_PURPOSES
    assert CARE_OPEN_TARGET == r"^cp_[0-9a-f]{12}$"
    assert purpose_binding("u", "care_open", PERSON)
    other = purpose_binding("u", "care_open", "cp_ba9876543210")
    assert other != purpose_binding("u", "care_open", PERSON)  # one person's proof only


@pytest.mark.parametrize(
    "target", [None, "", "me", "fp_0123456789ab", "cp_0123456789AB", "cp_0123", "pl_0123456789ab"]
)
def test_care_open_refuses_any_other_target(target: str | None) -> None:
    with pytest.raises(PermissionRejected):
        purpose_binding("u", "care_open", target)


def test_the_console_passkey_helper_knows_care_open() -> None:
    js = (STATIC / "console-permissions.js").read_text(encoding="utf-8")
    allowed = js.split("prove: (purpose, target)")[1][:400]
    assert "'care_open'" in allowed
    assert "'phone_link', 'device_unlock'].includes(purpose)" in js  # R7's pin holds
