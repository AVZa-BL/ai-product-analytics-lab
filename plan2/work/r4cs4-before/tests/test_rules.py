"""Every example sentence of the rules (tests/data/rules), run through the checks that exist.

A Pass sentence gives no problem and a Fail sentence gives one that starts with the row's phrase.
A check that is not written yet is not run, so a row is a row of the rule that its file holds
and of every rule written before it: the files grow with the checks, and this file does not.
"""

from __future__ import annotations

import pytest

from tests.rules_harness import ROW_KEYS, load_rows, refusal, run

ROWS = load_rows()


@pytest.mark.parametrize("name", ROWS)
def test_a_row_is_met_by_the_checks_that_exist(name: str) -> None:
    row = ROWS[name]

    assert refusal(row, run(row)) is None


def test_the_rows_are_found_and_each_has_the_keys_of_a_row_and_no_other_but_a_battery_tag() -> None:
    found = {
        "evidence:1:D1-pass",
        "evidence:2:D1-fail",
        "evidence:3:D1-fail",
        "evidence:4:D1c-pass",
    }
    wrong = [
        n for n, row in ROWS.items() if not set(ROW_KEYS) <= set(row) <= {*ROW_KEYS, "battery"}
    ]

    assert found <= set(ROWS)  # a path that finds no file would leave nothing to run
    assert wrong == []
