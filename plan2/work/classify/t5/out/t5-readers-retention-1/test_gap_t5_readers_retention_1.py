"""Gap test for readers/retention.py: a blank `retained` is compared with no cohort size."""

from analyst_iv_diagnose.errors import InputError
from tests.test_retention_reader import HEAD, read


def test_a_blank_retained_of_a_cohort_of_no_installs_is_a_missing_cell_not_a_refusal():
    """A blank has no count to exceed the size, so a size of 0 refuses only a count above it."""
    try:
        cells = read(HEAD + "2026-11-23,2026-11-23,7,day,0,,all\n").cells
        refused = None
    except InputError as error:
        cells, refused = (), str(error)
    assert refused is None
    assert [(c.age, c.cohort_size, c.retained) for c in cells] == [(7, 0, None)]
