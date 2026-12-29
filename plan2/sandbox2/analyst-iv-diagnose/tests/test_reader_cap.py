"""A file with many unreadable cells: every reader counts them all, names the first and keeps the
first twenty problems.

One row for each reader, since each has a loop of its own that must stop at the cap.
"""

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.changelog import read_changelog
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.retention import read_retention
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

KINDS = "release, campaign, incident, holiday, experiment_ramp, definition_change, tracking_change"
BAD_DATE = "is not an ISO date (2026-11-23)"


def header_of(role_set: str):
    path = file_set(role_set)["header"]
    return read_header(path.read_text(), source=path.name, flags={}).header


def table(name: str, text: str):
    return read_table(name, text.encode())


@pytest.mark.parametrize(
    ("read", "text", "message", "last"),
    [
        pytest.param(
            lambda text: table("results.csv", text),
            "player_id,arm\np0,control,extra\n" + "".join(f"p{n}\n" for n in range(1, 25)),
            "results.csv: 25 row(s) do not match the header;"
            " first: results.csv: row 2 has 3 cell(s) but the header has 2",
            "results.csv: row 21 has 1 cell(s) but the header has 2",
            id="table",
        ),
        pytest.param(
            lambda text: read_breakdown(table("breakdown.csv", text), header_of("A")),
            "period,value\n" + "2026-11-23,x\n" * 25,
            "breakdown.csv: 25 cell(s) cannot be read;"
            " first: breakdown.csv: row 2, column value: x is not a number",
            "breakdown.csv: row 21, column value: x is not a number",
            id="breakdown",
        ),
        pytest.param(
            lambda text: read_changelog(table("changelog.csv", text)),
            "start,end,kind,scope,rollout_share,text\n"
            + "".join(f"2026-11-02,,rollout,all,,Name {n}\n" for n in range(25)),
            "changelog.csv: 25 cell(s) cannot be read; first: changelog.csv: row 2, column kind:"
            f" rollout is not one of the event kinds {KINDS}",
            f"changelog.csv: row 21, column kind: rollout is not one of the event kinds {KINDS}",
            id="changelog",
        ),
        pytest.param(
            lambda text: read_players(table("players.csv", text)),
            "player_id,date,first_seen\n" + "p1,2026-13-01,2026-11-01\n" * 25,
            "players.csv: 25 cell(s) cannot be read;"
            f" first: players.csv: row 2, column date: 2026-13-01 {BAD_DATE}",
            f"players.csv: row 21, column date: 2026-13-01 {BAD_DATE}",
            id="players",
        ),
        pytest.param(
            lambda text: read_retention(table("retention.csv", text), header_of("B")),
            "cohort_start,cohort_end,age,age_unit,cohort_size,retained,platform\n"
            + "".join(f"bad,2026-11-23,1,day,{n},0,all\n" for n in range(1, 26)),
            "retention.csv: 25 cell(s) cannot be read;"
            f" first: retention.csv: row 2, column cohort_start: bad {BAD_DATE}",
            f"retention.csv: row 21, column cohort_start: bad {BAD_DATE}",
            id="retention",
        ),
    ],
)
def test_several_unreadable_cells_are_counted_and_the_first_twenty_are_kept(
    read, text, message, last
):
    with pytest.raises(InputError) as caught:
        read(text)
    error = caught.value
    assert str(error) == message
    assert len(error.problems) == 20
    assert error.problems[0] == message.partition("; first: ")[2]
    assert error.problems[-1] == last
