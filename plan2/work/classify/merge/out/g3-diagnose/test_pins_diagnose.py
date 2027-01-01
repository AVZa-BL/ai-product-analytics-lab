"""What the pipeline of `diagnose.py` does that the rest of the suite left unpinned: the splits of
a ratio headline beside a retention table, the early exit of a question, the series of the change
log, the 7-day cohorts, the refusal of an age that is not reached, and the direction of a rise.

Each world is a small edit of the case's files or a table typed by hand; nothing needs a network,
a key or a model.
"""

from __future__ import annotations

import csv
import io
from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction

import pytest

from analyst_iv_diagnose.computed_table import total_ranges
from analyst_iv_diagnose.diagnose import prepare, run_diagnosis
from analyst_iv_diagnose.locations import family_of, make, parse
from tests.case_data import edited, file_set
from tests.test_diagnose import ask as ask_case
from tests.test_diagnose import lines_without
from tests.test_end_to_end import Recording, saved
from tests.test_log_pipeline import RATIO_DAYS, ratio_run
from tests.test_ratio_pipeline import D1, RATIO_HEADER, entries_of, written
from tests.test_ratio_pipeline import M as RATE
from tests.test_retention_pipeline import DAU, ask, headline_files, scratch, six_weeks


def texts(ledger):
    return {entry.location: entry.text for entry in ledger}


def test_a_ratio_headline_keeps_its_splits_beside_those_of_the_retention_table(tmp_path):
    """The retention table adds its own splits (age 1); it does not replace the headline's."""
    header = file_set("B")["header"].read_text()
    keys = "".join(line + "\n" for line in header.splitlines() if line.startswith("retention."))
    alone = prepare(written(tmp_path, RATIO_HEADER, D1))
    request = written(tmp_path, RATIO_HEADER + keys, D1)
    paths = {**request.paths, "retention": file_set("B")["retention"]}

    both = prepare(replace(request, paths=paths))

    def splits(prepared, metric):
        found = entries_of(prepared.ledger, "split")
        return [(keys, text, unit) for keys, text, unit in found if keys["metric"] == metric]

    assert splits(alone, RATE)
    assert splits(both, RATE) == splits(alone, RATE)
    assert splits(both, "D1 retention of installs")  # the retention table was read


def test_a_question_that_stops_the_run_keeps_the_brief_from_the_model(tmp_path):
    """A header that is read and a question after it: the model is not asked about the brief."""
    files = edited(file_set("A"), "header", lines_without("aggregation:"), tmp_path)
    asked = Recording({"mapping": saved("clean")["mapping"]})

    result = run_diagnosis(replace(ask_case(files), no_model=False), asked)

    assert (result.status, [q.path for q in result.questions]) == (
        "needs_answers",
        ["header.aggregation"],
    )
    assert (asked.requests, result.diagnosis.logs) == ([], ())


# ------------------------------------------------------------------ the series of the change log

SIGNUPS = "Signups"
SIGNUPS_HEADER = (
    f"metric: {SIGNUPS}\n"
    "definition: signups per day\n"
    "current: 2026-11-23..2026-11-29\n"
    "base: 2026-11-16..2026-11-22\n"
    "basis: week_over_week\n"
    "aggregation: mean\n"
    "as_of: 2026-12-01\n"
    "time_zone: UTC\n"
)
CURRENT = date(2026, 11, 23)  # a Monday: the weeks of the files end with the current week
SIGNUPS_LOG = (
    "start,end,kind,scope,rollout_share,text\n"
    "2026-11-24,,release,platform=iOS,,iOS release\n"
    "2026-11-26,,holiday,all,,Thanksgiving\n"
)


def signups(tmp_path, levels, *, ios_up_from=None, drop=None):
    """The run on a table of iOS (100 a day) and Android (50 a day) signups, one level for each
    whole week up to the current week; from `ios_up_from` on, iOS is 130 a day instead of 100;
    `drop` is a day that the table has no rows of."""
    rows = ["period,platform,value"]
    for number, level in enumerate(levels):
        for offset in range(7):
            day = CURRENT - timedelta(weeks=len(levels) - 1 - number) + timedelta(days=offset)
            if day == drop:
                continue
            up = ios_up_from is not None and day >= ios_up_from
            rows += [f"{day},iOS,{(130 if up else 100) * level}", f"{day},Android,{50 * level}"]
    (tmp_path / "header.md").write_text(SIGNUPS_HEADER)
    (tmp_path / "breakdown.csv").write_text("\n".join(rows) + "\n")
    (tmp_path / "changelog.csv").write_text(SIGNUPS_LOG)
    files = {
        role: tmp_path / f"{role}.{'md' if role == 'header' else 'csv'}"
        for role in ("header", "breakdown", "changelog")
    }
    return prepare(ask(files))


