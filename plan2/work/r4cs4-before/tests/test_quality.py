"""The data checks: what the four live ones say, what the three constant ones say, and the one
table that decides what a failed check withholds.

The case's own files are the fixture of the first run; the holes of the hole fixtures are cut from
its breakdown, and the small tables that follow are written here, with every expected sentence typed
by hand, apart from the code.
"""

from dataclasses import replace
from datetime import date

import pytest

from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.periods import DateRange, Windows, build_windows
from analyst_iv_diagnose.quality import (
    CHECK_NAMES,
    SHORT_NAMES,
    WITHHOLDS,
    Withhold,
    run_checks,
    window_shape_questions,
)
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

EVERY_FAMILY = (
    "movement",
    "split",
    "funnel",
    "range",
    "relation",
    "candidates",
    "installs",
    "retention",
    "contrast",
)
PARTIAL_FAMILY = (*EVERY_FAMILY, "lifecycle")  # what a failed partial window withholds
THE_TABLES = "the tables"
A_TOTAL_ROW = "a (total) row in the breakdown"
A_DATA_THROUGH = "data_through in the header"
NO_DATA_THROUGH = (
    "data_through is not given: date arithmetic alone cannot show that the last day is complete"
)


@pytest.fixture(scope="module")
def header():
    path = file_set("A")["header"]
    return read_header(path.read_text(), source=path.name, flags={}).header


@pytest.fixture(scope="module")
def windows(header):
    return build_windows(header.current, header.base, header.basis)


@pytest.fixture(scope="module")
def case_lines():
    return file_set("A")["breakdown"].read_text().splitlines()


@pytest.fixture(scope="module")
def case_table(header, case_lines):
    return table("\n".join(case_lines) + "\n", header)


def table(text, header):
    return read_breakdown(read_table("breakdown.csv", text.encode()), header)


def named(checks):
    return {check.name: check for check in checks}


def consequence(state, needs, action, families=EVERY_FAMILY):
    """What a check holds beside its words: the families a failure withholds, the action it
    allows, and the input that would make it checkable (none once it has passed)."""
    return {
        "passed": ((), None, ""),
        "not_checkable": ((), None, needs),
        "failed": (families, action, needs),
    }[state]


CASE_CHECKS = [
    ("window_shape", "passed", "", ""),
    (
        "partial_window",
        "not_checkable",
        NO_DATA_THROUGH,
        A_DATA_THROUGH,
    ),
    ("rows_complete", "passed", "", ""),
    ("parts_sum_to_total", "passed", "", ""),
    (
        "late_arriving_data",
        "not_checkable",
        "no input of version 1 carries ingestion times",
        "ingestion times or an earlier export",
    ),
    (
        "definition_or_tracking_change",
        "not_checkable",
        "no change log was given",
        "a definition_change or tracking_change row in the change log",
    ),
    (
        "players_tie_out",
        "not_checkable",
        "no players file was given",
        "a players file and a matching breakdown",
    ),
]


def test_the_case_gives_three_passed_four_not_checkable_and_none_failed(
    header, windows, case_table
):
    checks = run_checks(header, windows, case_table)

    assert tuple(name for name, *_ in CASE_CHECKS) == CHECK_NAMES
    assert [(c.name, c.state, c.reason, c.needs) for c in checks] == CASE_CHECKS
    assert all(c.withholds == () and c.action is None for c in checks)


# Per check: its short name, then what its failure withholds (the windows, the families) and the
# action it allows. The table is typed again here, by hand, not read from the code.
TABLE = [
    ("window_shape", "window shape", "none", (), None),
    ("partial_window", "partial window", "W1", PARTIAL_FAMILY, "rerun_when_complete"),
    ("rows_complete", "missing or duplicate rows", "every", EVERY_FAMILY, "fix_tracking"),
    ("parts_sum_to_total", "parts sum to total", "every", EVERY_FAMILY, "fix_tracking"),
    ("late_arriving_data", "late-arriving data", "none", (), "provide_data"),
    ("definition_or_tracking_change", "definition or tracking change", "none", (), "fix_tracking"),
    ("players_tie_out", "players tie-out", "every", ("lifecycle",), "fix_tracking"),
]


