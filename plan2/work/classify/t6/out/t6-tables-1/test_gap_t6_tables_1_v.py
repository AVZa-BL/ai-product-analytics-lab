"""A crossed cell is named as written, also when the first dimension is itself called (crossed)."""
# ruff: noqa: F811

from analyst_iv_diagnose import tables
from tests.recipes import two_weeks
from tests.test_tables import computed_of, header, ledger_of, windows  # noqa: F401


def test_a_crossed_cell_is_named_as_written_when_the_first_dimension_is_called_crossed(
    header, windows
):
    base = {"ios,US": 100, "ios,EU": 100, "and,US": 100, "and,EU": 100}
    current = {"ios,US": 90, "ios,EU": 120, "and,US": 100, "and,EU": 105}
    computed = computed_of(two_weeks("(crossed),region", base, current), header, windows)

    lines = tables.split_tables(ledger_of(computed), computed)

    cells = (r.strip("| ").split(" | ")[0] for r in lines if r[:2] == "| ")
    assert sorted(cell for cell in cells if ";" in cell) == [
        "(crossed)=and;region=EU",
        "(crossed)=and;region=US",
        "(crossed)=ios;region=EU",
        "(crossed)=ios;region=US",
    ]
