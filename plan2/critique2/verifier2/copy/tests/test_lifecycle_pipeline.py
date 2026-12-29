"""The lifecycle in the pipeline: the players file, its tie-out to the breakdown, the entries of
the two transitions, what the day pair and the week pair do with them and what is printed.

The case's day pair gives the figures of the contract; each was counted again from the players
file with sets, not read from the code. The tie-out, the fit of the new players and the writer of
the entries also have small worlds written here, so that each boundary has its own answer.
"""

from __future__ import annotations

import functools
from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

import pytest

from analyst_iv_diagnose import hypotheses, tables
from analyst_iv_diagnose.cli import main
from analyst_iv_diagnose.computed_table import facts, withheld_ids
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.lifecycle import METRIC, Transition
from analyst_iv_diagnose.locations import family_of, make
from analyst_iv_diagnose.periods import build_windows, parse_period
from analyst_iv_diagnose.quality import run_checks
from analyst_iv_diagnose.readers.breakdown import TOTAL, Breakdown, Row
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import Diagnosis, render_markdown
from tests import recipes
from tests.case_data import DAY_PAIR_FLAGS, edited, file_set
from tests.rules_harness import load_rows, run
from tests.test_gate_states import DAY_PAIR, HOLIDAY
from tests.test_report import PLAYERS_UNUSED, headings, section

NEW_PLAYERS = "new players were not read"
FLOOR = "installs changed by less than the move floor"
HEADLINE = make("movement", metric="Daily active players", win="W1", seg="all", stat="change_pct")


def at(win: str, stat: str) -> str:
    return make("lifecycle", metric=METRIC, win=win, seg="all", stat=stat)


def ask(files, **windows) -> DiagnoseRequest:
    return DiagnoseRequest(
        paths=files,
        current=windows.get("current"),
        base=windows.get("base"),
        no_model=True,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )


@functools.cache
def day_pair() -> Diagnosis:
    """The case's day pair, 2026-11-29 against 2026-11-22, with the case's players file."""
    return run_diagnosis(ask(file_set("day_pair"), **DAY_PAIR_FLAGS)).diagnosis


@functools.cache
def week_pair() -> Diagnosis:
    """The case's week-over-week header (the mean of the daily values) with a players file."""
    return run_diagnosis(ask({**file_set("A"), "players": file_set("B")["players"]})).diagnosis


def lifecycle_of(diagnosis: Diagnosis) -> dict[str, str]:
    return {e.location: e.text for e in diagnosis.ledger if family_of(e.location) == "lifecycle"}


def check_of(diagnosis: Diagnosis, name: str):
    return next(c for c in diagnosis.gates.checks if c.name == name)


def codes(diagnosis: Diagnosis) -> list[str]:
    return [blocker.code for blocker in diagnosis.gates.blockers]


# ----------------------------------------------------------------------------- the entries

# Counted again from the players file with sets: the base day 2026-11-22 and the current day
# 2026-11-29 (W1), and the day a week before the base, 2026-11-15, and the base (W0). The new
# players fall by 37.72% while the churned ones barely move.
W1 = {
    "active_before": "5997", "active_after": "5201", "change": "-796",
    "new": "601", "new_previous": "965", "new_vs_previous": "-364",
    "retained": "408", "retained_previous": "481", "retained_vs_previous": "-73",
    "resurrected": "4192", "resurrected_previous": "4551", "resurrected_vs_previous": "-359",
    "churned": "5589", "churned_previous": "5536", "churned_vs_previous": "53",
    "new_change_pct": "-37.72", "quick_ratio": "0.86", "quick_ratio_previous": "1.00",
    "identities": "yes",
}  # fmt: skip
W0 = {
    "active_before": "6017", "active_after": "5997", "change": "-20",
    "new": "965", "retained": "481", "resurrected": "4551", "churned": "5536",
    "quick_ratio": "1.00", "identities": "yes",
}  # fmt: skip


def test_the_day_pair_gives_the_flows_of_both_transitions_and_the_older_has_no_previous():
    found = lifecycle_of(day_pair())

    assert found == {
        **{at("W1", stat): text for stat, text in W1.items()},
        **{at("W0", stat): text for stat, text in W0.items()},
    }