@pytest.mark.parametrize(
    ("name", "short", "scope", "families", "action"), TABLE, ids=[row[0] for row in TABLE]
)
def test_one_row_of_the_names_and_the_withholds_table(name, short, scope, families, action):
    assert SHORT_NAMES[name] == short
    assert WITHHOLDS[name] == Withhold(windows=scope, families=families, action=action)


def without(*prefixes):
    return lambda lines: [line for line in lines if not line.startswith(prefixes)]


def repeated(prefix):
    def edit(lines):
        out = []
        for line in lines:
            out += [line, line] if line.startswith(prefix) else [line]
        return out

    return edit


# Each edit cuts one hole in the case's breakdown. The 25th of November is the 94th day, so its
# first row is row 467 of the sheet (five rows a day, the header is row 1) and a copy is row 468.
HOLES = [
    pytest.param(
        without("2026-10-10,"),
        {
            "rows_complete": "no rows for 2026-10-10,"
            " between the first period 2026-08-24 and the last 2026-11-29"
        },
        id="a-missing-period",
    ),
    pytest.param(
        repeated("2026-11-25,iOS,US,"),
        {
            "rows_complete": "2026-11-25 platform=iOS;country=US is repeated at row 468"
            " (first at row 467)",
            "parts_sum_to_total": "the parts of 2026-11-25 do not sum to the (total) row",
        },
        id="a-repeated-row",
    ),
    pytest.param(
        without("2026-11-20,Android,ROW,"),
        {
            "rows_complete": "2026-11-20 has no row for platform=Android;country=ROW",
            "parts_sum_to_total": "the parts of 2026-11-20 do not sum to the (total) row",
        },
        id="an-absent-cell",
    ),
    pytest.param(
        without("2026-10-12,(total),(total),"),
        {"rows_complete": "2026-10-12 has no row for (total)"},
        id="an-absent-total-row",
    ),
]


@pytest.mark.parametrize(("edit", "failed"), HOLES)
def test_a_hole_in_the_table_fails_its_check_and_withholds_every_family(
    header, windows, case_lines, edit, failed
):
    checks = named(run_checks(header, windows, table("\n".join(edit(case_lines)) + "\n", header)))

    assert {name: c.reason for name, c in checks.items() if c.state == "failed"} == failed
    needs = {"rows_complete": THE_TABLES, "parts_sum_to_total": A_TOTAL_ROW}
    for name in failed:
        got = (checks[name].withholds, checks[name].action, checks[name].needs)
        assert got == consequence("failed", needs[name], "fix_tracking")


def between(first, last):
    """The rows of the case's breakdown whose period lies in [first, last] (ISO dates sort)."""
    return lambda lines: [lines[0], *(line for line in lines[1:] if first <= line[:10] <= last)]


# A table that does not reach a window is cut from the case's: the days that it lacks are named,
# not read as nobody. The first day is the earliest day of either window that has no row.
REACH = [
    pytest.param(
        between("0", "2026-11-27"),
        "2 missing or duplicate rows; first: no rows for 2026-11-28, which the current window"
        " 2026-11-23..2026-11-29 holds, after the last period 2026-11-27",
        id="ends-inside-the-current-window",
    ),
    pytest.param(
        between("2026-11-19", "9"),
        "3 missing or duplicate rows; first: no rows for 2026-11-16, which the base window"
        " 2026-11-16..2026-11-22 holds, before the first period 2026-11-19",
        id="starts-inside-the-base-window",
    ),
    pytest.param(
        between("2026-11-16", "2026-11-28"),
        "no rows for 2026-11-29, which the current window 2026-11-23..2026-11-29 holds,"
        " after the last period 2026-11-28",
        id="one-day-short",
    ),
    pytest.param(between("2026-11-16", "9"), None, id="exactly-the-two-windows"),
    pytest.param(between("2026-11-09", "9"), None, id="with-the-window-before-too"),
]


