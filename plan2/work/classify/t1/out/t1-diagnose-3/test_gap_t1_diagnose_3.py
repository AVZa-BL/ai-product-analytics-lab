"""The retention reads of `diagnose.py` that the pipeline tests leave open: 7-day cohorts, the
window named when an age is not reached, a cohort of no installs and the direction of the installs.

Each world is a small edit of the case's files (set B), as in `tests/test_retention_pipeline.py`.
"""

from __future__ import annotations

import csv
import io
from datetime import date, timedelta
from fractions import Fraction

import pytest

from analyst_iv_diagnose.diagnose import prepare
from analyst_iv_diagnose.locations import family_of, parse
from tests.case_data import edited, file_set
from tests.test_retention_pipeline import ask, headline_files, scratch

WEEK_HEAD = "cohort_start,cohort_end,age,age_unit,cohort_size,retained"
BASE_WEEK = "2026-11-16,2026-11-22,1,week,1000,300"
CURRENT_WEEK = "2026-11-23,2026-11-29,1,week,800,200"
STRAY_WEEK = "2026-11-18,2026-11-24,1,week,500,500"  # none of the windows, yet it starts in one


def as_of(day: str):
    return lambda text: text.replace("2026-12-01", day)


def written(*lines: str):
    return lambda _: "\n".join(lines) + "\n"


def test_a_seven_day_cohort_counts_only_when_it_is_one_of_the_windows():
    """A 7-day cohort that is none of the windows is not summed into the retention of a window."""
    files = edited(
        file_set("B"), "retention", written(WEEK_HEAD, BASE_WEEK, CURRENT_WEEK, STRAY_WEEK),
        scratch(),
    )  # fmt: skip
    files = edited(files, "header", as_of("2026-12-10"), scratch())

    moved = prepare(ask(files)).computed.movements

    assert {m.age: (m.base, m.current) for m in moved if m.age is not None} == {
        1: (Fraction(300, 1000), Fraction(200, 800))
    }


def total_rows_only(text: str) -> str:
    rows = [r for r in csv.DictReader(io.StringIO(text)) if r["platform"] == "all"]
    out = io.StringIO()
    writer = csv.DictWriter(
        out, fieldnames=[f for f in rows[0] if f != "platform"], lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows({k: v for k, v in r.items() if k != "platform"} for r in rows)
    return out.getvalue()


@pytest.mark.parametrize(
    ("edits", "day", "window"),
    [
        pytest.param(
            {"header": as_of("2026-11-17")}, "2026-11-17", "2026-11-16..2026-11-22",
            id="the-base-window-when-neither-has-reached-the-age",
        ),
        pytest.param(
            {"header": as_of("2026-11-24"), "retention": total_rows_only}, "2026-11-24",
            "2026-11-23..2026-11-29", id="a-table-of-total-rows-only",
        ),
        pytest.param(
            {"retention": written(
                WEEK_HEAD + ",platform", BASE_WEEK + ",all", BASE_WEEK + ",iOS",
                CURRENT_WEEK + ",all", CURRENT_WEEK + ",iOS",
            )}, "2026-12-01", "2026-11-23..2026-11-29", id="seven-day-cohorts",
        ),
    ],
)  # fmt: skip
def test_an_age_that_no_cohort_has_reached_names_the_first_window_with_none_of_its_cohorts(
    edits, day, window
):
    """The refusal names the first of base and current that holds no cohort of that age."""
    files = headline_files()
    for role, edit in edits.items():
        files = edited(files, role, edit, scratch())

    (question,) = prepare(ask(files)).questions

    assert (question.kind, question.path) == ("data", "retention")
    assert f"no cohort of {window} has reached D1 by as_of {day}" in question.text


def test_a_cohort_of_no_installs_counts_nothing_and_does_not_stop_the_run():
    """A cohort of 0 installs adds 0 to the split of its segment and is no division by 0."""

    def no_ios_installs_on_the_24th(text: str) -> str:
        rows = list(csv.DictReader(io.StringIO(text)))
        for row in rows:
            if row["cohort_start"] == "2026-11-24" and row["platform"] == "iOS":
                row["cohort_size"], row["retained"] = "0", "0" if row["retained"] else ""
        out = io.StringIO()
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        return out.getvalue()

    files = edited(file_set("B"), "retention", no_ios_installs_on_the_24th, scratch())

    (split,) = (s for s in prepare(ask(files)).computed.ratio if s.age == 1 and s.dim == "platform")

    ios = next(r for r in split.rows if r.seg == "platform=iOS")
    # iOS held 922 retained of 2011 installs in the current window; the 24th held 98 of 231
    assert (ios.numerator_current, ios.denominator_current) == (922 - 98, 2011 - 231)


def installs_over_two_weeks(current_retained: int):
    """Fourteen install days of 100, of whom 30 retained at D1 in the base week."""

    def edit(_: str) -> str:
        rows = ["cohort_start,cohort_end,age,age_unit,cohort_size,retained"]
        for n in range(14):
            day = (date(2026, 11, 16) + timedelta(days=n)).isoformat()
            rows.append(f"{day},{day},1,day,100,{30 if n < 7 else current_retained}")
        return "\n".join(rows) + "\n"

    return edit


@pytest.mark.parametrize(
    "current_retained",
    [pytest.param(35, id="a-rise"), pytest.param(30, id="no-change")],
)
def test_installs_are_read_above_the_base_week_unless_the_headline_fell(current_retained):
    """A headline that rose or did not move gets the days above the base week, not below."""
    files = edited(
        headline_files(), "retention", installs_over_two_weeks(current_retained), scratch()
    )

    stats = {
        parse(e.location).keys["stat"]
        for e in prepare(ask(files)).ledger
        if family_of(e.location) == "installs"
    }

    assert {"first_day_above_base", "days_above_base"} <= stats
    assert not {"first_day_below_base", "days_below_base"} & stats
