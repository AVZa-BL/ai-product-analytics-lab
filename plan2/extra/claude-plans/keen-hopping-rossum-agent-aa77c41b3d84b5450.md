# T31 "Players reader and lifecycle flows": build plan (nothing is built yet)

Scope: section writer for task T31 (build step 6) of the slice 2 plan. Two jobs: build the task test-first in the shared
scratch sandbox, and write the plan section for it. Plan mode (a system instruction) is active in this session and allows no
edit but this file and no action that is not read-only, so nothing below has been run for real. Every command, number and
mutation in this file is what the executing session must do and check; where a number comes from an earlier in-memory dry run it
says so.

Paths (A = the scratch folder `/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad`):

- plan workspace `P = A/plan2`; sandbox project `S = P/sandbox/analyst-iv-diagnose` (venv `S/.venv`, Python 3.12)
- journal `P/status/T31.log`, result `P/status/T31.result.json`, section `P/sections/T31.tpl.md` -> `P/sections/T31.md`,
  red run `P/sections/T31.red.txt`, mutation record `P/work/T31/mutations.json`, harness `P/work/T31/mutate.py`

## 0. State when this plan was written

Read-only reading done (this and the earlier part of the session):

- the contract stubs `P/contract/src/analyst_iv_diagnose/readers/players.py` and `lifecycle.py` (shapes below, to be kept
  exactly: names, field order, types, `kw_only` frozen dataclass), the committed contract 2.7 (players) and 4.8 (lifecycle),
  the writers' contract rows for the players refusals (`has no column named <name>` / `is not one of player_id, date, first_seen`,
  `is not an ISO date (2026-11-23)`, `is listed twice on the same date`);
