"""Gaps of verify_figures that no test pinned: a direction word over a figure under 1, and what of
an event entry is read as its name and id (`_event`, `_without_event_name`)."""

from __future__ import annotations

from typing import Any

import pytest

from analyst_iv_diagnose.draft import DraftReport
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.verify_figures import check_figures
from tests.test_verify_figures import (
    CLOSED,
    DAU,
    FAMILIES,
    assert_lines_of,
    family,
    sentence,
)

WEB = {"metric": DAU, "win": "W1", "dim": "platform", "seg": "platform=Web"}
MOBILE = {**WEB, "seg": "platform=Mobile"}
EVENT = "ev6 | 2026-11-19 | release | platform=iOS | iOS 3.4: fixes 12 crashes"
# E19 a fall and E20 a rise, both under 1; E21 an event's description that holds a figure after
# its name; E22 a rollout share, which the changelog reader keeps as written, ` | ` included.
LEDGER: Ledger = FAMILIES.extended(
    [
        family("split", "-0.50", -0.5, "percent", stat="own_change_pct", **WEB),
        family("split", "0.40", 0.4, "percent", stat="own_change_pct", **MOBILE),
        family("event", EVENT, None, None, ev="ev6", stat="description"),
        family("event", "25% | staged", None, None, ev="ev6", stat="rollout_share"),
    ]
)


def lines_in_ledger(text: str, cites: tuple[str, ...], **fields: Any) -> list[str]:
    report = DraftReport(
        sentences=(sentence(text=text, cites=cites, section="conclusions", **fields),)
    )
    return [p.line() for p in check_figures(report, LEDGER, CLOSED)]


UNDER_ONE = [
    pytest.param("Web fell 0.50%.", ("E19",), [], id="a-fall-under-one-after-fell"),
    pytest.param(
        "Mobile fell 0.40%.",
        ("E20",),
        ["[D2] S1: direction: 'fell' reads 0.40% as a fall, but E20 holds 0.40, which is a rise"],
        id="a-rise-under-one-after-fell-is-refused",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), UNDER_ONE)
def test_D2_a_figure_under_one_after_a_direction_word_is_a_magnitude_of_that_direction(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_in_ledger(text, cites), expected)


@pytest.mark.parametrize(
    ("text", "cite"),
    [
        pytest.param("iOS 3.4 fixes 12 crashes.", "E21", id="a-figure-of-the-description-text"),
        pytest.param("The rollout share was 25%.", "E22", id="a-bar-in-a-rollout-share"),
    ],
)
def test_D2_only_the_id_and_the_name_of_an_event_description_are_no_figures_of_its_entry(
    text: str, cite: str
) -> None:
    assert lines_in_ledger(text, (cite,)) == []