@pytest.mark.parametrize(
    ("previous_new", "churned", "stat", "text"),
    [
        pytest.param(10, 5, "new_change_pct", "-50.00", id="new-players-against-ten"),
        pytest.param(0, 5, "new_change_pct", "", id="a-change-from-no-new-players-is-withheld"),
        pytest.param(10, 0, "quick_ratio", None, id="no-quick-ratio-without-churn"),
    ],
)
def test_the_writer_puts_the_change_in_new_players_and_leaves_out_what_has_no_divisor(
    previous_new, churned, stat, text
):
    def transition(win, new, churn):
        return Transition(
            win=win, active_before=20, active_after=20, new=new, retained=10, resurrected=0,
            churned=churn, identities=True, quick_ratio=Fraction(new, churn) if churn else None,
        )  # fmt: skip

    both = (transition("W1", 5, churned), transition("W0", previous_new, 5))
    computed = replace(day_pair().computed, lifecycle=both)

    ledger = Ledger().extended(facts(computed))

    assert {e.location: e.text for e in ledger}.get(at("W1", stat)) == text
    ids = withheld_ids(ledger, computed)
    held = {e.location for e in ledger if e.id in ids and family_of(e.location) == "lifecycle"}
    assert held == ({at("W1", stat)} if text == "" else set())


# ----------------------------------------------------------------------------- the tie-out


def players_on(**names: str) -> dict[date, frozenset[str]]:
    """The players file: each day of November 2026 (`d2` is the 2nd) with the names active."""
    return {date(2026, 11, int(day[1:])): frozenset(active) for day, active in names.items()}


def counts(values: dict, *, grain: str = "day", kind: str = "additive", total: bool = True):
    rows = tuple(
        Row(
            period=period, dims=(TOTAL if total else "iOS",), value=Fraction(value),
            numerator=None, denominator=None, step=None, line=line,
        )
        for line, (period, value) in enumerate(values.items(), start=2)
    )  # fmt: skip
    return Breakdown(kind=kind, grain=grain, dimensions=("platform",), rows=rows)


D2, D3, D4 = date(2026, 11, 2), date(2026, 11, 3), date(2026, 11, 4)
WEEK = "2026-W45"  # the 2nd to the 8th of November
WEEK_OF_PLAYERS = {"d2": "a", "d3": "a", "d4": "b", "d5": "", "d6": "", "d7": "", "d8": ""}


@pytest.mark.parametrize(
    ("players", "breakdown", "state", "reason"),
    [
        pytest.param(players_on(d2="ab"), counts({D2: 2}), "passed", "", id="a-day-that-agrees"),
        pytest.param(
            players_on(d2="ab"),
            counts({D2: 3}),
            "failed",
            "2026-11-02: the players file counts 2 and the breakdown 3",
            id="a-day-that-differs",
        ),
        pytest.param(
            players_on(d2="a", d3="ab", d4="a"),
            counts({D4: 1, D3: 3, D2: 2}),
            "failed",
            "2 periods differ; first: 2026-11-02: the players file counts 1 and the breakdown 2",
            id="two-days-differ-and-the-first-is-named",
        ),
        pytest.param(
            players_on(d2="ab"),
            counts({D2: Fraction(5, 2)}),
            "failed",
            "2026-11-02: the players file counts 2 and the breakdown 2.5",
            id="a-cell-that-is-not-whole-is-written-as-a-decimal",
        ),
        pytest.param(
            players_on(d2="ab"),
            counts({D2: 2, D3: 99}),
            "passed",
            "",
            id="a-day-that-only-the-breakdown-has-is-not-compared",
        ),
        pytest.param(
            players_on(d2="ab"),
            counts({D3: 2}),
            "not_checkable",
            "the players file holds no period of the breakdown",
            id="no-day-in-both-files",
        ),
        pytest.param(
            players_on(**WEEK_OF_PLAYERS),
            counts({WEEK: 2}, grain="week"),
            "passed",
            "",
            id="a-week-counts-the-players-of-its-days-once",
        ),
        pytest.param(
            players_on(**WEEK_OF_PLAYERS),
            counts({WEEK: 3}, grain="week"),
            "failed",
            "2026-W45: the players file counts 2 and the breakdown 3",
            id="a-week-that-adds-up-its-days-differs",
        ),
        pytest.param(
            players_on(d2="a", d3="a", d4="b"),
            counts({WEEK: 2}, grain="week"),
            "not_checkable",
            "the players file holds no period of the breakdown",
            id="a-week-with-days-the-file-lacks-is-not-compared",
        ),
        pytest.param(
            None, counts({D2: 2}), "not_checkable", "no players file was given", id="no-file"
        ),
        pytest.param(
            players_on(d2="ab"), None, "not_checkable", "no breakdown was given", id="no-table"
        ),
        pytest.param(
            players_on(d2="ab"),
            counts({D2: 2}, total=False),
            "not_checkable",
            "the breakdown has no (total) row",
            id="no-total-row",
        ),
        pytest.param(
            players_on(d2="ab"),
            counts({D2: 2}, kind="ratio"),
            "not_checkable",
            "the breakdown is not a count of players",
            id="a-rate-is-not-a-count-of-players",
        ),
    ],
)
def test_the_tie_out_compares_the_periods_that_both_files_have(players, breakdown, state, reason):
    header, windows = day_pair().header, day_pair().computed.windows

    found = {c.name: c for c in run_checks(header, windows, breakdown, players=players)}
    check = found["players_tie_out"]

    assert (check.state, check.reason) == (state, reason)
    assert (check.withholds, check.action) == (
        (("lifecycle",), "fix_tracking") if state == "failed" else ((), None)
    )


