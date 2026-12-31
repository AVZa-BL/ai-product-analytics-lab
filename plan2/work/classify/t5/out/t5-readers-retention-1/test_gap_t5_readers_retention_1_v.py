"""Gap test for readers/retention.py: a blank `retained` is compared with no cohort size.

Lean form of the first agent's test, for the same mutant (the default of `counts.get("retained")`
raised from 0 to 1). In the repository it belongs as one more `pytest.param` of
test_holes_and_duplicates_are_kept_for_the_checks_and_never_refused in
tests/test_retention_reader.py (`HEAD + "2026-11-23,2026-11-23,7,day,0,,all\\n"`, kept
`[(7, "all", 0, None)]`, id "a-blank-retained-of-a-cohort-of-no-installs").
"""

from tests.test_retention_reader import HEAD, read


def test_a_blank_retained_of_a_cohort_of_no_installs_is_a_missing_cell_not_a_refusal():
    cells = read(HEAD + "2026-11-23,2026-11-23,7,day,0,,all\n").cells
    assert [(c.age, c.cohort_size, c.retained) for c in cells] == [(7, 0, None)]
