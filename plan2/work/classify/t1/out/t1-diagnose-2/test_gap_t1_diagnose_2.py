"""The change log's series in the pipeline (`_with_log`): the range of a rate's series, the head of
the relations, the direction of an onset, the installs timing of the total.

Each series is written here as a file and read as a person's files are; every figure is typed by
hand. Nothing needs a network, a key or a model.
"""

from __future__ import annotations

from datetime import date, timedelta

import pytest

from analyst_iv_diagnose.computed_table import total_ranges
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.locations import family_of, make
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from tests.test_log_pipeline import RATIO_DAYS, ratio_run
from tests.test_ratio_pipeline import M as RATE
from tests.test_retention_pipeline import DAU, six_weeks

SIGNUPS = "Signups"
HEADER = (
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
LOG = (
    "start,end,kind,scope,rollout_share,text\n"
    "2026-11-24,,release,platform=iOS,,iOS release\n"
    "2026-11-26,,holiday,all,,Thanksgiving\n"
)


def texts(ledger):
    return {entry.location: entry.text for entry in ledger}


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
    (tmp_path / "header.md").write_text(HEADER)
    (tmp_path / "breakdown.csv").write_text("\n".join(rows) + "\n")
    (tmp_path / "changelog.csv").write_text(LOG)
    files = {
        role: tmp_path / f"{role}.{'md' if role == 'header' else 'csv'}"
        for role in ("header", "breakdown", "changelog")
    }
    request = DiagnoseRequest(
        paths=files, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS
    )
    return prepare(request)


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

    where = make(
        "relation", metric=SIGNUPS, win="W1", seg="platform=iOS", ev="ev1", stat="onset"
    )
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
