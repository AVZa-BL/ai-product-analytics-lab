"""Gaps that mutation of `tables.py` found in the retention, installs, contrast and events tables:
what a table prints when it has nothing to print, and what the installs table says of a rise."""

from __future__ import annotations

from dataclasses import replace

import pytest

from analyst_iv_diagnose import tables
from analyst_iv_diagnose.computed_table import facts
from analyst_iv_diagnose.ledger import Ledger
from tests.test_retention_pipeline import DEFINITION, case, six_weeks


@pytest.mark.parametrize(
    "table",
    [
        pytest.param(lambda ledger: tables.retention_tables(ledger, None), id="retention"),
        pytest.param(tables.contrast_table, id="contrast"),
        pytest.param(tables.events_table, id="events"),
    ],
)
def test_a_table_with_no_entry_to_print_is_an_empty_list(table):
    """The lines of a table are a list also when there are none, so that they can be spread."""
    assert table(Ledger()) == []


def test_the_retention_table_lists_no_age_when_the_file_holds_only_declared_ones():
    """The six-week file holds D1 alone, which the header declares: nothing follows the
    definition."""
    diagnosis = six_weeks()

    lines = tables.retention_tables(diagnosis.ledger, diagnosis.computed)

    assert lines[-1] == f"definition: {DEFINITION}"


def test_the_installs_of_a_rise_print_the_days_above_the_base_week_not_those_below_it():
    """The case with its installs read as a rise: the columns say `above` and carry its days."""
    computed = case().computed
    rose = replace(computed, installs=tuple(replace(i, rise=True) for i in computed.installs))

    lines = tables.installs_table(Ledger().extended(facts(rose)))

    assert lines[:5] == [
        "| segment | installs base | installs current | change % | first day above base"
        " | days above base | installs onset |",
        "| --- | --- | --- | --- | --- | --- | --- |",
        "| all | 6438 | 4411 | -31.48 | 2026-11-23 | 7 | n/a |",
        "| platform=Android | 2464 | 2400 | -2.60 | 2026-11-24 | 3 | n/a |",
        "| platform=iOS | 3974 | 2011 | -49.40 | 2026-11-23 | 7 | n/a |",
    ]
