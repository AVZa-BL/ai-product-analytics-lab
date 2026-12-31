"""What `rows_complete` reads of a retention table that the other tests leave out: a cell of the
base window, and a table with no `all` row (the `all` row is then the one that is named)."""

from __future__ import annotations

from dataclasses import replace

import pytest

from tests.test_retention_pipeline import D16, cell, checked, world


def blank_in_the_base_week(table):
    return replace(table, cells=tuple(
        replace(c, retained=None) if c is cell(table, D16, 1) else c for c in table.cells
    ))  # fmt: skip


def with_no_all_row(table):
    """The reader takes two segment columns that each hold `all` in some row but never in the
    same one: here the total of every cohort is read as a split by a second column."""
    return replace(table, segment_columns=("platform", "country"), cells=tuple(
        replace(c, dim="country", seg="US") if c.dim is None else c for c in table.cells
    ))  # fmt: skip


@pytest.mark.parametrize(
    ("edit", "reason"),
    [
        pytest.param(
            blank_in_the_base_week,
            "2026-11-16 D1 platform=iOS is blank",
            id="a-blank-cell-of-the-base-week",
        ),
        pytest.param(
            with_no_all_row,
            "14 missing or duplicate rows; first: 2026-11-16 D1 all has no row",
            id="no-all-row-at-all",
        ),
    ],
)
def test_rows_complete_fails_for_a_base_week_cell_and_for_a_table_with_no_all_row(edit, reason):
    """Both windows are read, and the row of the totals is named `all` when none is there."""
    header, windows, table = world()

    assert checked("rows_complete", header, windows, edit(table)) == ("failed", reason)