@pytest.mark.parametrize(("edit", "reason"), REACH)
@pytest.mark.parametrize("through", [None, "2026-12-01 06:00"], ids=["no-data-through", "honest"])
def test_a_table_that_stops_short_of_a_window_fails_whatever_data_through_says(
    header, windows, case_lines, edit, reason, through
):
    edited = table("\n".join(edit(case_lines)) + "\n", header)

    checks = named(run_checks(replace(header, data_through=through), windows, edited))

    check = checks["rows_complete"]
    assert (check.state, check.reason) == (("failed", reason) if reason else ("passed", ""))
    assert (check.withholds, check.action, check.needs) == consequence(
        check.state, THE_TABLES, "fix_tracking"
    )


def rows(*lines):
    return "period,platform,value\n" + "".join(f"{line}\n" for line in lines)


@pytest.fixture(scope="module")
def two_days():
    """Two windows of one day each, the 23rd and the 24th of November, which the small tables
    below reach: what they lack is then their own, not the case's windows'."""

    def day(number):
        return DateRange(first=date(2026, 11, number), last=date(2026, 11, number))

    return Windows(current=day(24), base=day(23), before=day(22), basis="day_vs_week_earlier")


@pytest.mark.parametrize(
    ("text", "state", "reason"),
    [
        pytest.param(
            rows(
                "2026-11-24,Android,1",
                "2026-11-24,iOS,2",
                "2026-11-24,(total),3",
                "2026-11-23,Android,4",
                "2026-11-23,iOS,5",
                "2026-11-23,(total),9",
            ),
            "passed",
            "",
            id="complete-in-any-order",
        ),
        pytest.param(
            rows("2024-W52,iOS,1", "2025-W02,iOS,2"),
            "failed",
            "no rows for 2025-W01, between the first period 2024-W52 and the last 2025-W02",
            id="a-week-between-two-years",
        ),
        pytest.param(
            rows(
                "2026-11-23,iOS,1",
                "2026-11-24,iOS,2",
                "2026-11-24,Android,3",
                "2026-11-25,Android,4",
            ),
            "failed",
            "2 missing or duplicate rows; first: 2026-11-23 has no row for platform=Android",
            id="a-cell-that-starts-late-and-one-that-stops-early",
        ),
        pytest.param(
            rows(
                "2026-11-23,iOS,1",
                "2026-11-23,Android,2",
                "2026-11-24,iOS,3",
                "2026-11-24,iOS,3",
                "2026-11-24,iOS,3",
            ),
            "failed",
            "3 missing or duplicate rows; first: 2026-11-24 platform=iOS is repeated at row 5"
            " (first at row 4)",
            id="a-row-three-times-before-an-absent-cell",
        ),
        pytest.param(
            rows(
                "2026-11-23,iOS,1",
                "2026-11-23,Android,2",
                "2026-11-26,iOS,3",
                "2026-11-26,iOS,3",
                "2026-11-28,iOS,4",
            ),
            "failed",
            "6 missing or duplicate rows; first: no rows for 2026-11-24,"
            " between the first period 2026-11-23 and the last 2026-11-28",
            id="three-gaps-a-repeat-and-a-cell-absent-twice",
        ),
    ],
)
def test_rows_complete_judges_periods_repeats_and_cells(header, two_days, text, state, reason):
    check = named(run_checks(header, two_days, table(text, header)))["rows_complete"]

    assert (check.state, check.reason) == (state, reason)
    assert (check.withholds, check.action, check.needs) == consequence(
        state, THE_TABLES, "fix_tracking"
    )


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        pytest.param(rows("2026-W47,iOS,2", "2026-W48,iOS,3"), None, id="both-weeks"),
        pytest.param(
            rows("2026-W47,iOS,2"),
            "no rows for 2026-W48, which the current window 2026-11-23..2026-11-29 holds,"
            " after the last period 2026-W47",
            id="the-current-week-is-not-there",
        ),
        pytest.param(
            rows("2026-W48,iOS,3"),
            "no rows for 2026-W47, which the base window 2026-11-16..2026-11-22 holds,"
            " before the first period 2026-W48",
            id="the-base-week-is-not-there",
        ),
    ],
)
def test_a_table_of_weeks_must_hold_the_week_of_each_window(header, windows, text, reason):
    check = named(run_checks(header, windows, table(text, header)))["rows_complete"]

    assert (check.state, check.reason) == (("failed", reason) if reason else ("passed", ""))


