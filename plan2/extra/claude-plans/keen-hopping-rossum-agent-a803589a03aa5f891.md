# T31 "Players reader and lifecycle flows": build plan (nothing executed yet)

Plan mode was on for the whole session, so nothing under the sandbox was written or run for real:
no test file, no source file, no journal line, no red run, no `mutations.json`, no section, no
`T31.result.json`. What was done is read-only: files read, the notes script run, one awk recount of
the case file, and two Python runs in memory (no file written) of the drafts below.

Roots used below (all exist; the sandbox is shared, touch only the T31 files):

- `P` = `/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2`
- `PROJ` = `$P/sandbox/analyst-iv-diagnose` (venv `$PROJ/.venv`, Python 3.12)

## 1. What was verified without writing anything

Reference values. The numbers of the task, an awk recount of `players.csv` (independent of the
Python), and the Python drafts agree on every line:

| Fact | Value |
| --- | --- |
| rows / distinct players / days | 116,229 / 65,207 / 21 (2026-11-09 to 2026-11-29) |
| players active on 11-15, 11-22, 11-29 | 6,017 / 5,997 / 5,201 |
| W1 (day pair 11-22 to 11-29) | before 5,997, after 5,201, new 601, retained 408, resurrected 4,192, churned 5,589, quick ratio 4793/5589 (0.86) |
| W0 (11-15 to 11-22) | before 6,017, after 5,997, new 965, retained 481, resurrected 4,551, churned 5,536, quick ratio 1379/1384 (1.00) |
| one player | `P000130`: active on 2026-11-09, first_seen 2026-04-26 |
| `new_change_pct` (T32's, not computed here) | (601 - 965) / 965 = -37.72% |

Weekly route (as_given on 2026-W48 against 2026-W47) runs too, but its values come from the draft
itself, so no test pins them; the weekly test row is a hand-made file.

Timing of the draft reader on the case file: `read_table` 0.74 s, `read_players` 0.23 s with no
date cache (so no cache is written). A variant that keeps each day's ids in a list and tests
membership by scan takes 4.24 s, so the bound in the case test is `seconds < 2` (a ninth of the
bound for the real reader, half of the slow variant).

Every message and value typed in the test drafts below was checked against the draft reader in
memory: all six refusal families give exactly the typed sentence, `error.problems` is a tuple of
20 for the 25-problem file, and the four hand-made lifecycle files give the typed flows.

## 2. Decisions to record in the result (deviations and defaults)

1. `identities` is the first identity only (`after == new + retained + resurrected`). The second,
   `before == retained + churned`, holds for any two sets (retained and churned split the earlier
   set), so no input can make it fail; the test asserts both identities on the case's numbers
   instead. The stub comment on `Transition.identities` is reworded to say so.
2. A fourth refusal in `read_players`: a player whose `first_seen` differs between rows
   (`<file>: row N, column first_seen: <cell> is not the first_seen of this player on an earlier
   row (<date>)`). The contract gives three reasons; the return type holds one date per player, so
   not refusing would mean choosing one silently (the task's own wording: "a reader that guesses").
   Add one row to the refusal table of CONTRACT.md 2.2 when building.
3. Several problems read `<file>: <N> cell(s) cannot be read; first: <problem>`, the words of the
   breakdown reader; the first 20 problems are kept on `InputError.problems`.
4. `lifecycle_offered` follows the committed contract: offered only for an additive headline, on
   (`day_vs_week_earlier`, `sum` or `mean`) or (`week_over_week`, `as_given`); never for a week over
   week mean of daily values, a retention headline, a ratio or funnel headline, or no aggregation.
   The task's behaviour line says "not offered on a week-over-week basis or a weekly distinct
   headline", which contradicts the contract (a weekly distinct headline IS offered on 7-day
   windows); the contract and the stub win.
5. `new_change_pct`, the blockers `identities_failed` and `lifecycle_basis` and every entry word
   are T32's. Nothing here prints a figure, so no example sentence of the contract is added; the
   harness count after this task (95 in the task) is not measured by this task.
6. An empty `player_id` is a player named "" (a second one on a day is refused as listed twice).
   `transitions` raises `KeyError` for a player that `first_seen` lacks; only hand-built input can.

## 3. Order of work (restart-safe; one journal line after each step)

Every shell command starts with
`export PYTEST_ADDOPTS='-p no:cacheprovider' RUFF_NO_CACHE=true; cd $PROJ`.
Journal: `echo "$(date -u +%FT%TZ) <step>" >> $P/status/T31.log`.

1. Read `$P/status/T31.result.json` (absent at the time of writing). Run
   `python3 $P/work/notes_of.py --for T31` (done once; its notes are in section 11 below).
2. Write `tests/test_players.py` and `tests/test_lifecycle.py` (section 4 and 5). Journal: `tests written`.
3. Red: `.venv/bin/python -m pytest tests/test_players.py tests/test_lifecycle.py -q 2>&1 | tee $P/sections/T31.red.txt`.
   Expected: two collection errors, `ModuleNotFoundError: No module named 'analyst_iv_diagnose.readers.players'`
   (and `.lifecycle`), exit 2. Journal: `red run saved`.
4. Write `src/analyst_iv_diagnose/readers/players.py` and `src/analyst_iv_diagnose/lifecycle.py`
   (section 6 and 7). Journal: `code written`.
5. Green: the same pytest command (32 items, about 40 s: 20 s to write the case once, 1 s to read it),
   then `.venv/bin/ruff check src/analyst_iv_diagnose/readers/players.py src/analyst_iv_diagnose/lifecycle.py tests/test_players.py tests/test_lifecycle.py`.
   Fix long lines it reports (the drafts are written to 100 columns by hand). Journal: `green`.
6. Mutations (section 8): copy the originals to `$P/work/T31/orig/`, apply one change at a time
   with Edit, run `pytest -x -q <both files>`, restore, confirm green at the end. Small-file tests
   come first in each file and the case test last, so most changes fail before the 20 s case
   write. Write `$P/work/T31/mutations.json` (`[{change, caught_by, caught}]`). Journal: `mutations`.
7. Re-read both test files for duplicates; list what was cut (CLAUDE.md: keep as little as
   possible; a test stays only if a change in section 8 is refused by it alone or it pins a
   reference value).
8. Write `$P/sections/T31.tpl.md` (section 9), then
   `PLAN_PROJECT=analyst-iv-diagnose python3 $P/tools/embed.py $P/sections/T31.tpl.md > $P/sections/T31.md`
   and `PLAN_PROJECT=analyst-iv-diagnose python3 $P/tools/check_sections.py $P/sections/T31.md`
   until 0 problems. Journal: `section expanded`.
9. Write `$P/status/T31.result.json` (section 10) and return the same object with StructuredOutput.
   Rename the chat to done only if everything above passed (CLAUDE.md).

Do not run the whole suite, do not run git in the sandbox, do not run ruff on other files.

## 4. `tests/test_players.py` (draft; small files first, the case file last)

```python
"""The players reader: the columns it needs, the dates it accepts and the rows it refuses.

Every file but the case's own is a few rows written here, so that each expected value and each
sentence is typed by hand, apart from the code. The case's file comes last: it is the one that
takes time to write.
"""

from datetime import date
from time import perf_counter

import pytest
from analyst_iv.errors import InputError

from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

NAME = "players.csv"
HEAD = "player_id,date,first_seen\n"
NOT_A_DATE = "is not an ISO date (2026-11-23)"
NOT_ONE_OF = "is not one of player_id, date, first_seen"


def read(text: str):
    return read_players(read_table(NAME, text.encode()))


def refusal(text: str) -> InputError:
    with pytest.raises(InputError) as caught:
        read(text)
    return caught.value


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(
            HEAD + "b,2026-11-23,2026-11-23\na,2026-11-23,2026-11-20\na,2026-11-22,2026-11-20\n",
            id="the order of the header",
        ),
        pytest.param(
            "first_seen,player_id,date\n"
            "2026-11-23,b,2026-11-23\n2026-11-20,a,2026-11-23\n2026-11-20,a,2026-11-22\n",
            id="another order",
        ),
    ],
)
def test_the_players_of_each_day_and_the_first_day_of_each_player(text):
    players, first_seen = read(text)

    # the rows are not in the order of the days; a player on two days is one player, and two
    # players on one day are two
    assert players == {date(2026, 11, 22): {"a"}, date(2026, 11, 23): {"a", "b"}}
    assert first_seen == {"a": date(2026, 11, 20), "b": date(2026, 11, 23)}


@pytest.mark.parametrize(
    ("text", "problem"),
    [
        pytest.param(
            "date,first_seen\n2026-11-22,2026-11-20\n",
            "has no column named player_id",
            id="no player_id",
        ),
        pytest.param(
            "player_id,first_seen\na,2026-11-20\n",
            "has no column named date",
            id="no date",
        ),
        pytest.param(
            "player_id,date\na,2026-11-22\n",
            "has no column named first_seen",
            id="no first_seen",
        ),
        pytest.param(
            "player_id,date,seen\na,2026-11-22,2026-11-20\n",
            "has no column named first_seen",
            id="a misspelled column is a missing one",
        ),
        pytest.param(
            "player_id,date,first_seen,level\na,2026-11-22,2026-11-20,3\n",
            f"row 1, column level: level {NOT_ONE_OF}",
            id="another column",
        ),
    ],
)
def test_the_columns_are_the_three_of_the_file_and_no_other(text, problem):
    assert str(refusal(text)) == f"{NAME}: {problem}"


@pytest.mark.parametrize(
    ("row", "problem"),
    [
        pytest.param(
            "a,22/11/2026,2026-11-20", f"column date: 22/11/2026 {NOT_A_DATE}", id="date"
        ),
        pytest.param(
            "a,2026-11-22,2026-02-30",
            f"column first_seen: 2026-02-30 {NOT_A_DATE}",
            id="first_seen",
        ),
        pytest.param("a,,2026-11-20", f"column date: (empty) {NOT_A_DATE}", id="an empty cell"),
    ],
)
def test_a_date_that_is_not_an_iso_date_is_refused(row, problem):
    assert str(refusal(HEAD + row + "\n")) == f"{NAME}: row 2, {problem}"


def test_a_player_listed_twice_on_one_date_is_refused():
    error = refusal(
        HEAD + "a,2026-11-22,2026-11-20\nb,2026-11-22,2026-11-22\na,2026-11-22,2026-11-20\n"
    )

    assert str(error) == f"{NAME}: row 4, column player_id: a is listed twice on the same date"


def test_a_player_whose_first_seen_changes_is_refused():
    error = refusal(HEAD + "a,2026-11-22,2026-11-20\na,2026-11-23,2026-11-21\n")

    assert str(error) == (
        f"{NAME}: row 3, column first_seen: 2026-11-21"
        " is not the first_seen of this player on an earlier row (2026-11-20)"
    )


def test_every_problem_is_counted_and_the_first_twenty_are_kept():
    # row 2 has two bad cells, row 4 lists b twice, rows 5 to 26 have a bad date: 25 problems
    text = (
        HEAD
        + "a,22/11/2026,2026-02-30\n"
        + "b,2026-11-22,2026-11-22\n"
        + "b,2026-11-22,2026-11-22\n"
        + "c,x,2026-11-20\n" * 22
    )
    first = f"{NAME}: row 2, column date: 22/11/2026 {NOT_A_DATE}"

    error = refusal(text)

    assert str(error) == f"{NAME}: 25 cell(s) cannot be read; first: {first}"
    assert error.problems[:3] == (
        first,
        f"{NAME}: row 2, column first_seen: 2026-02-30 {NOT_A_DATE}",
        f"{NAME}: row 4, column player_id: b is listed twice on the same date",
    )
    assert error.problems[3:] == tuple(
        f"{NAME}: row {line}, column date: x {NOT_A_DATE}" for line in range(5, 22)
    )


def test_the_case_players_file_is_read_whole_and_fast():
    path = file_set("B")["players"]
    table = read_table(path.name, path.read_bytes())

    started = perf_counter()
    players, first_seen = read_players(table)
    seconds = perf_counter() - started

    # 21 days of the case, one row per player and day, 65,207 players
    assert sorted(players) == [date(2026, 11, 9 + n) for n in range(21)]
    assert sum(len(ids) for ids in players.values()) == 116_229
    assert len(first_seen) == 65_207
    # the three days of the day pair, and one player read from its row
    assert [len(players[date(2026, 11, day)]) for day in (15, 22, 29)] == [6017, 5997, 5201]
    assert "P000130" in players[date(2026, 11, 9)]
    assert first_seen["P000130"] == date(2026, 4, 26)
    # reading takes a fraction of a second; a scan of a list for every row takes seconds
    assert seconds < 2
```

## 5. `tests/test_lifecycle.py` (draft)

```python
"""The lifecycle flows: who is new, retained, resurrected and churned between two windows.

The reference values are the flows of the case's day pair. The other players are a few made up
here, so that every expected number can be counted by hand. The case's file comes last.
"""

from datetime import date
from fractions import Fraction

import pytest

from analyst_iv_diagnose.lifecycle import METRIC, Transition, lifecycle_offered, transitions
from analyst_iv_diagnose.periods import build_windows, parse_period
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

OLD = date(2026, 10, 1)  # a player seen long before every window
DAY_PAIR = ("2026-11-29", "2026-11-22", "day_vs_week_earlier")  # the day a week before is 11-15
WEEKS = ("2026-W48", "2026-W47", "week_over_week")  # the week before is 11-09 to 11-15


def nov(day: int) -> date:
    return date(2026, 11, day)


def windows(current: str, base: str, basis: str):
    built = build_windows(parse_period(current), parse_period(base), basis)
    assert built is not None
    return built


def players_of(spec):
    """What the reader gives, from {player: (first_seen, the days the player is active)}."""
    active: dict[date, set[str]] = {}
    for player, (_, days) in spec.items():
        for day in days:
            active.setdefault(day, set()).add(player)
    first_seen = {player: seen for player, (seen, _) in spec.items()}
    return {day: frozenset(ids) for day, ids in active.items()}, first_seen


def flow(win, before, after, *, new, retained, resurrected, churned, ratio, identities=True):
    return Transition(
        win=win,
        active_before=before,
        active_after=after,
        new=new,
        retained=retained,
        resurrected=resurrected,
        churned=churned,
        identities=identities,
        quick_ratio=ratio,
    )


GOLDEN = {
    "r1": (OLD, (nov(15), nov(22), nov(29))),  # active on all three days: retained twice
    "r2": (OLD, (nov(15), nov(22), nov(29))),
    "r3": (OLD, (nov(15), nov(22), nov(29))),
    "c1": (OLD, (nov(15), nov(22))),  # retained into the 22nd, churned by the 29th
    "m1": (nov(22), (nov(22),)),  # first seen on the 22nd: new then, churned by the 29th
    "y1": (OLD, (nov(15),)),  # active on the 15th only: churned on the 22nd
    "y2": (OLD, (nov(15),)),
    "y3": (OLD, (nov(15),)),
    "n1": (nov(29), (nov(29),)),  # first seen on the 29th: new
    "n2": (nov(29), (nov(29),)),
    "s1": (nov(28), (nov(29),)),  # first seen the day before: resurrected, not new
}
# p says it was first seen on the 29th and was active on the 22nd: new and retained at once
INCONSISTENT = {"p": (nov(29), (nov(22), nov(29))), "q": (OLD, (nov(15), nov(22)))}
# nobody is active on the 15th and nobody leaves
QUIET = {"p": (OLD, (nov(22), nov(29)))}
# a player counts once however many days of a week it was active
WEEKLY = {
    "u": (OLD, (nov(16), nov(29))),
    "v": (OLD, (nov(16), nov(18))),
    "b1": (OLD, (nov(10), nov(17))),
    "b2": (OLD, (nov(12),)),
    "p0": (nov(18), (nov(18),)),
    "w": (nov(24), (nov(24), nov(26))),
    "z": (OLD, (nov(25),)),
}


@pytest.mark.parametrize(
    ("spec", "pair", "expected"),
    [
        pytest.param(
            GOLDEN,
            DAY_PAIR,
            (
                flow("W1", 5, 6, new=2, retained=3, resurrected=1, churned=2, ratio=Fraction(3, 2)),
                flow("W0", 7, 5, new=1, retained=4, resurrected=0, churned=3, ratio=Fraction(1, 3)),
            ),
            id="two days",
        ),
        pytest.param(
            INCONSISTENT,
            DAY_PAIR,
            (
                flow("W1", 2, 1, new=1, retained=1, resurrected=0, churned=1, ratio=Fraction(1),
                     identities=False),
                flow("W0", 1, 2, new=1, retained=1, resurrected=0, churned=0, ratio=None),
            ),
            id="a first_seen after an active day",
        ),
        pytest.param(
            QUIET,
            DAY_PAIR,
            (
                flow("W1", 1, 1, new=0, retained=1, resurrected=0, churned=0, ratio=None),
                flow("W0", 0, 1, new=0, retained=0, resurrected=1, churned=0, ratio=None),
            ),
            id="a day with nobody, and nobody leaving",
        ),
        pytest.param(
            WEEKLY,
            WEEKS,
            (
                flow("W1", 4, 3, new=1, retained=1, resurrected=1, churned=3, ratio=Fraction(2, 3)),
                flow("W0", 2, 4, new=1, retained=1, resurrected=2, churned=1, ratio=Fraction(3)),
            ),
            id="two weeks",
        ),
    ],
)
def test_the_flows_of_players_counted_by_hand(spec, pair, expected):
    assert transitions(*players_of(spec), windows(*pair)) == expected


@pytest.mark.parametrize(
    ("basis", "aggregation", "headline", "offered"),
    [
        ("day_vs_week_earlier", "sum", "additive", True),
        ("day_vs_week_earlier", "mean", "additive", True),
        ("day_vs_week_earlier", "as_given", "additive", False),
        ("day_vs_week_earlier", None, "additive", False),
        ("week_over_week", "as_given", "additive", True),
        ("week_over_week", "sum", "additive", False),
        ("week_over_week", "mean", "additive", False),
        ("week_over_week", None, "additive", False),
        ("day_vs_week_earlier", "sum", "ratio", False),
        ("day_vs_week_earlier", "sum", "funnel", False),
        ("day_vs_week_earlier", "sum", "retention", False),
        ("week_over_week", "as_given", "retention", False),
    ],
)
def test_lifecycle_is_offered_for_daily_counts_of_days_and_weekly_counts_of_weeks(
    basis, aggregation, headline, offered
):
    assert lifecycle_offered(basis, aggregation, headline) is offered


def test_the_metric_is_named_in_words():
    assert METRIC == "Active players in the window"


def test_the_flows_of_the_case_day_pair():
    path = file_set("B")["players"]
    players, first_seen = read_players(read_table(path.name, path.read_bytes()))

    w1, w0 = transitions(players, first_seen, windows(*DAY_PAIR))

    # quick ratios 0.86 and 1.00
    assert w1 == flow(
        "W1", 5997, 5201, new=601, retained=408, resurrected=4192, churned=5589,
        ratio=Fraction(4793, 5589),
    )
    assert w0 == flow(
        "W0", 6017, 5997, new=965, retained=481, resurrected=4551, churned=5536,
        ratio=Fraction(1379, 1384),
    )
    for t in (w1, w0):  # the identities and the ratio, from the counts alone
        assert t.active_after == t.new + t.retained + t.resurrected
        assert t.active_before == t.retained + t.churned
        assert t.quick_ratio * t.churned == t.new + t.resurrected
```

(The two multi-line `flow(...)` calls above are written the way ruff check accepts; if E501 or
formatting complains, wrap them one argument per line like the others. 32 items in total:
14 in `test_players.py`, 18 in `test_lifecycle.py`.)

## 6. `src/analyst_iv_diagnose/readers/players.py` (draft)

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
_NOT_A_DATE = "is not an ISO date (2026-11-23)"


def read_players(table: Table) -> tuple[Players, dict[str, date]]:
    """Read the active set per day and each player's first_seen; raises InputError.

    The columns are the three of the file and no other, read by name. A date that is not an ISO
    date, a player twice on one date and a player whose first_seen differs from one row to the
    next are refused, every problem of the file counted and the first twenty kept.
    """
    file = table.file
    for column in _COLUMNS:
        if column not in table.header:
            raise InputError(f"{file}: has no column named {column}")
    for column in table.header:
        if column not in _COLUMNS:
            known = ", ".join(_COLUMNS)
            raise InputError(f"{file}: row 1, column {column}: {column} is not one of {known}")
    player_at, day_at, seen_at = (table.header.index(column) for column in _COLUMNS)
    active: dict[date, set[str]] = {}
    first_seen: dict[str, date] = {}
    problems: list[str] = []
    found = 0
    for line, row in enumerate(table.rows, start=2):
        player, day_text, seen_text = row[player_at], row[day_at], row[seen_at]
        failures: list[tuple[str, str, str]] = []  # the column, its cell and what is wrong
        try:
            day = parse_day(day_text)
        except PeriodError:
            failures.append(("date", day_text, _NOT_A_DATE))
        else:
            ids = active.setdefault(day, set())
            if player in ids:
                failures.append(("player_id", player, "is listed twice on the same date"))
            ids.add(player)
        try:
            seen = parse_day(seen_text)
        except PeriodError:
            failures.append(("first_seen", seen_text, _NOT_A_DATE))
        else:
            earlier = first_seen.setdefault(player, seen)
            if seen != earlier:
                changed = f"is not the first_seen of this player on an earlier row ({earlier})"
                failures.append(("first_seen", seen_text, changed))
        for column, cell, reason in failures:
            found += 1
            if found <= _MAX_PROBLEMS:
                shown = cell or "(empty)"
                problems.append(f"{file}: row {line}, column {column}: {shown} {reason}")
    if found:
        first = problems[0]
        message = first if found == 1 else f"{file}: {found} cell(s) cannot be read; first: {first}"
        raise InputError(message, problems=problems)
    return {day: frozenset(ids) for day, ids in active.items()}, first_seen
```

## 7. `src/analyst_iv_diagnose/lifecycle.py` (draft)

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

# What a players file can account for: the daily count (sum or mean) on single days, and the weekly
# distinct count on whole weeks. A mean of daily values over weeks is not a count of players.
_OFFERED: Final = frozenset(
    {
        ("day_vs_week_earlier", "sum"),
        ("day_vs_week_earlier", "mean"),
        ("week_over_week", "as_given"),
    }
)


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
    identities: bool  # after = new + retained + resurrected (before = retained + churned always holds)
    quick_ratio: Fraction | None  # (new + resurrected) / churned; None when churned is 0


def lifecycle_offered(
    basis: Basis, aggregation: Aggregation | None, headline: HeadlineKind
) -> bool:
    """True when the headline, basis and aggregation allow a lifecycle reading (else a blocker)."""
    return headline == "additive" and (basis, aggregation) in _OFFERED


def transitions(
    players: Players, first_seen: dict[str, date], windows: Windows
) -> tuple[Transition, Transition]:
    """The flows of the current window (W1) and of the base window (W0)."""
    before, base, current = (
        _active(players, window) for window in (windows.before, windows.base, windows.current)
    )
    return (
        _flows("W1", base, current, windows.current.first, first_seen),
        _flows("W0", before, base, windows.base.first, first_seen),
    )


def _active(players: Players, window: DateRange) -> frozenset[str]:
    """The players active on any day of the window; a day with no rows adds nobody."""
    return frozenset().union(*(players.get(day, frozenset()) for day in window.dates()))


def _flows(
    win: Literal["W1", "W0"],
    earlier: frozenset[str],
    later: frozenset[str],
    first_day: date,
    first_seen: dict[str, date],
) -> Transition:
    """The flows from the earlier set to the later one; `first_day` is the later window's first."""
    new = sum(first_seen[player] >= first_day for player in later)
    resurrected = sum(first_seen[player] < first_day for player in later - earlier)
    retained, churned = len(earlier & later), len(earlier - later)
    return Transition(
        win=win,
        active_before=len(earlier),
        active_after=len(later),
        new=new,
        retained=retained,
        resurrected=resurrected,
        churned=churned,
        identities=len(later) == new + retained + resurrected,
        quick_ratio=Fraction(new + resurrected, churned) if churned else None,
    )
```

The `identities` comment line is 101 columns as drafted: shorten it when ruff says so.

## 8. Mutations to try (one at a time, restore after each; record every one)

Reader (`readers/players.py`), catcher in brackets:

- columns read by position (`0, 1, 2`) [players by day, "another order"]; first_seen read from the
  date column, and the date from the first_seen column [players by day]
- missing-column check dropped, extra-column check dropped, extra check before the missing one
  [columns: no player_id, another column, the misspelled one]
- row numbers from 1 or from 3 [dates]; the `(empty)` word dropped [dates, empty cell]; the date
  example in the phrase changed [dates]
- duplicate check dropped [listed twice]; duplicate taken across dates instead of per date
  [players by day]; row named is the first occurrence's [listed twice]
- first_seen check dropped [first_seen changes]
- cap 19 or 21; count stops at the cap; count of rows instead of cells; two problems of one row
  in the other order [every problem is counted]
- last row skipped [players by day, case test]
- ids of a day kept in a list and tested by scan (4.24 s in memory) [case test bound `< 2`]
- not caught, to be recorded as such: sets instead of frozensets (equal to them, nothing reads the
  difference), first_seen taken from the last row instead of the first (equal once every row
  agrees, and a file whose rows disagree is refused)

Lifecycle (`lifecycle.py`):

- new with `>`; resurrected with `<=`; resurrected counted over all of the later set; retained as
  a union; churned as later minus earlier; before and after swapped [golden row]
- first day of W0 taken from the current window; first day of W1 taken from the base window;
  W1 built from before to base; the two transitions returned in the other order [golden row]
- quick ratio without resurrected; inverted; through a float (Fraction(1, 3) differs from 1/3)
  [golden row, case test]; None replaced by 0; no guard against a zero churn [quiet row]
- window read as its last day, its first day, or its first and last days [two weeks row]
- `players[day]` where a day has no rows [quiet row]
- `identities` always True; compared with the earlier size [inconsistent row, golden row]
- second identity added to `identities` (equivalent: true of any two sets; record as not caught
  with that reason)
- `lifecycle_offered`: sum and mean swapped with as_given; week_over_week allowed for sum; None
  allowed; headline ignored; only retention refused [table of 12 rows]
- `METRIC` reworded [the metric test]

Expected: every change refused except the two recorded equivalent ones. A change that no test
refuses is a missing test or a useless line: fix it, or say why it cannot be shown.

## 9. `sections/T31.tpl.md` (draft; `<...>` marks what the run fills in)

The fence is `~~~~` here only because the template holds its own fences.

~~~~markdown
## Task T31 — Players reader and lifecycle flows

**Why.** Everything the report says about who the players of a window are rests on two small
things that are built before anything prints them. `readers/players.py` reads `player_id,date,first_seen`
(one row per player and active day) into the set of players active on each day and the first day of
each player, and refuses what it cannot read instead of choosing: a missing or another column, a date
that is not an ISO date, a player twice on one date, a player whose first day changes from one row to
the next. `lifecycle.py` takes the windows of the run and counts, for the base window against the
current one (`W1`) and the window before against the base (`W0`), the players new, retained,
resurrected and churned, with the two sizes, the identity that ties them and the quick ratio (new plus
resurrected over churned) as an exact fraction; it also says for which headline, basis and aggregation
a players file can be read at all. The risk is a count that is plausible and wrong: a player first seen
on the later window's first day taken for a returning one, a week read as its last day, a ratio that
went through a float, an identity that nothing can fail. So the first-day boundary, the union over a week,
a day with nobody and an inconsistent file are each a few players counted by hand, the case's day pair is
the reference, and a file that is not the players file is refused by name (contract 2.7 and 4.8,
design 11 and design 12 step 6).

**Files.**
- Create: `analyst-iv-diagnose/tests/test_players.py`, `analyst-iv-diagnose/tests/test_lifecycle.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/readers/players.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/lifecycle.py`
- Copy from slice 1: nothing (both modules are new)
- Modify: nothing

**Depends on.** T02 (`readers/table.py`: `read_table` and `Table`, through which every file of these tests is read), T04 (`periods.py` and `header.py`: `parse_day`, `parse_period`, `build_windows`, `DateRange`, `Windows`, `Basis`, `Aggregation` and `HeadlineKind`) and T05 (`readers/breakdown.py`, whose form of refusal this reader follows: the problems of a file counted, the first twenty kept on the error), and through them T01 (`tests/case_data.py`: `file_set("B")` writes the files of the case into a temporary folder once per test process, which takes some twenty seconds, and gives their paths) and T00 (the guard of `tests/conftest.py`, which keeps every test of this task off the network).

### Step 1 — write the failing tests

The two files hold <11> tests and <32> rows (a row is one case of a parametrized test, and a test with no parameters is one row). The case's players file (116,229 rows, 21 days, 65,207 players) is the fixture of two tests, which come last in their files; every other file is a few rows written in the test, so that each expected value and each sentence is typed by hand, apart from the code. Nothing here needs the network, a key or a model.

| Test | Guards | Missed without it |
| --- | --- | --- |
<one row per test, from the final files: players by day (2 rows: the columns in two orders), columns (5), dates (3), listed twice, first_seen changes, every problem counted (25 problems, 20 kept), the case read whole and fast, flows by hand (4), offered (12), metric, case day pair>

@@FILE analyst-iv-diagnose/tests/test_players.py@@

@@FILE analyst-iv-diagnose/tests/test_lifecycle.py@@

### Step 2 — run them and watch them fail

@@CMD python -m pytest tests/test_players.py tests/test_lifecycle.py -q expect-fail@@

@@INCLUDE <P>/sections/T31.red.txt lines=<the decisive lines>@@

Both files stop at collection because `analyst_iv_diagnose.readers.players` and `analyst_iv_diagnose.lifecycle` do not exist yet, which is the right failure, since each file imports from them at its top (the lines of the traceback that name the interpreter's own import machinery differ from machine to machine and are left out of the quote).

### Step 3 — write the implementation

`readers/players.py` reads the three columns by name in one pass over the rows and keeps nothing it has not checked: each date goes through the strict date reader of the header module, a player is added to the set of its day once, and the first day of a player is the one its first row gives, which every later row of that player must repeat. A refusal names every problem of the file, so that the sender fixes it once: the problems are counted, the first twenty kept, and one problem is told as it is. `lifecycle.py` reads a window's players as the union of the sets of its days (one day for a day pair, seven for a week, a day with no rows adds nobody) and counts a transition from two such sets and the first day of the later window: a player is `new` when first seen on or after that day, `retained` when active in both, `resurrected` when active only in the later one though first seen before that day, and `churned` when active only in the earlier one. The counts are integers and the quick ratio is a `Fraction`, or `None` when nobody churned. `identities` says that the later set is whole as new, retained and resurrected: it fails when a player's first day lies after a day it was active on in the earlier window, so that it is counted twice; the other identity, before equals retained plus churned, holds for any two sets and is not computed. `lifecycle_offered` is the table of the three pairs of basis and aggregation that a players file can account for, and only for an additive headline.

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/readers/players.py@@

@@FILE analyst-iv-diagnose/src/analyst_iv_diagnose/lifecycle.py@@

### Step 4 — run the tests and lint and watch them pass

@@RUN python -m pytest tests/test_players.py tests/test_lifecycle.py -q@@

@@RUN ruff check src/analyst_iv_diagnose/readers/players.py src/analyst_iv_diagnose/lifecycle.py tests/test_players.py tests/test_lifecycle.py@@

The whole suite and the linter over everything built so far, which also run the tests of the scaffold, so that a file of this task that crosses one of its boundaries (it imports Referee, numpy, scipy or yaml, assigns to an attribute of a slice 1 module, or names the lab) fails here. The output is not quoted: it changes with every task.

@@CMD python -m pytest -q && ruff check src tests@@

### Step 5, evidence (a record, not a step)

@@MUTATIONS@@
<about 120 words: the kinds of change, never a list. Reader: columns by position or from the wrong column, the three header refusals and their order, the row number, the empty cell, the duplicate check (dropped, across dates), the first-day check, the cap and the count (cells, not rows), a list scanned for each row. Flows: the two boundaries of the first day (on it, the day before), the sets (union, difference, swapped), the first day taken from the wrong window, the ratio (without resurrected, inverted, a float, zero for none, no guard), the window read as one of its days, a day with no rows, the identity (always true, wrong size). Offered: each pair of basis and aggregation, the headline, a missing aggregation. Then, only if something was left: the two changes no test can refuse and why (a set for a frozenset; the second identity, true of any two sets).>

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/src/analyst_iv_diagnose/readers/players.py analyst-iv-diagnose/src/analyst_iv_diagnose/lifecycle.py analyst-iv-diagnose/tests/test_players.py analyst-iv-diagnose/tests/test_lifecycle.py &&
  git commit -m "feat(analyst-iv-diagnose): the players reader and the lifecycle flows of two transitions"
)
```

**Limits.**
- Not built here: the reading of the file by the pipeline (the `players_tie_out` check, the `lifecycle` entries and their words, `new_change_pct`, the blockers for a failed identity and for a basis that is not offered, the day pair from the flags) and the retention reader; those are later tasks.
- Where the contract is silent this task took a default: a player whose first day differs from one row to another is refused (a fourth reason beside the three the contract gives, since one date per player cannot be chosen without guessing); an empty `player_id` is a player of that name, and a second one on a day is refused as listed twice; a ratio or funnel headline, or a header with no aggregation, is not offered a lifecycle reading, since only the daily count and the weekly distinct count are named; `identities` holds the first identity only, because the second is true of any two sets. `transitions` raises a `KeyError` for a player that `first_seen` lacks, which only hand-built input can give.
- The case's day pair and the case's file are the only real input; the weekly flows are tried on a hand-made file only, and a players file with one row per player (the larger-game form), or one far larger than the case's 116,229 rows, was not tried. The bound of 2 seconds on the read is a fixed number, not a property of the machine.
- None of the contract's example sentences can pass because of this task, and none of its battery rows: nothing here prints a figure.
- Nothing here needs the network, a key or a model. `readers/players.py` imports the table (T02) and the date reader (T04); `lifecycle.py` imports the header and the windows (T04) and the players of this task, and nothing else of the package or of slice 1. The changes of Step 5 are hand-made and not exhaustive.
~~~~

Lint reminders for the template: no "the stub", "the notes", "the task entry", "the oracle", "the
lead", "final.json", "the sandbox", "the writer"; cite only `contract 2.7`, `contract 4.8`,
`design 11`, `design 12` (committed headings); no `contract 2.2` for the refusal phrases (that
table is not committed: say it in words); no decisions.txt labels; no scratch path outside the
INCLUDE marker; every created file ends with exactly one newline.

## 10. Journal lines and the result file

Journal lines, in this order: `tests written`, `red run saved`, `code written`, `green`,
`mutations`, `section expanded`.

`$P/status/T31.result.json` and the StructuredOutput carry: `id` T31; `title` "Players reader and
lifecycle flows"; `section_file` `$P/sections/T31.md`; `source_files` and `test_files` as the task
lists them; `collected_tests` 32 (from `pytest --collect-only -q`); `examples_passing` (the harness
count, if the harness exists in the sandbox when this runs; the task expects 95, adding none);
`red_confirmed`, `green`, `ruff_clean`, `quote_check_clean` from the real runs; `mutations` the
content of `mutations.json`; `cuts`; `contract_changes` (the stub comment of `identities`, the fourth
refusal and the CONTRACT.md 2.2 row, if applied); `deviations_from_task` (section 2); `notes_for_later_tasks`;
`unverified`.

## 11. Notes of the finished tasks that matter here (from the notes script)

- Reuse the case through `tests/case_data.py`: `file_set("B")["players"]` is the path; the case is
  written once per pytest process (about 15 to 20 s) and the file is about 3.5 MB.
- `Table` keeps no row numbers: "row n" is index + 2, right unless a blank row comes first.
- The breakdown reader's refusal form is the model: problems per cell, first 20 on `.problems`,
  one problem told as it is, an empty cell shown as `(empty)`.
- `build_windows` returns `None` for windows that do not compare; `Windows.before` is the base
  shifted back 7 days. `earlier_windows`, `weekday_counts` are not needed here.
- T05's `WITHHOLDS` already holds the row of `players_tie_out` (every window, family `lifecycle`,
  action `fix_tracking`); T32 types `players` in `run_checks` and adds the import of
  `readers/players` there.
- From the lead: T31 to T34 keep the unused-key criterion true (`Computed.lifecycle` not None once
  the players file is read, or the Mapping says the key was not used); this is T32's wiring.
- Slice 1 may not be patched or assigned to from src or tests; fakes are passed as arguments.

## 12. Unverified until this plan is run

Everything about the built task: that the tests fail for the right reason, pass, are ruff clean,
refuse the listed changes, that the section expands and checks clean, that the whole suite and the
harness count are unchanged, and that the timing bound is stable on a loaded machine.
