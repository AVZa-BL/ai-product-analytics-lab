"""The retention table reader: what a row becomes, what it refuses and what it keeps as data.

The case's two retention tables (84 rows over two weeks of install days, 126 rows over six weeks)
are the fixtures of the reading. Every refusal is a small table written here, so that each
expected message is typed by hand, apart from the code.
"""

import functools
from collections import Counter
from datetime import date

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import Header, read_header
from analyst_iv_diagnose.readers.retention import Cell, RetentionTable, read_retention
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

NAME = "retention.csv"
HEAD = "cohort_start,cohort_end,age,age_unit,cohort_size,retained,platform\n"
DAY = "2026-11-23,2026-11-23,1,day,100,40,all\n"
BAD_DATE = "is not an ISO date (2026-11-23)"
NOT_WHOLE = "is not a whole number"
NO_TOTAL = (
    "{}: column {} is not one of the fixed columns and holds `all` in no row; remove it if it is a"
    " percent, a rate or a note, and write `all` in the total rows if it is a segment"
)


@functools.cache
def header() -> Header:
    path = file_set("B")["header"]
    read = read_header(path.read_text(), source=path.name, flags={}).header
    assert read is not None
    return read


def read(text: str) -> RetentionTable:
    return read_retention(read_table(NAME, text.encode()), header())


def refusal(text: str) -> InputError:
    with pytest.raises(InputError) as caught:
        read(text)
    return caught.value


@pytest.mark.parametrize(
    ("role_set", "per_age", "per_row_kind", "blanks", "first"),
    [
        pytest.param("B", {1: 42, 7: 42}, 28, 18, (date(2026, 11, 16), 584, 253), id="two-weeks"),
        pytest.param("C", {1: 126}, 42, 0, (date(2026, 10, 19), 537, 214), id="six-weeks"),
    ],
)
def test_the_case_tables_are_read_row_for_row(role_set, per_age, per_row_kind, blanks, first):
    path = file_set(role_set)["retention"]
    table = read_retention(read_table(path.name, path.read_bytes()), header())
    assert table.segment_columns == ("platform",)
    assert table.cohort_grain == "day"
    assert dict(Counter(cell.age for cell in table.cells)) == per_age
    assert dict(Counter((cell.dim, cell.seg) for cell in table.cells)) == {
        (None, "all"): per_row_kind,
        ("platform", "iOS"): per_row_kind,
        ("platform", "Android"): per_row_kind,
    }
    # A blank `retained` is None, never 0: the 18 are the age-7 cells of the six latest cohorts.
    blank = [cell for cell in table.cells if cell.retained is None]
    assert len(blank) == blanks
    assert all(cell.age == 7 and cell.cohort_start >= date(2026, 11, 24) for cell in blank)
    day, size, retained = first
    assert table.cells[0] == Cell(
        cohort_start=day,
        cohort_end=day,
        age=1,
        age_unit="day",
        cohort_size=size,
        retained=retained,
        dim="platform",
        seg="iOS",
        line=2,
    )
    assert (table.cells[2].dim, table.cells[2].seg, table.cells[2].line) == (None, "all", 4)


def test_columns_come_in_any_order_and_a_row_splits_by_one_dimension():
    table = read(
        "platform,retained,age,country,age_unit,cohort_size,cohort_end,cohort_start\n"
        "all,40,1,all,day,100,2026-11-23,2026-11-23\n"
        "iOS,25,1,all,day,60,2026-11-23,2026-11-23\n"
        "all,15,1,US,day,30,2026-11-23,2026-11-23\n"
    )
    assert table.segment_columns == ("platform", "country")
    assert [(c.dim, c.seg, c.cohort_size, c.retained, c.line) for c in table.cells] == [
        (None, "all", 100, 40, 2),
        ("platform", "iOS", 60, 25, 3),
        ("country", "US", 30, 15, 4),
    ]


