"""`rows_complete` of a retention table that holds no `all` row: the missing total of every cohort
of both windows is counted, and its row is named `all`."""

from __future__ import annotations

from dataclasses import replace

from tests.test_retention_pipeline import checked, world


def test_a_retention_table_with_no_all_row_fails_rows_complete_for_both_windows():
    """The reader takes two segment columns that each hold `all` in some row but never in the same
    one: the total of each cohort is then read as a split by the second column, and no row is the
    total. Seven cohort days of each window lack it at the one declared age."""
    header, windows, table = world()
    cells = tuple(replace(c, dim="country", seg="US") if c.dim is None else c for c in table.cells)
    split = replace(table, segment_columns=("platform", "country"), cells=cells)

    assert checked("rows_complete", header, windows, split) == (
        "failed",
        "14 missing or duplicate rows; first: 2026-11-16 D1 all has no row",
    )
