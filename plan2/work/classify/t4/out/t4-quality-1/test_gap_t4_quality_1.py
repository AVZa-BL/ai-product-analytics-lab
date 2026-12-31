"""The checks that read the retention table: what the mutation run of `quality.py` left unpinned.

A seven-day cohort is the window itself; the partial window of a retention headline reads the cells
of both windows, one per row of the file; a fault of the retention table fails `rows_complete` also
when a breakdown is read beside it, and the table's `all` row is no segment to spell in other
letters. The helpers are those of `tests/test_retention_pipeline.py`.
"""

from dataclasses import replace
from datetime import date

import pytest

from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.retention import read_retention
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set
from tests.test_retention_pipeline import RET, blank, cell, check_of, checked, world

WEEKS = (
    "cohort_start,cohort_end,age,age_unit,cohort_size,retained\n"
    "2026-11-16,2026-11-22,1,week,1000,300\n"
    "2026-11-23,2026-11-29,1,week,800,200\n"
)


@pytest.mark.parametrize(
    ("name", "state", "reason"),
    [
        pytest.param("rows_complete", "passed", "", id="a-row-for-each-window"),
        pytest.param(
            "partial_window",
            "failed",
            "the D1 cell of cohort 2026-11-23 is not yet observable",
            id="the-cell-of-the-current-week",
        ),
    ],
)
def test_a_table_of_seven_day_cohorts_holds_one_cohort_per_window_for_the_checks(
    name, state, reason
):
    header, windows, _ = world(as_of=date(2026, 12, 6))  # the week of the 23rd ends on the 6th
    header = replace(header, headline="retention", metric=RET)
    table = read_retention(read_table("retention.csv", WEEKS.encode()), header)

    assert checked(name, header, windows, table) == (state, reason)


@pytest.mark.parametrize(
    ("as_of", "lag", "twice", "state", "reason"),
    [
        pytest.param(
            date(2026, 12, 1), 8, None, "not_checkable",
            "8 cells; first: the D1 cell of cohort 2026-11-22 is provisional",
            id="the-base-window-is-read-as-the-current-one",
        ),
        pytest.param(
            date(2026, 11, 30), 0, date(2026, 11, 29), "failed",
            "2 cells; first: the D1 cell of cohort 2026-11-29 is not yet observable",
            id="a-row-given-twice-is-two-cells",
        ),
    ],
)  # fmt: skip
def test_the_partial_window_of_a_retention_headline_counts_the_cells_of_both_windows_by_row(
    as_of, lag, twice, state, reason
):
    header, windows, table = world(as_of=as_of)
    header = replace(
        header, headline="retention", metric=RET, retention=replace(header.retention, lag_days=lag)
    )
    if twice:
        table = replace(
            table, cells=(*table.cells, replace(cell(table, twice, 1, seg="all"), line=999))
        )

    assert checked("partial_window", header, windows, table) == (state, reason)


def breakdown_of(header, text=None):
    path = file_set("B")["breakdown"]
    return read_breakdown(
        read_table(path.name, path.read_bytes() if text is None else text.encode()), header
    )


def test_a_fault_of_the_retention_table_fails_rows_complete_with_a_breakdown_beside_it():
    header, windows, table = world()

    check = check_of("rows_complete", header, windows, blank(table), breakdown_of(header))

    assert (check.state, check.reason) == ("failed", "2026-11-25 D1 platform=iOS is blank")


def test_the_all_row_of_the_retention_table_is_no_segment_for_a_breakdown_value_in_capitals():
    header, windows, table = world()
    text = file_set("B")["breakdown"].read_text().replace("Android", "ALL")

    check = check_of("rows_complete", header, windows, table, breakdown_of(header, text))

    assert (check.state, check.reason) == ("passed", "")
