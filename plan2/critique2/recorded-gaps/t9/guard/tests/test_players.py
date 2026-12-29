"""The players file reader: what a row becomes, and what it refuses.

The case's players file (116,229 rows over 21 days) is the fixture of the reading. Every refusal
is a small file written here, so that each expected message is typed by hand, apart from the code.
"""

import time
from datetime import date, timedelta

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.readers.players import Players, read_players
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

NAME = "players.csv"
HEAD = "player_id,date,first_seen\n"
BAD_DATE = "is not an ISO date (2026-11-23)"


def read(text: str) -> tuple[Players, dict[str, date]]:
    return read_players(read_table(NAME, text.encode()))


def refusal(text: str) -> InputError:
    with pytest.raises(InputError) as caught:
        read(text)
    return caught.value


def test_the_case_players_file_is_read_whole_and_in_seconds():
    data = file_set("day_pair")["players"].read_bytes()
    started = time.perf_counter()
    players, first_seen = read_players(read_table(NAME, data))
    seconds = time.perf_counter() - started
    # The file reads in about a second and a half; the bound only catches a reader that is
    # quadratic in the rows.
    assert seconds < 20
    assert sorted(players) == [date(2026, 11, 9) + timedelta(days=n) for n in range(21)]
    assert sum(len(active) for active in players.values()) == 116_229
    assert len(first_seen) == 65_207
    # The three days of the day pair and the day before them are the daily totals of the table.
    assert {day.isoformat(): len(players[day]) for day in players if day.day in (15, 22, 29)} == {
        "2026-11-15": 6017,
        "2026-11-22": 5997,
        "2026-11-29": 5201,
    }
    assert "P000130" in players[date(2026, 11, 9)]
    assert first_seen["P000130"] == date(2026, 4, 26)
    assert all(isinstance(active, frozenset) for active in players.values())


def test_columns_may_come_in_any_order_and_a_player_is_in_the_set_of_each_active_day():
    players, first_seen = read(
        "first_seen,player_id,date\n"
        "2026-10-01,b,2026-11-24\n"
        "2026-09-01,a,2026-11-23\n"
        "2026-09-01,a,2026-11-24\n"
    )
    assert players == {
        date(2026, 11, 24): frozenset({"a", "b"}),
        date(2026, 11, 23): frozenset({"a"}),
    }
    assert first_seen == {"a": date(2026, 9, 1), "b": date(2026, 10, 1)}


@pytest.mark.parametrize(
    ("text", "message"),
    [
        pytest.param(
            "first_seen\n2026-11-01\n",
            f"{NAME}: has no column named player_id",
            id="no-player_id-is-named-before-the-other-missing-columns",
        ),
        pytest.param(
            "player_id,first_seen\np1,2026-11-01\n",
            f"{NAME}: has no column named date",
            id="no-date",
        ),
        pytest.param(
            "player_id,date\np1,2026-11-23\n",
            f"{NAME}: has no column named first_seen",
            id="no-first_seen",
        ),
        pytest.param(
            "player_id,date,first_seen,platform\np1,2026-11-23,2026-11-01,iOS\n",
            f"{NAME}: platform is not one of player_id, date, first_seen",
            id="any-other-column",
        ),
        pytest.param(
            HEAD + "p1,2026-11-31,2026-11-01\n",
            f"{NAME}: row 2, column date: 2026-11-31 {BAD_DATE}",
            id="a-date-that-is-not-a-day",
        ),
        pytest.param(
            HEAD + "p1,,2026-11-01\n",
            f"{NAME}: row 2, column date: (empty) {BAD_DATE}",
            id="an-empty-date",
        ),
        pytest.param(
            HEAD + "p1,2026-11-23,23/11/2026\n",
            f"{NAME}: row 2, column first_seen: 23/11/2026 {BAD_DATE}",
            id="a-first_seen-that-is-not-iso",
        ),
        pytest.param(
            HEAD + "p1,bad,bad\n",
            f"{NAME}: 2 cell(s) cannot be read; first: {NAME}: row 2, column date: bad {BAD_DATE}",
            id="two-cells-of-one-row-are-two",
        ),
        pytest.param(
            HEAD + ",2026-11-23,2026-11-01\n",
            f"{NAME}: row 2, column player_id: (empty) is empty; a row names a player",
            id="an-empty-player_id",
        ),
        pytest.param(
            HEAD + "p1,2026-11-23,2026-11-01\np2,2026-11-23,2026-11-02\np1,2026-11-23,2026-11-01\n",
            f"{NAME}: row 4, column player_id: p1 is listed twice on the same date",
            id="a-player-twice-on-one-date",
        ),
        pytest.param(
            HEAD + "p1,2026-11-23,2026-11-01\np1,2026-11-24,2026-11-02\n",
            f"{NAME}: row 3, column first_seen: 2026-11-02 is not 2026-11-01,"
            " the first_seen of p1 in an earlier row",
            id="a-player-with-two-first_seen-dates",
        ),
    ],
)
def test_what_a_players_file_cannot_say_is_refused_with_the_phrase_that_names_it(text, message):
    assert str(refusal(text)) == message


def test_several_unreadable_cells_are_counted_and_the_first_twenty_are_kept():
    error = refusal(HEAD + "p1,2026-13-01,2026-11-01\n" * 25)
    assert str(error) == (
        f"{NAME}: 25 cell(s) cannot be read; first: {NAME}: row 2, column date: 2026-13-01"
        f" {BAD_DATE}"
    )
    assert len(error.problems) == 20
    assert error.problems[-1] == f"{NAME}: row 21, column date: 2026-13-01 {BAD_DATE}"
