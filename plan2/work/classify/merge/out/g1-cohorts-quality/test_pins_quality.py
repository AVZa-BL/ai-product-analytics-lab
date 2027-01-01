"""Behaviour of the checks of `quality.py` that read the retention table and that the rest of the
suite left unpinned: a seven-day cohort is the window itself, the partial window reads the cells of
both windows, `rows_complete` reads the retention table beside a breakdown and when it holds no
`all` row, and `parts_sum_to_total` names its first failure. The helpers are those of
`tests/test_retention_pipeline.py` and `tests/test_quality.py`.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date

import pytest

from analyst_iv_diagnose.quality import run_checks
from analyst_iv_diagnose.readers.breakdown import TOTAL, read_breakdown
from analyst_iv_diagnose.readers.retention import read_retention
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set
from tests.test_quality import named, rows, table
from tests.test_retention_pipeline import D25, RET, blank, cell, check_of, checked, world

WEEKS = (
    "cohort_start,cohort_end,age,age_unit,cohort_size,retained\n"
    "2026-11-16,2026-11-22,1,week,1000,300\n"
    "2026-11-23,2026-11-29,1,week,800,200\n"
)


def breakdown_of(header, text=None):
    path = file_set("B")["breakdown"]
    return read_breakdown(
        read_table(path.name, path.read_bytes() if text is None else text.encode()), header
    )


def test_a_table_of_seven_day_cohorts_holds_one_cohort_per_window_for_rows_complete():
    header, windows, _ = world(as_of=date(2026, 12, 6))  # the week of the 23rd ends on the 6th
    header = replace(header, headline="retention", metric=RET)
    weeks = read_retention(read_table("retention.csv", WEEKS.encode()), header)

    assert checked("rows_complete", header, windows, weeks) == ("passed", "")


def test_the_partial_window_of_a_retention_headline_counts_the_cells_of_both_windows():
    """The last day of the base week is provisional as well: the reason counts it with the seven
    days of the current week."""
    header, windows, retention = world(as_of=date(2026, 12, 1))
    header = replace(
        header, headline="retention", metric=RET, retention=replace(header.retention, lag_days=8)
    )

    state, reason = checked("partial_window", header, windows, retention)

    assert state == "not_checkable"
    assert reason.startswith("8 cells")


@pytest.mark.parametrize(
    ("damage", "letters", "state"),
    [
        pytest.param(blank, "Android", "failed", id="a-blank-cell"),
        pytest.param(
            lambda table: table, "ALL", "passed", id="a-breakdown-value-in-the-letters-of-all"
        ),
    ],
)
def test_rows_complete_reads_the_retention_table_beside_a_breakdown(damage, letters, state):
    """A fault of the table fails the check, and its `all` row is no segment of the breakdown."""
    header, windows, retention = world()
    text = file_set("B")["breakdown"].read_text().replace("Android", letters)

    check = check_of(
        "rows_complete", header, windows, damage(retention), breakdown_of(header, text)
    )

    assert check.state == state


def test_a_retention_table_with_no_all_row_fails_rows_complete_for_both_windows():
    """The reader takes two segment columns that each hold `all` in some row but never in the same
    one: the total of each cohort is then read as a split by the second column, and no row is the
    total. Seven cohort days of each window lack it at the one declared age."""
    header, windows, retention = world()
    cells = tuple(
        replace(c, dim="country", seg="US") if c.dim is None else c for c in retention.cells
    )
    split = replace(retention, segment_columns=("platform", "country"), cells=cells)

    state, reason = checked("rows_complete", header, windows, split)

    assert state == "failed"
    assert reason.startswith("14 ")
    assert "D1 all has no row" in reason


@pytest.mark.parametrize(
    ("given", "begins"),
    [
        pytest.param("retention-alone", "no row for", id="retention-alone"),
        pytest.param("adds-up", "no row for", id="with-a-breakdown-that-adds-up"),
        pytest.param("off", "the parts of", id="a-breakdown-that-fails-too-is-said-first"),
    ],
)
def test_parts_sum_to_total_names_the_first_failure_and_the_breakdowns_before_the_retentions(
    given, begins
):
    """With one segment value, the pair of the current week fails for a row that the cohort of the
    25th lacks and the older pair for a sum: two failures, of which the first is said."""
    header, windows, retention = world("C")
    lone = replace(retention, cells=tuple(c for c in retention.cells if c.seg != "Android"))
    gone = cell(lone, D25, 1)
    two = replace(lone, cells=tuple(c for c in lone.cells if c is not gone))
    whole = breakdown_of(header)
    first_total = next(r for r in whole.rows if all(value == TOTAL for value in r.dims))
    off = replace(
        whole,
        rows=tuple(replace(r, value=r.value + 1) if r is first_total else r for r in whole.rows),
    )
    data = {"retention-alone": None, "adds-up": whole, "off": off}[given]

    check = check_of("parts_sum_to_total", header, windows, two, data)

    assert check.state == "failed"
    assert check.reason.startswith(begins)


def test_a_total_row_with_no_parts_does_not_sum():
    """A period that holds only its (total) row, of 1, has parts that add to 0."""
    header, windows, _ = world()
    text = rows("2026-11-23,iOS,1", "2026-11-23,(total),1", "2026-11-24,(total),1")

    check = named(run_checks(header, windows, table(text, header)))["parts_sum_to_total"]

    assert check.state == "failed"
    assert "2026-11-24" in check.reason
