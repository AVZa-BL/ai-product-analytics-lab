"""Behaviour of `computed_table.py` that the rest of the suite left unpinned: the segments of a
retention headline, the keys of a ratio split beside a retention table, what makes the counts of a
ratio table decimal, and a cell with no figure in a table whose entries a check withholds.
"""

from __future__ import annotations

import pytest

from analyst_iv_diagnose import tables
from analyst_iv_diagnose.computed_table import facts, segment_names
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from tests.case_data import file_set
from tests.test_ratio_pipeline import (
    D1,
    RATIO_HEADER,
    REACH,
    M,
    prepared,
    ratio_csv,
    row,
    split_entries,
)
from tests.test_retention_pipeline import RET, ask, headline_files


def test_a_retention_headline_names_the_segments_of_its_retention_splits():
    """With no breakdown, the segments the premise can name are those of the headline's age."""
    computed = prepare(ask(headline_files())).computed

    assert segment_names(computed) == ("platform=iOS", "platform=Android")


def test_a_ratio_headline_beside_a_retention_table_keeps_its_own_metric_and_no_age(tmp_path):
    """The ratio splits of the breakdown are keyed by the headline; the retention's carry an age."""
    case_header = file_set("B")["header"].read_text().splitlines()
    retention_keys = "".join(f"{line}\n" for line in case_header if line.startswith("retention."))
    (tmp_path / "header.md").write_text(RATIO_HEADER + retention_keys)
    (tmp_path / "breakdown.csv").write_text(D1)
    files = {
        "header": tmp_path / "header.md",
        "breakdown": tmp_path / "breakdown.csv",
        "retention": file_set("C")["retention"],
    }
    request = DiagnoseRequest(
        paths=files, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS
    )

    computed = prepare(request).computed

    wheres = {
        (keys["metric"], keys.get("age"))
        for fact in facts(computed)
        if family_of(fact.location) == "split"
        for keys in [parse(fact.location).keys]
    }
    assert wheres == {(M, None), (RET, "1")}


IOS_COUNTS = {
    "numerator_base": 1762,
    "denominator_base": 3974,
    "numerator_current": 922,
    "denominator_current": 2011,
}


# (the fraction in the numerator of the current window is pinned by test_ratio_pipeline.py)
@pytest.mark.parametrize(
    "fractional", ["numerator_base", "denominator_base", "denominator_current"]
)
def test_a_fraction_in_any_one_count_writes_every_count_of_the_table_to_one_decimal(
    tmp_path, fractional
):
    """The counts are whole numbers or one decimal for the whole table, whichever count decides."""
    counts = {**IOS_COUNTS, fractional: f"{IOS_COUNTS[fractional]}.5"}
    base = [("iOS", counts["numerator_base"], counts["denominator_base"]), ("Android", 652, 2464)]
    current = [
        ("iOS", counts["numerator_current"], counts["denominator_current"]),
        ("Android", 640, 2400),
    ]

    run = prepared(tmp_path, RATIO_HEADER, ratio_csv(("platform",), base, current))

    got = {
        stat: text
        for _, seg, stat, text, _ in split_entries(run.ledger)
        if seg == "platform=iOS" and stat in IOS_COUNTS
    }
    assert got == {
        stat: f"{n}.5" if stat == fractional else f"{n}.0" for stat, n in IOS_COUNTS.items()
    }


def test_a_failed_check_leaves_a_figure_that_has_no_entry_as_n_a_in_a_row_of_the_top(tmp_path):
    """A row of the top is printed from the ledger: no entry is `n/a`, and the others `withheld`."""
    # the export ends before the last day of the current window; Web has no installs in the base
    # window, so that its change in installs has no entry to withhold
    header = RATIO_HEADER + "data_through: 2026-11-28 12:00\n"

    run = prepared(tmp_path, header, REACH)

    withheld = "withheld (check failed: partial window)"
    web = row("Web", *[withheld] * 5, "n/a", *[withheld] * 7)
    assert web in tables.split_tables(run.ledger, run.computed)