@pytest.mark.parametrize(
    ("levels", "ios_up_from", "onset"),
    [
        pytest.param([1, 1, 1, 1, 1, 1], date(2026, 11, 25), "2026-11-25", id="a-rise"),
        pytest.param([1, 2, 4, 8, 16, 16], None, "not_located", id="no-change-is-read-as-a-rise"),
    ],
)
def test_the_onset_of_an_events_series_is_searched_in_the_direction_of_the_headline(
    tmp_path, levels, ios_up_from, onset
):
    """A headline beyond all earlier changes that does not fall has its series' onsets looked for
    as rises: iOS goes up from the Wednesday, or is as high as it was a week before."""
    prepared = signups(tmp_path, levels, ios_up_from=ios_up_from)

    where = make("relation", metric=SIGNUPS, win="W1", seg="platform=iOS", ev="ev1", stat="onset")
    assert texts(prepared.ledger).get(where) == onset


def test_a_total_with_no_range_for_the_current_window_has_no_relation_whatever_its_base_does(
    tmp_path,
):
    """A day of the current week is missing, so the total has the range of the base window only,
    and that one is beyond all its earlier changes: the relations need the current window's."""
    prepared = signups(tmp_path, [1, 1, 1, 1, 1, 3, 3], drop=date(2026, 11, 29))

    (base_only,) = total_ranges(prepared.computed)
    assert (base_only.win, base_only.rank.position) == ("W0", "beyond_all")
    assert not {family_of(entry.location) for entry in prepared.ledger} & {
        "relation",
        "candidates",
    }


def test_a_rate_headline_ranks_the_series_of_a_segment_that_an_event_names(tmp_path):
    """iOS returned 5 of 10 installs a day for five weeks and 3 of 10 in the current week."""
    prepared = ratio_run(tmp_path, RATIO_DAYS)

    where = make("range", metric=RATE, win="W1", seg="platform=iOS", stat="current")
    assert texts(prepared.ledger).get(where) == "-0.200000"


def test_the_total_has_an_installs_lag_for_the_events_read_on_the_total():
    """The total's onset is 2026-11-25 and its installs' onset 2026-11-23."""
    where = make("relation", metric=DAU, win="W1", seg="all", ev="ev3", stat="installs_lag")
    assert texts(six_weeks().ledger).get(where) == "2"


# --------------------------------------------------------------------------- retention reads

WEEK_HEAD = "cohort_start,cohort_end,age,age_unit,cohort_size,retained"
BASE_WEEK = "2026-11-16,2026-11-22,1,week,1000,300"
CURRENT_WEEK = "2026-11-23,2026-11-29,1,week,800,200"
STRAY_WEEK = "2026-11-18,2026-11-24,1,week,500,500"  # none of the windows, yet it starts in one


def as_of(day: str):
    return lambda text: text.replace("2026-12-01", day)


def lines(*rows: str):
    return lambda _: "\n".join(rows) + "\n"


def test_a_seven_day_cohort_counts_only_when_it_is_one_of_the_windows():
    """A 7-day cohort that is none of the windows is not summed into the retention of a window."""
    files = edited(
        file_set("B"), "retention", lines(WEEK_HEAD, BASE_WEEK, CURRENT_WEEK, STRAY_WEEK),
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
    ("edits", "window"),
    [
        pytest.param(
            {"header": as_of("2026-11-17")}, "2026-11-16..2026-11-22",
            id="the-base-window-when-neither-has-reached-the-age",
        ),
        pytest.param(
            {"header": as_of("2026-11-24"), "retention": total_rows_only},
            "2026-11-23..2026-11-29", id="a-table-of-total-rows-only",
        ),
        pytest.param(
            {"retention": lines(
                WEEK_HEAD + ",platform", BASE_WEEK + ",all", BASE_WEEK + ",iOS",
                CURRENT_WEEK + ",all", CURRENT_WEEK + ",iOS",
            )}, "2026-11-23..2026-11-29", id="seven-day-cohorts",
        ),
    ],
)  # fmt: skip
def test_an_age_that_no_cohort_has_reached_names_the_first_window_with_none_of_its_cohorts(
    edits, window
):
    """The refusal names the first of base and current that holds no cohort of that age."""
    files = headline_files()
    for role, edit in edits.items():
        files = edited(files, role, edit, scratch())

    (question,) = prepare(ask(files)).questions

    assert (question.kind, question.path) == ("data", "retention")
    assert f"no cohort of {window} has reached D1" in question.text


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


def thirty_values_in_each_of_two_columns(text: str) -> str:
    """The retention file as 42 install days of the total and of two columns that hold the same 30
    names (country and platform), at age 1."""
    rows = ["cohort_start,cohort_end,age,age_unit,cohort_size,retained,country,platform"]
    for offset in range(42):
        day = (date(2026, 10, 19) + timedelta(days=offset)).isoformat()
        rows.append(f"{day},{day},1,day,6000,2100,all,all")
        for n in range(30):
            rows.append(f"{day},{day},1,day,200,70,v{n:02d},all")
            rows.append(f"{day},{day},1,day,200,70,all,v{n:02d}")
    return "\n".join(rows) + "\n"


def test_a_segment_value_of_two_columns_is_counted_once_for_each_column_in_what_the_table_holds():
    """The over-limit question counts (column, value) pairs, the rows the ledger writes."""
    files = edited(file_set("B"), "retention", thirty_values_in_each_of_two_columns, scratch())

    (question,) = prepare(ask(files)).questions

    assert "it holds 60 segment values and 1 age" in question.text