def windows_of(current: str, base: str, basis: str):
    found = build_windows(parse_period(current), parse_period(base), basis)
    assert found is not None
    return found


DAYS = windows_of("2026-11-29", "2026-11-22", "day_vs_week_earlier")  # the day pair, with 11-15
WEEKS = windows_of("2026-W48", "2026-W47", "week_over_week")  # the weeks 46 to 48
D15, D22, D25, D26, D29 = (date(2026, 11, day) for day in (15, 22, 25, 26, 29))
THE_DAYS = {D15: 1, D22: 1, D29: 1}
THE_WEEKS = {"2026-W46": 1, "2026-W47": 1, "2026-W48": 1}
THREE_WEEKS = tuple(date(2026, 11, 9) + timedelta(days=n) for n in range(21))


def player_a_on(*days: date) -> dict[date, frozenset[str]]:
    return {day: frozenset("a") for day in days}


@pytest.mark.parametrize(
    ("windows", "players", "breakdown", "state", "reason"),
    [
        pytest.param(
            DAYS, player_a_on(D22, D29), counts(THE_DAYS), "failed",
            "2026-11-15: the players file has no row of this day and the breakdown counts 1",
            id="the-day-before-the-base",
        ),
        pytest.param(
            DAYS, player_a_on(D15, D29), counts(THE_DAYS), "failed",
            "2026-11-22: the players file has no row of this day and the breakdown counts 1",
            id="the-base-day",
        ),
        pytest.param(
            DAYS, player_a_on(D15, D22), counts(THE_DAYS), "failed",
            "2026-11-29: the players file has no row of this day and the breakdown counts 1",
            id="the-current-day",
        ),
        pytest.param(
            DAYS, player_a_on(D22), counts(THE_DAYS), "failed",
            "2 periods differ; first: 2026-11-15: the players file has no row of this day and the"
            " breakdown counts 1",
            id="two-days-and-the-first-is-named",
        ),
        pytest.param(
            WEEKS,
            player_a_on(*(day for day in THREE_WEEKS if day not in (D25, D26))),
            counts(THE_WEEKS, grain="week"),
            "failed",
            "2026-W48: the players file has no row of 2026-11-25 and the breakdown counts 1",
            id="a-day-of-a-week-and-the-first-is-named",
        ),
        pytest.param(
            DAYS, player_a_on(D15, D29), counts({D15: 1, D22: 0, D29: 1}), "passed", "",
            id="a-day-without-players-needs-no-row",
        ),
    ],
)  # fmt: skip
def test_the_tie_out_fails_on_a_day_of_the_windows_that_the_file_lacks(
    windows, players, breakdown, state, reason
):
    found = run_checks(day_pair().header, windows, breakdown, players=players)
    check = next(c for c in found if c.name == "players_tie_out")

    assert (check.state, check.reason) == (state, reason)
    assert (check.withholds, check.action) == (
        (("lifecycle",), "fix_tracking") if state == "failed" else ((), None)
    )


def without_one_row(text: str) -> str:
    """The players file without its first row of the last day of the current week."""
    lines = text.splitlines(keepends=True)
    index = next(n for n, line in enumerate(lines) if line.split(",")[1] == "2026-11-29")
    return "".join(lines[:index] + lines[index + 1 :])


@pytest.fixture(scope="module")
def mismatch(tmp_path_factory) -> Diagnosis:
    """The day pair with one row of the players file left out on the current day."""
    files = edited(file_set("day_pair"), "players", without_one_row, tmp_path_factory.mktemp("p"))
    return run_diagnosis(ask(files, **DAY_PAIR_FLAGS)).diagnosis


