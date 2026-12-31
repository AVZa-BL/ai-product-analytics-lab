"""Gaps of cohorts.py found by mutation: a cohort of one, an older-pair edge, a window state."""

from analyst_iv_diagnose.cohorts import older_cells, retention_cells, wilson
from tests.test_cohorts import (
    UNREAD,
    bounds,
    case_header,
    case_table,
    from_day,
    is_row,
    windows_of,
)


def test_wilson_of_a_cohort_of_one_is_an_interval_and_not_a_refusal():
    """Only a cohort of nobody is refused: one install, retained, has the interval 0.2065 to 1."""
    assert bounds(wilson(1, 1)) == (0.2065, 1.0)


def test_the_older_pair_is_made_when_the_table_starts_on_the_last_day_of_the_window_before():
    """The table holds a cohort of the window before (its last day, 11-15): the cells are there."""
    header = case_header()
    assert windows_of(header).before.last.isoformat() == "2026-11-15"
    cells = older_cells(case_table("C", from_day("2026-11-15")), header, windows_of(header))
    held = [(c.seg, c.state, c.cohort_size_base is not None, c.segment_sum) for c in cells]
    assert held == UNREAD


def test_a_window_with_a_missing_cell_after_one_not_yet_observable_is_missing():
    """A window is as weak as its weakest cell and missing is weaker, whichever cell comes first.

    The 24th is counted in weeks at age 1 (its last day is 12-01, after the last complete day), the
    25th is blank and due: the not-yet-observable cell comes before the missing one in the window.
    """

    def in_weeks_then_blank(row):
        if row["cohort_start"] == "2026-11-24" and row["age"] == "1":
            row = {**row, "age_unit": "week"}
        return {**row, "retained": ""} if is_row(row, "2026-11-25", "all") else row

    header = case_header()
    cells = retention_cells(case_table("B", in_weeks_then_blank), header, windows_of(header))
    assert {c.seg: c.state for c in cells} == {
        "all": "missing",
        "Android": "not_yet_observable",
        "iOS": "not_yet_observable",
    }
