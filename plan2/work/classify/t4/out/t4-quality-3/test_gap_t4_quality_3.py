"""Gaps of `parts_sum_to_total` that the mutation run found: which failure it names when there are
several, and a (total) row that has no parts."""

from dataclasses import replace

import pytest

from analyst_iv_diagnose.quality import run_checks
from analyst_iv_diagnose.readers.breakdown import TOTAL, read_breakdown
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set
from tests.test_quality import named, rows, table
from tests.test_retention_pipeline import D25, cell, check_of, world

NO_ROW = "no row for 2026-11-25 D1 platform=iOS"
BREAKDOWN_OFF = "the parts of 2026-08-24 do not sum to the (total) row"


@pytest.mark.parametrize(
    ("given", "reason"),
    [
        pytest.param("retention-alone", NO_ROW, id="retention-alone"),
        pytest.param("adds-up", NO_ROW, id="with-a-breakdown-that-adds-up"),
        pytest.param("off", BREAKDOWN_OFF, id="a-breakdown-that-fails-too-is-said-first"),
    ],
)
def test_parts_sum_to_total_names_the_first_failure_and_the_breakdowns_before_the_retentions(
    given, reason
):
    """With one segment value, the pair of the current week fails for a row that the cohort of the
    25th lacks and the older pair for a sum: two failures, of which the first is said."""
    header, windows, retention = world("C")
    lone = replace(retention, cells=tuple(c for c in retention.cells if c.seg != "Android"))
    gone = cell(lone, D25, 1)
    two = replace(lone, cells=tuple(c for c in lone.cells if c is not gone))
    path = file_set("B")["breakdown"]
    whole = read_breakdown(read_table(path.name, path.read_bytes()), header)
    first_total = next(r for r in whole.rows if all(value == TOTAL for value in r.dims))
    off = replace(
        whole,
        rows=tuple(replace(r, value=r.value + 1) if r is first_total else r for r in whole.rows),
    )
    data = {"retention-alone": None, "adds-up": whole, "off": off}[given]

    check = check_of("parts_sum_to_total", header, windows, two, data)

    assert (check.state, check.reason) == ("failed", reason)


def test_a_total_row_with_no_parts_does_not_sum():
    """A period that holds only its (total) row, of 1, has parts that add to 0."""
    header, windows, _ = world()
    text = rows("2026-11-23,iOS,1", "2026-11-23,(total),1", "2026-11-24,(total),1")

    check = named(run_checks(header, windows, table(text, header)))["parts_sum_to_total"]

    assert (check.state, check.reason) == (
        "failed",
        "the parts of 2026-11-24 do not sum to the (total) row",
    )