def test_a_day_that_does_not_tie_out_withholds_the_lifecycle_and_allows_fix_tracking(mismatch):
    entries = [e for e in mismatch.ledger if family_of(e.location) == "lifecycle"]
    check = check_of(mismatch, "players_tie_out")

    assert (check.state, check.reason) == (
        "failed",
        "2026-11-29: the players file counts 5200 and the breakdown 5201",
    )
    assert len(entries) == len(W1) + len(W0) and all(e.withheld for e in entries)
    assert "fix_tracking" in mismatch.gates.actions
    assert "check_failed" in codes(mismatch)
    assert not {"identities_failed", "lifecycle_basis"} & set(codes(mismatch))


def test_a_failed_check_prints_the_flows_as_withheld(mismatch):
    lines = section(render_markdown(mismatch), "Lifecycle")
    held = "withheld (check failed: players tie-out)"

    assert f"| new | {held} | {held} |" in lines


# ----------------------------------------------------------------------------- the gates


def test_the_day_pair_ties_out_and_no_event_of_it_is_open():
    diagnosis = day_pair()

    assert check_of(diagnosis, "players_tie_out").state == "passed"
    assert [(b.code, b.where) for b in diagnosis.gates.blockers] == [
        ("check_not_checkable", "partial_window"),
        ("check_not_checkable", "late_arriving_data"),
        ("check_not_checkable", "definition_or_tracking_change"),
        ("five_percent_unreachable", ""),
        ("relations_not_computed", ""),
        ("log_coverage", ""),
        ("time_of_year", ""),
    ]
    assert {g.ev: g.state for g in diagnosis.gates.events} == {
        **dict.fromkeys(("ev1", "ev2", "ev3", "ev4", "ev5"), DAY_PAIR),
        "ev6": HOLIDAY,  # the cause kind holiday is read before the day pair
    }
    assert not {family_of(e.location) for e in diagnosis.ledger} & {"relation", "candidates"}


def test_a_week_over_week_mean_with_players_ties_out_and_offers_no_lifecycle():
    diagnosis = week_pair()
    blocker = next(b for b in diagnosis.gates.blockers if b.code == "lifecycle_basis")

    assert check_of(diagnosis, "players_tie_out").state == "passed"
    assert not lifecycle_of(diagnosis)
    assert (blocker.text, blocker.clears) == (
        "lifecycle is not offered on this basis",
        "single-day windows or a weekly distinct headline",
    )
    assert "## Lifecycle" not in headings(render_markdown(diagnosis))


def test_a_players_file_that_does_not_tie_out_is_read_and_a_basis_without_lifecycle_says_so(
    tmp_path,
):
    players = edited(file_set("B"), "players", without_one_row, tmp_path)["players"]

    diagnosis = run_diagnosis(ask({**file_set("A"), "players": players})).diagnosis

    assert check_of(diagnosis, "players_tie_out").state == "failed"
    assert {"check_failed", "lifecycle_basis"} <= set(codes(diagnosis))


def first_seen_on_the_current_day(text: str) -> str:
    """The players file in which one player, active on both days of the pair, is first seen on the
    current day: the player is retained and new at once, so the flows no longer add up."""
    rows = [line.rstrip("\n").split(",") for line in text.splitlines(keepends=True)]
    seen = {day: {row[0] for row in rows if row[1] == day} for day in ("2026-11-22", "2026-11-29")}
    chosen = min(seen["2026-11-22"] & seen["2026-11-29"])
    return "".join(
        f"{chosen},{day},2026-11-29\n" if player == chosen else f"{player},{day},{first}\n"
        for player, day, first in rows
    )


def test_a_player_first_seen_after_being_active_fails_an_identity_that_a_corrected_file_clears(
    tmp_path,
):
    files = edited(file_set("day_pair"), "players", first_seen_on_the_current_day, tmp_path)

    broken = run_diagnosis(ask(files, **DAY_PAIR_FLAGS)).diagnosis

    assert lifecycle_of(broken)[at("W1", "identities")] == "no"
    assert [(b.text, b.clears) for b in broken.gates.blockers if b.code == "identities_failed"] == [
        ("a lifecycle identity fails", "a corrected players file")
    ]
    assert "identities_failed" not in codes(day_pair())


# ----------------------------------------------------------------------------- the fit


def new_players_fit(
    counts: tuple[int, int, str] | None,
    *,
    remove: bool = False,
    scope: str = "all",
    movement: str | None = None,
):
    """The fit with the new players of the current window and of the one before it put into the
    ledger, as `(new, previous, the percent printed from them)`; the day pair's own when None."""
    puts = {HEADLINE: movement}
    if counts is not None:
        new, previous, printed = counts
        puts |= {
            at("W1", "new"): str(new),
            at("W1", "new_previous"): str(previous),
            at("W1", "new_change_pct"): printed,
        }
    recipe = recipes.LedgerRecipe(
        put=tuple(
            recipes.Put(location=where, text=text)
            for where, text in puts.items()
            if text is not None
        ),
        remove=(recipes.Where(families=("lifecycle",)),) if remove else (),
    )
    diagnosis = day_pair()
    ledger = recipes.apply(diagnosis.ledger, recipe, windows=diagnosis.computed.windows)
    return ledger, hypotheses.fit(
        ledger,
        "new_players_move_with_movement",
        scope=scope,
        event=None,
        headline_kind="additive",
    )


