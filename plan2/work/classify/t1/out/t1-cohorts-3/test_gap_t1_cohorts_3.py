"""Gap test for `_View.first_absent`: both windows of the pair are read, not only the current."""

from analyst_iv_diagnose.cohorts import retention_cells
from tests.test_cohorts import case_header, case_table, windows_of, without


def test_a_row_the_base_window_lacks_fails_the_sum_and_is_named():
    """A segment row absent from a due cohort of the base week fails the sum as one of the current week does."""
    header = case_header()
    table = case_table("B", without("2026-11-18", "Android"))  # 11-18 is in the base week
    cells = [c for c in retention_cells(table, header, windows_of(header)) if c.seg != "all"]
    assert [c.segment_sum for c in cells] == [False, False]
    assert {c.absent_row for c in cells} == {"2026-11-18 D1 platform=Android"}
