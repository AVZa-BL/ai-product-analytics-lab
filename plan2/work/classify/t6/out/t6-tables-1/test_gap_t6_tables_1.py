"""Tables that the other test files leave unpinned: the blank line between the movement tables of
a rate and of an additive headline, the range of a retention age, a retention split beyond its top
ten, the rows of an additive split that the ledger and `computed` each supply, and a value that is
named like the fold of the rows beyond the top."""

from fractions import Fraction

import pytest

from analyst_iv_diagnose import tables
from analyst_iv_diagnose.computed_table import number_fact, words_fact
from analyst_iv_diagnose.diagnose import prepare
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import make, stat_class
from analyst_iv_diagnose.periods import build_windows
from tests.case_data import edited, file_set
from tests.recipes import two_weeks
from tests.test_retention_pipeline import ask, headline_files, scratch
from tests.test_tables import computed_of, divider, failed, ledger_of, row

RET = "D1 retention of installs"


@pytest.fixture(scope="module")
def case_header():
    path = file_set("A")["header"]
    return read_header(path.read_text(), source=path.name, flags={}).header


@pytest.fixture(scope="module")
def case_windows(case_header):
    return build_windows(case_header.current, case_header.base, case_header.basis)


def movement(metric, *, rate, age=None):
    """The movement entries of one metric in the current window, a rate's or an additive one's."""
    stats = ("base", "current", "change_pp")
    if not rate:
        stats = ("base", "current", "change", "change_pct")
    where = {} if age is None else {"age": age}
    return [
        number_fact(
            make("movement", metric=metric, win="W1", seg="all", stat=stat, **where),
            stat_class("movement", stat, rate=rate),
            Fraction(1, 4),
        )
        for stat in stats
    ]


def test_a_rate_and_an_additive_headline_each_have_a_movement_table_with_a_blank_line_between():
    ledger = Ledger().extended([*movement("Revenue", rate=False), *movement(RET, rate=True)])

    assert tables.movement_table(ledger) == [
        row("metric", "window", "base", "current", "change", "change %"),
        divider(6),
        row("Revenue", "current against base", "0.3", "0.3", "0.3", "25.00"),
        "",
        row("metric", "window", "base %", "current %", "change (x100 = pp)"),
        divider(5),
        row(RET, "current against base", "25.00", "25.00", "0.250000"),
    ]


def test_the_range_of_a_retention_age_is_read_at_its_age():
    ledger = Ledger().extended(
        [
            *movement(RET, rate=True, age="1"),
            number_fact(
                make("range", metric=RET, win="W1", seg="all", age="1", stat="current"),
                stat_class("range", "current", rate=True),
                Fraction(-1, 20),
            ),
            words_fact(
                make("range", metric=RET, win="W1", seg="all", age="1", stat="position"),
                "below every earlier change",
            ),
        ]
    )

    assert tables.range_table(ledger)[2] == row(
        f"{RET}, D1", "all", "current against base", "-0.050000", *["n/a"] * 5,
        "below every earlier change",
    )  # fmt: skip


def twelve_platforms(text):
    """Retention at age 1 of 12 platforms over the 14 install days; each loses 1 to 12 points of the
    40 retained of 100 in the current window, p01 the most."""
    rows = ["cohort_start,cohort_end,age,age_unit,cohort_size,retained,platform"]
    for day in range(16, 30):
        date = f"2026-11-{day}"
        lost = 0 if day <= 22 else 1
        retained = [40 - lost * (13 - n) for n in range(1, 13)]
        rows += [f"{date},{date},1,day,100,{r},p{n:02d}" for n, r in enumerate(retained, 1)]
        rows.append(f"{date},{date},1,day,1200,{sum(retained)},all")
    return "\n".join(rows) + "\n"


def names(lines):
    """The first cell of each row of the first table."""
    return [cells[0] for cells in (r.strip("| ").split(" | ") for r in lines if r[:2] == "| ")][2:]


def test_a_retention_split_prints_the_rows_beyond_its_top_ten_or_the_ledger_fold_without_computed():
    files = edited(headline_files(), "retention", twelve_platforms, scratch())
    run = prepare(ask(files))

    assert names(tables.split_tables(run.ledger, run.computed)) == [
        f"p{n:02d}" for n in range(1, 13)
    ]
    assert names(tables.split_tables(run.ledger, None)) == [
        *(f"p{n:02d}" for n in range(1, 11)),
        "(other)",
    ]


TWELVE = {f"p{n:02d}": 100 for n in range(1, 13)}
GAINS = {f"p{n:02d}": 21 - n for n in range(1, 13)}  # p01 gains 20 and p12 gains 9


def own_change(lines):
    """The own change % cell of each segment row of the first table."""
    return {c[0]: c[4] for c in (r.strip("| ").split(" | ") for r in lines if r[:3] == "| p")}


@pytest.mark.parametrize(
    ("checks", "top", "beyond"),
    [
        pytest.param((), "n/a", "n/a", id="no-check-fails"),
        pytest.param(
            (failed("parts_sum_to_total"),),
            "n/a",
            "withheld (check failed: parts sum to total)",
            id="a-check-fails",
        ),
    ],
)
def test_a_value_with_no_base_has_no_own_change_in_the_top_and_beyond_it(
    case_header, case_windows, checks, top, beyond
):
    base = {**TWELVE, "p01": 0, "p12": 0}  # the first row of the top and the last beyond it
    current = {seg: base[seg] + GAINS[seg] for seg in base} | {"p01": 50, "p12": 5}
    computed = computed_of(two_weeks("platform", base, current), case_header, case_windows, checks)

    cells = own_change(tables.split_tables(ledger_of(computed), computed))

    assert (cells["p01"], cells["p12"]) == (top, beyond)


def test_a_value_named_like_the_fold_is_still_printed_when_it_is_the_only_one_beyond_the_top(
    case_header, case_windows
):
    base = {f"p{n:02d}": 100 for n in range(1, 11)} | {"(other)": 100}
    current = {f"p{n:02d}": 120 - n for n in range(1, 11)} | {"(other)": 105}
    computed = computed_of(two_weeks("platform", base, current), case_header, case_windows)

    lines = tables.split_tables(ledger_of(computed), computed)

    assert [c[0] for c in (r.strip("| ").split(" | ") for r in lines if r[:2] == "| ")][-1] == (
        "(other)"
    )
