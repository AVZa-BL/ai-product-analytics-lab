"""Behaviour of `tables.py` that the rest of the suite left unpinned: the blank line between the
movement tables, the range of a retention age, the rows beyond the top of a split, a value that has
no base, a retention file that holds only declared ages, the installs of a rise, and a condition of
the gate that reads nothing.
"""

from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from analyst_iv_diagnose import tables
from analyst_iv_diagnose.computed_table import facts, number_fact, words_fact
from analyst_iv_diagnose.diagnose import prepare
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import make, stat_class
from analyst_iv_diagnose.periods import build_windows
from tests.case_data import edited, file_set
from tests.recipes import two_weeks
from tests.test_gate_states import numbered, row_run
from tests.test_retention_pipeline import (
    DEFINITION,
    RET,
    ask,
    case,
    headline_files,
    scratch,
    six_weeks,
)
from tests.test_tables import GAINS, TWELVE, computed_of, divider, failed, ledger_of, row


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
    base = dict.fromkeys(TWELVE, 100) | {"p01": 0, "p12": 0}  # first row of the top, last beyond it
    current = {seg: base[seg] + GAINS[seg] for seg in base} | {"p01": 50, "p12": 5}
    computed = computed_of(two_weeks("platform", base, current), case_header, case_windows, checks)

    cells = own_change(tables.split_tables(ledger_of(computed), computed))

    assert (cells["p01"], cells["p12"]) == (top, beyond)


def test_a_value_named_like_the_fold_is_still_printed_when_it_is_the_only_one_beyond_the_top(
    case_header, case_windows
):
    base = dict.fromkeys(TWELVE[:10], 100) | {"(other)": 100}
    current = {seg: 100 + GAINS[seg] for seg in TWELVE[:10]} | {"(other)": 105}
    computed = computed_of(two_weeks("platform", base, current), case_header, case_windows)

    lines = tables.split_tables(ledger_of(computed), computed)

    assert names(lines)[-1] == "(other)"


def test_the_retention_table_lists_no_age_when_the_file_holds_only_declared_ones():
    """The six-week file holds D1 alone, which the header declares: nothing follows the
    definition."""
    diagnosis = six_weeks()

    lines = tables.retention_tables(diagnosis.ledger, diagnosis.computed)

    assert lines[-1] == f"definition: {DEFINITION}"


def test_the_installs_of_a_rise_print_the_days_above_the_base_week_not_those_below_it():
    """The case with its installs read as a rise: the columns say `above` and carry its days."""
    computed = case().computed
    rose = replace(computed, installs=tuple(replace(i, rise=True) for i in computed.installs))

    lines = tables.installs_table(Ledger().extended(facts(rose)))

    assert lines[:5] == [
        "| segment | installs base | installs current | change % | first day above base"
        " | days above base | installs onset |",
        "| --- | --- | --- | --- | --- | --- | --- |",
        "| all | 6438 | 4411 | -31.48 | 2026-11-23 | 7 | n/a |",
        "| platform=Android | 2464 | 2400 | -2.60 | 2026-11-24 | 3 | n/a |",
        "| platform=iOS | 3974 | 2011 | -49.40 | 2026-11-23 | 7 | n/a |",
    ]


def test_a_condition_that_reads_nothing_prints_its_state_alone(tmp_path):
    """A tracking change has no prediction to fit but `none`, which is never read, so condition 6
    has no reading: the line holds its state and no `; ` after it."""
    gates = row_run(tmp_path, "2026-11-20,,tracking_change,all,,SDK rename: events renamed").gates

    lines = tables.gate_line(gates, "ev7", final=False)

    assert numbered(lines, 6) == "  6 pass"