- the sandbox conventions: `readers/table.py` (`Table`, `read_table`), `readers/breakdown.py` (typed reader with counted
  problems, `_MAX_PROBLEMS = 20`, rows numbered from 2), `periods.py` (`parse_day`, `PeriodError`, `DateRange.dates()`,
  `Windows(current, base, before, basis)`), `header.py` (`Aggregation`, `HeadlineKind`), `tests/case_data.py`
  (`file_set("B")["players"]` is the case's `players.csv`), `tests/conftest.py`, `tests/test_breakdown.py` (style);
- the tools: `tools/embed.py` (markers FILE, COPY, CMD, RUN, INCLUDE, MUTATIONS, PATCH), `tools/check_sections.py` (PROCESS
  phrases, `contract N` must be a heading of the committed contract, one final newline), T05's template, harness
  (`work/T05/mutate.py`), journal and result record for the formats;
- nothing exists yet for T31: `status/` has no T31 file, the sandbox has no `readers/players.py`, no `lifecycle.py`, no test file.
  `status/` stops at T18, so T19 to T30 are not done yet and T31 can only rely on T00 to T17.

Earlier in-memory dry run (prototypes of both modules and an earlier version of the tests, nothing written to disk): the
prototypes passed all the tests; about 60 hand-made changes were refused except one equivalent change (the second identity,
below) and one that survived until the "broken" fixture got the player `z` (new counted over `after | before`). The tests
below differ from that earlier version in the cuts of section 3, so they have only been checked by hand.

Real values checked read-only against the case file (`players.csv`, md5 d1349729fa45f51d284310b9ed180bb2): 21 days from
2026-11-09 to 2026-11-29, 116,229 rows, 65,207 players, 6,017 / 5,997 / 5,201 players on 2026-11-15 / 2026-11-22 / 2026-11-29,
`P000130` first seen 2026-04-26, `P192226` first seen 2026-11-29; no duplicate row, no player with two first_seen. Day pair
flows: W1 (base 2026-11-22 to current 2026-11-29) new 601, retained 408, resurrected 4,192, churned 5,589, quick ratio
4,793/5,589; W0 (2026-11-15 to 2026-11-22) new 965, retained 481, resurrected 4,551, churned 5,536, quick ratio 1,379/1,384;
both identities hold. Speed: `read_table` of the file about 0.74 s (outside the timed region); typed pass about 0.08 s; naive
variants (a date parsed again for every row, a set copied per row, a list searched per row) 2.2 s to minutes.

## 1. What T31 builds

Create (all under `analyst-iv-diagnose/`): `src/analyst_iv_diagnose/readers/players.py`, `src/analyst_iv_diagnose/lifecycle.py`,
`tests/test_players.py`, `tests/test_lifecycle.py`. Modify nothing. Depends on T00 (package, network guard), T01
(`tests/case_data.py`), T02 (`readers/table.py`), T04 (`periods.py`, `header.py`), T05 (the breakdown reader, whose refusal
wording this reader follows; not imported).

Contract shapes to keep exactly:

- `readers/players.py`: `Players = dict[date, frozenset[str]]` (one entry per active day) and
  `read_players(table: Table) -> tuple[Players, dict[str, date]]` (the active set per day, and each player's first_seen).
- `lifecycle.py`: `METRIC: Final[str] = "Active players in the window"`; `Transition` (frozen, kw_only) with `win: Literal["W1","W0"]`,
  `active_before`, `active_after`, `new`, `retained`, `resurrected`, `churned` (ints), `identities: bool`,
  `quick_ratio: Fraction | None`; `lifecycle_offered(basis, aggregation, headline) -> bool`;
  `transitions(players, first_seen, windows) -> tuple[Transition, Transition]` (W1 first, then W0).

Rules of the flows (committed contract 4.8): per transition, earlier set A, later set A', f = first day of the later window.
`new` = in A' with first_seen >= f; `retained` = |A and A'|; `resurrected` = in A' and not in A with first_seen < f;
`churned` = |A not in A'|. Identities |A'| = new + retained + resurrected and |A| = retained + churned (reported as
`identities`, never forced). Quick ratio = Fraction(new + resurrected, churned), None when churned is 0. W1 = base to current,
W0 = before to base. A window's set is the union of the sets of its days; a day with no rows is the empty set. On single days a
player first seen between the two days counts as resurrected. Offered: not for a retention headline, not without an
aggregation; `as_given` only on `week_over_week`; `sum` and `mean` only on `day_vs_week_earlier`.

## 2. Decisions

1. Strict reader, nothing repaired, in the style of T05: columns by name; refusal text
   `<file>: row <n>, column <name>: <cell or (empty)> <reason>`; whole-file reasons carry no cell; several problems are told as
   `<file>: <n> cell(s) cannot be read; first: <first>`; the first 20 problems are kept on `InputError.problems`; rows are
   numbered from 2 (the header is row 1). A missing column is named before an unknown column, in the order player_id, date,
   first_seen.
2. Contract change (the only one): a player whose first_seen differs between two rows is refused:
   `<file>: row <n>, column first_seen: <date> differs from <earlier date>, the first_seen of the same player in row <m>`.
   Why: first_seen is a property of the player and the result keeps one date per player, so any choice silently decides which
   flows the player belongs to. When executing: add this row to the players refusals of `P/contract/CONTRACT.md` 2.2 and append
   a sentence to the docstring of `read_players` (the contract stub keeps the first sentence unchanged).
3. Not refused (silent defaults to list under Limits): an empty `player_id` (a player named ""; the players tie-out of T32 sees
   the extra id), a first_seen later than a day the player is active (the identities flag the flows it touches; this is what the
   "broken" fixture shows), a day with no rows (no entry in `Players`; the flows read it as the empty set).
4. Cuts made while planning (each to be confirmed by the mutation run, see section 6): no test pins `METRIC` (the same string is
   typed in the tests of the computed table and of the draft, and T32's entries put it on every lifecycle entry); no assertion on
   `new_change_pct` (T32's arithmetic on the two `new` values 601 and 965) nor on the rounded quick ratios 0.86 and 1.00 (the exact
   fractions are asserted); no separate row for "nobody churned" (the "days with no rows" row has it twice); the three date rows
   `2026-11-22T10:00`, `22/11/2026`, `2026-W47` (the grammar of a date is T04's, whose tests refuse them; `20261122` stays as the
   one text that tells `parse_day` from Python's own reader); the cap test and the count test are one test; two rows of the
   "offered" table (`week_over_week, None, funnel` and `week_over_week, as_given, retention`).
5. Player ids in committed tests avoid the shape letter A to G plus a digit (decision labels are never printed) and avoid
   `T` plus two digits; comments in `src` and `tests` never name a task, a section or a design number.
6. `lifecycle.py` imports `DateRange` in addition to the stub's imports (needed for the private helpers); `players.py` keeps its
   column names in a private `_COLUMNS` so that its public names are exactly the stub's.

## 3. Test files (write these first; the text is the plan, ruff format may rewrap it)

### 3.1 `analyst-iv-diagnose/tests/test_players.py` (6 tests, 16 rows)

```python
"""The players reader: the players active on each day, the first day of each, and what it refuses.

The case's own players file is the fixture of the reading and of its speed. Every other table is
small and written here, so that each expected value and each sentence is typed by hand, apart from
the code.
"""

import time
from datetime import date

import pytest
from analyst_iv.errors import InputError

from analyst_iv_diagnose.readers.players import Players, read_players
from analyst_iv_diagnose.readers.table import Table, read_table
from tests.case_data import file_set

NAME = "players.csv"
HEADER = "player_id,date,first_seen\n"
NOT_A_DATE = "is not an ISO date (2026-11-23)"


def read(text: str) -> tuple[Players, dict[str, date]]:
    return read_players(read_table(NAME, text.encode()))


def refusal(text: str) -> InputError:
    with pytest.raises(InputError) as caught:
        read(text)
    return caught.value


@pytest.fixture(scope="module")
def case_table() -> Table:
    path = file_set("B")["players"]
    return read_table(path.name, path.read_bytes())


def test_the_case_players_file_is_read_whole(case_table):
    players, first_seen = read_players(case_table)

    # Three weeks of days: 116,229 rows, one for each player and active day, of 65,207 players.
    assert len(players) == 21
    assert (min(players), max(players)) == (date(2026, 11, 9), date(2026, 11, 29))
    assert sum(len(ids) for ids in players.values()) == 116_229
    assert len(first_seen) == 65_207
    # The last day of each week, which the day pair compares.
    assert [len(players[date(2026, 11, day)]) for day in (15, 22, 29)] == [6017, 5997, 5201]
    assert first_seen["P000130"] == date(2026, 4, 26)
    assert first_seen["P192226"] == date(2026, 11, 29)


def test_the_case_players_file_is_read_in_under_a_second(case_table):
    # A reader that parses a date again for each row, or copies a set or searches a list for each
    # row, takes more than two seconds on these 116,229 rows (state the measured figure when run);
    # the best of three keeps a busy machine from failing the test.
    def seconds() -> float:
        start = time.perf_counter()
        read_players(case_table)
        return time.perf_counter() - start

    assert min(seconds() for _ in range(3)) < 1


def test_columns_are_read_by_name_and_players_are_kept_for_each_day():
    # The columns are not in the order of the file's definition, the days and rows are out of
    # order, and P1 is active on two days with one first day.
    players, first_seen = read(
        "date,first_seen,player_id\n"
        "2026-11-29,2026-11-29,P3\n"
        "2026-11-22,2026-11-01,P1\n"
        "2026-11-22,2026-11-22,P2\n"
        "2026-11-29,2026-11-01,P1\n"
    )

    assert players == {date(2026, 11, 29): {"P3", "P1"}, date(2026, 11, 22): {"P1", "P2"}}
    assert all(isinstance(ids, frozenset) for ids in players.values())
    assert first_seen == {
        "P3": date(2026, 11, 29),
        "P1": date(2026, 11, 1),
        "P2": date(2026, 11, 22),
    }


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        pytest.param(
            "player_id,first_seen\nP1,2026-11-01\n", "has no column named date", id="no-date"
        ),
        pytest.param(
            "date,first_seen\n2026-11-22,2026-11-01\n",
            "has no column named player_id",
            id="no-player-id",
        ),
        pytest.param(
            "player_id,date\nP1,2026-11-22\n", "has no column named first_seen", id="no-first-seen"
        ),
        pytest.param(
            "player_id,date,country\nP1,2026-11-22,US\n",
            "has no column named first_seen",
            id="a-missing-column-is-named-before-an-unknown-one",
        ),
        pytest.param(
            "player_id,date,first_seen,country\nP1,2026-11-22,2026-11-01,US\n",
            "row 1, column country: country is not one of player_id, date, first_seen",
            id="an-unknown-column",
        ),
    ],
)
def test_columns_that_make_no_players_file_are_refused(text, reason):
    assert str(refusal(text)) == f"{NAME}: {reason}"


@pytest.mark.parametrize(
    ("rows", "problem"),
    [
        pytest.param(
            "P1,2026-13-45,2026-11-01\n",
            f"row 2, column date: 2026-13-45 {NOT_A_DATE}",
            id="a-day-that-does-not-exist",
        ),
        pytest.param(
            "P1,20261122,2026-11-01\n",
            f"row 2, column date: 20261122 {NOT_A_DATE}",
            id="a-compact-date",
        ),
        pytest.param(
            "P1,,2026-11-01\n", f"row 2, column date: (empty) {NOT_A_DATE}", id="an-empty-date"
        ),
        pytest.param(
            "P1,2026-11-22,2026-02-30\n",
            f"row 2, column first_seen: 2026-02-30 {NOT_A_DATE}",
            id="a-first-seen-that-does-not-exist",
        ),
        pytest.param(
            "P1,2026-11-22,\n",
            f"row 2, column first_seen: (empty) {NOT_A_DATE}",
            id="an-empty-first-seen",
        ),
        pytest.param(
            "P1,2026-11-22,2026-11-01\nP2,2026-11-22,2026-11-01\nP1,2026-11-22,2026-11-01\n",
            "row 4, column player_id: P1 is listed twice on the same date",
            id="a-player-listed-twice-on-one-date",
        ),
        pytest.param(
            "P1,2026-11-22,2026-11-01\nP1,2026-11-29,2026-11-02\n",
            "row 3, column first_seen: 2026-11-02 differs from 2026-11-01,"
            " the first_seen of the same player in row 2",
            id="two-first-seen-for-one-player",
        ),
    ],
)
def test_a_cell_that_cannot_be_read_is_refused(rows, problem):
    assert str(refusal(HEADER + rows)) == f"{NAME}: {problem}"


def test_bad_cells_are_counted_and_only_the_first_twenty_are_kept():
    # 25 bad cells in 24 rows: the first row has two of them, each of the other 23 has one.
    text = HEADER + "P1,x,y\n" + "P1,x,2026-11-01\n" * 23
    error = refusal(text)

    kept = (
        f"{NAME}: row 2, column date: x {NOT_A_DATE}",
        f"{NAME}: row 2, column first_seen: y {NOT_A_DATE}",
        *(f"{NAME}: row {row}, column date: x {NOT_A_DATE}" for row in range(3, 21)),
    )
    assert str(error) == f"{NAME}: 25 cell(s) cannot be read; first: {kept[0]}"
    assert error.problems == kept
```

### 3.2 `analyst-iv-diagnose/tests/test_lifecycle.py` (3 tests, 13 rows)

```python
"""The lifecycle flows of the players active in two windows, and where they are offered.

The case's own players file gives the flows of its day pair. The small sets are written here with
every flow worked out by hand, so that each expected value is typed apart from the code.
"""

from datetime import date
from fractions import Fraction

import pytest

from analyst_iv_diagnose.lifecycle import Transition, lifecycle_offered, transitions
from analyst_iv_diagnose.periods import DateRange, Windows
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set


def span(first: str, last: str | None = None) -> DateRange:
    return DateRange(first=date.fromisoformat(first), last=date.fromisoformat(last or first))


# The day pair compares the last day of each of two weeks; WEEKS compares the weeks themselves.
DAY_PAIR = Windows(
    current=span("2026-11-29"),
    base=span("2026-11-22"),
    before=span("2026-11-15"),
    basis="day_vs_week_earlier",
)
WEEKS = Windows(
    current=span("2026-11-23", "2026-11-29"),
    base=span("2026-11-16", "2026-11-22"),
    before=span("2026-11-09", "2026-11-15"),
    basis="week_over_week",
)


def test_the_case_day_pair_gives_the_flows_of_both_transitions():
    path = file_set("B")["players"]
    players, first_seen = read_players(read_table(path.name, path.read_bytes()))

    w1, w0 = transitions(players, first_seen, DAY_PAIR)

    assert w1 == Transition(
        win="W1",
        active_before=5997,
        active_after=5201,
        new=601,
        retained=408,
        resurrected=4192,
        churned=5589,
        identities=True,
        quick_ratio=Fraction(4793, 5589),
    )
    assert w0 == Transition(
        win="W0",
        active_before=6017,
        active_after=5997,
        new=965,
        retained=481,
        resurrected=4551,
        churned=5536,
        identities=True,
        quick_ratio=Fraction(1379, 1384),
    )


OLD = "2026-04-26"  # a first day before every window

# A day pair. "stay" is active on all three days; "lapse1" and "lapse2" are active on the base day
# and not on the current day ("lapse1" also on the day before); the four "gone" are active on the
# day before only. "base_new" is first seen on the base day, "base_back" two days before it,
# "between" the day before the current day, and "new1" and "new2" on the current day.
GOLDEN_DAYS = {
    "2026-11-15": "stay lapse1 gone1 gone2 gone3 gone4",
    "2026-11-22": "stay base_new base_back lapse1 lapse2",
    "2026-11-29": "stay base_new base_back between new1 new2",
}
GOLDEN_FIRST = {
    **dict.fromkeys(["stay", "lapse1", "lapse2", "gone1", "gone2", "gone3", "gone4"], OLD),
    "base_new": "2026-11-22",
    "base_back": "2026-11-20",
    "between": "2026-11-28",
    "new1": "2026-11-29",
    "new2": "2026-11-29",
}

# Two weeks and the week before them. K1 is active in all three weeks; V1 is first seen in the
# base week and active again in the current one; U1 is first seen in the week before, active then
# and in the current week and not in between; T1 and T2 start in the base week, N1 and N2 in the
# current one; O1 is active on a day that is in no window.
WEEK_DAYS = {
    "2026-10-05": "O1",
    "2026-11-10": "U1 Y1",
    "2026-11-12": "K1 Y2",
    "2026-11-16": "K1 K3 T1",
    "2026-11-17": "T2",
    "2026-11-18": "K1",
    "2026-11-20": "V1",
    "2026-11-21": "Y3",
    "2026-11-22": "K2",
    "2026-11-23": "N2",
    "2026-11-24": "N1",
    "2026-11-25": "V1 U1",
    "2026-11-27": "K1",
    "2026-11-28": "N1",
}
WEEK_FIRST = {
    **dict.fromkeys(["K1", "K2", "K3", "Y1", "Y2", "Y3"], OLD),
    "O1": "2026-10-05",
    "U1": "2026-11-10",
    "T1": "2026-11-16",
    "T2": "2026-11-17",
    "V1": "2026-11-20",
    "N2": "2026-11-23",
    "N1": "2026-11-24",
}

# "x" and "z" are first seen on the current day and yet active on the base day, which a file that
# a game writes does not hold: the identity of the current transition fails and is reported.
BROKEN_DAYS = {"2026-11-15": "y", "2026-11-22": "x z", "2026-11-29": "x"}
BROKEN_FIRST = {"y": OLD, "x": "2026-11-29", "z": "2026-11-29"}


@pytest.mark.parametrize(
    ("days", "first", "windows", "w1", "w0"),
    [
        pytest.param(
            GOLDEN_DAYS,
            GOLDEN_FIRST,
            DAY_PAIR,
            Transition(
                win="W1",
                active_before=5,
                active_after=6,
                new=2,
                retained=3,
                resurrected=1,
                churned=2,
                identities=True,
                quick_ratio=Fraction(3, 2),
            ),
            Transition(
                win="W0",
                active_before=6,
                active_after=5,
                new=1,
                retained=2,
                resurrected=2,
                churned=4,
                identities=True,
                quick_ratio=Fraction(3, 4),
            ),
            id="a-day-pair",
        ),
        pytest.param(
            WEEK_DAYS,
            WEEK_FIRST,
            WEEKS,
            Transition(
                win="W1",
                active_before=7,
                active_after=5,
                new=2,
                retained=2,
                resurrected=1,
                churned=5,
                identities=True,
                quick_ratio=Fraction(3, 5),
            ),
            Transition(
                win="W0",
                active_before=4,
                active_after=7,
                new=3,
                retained=1,
                resurrected=3,
                churned=3,
                identities=True,
                quick_ratio=Fraction(2),
            ),
            id="two-weeks",
        ),
        pytest.param(
            BROKEN_DAYS,
            BROKEN_FIRST,
            DAY_PAIR,
            Transition(
                win="W1",
                active_before=2,
                active_after=1,
                new=1,
                retained=1,
                resurrected=0,
                churned=1,
                identities=False,
                quick_ratio=Fraction(1),
            ),
            Transition(
                win="W0",
                active_before=1,
                active_after=2,
                new=2,
                retained=0,
                resurrected=0,
                churned=1,
                identities=True,
                quick_ratio=Fraction(2),
            ),
            id="a-first-day-after-a-day-the-player-is-active",
        ),
        pytest.param(
            {"2026-11-29": "solo"},
            {"solo": OLD},
            DAY_PAIR,
            Transition(
                win="W1",
                active_before=0,
                active_after=1,
                new=0,
                retained=0,
                resurrected=1,
                churned=0,
                identities=True,
                quick_ratio=None,
            ),
            Transition(
                win="W0",
                active_before=0,
                active_after=0,
                new=0,
                retained=0,
                resurrected=0,
                churned=0,
                identities=True,
                quick_ratio=None,
            ),
            id="days-with-no-rows",
        ),
    ],
)
def test_flows_follow_their_definitions_on_small_sets(days, first, windows, w1, w0):
    players = {date.fromisoformat(day): frozenset(ids.split()) for day, ids in days.items()}
    first_seen = {player: date.fromisoformat(day) for player, day in first.items()}

    assert transitions(players, first_seen, windows) == (w1, w0)


@pytest.mark.parametrize(
    ("basis", "aggregation", "headline", "offered"),
    [
        pytest.param("day_vs_week_earlier", "mean", "additive", True, id="mean-on-single-days"),
        pytest.param("day_vs_week_earlier", "sum", "additive", True, id="sum-on-single-days"),
        pytest.param("week_over_week", "as_given", "additive", True, id="weekly-distinct-on-weeks"),
        pytest.param("week_over_week", "mean", "additive", False, id="mean-on-weeks"),
        pytest.param("week_over_week", "sum", "additive", False, id="sum-on-weeks"),
        pytest.param(
            "day_vs_week_earlier", "as_given", "additive", False, id="weekly-distinct-on-days"
        ),
        pytest.param("day_vs_week_earlier", "mean", "retention", False, id="retention-headline"),
        pytest.param("day_vs_week_earlier", None, "ratio", False, id="no-aggregation"),
    ],
)
def test_lifecycle_is_offered_only_where_the_headline_can_use_it(
    basis, aggregation, headline, offered
):
    assert lifecycle_offered(basis, aggregation, headline) is offered
```

Hand-worked flows behind the four small rows (re-check each when running; the numbers were verified by hand and, for the
earlier test version, in memory):

- day pair: W1 earlier {stay, base_new, base_back, lapse1, lapse2} (5), later {stay, base_new, base_back, between, new1, new2}
  (6), f = 11-29: new = new1, new2 (2); retained = stay, base_new, base_back (3); resurrected = between (first seen 11-28 < f)
  (1); churned = lapse1, lapse2 (2); quick ratio 3/2. W0 earlier = day before (6), later = base day (5), f = 11-22: new =
  base_new (first seen == f, 1); retained = stay, lapse1 (2); resurrected = base_back, lapse2 (2); churned = gone1 to gone4
  (4); quick ratio 3/4.
- two weeks: W1 earlier = base week {K1, K3, T1, T2, V1, Y3, K2} (7), later = current week {N2, N1, V1, U1, K1} (5), f = 11-23:
  new N2 (first seen == f), N1 (2); retained K1, V1 (2); resurrected U1 (1); churned K3, T1, T2, Y3, K2 (5); 3/5. W0 earlier =
  {U1, Y1, K1, Y2} (4), later = base week (7), f = 11-16: new T1 (== f), T2, V1 (3); retained K1 (1); resurrected K3, Y3, K2
  (3); churned U1, Y1, Y2 (3); 2. O1 (2026-10-05) is in no window and is never counted.
- broken: W1 earlier {x, z}, later {x}, f = 11-29: new x (1), retained x (1), resurrected 0, churned z (1): after = 1 but
  new + retained + resurrected = 2, so `identities` is False; quick ratio 1. W0 earlier {y}, later {x, z}, f = 11-22: new x, z
  (2), churned y (1), identities True, ratio 2.
- days with no rows: W1 earlier = empty, later {solo}: resurrected 1 (old first_seen), churned 0, ratio None; W0 all zero,
  identities True, ratio None.

## 4. Source files (write after the red run)

### 4.1 `analyst-iv-diagnose/src/analyst_iv_diagnose/readers/players.py`

```python
"""The players file: `player_id,date,first_seen`, one row per player and active day."""

from __future__ import annotations

from datetime import date
from typing import Final

from analyst_iv.errors import InputError

from analyst_iv_diagnose.periods import PeriodError, parse_day
from analyst_iv_diagnose.readers.table import Table

# One entry per active day: the set of players active that day.
Players = dict[date, frozenset[str]]

_COLUMNS: Final[tuple[str, ...]] = ("player_id", "date", "first_seen")
_MAX_PROBLEMS = 20  # a refusal keeps this many individual problems (InputError.problems)
_NOT_A_DAY = "is not an ISO date (2026-11-23)"


def read_players(table: Table) -> tuple[Players, dict[str, date]]:
    """Read the active set per day and each player's first_seen; raises InputError.

    Nothing is repaired: a player whose first_seen differs between two rows is refused, since a
    flow would depend on which of the two is believed. Every cell is read before anything is
    raised, so that the refusal can count the cells it cannot read and keep the first twenty on
    `InputError.problems`.
    """
    file = table.file
    _check_columns(file, table.header)
    in_player, in_day, in_first = (table.header.index(name) for name in _COLUMNS)
    days: dict[date, set[str]] = {}
    first_seen: dict[str, date] = {}
    first_row: dict[str, int] = {}  # the row that gave each player its first_seen
    parsed: dict[str, date | None] = {}
    problems: list[str] = []
    found = 0

    def refuse(line: int, column: str, cell: str, reason: str) -> None:
        nonlocal found
        found += 1
        if found <= _MAX_PROBLEMS:
            problems.append(f"{file}: row {line}, column {column}: {cell or '(empty)'} {reason}")

    for line, cells in enumerate(table.rows, start=2):
        player, active, first = cells[in_player], cells[in_day], cells[in_first]
        day, start = _day(active, parsed), _day(first, parsed)
        if day is None:
            refuse(line, "date", active, _NOT_A_DAY)
        if start is None:
            refuse(line, "first_seen", first, _NOT_A_DAY)
        if day is None or start is None:
            continue
        if player in days.get(day, ()):
            refuse(line, "player_id", player, "is listed twice on the same date")
            continue
        known = first_seen.setdefault(player, start)
        if known != start:
            reason = (
                f"differs from {known.isoformat()}, "
                f"the first_seen of the same player in row {first_row[player]}"
            )
            refuse(line, "first_seen", first, reason)
            continue
        first_row.setdefault(player, line)
        days.setdefault(day, set()).add(player)
    if found:
        first = problems[0]
        message = first if found == 1 else f"{file}: {found} cell(s) cannot be read; first: {first}"
        raise InputError(message, problems=problems)
    return {day: frozenset(ids) for day, ids in days.items()}, first_seen


def _check_columns(file: str, header: tuple[str, ...]) -> None:
    """A column that is missing is named before a column that is not one of the three."""
    for name in _COLUMNS:
        if name not in header:
            raise InputError(f"{file}: has no column named {name}")
    for name in header:
        if name not in _COLUMNS:
            names = ", ".join(_COLUMNS)
            raise InputError(f"{file}: row 1, column {name}: {name} is not one of {names}")


def _day(text: str, parsed: dict[str, date | None]) -> date | None:
    """The date of a cell, or None when it is not an ISO date. A text is parsed once: a file of a
    hundred thousand rows holds a few dozen distinct dates."""
    if text not in parsed:
        try:
            parsed[text] = parse_day(text)
        except PeriodError:
            parsed[text] = None
    return parsed[text]
```

Check on `first` being reused as a name: inside the loop `first` is the cell; after the loop `first = problems[0]` rebinds it as a
string (harmless, but rename the second to `head` if mypy strict complains about the redefinition; the breakdown reader uses
`first` for the problem after its loop and passes).

### 4.2 `analyst-iv-diagnose/src/analyst_iv_diagnose/lifecycle.py`

```python
"""Lifecycle accounting of the players active in a window: flows of two transitions."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.header import Aggregation, HeadlineKind
from analyst_iv_diagnose.periods import Basis, DateRange, Windows
from analyst_iv_diagnose.readers.players import Players

METRIC: Final[str] = "Active players in the window"  # the `metric` of every `lifecycle` entry


@dataclass(frozen=True, kw_only=True)
class Transition:
    """The flows between the players active before and the players active after."""

    win: Literal["W1", "W0"]
    active_before: int
    active_after: int
    new: int
    retained: int
    resurrected: int
    churned: int
    identities: bool  # after = new + retained + resurrected and before = retained + churned
    quick_ratio: Fraction | None  # (new + resurrected) / churned; None when churned is 0


def lifecycle_offered(
    basis: Basis, aggregation: Aggregation | None, headline: HeadlineKind
) -> bool:
    """True when the headline, basis and aggregation allow a lifecycle reading (else a blocker).

    A daily-active headline (`sum` or `mean` of daily values) is offered on single-day windows
    only, a weekly distinct one (`as_given`) on 7-day windows only: the mean of daily values over
    weeks is not a set of players. A retention headline has no players to count.
    """
    if headline == "retention" or aggregation is None:
        return False
    return basis == ("week_over_week" if aggregation == "as_given" else "day_vs_week_earlier")


def transitions(
    players: Players, first_seen: dict[str, date], windows: Windows
) -> tuple[Transition, Transition]:
    """The flows of the current window (W1) and of the base window (W0)."""
    return (
        _transition("W1", players, first_seen, earlier=windows.base, later=windows.current),
        _transition("W0", players, first_seen, earlier=windows.before, later=windows.base),
    )


def _transition(
    win: Literal["W1", "W0"],
    players: Players,
    first_seen: dict[str, date],
    *,
    earlier: DateRange,
    later: DateRange,
) -> Transition:
    """The flows from the players active in `earlier` to those active in `later`.

    A player is new when first seen on or after the first day of the later window, and resurrected
    when first seen before it and not active in the earlier window (on single days that includes a
    player first seen between the two days). Counts are exact integers and the quick ratio an exact
    fraction. The identities are reported, never forced: they fail only when a first_seen
    contradicts the days on which the player is active.
    """
    before, after = _active(players, earlier), _active(players, later)
    new = sum(first_seen[player] >= later.first for player in after)
    resurrected = sum(first_seen[player] < later.first for player in after - before)
    retained, churned = len(before & after), len(before - after)
    identities = len(after) == new + retained + resurrected and len(before) == retained + churned
    return Transition(
        win=win,
        active_before=len(before),
        active_after=len(after),
        new=new,
        retained=retained,
        resurrected=resurrected,
        churned=churned,
        identities=identities,
        quick_ratio=Fraction(new + resurrected, churned) if churned else None,
    )


def _active(players: Players, window: DateRange) -> frozenset[str]:
    """The players active on at least one day of the window; a day with no rows has none."""
    return frozenset[str]().union(*(players.get(day, frozenset()) for day in window.dates()))
```

## 5. Procedure (outside plan mode; every command run for real, from `S`)

Environment for every tool call: `cd S && export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true PYTHONDONTWRITEBYTECODE=1`
and the venv first on PATH (`export PATH="$PWD/.venv/bin:$PATH"`). Never run git in the sandbox, never the whole suite, never edit a
file T31 does not own; write only under `P/status`, `P/sections`, `P/work/T31` and the four project files.

1. Restart safety: read `P/status/T31.result.json` (absent: go on; present and complete: return it) and `P/status/T31.log`
   (resume after the last milestone). Journal line format: `date -u +%FT%TZ` then one sentence, appended with `>>`.
   Milestones: started (fresh start), context read, tests written, red run saved, code written, green, mutations, section
   expanded, result written.
2. Write `tests/test_players.py` and `tests/test_lifecycle.py` from section 3 (each file ends with exactly one newline). Journal.
3. Red run: `python -m pytest tests/test_players.py tests/test_lifecycle.py -q > $A/raw.txt 2>&1` then replace the interpreter's own
   import line (`<path>/lib/python3.12/importlib/__init__.py:90:`) by `/usr/lib/python3.12/importlib/__init__.py:90:` with sed into
   `P/sections/T31.red.txt`. Expect 2 collection errors: no module `analyst_iv_diagnose.readers.players`, none named
   `analyst_iv_diagnose.lifecycle`; if the failure is anything else (a typo in a test), fix the test and run again. Journal.
4. Write the two source files from section 4. Run both test files: expect 29 passed (16 + 13); the case tests take about
   20 s once for the generator. Then `ruff format` and `ruff check` on the four files (format changes the text that the section
   quotes, so format before the section is written), and run the two test files again. Also `mypy --strict` on a private copy
   as T05 and T06 did (`P/work/T05/mypycheck` has the config; copy the modules the two files import into `P/work/T31/mypycheck/src`).
5. Extra read-only checks before the mutation run: read the players file of seeds 1 and 2 (`file_set("B", seed)`; the rule tests
   run over those seeds) with `read_players` and see that none is refused (a conflict or a duplicate there would be a generator
   fault to report); `check_contract.py P/contract/src` is not meant for the sandbox, but compare the public names of the two
   modules with the stubs by eye (`Players`, `read_players`; `METRIC`, `Transition`, `lifecycle_offered`, `transitions`).
6. Mutation campaign (section 6). Journal with the counts.
7. Section: write `P/sections/T31.tpl.md` (section 7), expand with
   `PLAN_PROJECT=analyst-iv-diagnose python3 P/tools/embed.py P/sections/T31.tpl.md > P/sections/T31.md`, then
   `python3 P/tools/check_sections.py P/sections/T31.md` (expect the 4 file blocks quoted and 0 problems; the checker also
   scans the prose for process phrases and for `contract N` cites that are not committed headings). Fix the template, not the
   expansion. Journal.
8. Write `P/status/T31.result.json` (same fields as the structured result) and return the structured result with
   `green` true only if every test passes, `ruff_clean` and `quote_check_clean` are true and the red run was seen.

## 6. Mutation campaign (work/T31/mutate.py)

Copy `P/work/T05/mutate.py` to `P/work/T31/mutate.py` and change: `WORK` to `work/T31`, `TESTS` to the two T31 files, `FILES` to
`{"R": "src/analyst_iv_diagnose/readers/players.py", "L": "src/analyst_iv_diagnose/lifecycle.py"}`, `REASONS` and `CHANGES` to
the lists below; keep `setup` (private copy of `pyproject.toml`, `src`, `tests` under `work/T31/copy`, the case files written once
into `work/T31/casefiles` and `tests/case_data.py` of the copy told to return that folder) and `run` (pytest with
`PYTHONPATH=<copy>/src`, junit XML, timeout 180 s) unchanged. Nothing in the sandbox is edited. Output
`work/T31/mutations.json`: a list of `{change, caught_by, caught}`; for a change that no test refuses, `caught_by` holds the reason.
Each `old` text must be found exactly once in the final source (adjust to the text as formatted).

Reader (`R`):

| id | change | expected catcher |
| --- | --- | --- |
| R01 | the second loop of `_check_columns` removed (an unknown column let through) | an-unknown-column |
| R02 | `if name not in header:` becomes `if False:` | no-date, no-player-id, no-first-seen |
| R03 | the two loops of `_check_columns` exchanged | a-missing-column-is-named-before-an-unknown-one |
| R04 | first loop over `_COLUMNS[:2]` | no-first-seen |
| R05 | `parse_day(text)` becomes `date.fromisoformat(text)` | a-compact-date |
| R06 | `if player in days.get(day, ()):` becomes `if False:` | a-player-listed-twice-on-one-date |
| R07 | the same test becomes `if player in first_seen:` (a player seen on any earlier day) | the small table (P1 on two days) |
| R08 | `if known != start:` becomes `if False:` | two-first-seen-for-one-player |
| R09 | `first_row[player]` becomes `line` | two-first-seen-for-one-player |
| R10 | `known.isoformat()` becomes `start.isoformat()` | two-first-seen-for-one-player |
| R11 | `_MAX_PROBLEMS = 21` | the count test |
| R12 | `_MAX_PROBLEMS = 19` | the count test |
| R13 | `start=2` becomes `start=1` | every refusal row |
| R14 | one problem told as a count (`first if found == 1 else` removed) | every single-problem row |
| R15 | `{cell or '(empty)'}` becomes `{cell}` | an-empty-date |
| R16 | columns read by position (`in_player, in_day, in_first = 0, 1, 2`) | the small table |
| R17 | `first` read from the date column | the small table and the case |
| R18 | `frozenset(ids)` becomes `ids` (plain sets) | the isinstance line of the small table |
| R19 | `days.setdefault(day, set()).add(player)` becomes `days[day] = days.get(day, frozenset()) \| {player}` (a set copied per row) | the timing test |
| R20 | `if text not in parsed:` becomes `if True:` (a date parsed again for each row) | the timing test on this machine only |
| R21 | the `first_seen` refusal removed (`if start is None: refuse(...)`) | a-first-seen-that-does-not-exist |
| R22 | the `date` refusal removed | a-day-that-does-not-exist |
| R23 | `if start is None:` becomes `elif start is None:` (two bad cells of a row counted once) | the count test |
| R24 | `problems=problems` removed | the count test |
| R25 | `first_row.setdefault(player, line)` becomes `first_row[player] = line` (names the latest row) | not observable with two rows; with three rows of one player it differs: add a three-row case only if this survives and is judged a real risk, else record it as equivalent for the tests |

Lifecycle (`L`):

| id | change | expected catcher |
| --- | --- | --- |
| L01 | `>= later.first` becomes `> later.first` | the day pair (base_new in W0), two-weeks (N2, T1) |
| L02 | `< later.first for player in after - before` becomes `<=` | the day pair (base_new) |
| L03 | `len(before & after)` becomes `len(before \| after)` | every flow row |
| L04 | `len(before - after)` becomes `len(after - before)` | every flow row |
| L05 | quick ratio counts `new` only | the day pair |
| L06 | quick ratio upside down | the day pair |
| L07 | `if churned else None` becomes `else Fraction(0)` | days-with-no-rows |
| L08 | `identities=identities` becomes `identities=True` | the broken row |
| L09 | the second identity dropped (`and len(before) == retained + churned` removed) | none: equivalent (|A| = |A and A'| + |A not in A'| for any two sets); kept because both identities are the contract's field definition |
| L10 | the first identity dropped | the broken row |
| L11 | the two transitions exchanged in the returned pair | every flow row |
| L12 | W0 read as base to current | the day pair |
| L13 | W1's earlier window read as `before` | the day pair |
| L14 | `later.first` becomes `later.last` | two-weeks (f of a 7-day window) |
| L15 | a window read by its first day only | two-weeks |
| L16 | a window read by its last day only | two-weeks |
| L17 | `players.get(day, frozenset())` becomes `players[day]` | days-with-no-rows |
| L18 | resurrected counted over `after` instead of `after - before` | the day pair |
| L19 | resurrected is `len(after - before)` (no first_seen test) | the day pair |
| L20 | new counted over `after \| before` | the broken row (z) |
| L21 | every day of the file read (`sorted(players)` for `window.dates()`) | two-weeks (O1) |
| L22 | quick ratio a float | the case day pair |
| L23 | `METRIC` text changed | survives: no test of this task pins it (pinned by tests of the computed table and the draft); record `caught: false` with that reason |
| L24 | `aggregation == "as_given"` becomes `aggregation != "mean"` (sum read as weekly distinct) | sum-on-single-days, sum-on-weeks |
| L25 | `aggregation == "as_given"` becomes `aggregation != "sum"` (mean read as weekly distinct) | mean-on-single-days, mean-on-weeks |
| L26 | the two bases exchanged | the first six offered rows |
| L27 | `headline == "retention" or` removed | retention-headline |
| L28 | `aggregation is None` removed | no-aggregation |

Then: each of the 29 rows should refuse at least one change that no other row refuses, or be cut (T05 did this: "each of
which refused only changes that other rows refuse as well"); list the cuts. Expected survivors: L09 (equivalent), L23 (the
cut pin), maybe R20 on a fast machine, maybe R25. Report the final counts from the file, never from memory.

## 7. Section template `P/sections/T31.tpl.md` (draft; numbers in angle brackets are measured when run)

Rules for the prose: no process phrase (the checker lists them: no "stub", "the sandbox", "task entry", "ground notes", "the
oracle", "final.json", "decisions.txt", "the lead", "at first", "was tuned", ...), present tense about the project, cite only
committed contract headings (2.7 and 4.8 are), no decision label A1 to G7, no scratch path.

````markdown
## Task T31 — Players reader and lifecycle flows

**Why.** A lifecycle reading says, for the players active in a window, how many are new, how many are retained from the window
before and how many came back, and how many of the players active before are not active now; it says the same for the base
window against the window before it. These are sums over sets of player ids, so they are exact only if the sets are: a day with
no rows is an empty set and not an error or the day before, a player active on several days of a window is one player, a date is
a date only in its one written form, and a player has one first day, because `first_seen` is what separates a new player from a
returning one. `readers/players.py` reads the file by column name into the players active on each day and the first day of each
player, and refuses what it cannot read cell by cell (a column missing or unknown, a date that is not an ISO date in `date` or
in `first_seen`, a player listed twice on one date, a player whose `first_seen` differs between two rows), naming the file, row,
column and cell and counting every such cell before it stops, as the breakdown reader does. `lifecycle.py` turns the sets and
the first days into the two transitions of a run, the current window against the base window (`W1`) and the base window against
the window before it (`W0`): the players active before and after, the new, retained, resurrected and churned players as exact
integers, the two identities that tie them together (reported as `identities`, never forced, false only when a first day
contradicts the days on which a player is active) and the quick ratio as an exact fraction, `None` when nobody churned.
`lifecycle_offered` says on which basis a headline can be read this way. The risk is a flow that is silently wrong: a player
first seen on the first day of the window counted as resurrected, a window read by its first day only, a float ratio, or a file
that is quietly repaired (contract 2.7 and 4.8).

**Files.**
- Create: `analyst-iv-diagnose/tests/test_players.py`, `analyst-iv-diagnose/tests/test_lifecycle.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/readers/players.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/lifecycle.py`
- Copy from slice 1: nothing (both modules are new)
- Modify: nothing

**Depends on.** T00 (the package and the guard of `tests/conftest.py`, which keeps every test of this task off the network), T01 (`tests/case_data.py`: `file_set("B")` writes the files of the case once per test process, which takes some twenty seconds, and gives the path of its `players.csv`, which the tests read and keep no copy of), T02 (`readers/table.py`: `read_table` and `Table`), T04 (`periods.py`: `parse_day`, `PeriodError`, `DateRange` and `Windows`; `header.py`: `Aggregation` and `HeadlineKind`) and T05 (`readers/breakdown.py`, whose refusals this reader words alike).

### Step 1 — write the failing tests

<the count of tests and rows, measured> ... table of the nine tests: Test | Guards | Missed without it ... (one row per test, as in the plan's section 3; for each: the figures or sentences it pins and what slips through without it)

@@FILE analyst-iv-diagnose/tests/test_players.py@@

@@FILE analyst-iv-diagnose/tests/test_lifecycle.py@@

### Step 2 — run them and watch them fail

@@CMD python -m pytest tests/test_players.py tests/test_lifecycle.py -q expect-fail@@

@@INCLUDE <P>/sections/T31.red.txt@@

Both files stop at collection because `analyst_iv_diagnose.readers.players` and `analyst_iv_diagnose.lifecycle` do not exist yet, which is the right failure, since each file imports its module at its top (the path of the interpreter's own import machinery, in the first line of each traceback, differs from machine to machine and is replaced in the quote by the usual system path).

### Step 3 — write the implementation

<prose: players.py imports InputError from slice 1, parse_day and PeriodError from T04 and Table from T02; the columns are found by name in one order that a test pins; a date cell is read by parse_day and by nothing else (Python's own reader takes 20261122) and a text is parsed once; every cell of every row is read before anything is raised so the refusal can count and keep the first twenty; one problem is told as it is, several as a count with the first; rows are numbered from 2 (the table reader drops blank rows and keeps no numbers); a player listed twice on one date and a player whose first day differs from an earlier row are refused. lifecycle.py: a window's set is the union of its days' sets, a day with no rows is empty; f is the first day of the later window; new, resurrected, retained, churned; identities; Fraction; W1 and W0 windows; lifecycle_offered as a decision on the basis the aggregation reads; METRIC is the name that the entries of the later task carry.>

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/readers/players.py@@

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/lifecycle.py@@

### Step 4 — run the tests and lint and watch them pass

@@RUN python -m pytest tests/test_players.py tests/test_lifecycle.py -q@@

@@RUN ruff check src/analyst_iv_diagnose/readers/players.py src/analyst_iv_diagnose/lifecycle.py tests/test_players.py tests/test_lifecycle.py@@

The whole suite and the linter over everything built so far, which also run the tests of the scaffold, so that a file of this task that crosses one of its boundaries (it imports Referee, numpy, scipy or yaml, assigns to an attribute of a slice 1 module, or names the lab) fails here. The output is not quoted: it changes with every task.

@@CMD python -m pytest -q && ruff check src tests@@

### Step 5, evidence (a record, not a step)

@@MUTATIONS@@
<paragraph, as in T05: the groups of changes (the columns, each date cell and the refusals, the counting and the cap, the reading by name and the frozen sets, the speed, the windows of a transition and f, each flow, the identities, the quick ratio, the two transitions, what is offered) and then the ones no test refused with their reasons (the second identity is true for any two sets; the text of METRIC is pinned by the tests of the computed table and the draft; whatever else the run shows), the rows cut for refusing nothing that another row does not, and the count of changes that only one test refuses.>

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/src/analyst_iv_diagnose/readers/players.py analyst-iv-diagnose/src/analyst_iv_diagnose/lifecycle.py analyst-iv-diagnose/tests/test_players.py analyst-iv-diagnose/tests/test_lifecycle.py &&
  git commit -m "feat(analyst-iv-diagnose): players reader and lifecycle flows"
)
```

**Limits.**
- Not built here: the players tie-out of the data checks (`run_checks` takes `players` as `object | None` and the check stays `not_checkable` until the task that reads the file for the checks), the `lifecycle` entries and their sentences (`METRIC` is the name they carry), `new_change_pct` (the change of the new players between the two transitions, withheld when the earlier one is 0), the printed form of the quick ratio, and the blockers that `lifecycle_offered` and `identities` lead to; nothing prints a flow yet, so the count of the contract's example sentences that pass does not change.
- Where the contract is silent this task took a default: a player whose `first_seen` differs between two rows is refused (contract 2.7 asks for one row per player and active day and a player has one first day; the sender fixes the file); an empty `player_id` is a player with an empty name (the tie-out of the day's count sees one more); a `first_seen` after a day on which the player is active is not refused and shows as `identities` false on the flows it touches; a day with no rows has no entry in `Players` and reads as no players; a row number is the place of the row among the rows of the table plus one; the rows and the columns may be in any order.
- Nothing here needs the network, a key or a model. `players.py` imports `InputError`, `parse_day`, `PeriodError` and `Table` and `lifecycle.py` imports `Aggregation`, `HeadlineKind`, `Basis`, `DateRange`, `Windows` and `Players`, and nothing else of slice 1. The changes of Step 5 are hand-made and not exhaustive; the speed test depends on the machine (best of three, a bound well above the measured <t> s and well below the slow readers' <t2> s).
````

## 8. Notes for later tasks (also go in the structured result)

- T32 (players tie-out, lifecycle entries): `read_players(table)` returns `(Players, first_seen)`; `Players[day]` is a
  `frozenset` of ids, a day with no rows is simply absent (use `.get(day, frozenset())`); the day's distinct count is
  `len(players[day])` and a week's is the size of the union of its days. `transitions(players, first_seen, windows)` returns
  `(W1, W0)`; call it only when `lifecycle_offered(basis, aggregation, headline)` is True (else the blocker `lifecycle_basis`);
  `identities` False is the blocker `identities_failed`, not an exception; `quick_ratio` is a `Fraction` or `None` (format with
  the contract's two-decimal form; `round(Fraction, 2)` returns a `Fraction`, so call `float` on it for the text);
  `new_change_pct` = (W1.new - W0.new) / W0.new, withheld when W0.new is 0 (601 against 965 gives -37.72 on the case);
  `METRIC` is `Active players in the window` and no test of T31 pins it, so T32's entry test must.
- `quality.run_checks(players=...)` is typed `object | None` today; T32 puts `Players` there.
- Refusal wording of the players file is the one listed in section 2 (reasons: `has no column named <name>`, `is not one of
  player_id, date, first_seen`, `is not an ISO date (2026-11-23)`, `is listed twice on the same date`, `differs from <date>, the
  first_seen of the same player in row <n>`); the writers' contract table needs the fifth row.
- The reader keeps a player id as the text of its cell, with no check on its shape.

## 9. Unverified (everything, until it is run)

Nothing in this file has been executed for real: no test collected, no red output, no green run, no ruff, no mypy, no mutation
campaign, no section expansion, no `check_sections`, no replay. Specifically open: that the final test files pass as written
(line wrapping by `ruff format`, the module-scoped fixture, the 29 collected rows); that the dropped rows and the merged count
test lose no refusal (the campaign decides); the timing margin of the speed test on a faster or busier machine; that the case
files of seeds 1 and 2 are read without refusal; that `mypy --strict` accepts `frozenset[str]().union(...)` and the unpacking of
`table.header.index` over `_COLUMNS` (use `in_player = table.header.index("player_id")` three times if it does not); that the
section text passes `check_sections`; the number of the contract's example sentences that pass (0 until a harness exists).

## 10. Structured result to return if the session ends in plan mode

`id` T31; `title` "Players reader and lifecycle flows"; `section_file` the intended `P/sections/T31.md` (does not exist);
`source_files` and `test_files` the four paths above (none exist); `collected_tests` 0; `examples_passing` 0; `red_confirmed`
false; `green` false; `ruff_clean` false; `quote_check_clean` false; `mutations` []; `cuts` the planned cuts of section 2.4
(not built); `contract_changes` the first_seen conflict refusal (planned); `deviations_from_task` plan mode forbade building,
so no file, journal line or result file was written; `notes_for_later_tasks` section 8; `unverified` section 9.