def test_a_table_of_seven_day_cohorts_is_a_week_grain_and_may_have_no_segment_column():
    table = read(
        "cohort_start,cohort_end,age,age_unit,cohort_size,retained\n"
        "2026-11-16,2026-11-22,1,week,500,200\n"
    )
    assert table.cohort_grain == "week"
    assert table.segment_columns == ()
    first = table.cells[0]
    assert (first.age_unit, first.dim, first.seg) == ("week", None, "all")


@pytest.mark.parametrize(
    ("text", "message"),
    [
        pytest.param(
            "cohort_start,cohort_end,age,age_unit,cohort_size,d1_rate,platform\n"
            "2026-11-23,2026-11-23,1,day,100,40.0,all\n",
            f"{NAME}: has no column named retained",
            id="a-percent-export-with-sizes-has-no-retained-count",
        ),
        pytest.param(
            "cohort_start,cohort_end,age,age_unit,d1_rate,platform\n"
            "2026-11-23,2026-11-23,1,day,40.0,all\n",
            f"{NAME}: has no column named cohort_size",
            id="a-percent-only-export-names-the-first-missing-column",
        ),
        pytest.param(
            HEAD.rstrip() + ",country\n2026-11-23,2026-11-23,1,day,100,40,iOS,US\n",
            f"{NAME}: row 2 has two or more segment columns that are not all (platform, country);"
            " a row splits by one dimension at a time",
            id="a-row-split-by-two-dimensions",
        ),
        pytest.param(
            HEAD.rstrip()
            + ",retention_pct\n"
            + "".join(
                f"2026-11-23,2026-11-23,1,day,100,40,{'iOS' if n % 2 else 'all'},{n}.5\n"
                for n in range(61)
            ),
            NO_TOTAL.format(NAME, "retention_pct"),
            id="a-percent-column-on-every-row-is-no-segment-however-many-values",
        ),
        pytest.param(
            HEAD
            + "2026-11-23,2026-11-23,1,day,100,40,All\n"
            + "2026-11-23,2026-11-23,1,day,60,25,iOS\n",
            NO_TOTAL.format(NAME, "platform"),
            id="total-rows-written-All-and-not-all",
        ),
        pytest.param(
            HEAD + "23/11/2026,2026-11-23,1,day,100,40,all\n",
            f"{NAME}: row 2, column cohort_start: 23/11/2026 {BAD_DATE}",
            id="a-cohort_start-that-is-not-iso",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-22,1,day,100,40,all\n",
            f"{NAME}: row 2, column cohort_end: 2026-11-22 ends before it starts",
            id="a-cohort-that-ends-before-it-starts",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-25,1,day,100,40,all\n",
            f"{NAME}: row 2, column cohort_end: 2026-11-25 is a cohort of 3 days;"
            " a cohort is one install day or a 7-day window",
            id="a-cohort-of-three-days",
        ),
        pytest.param(
            HEAD + DAY + "2026-11-23,2026-11-29,1,week,100,40,all\n",
            f"{NAME}: row 3, column cohort_end: 2026-11-29 is a 7-day cohort but the first cohort"
            " is a day cohort; one cohort grain only",
            id="a-seven-day-cohort-among-day-cohorts",
        ),
        pytest.param(
            HEAD + "2026-11-16,2026-11-22,1,week,100,40,all\n" + DAY,
            f"{NAME}: row 3, column cohort_end: 2026-11-23 is a day cohort but the first cohort"
            " is a 7-day cohort; one cohort grain only",
            id="a-day-cohort-among-seven-day-cohorts",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-23,1.5,day,100,40,all\n",
            f"{NAME}: row 2, column age: 1.5 {NOT_WHOLE}",
            id="an-age-with-a-decimal",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-23,1,month,100,40,all\n",
            f"{NAME}: row 2, column age_unit: month is not day or week",
            id="an-age_unit-that-is-not-day-or-week",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-23,1,day,1234567890123456,0,all\n",
            f"{NAME}: row 2, column cohort_size: 1234567890123456 {NOT_WHOLE}",
            id="a-count-of-sixteen-digits",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-23,1,day,,40,all\n",
            f"{NAME}: row 2, column cohort_size: (empty) {NOT_WHOLE}",
            id="a-blank-cohort_size",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-23,1,day,100,40%,all\n",
            f"{NAME}: row 2, column retained: 40% {NOT_WHOLE}",
            id="a-percent-in-retained",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-23,1,day,100,-4,all\n",
            f"{NAME}: row 2, column retained: -4 {NOT_WHOLE}",
            id="a-negative-retained",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-23,1,day,100,101,all\n",
            f"{NAME}: row 2, column retained: 101 is more than its cohort_size (100)",
            id="retained-above-its-cohort_size",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-23,1,day,100,100,all\n"
            "2026-11-23,2026-11-23,1.5,day,x,40,all\n",
            f"{NAME}: 2 cell(s) cannot be read; first: {NAME}: row 3, column age: 1.5 {NOT_WHOLE}",
            id="two-cells-of-one-row-are-two",
        ),
    ],
)
def test_what_a_retention_export_cannot_say_is_refused_with_the_phrase_that_names_it(text, message):
    assert str(refusal(text)) == message