@pytest.mark.parametrize(
    ("text", "state", "reason"),
    [
        pytest.param(
            rows("2026-11-23,iOS,0.1", "2026-11-23,Android,0.2", "2026-11-23,(total),0.3"),
            "passed",
            "",
            id="exact-decimals",
        ),
        pytest.param(
            rows("2026-11-23,iOS,0.1", "2026-11-23,Android,0.2", "2026-11-23,(total),0.301"),
            "failed",
            "the parts of 2026-11-23 do not sum to the (total) row",
            id="a-thousandth-apart",
        ),
        pytest.param(
            rows(
                "2026-11-23,iOS,1",
                "2026-11-23,(total),2",
                "2026-11-24,iOS,1",
                "2026-11-24,(total),1",
                "2026-11-25,iOS,1",
                "2026-11-25,(total),3",
                "2026-11-26,iOS,5",
                "2026-11-26,(total),6",
            ),
            "failed",
            "the parts of 3 periods do not sum to the (total) row; first: 2026-11-23",
            id="three-periods",
        ),
        pytest.param(
            rows("2026-11-23,iOS,1", "2026-11-23,Android,2"),
            "not_checkable",
            "the breakdown has no (total) row",
            id="no-total-row",
        ),
    ],
)
def test_parts_sum_to_total_compares_each_period_exactly(header, windows, text, state, reason):
    check = named(run_checks(header, windows, table(text, header)))["parts_sum_to_total"]

    assert (check.state, check.reason) == (state, reason)
    assert (check.withholds, check.action, check.needs) == consequence(
        state, A_TOTAL_ROW, "fix_tracking"
    )


THE_LAST_DAY = "2026-11-29"


@pytest.mark.parametrize(
    ("as_of", "data_through", "state", "reason"),
    [
        pytest.param(
            "2026-11-28",
            None,
            "failed",
            "as_of 2026-11-28 is not after the last day 2026-11-29",
            id="exported-before-the-last-day",
        ),
        pytest.param(
            THE_LAST_DAY,
            None,
            "failed",
            "as_of 2026-11-29 is not after the last day 2026-11-29",
            id="exported-on-the-last-day",
        ),
        pytest.param(
            THE_LAST_DAY,
            "2026-11-30 00:00",
            "failed",
            "as_of 2026-11-29 is not after the last day 2026-11-29",
            id="as-of-fails-whatever-data-through-says",
        ),
        pytest.param("2026-11-30", None, "not_checkable", NO_DATA_THROUGH, id="no-data-through"),
        pytest.param(
            "2026-11-30",
            "2026-11-29 23:59",
            "failed",
            "data_through 2026-11-29 23:59 is before the end of the last day 2026-11-29",
            id="a-minute-short-of-midnight",
        ),
        pytest.param("2026-11-30", "2026-11-30 00:00", "passed", "", id="exactly-midnight"),
        pytest.param("2026-12-01", "2026-12-01 09:30", "passed", "", id="well-after-midnight"),
    ],
)
def test_partial_window_needs_the_day_after_the_last_day(
    header, windows, case_table, as_of, data_through, state, reason
):
    changed = replace(header, as_of=date.fromisoformat(as_of), data_through=data_through)
    check = named(run_checks(changed, windows, case_table))["partial_window"]

    assert (check.state, check.reason) == (state, reason)
    assert (check.withholds, check.action, check.needs) == consequence(
        state, A_DATA_THROUGH, "rerun_when_complete", PARTIAL_FAMILY
    )


def span(first, last=None):
    return DateRange(first=date.fromisoformat(first), last=date.fromisoformat(last or first))


WEEK, WEEK_BEFORE = span("2026-11-23", "2026-11-29"), span("2026-11-16", "2026-11-22")
DAY, DAY_BEFORE = span("2026-11-29"), span("2026-11-22")
WEEKLY, DAILY = "week_over_week", "day_vs_week_earlier"


