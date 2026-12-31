"""A 7-day cohort of a retention table is the window itself: `rows_complete` finds the row of each
week of the base and current windows by the first and last day of the window."""

from datetime import date, timedelta

import pytest

from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.periods import build_windows
from analyst_iv_diagnose.quality import run_checks
from analyst_iv_diagnose.readers.retention import Cell, RetentionTable
from tests.case_data import file_set

BASE, CURRENT = date(2026, 11, 16), date(2026, 11, 23)  # the first days of the case's two weeks


def week_cell(start: date) -> Cell:
    return Cell(
        cohort_start=start, cohort_end=start + timedelta(days=6), age=1, age_unit="day",
        cohort_size=1000, retained=400, dim=None, seg="all", line=0,
    )  # fmt: skip


@pytest.mark.parametrize(
    ("held", "state", "reason"),
    [
        pytest.param((BASE, CURRENT), "passed", "", id="a-row-for-each-week-of-the-two-windows"),
        pytest.param(
            (BASE,), "failed", "2026-11-23 D1 all has no row", id="the-current-week-lacks-its-row"
        ),
    ],
)
def test_a_table_of_7_day_cohorts_wants_one_row_for_each_window(held, state, reason):
    path = file_set("B")["header"]
    header = read_header(path.read_text(), source=path.name, flags={}).header
    windows = build_windows(header.current, header.base, header.basis)
    table = RetentionTable(
        segment_columns=(), cells=tuple(week_cell(start) for start in held), cohort_grain="week"
    )

    check = next(
        c for c in run_checks(header, windows, None, retention=table) if c.name == "rows_complete"
    )

    assert (check.state, check.reason) == (state, reason)