def spread(*counts: int) -> str:
    """A table of the total row and, for each segment column c0, c1, ..., that many values."""
    fixed = "2026-11-23,2026-11-23,1,day,100,40"
    rows = [f"{fixed},{','.join(['all'] * len(counts))}"]
    for column, count in enumerate(counts):
        for value in range(count):
            named = ["all"] * len(counts)
            named[column] = f"v{value}"
            rows.append(f"{fixed},{','.join(named)}")
    head = "cohort_start,cohort_end,age,age_unit,cohort_size,retained"
    head += "".join(f",c{column}" for column in range(len(counts)))
    return "\n".join([head, *rows]) + "\n"


@pytest.mark.parametrize(
    ("counts", "message"),
    [
        pytest.param((60,), None, id="sixty-values-in-a-column-are-read"),
        pytest.param((30, 30), None, id="sixty-values-in-two-columns-are-read"),
        pytest.param(
            (61,),
            f"{NAME}: its segment columns hold 61 distinct values (the most in c0: 61); the limit"
            " is 60 in all; group the small ones into one value of their column, so that its rows"
            " still add to the all row",
            id="sixty-one-values-in-a-column",
        ),
        pytest.param(
            (2, 59),
            f"{NAME}: its segment columns hold 61 distinct values (the most in c1: 59); the limit"
            " is 60 in all; group the small ones into one value of their column, so that its rows"
            " still add to the all row",
            id="sixty-one-values-in-two-columns",
        ),
    ],
)
def test_a_table_of_very_many_segment_values_is_refused_naming_the_column_and_the_limit(
    counts, message
):
    text = spread(*counts)

    if message is None:
        assert len(read(text).segment_columns) == len(counts)
    else:
        assert str(refusal(text)) == message


@pytest.mark.parametrize(
    ("text", "kept"),
    [
        pytest.param(
            HEAD + "2026-11-23,2026-11-23,7,day,100,,all\n",
            [(7, "all", 100, None)],
            id="a-blank-retained-is-a-missing-cell-not-zero",
        ),
        pytest.param(
            HEAD + DAY + "2026-11-23,2026-11-23,1,day,100,41,all\n",
            [(1, "all", 100, 40), (1, "all", 100, 41)],
            id="a-duplicate-row-is-kept-twice",
        ),
        pytest.param(
            HEAD + DAY + "2026-11-23,2026-11-23,7,day,103,20,all\n",
            [(1, "all", 100, 40), (7, "all", 103, 20)],
            id="a-cohort-size-that-changes-between-ages",
        ),
        pytest.param(
            HEAD + "2026-11-23,2026-11-23,30,day,100,10,all\n",
            [(30, "all", 100, 10)],
            id="an-age-the-header-does-not-declare",
        ),
    ],
)
def test_holes_and_duplicates_are_kept_for_the_checks_and_never_refused(text, kept):
    cells = read(text).cells
    assert [(c.age, c.seg, c.cohort_size, c.retained) for c in cells] == kept
