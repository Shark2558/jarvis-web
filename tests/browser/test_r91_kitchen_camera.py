# tests/browser/test_r91_kitchen_camera.py -- R9.1 builder E (docs/plans/r9-1-kitchen-camera.md v9.1.2 sections 4.7,
# 4.9, 6, 9; D7, D8, D15; the approved mockups on r9-1-mockups @ a89e52f) in a real Chromium:
#   - D15: R9's Kitchen pane draws its amber chips with the console's data-status, so they show amber (red first)
# ruff: noqa: E501 -- JavaScript strings
from __future__ import annotations

from typing import Any

import pytest
import test_r9_kitchen_pane as r9

pytestmark = pytest.mark.browser
browser = r9.browser  # R9's Chromium with the fake camera (one per file)

# the colour a chip shows, beside the colour the console's own token gives (a probe span styled with the token)
COLOUR_JS = """([sel, token]) => { const el = document.querySelector(sel); if (!el) return null;
  const probe = document.createElement('span'); probe.style.color = 'var(' + token + ')'; el.parentNode.append(probe);
  const out = { chip: getComputedStyle(el).color, token: getComputedStyle(probe).color, plain: getComputedStyle(el.parentNode).color };
  probe.remove(); return out; }"""


def colour(page: Any, sel: str, token: str) -> dict[str, str]:
    got = page.evaluate(COLOUR_JS, [sel, token])
    assert got is not None, sel
    return dict(got)


# ---- D15: R9's amber chips --------------------------------------------------------------------------------------------
def test_d15_the_kitchen_panes_amber_chip_uses_data_status_and_shows_amber(
    browser: Any, server_url: str, token: str
) -> None:
    k = r9.kit(browser, server_url, token)
    try:
        r9._to_state(k, "cant")  # "Can't read this one": an amber card, its chip amber
        sel = "#p-camera .r9-body .vt-card.r8-warn .rhead .vt-chip"
        k.page.locator(sel).first.wait_for()
        assert k.page.locator(sel).first.get_attribute("data-status") == "amber"
        got = colour(k.page, sel, "--amber-ink")
        assert got["chip"] == got["token"], got
        assert k.c.errors == [] and k.c.csp_violations() == []
    finally:
        k.c.close()


def test_d15_the_pantrys_running_low_and_use_soon_chips_show_amber_too(
    browser: Any, server_url: str, token: str
) -> None:
    k = r9.kit(browser, server_url, token)
    try:
        r9.helpers_kitchen(k)  # R9's pantry markers: "2 running low", "Use soon", "Running low"
        for sel in ("#p-helpers .r9-sum .vt-chip", "#p-helpers .r8-sess .hp-txt b .vt-chip"):
            k.page.locator(sel).first.wait_for()
            assert k.page.locator(sel).first.get_attribute("data-status") == "amber", sel
            got = colour(k.page, sel, "--amber-ink")
            assert got["chip"] == got["token"], (sel, got)
        assert k.c.errors == []
    finally:
        k.c.close()