# A fall of 2,499 players from 25,000 is -9.996%: under the floor of 10%, though printed -10.00.
@pytest.mark.parametrize(
    ("counts", "remove", "scope", "state", "unread"),
    [
        pytest.param(None, False, "all", "fits", None, id="the-sign-of-the-movement"),
        pytest.param((90, 100, "-10.00"), False, "all", "fits", None, id="at-the-move-floor"),
        pytest.param(
            (22501, 25000, "-10.00"),
            False,
            "all",
            "cannot_say",
            FLOOR,
            id="printed-as-the-floor-but-under-it",
        ),
        pytest.param(
            (110, 100, "10.00"), False, "all", "does_not_fit", None, id="the-opposite-sign"
        ),
        pytest.param(
            (9001, 10000, "-9.99"), False, "all", "cannot_say", FLOOR, id="under-the-move-floor"
        ),
        pytest.param(
            (5, 0, ""), False, "all", "cannot_say", NEW_PLAYERS, id="a-change-from-no-one"
        ),
        pytest.param(None, True, "all", "cannot_say", NEW_PLAYERS, id="no-lifecycle"),
        pytest.param(None, False, "platform=iOS", "cannot_say", NEW_PLAYERS, id="a-segment"),
    ],
)
def test_the_fit_of_new_players_reads_their_change_against_the_movement(
    counts, remove, scope, state, unread
):
    _, found = new_players_fit(counts, remove=remove, scope=scope)

    assert (found.state, found.unread) == (state, unread)


def test_a_headline_that_did_not_move_has_no_new_players_moving_with_it():
    _, found = new_players_fit(None, movement="0.00")

    assert (found.state, found.unread) == ("does_not_fit", None)


def test_the_fit_of_new_players_names_the_entries_it_read():
    ledger, found = new_players_fit(None)

    assert [ledger.get(i).location for i in found.reads] == [
        at("W1", "new_change_pct"),
        at("W1", "new"),
        at("W1", "new_previous"),
        HEADLINE,
    ]
    assert "-37.72" in found.detail


# ----------------------------------------------------------------------------- what is printed


def test_the_command_reads_the_players_and_prints_the_lifecycle_after_where(
    capsys: pytest.CaptureFixture[str], tmp_path: Path
):
    files = file_set("day_pair")
    roles = ("header", "breakdown", "changelog")
    argv = ["diagnose", *(f"--{role}={files[role]}" for role in roles)]
    argv += [f"--players={files['players']}", "--no-model", f"--out={tmp_path / 'out'}"]
    argv += ["--current", DAY_PAIR_FLAGS["current"], "--base", DAY_PAIR_FLAGS["base"]]

    status = main(argv)

    assert (status, capsys.readouterr().out) == (0, "")
    markdown = (tmp_path / "out" / "diagnosis.md").read_text(encoding="utf-8")
    found = headings(markdown)
    lines = section(markdown, "Lifecycle")
    assert found.index("## Where") < found.index("## Lifecycle") < found.index("## What coincides")
    assert lines == tables.lifecycle_table(day_pair().ledger)
    assert lines[:2] == [
        "| statistic | current against base | base against the window before it |",
        "| --- | --- | --- |",
    ]
    assert {"| new | 601 | 965 |", "| new change pct | -37.72 | n/a |"} <= set(lines)
    assert PLAYERS_UNUSED not in markdown


# ----------------------------------------------------------------------------- the words

ROWS = load_rows()
DATES = make("window", win="W1", stat="dates")


@pytest.mark.parametrize(
    ("cites", "refused"),
    [
        pytest.param([DATES], False, id="about-the-dates"),
        pytest.param([DATES, at("W1", "new")], True, id="about-the-flows"),
    ],
)
def test_a_word_of_the_lifecycle_is_refused_only_in_a_sentence_about_its_flows(cites, refused):
    row = {
        **ROWS["lifecycle:2:D19-lifecycle-pass"],
        "text": "The final reading covers 2026-11-22 and 2026-11-29.",
        "cites": cites,
    }

    found = [problem for problem in run(row) if problem.code == "D19"]

    assert bool(found) is refused