def too_long(key, window, days):
    return (
        f"header.{key}",
        f"{key} {window} is a {days}-day window; a window is 7 days or 1 day",
    )


def not_a_week_before(base, current):
    return ("header.base", f"base {base} is not the current window {current} shifted back 7 days")


@pytest.mark.parametrize(
    ("current", "base", "basis", "questions"),
    [
        pytest.param(WEEK, WEEK_BEFORE, WEEKLY, [], id="a-week"),
        pytest.param(DAY, DAY_BEFORE, DAILY, [], id="a-day"),
        pytest.param(
            span("2026-11-23", "2026-11-27"),
            span("2026-11-16", "2026-11-20"),
            WEEKLY,
            [
                too_long("current", "2026-11-23..2026-11-27", 5),
                too_long("base", "2026-11-16..2026-11-20", 5),
            ],
            id="windows-of-five-days",
        ),
        pytest.param(
            WEEK,
            span("2026-11-17", "2026-11-22"),
            WEEKLY,
            [too_long("base", "2026-11-17..2026-11-22", 6)],
            id="a-base-of-six-days",
        ),
        pytest.param(
            WEEK,
            span("2026-11-17", "2026-11-23"),
            WEEKLY,
            [not_a_week_before("2026-11-17..2026-11-23", "2026-11-23..2026-11-29")],
            id="a-base-a-day-late",
        ),
        pytest.param(
            WEEK,
            DAY_BEFORE,
            WEEKLY,
            [not_a_week_before("2026-11-22", "2026-11-23..2026-11-29")],
            id="a-base-of-one-day-for-a-week",
        ),
        pytest.param(
            WEEK,
            WEEK_BEFORE,
            DAILY,
            [
                (
                    "header.basis",
                    "basis day_vs_week_earlier is for 1-day windows"
                    " but current is a 7-day window (2026-11-23..2026-11-29)",
                )
            ],
            id="a-week-against-a-day-basis",
        ),
        pytest.param(
            DAY,
            span("2026-11-21"),
            WEEKLY,
            [
                not_a_week_before("2026-11-21", "2026-11-29"),
                (
                    "header.basis",
                    "basis week_over_week is for 7-day windows"
                    " but current is a 1-day window (2026-11-29)",
                ),
            ],
            id="a-base-and-a-basis-that-are-wrong",
        ),
        pytest.param(
            span("0001-01-01", "0001-01-07"),
            span("0001-01-01", "0001-01-07"),
            WEEKLY,
            [not_a_week_before("0001-01-01..0001-01-07", "0001-01-01..0001-01-07")],
            id="a-week-before-the-calendar",
        ),
    ],
)
def test_window_shape_gives_a_question_for_each_mismatch(header, current, base, basis, questions):
    got = window_shape_questions(replace(header, current=current, base=base, basis=basis))

    assert [(q.kind, q.path, q.text) for q in got] == [
        ("data", *question) for question in questions
    ]
    # The pipeline builds the windows first: whenever that gives nothing, a question must say why.
    assert (build_windows(current, base, basis) is None) == bool(got)


@pytest.mark.parametrize(
    ("given", "name", "reason"),
    [
        pytest.param(
            {"breakdown": None},
            "rows_complete",
            "no breakdown was given",
            id="no-table-to-complete",
        ),
        pytest.param(
            {"breakdown": None},
            "parts_sum_to_total",
            "no breakdown was given",
            id="no-table-to-sum",
        ),
        pytest.param(
            {"changelog": ()},
            "definition_or_tracking_change",
            "the change log holds no such row that meets the windows; the log may be incomplete",
            id="a-log-with-no-such-row",
        ),
    ],
)
def test_a_check_whose_input_is_not_there_cannot_be_run(
    header, windows, case_table, given, name, reason
):
    check = named(run_checks(header, windows, **{"breakdown": case_table, **given}))[name]

    assert (check.state, check.reason) == ("not_checkable", reason)
    assert (check.withholds, check.action) == ((), None)
