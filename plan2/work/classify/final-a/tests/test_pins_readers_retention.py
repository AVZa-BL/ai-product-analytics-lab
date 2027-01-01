"""Pins what the rest of the suite left unpinned in the retention reader: a blank `retained` is a
missing cell, even in a cohort of no installs."""

from __future__ import annotations

from tests.test_retention_reader import HEAD, read


def test_a_blank_retained_of_a_cohort_of_no_installs_is_a_missing_cell_not_a_refusal() -> None:
    cells = read(HEAD + "2026-11-23,2026-11-23,7,day,0,,all\n").cells
    assert [(c.age, c.cohort_size, c.retained) for c in cells] == [(7, 0, None)]
