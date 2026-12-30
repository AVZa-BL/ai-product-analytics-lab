## Task T35 — Contrast fits, the premise's retention reading and the gate states on file sets B and C

**Why.** The three fits that need the retention table or the installs still say that they were not read, so the gate of the case is as it was before the tables existed: line 6 of every event prints `retention was not read`, ev3 (a campaign whose installs the gate cannot see) is closed at condition 4, ev5 is open on the six-week table although the cohorts that start with the iOS release retain better and not worse than those before it, and the new-players blocker is raised on a case that holds the installs (contract 9.1 to 9.5, design 12, step 7). This task reads them. `rate_moves_with_movement` is read from the contrast of an event, from the rate change and the interval of a segment, or, for a ratio or a retention headline, from the rate term of a segment; `new_players_move_with_movement` from the installs of the scope; the point estimate decides, and the interval is printed beside it and only has to exclude zero for the same sign to count (contract 9.2). The six gate states of the case on file sets B (two weeks) and C (six weeks), the seven lines of ev5, the blocker that the installs clear (`new_players_not_read`) and the one that a missing contrast raises (`contrast_not_comparable`), and the premise's other metric at the first declared age (contract 4.10) are tested on the case's own files, on three seeds and on tables with a fall of retention planted in them. The risk is high because a fit decides a gate: the same reading closes ev5 on the six-week table and leaves it open on the two-week one, and a sign read the wrong way offers a product test that the data refuse or refuses one that they allow.

**Files.**
- Create: `analyst-iv-diagnose/tests/test_gate_states_retention.py`, `analyst-iv-diagnose/tests/data/rules/contrast.json`
- Modify: `analyst-iv-diagnose/src/analyst_iv_diagnose/hypotheses.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py`, `analyst-iv-diagnose/tests/test_report_sections.py`, `analyst-iv-diagnose/tests/test_gate_seeds.py`, `analyst-iv-diagnose/tests/data/rules/reasons.json`, `analyst-iv-diagnose/tests/test_gate_states.py`

**Depends on.** T27 (`hypotheses.py`, whose `fit` and `Fit` this task completes, and the gate states in `gates.py`), T29 (`verify_reasons.py` and `tests/data/rules/reasons.json`, whose row of the holdout beside a logged campaign this task rewords), T32 (the players and the lifecycle fit that the installs now precede) and T34 (the `retention`, `installs` and `contrast` entries of the run, the header with `headline: retention`, and the helpers `ask`, `headline_files` and `six_weeks_files` of `tests/test_retention_pipeline.py`). Through them: the case files of `tests/case_data.py`, the rule rows and `tests/rules_harness.py`.

### Step 1 — write the failing tests

`tests/test_gate_states_retention.py` holds 20 tests of 60 rows (a row is one case of a parametrized test, and a test with no parameters is one row) and `tests/test_gate_seeds.py`, which T29 made for set A and this task changes to try set B as well, one test of 6 rows. The fits are read from entries written by hand with the case's own figures (iOS installs -49.40%, the contrast +2.92 pp, the D1 change of iOS +1.51 pp), the states, the lines and the blockers from the runs of the case's files, and the planted causes from the case's two-week table with the retained counts scaled from one cohort day. `tests/data/rules/contrast.json` adds 21 rows to `tests/test_rules.py`: 6 Pass and 15 Fail of the contract's example sentences that need the installs or the contrast (the holdout of ev5 in free text and as a typed test, each Pass beside the Fails that change one thing of it, the investigation that cites the installs, a hypothesis with no check, the other metric of the premise). Every test runs on the synthetic case's files or on entries written by hand; none needs a network, a key or a model.

| Test | Guards | Missed without it |
| --- | --- | --- |
| `test_the_six_gate_states_of_the_case_on_the_two_week_and_the_six_week_table` (2 rows) | The six states of the events of the case on B (closed at 3, closed at 4, the campaign has no product test, closed at 3, open, the holiday has none) and on C (the same, with ev5 closed at condition 6: `rate_moves_with_movement does_not_fit`), and the events offered (ev5 on B, none on C). | ev3 closed at condition 4 for want of installs, or ev5 open on a table whose cohorts after the release retained better. |
| `test_ev5_holds_the_seven_lines_of_the_contract_and_the_final_text_says_what_still_fits` (1 row) | The ten printed lines of the gate of ev5 on B (line 5 gains the installs statement, line 6 the contrast that was not comparable, line 7 the rival that fits with its days) and, on C, the header and line 6 (`FAIL; rate_moves_with_movement does_not_fit (iOS cohorts 2026-11-19..2026-11-25: 45.57% against 42.65% in the 7 days before, +2.92 pp, 95% interval +0.60 to +5.23 pp)`) with the other lines as on B; the last line of the final text, which says when the installs first fell and not on how many days. | A line 5, 6 or 7 that is not the contract's, or a final text that repeats the gate line. |
| `test_each_event_of_the_six_week_table_reads_its_own_contrast` (1 row) | The rate fit of each event on C from the contrast of that event: ev1 and ev2 too few comparable days, ev4 (Android) not excluding zero, ev5 not fitting. | An event that reads the contrast of another, which the iOS event alone would hide. |
| `test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero` (9 rows) | An event's contrast against a fall and against a rise: the opposite sign does not fit whatever the interval, the same sign with an interval that excludes zero is `same sign, size not read`, and a bound of exactly zero on either side does not exclude it. | An interval that opens or closes a gate, or a bound at zero counted as excluding it. |
| `test_the_contrast_is_worded_with_its_cohort_days_rates_change_and_interval` (1 row) | The words of the fit (the cohort days from the start of the event, both rates, the change with its sign, the level and the two ends of the interval) and the entries it lists as read: the movement, then the change and the two ends. | A figure printed that no entry holds, or an entry read that is not listed. |
| `test_the_points_of_a_fit_are_rounded_half_up_as_the_entries_are_and_a_zero_has_no_sign` (5 rows) | The points in the words of a fit, from the six-decimal text of an entry: a tie is rounded half up (0.012250 is +1.23, and 0.020450 is +2.05, which is what the table prints for the same entry), a negative one away from zero (-1.23), and a figure that rounds to zero, or is zero, is 0.00 with no sign. | Half to even, which prints +2.04 in the words beside a table that reads 0.020450, so that a sentence that copies the words is refused by the figure check, or a -0.00 and a +0.00, which the rule of figures of the contract (3.4) forbids. |
| `test_an_event_with_no_contrast_says_why_in_the_words_of_the_contract` (5 rows) | Which phrase a missing contrast gets: no retention table, a table with no comparable days, the total, a dimension the table lacks and a crossed scope. | One phrase for the five, so that a run does not say what would clear it. |
| `test_a_segment_is_read_from_its_rate_change_and_its_retention_interval` (5 rows) | A segment with no event: its rate change at the first age against the Newcombe interval of its cell, the opposite sign not fitting, the same sign with an interval that excludes zero or contains it, a provisional cell and a segment the table lacks. | A segment read from a cell that is not yet settled, or from the wrong age. |
| `test_the_segment_of_the_case_fell_against_a_rise_of_its_retention` (1 row) | The case's own iOS entries: the DAU fell and its D1 retention rose (+1.51 pp, 97.5% interval -1.54 to +4.56 pp), so the fit does not fit. | A fit that works on entries written by hand and finds nothing in the run. |
| `test_the_total_of_the_case_is_read_from_the_change_of_its_retention_at_the_first_age` (1 row) | The case's total, for a hypothesis that names no segment and no event: the DAU fell and its D1 retention fell (-2.08 pp, 95% interval -3.92 to -0.24 pp, read from the movement of the age, which a total has and a split has not), so the fit is the same sign with its size not read. | A total that is looked for in a split that it has not, and so is never read, or read from a window or an age that is not the headline's. |
| `test_for_a_retention_headline_a_segment_is_read_from_its_rate_term_against_the_share_floor` (5 rows) | The rate term of a segment against the net change in points: the floor is inclusive (0.002000 of 0.020000) on both signs, a term under it and a missing one cannot say. | A floor that is exclusive, or a term of the wrong sign counted as the same. |
| `test_the_rate_terms_of_the_retention_headline_of_the_case` (1 row) | The retention headline of the case: iOS does not fit and Android is under the floor. | A fit that reads a split the run does not write for this headline. |
| `test_the_installs_of_the_scope_fit_when_they_moved_with_the_headline_by_the_move_floor` (8 rows) | The installs of a scope against the movement: a fall with the fall, the floor (-10.00 fits, -9.99 is under it), a rise against a fall, a fall against a rise, a rise under the floor, the total, and no installs. | A fit decided on the wrong side of the floor, or on the lifecycle when the installs are there. |
| `test_the_installs_are_worded_briefly_and_in_full_for_the_gate_line` (3 rows) | The words of the installs: the final text says when they first moved (`iOS installs -49.40%, first below the base week on 2026-11-23`), the gate line says on how many days and from when, a rise says `above`, and entries with no days give the figure only. | A rise worded as a fall, or the two wordings of the contract confused. |
| `test_the_installs_clear_the_new_players_blocker_and_each_event_without_a_contrast_has_one` (5 rows) | The blockers of five runs: with no table the new players are not read; on B each of the six events has no contrast and the installs are read; on C the four whose contrast is not written; a release of the country US, which the table has no column of, gets none; a retention headline gets none. | A blocker for what the installs answer, or none for an event whose contrast is missing. |
| `test_the_blocker_of_an_event_without_a_contrast_says_what_would_clear_it` (1 row) | The text and the clearing of the blocker of ev5, with the number of days. | A blocker that does not say what to give. |
| `test_the_premise_reads_the_change_of_the_first_declared_age` (2 rows) | With `retention.ages: 1, 7` the brief is read against D1 and agrees, with `7, 1` it is not computable. | A premise read at the last declared age. |
| `test_the_range_of_a_retention_headline_is_the_range_of_its_first_declared_age` (2 rows) | With ages 1, 2 and 2, 1 on a table that holds D2 for a shorter history, the range of the first age: beyond all of 4 earlier changes, and not to be judged with 2. | A range read from the entries of any age. |
| `test_a_cohort_step_and_a_period_step_leave_the_same_entries_and_the_same_fits` (1 row) | A fall of one segment's retention that starts with a cohort and one that starts on a day for every cohort: the same entries, and both segments read as the same sign. | A planted cause that changes the reading with the way it is planted. |
| `test_a_fall_of_retention_that_is_a_day_not_yet_over_is_no_finding` (1 row) | A last cohort day whose retained count is zero: a finding on the day it is over, `cannot_say` on the day before, with the blocker that names the cells. | A fall that is a day not yet over reported as a finding. |
| `test_a_holdout_waits_for_the_investigation_of_its_rival_on_every_seed` (6 rows) | On seeds 44, 1 and 2, with the change log and no table (set A, where the rival cannot be read) and with the two-week case (set B, where the rival is read), a holdout with no investigation before it is refused by the order rule, and one with it is not. | An order rule that holds on one seed's figures only, or on one file set only. |
| `tests/data/rules/contrast.json` (21 rows of `test_rules.py`) | The holdout of ev5 with the installs statement and the contrast phrase, the investigation that cites the installs, the premise's other metric and the refusals of a sentence that changes one thing. | Example sentences of the contract that the run cannot yet say, or a rule that stops at what the fits did not read. |

<!-- file: analyst-iv-diagnose/tests/test_gate_states_retention.py -->
```python
"""The gate of the six events with a retention table: the fits that read the retention contrast,
the segment's rate and the installs, the six states and the lines of ev5 on file sets B (two weeks)
and C (six weeks), the blockers those fits clear or raise, and the planted retention causes.

A fit is read from entries written here with the figures of the case (iOS installs -49.40%, the
contrast +2.92 pp on the six-week table), the states and the lines from the case's own run. Nothing
needs a network, a key or a model.
"""

from __future__ import annotations

import functools
import tempfile
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

import pytest

from analyst_iv_diagnose import tables
from analyst_iv_diagnose.computed_table import words_fact
from analyst_iv_diagnose.diagnose import Prepared, prepare
from analyst_iv_diagnose.gates import offered_events
from analyst_iv_diagnose.hypotheses import fit, fit_reading, fit_words
from analyst_iv_diagnose.ledger import Ledger, build_ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from tests.case_data import edited, file_set
from tests.test_log_pipeline import QUOTES
from tests.test_retention_pipeline import ask, headline_files, six_weeks_files

M = "Daily active players"
RET = "D1 retention of installs"
IOS = "platform=iOS"
SAME_SIGN = "same sign, size not read"
TOO_FEW = "the retention contrast has too few comparable cohort days"
NO_ZERO = "the retention contrast does not exclude zero"
NOT_COLUMN = "the scope is not a segment column of the retention table"
RETENTION = "retention was not read"
SHARE = "the scope's share was not read"
NEW_PLAYERS = "new players were not read"
UNDER_FLOOR = "installs changed by less than the move floor"

# ----------------------------------------------------------------------------- the case's states

SCOPE_MOVED = "closed at condition 3: the scope did not move with the net change"
NOT_BEFORE = "closed at condition 4: the event does not precede the onset within 14 days"
CAMPAIGN = "closed: the campaign has no product test (9.1)"
HOLIDAY = "closed: the cause kind holiday has no product test (9.1)"
CLOSED_AT_6 = "closed at condition 6: rate_moves_with_movement does_not_fit"
STATES = {
    "B": [SCOPE_MOVED, NOT_BEFORE, CAMPAIGN, SCOPE_MOVED, "open", HOLIDAY],
    "C": [SCOPE_MOVED, NOT_BEFORE, CAMPAIGN, SCOPE_MOVED, CLOSED_AT_6, HOLIDAY],
}
EV5_B = [
    "ev5 iOS 3.4 (release, scope platform=iOS): gate.state open; "
    "a product action only after condition 7 is met",
    "  1 pass; not checkable, to be named: partial window, late-arriving data, "
    "definition or tracking change",
    "  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within "
    "(no base_window_unusual)",
    "  3 pass; scope_moved yes: 107.5% of the net change against 71.2% of the base",
    "  4 pass; onset 2026-11-23, lag 4 days, in the window",
    "  5 sentence; 2 other events within 14 days of the onset, 1 in its scope, "
    "the log may be incomplete, the installs statement; coverage caveat printed",
    "  6 pass; segment_holds_movement same sign, size not read "
    "(predicted by any cause confined to platform=iOS);",
    f"          rate_moves_with_movement cannot_say ({TOO_FEW})",
    "  7 order; rival acquisition: new_players_move_with_movement fits (iOS installs -49.40%, "
    "below the base week on 7 of 7 days, first on 2026-11-23);",
    "          needs an investigate sentence for platform=iOS with read_source "
    "acquisition_calendar, marketing_calendar or store_listing_history earlier in the report",
]
EV5_C_HEAD = f"ev5 iOS 3.4 (release, scope platform=iOS): gate.state {CLOSED_AT_6}"
EV5_C_LINE_6 = (
    "  6 FAIL; rate_moves_with_movement does_not_fit (iOS cohorts 2026-11-19..2026-11-25: "
    "45.57% against 42.65% in the 7 days before, +2.92 pp, 95% interval +0.60 to +5.23 pp)"
)
EV5_FINAL_7 = (
    "  7 discharged by a recommendation (`gate.rival`), not by a reading: rival acquisition "
    "still fits (iOS installs -49.40%, first below the base week on 2026-11-23)"
)


def files_of(name: str) -> dict[str, Path]:
    """A (no retention table), B (two weeks), C (six weeks), D (B and a release of the country
    US, which the table has no column of) and H (the retention headline)."""
    if name == "D":
        log = "2026-11-20,,release,country=US,,US 3.6: new icon\n"
        return edited(file_set("B"), "changelog", lambda text: text + log, Path(tempfile.mkdtemp()))
    return {"C": six_weeks_files, "H": headline_files}.get(name, lambda: file_set(name))()


@functools.cache
def prepared(name: str) -> Prepared:
    return prepare(ask(files_of(name)), QUOTES)


@pytest.mark.parametrize("name", ["B", "C"])
def test_the_six_gate_states_of_the_case_on_the_two_week_and_the_six_week_table(name):
    gates = prepared(name).gates

    assert [gate.state for gate in gates.events] == STATES[name]
    assert offered_events(gates) == (("ev5",) if name == "B" else ())


def test_ev5_holds_the_seven_lines_of_the_contract_and_the_final_text_says_what_still_fits():
    on_b = tables.gate_line(prepared("B").gates, "ev5", final=False)
    on_c = tables.gate_line(prepared("C").gates, "ev5", final=False)

    assert on_b == EV5_B
    assert [on_c[0], on_c[6]] == [EV5_C_HEAD, EV5_C_LINE_6]
    assert (on_c[1:6], on_c[7:]) == (on_b[1:6], on_b[8:])
    assert tables.gate_line(prepared("B").gates, "ev5", final=True)[-1] == EV5_FINAL_7


def test_each_event_of_the_six_week_table_reads_its_own_contrast():
    fits = {
        gate.ev: (read.state, read.unread)
        for gate in prepared("C").gates.events
        for read in gate.fits
        if read.predicts == RATE
    }

    assert fits == {
        "ev1": ("cannot_say", TOO_FEW),
        "ev2": ("cannot_say", TOO_FEW),
        "ev4": ("cannot_say", NO_ZERO),
        "ev5": ("does_not_fit", None),
    }


# ----------------------------------------------------------------------------- the fits


def ledger_of(*rows: tuple[str, str]) -> Ledger:
    return build_ledger(words_fact(location, text) for location, text in rows)


def movement(change_pct: str = "-7.99") -> tuple[str, str]:
    return make("movement", metric=M, win="W1", seg="all", stat="change_pct"), change_pct


def retention_table(*segs: str) -> list[tuple[str, str]]:
    """A retention table that has rows for these segments, `all` and each of them."""
    return [
        (
            make("retention", metric=RET, win="W1", seg=seg, age="1", stat="cell_state")
            if seg == "all"
            else make("retention", metric=RET, win="W1", dim="platform", seg=seg, age="1",
                      stat="cell_state"),
            "observable",
        )
        for seg in ("all", *segs)
    ]  # fmt: skip


def contrast(change: str, low: str, high: str) -> list[tuple[str, str]]:
    stats = {
        "rate_before": "42.65", "rate_from": "45.57", "change_pp": change, "low": low,
        "high": high, "interval_level": "95.0", "days_each_side": "7",
    }  # fmt: skip
    where = {"ev": "ev5", "age": "1", "seg": IOS}
    return [
        (make("event", ev="ev5", stat="start"), "2026-11-19"),
        *((make("contrast", **where, stat=stat), text) for stat, text in stats.items()),
    ]


def read(predicts, *rows, scope=IOS, event="ev5", kind="additive"):
    return fit(ledger_of(*rows), predicts, scope=scope, event=event, headline_kind=kind)


RATE = "rate_moves_with_movement"
BASIS = [movement(), *retention_table(IOS)]
COHORTS = (
    "iOS cohorts 2026-11-19..2026-11-25: 45.57% against 42.65% in the 7 days before, "
    "+2.92 pp, 95% interval +0.60 to +5.23 pp"
)


@pytest.mark.parametrize(
    ("net", "change", "low", "high", "state", "unread"),
    [
        pytest.param("-7.99", "0.029156", "0.005974", "0.052331", "does_not_fit", None, id="up"),
        pytest.param("-7.99", "0.010000", "-0.020000", "0.040000", "does_not_fit", None,
                     id="up-the-point-estimate-decides-not-the-interval"),
        pytest.param("-7.99", "-0.030000", "-0.050000", "-0.010000", SAME_SIGN, None,
                     id="down-excluding-zero"),
        pytest.param("-7.99", "-0.030000", "-0.050000", "-0.000001", SAME_SIGN, None,
                     id="down-high-just-under-zero"),
        pytest.param("-7.99", "-0.030000", "-0.050000", "0.000000", "cannot_say", NO_ZERO,
                     id="down-high-at-zero"),
        pytest.param("-7.99", "-0.017171", "-0.042337", "0.007980", "cannot_say", NO_ZERO,
                     id="down-containing-zero"),
        pytest.param("7.99", "0.030000", "0.000001", "0.050000", SAME_SIGN, None,
                     id="rise-low-just-over-zero"),
        pytest.param("7.99", "0.030000", "0.000000", "0.050000", "cannot_say", NO_ZERO,
                     id="rise-low-at-zero"),
        pytest.param("7.99", "-0.020000", "-0.040000", "-0.010000", "does_not_fit", None,
                     id="rise-and-a-down-contrast"),
    ],
)  # fmt: skip
def test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero(
    net, change, low, high, state, unread
):
    result = read(RATE, movement(net), *retention_table(IOS), *contrast(change, low, high))

    assert (result.state, result.unread) == (state, unread)
    if unread is None:
        assert result.detail.startswith("iOS cohorts 2026-11-19..2026-11-25: ")


def test_the_contrast_is_worded_with_its_cohort_days_rates_change_and_interval():
    ledger = ledger_of(*BASIS, *contrast("0.029156", "0.005974", "0.052331"))

    result = fit(ledger, RATE, scope=IOS, event="ev5", headline_kind="additive")

    assert result.detail == COHORTS
    read = ("change_pp", "low", "high")  # the movement, then the point estimate and its interval
    assert result.reads == tuple(
        e.id
        for e in ledger
        if family_of(e.location) == "movement" or parse(e.location).keys.get("stat") in read
    )


@pytest.mark.parametrize(
    ("an_entry", "printed"),
    [
        pytest.param("0.012250", "+1.23", id="a-tie-is-rounded-up"),
        pytest.param("-0.012250", "-1.23", id="a-negative-tie-is-rounded-away-from-zero"),
        pytest.param("0.020450", "+2.05", id="a-tie-after-an-even-digit-is-rounded-up-too"),
        pytest.param("-0.000040", "0.00", id="a-figure-that-rounds-to-zero-has-no-sign"),
        pytest.param("0.000000", "0.00", id="a-zero-has-no-sign"),
    ],
)
def test_the_points_of_a_fit_are_rounded_half_up_as_the_entries_are_and_a_zero_has_no_sign(
    an_entry, printed
):
    result = read(
        RATE, movement("7.99"), *retention_table(IOS), *contrast("-0.020000", an_entry, an_entry)
    )

    assert result.state == "does_not_fit"  # the change is down against a rise: the words are read
    assert result.detail.endswith(f", -2.00 pp, 95% interval {printed} to {printed} pp")


@pytest.mark.parametrize(
    ("rows", "scope", "unread"),
    [
        pytest.param([movement()], IOS, RETENTION, id="no-retention-table"),
        pytest.param(BASIS, IOS, TOO_FEW, id="a-table-with-no-comparable-days"),
        pytest.param([movement(), *retention_table()], "all", TOO_FEW, id="the-total"),
        pytest.param(BASIS, "country=US", NOT_COLUMN, id="a-dimension-the-table-lacks"),
        pytest.param(BASIS, "platform=iOS;country=ROW", NOT_COLUMN, id="a-crossed-scope"),
    ],
)
def test_an_event_with_no_contrast_says_why_in_the_words_of_the_contract(rows, scope, unread):
    result = read(RATE, *rows, scope=scope)

    assert (result.state, result.unread, result.detail) == ("cannot_say", unread, unread)


# The segment of a hypothesis that names no event: its rate change at the age of the headline and
# the Newcombe interval of its cell, both of the retention table.
def segment_rows(change, low, high, state="observable", seg=IOS, age="1"):
    where = {"metric": RET, "win": "W1", "dim": "platform", "seg": seg, "age": age}
    return [
        movement(),
        (make("movement", metric=RET, win="W1", seg="all", age=age, stat="change_pp"), "-0.020846"),
        (make("split", **where, stat="rate_change_pp"), change),
        (make("retention", **where, stat="cell_state"), state),
        (make("retention", **where, stat="newcombe_low"), low),
        (make("retention", **where, stat="newcombe_high"), high),
        (make("retention", **where, stat="interval_level"), "97.5"),
    ]


@pytest.mark.parametrize(
    ("rows", "state", "unread"),
    [
        pytest.param(segment_rows("0.015096", "-0.015362", "0.045641"), "does_not_fit", None,
                     id="up"),
        pytest.param(segment_rows("-0.030000", "-0.050000", "-0.010000"), SAME_SIGN, None,
                     id="down-excluding-zero"),
        pytest.param(segment_rows("-0.030000", "-0.050000", "0.010000"), "cannot_say", NO_ZERO,
                     id="down-containing-zero"),
        pytest.param(segment_rows("-0.030000", "-0.050000", "-0.010000", "provisional"),
                     "cannot_say", NO_ZERO, id="a-provisional-cell"),
        pytest.param(segment_rows("-0.030000", "-0.050000", "-0.010000", seg="platform=Android"),
                     "cannot_say", NOT_COLUMN, id="a-segment-the-table-lacks"),
    ],
)  # fmt: skip
def test_a_segment_is_read_from_its_rate_change_and_its_retention_interval(rows, state, unread):
    result = read(RATE, *rows, event=None)

    assert (result.state, result.unread) == (state, unread)


def test_the_segment_of_the_case_fell_against_a_rise_of_its_retention():
    result = fit(prepared("B").ledger, RATE, scope=IOS, event=None, headline_kind="additive")

    assert (result.state, result.detail) == (
        "does_not_fit",
        "iOS D1 retention +1.51 pp, 97.5% interval -1.54 to +4.56 pp",
    )


def test_the_total_of_the_case_is_read_from_the_change_of_its_retention_at_the_first_age():
    result = fit(prepared("B").ledger, RATE, scope="all", event=None, headline_kind="additive")

    assert (result.state, result.detail) == (
        SAME_SIGN,
        "all D1 retention -2.08 pp, 95% interval -3.92 to -0.24 pp",
    )


def term_rows(term: str | None, net: str = "-0.020000"):
    where = {"metric": RET, "win": "W1", "dim": "platform", "seg": IOS, "age": "1"}
    return [
        (make("movement", metric=RET, win="W1", seg="all", age="1", stat="change_pp"), net),
        *([(make("split", **where, stat="rate_term_pp"), term)] if term else []),
    ]


@pytest.mark.parametrize(
    ("term", "state", "unread"),
    [
        pytest.param("-0.002000", SAME_SIGN, None, id="down-by-the-floor"),
        pytest.param("-0.001999", "cannot_say", SHARE, id="down-just-under-the-floor"),
        pytest.param("0.002000", "does_not_fit", None, id="up-by-the-floor"),
        pytest.param("0.001999", "cannot_say", SHARE, id="up-just-under-the-floor"),
        pytest.param(None, "cannot_say", SHARE, id="no-rate-term"),
    ],
)
def test_for_a_retention_headline_a_segment_is_read_from_its_rate_term_against_the_share_floor(
    term, state, unread
):
    result = read(RATE, *term_rows(term), event=None, kind="retention")

    assert (result.state, result.unread) == (state, unread)


def test_the_rate_terms_of_the_retention_headline_of_the_case():
    ledger = prepare(ask(headline_files()), QUOTES).ledger
    on = {"event": None, "headline_kind": "retention"}

    ios = fit(ledger, RATE, scope=IOS, **on)
    android = fit(ledger, RATE, scope="platform=Android", **on)

    assert (ios.state, android.state, android.unread) == ("does_not_fit", "cannot_say", SHARE)


def installs_rows(change, *, days=None, side="below", net="-7.99", scope=IOS):
    where = {"win": "W1", "seg": scope} | ({} if scope == "all" else {"dim": "platform"})
    rows = [movement(net), (make("installs", **where, stat="change_pct"), change)]
    if days:
        first, count = days
        rows += [
            (make("window", win="W1", stat="length_days"), "7"),
            (make("installs", **where, stat=f"first_day_{side}_base"), first),
            (make("installs", **where, stat=f"days_{side}_base"), count),
        ]
    return rows


NEW = "new_players_move_with_movement"


@pytest.mark.parametrize(
    ("rows", "state", "unread"),
    [
        pytest.param(installs_rows("-49.40"), "fits", None, id="iOS-fell-with-the-fall"),
        pytest.param(installs_rows("-10.00"), "fits", None, id="down-by-the-floor"),
        pytest.param(installs_rows("-9.99"), "cannot_say", UNDER_FLOOR, id="down-under-the-floor"),
        pytest.param(installs_rows("15.00"), "does_not_fit", None, id="up-against-a-fall"),
        pytest.param(installs_rows("4.00"), "cannot_say", UNDER_FLOOR, id="up-under-the-floor"),
        pytest.param(installs_rows("-49.40", net="7.99"), "does_not_fit", None,
                     id="down-against-a-rise"),
        pytest.param(installs_rows("-31.48", scope="all"), "fits", None, id="the-total"),
        pytest.param([movement()], "cannot_say", NEW_PLAYERS, id="no-installs"),
    ],
)  # fmt: skip
def test_the_installs_of_the_scope_fit_when_they_moved_with_the_headline_by_the_move_floor(
    rows, state, unread
):
    scope = "all" if any(parse(loc).keys.get("seg") == "all" for loc, _ in rows[1:]) else IOS
    result = read(NEW, *rows, scope=scope, event=None)

    assert (result.state, result.unread) == (state, unread)


@pytest.mark.parametrize(
    ("rows", "brief", "line"),
    [
        pytest.param(
            installs_rows("-49.40", days=("2026-11-23", "7")),
            "iOS installs -49.40%, first below the base week on 2026-11-23",
            "iOS installs -49.40%, below the base week on 7 of 7 days, first on 2026-11-23",
            id="a-fall",
        ),
        pytest.param(
            installs_rows("49.40", days=("2026-11-23", "7"), side="above", net="7.99"),
            "iOS installs +49.40%, first above the base week on 2026-11-23",
            "iOS installs +49.40%, above the base week on 7 of 7 days, first on 2026-11-23",
            id="a-rise",
        ),
        pytest.param(
            installs_rows("-49.40"), "iOS installs -49.40%", "iOS installs -49.40%", id="no-days"
        ),
    ],
)
def test_the_installs_are_worded_briefly_and_in_full_for_the_gate_line(rows, brief, line):
    result = read(NEW, *rows, event=None)

    assert (fit_reading(result), fit_words(result)) == (f"fits ({brief})", f"{NEW} fits ({line})")


# ----------------------------------------------------------------------------- the blockers


def blockers(name: str, code: str) -> list[str]:
    gates = prepared(name).gates
    return [blocker.where for blocker in gates.blockers if blocker.code == code]


@pytest.mark.parametrize(
    ("name", "unread", "no_contrast"),
    [
        pytest.param("A", [""], [], id="no-retention-table"),
        pytest.param("B", [], ["ev1", "ev2", "ev3", "ev4", "ev5", "ev6"], id="two-weeks"),
        pytest.param("C", [], ["ev1", "ev2", "ev3", "ev6"], id="six-weeks"),
        pytest.param(
            "D", [""], ["ev1", "ev2", "ev3", "ev4", "ev5", "ev6"], id="a-scope-with-no-column"
        ),
        pytest.param("H", [], [], id="a-retention-headline"),
    ],
)
def test_the_installs_clear_the_new_players_blocker_and_each_event_without_a_contrast_has_one(
    name, unread, no_contrast
):
    assert blockers(name, "new_players_not_read") == unread
    assert blockers(name, "contrast_not_comparable") == no_contrast


def test_the_blocker_of_an_event_without_a_contrast_says_what_would_clear_it():
    (found,) = (
        b
        for b in prepared("B").gates.blockers
        if b.code == "contrast_not_comparable" and b.where == "ev5"
    )

    assert found.text == (
        "ev5 has no retention contrast: fewer than 7 comparable cohort days a side"
    )
    assert found.clears == (
        "retention cohorts for 7 days before and 7 days from the event's start, whole weeks"
    )


# ----------------------------------------------------------------------------- the declared age

AGREES = "yes: the brief says down; the computed change in D1 retention of installs is negative"


def with_header(files: dict[str, Path], *swaps: tuple[str, str]) -> dict[str, Path]:
    def swapped(text: str) -> str:
        for old, new in swaps:
            text = text.replace(old, new)
        return text

    return edited(files, "header", swapped, Path(tempfile.mkdtemp()))


@pytest.mark.parametrize(
    ("ages", "text"),
    [
        pytest.param("1, 7", AGREES, id="the-first-is-computed-and-the-last-is-not-yet-observable"),
        pytest.param("7, 1", "not_computable", id="the-first-is-not-yet-observable"),
    ],
)
def test_the_premise_reads_the_change_of_the_first_declared_age(ages, text):
    files = with_header(file_set("B"), ("retention.ages: 1", f"retention.ages: {ages}"))

    premise = {
        parse(e.location).keys["stat"]: e.text
        for e in prepare(ask(files), QUOTES).ledger
        if family_of(e.location) == "premise"
    }

    assert premise["other_metric_agrees"] == text


def with_age_2(text: str) -> str:
    """The six-week table with D2 from 2026-11-02 on, half of D1 and the same for each cohort day:
    the range of D2 has two earlier changes where that of D1 has four."""
    rows = [line.split(",") for line in text.splitlines()[1:]]
    added = []
    for ios, android, total in zip(rows[0::3], rows[1::3], rows[2::3], strict=True):
        if ios[0] < "2026-11-02":
            continue
        kept = {"iOS": int(ios[5]) // 2, "Android": int(android[5]) // 2}
        kept["all"] = kept["iOS"] + kept["Android"]
        added += [[*r[:2], "2", r[3], r[4], str(kept[r[6]]), r[6]] for r in (ios, android, total)]
    return "\n".join([text.rstrip("\n"), *(",".join(row) for row in added)]) + "\n"


@pytest.mark.parametrize(
    ("ages", "position", "n"),
    [
        pytest.param("1, 2", "beyond_all", 4, id="age-1-first"),
        pytest.param("2, 1", "cannot_be_judged", 2, id="age-2-first"),
    ],
)
def test_the_range_of_a_retention_headline_is_the_range_of_its_first_declared_age(
    ages, position, n
):
    longer = edited(six_weeks_files(), "retention", with_age_2, Path(tempfile.mkdtemp()))
    files = with_header(
        headline_files(longer),
        ("retention.ages: 1", f"retention.ages: {ages}"),
        ("as_of: 2026-12-01", "as_of: 2026-12-02"),  # D2 of the last cohort day is observable
    )

    view = prepare(ask(files), QUOTES).gates.range

    assert (view.position, view.n) == (position, n)


# ----------------------------------------------------------------------------- planted causes


def stepped(text: str, factor) -> str:
    """The case's table with each segment's retained scaled by `factor(cohort_day, age)` and the
    rows of `all` made the sum of their segments again; a cell with no count stays without."""
    head, *body = text.splitlines()
    rows = [line.split(",") for line in body]
    out = [head]
    for ios, android, total in zip(rows[0::3], rows[1::3], rows[2::3], strict=True):
        scale = factor(date.fromisoformat(ios[0]), int(ios[2]))
        kept = {r[6]: int(int(r[5]) * scale) if r[5] else None for r in (ios, android)}
        kept["all"] = None if None in kept.values() else kept["iOS"] + kept["Android"]
        out += [
            ",".join([*r[:5], "" if kept[r[6]] is None else str(kept[r[6]]), r[6]])
            for r in (ios, android, total)
        ]
    return "\n".join(out) + "\n"


STEP = date(2026, 11, 23)
COHORT_STEP = lambda day, age: Fraction(4, 5) if day >= STEP else 1  # noqa: E731
# the returns of 2026-11-24 on: D1 of the cohorts from the 23rd, D7 of those from the 17th on
PERIOD_STEP = lambda day, age: (  # noqa: E731
    Fraction(4, 5) if day + timedelta(days=age) > STEP else 1
)


def world(factor, *swaps: tuple[str, str]) -> Prepared:
    files = edited(
        file_set("B"), "retention", lambda text: stepped(text, factor), Path(tempfile.mkdtemp())
    )
    return prepare(ask(with_header(files, *swaps)), QUOTES)


def segments(run: Prepared) -> list[str]:
    on = {"event": None, "headline_kind": "additive"}
    return [fit(run.ledger, RATE, scope=f"platform={v}", **on).state for v in ("iOS", "Android")]


def test_a_cohort_step_and_a_period_step_leave_the_same_entries_and_the_same_fits():
    by_cohort, by_period = world(COHORT_STEP), world(PERIOD_STEP)

    assert [(e.location, e.text) for e in by_cohort.ledger] == [
        (e.location, e.text) for e in by_period.ledger
    ]
    assert segments(by_cohort) == [SAME_SIGN, SAME_SIGN]


def test_a_fall_of_retention_that_is_a_day_not_yet_over_is_no_finding():
    unfinished = lambda day, age: 0 if day == date(2026, 11, 29) else 1  # noqa: E731
    dated = ("as_of: 2026-12-01", "as_of: 2026-11-30")

    settled, early = world(unfinished), world(unfinished, dated)

    assert segments(settled) == [SAME_SIGN, SAME_SIGN]  # the same counts, with the day counted over
    assert segments(early) == ["cannot_say", "cannot_say"]
    assert [b.code for b in early.gates.blockers if b.code == "cells_not_observable"]
```

The test of the order rule that T29 made is changed, and not twinned: its one body takes the file set, the rules file and the fixture as parameters, so that the two-week case (set B, with `contrast.json`) is tried on the same three seeds as the change log (set A, with `reasons.json`). It is quoted whole.

<!-- file: analyst-iv-diagnose/tests/test_gate_seeds.py -->
```python
"""The order rule of a product action is a property of the draft, not a reading of the data.

On three seeds of the case's files the gate of the iOS release is open and its rival, the
acquisition of new players, is not a fit that clears it: with the change log and no retention table
(set A) it cannot be read, and with the two-week table (set B) the installs fell with the movement,
so the rival fits. In both a holdout of that release is refused until an `investigate` sentence that
reads a source of the rival stands in the report, and the same action passes the rule with it. The
seeds change every figure of the data and none of this, so only the rule of the order is asserted,
never a figure, a count or a state that a seed could move (a gate that closed would refuse the
first holdout for another reason and fail the line above it).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from tests import recipes, rules_harness
from tests.case_data import file_set

SEEDS = (44, 1, 2)
RULES = Path(__file__).parent / "data" / "rules"


def order_problems(row: dict[str, Any]) -> list[str]:
    found = [f"{problem.code} {problem.message}" for problem in rules_harness.run(row)]
    return [line for line in found if line.startswith("D16 condition 7")]


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize(
    ("role_set", "rules", "fixture"),
    [
        pytest.param("A", "reasons.json", "noretention", id="without-the-table"),
        pytest.param("B", "contrast.json", "case", id="with-the-table"),
    ],
)
def test_a_holdout_waits_for_the_investigation_of_its_rival_on_every_seed(
    role_set: str, rules: str, fixture: str, seed: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    rows = json.loads((RULES / rules).read_text())
    holdout = next(
        row for row in rows if row["id"] == "D16-order" and row["ok"] and row["fixture"] == fixture
    )
    made = rules_harness._run(recipes.Data(files=file_set(role_set, seed)))
    monkeypatch.setattr(rules_harness, "fixture", lambda name: made)

    assert order_problems({**holdout, "prior": []}) != []
    assert order_problems(holdout) == []
```

<!-- file: analyst-iv-diagnose/tests/data/rules/contrast.json -->
```json
[
  {
    "id": "D18",
    "ok": true,
    "why": "",
    "section": "premise",
    "kind": "describes",
    "text": "The brief says \"D1 retention also looks down\"; the computed change in D1 retention of installs is -2.08 pp, which agrees with the brief's direction.",
    "cites": [
      "paragraph 2",
      "premise|stat=\"other_metric_agrees\"",
      "movement|metric=\"D1 retention of installs\"|win=\"W1\"|seg=\"all\"|age=\"1\"|stat=\"change_pp\"",
      "retention|metric=\"D1 retention of installs\"|win=\"W1\"|seg=\"all\"|age=\"1\"|stat=\"definition\""
    ],
    "metric": "D1 retention of installs",
    "windows": "W1",
    "segment": "all",
    "event": "none",
    "age": "1",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D15",
    "ok": false,
    "why": "D15 a hypothesis needs a check",
    "section": "reasons",
    "kind": "hypothesis",
    "text": "Fewer new iOS players is one hypothesis for the iOS fall of -12.07%.",
    "cites": [
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "none",
    "age": "none",
    "cause_kind": "acquisition",
    "predicts": "new_players_move_with_movement",
    "check": "none",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D16",
    "ok": true,
    "why": "",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Read the acquisition calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%.",
    "cites": [
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "none",
    "age": "none",
    "cause_kind": "acquisition",
    "predicts": "new_players_move_with_movement",
    "check": "read_source acquisition_calendar",
    "action": "investigate",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D16",
    "ok": true,
    "why": "",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Read the marketing calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%.",
    "cites": [
      "event|ev=\"ev7\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev7\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev7",
    "age": "none",
    "cause_kind": "campaign",
    "predicts": "new_players_move_with_movement",
    "check": "read_source marketing_calendar",
    "action": "investigate",
    "expect": null,
    "fixture": "campaign_logged",
    "others": null,
    "prior": []
  },
  {
    "id": "D16-free",
    "ok": true,
    "why": "",
    "section": "recommendations",
    "kind": "acts",
    "text": "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 precedes the onset of iOS by 4 days; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": true,
    "why": "",
    "section": "recommendations",
    "kind": "acts",
    "text": "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 precedes the onset of iOS by 4 days; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change, players tie-out and parts sum to total could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "lean",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": false,
    "why": "D16 condition 6",
    "section": "recommendations",
    "kind": "acts",
    "text": "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 precedes the onset of iOS by 4 days; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "retention6w",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": false,
    "why": "D1 too many cites",
    "section": "recommendations",
    "kind": "acts",
    "text": "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 precedes the onset of iOS by 4 days; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change, players tie-out and parts sum to total could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "check|name=\"partial_window\"|stat=\"state\"",
      "check|name=\"late_arriving_data\"|stat=\"state\"",
      "check|name=\"definition_or_tracking_change\"|stat=\"state\"",
      "check|name=\"players_tie_out\"|stat=\"state\"",
      "check|name=\"parts_sum_to_total\"|stat=\"state\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "lean",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": false,
    "why": "D16 condition 7",
    "section": "recommendations",
    "kind": "acts",
    "text": "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 precedes the onset of iOS by 4 days; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D16-free",
    "ok": false,
    "why": "D14 causal",
    "section": "recommendations",
    "kind": "acts",
    "text": "Revert iOS 3.4 because the tutorial caused the iOS fall from 10% of new iOS players; iOS 3.4 precedes the onset of iOS by 4 days; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": false,
    "why": "D16 free text: relative or purpose marker",
    "section": "recommendations",
    "kind": "acts",
    "text": "Roll back iOS 3.4 for iOS players to undo the iOS fall; iOS 3.4 precedes the onset of iOS by 4 days; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": false,
    "why": "D16 free text",
    "section": "recommendations",
    "kind": "acts",
    "text": "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 shipped as the iOS fall began; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": false,
    "why": "D16 condition 5",
    "section": "recommendations",
    "kind": "acts",
    "text": "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 precedes the onset of iOS by 4 days; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": false,
    "why": "D13 singling-out word",
    "section": "recommendations",
    "kind": "acts",
    "text": "Hold back the lone listed release iOS 3.4 from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 precedes the onset of iOS by 4 days; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-order",
    "ok": true,
    "why": "",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "case",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-order",
    "ok": false,
    "why": "D16 condition 7",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D16-order",
    "ok": false,
    "why": "D16 installs statement",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "case",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-campaigns",
    "ok": false,
    "why": "D16 condition 7",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 3, 2 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "campaign_logged",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-campaigns",
    "ok": false,
    "why": "D16 the campaign has no product test",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a pause of iOS paid acquisition pause and read the move within 14 days; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 3, 2 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\"",
      "event|ev=\"ev7\"|stat=\"description\"",
      "gate|ev=\"ev7\"|stat=\"state\"",
      "gate|ev=\"ev7\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev7\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev7\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"within_days\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev7",
    "age": "none",
    "cause_kind": "campaign",
    "predicts": "new_players_move_with_movement",
    "check": "pause",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "inside_range",
      "within_days": "14",
      "share_percent": "none",
      "duration_weeks": "none"
    },
    "fixture": "campaign_logged",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ],
      [
        "investigate",
        "campaign",
        "read_source marketing_calendar",
        "platform=iOS"
      ],
      [
        "investigate",
        "release_content",
        "read_source release_notes",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-closed",
    "ok": false,
    "why": "D16 condition 6",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "retention6w",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-support",
    "ok": false,
    "why": "D16 expect figure",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 20% of new iOS players for 2 weeks; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "case",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  }
]
```

One row of an earlier task's rule data changes first, because the case now holds what it said it did not. The row of `reasons.json` that passes a holdout of ev5 beside a logged campaign wrote `retention was not read` and no installs statement, which a run no longer says; it takes the words of the contract's example in their place (and `contrast.json` does not repeat that example), so it fails until the fits are read, which is why the next step selects it with `reasons:14`. It is quoted whole.

<!-- file: analyst-iv-diagnose/tests/data/rules/reasons.json -->
```json
[
  {
    "id": "D15",
    "ok": true,
    "why": "",
    "section": "reasons",
    "kind": "hypothesis",
    "text": "A change in the iOS 3.4 tutorial is one hypothesis for the iOS fall of -12.07%.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\"",
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "read_source release_notes",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D15",
    "ok": true,
    "why": "",
    "section": "reasons",
    "kind": "hypothesis",
    "text": "A change in the iOS 3.4 SDK is one hypothesis for the iOS fall of -12.07%.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\"",
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "instrumentation",
    "predicts": "none",
    "check": "instrumentation_audit sdk_changelog",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D15",
    "ok": false,
    "why": "D15 instrumentation needs",
    "section": "reasons",
    "kind": "hypothesis",
    "text": "A change in the Android 3.1 SDK is one hypothesis for the Android rise of 2.08%.",
    "cites": [
      "event|ev=\"ev1\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=Android\"|ev=\"ev1\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\"",
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=Android\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=Android",
    "event": "ev1",
    "age": "none",
    "cause_kind": "instrumentation",
    "predicts": "none",
    "check": "instrumentation_audit sdk_changelog",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D15",
    "ok": false,
    "why": "D15 product check in reasons",
    "section": "reasons",
    "kind": "hypothesis",
    "text": "A change in the iOS 3.4 tutorial is one hypothesis for the iOS fall of -12.07%.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"in_window\"",
      "coverage|stat=\"caveat\"",
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D15",
    "ok": false,
    "why": "D13 the event's relation is not cited",
    "section": "reasons",
    "kind": "hypothesis",
    "text": "A change in the iOS 3.4 tutorial is one hypothesis for the iOS fall of -12.07%.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "coverage|stat=\"caveat\"",
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "read_source release_notes",
    "action": "none",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  },
  {
    "id": "D16-order",
    "ok": true,
    "why": "",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16",
    "ok": false,
    "why": "D16 the event's gate entry is not cited",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-order",
    "ok": false,
    "why": "D16 condition 7",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": []
  },
  {
    "id": "D16-order",
    "ok": false,
    "why": "D16 condition 7",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "split_by platform",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-order",
    "ok": false,
    "why": "D16 condition 7",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=Android"
      ]
    ]
  },
  {
    "id": "D16-order",
    "ok": false,
    "why": "D16 condition 7",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS",
        "dropped"
      ]
    ]
  },
  {
    "id": "D16-order",
    "ok": false,
    "why": "D16 condition 7",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source release_notes",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-order",
    "ok": false,
    "why": "D16 condition 7",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "campaign",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-campaigns",
    "ok": true,
    "why": "",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23; other listed events within 14 days of the onset: 3, 2 of them in its scope; the log may be incomplete; partial window, late-arriving data and definition or tracking change could not be checked, and the retention contrast has too few comparable cohort days.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"change_pct\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"days_below_base\"",
      "installs|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"first_day_below_base\"",
      "window|win=\"W1\"|stat=\"length_days\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "campaign_logged",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ],
      [
        "investigate",
        "campaign",
        "read_source marketing_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-campaigns",
    "ok": false,
    "why": "D16 condition 7",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 3, 2 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "campaign_logged",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-support",
    "ok": false,
    "why": "D16 expect figure",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 20% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16",
    "ok": false,
    "why": "D16 condition 5",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16",
    "ok": false,
    "why": "D16 condition 6",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.4 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-closed",
    "ok": false,
    "why": "D16 condition 4",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a holdout of iOS 3.2 for 10% of new iOS players for 2 weeks; other listed events within 14 days of the onset: 3, 2 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev2\"|stat=\"description\"",
      "gate|ev=\"ev2\"|stat=\"state\"",
      "gate|ev=\"ev2\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev2\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev2\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev2",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "segment_holds_movement",
    "check": "holdout",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "none",
      "share_percent": "10",
      "duration_weeks": "2"
    },
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-campaigns",
    "ok": false,
    "why": "D16 the campaign has no product test",
    "section": "recommendations",
    "kind": "hypothesis",
    "text": "Run a pause of iOS paid acquisition pause and read the move within 14 days; other listed events within 14 days of the onset: 3, 2 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and new players were not read.",
    "cites": [
      "event|ev=\"ev7\"|stat=\"description\"",
      "gate|ev=\"ev7\"|stat=\"state\"",
      "gate|ev=\"ev7\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev7\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev7\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"within_days\"|stat=\"list\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev7",
    "age": "none",
    "cause_kind": "campaign",
    "predicts": "new_players_move_with_movement",
    "check": "pause",
    "action": "run_check",
    "expect": {
      "metric": "Daily active players",
      "segment": "platform=iOS",
      "relation": "none",
      "within_days": "14",
      "share_percent": "none",
      "duration_weeks": "none"
    },
    "fixture": "campaign_logged",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ],
      [
        "investigate",
        "campaign",
        "read_source marketing_calendar",
        "platform=iOS"
      ],
      [
        "investigate",
        "release_content",
        "read_source release_notes",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": true,
    "why": "",
    "section": "recommendations",
    "kind": "acts",
    "text": "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 precedes the onset of iOS by 4 days; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": false,
    "why": "D16 free text",
    "section": "recommendations",
    "kind": "acts",
    "text": "Hold back the iOS 3.4 tutorial from 10% of new iOS players for 2 weeks and compare daily active players with the exposed group; iOS 3.4 shipped as the iOS fall began; other listed events within 14 days of the onset: 2, 1 of them in its scope; the log may be incomplete; partial window, late-arriving data, definition or tracking change and players tie-out could not be checked, and retention was not read.",
    "cites": [
      "event|ev=\"ev5\"|stat=\"description\"",
      "gate|ev=\"ev5\"|stat=\"state\"",
      "gate|ev=\"ev5\"|stat=\"unread\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"overlaps_in_scope\"",
      "parameters|name=\"L\"|stat=\"value\"",
      "coverage|stat=\"caveat\"",
      "parameters|name=\"share_percent\"|stat=\"list\"",
      "parameters|name=\"duration_weeks\"|stat=\"list\"",
      "relation|metric=\"Daily active players\"|win=\"W1\"|seg=\"platform=iOS\"|ev=\"ev5\"|stat=\"lag_start\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "release_content",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "noretention",
    "others": null,
    "prior": [
      [
        "investigate",
        "acquisition",
        "read_source acquisition_calendar",
        "platform=iOS"
      ]
    ]
  },
  {
    "id": "D16-free",
    "ok": false,
    "why": "D16 free-text action is kind acts",
    "section": "recommendations",
    "kind": "describes",
    "text": "Pull iOS 3.4.",
    "cites": [
      "split|metric=\"Daily active players\"|win=\"W1\"|dim=\"platform\"|seg=\"platform=iOS\"|stat=\"own_change_pct\""
    ],
    "metric": "Daily active players",
    "windows": "W1",
    "segment": "platform=iOS",
    "event": "ev5",
    "age": "none",
    "cause_kind": "none",
    "predicts": "none",
    "check": "none",
    "action": "product_action",
    "expect": null,
    "fixture": "case",
    "others": null,
    "prior": []
  }
]
```

### Step 2 — run them and watch them fail

```bash
# expect: fail
python -m pytest tests/test_gate_states_retention.py tests/test_gate_seeds.py tests/test_rules.py -k "retention or contrast or reasons:14 or seeds" -q --tb=line
```

```text
=========================== short test summary info ============================
FAILED tests/test_gate_states_retention.py::test_the_six_gate_states_of_the_case_on_the_two_week_and_the_six_week_table[B]
FAILED tests/test_gate_states_retention.py::test_the_six_gate_states_of_the_case_on_the_two_week_and_the_six_week_table[C]
FAILED tests/test_gate_states_retention.py::test_ev5_holds_the_seven_lines_of_the_contract_and_the_final_text_says_what_still_fits
FAILED tests/test_gate_states_retention.py::test_each_event_of_the_six_week_table_reads_its_own_contrast
FAILED tests/test_gate_states_retention.py::test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero[up]
FAILED tests/test_gate_states_retention.py::test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero[up-the-point-estimate-decides-not-the-interval]
FAILED tests/test_gate_states_retention.py::test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero[down-excluding-zero]
FAILED tests/test_gate_states_retention.py::test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero[down-high-just-under-zero]
FAILED tests/test_gate_states_retention.py::test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero[down-high-at-zero]
FAILED tests/test_gate_states_retention.py::test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero[down-containing-zero]
FAILED tests/test_gate_states_retention.py::test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero[rise-low-just-over-zero]
FAILED tests/test_gate_states_retention.py::test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero[rise-low-at-zero]
FAILED tests/test_gate_states_retention.py::test_the_point_estimate_of_the_contrast_decides_and_the_interval_only_has_to_exclude_zero[rise-and-a-down-contrast]
FAILED tests/test_gate_states_retention.py::test_the_contrast_is_worded_with_its_cohort_days_rates_change_and_interval
FAILED tests/test_gate_states_retention.py::test_the_points_of_a_fit_are_rounded_half_up_as_the_entries_are_and_a_zero_has_no_sign[a-tie-is-rounded-up]
FAILED tests/test_gate_states_retention.py::test_the_points_of_a_fit_are_rounded_half_up_as_the_entries_are_and_a_zero_has_no_sign[a-negative-tie-is-rounded-away-from-zero]
FAILED tests/test_gate_states_retention.py::test_the_points_of_a_fit_are_rounded_half_up_as_the_entries_are_and_a_zero_has_no_sign[a-tie-after-an-even-digit-is-rounded-up-too]
FAILED tests/test_gate_states_retention.py::test_the_points_of_a_fit_are_rounded_half_up_as_the_entries_are_and_a_zero_has_no_sign[a-figure-that-rounds-to-zero-has-no-sign]
FAILED tests/test_gate_states_retention.py::test_the_points_of_a_fit_are_rounded_half_up_as_the_entries_are_and_a_zero_has_no_sign[a-zero-has-no-sign]
FAILED tests/test_gate_states_retention.py::test_an_event_with_no_contrast_says_why_in_the_words_of_the_contract[a-table-with-no-comparable-days]
FAILED tests/test_gate_states_retention.py::test_an_event_with_no_contrast_says_why_in_the_words_of_the_contract[the-total]
FAILED tests/test_gate_states_retention.py::test_an_event_with_no_contrast_says_why_in_the_words_of_the_contract[a-dimension-the-table-lacks]
FAILED tests/test_gate_states_retention.py::test_an_event_with_no_contrast_says_why_in_the_words_of_the_contract[a-crossed-scope]
FAILED tests/test_gate_states_retention.py::test_a_segment_is_read_from_its_rate_change_and_its_retention_interval[up]
FAILED tests/test_gate_states_retention.py::test_a_segment_is_read_from_its_rate_change_and_its_retention_interval[down-excluding-zero]
FAILED tests/test_gate_states_retention.py::test_a_segment_is_read_from_its_rate_change_and_its_retention_interval[down-containing-zero]
FAILED tests/test_gate_states_retention.py::test_a_segment_is_read_from_its_rate_change_and_its_retention_interval[a-provisional-cell]
FAILED tests/test_gate_states_retention.py::test_a_segment_is_read_from_its_rate_change_and_its_retention_interval[a-segment-the-table-lacks]
FAILED tests/test_gate_states_retention.py::test_the_segment_of_the_case_fell_against_a_rise_of_its_retention
FAILED tests/test_gate_states_retention.py::test_the_total_of_the_case_is_read_from_the_change_of_its_retention_at_the_first_age
FAILED tests/test_gate_states_retention.py::test_for_a_retention_headline_a_segment_is_read_from_its_rate_term_against_the_share_floor[down-by-the-floor]
FAILED tests/test_gate_states_retention.py::test_for_a_retention_headline_a_segment_is_read_from_its_rate_term_against_the_share_floor[down-just-under-the-floor]
FAILED tests/test_gate_states_retention.py::test_for_a_retention_headline_a_segment_is_read_from_its_rate_term_against_the_share_floor[up-by-the-floor]
FAILED tests/test_gate_states_retention.py::test_for_a_retention_headline_a_segment_is_read_from_its_rate_term_against_the_share_floor[up-just-under-the-floor]
FAILED tests/test_gate_states_retention.py::test_for_a_retention_headline_a_segment_is_read_from_its_rate_term_against_the_share_floor[no-rate-term]
FAILED tests/test_gate_states_retention.py::test_the_rate_terms_of_the_retention_headline_of_the_case
FAILED tests/test_gate_states_retention.py::test_the_installs_of_the_scope_fit_when_they_moved_with_the_headline_by_the_move_floor[iOS-fell-with-the-fall]
FAILED tests/test_gate_states_retention.py::test_the_installs_of_the_scope_fit_when_they_moved_with_the_headline_by_the_move_floor[down-by-the-floor]
FAILED tests/test_gate_states_retention.py::test_the_installs_of_the_scope_fit_when_they_moved_with_the_headline_by_the_move_floor[down-under-the-floor]
FAILED tests/test_gate_states_retention.py::test_the_installs_of_the_scope_fit_when_they_moved_with_the_headline_by_the_move_floor[up-against-a-fall]
FAILED tests/test_gate_states_retention.py::test_the_installs_of_the_scope_fit_when_they_moved_with_the_headline_by_the_move_floor[up-under-the-floor]
FAILED tests/test_gate_states_retention.py::test_the_installs_of_the_scope_fit_when_they_moved_with_the_headline_by_the_move_floor[down-against-a-rise]
FAILED tests/test_gate_states_retention.py::test_the_installs_of_the_scope_fit_when_they_moved_with_the_headline_by_the_move_floor[the-total]
FAILED tests/test_gate_states_retention.py::test_the_installs_are_worded_briefly_and_in_full_for_the_gate_line[a-fall]
FAILED tests/test_gate_states_retention.py::test_the_installs_are_worded_briefly_and_in_full_for_the_gate_line[a-rise]
FAILED tests/test_gate_states_retention.py::test_the_installs_are_worded_briefly_and_in_full_for_the_gate_line[no-days]
FAILED tests/test_gate_states_retention.py::test_the_installs_clear_the_new_players_blocker_and_each_event_without_a_contrast_has_one[two-weeks]
FAILED tests/test_gate_states_retention.py::test_the_installs_clear_the_new_players_blocker_and_each_event_without_a_contrast_has_one[six-weeks]
FAILED tests/test_gate_states_retention.py::test_the_installs_clear_the_new_players_blocker_and_each_event_without_a_contrast_has_one[a-scope-with-no-column]
FAILED tests/test_gate_states_retention.py::test_the_blocker_of_an_event_without_a_contrast_says_what_would_clear_it
FAILED tests/test_gate_states_retention.py::test_a_cohort_step_and_a_period_step_leave_the_same_entries_and_the_same_fits
FAILED tests/test_gate_states_retention.py::test_a_fall_of_retention_that_is_a_day_not_yet_over_is_no_finding
FAILED tests/test_rules.py::test_a_row_is_met_by_the_checks_that_exist[contrast:5:D16-free-pass]
FAILED tests/test_rules.py::test_a_row_is_met_by_the_checks_that_exist[contrast:6:D16-free-pass]
FAILED tests/test_rules.py::test_a_row_is_met_by_the_checks_that_exist[contrast:15:D16-order-pass]
FAILED tests/test_rules.py::test_a_row_is_met_by_the_checks_that_exist[contrast:17:D16-order-fail]
FAILED tests/test_rules.py::test_a_row_is_met_by_the_checks_that_exist[reasons:14:D16-campaigns-pass]
57 failed, 38 passed, 129 deselected in 0.XXs
```

This is the right failure: the three fits still return `retention was not read` or `new players were not read`, so every state, line, phrase and blocker that depends on them is the old one (ev3 closed at condition 4, ev5 open on C, no `contrast_not_comparable`), and the 5 rows that fail are the examples that need the installs statement or the contrast phrase; the 38 that pass are 8 rows of this file that the code already meets (the two phrases for no table and no installs, the blockers of a run with no table and of a retention headline, and the premise and the range at the first age), the 6 rows of the seeds (the order rule already holds on both file sets), the 17 rows of `contrast.json` that Fail for a reason that already exists or Pass on what is already said, and the 7 of `retention_figures.json` that `-k` also selects.

### Step 3 — write the implementation

The fit of `rate_moves_with_movement` is read in three ways, by what the prediction is about: an event from its `contrast` entries, a segment of an additive headline from its rate change and the Newcombe interval of its cell, and a segment of a ratio or a retention headline from its rate term against the share floor; in the first two the point estimate decides, so the opposite sign does not fit, the same sign with an interval that excludes zero (a bound at zero does not) is the same sign with its size not read, and the rest cannot say in the words of the contract. The new players are read from the installs of the scope first, on the percent that the entry prints, and from the lifecycle only for the whole when there are no installs; the days go into the one text of the fit, and `fit_reading`, which the final text uses, shortens them where the gate line keeps them, so that `Fit` keeps the keys of the report's JSON. The points in the words of a fit are rounded half up and a zero has no sign, as the entries are (0.020450 is `+2.05` in the words, as the table prints it). In `gates.py` the new-players blocker is raised only by a rival with no new players to read (installs under the floor were read), and an event that has no contrast although the table holds rows of its scope gets `contrast_not_comparable`; the age that the premise and the range read needed no change. An onset that is `none` (no day of the pair qualifies) reads `no onset was found: the series does not move in the headline's direction on any day of the pair` in condition 4 and in the state of the gate, and `not_located` keeps the contract's `the onset is not located`; both close the gate at condition 4, and the blocker `onset_not_located`, whose clearing input moves the windows, is raised only for `not_located`.

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/hypotheses.py -->
```python
"""The cause table, the fits and the rivals. Reads the entries of the ledger built so far.

Everything here reads every family but `gate`; the gate entries are made from what this returns.
A fit reads only the entries that are written: a prediction whose entries are not is `cannot_say`
with the phrase that names what was not read.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from typing import Final, Literal

from analyst_iv_diagnose.header import HeadlineKind
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.parameters import L_DAYS, MOVE_FLOOR, SHARE_FLOOR, EventKind
from analyst_iv_diagnose.readers.changelog import Event

CauseKind = Literal[
    "release_content",
    "acquisition",
    "campaign",
    "holiday",
    "instrumentation",
    "other_external",
]
Predicts = Literal[
    "segment_holds_movement",
    "rate_moves_with_movement",
    "new_players_move_with_movement",
    "none",
]
FitState = Literal["fits", "same sign, size not read", "does_not_fit", "cannot_say"]

CAUSE_KINDS: Final[tuple[CauseKind, ...]] = (
    "release_content",
    "acquisition",
    "campaign",
    "holiday",
    "instrumentation",
    "other_external",
)
PREDICTS: Final[tuple[Predicts, ...]] = (
    "segment_holds_movement",
    "rate_moves_with_movement",
    "new_players_move_with_movement",
    "none",
)
# The product tests a run_check may name; the other checks are investigations.
PRODUCT_CHECKS: Final[tuple[str, ...]] = ("rollback", "pause", "holdout", "ramp", "experiment")
SHARE_NOT_READ: Final = "the scope's share was not read"
RETENTION_NOT_READ: Final = "retention was not read"
NEW_PLAYERS_NOT_READ: Final = "new players were not read"
UNDER_MOVE_FLOOR: Final = "installs changed by less than the move floor"
TOO_FEW_DAYS: Final = "the retention contrast has too few comparable cohort days"
NOT_EXCLUDED: Final = "the retention contrast does not exclude zero"
NOT_A_COLUMN: Final = "the scope is not a segment column of the retention table"
# The seven phrases a cannot_say fit may carry; `none` has no phrase.
UNREAD_PHRASES: Final[tuple[str, ...]] = (
    SHARE_NOT_READ,
    RETENTION_NOT_READ,
    TOO_FEW_DAYS,
    NOT_EXCLUDED,
    NOT_A_COLUMN,
    NEW_PLAYERS_NOT_READ,
    UNDER_MOVE_FLOOR,
)
# A campaign whose text holds one of these is offered no product test.
PAUSE_WORDS: Final[tuple[str, ...]] = (
    "pause",
    "paused",
    "stop",
    "stopped",
    "halt",
    "halted",
    "suspend",
    "suspended",
)
# The instrumentation class of the closed-world lemma table: an event whose text holds one also
# admits hypotheses of cause kind instrumentation.
INSTRUMENTATION_WORDS: Final[tuple[str, ...]] = (
    "SDK",
    "SDKs",
    "tracking change",
    "tracking changes",
    "logging",
    "bug",
    "bugs",
    "bot",
    "bots",
    "telemetry",
    "definition change",
    "definition changes",
)


@dataclass(frozen=True, kw_only=True)
class CauseRow:
    """One row of the cause table: what a cause kind may declare and test.

    A free-text action is allowed only where `product_checks` is not empty.
    """

    kind: CauseKind
    event_kinds: tuple[EventKind, ...]  # () for acquisition: outside the log
    predicts: tuple[Predicts, ...]
    split_by: bool  # `split_by <dimension>` is an allowed investigation
    read_sources: tuple[str, ...]
    audit_sources: tuple[str, ...]
    break_location_by_age: bool
    product_checks: Mapping[str, tuple[EventKind, ...]]  # check -> the event kinds it may test


CAUSE_TABLE: Final[Mapping[CauseKind, CauseRow]] = {
    "release_content": CauseRow(
        kind="release_content",
        event_kinds=("release", "experiment_ramp"),
        predicts=("segment_holds_movement", "rate_moves_with_movement", "none"),
        split_by=True,
        read_sources=("release_notes", "sdk_changelog"),
        audit_sources=(),
        break_location_by_age=True,
        product_checks={
            "rollback": ("release", "experiment_ramp"),
            "holdout": ("release", "experiment_ramp"),
            "ramp": ("release", "experiment_ramp"),
            "experiment": ("release", "experiment_ramp"),
            "pause": ("release",),
        },
    ),
    "acquisition": CauseRow(
        kind="acquisition",
        event_kinds=(),
        predicts=("new_players_move_with_movement", "segment_holds_movement", "none"),
        split_by=True,
        read_sources=("acquisition_calendar", "marketing_calendar", "store_listing_history"),
        audit_sources=(),
        break_location_by_age=True,
        product_checks={},
    ),
    "campaign": CauseRow(
        kind="campaign",
        event_kinds=("campaign",),
        predicts=("segment_holds_movement", "new_players_move_with_movement", "none"),
        split_by=True,
        read_sources=("marketing_calendar",),
        audit_sources=(),
        break_location_by_age=True,
        product_checks={"pause": ("campaign",)},  # only without a pause word and a fitting rival
    ),
    "holiday": CauseRow(
        kind="holiday",
        event_kinds=("holiday",),
        predicts=("segment_holds_movement", "none"),
        split_by=False,
        read_sources=("holiday_calendar",),
        audit_sources=(),
        break_location_by_age=True,
        product_checks={},
    ),
    "instrumentation": CauseRow(
        kind="instrumentation",
        event_kinds=("tracking_change", "definition_change"),
        predicts=("none",),
        split_by=False,
        read_sources=("tracking_plan", "sdk_changelog"),
        audit_sources=("sdk_changelog", "server_logs", "tracking_plan"),
        break_location_by_age=False,
        product_checks={},
    ),
    "other_external": CauseRow(
        kind="other_external",
        event_kinds=("incident",),
        predicts=("segment_holds_movement", "none"),
        split_by=True,
        read_sources=("incident_log", "experiment_readout"),
        audit_sources=(),
        break_location_by_age=True,
        product_checks={},
    ),
}
_CAUSE_OF_KIND: Final[Mapping[EventKind, CauseKind]] = {
    event_kind: row.kind for row in CAUSE_TABLE.values() for event_kind in row.event_kinds
}
# Each form as a whole word, in any letter case, with any white space between the words of one.
_INSTRUMENTATION: Final = re.compile(
    r"\b(?:" + "|".join(r"\s+".join(form.split()) for form in INSTRUMENTATION_WORDS) + r")\b",
    re.IGNORECASE,
)
_PAUSE: Final = re.compile(r"\b(?:" + "|".join(PAUSE_WORDS) + r")\b", re.IGNORECASE)


@dataclass(frozen=True, kw_only=True)
class Fit:
    """What code finds when it reads the entries a prediction names."""

    predicts: Predicts
    state: FitState
    unread: str | None  # one of UNREAD_PHRASES when the state is cannot_say, else None
    reads: tuple[str, ...]  # ledger ids the fit read
    scope: str  # the event's relation segment, else the declared segment
    detail: str  # the words printed in the fit line; every figure comes from the entries


@dataclass(frozen=True, kw_only=True)
class Rival:
    """Another cause that could account for the movement in the candidate window."""

    ev: str  # "acquisition" or the id of an event of another cause kind
    cause_kind: CauseKind
    predicts: Predicts  # the distinguishing prediction
    fit: Fit
    sources: tuple[str, ...]  # the read_sources that discharge it


def cause_kind_of(event: Event) -> CauseKind:
    """The one cause kind of a log event, from the event's kind."""
    return _CAUSE_OF_KIND[event.kind]


def admits_instrumentation(event: Event) -> bool:
    """True when the event's text holds an instrumentation word."""
    return _INSTRUMENTATION.search(event.text) is not None


def pauses(event: Event) -> bool:
    """True when the event's text holds a pause word."""
    return _PAUSE.search(event.text) is not None


def distinguishing(kind: CauseKind) -> tuple[Predicts, ...]:
    """The predictions of a cause kind that tell it from another: its own but the share of the
    segment, which any cause confined to the scope predicts, and `none`."""
    return tuple(
        predicts
        for predicts in CAUSE_TABLE[kind].predicts
        if predicts not in ("segment_holds_movement", "none")
    )


def relation_of(ledger: Ledger, ev: str) -> dict[str, Entry]:
    """The entries of the relation of one event in the current window, by statistic; none for an
    event that has no relation (a headline that is not additive, a day pair, a scope that matches
    no cell of the breakdown)."""
    found: dict[str, Entry] = {}
    for entry in ledger:
        if family_of(entry.location) != "relation":
            continue
        keys = parse(entry.location).keys
        if keys["ev"] == ev and keys["win"] == "W1":
            found[keys["stat"]] = entry
    return found


_DAYS_OF_INSTALLS: Final = re.compile(
    r", (below|above) the base week on \d+ of \d+ days, first on "
)


def fit_reading(read: Fit) -> str:
    """The state of a fit and, in brackets, what the entries read or the phrase that names what
    was not read; the installs of the final text say when they first moved, not on how many days
    (the gate line says both)."""
    brief = _DAYS_OF_INSTALLS.sub(r", first \1 the base week on ", read.detail)
    return read.state + (f" ({brief})" if brief else "")


def fit_words(read: Fit) -> str:
    """A fit as the gate line and the named-cause row say it: the prediction, then its reading in
    full."""
    return f"{read.predicts} {read.state}" + (f" ({read.detail})" if read.detail else "")


def fit(
    ledger: Ledger,
    predicts: Predicts,
    *,
    scope: str,
    event: str | None,
    headline_kind: HeadlineKind,
) -> Fit:
    """Read the entries a prediction names; one it cannot read is cannot_say with its phrase.

    `scope` is the segment as the split entries write it, `platform=iOS`. The shares are those of a
    segment and of an event's relation, the rate is the retention contrast of an event, the rate
    change of a segment or, for a headline that is a rate, its rate term, and the new players are
    the installs of the scope, else the lifecycle's.
    """
    if predicts == "none":
        return _cannot_say(predicts, scope, None)
    # An event is read through its relation, which an additive headline alone has.
    if event is not None and headline_kind != "additive":
        return _cannot_say(predicts, scope, SHARE_NOT_READ)
    if predicts == "segment_holds_movement":
        if event is None:
            found, share, base = _split_of(ledger, scope), "share_of_change", "share_base"
            moved = True  # a segment has no scope_moved: its share is all there is to read
        else:
            found, share, base = relation_of(ledger, event), "scope_share", "scope_share_base"
            reading = found.get("scope_moved")
            moved = reading is not None and reading.text == "yes"
        return _read_share(
            scope, _published(found.get(share)), _published(found.get(base)), moved=moved
        )
    if predicts == "new_players_move_with_movement":
        return _read_new_players(ledger, scope)
    return _read_rate(ledger, scope, event)


def fits_of_event(ledger: Ledger, event: Event, *, headline_kind: HeadlineKind) -> tuple[Fit, ...]:
    """The fit of every prediction the event's cause kind allows, but `none`, which is never read.

    The scope is the event's own. An event that has no relation entries has no share to read, and
    nothing of it is read."""
    return tuple(
        _fit_of(ledger, event, predicts, headline_kind)
        for predicts in CAUSE_TABLE[cause_kind_of(event)].predicts
        if predicts != "none"
    )


def rivals(ledger: Ledger, event: Event, events: tuple[Event, ...]) -> tuple[Rival, ...]:
    """The other causes of the movement in the candidate window of an event: acquisition first,
    which no log lists, then each other event of another cause kind that meets the days from L
    before the event's onset to the onset, in log order, once for each prediction that tells its
    cause kind from the event's. They are read for an additive headline."""
    own = cause_kind_of(event)
    found = [
        Rival(
            ev="acquisition",
            cause_kind="acquisition",
            predicts=predicts,
            fit=_fit_of(ledger, event, predicts, "additive", rival=True),
            sources=CAUSE_TABLE["acquisition"].read_sources,
        )
        for predicts in distinguishing("acquisition")
    ]
    try:
        onset = date.fromisoformat(relation_of(ledger, event.id)["onset"].text)
    except (KeyError, ValueError):  # no onset, or one that is not located
        return tuple(found)
    for other in events:
        kind = cause_kind_of(other)
        near = other.start <= onset and other.end >= onset - timedelta(days=L_DAYS)
        if other.id == event.id or kind == own or not near:
            continue
        found += [
            Rival(
                ev=other.id,
                cause_kind=kind,
                predicts=predicts,
                fit=_fit_of(ledger, other, predicts, "additive"),
                sources=CAUSE_TABLE[kind].read_sources,
            )
            for predicts in distinguishing(kind)
        ]
    return tuple(found)


def _fit_of(
    ledger: Ledger,
    event: Event,
    predicts: Predicts,
    headline_kind: HeadlineKind,
    *,
    rival: bool = False,
) -> Fit:
    """The fit of one prediction of an event; acquisition, as the rival of the event, is read in
    the event's scope and is no event of the log."""
    scope = event.scope.text()
    related = relation_of(ledger, event.id)
    moved = related.get("scope_moved")
    if not rival and (moved is None or moved.withheld):  # nothing of an event is read without it
        return _cannot_say(predicts, scope, SHARE_NOT_READ)
    return fit(
        ledger,
        predicts,
        scope=scope,
        event=None if rival else event.id,
        headline_kind=headline_kind,
    )


def _cannot_say(
    predicts: Predicts, scope: str, unread: str | None, reads: tuple[str, ...] = ()
) -> Fit:
    return Fit(
        predicts=predicts,
        state="cannot_say",
        unread=unread,
        reads=reads,
        scope=scope,
        detail=unread or "",
    )


def _published(entry: Entry | None) -> Entry | None:
    """The entry when it has a text: a share under its floor, a change from no new players and an
    entry that a failed check withheld have none."""
    return entry if entry is not None and entry.text else None


def _read_share(scope: str, share: Entry | None, base: Entry | None, *, moved: bool) -> Fit:
    """A segment holds the movement when its share of the net change is above its share of the
    base, and for an event only when its scope moved with the net change (`moved`); it does not
    when it moved against the net change by at least the share floor."""
    if share is None:  # under the share floor, so withheld, or no such segment
        return _cannot_say("segment_holds_movement", scope, SHARE_NOT_READ)
    reads = tuple(entry.id for entry in (share, base) if entry is not None)
    percent = Fraction(share.text)
    if percent <= -SHARE_FLOOR * 100:  # the entries are in percent, the floor is a fraction
        state: FitState = "does_not_fit"
        detail = f"{scope} moved against the net change: {share.text}% of it"
    elif moved and base is not None and percent > Fraction(base.text):
        state = "same sign, size not read"
        detail = f"predicted by any cause confined to {scope}"
    else:  # a crossed cell has no share of the base
        return _cannot_say("segment_holds_movement", scope, SHARE_NOT_READ, reads)
    return Fit(
        predicts="segment_holds_movement",
        state=state,
        unread=None,
        reads=reads,
        scope=scope,
        detail=detail,
    )


# The entries the fit of the new players reads from the lifecycle, by the name it gives them: the
# percent that is printed, the two counts it is made from, and the headline's own percent.
_NEW_PLAYERS: Final = {
    ("lifecycle", "new_change_pct"): "change",
    ("lifecycle", "new"): "new",
    ("lifecycle", "new_previous"): "previous",
    ("movement", "change_pct"): "moved",
}
# The headline's change in the current window, in the order of what the movement says of it.
_NET_CHANGE: Final = ("change_pct", "change", "change_pp")


def _find(ledger: Ledger, family: str, **keys: str) -> Entry | None:
    """The published entry of a family whose location holds these keys, the first in the ledger."""
    for entry in ledger:
        if family_of(entry.location) == family and _published(entry) is not None:
            found = parse(entry.location).keys
            if all(found.get(key) == value for key, value in keys.items()):
                return entry
    return None


def _net_change(ledger: Ledger) -> Entry | None:
    """The movement of the headline in the current window: its percent, else its change, else its
    change in points, which a ratio or a retention headline has and an additive one has not."""
    for stat in _NET_CHANGE:
        found = _find(ledger, "movement", win="W1", seg="all", stat=stat)
        if found is not None:
            return found
    return None


def _label(scope: str) -> str:
    """`iOS` for `platform=iOS`, and `all`."""
    return scope.partition("=")[2] or scope


def _signed(text: str) -> str:
    return text if text.startswith("-") else f"+{text}"


def _read_new_players(ledger: Ledger, scope: str) -> Fit:
    """New players move with the movement when the installs of the scope changed, from the base
    window, by at least the move floor in the direction of the headline; without installs, for the
    whole, when the new players of the current window changed, from the previous transition, by at
    least the move floor in that direction. The lifecycle's floor is decided on its two counts,
    which are exact, not on the percent printed from them, which is rounded: a fall of 9.996% is
    printed -10.00 and is under the floor. The players file has no segment."""
    predicts: Predicts = "new_players_move_with_movement"
    installs = {
        parse(entry.location).keys["stat"]: entry
        for entry in ledger
        if family_of(entry.location) == "installs"
        and _published(entry) is not None
        and parse(entry.location).keys["win"] == "W1"
        and parse(entry.location).keys["seg"] == scope
    }
    net, change = _net_change(ledger), installs.get("change_pct")
    if net is not None and change is not None:
        return _read_installs(ledger, scope, installs, change, net)
    found: dict[str, Entry | None] = dict.fromkeys(_NEW_PLAYERS.values())
    for entry in ledger if scope == "all" else ():
        family = family_of(entry.location)
        if family not in ("lifecycle", "movement"):
            continue
        keys = parse(entry.location).keys
        if keys["win"] != "W1" or keys["seg"] != "all":
            continue
        if role := _NEW_PLAYERS.get((family, keys["stat"])):
            found[role] = _published(entry)
    change, new, previous, moved = found.values()
    if change is None or new is None or previous is None or moved is None:
        return _cannot_say(predicts, scope, NEW_PLAYERS_NOT_READ)
    reads = (change.id, new.id, previous.id, moved.id)
    difference = Fraction(new.text) - Fraction(previous.text)
    if abs(difference) < MOVE_FLOOR * Fraction(previous.text):
        return _cannot_say(predicts, scope, UNDER_MOVE_FLOOR, reads)
    return Fit(
        predicts=predicts,
        state="fits" if difference * Fraction(moved.text) > 0 else "does_not_fit",
        unread=None,
        reads=reads,
        scope=scope,
        detail=f"new players changed by {change.text}% against the previous transition",
    )


def _read_installs(
    ledger: Ledger, scope: str, installs: dict[str, Entry], change: Entry, net: Entry
) -> Fit:
    """The installs of the scope against the movement: the floor is on the percent that the
    entry prints. The words say on how many days, and from which day, the installs were below (or
    above) the base week when the entries give them."""
    predicts: Predicts = "new_players_move_with_movement"
    percent = Fraction(change.text)
    reads = (net.id, change.id)
    if abs(percent) < MOVE_FLOOR * 100:  # the entry is in percent, the floor is a fraction
        return _cannot_say(predicts, scope, UNDER_MOVE_FLOOR, reads)
    side = "below" if percent < 0 else "above"
    head = f"{_label(scope)} installs {_signed(change.text)}%"
    words = head
    first, days = installs.get(f"first_day_{side}_base"), installs.get(f"days_{side}_base")
    length = _find(ledger, "window", win="W1", stat="length_days")
    if first is not None and first.text[:1].isdigit() and days is not None and length is not None:
        reads += (first.id, days.id, length.id)
        count = f"{days.text} of {length.text} days"
        words = f"{head}, {side} the base week on {count}, first on {first.text}"
    return Fit(
        predicts=predicts,
        state="fits" if percent * Fraction(net.text) > 0 else "does_not_fit",
        unread=None,
        reads=reads,
        scope=scope,
        detail=words,
    )


# ----------------------------------------------------------------------------- the rate


def contrast_unread(ledger: Ledger, scope: str) -> str:
    """Why a scope has no retention contrast: no retention table, a scope that the table has no
    rows for, or (a table that has them) too few comparable cohort days."""
    rows = {
        parse(entry.location).keys["seg"]
        for entry in ledger
        if family_of(entry.location) == "retention"
    }
    if not rows:
        return RETENTION_NOT_READ
    return TOO_FEW_DAYS if scope in rows else NOT_A_COLUMN


def _pp(text: str) -> str:
    """A change in points, from the fraction of 1 the entry holds: 0.029156 is `+2.92`. Rounded
    half up, as the entries are, and a zero has no sign."""
    points = (Decimal(text) * 100).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"{points:+.2f}" if points else "0.00"


def _level(text: str) -> str:
    return f"{Decimal(text).normalize():f}"


def _first_age(ledger: Ledger) -> str | None:
    """The age of the first movement of a retention rate in the current window: the headline's, or
    the first declared age that was compared."""
    for entry in ledger:
        if family_of(entry.location) == "movement":
            keys = parse(entry.location).keys
            if keys["win"] == "W1" and keys["seg"] == "all" and "age" in keys:
                return keys["age"]
    return None


def _read_rate(ledger: Ledger, scope: str, event: str | None) -> Fit:
    """`rate_moves_with_movement`: an event is read from its contrast; a segment, for a headline
    that is a count, from its rate change and the interval of its cell; a segment, for a headline
    that is a rate (its movement is in points), from its rate term."""
    predicts: Predicts = "rate_moves_with_movement"
    net = _net_change(ledger)
    if net is None:
        return _cannot_say(predicts, scope, contrast_unread(ledger, scope))
    if event is not None:
        return _read_contrast(ledger, scope, event, net)
    stat = parse(net.location).keys["stat"]
    if stat == "change_pp":
        return _read_rate_term(ledger, scope, net)
    return _read_segment_rate(ledger, scope, net)


def _decide(
    scope: str, net: Entry, change: Entry, low: Entry, high: Entry, detail: str, *, settled: bool
) -> Fit:
    """The point estimate decides: the opposite sign of the movement does not fit, whatever the
    interval; the same sign with an interval that excludes zero, in a settled cell, is the same
    sign and its size is not read; the rest cannot say."""
    predicts: Predicts = "rate_moves_with_movement"
    reads = tuple(entry.id for entry in (net, change, low, high))
    sign = Fraction(change.text) * Fraction(net.text)
    excludes = Fraction(low.text) > 0 or Fraction(high.text) < 0
    if sign > 0 and excludes and settled:
        state: FitState = "same sign, size not read"
    elif sign < 0:
        state = "does_not_fit"
    else:
        return _cannot_say(predicts, scope, NOT_EXCLUDED, reads)
    return Fit(predicts=predicts, state=state, unread=None, reads=reads, scope=scope, detail=detail)


def _read_contrast(ledger: Ledger, scope: str, event: str, net: Entry) -> Fit:
    """The retention of the cohorts from the event's start against those of the days before, over
    whole weeks, as the event's `contrast` entries say it."""
    found = {
        parse(entry.location).keys["stat"]: entry
        for entry in ledger
        if family_of(entry.location) == "contrast"
        and _published(entry) is not None
        and parse(entry.location).keys["ev"] == event
    }
    start = _find(ledger, "event", ev=event, stat="start")
    needed = {
        "rate_before",
        "rate_from",
        "change_pp",
        "low",
        "high",
        "interval_level",
        "days_each_side",
    }
    if start is None or not needed <= found.keys():
        return _cannot_say("rate_moves_with_movement", scope, contrast_unread(ledger, scope))
    days = int(found["days_each_side"].text)
    last = date.fromisoformat(start.text) + timedelta(days=days - 1)
    detail = (
        f"{_label(scope)} cohorts {start.text}..{last}: {found['rate_from'].text}% against "
        f"{found['rate_before'].text}% in the {days} days before, {_pp(found['change_pp'].text)} "
        f"pp, {_level(found['interval_level'].text)}% interval {_pp(found['low'].text)} to "
        f"{_pp(found['high'].text)} pp"
    )
    return _decide(
        scope, net, found["change_pp"], found["low"], found["high"], detail, settled=True
    )


def _read_segment_rate(ledger: Ledger, scope: str, net: Entry) -> Fit:
    """The rate change of a segment at the first age, from its split (the total's from the movement
    of the age), and the Newcombe interval of its retention cell in the current window."""
    predicts: Predicts = "rate_moves_with_movement"
    age = _first_age(ledger)
    if age is None:
        return _cannot_say(predicts, scope, contrast_unread(ledger, scope))
    cell = {"win": "W1", "seg": scope, "age": age}
    if scope == "all":
        change = _find(ledger, "movement", **cell, stat="change_pp")
    else:
        change = _split_of(ledger, scope, age).get("rate_change_pp")
    state, low, high, level = (
        _find(ledger, "retention", **cell, stat=stat)
        for stat in ("cell_state", "newcombe_low", "newcombe_high", "interval_level")
    )
    if change is None or state is None or low is None or high is None or level is None:
        return _cannot_say(predicts, scope, contrast_unread(ledger, scope))
    detail = (
        f"{_label(scope)} D{age} retention {_pp(change.text)} pp, {_level(level.text)}% interval "
        f"{_pp(low.text)} to {_pp(high.text)} pp"
    )
    return _decide(scope, net, change, low, high, detail, settled=state.text == "observable")


def _read_rate_term(ledger: Ledger, scope: str, net: Entry) -> Fit:
    """The rate term of a segment against the net change in points: of the movement's sign and at
    least the share floor of it is the same sign, of the opposite sign and as large does not fit."""
    predicts: Predicts = "rate_moves_with_movement"
    term = _split_of(ledger, scope, parse(net.location).keys.get("age")).get("rate_term_pp")
    if term is None:
        return _cannot_say(predicts, scope, SHARE_NOT_READ)
    reads = (net.id, term.id)
    size = Fraction(term.text)
    if abs(size) < SHARE_FLOOR * abs(Fraction(net.text)):
        return _cannot_say(predicts, scope, SHARE_NOT_READ, reads)
    detail = f"{_label(scope)} rate term {_pp(term.text)} pp of the net change {_pp(net.text)} pp"
    return Fit(
        predicts=predicts,
        state="same sign, size not read" if size * Fraction(net.text) > 0 else "does_not_fit",
        unread=None,
        reads=reads,
        scope=scope,
        detail=detail,
    )


def _split_of(ledger: Ledger, scope: str, age: str | None = None) -> dict[str, Entry]:
    """The published entries of the split of one segment in the current window, by statistic: the
    headline's own, or (with an age) that of a retention age; the split of the base window and the
    splits of the other ages are other series."""
    found: dict[str, Entry] = {}
    for entry in ledger:
        if family_of(entry.location) != "split" or entry.withheld:
            continue
        keys = parse(entry.location).keys
        if keys["win"] == "W1" and keys["seg"] == scope and keys.get("age") == age:
            found[keys["stat"]] = entry
    return found
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py -->
```python
"""What code decides may be said: checks, ranges, blockers, the premise state, the allowed
actions, the seven conditions and the `gate` entries.

Check states are read from the `check` entries of the ledger, never passed in.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Final, Literal, cast

from analyst_iv_diagnose import hypotheses
from analyst_iv_diagnose.computed_table import words_fact
from analyst_iv_diagnose.events import coverage
from analyst_iv_diagnose.header import Header, HeadlineKind
from analyst_iv_diagnose.hypotheses import CAUSE_TABLE, Fit, Rival, cause_kind_of, relation_of
from analyst_iv_diagnose.ledger import Entry, Fact, Ledger
from analyst_iv_diagnose.lifecycle import lifecycle_offered
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.parameters import (
    CONTRAST_MIN_DAYS,
    L_DAYS,
    N_MIN,
    P_MIN_ACT,
    P_REFERENCE,
    TOP_SEGMENTS,
)
from analyst_iv_diagnose.quality import (
    CHECK_NAMES,
    NO_PLAYERS_FILE,
    SHORT_NAMES,
    WITHHOLDS,
    Check,
    CheckName,
    CheckState,
)
from analyst_iv_diagnose.rank import Position
from analyst_iv_diagnose.readers.changelog import Event, Scope

Action = Literal[
    "provide_data",
    "rerun_when_complete",
    "fix_tracking",
    "monitor",
    "investigate",
    "run_check",
    "product_action",
]
ACTIONS: Final[tuple[Action, ...]] = (
    "provide_data",
    "rerun_when_complete",
    "fix_tracking",
    "monitor",
    "investigate",
    "run_check",
    "product_action",
)
# When each action is allowed.
ACTION_RULES: Final[Mapping[Action, str]] = {
    "provide_data": (
        "`n` below `n_min`, `p_min` above `p_reference`, or a not_checkable check that an input "
        "would clear"
    ),
    "rerun_when_complete": "`partial_window` failed",
    "fix_tracking": (
        "`rows_complete`, `parts_sum_to_total` or `players_tie_out` failed, or "
        "`definition_or_tracking_change` failed"
    ),
    "monitor": "the headline is `within` and no check failed",
    "investigate": (
        "no check that withholds failed; the headline is `beyond_all`; after "
        "`definition_or_tracking_change` failed, only `instrumentation_audit` and `read_source`; "
        "below `n_min`, only `split_by`"
    ),
    "run_check": "the seven conditions for the declared event",
    "product_action": (
        "the seven conditions for the declared event; the cause kind of the event has a product "
        "test"
    ),
}
BlockerCode = Literal[
    "check_failed",
    "check_not_checkable",
    "history_short",
    "five_percent_unreachable",
    "base_window_unusual",
    "reversal",
    "no_change_log",
    "relations_not_computed",
    "onset_not_located",
    "log_coverage",
    "overlaps",
    "experiment_ramp_overlaps",
    "new_players_not_read",
    "contrast_not_comparable",
    "cells_not_observable",
    "segment_sum_failed",
    "identities_failed",
    "shares_withheld",
    "no_segment_above_floor",
    "segments_outside_top",
    "lifecycle_basis",
    "time_of_year",
    "retention_no_history",
]
BLOCKER_CODES: Final[tuple[BlockerCode, ...]] = (
    "check_failed",
    "check_not_checkable",
    "history_short",
    "five_percent_unreachable",
    "base_window_unusual",
    "reversal",
    "no_change_log",
    "relations_not_computed",
    "onset_not_located",
    "log_coverage",
    "overlaps",
    "experiment_ramp_overlaps",
    "new_players_not_read",
    "contrast_not_comparable",
    "cells_not_observable",
    "segment_sum_failed",
    "identities_failed",
    "shares_withheld",
    "no_segment_above_floor",
    "segments_outside_top",
    "lifecycle_basis",
    "time_of_year",
    "retention_no_history",
)

# The reading rule of a reversal, as the blocker states it and as the tables print it.
REVERSAL_READING: Final[str] = (
    "the overall rate moves against the rate of every segment: read the splits as marginal"
)

# Each blocker code to (the text, with <placeholders> that code fills; the input that clears it).
TABLE_NOT_SHOWN: Final[Mapping[BlockerCode, tuple[str, str]]] = {
    "check_failed": (
        "the check <short name> failed: <reason>",
        "the corrected input",
    ),
    "check_not_checkable": (
        "the check <short name> could not be run: <reason>",
        "the input in the check's entry",
    ),
    "history_short": (
        "the headline has <n> earlier changes; fewer than <n_min> cannot be judged: history too "
        "short",
        "more earlier periods",
    ),
    "five_percent_unreachable": (
        "a 5% level needs 19 earlier changes and there are <n>",
        "19 earlier changes",
    ),
    "base_window_unusual": (
        "the base window is beyond all <n> earlier changes of its own",
        "a current window after the break: `--current` and `--base` moved by whole weeks "
        "(another base is out of version 1)",
    ),
    "reversal": (
        f"<dimension>: {REVERSAL_READING}",
        "none: a reading rule, the splits are marginal",
    ),
    "no_change_log": (
        "no change log was given and the headline is beyond all earlier changes",
        "`--changelog`",
    ),
    "relations_not_computed": (
        "a change log is given, but relations, the gate and product actions need an additive "
        "headline on 7-day windows",
        "none: relations, the gate and product actions need an additive headline on 7-day windows",
    ),
    "onset_not_located": (
        "the onset of <series> is not located: the move began on or just before the base "
        "window's first day",
        "`--current` and `--base` moved so that the base window starts before the fall",
    ),
    "log_coverage": (
        "The change log lists <N> events from <D1> to <D2>; it may be incomplete: a cause that "
        "is not logged cannot be found, and an event that precedes the movement is a filter "
        "result, not a finding.",
        "none: a standing caveat",
    ),
    "overlaps": (
        "<ev> has <overlaps> other events within <L> days of the onset, <overlaps_in_scope> in "
        "its scope",
        "none: the log's own completeness",
    ),
    "experiment_ramp_overlaps": (
        "<ev> (experiment_ramp) overlaps the onset",
        "its readout (`read_source experiment_readout`)",
    ),
    "new_players_not_read": (
        "new players were not read: the prediction new_players_move_with_movement is cannot_say",
        "a retention table (any cohort grain), or a players file on single-day windows",
    ),
    "contrast_not_comparable": (
        "<ev> has no retention contrast: fewer than <contrast_min_days> comparable cohort days "
        "a side",
        "retention cohorts for 7 days before and 7 days from the event's start, whole weeks",
    ),
    "cells_not_observable": (
        "<n> retention cells are not yet observable or provisional",
        "wait, or `retention.lag_days`",
    ),
    "segment_sum_failed": (
        "the rows of <dimension> do not add to the all row",
        "a corrected export",
    ),
    "identities_failed": (
        "a lifecycle identity fails",
        "a corrected players file",
    ),
    "shares_withheld": (
        "the shares of <dimension> are withheld: the net change is small against the gross "
        "movements",
        "none: a reading rule",
    ),
    "no_segment_above_floor": (
        "no segment of <dimension> reaches the share floor",
        'none: "no single segment accounts for the change"',
    ),
    "segments_outside_top": (
        "<dimension> has <v> values; <v - top_segments> are outside the top <top_segments>",
        "none: the printed table holds every row",
    ),
    "lifecycle_basis": (
        "lifecycle is not offered on this basis",
        "single-day windows or a weekly distinct headline",
    ),
    "time_of_year": (
        "time of year was not assessed",
        "not assessed: no annual seasonality or holiday model",
    ),
    "retention_no_history": (
        "the retention range cannot be judged: fewer than <n_min + 2> observable windows",
        "earlier cohorts at the declared age",
    ),
}


# The words of `gate.state` that no condition gives, and the reasons of the conditions that code
# decides before the draft (the number of days is L).
STATE_RELATIONS: Final = "closed: relations are computed for additive headlines"
STATE_DAY_PAIR: Final = "closed: no onset on a day pair"
STATE_OPEN_TAIL: Final = "; a product action only after condition 7 is met"
_STATE_NO_TEST: Final = "closed: the cause kind {} has no product test (9.1)"
_STATE_NO_CAMPAIGN_TEST: Final = "closed: the campaign has no product test (9.1)"
_REASONS: Final[Mapping[int, str]] = {
    1: "a data check failed",
    2: "the move is not outside the usual range with the history an action needs",
    3: "the scope did not move with the net change",
}
_NOT_LOCATED: Final = "the onset is not located"
_NO_ONSET: Final = (
    "no onset was found: the series does not move in the headline's direction on any day of "
    "the pair"
)
_NOT_BEFORE: Final = f"the event does not precede the onset within {L_DAYS} days"
_RIVAL_NOT_COMPUTED: Final = "acquisition: not computed"
_RIVAL_NOT_READ: Final = "acquisition: not read"


@dataclass(frozen=True, kw_only=True)
class Blocker:
    """Something code cannot read, with the input that would clear it."""

    code: BlockerCode
    text: str  # the template of TABLE_NOT_SHOWN with its placeholders filled
    clears: str  # "none: a reading rule" is a valid value
    where: str = ""  # the check, event, series or dimension it is about; "" for a standing one


@dataclass(frozen=True, kw_only=True)
class RangeView:
    """What the gates read of the headline's `range` entries."""

    position: Position
    n: int
    p_min: Fraction | None
    base_position: Position  # the base window's own rank
    base_window_unusual: bool


@dataclass(frozen=True, kw_only=True)
class Condition:
    """One of the seven conditions for one event."""

    number: int  # 1..7
    state: Literal["pass", "FAIL", "sentence", "order"]  # 5 is a sentence, 7 an order property
    text: str  # the reading printed after the state


@dataclass(frozen=True, kw_only=True)
class EventGate:
    """The gate of one logged event."""

    ev: str
    conditions: tuple[Condition, ...]  # 1..7
    state: str  # the words of `gate.state`
    open: bool  # conditions 1 to 4 and 6 hold and the cause kind has a product test
    rivals: tuple[Rival, ...]
    fits: tuple[Fit, ...]
    unread: tuple[str, ...]  # the not_checkable checks by short name, then the unread phrases
    line: str  # the line of the prompt: id, kind and state, in the words of code alone
    # What the printed gate line says of the event, which is the log's own words, and the words of
    # `gate.rival`; the line above holds none of the first three.
    kind: str = ""
    name: str = ""
    scope: str = ""
    rival: str = ""


@dataclass(frozen=True, kw_only=True)
class Gates:
    """Everything the model may and may not say, decided by code."""

    checks: tuple[Check, ...]  # rebuilt from the `check` entries, never passed in
    range: RangeView
    blockers: tuple[Blocker, ...]
    premise_state: Literal["none", "no brief", "read"]
    actions: tuple[Action, ...]  # the actions the gates allow this run
    events: tuple[EventGate, ...]  # one per logged event; () without a log


# What a `check.state` entry reads: `passed`, or the state, the reason and the input that would
# make it checkable. A reason may hold a line break (it quotes a cell of the table).
_CHECK_TEXT: Final = re.compile(
    r"passed|(failed|not_checkable): (.*); checkable with: (.*)", re.DOTALL
)


def compute_gates(
    ledger: Ledger, *, header: Header, events: tuple[Event, ...], has_brief: bool
) -> Gates:
    """Read every family but `gate` from the ledger; recomputed after any ledger edit."""
    checks = _checks(ledger)
    view, range_blockers = _range(ledger, header, has_log=bool(events))
    event_gates = _event_gates(ledger, header, events, checks, view)
    found = [
        *_check_blockers(checks),
        *range_blockers,
        *_dimension_blockers(ledger),
        *_retention_blockers(ledger),
        *_log_blockers(ledger, header, events),
        *_contrast_blockers(ledger, header, events),
        *_lifecycle_blockers(ledger, header, checks),
        *_new_players_blocker(event_gates),
        _blocker("time_of_year"),
    ]
    gates = Gates(
        checks=checks,
        range=view,
        # the codes in their order, the instances of one code in the order they were found
        blockers=tuple(sorted(found, key=lambda blocker: BLOCKER_CODES.index(blocker.code))),
        premise_state=_premise_state(ledger, has_brief),
        actions=(),  # read from the rest of the gates, below
        events=event_gates,
    )
    return replace(gates, actions=allowed_actions(gates))


def gate_facts(gates: Gates) -> tuple[Fact, ...]:
    """Three `gate` entries per event (state, rival, unread), appended with Ledger.extended."""
    return tuple(
        words_fact(make("gate", ev=gate.ev, stat=stat), text)
        for gate in gates.events
        for stat, text in (
            ("state", gate.state),
            ("rival", gate.rival),
            ("unread", ", ".join(gate.unread) or "nothing"),
        )
    )


def allowed_actions(gates: Gates) -> tuple[Action, ...]:
    """The actions the ranges, the checks and the event gates allow, in ACTIONS order."""
    allowed: set[Action] = {check.action for check in gates.checks if check.action}
    if any(check.state == "not_checkable" for check in gates.checks):
        allowed.add("provide_data")
    view = gates.range
    if view.p_min is not None:  # a range that no entry says (a withheld one) allows nothing more
        if view.p_min > P_REFERENCE:  # n below n_min gives a p_min of 1/4 or more: also here
            allowed.add("provide_data")
        held_back = any(check.withholds for check in gates.checks)
        if view.position in ("beyond_all", "cannot_be_judged") and not held_back:
            allowed.add("investigate")  # below n_min only a split of the series is typed
        failed = any(check.state == "failed" for check in gates.checks)
        if view.position == "within" and not failed:
            allowed.add("monitor")
    if offered_events(gates):
        allowed |= {"run_check", "product_action"}
    return tuple(action for action in ACTIONS if action in allowed)


def offered_events(gates: Gates) -> tuple[str, ...]:
    """The ids of the events whose `gate.state` is open."""
    return tuple(event.ev for event in gates.events if event.open)


def statement(gates: Gates) -> list[str]:
    """The gate statement of the prompt and of the report, from the one object."""
    view = gates.range
    if view.p_min is None:
        usual = "not read"
    else:
        usual = (
            f"{view.position}, n {view.n}, p_min {view.p_min:.4f}; base window {view.base_position}"
        )
    return [
        *(f"{SHORT_NAMES[check.name]}: {check.state}" for check in gates.checks),
        f"usual range: {usual}",
        f"blockers: {_listed(dict.fromkeys(b.code for b in blockers_printed(gates)))}",
        f"actions allowed: {_listed(gates.actions)}",
        f"events offered: {_listed(offered_events(gates))}",
        *(event.line for event in gates.events),
    ]


def _listed(words: Iterable[str]) -> str:
    return ", ".join(words) or "none"


def blockers_printed(gates: Gates) -> tuple[Blocker, ...]:
    """The blockers whose lines the final text must hold, in the order of BLOCKER_CODES."""
    return gates.blockers


def _checks(ledger: Ledger) -> tuple[Check, ...]:
    """The checks as the entries say them, in CHECK_NAMES order."""
    entries = {entry.location: entry for entry in ledger}
    checks = []
    for name in CHECK_NAMES:
        entry = entries.get(make("check", name=name, stat="state"))
        if entry is None:  # a gate that cannot see a check must not read as clear
            raise ValueError(f"the ledger has no entry for the check {name}")
        checks.append(_check_of(name, entry.text))
    return tuple(checks)


def _check_of(name: CheckName, text: str) -> Check:
    found = _CHECK_TEXT.fullmatch(text)
    if found is None:
        raise ValueError(
            f"the entry of the check {name} reads {text!r}: expected passed, or failed or"
            " not_checkable with a reason and the input that would make it checkable"
        )
    word, reason, needs = found.groups()
    if word is None:
        return Check(name=name, state="passed", reason="", needs="", withholds=(), action=None)
    state: CheckState = "failed" if word == "failed" else "not_checkable"
    failed = state == "failed"
    return Check(
        name=name,
        state=state,
        reason=reason,
        needs=needs,
        withholds=WITHHOLDS[name].families if failed else (),
        action=WITHHOLDS[name].action if failed else None,
    )


def _blocker(
    code: BlockerCode,
    where: str = "",
    fill: Mapping[str, str] | None = None,
    clears: str | None = None,
) -> Blocker:
    """The blocker of a code: its text with the placeholders filled, and the input that clears it
    (the table's, or the one given)."""
    text, clearing = TABLE_NOT_SHOWN[code]
    for placeholder, value in (fill or {}).items():
        text = text.replace(f"<{placeholder}>", value)
    return Blocker(code=code, text=text, clears=clears or clearing, where=where)


def _check_blockers(checks: tuple[Check, ...]) -> list[Blocker]:
    found = []
    for check in checks:
        fill = {"short name": SHORT_NAMES[check.name], "reason": check.reason}
        if check.state == "failed":
            found.append(_blocker("check_failed", check.name, fill))
        elif check.state == "not_checkable":
            found.append(_blocker("check_not_checkable", check.name, fill, clears=check.needs))
    return found


def _dimension_blockers(ledger: Ledger) -> list[Blocker]:
    """What the current window's split by each dimension says of its shares, its rows and its
    reversal. A dimension whose entries hold no text (a failed check withheld them) says nothing,
    and nor do the crossed cells of an additive table, which have no entry for the whole."""
    splits: dict[tuple[str, str | None], dict[tuple[str, str], Entry]] = {}
    for entry in ledger:
        if family_of(entry.location) != "split":
            continue
        keys = parse(entry.location).keys
        if keys["win"] == "W1":
            splits.setdefault((keys["dim"], keys.get("age")), {})[(keys["seg"], keys["stat"])] = (
                entry
            )
    found = []
    for (name, age), entries in splits.items():
        dim = name if age is None else f"{name} at D{age}"  # a retention split is told by its age
        fill = {"dimension": dim}
        reversal = entries.get(("all", "reversal"))
        if reversal is not None and reversal.text == "yes":
            found.append(_blocker("reversal", dim, fill))
        whole = entries.get(("all", "shares_withheld"))
        flag = whole.text if whole is not None else ""  # a ratio split has no shares
        if flag == "yes":
            found.append(_blocker("shares_withheld", dim, fill))
        elif flag:
            # the rest of the rows is no segment: it holds the rows that no segment of the top is
            shares = [
                entry
                for (seg, stat), entry in entries.items()
                if stat == "share_of_change" and seg != f"{dim}=(other)"
            ]
            if not any(entry.text for entry in shares):
                found.append(_blocker("no_segment_above_floor", dim, fill))
        beyond = entries.get(("all", "cuts"))  # none for the crossed cells; no text if withheld
        cuts = int(beyond.text) if beyond is not None and beyond.text else 0
        if cuts:
            values = TOP_SEGMENTS + cuts
            fill = {
                "dimension": dim,
                "v - top_segments": str(cuts),
                "v": str(values),
                "top_segments": str(TOP_SEGMENTS),
            }
            found.append(_blocker("segments_outside_top", dim, fill))
    return found


def _retention_blockers(ledger: Ledger) -> list[Blocker]:
    """What the retention entries say of their table: a range that cannot be judged (once, whatever
    the ages), the cells that are not yet observable or provisional (counted), and each dimension
    whose rows do not add to the all row. An entry that a failed check withheld says nothing, except
    the flag of the sum, which no check withholds."""
    unjudged = False
    unobserved = 0
    unsummed: list[str] = []
    for entry in ledger:
        family = family_of(entry.location)
        if family not in ("range", "retention"):
            continue
        keys = parse(entry.location).keys
        if family == "range":
            unjudged |= (
                "age" in keys
                and keys["win"] == "W1"
                and keys["stat"] == "position"
                and entry.text == "cannot_be_judged"  # a withheld entry has no text
            )
        elif keys["stat"] == "cell_state":
            unobserved += entry.text in ("not_yet_observable", "provisional")
        elif keys["stat"] == "segment_sum" and entry.text == "no":
            unsummed.append(keys["dim"])
    found = []
    if unjudged:
        found.append(_blocker("retention_no_history", fill={"n_min + 2": str(N_MIN + 2)}))
    if unobserved:
        found.append(_blocker("cells_not_observable", fill={"n": str(unobserved)}))
    found += [
        _blocker("segment_sum_failed", dim, {"dimension": dim}) for dim in dict.fromkeys(unsummed)
    ]
    return found


def _range(ledger: Ledger, header: Header, *, has_log: bool) -> tuple[RangeView, list[Blocker]]:
    """The headline's range as its entries say it, and the blockers that it gives. An entry that
    a failed check withheld says nothing: a ledger with no readable range of the total, which is
    also a run with no daily series, cannot judge it and has no blocker of its own. The range of
    a retention headline is the one at its first age; the other ranges of a run have an age too."""
    spec = header.retention
    age = str(spec.ages[0]) if header.headline == "retention" and spec is not None else None
    texts: dict[tuple[str, str], str] = {}
    for entry in ledger:
        if family_of(entry.location) == "range" and not entry.withheld:
            keys = parse(entry.location).keys
            if keys["metric"] == header.metric and keys["seg"] == "all" and keys.get("age") == age:
                texts[(keys["win"], keys["stat"])] = entry.text
    if ("W1", "position") not in texts:
        unread: Position = "cannot_be_judged"
        return RangeView(
            position=unread, n=0, p_min=None, base_position=unread, base_window_unusual=False
        ), []
    base = cast(Position, texts.get(("W0", "position"), "cannot_be_judged"))
    view = RangeView(
        position=cast(Position, texts[("W1", "position")]),
        n=int(texts[("W1", "n")]),
        p_min=Fraction(texts[("W1", "p_min")]),
        base_position=base,
        base_window_unusual=base == "beyond_all",
    )
    found = []
    if view.n < N_MIN:
        fill = {"n": str(view.n), "n_min": str(N_MIN)}
        found.append(_blocker("history_short", fill=fill))
    if view.n < int(texts[("W1", "five_percent_n")]):
        found.append(_blocker("five_percent_unreachable", fill={"n": str(view.n)}))
    if view.base_window_unusual:
        found.append(_blocker("base_window_unusual", fill={"n": texts[("W0", "n")]}))
    if view.position == "beyond_all" and not has_log:
        found.append(_blocker("no_change_log"))
    return view, found


def product_test_state(event: Event, fits: tuple[Fit, ...]) -> str | None:
    """The `gate.state` that closes an event for want of a product test, or None when it has one.

    A cause kind has one when the cause table lists a check that tests it. A campaign is offered
    none when its text holds a pause word or when its own prediction of new players fits."""
    cause = cause_kind_of(event)
    if not CAUSE_TABLE[cause].product_checks:
        return _STATE_NO_TEST.format(cause)
    own = [fit for fit in fits if fit.predicts == "new_players_move_with_movement"]
    if cause == "campaign" and (
        hypotheses.pauses(event) or any(fit.state == "fits" for fit in own)
    ):
        return _STATE_NO_CAMPAIGN_TEST
    return None


def _headline_kind(ledger: Ledger, header: Header) -> HeadlineKind:
    """What the headline is: a retention by its header, a rate by the change in points of its
    movement, else an additive count. Only an additive one has relations."""
    if header.headline == "retention":
        return "retention"
    for entry in ledger:
        if family_of(entry.location) != "movement":
            continue
        keys = parse(entry.location).keys
        if keys["metric"] == header.metric and keys["seg"] == "all" and keys["stat"] == "change_pp":
            return "ratio"
    return "additive"


def _event_gates(
    ledger: Ledger,
    header: Header,
    events: tuple[Event, ...],
    checks: tuple[Check, ...],
    view: RangeView,
) -> tuple[EventGate, ...]:
    """The gate of every logged event, read from the entries of the ledger and the other gates."""
    kind = _headline_kind(ledger, header)
    day_pair = header.basis == "day_vs_week_earlier"
    return tuple(
        _event_gate(ledger, event, events, checks, view, kind=kind, day_pair=day_pair)
        for event in events
    )


def _event_gate(
    ledger: Ledger,
    event: Event,
    events: tuple[Event, ...],
    checks: tuple[Check, ...],
    view: RangeView,
    *,
    kind: HeadlineKind,
    day_pair: bool,
) -> EventGate:
    failed = [check for check in checks if check.state == "failed"]
    related = relation_of(ledger, event.id)
    fits = hypotheses.fits_of_event(ledger, event, headline_kind=kind)
    if kind != "additive" or day_pair:
        rivals, rival = (), _RIVAL_NOT_COMPUTED
    elif failed:
        rivals, rival = (), _RIVAL_NOT_READ
    else:
        rivals = hypotheses.rivals(ledger, event, events)
        rival = _rival_words(rivals)
    # for each condition code decides: whether it holds, the reason if not, what it read
    decided = {
        1: _checks_read(checks, failed),
        2: _range_read(view),
        3: _scope_read(related),
        4: _onset_read(related),
        6: _fits_read(fits),
    }
    state = _state(event, fits, decided, kind=kind, day_pair=day_pair)
    conditions = [
        Condition(
            number=number,
            state="pass" if ok else "FAIL",
            text=f"not read ({state})" if reading is None else reading,
        )
        for number, (ok, _, reading) in sorted(decided.items())
    ]
    conditions.insert(
        4, Condition(number=5, state="sentence", text=_overlaps_read(related, rivals))
    )
    conditions.append(Condition(number=7, state="order", text=_order_read(event, rivals, rival)))
    return EventGate(
        ev=event.id,
        conditions=tuple(conditions),
        state=state,
        open=state == "open",
        rivals=rivals,
        fits=fits,
        unread=_unread(checks, fits) if rivals else (),  # nothing is read for a closed headline
        line=f"{event.id} ({event.kind}): gate.state {state}"
        + (STATE_OPEN_TAIL if state == "open" else ""),
        kind=event.kind,
        name=event.name,
        scope=event.scope.text(),
        rival=rival,
    )


def _state(
    event: Event,
    fits: tuple[Fit, ...],
    decided: Mapping[int, tuple[bool, str, str | None]],
    *,
    kind: HeadlineKind,
    day_pair: bool,
) -> str:
    """The first of these that applies: relations that the headline has not, a cause kind or a
    campaign with no product test, a day pair, the first of the conditions that fails, else open."""
    if kind != "additive":
        return STATE_RELATIONS
    if (closed := product_test_state(event, fits)) is not None:
        return closed
    if day_pair:
        return STATE_DAY_PAIR
    for number, (ok, reason, _) in sorted(decided.items()):
        if not ok:
            return f"closed at condition {number}: {reason}"
    return "open"


def _checks_read(checks: tuple[Check, ...], failed: list[Check]) -> tuple[bool, str, str | None]:
    if failed:
        return False, _REASONS[1], f"{_names(failed)} failed"
    unseen = [check for check in checks if check.state == "not_checkable"]
    return True, "", f"not checkable, to be named: {_names(unseen)}" if unseen else ""


def _names(checks: Iterable[Check]) -> str:
    return ", ".join(SHORT_NAMES[check.name] for check in checks)


def _range_read(view: RangeView) -> tuple[bool, str, str | None]:
    p_min = "not read" if view.p_min is None else f"{float(view.p_min):.4f}"
    asked = f"{float(P_MIN_ACT):g}"
    seen = f"{view.position}, n {view.n}, p_min {p_min}"
    needs = f"needs beyond_all, n of at least {N_MIN}, p_min of at most {asked}"
    if (
        view.position == "beyond_all"
        and view.n >= N_MIN
        and view.p_min is not None
        and view.p_min <= P_MIN_ACT
    ):
        base = "base_window_unusual" if view.base_window_unusual else "no base_window_unusual"
        return True, "", f"{seen} (at most {asked}); base window {view.base_position} ({base})"
    return False, _REASONS[2], f"{seen} ({needs})"


def _scope_read(related: Mapping[str, Entry]) -> tuple[bool, str, str | None]:
    moved = related.get("scope_moved")
    if moved is None or moved.withheld:  # no relation: the scope matches no cell of the table
        return False, hypotheses.SHARE_NOT_READ, None
    reading = f"scope_moved {moved.text}"
    share, base = related.get("scope_share"), related.get("scope_share_base")
    if share is not None and share.text and base is not None and base.text:
        reading += f": {share.text}% of the net change against {base.text}% of the base"
    return moved.text == "yes", _REASONS[3], reading


def _onset_read(related: Mapping[str, Entry]) -> tuple[bool, str, str | None]:
    onset = related.get("onset")
    if onset is None:  # no relation, so no onset was read
        return False, _NOT_LOCATED, None
    if onset.text == "none":  # no day of the pair qualifies; `not_located` is the other non-date
        return False, _NO_ONSET, _NO_ONSET
    if not onset.text[:1].isdigit():  # `not_located`: the move began on the first day
        return False, _NOT_LOCATED, _NOT_LOCATED
    if related["in_window"].text != "yes":
        return False, _NOT_BEFORE, _NOT_BEFORE
    return True, "", f"onset {onset.text}, lag {related['lag_start'].text} days, in the window"


def _fits_read(fits: tuple[Fit, ...]) -> tuple[bool, str, str | None]:
    refused = [fit for fit in fits if fit.state == "does_not_fit"]
    shown = refused or fits
    reason = ", ".join(f"{fit.predicts} does_not_fit" for fit in refused)
    return not refused, reason, ";\n".join(hypotheses.fit_words(fit) for fit in shown)


def _overlaps_read(related: Mapping[str, Entry], rivals: tuple[Rival, ...]) -> str:
    near, in_scope = related.get("overlaps"), related.get("overlaps_in_scope")
    said = []
    if near is not None and near.text and in_scope is not None:
        said.append(
            f"{near.text} other events within {L_DAYS} days of the onset, "
            f"{in_scope.text} in its scope"
        )
    said.append("the log may be incomplete")
    if any(rival.fit.state == "fits" for rival in rivals):
        said.append("the installs statement")
    return ", ".join(said) + "; coverage caveat printed"


def rival_name(rival: Rival) -> str:
    """`acquisition`, or the id of an event of the log with its cause kind."""
    return rival.ev if rival.ev == "acquisition" else f"{rival.ev} ({rival.cause_kind})"


def _order_read(event: Event, rivals: tuple[Rival, ...], words: str) -> str:
    if not rivals:
        return f"rival {words}"
    clauses = []
    for rival in rivals:
        clause = f"rival {rival_name(rival)}: {hypotheses.fit_words(rival.fit)}"
        if rival.fit.state == "cannot_say":
            clause += ", which does not discharge it"
        if rival.fit.state != "does_not_fit":
            sources = _alternatives(rival.sources)
            clause += (
                f";\nneeds an investigate sentence for {event.scope.text()} with read_source "
                f"{sources} earlier in the report"
            )
        clauses.append(clause)
    return ";\n".join(clauses)


def _rival_words(rivals: tuple[Rival, ...]) -> str:
    """`gate.rival`: a clause for each rival, joined by ` / `."""
    return " / ".join(
        f"{rival_name(rival)}: {rival.predicts} {_state_words(rival.fit)}; "
        f"discharged only by a read_source of {_alternatives(rival.sources)}"
        for rival in rivals
    )


def _state_words(read: Fit) -> str:
    return f"{read.state} ({read.unread})" if read.state == "cannot_say" else read.state


def _alternatives(sources: tuple[str, ...]) -> str:
    """`a, b or c`."""
    return ", ".join(sources[:-1]) + " or " + sources[-1] if len(sources) > 1 else sources[0]


def _unread(checks: tuple[Check, ...], fits: tuple[Fit, ...]) -> tuple[str, ...]:
    """The not_checkable checks by their short names, then the unread phrases of the fits."""
    phrases = [fit.unread for fit in fits if fit.unread is not None]
    unseen = [SHORT_NAMES[check.name] for check in checks if check.state == "not_checkable"]
    return (*unseen, *dict.fromkeys(phrases))


def _lifecycle_blockers(ledger: Ledger, header: Header, checks: tuple[Check, ...]) -> list[Blocker]:
    """What the players file adds: a basis that offers no lifecycle (said only when a players file
    was read, that is, when the tie-out was not refused for want of one) and an identity of the
    flows that fails in an entry that was not withheld."""
    found = []
    tie_out = next((c for c in checks if c.name == "players_tie_out"), None)
    read = tie_out is not None and (tie_out.state, tie_out.reason) != (
        "not_checkable",
        NO_PLAYERS_FILE,
    )
    offered = lifecycle_offered(header.basis, header.aggregation, _headline_kind(ledger, header))
    if read and not offered:
        found.append(_blocker("lifecycle_basis"))
    if any(
        family_of(entry.location) == "lifecycle"
        and not entry.withheld
        and parse(entry.location).keys["stat"] == "identities"
        and entry.text == "no"
        for entry in ledger
    ):
        found.append(_blocker("identities_failed"))
    return found


def _new_players_blocker(gates: tuple[EventGate, ...]) -> list[Blocker]:
    """One blocker while the rival acquisition of any event has no new players to read: installs
    that moved by less than the move floor are read and are no blocker."""
    unread = any(
        rival.ev == "acquisition" and rival.fit.unread == hypotheses.NEW_PLAYERS_NOT_READ
        for gate in gates
        for rival in gate.rivals
    )
    return [_blocker("new_players_not_read")] if unread else []


def _contrast_blockers(ledger: Ledger, header: Header, events: tuple[Event, ...]) -> list[Blocker]:
    """One blocker for each logged event that has no contrast although a retention table was read
    and holds rows of its scope: the table has fewer than `contrast_min_days` comparable cohort
    days a side of its start. Only an additive headline has a contrast."""
    if _headline_kind(ledger, header) != "additive":
        return []
    held = {
        parse(entry.location).keys["ev"]
        for entry in ledger
        if family_of(entry.location) == "contrast"
    }
    fill = {"contrast_min_days": str(CONTRAST_MIN_DAYS)}
    return [
        _blocker("contrast_not_comparable", event.id, {"ev": event.id, **fill})
        for event in events
        if event.id not in held
        and hypotheses.contrast_unread(ledger, event.scope.text()) == hypotheses.TOO_FEW_DAYS
    ]


def _log_blockers(ledger: Ledger, header: Header, events: tuple[Event, ...]) -> list[Blocker]:
    """What a change log adds: its caveat always, the headline that has no relations, the series
    of its scopes whose onset is not located, the events with others near the onset and the
    experiment ramps in the candidate window. The relations and the ranges are read as their
    entries say them; an entry that a failed check withheld says nothing. A run with no log has
    none of these (its own blocker is `no_change_log`)."""
    if not events:
        return []
    covered = coverage(events)
    found = [
        _blocker(
            "log_coverage",
            fill={
                "N": str(covered.events_listed),
                "D1": f"{covered.first_date}",
                "D2": f"{covered.last_date}",
            },
        )
    ]
    related: dict[str, dict[str, str]] = {}  # event -> relation stat -> text
    onsets: dict[str, str] = {}  # series -> the onset of the current window
    additive = True
    for entry in ledger:
        family = family_of(entry.location)
        if family is None:  # an entry parsed from an input
            continue
        keys = parse(entry.location).keys
        if family == "movement" and keys["metric"] == header.metric and keys["seg"] == "all":
            additive = additive and keys["stat"] != "change_pp"
        elif entry.withheld or keys.get("win") != "W1":
            continue
        elif family == "relation":
            related.setdefault(keys["ev"], {})[keys["stat"]] = entry.text
        elif family == "range" and keys["metric"] == header.metric and keys["stat"] == "onset":
            onsets[keys["seg"]] = entry.text
    if header.basis == "day_vs_week_earlier" or header.headline == "retention" or not additive:
        found.append(_blocker("relations_not_computed"))
    seen: set[str] = set()
    for event in events:
        series = _series_of(event.scope)
        if onsets.get(series) == "not_located" and series not in seen:
            seen.add(series)
            words = "the total" if series == "all" else series
            found.append(_blocker("onset_not_located", series, {"series": words}))
    for event in events:
        read = related.get(event.id, {})
        if int(read.get("overlaps", "0")) > 0:
            fill = {
                "ev": event.id,
                "overlaps": read["overlaps"],
                "L": str(L_DAYS),
                "overlaps_in_scope": read["overlaps_in_scope"],
            }
            found.append(_blocker("overlaps", event.id, fill))
        if event.kind == "experiment_ramp" and read.get("in_window") == "yes":
            found.append(_blocker("experiment_ramp_overlaps", event.id, {"ev": event.id}))
    return found


def _series_of(scope: Scope) -> str:
    """The series an event is read on: its one `dimension=value`, else the total."""
    return scope.text() if len(scope.pairs) == 1 else "all"


def _premise_state(ledger: Ledger, has_brief: bool) -> Literal["none", "no brief", "read"]:
    if not has_brief:
        return "no brief"
    read = any(family_of(entry.location) == "premise" for entry in ledger)
    return "read" if read else "none"
```

One more file of an earlier task changes, because the case now holds what it said it did not. The report-section test that printed the fit line of a prediction with no entries to read has no such prediction left in the case: its row is cut, and the row of the segment whose share is withheld prints the same line. It is quoted whole.

<!-- file: analyst-iv-diagnose/tests/test_report_sections.py -->
```python
"""What the report prints of a draft: the eight sections of the model's sentences, each in its
place; the sentence line and the lines of the entries it cites; the fit line under a hypothesis; the
sentences that were dropped, by code and place; the sentences and the closed sets in the JSON; the
closed sets in the Mapping block; and text of a model that cannot make structure or stand for a
printed line.

The case is the fixture of the rules (a ledger, gates and closed sets built by the real code), and a
Diagnosis is built by hand around it: the sentences are typed here and the verifier does not run.
The entries a sentence cites are found by where they stand in the ledger, never by their id, and
every expected line is typed. Nothing here needs a network, a key or a model.
"""

import json
import unicodedata
from dataclasses import replace

import pytest

from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Dropped, Expect, Sentence
from analyst_iv_diagnose.gates import EventGate, blockers_printed
from analyst_iv_diagnose.hypotheses import Fit
from analyst_iv_diagnose.ledger import Fact
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.report import Diagnosis, missing_blockers, render_json, render_markdown
from analyst_iv_diagnose.tables import (
    blocker_line,
    free_text_notice,
    mapping_block,
    support_line,
)
from tests.rules_harness import fixture, id_of
from tests.test_report import (
    BLANK_LOOKING,
    HOSTILE,
    INVISIBLE,
    headings,
    section,
    shape,
)

METRIC = "Daily active players"
IOS = "platform=iOS"
SHARE_LABEL = "Daily active players, platform=iOS, current against base, share of change (percent)"
BASELINE = [
    "# Analyst's IV diagnosis: Daily active players",
    "## Mapping",
    "## Data checks",
    "## Parameters",
    "## Premise",
    "## What moved",
    "## Outside the usual range?",
    "## Where",
    "## Retention",
    "## Installs",
    "## What coincides",
    "## Not shown",
    "## Provenance",
]
KIND_OF = {"coincides": "coincides", "reasons": "hypothesis", "recommendations": "acts"}
# The typed fields that a kept sentence of these sections always has.
TYPED = {
    "reasons": {"cause_kind": "release_content", "check": "rollback"},
    "recommendations": {"action": "monitor"},
}

# ----------------------------------------------------------------------------- builders


@pytest.fixture(scope="module")
def case():
    """The case's ledger, gates and closed sets in a run that drafted and replayed its answers."""
    made = fixture("case")
    return Diagnosis(
        header=made.header,
        records=(),
        ledger=made.ledger,
        computed=None,
        gates=made.gates,
        closed=made.closed,
        kept=None,
        dropped=(),
        questions=(),
        logs=(),
        parameters=PARAMETERS,
        no_model=False,
        replay_origin="hand-written",
    )


@pytest.fixture(scope="module")
def at(case):
    """The ids of the entries that the tests cite, found by where each stands in the ledger."""

    def find(kind, **keys):
        return id_of(case.ledger, make(kind, **keys))

    split = {"metric": METRIC, "win": "W1", "dim": "platform", "seg": IOS}
    crossed = {"metric": METRIC, "win": "W1", "dim": "(crossed)", "seg": "platform=iOS;country=US"}
    one = {"metric": METRIC, "win": "W1", "seg": "all"}
    return {
        "change": find("movement", **one, stat="change_pct"),
        "position": find("range", **one, stat="position"),
        "share": find("split", **split, stat="share_of_change"),
        "base": find("split", **split, stat="share_base"),
        "own": find("split", **split, stat="own_change_pct"),
        "crossed": find("split", **crossed, stat="share_of_change"),
        "dates": find("window", win="W1", stat="dates"),
        "basis": find("window", win="W1", stat="basis"),
        "unchecked": find("check", name="(all)", stat="n_not_checkable"),
        "agrees": find("premise", stat="size_agrees"),
    }


def say(number, section_name, text, *cites, kind=None, **typed):
    """A sentence of the draft: every typed field unused but those that `typed` gives."""
    fields = dict.fromkeys(
        ("metric", "windows", "segment", "event", "age", "cause_kind", "predicts", "check")
    )
    fields |= {"expect": None, "action": None, **typed}
    return Sentence(
        id=f"S{number}",
        section=section_name,
        text=text,
        cites=cites,
        kind=kind or KIND_OF.get(section_name, "describes"),
        **fields,
    )


def hypothesis(number, segment, predicts, *cites, **typed):
    """A hypothesis of a release; its cause kind and its check are those of every test unless
    `typed` gives others."""
    fields = {"cause_kind": "release_content", "check": "rollback", **typed}
    return say(
        number,
        "reasons",
        "A release could hold it.",
        *cites,
        segment=segment,
        predicts=predicts,
        **fields,
    )


def printed(case, *sentences, **changes):
    """The report of the case with these sentences as the draft that was kept."""
    return render_markdown(replace(case, kept=DraftReport(sentences=sentences), **changes))


def lines_of(markdown):
    return markdown.split("\n")


# ----------------------------------------------------------------------------- sections


@pytest.mark.parametrize(
    ("name", "title", "after"),
    [
        pytest.param("premise", "Premise", None, id="premise"),
        pytest.param("what_moved", "What moved", None, id="what-moved"),
        pytest.param("range", "Outside the usual range?", None, id="range"),
        pytest.param("where", "Where", None, id="where"),
        pytest.param("coincides", "What coincides", None, id="coincides"),
        pytest.param("reasons", "Reasons", "What coincides", id="reasons"),
        pytest.param("conclusions", "Conclusions", "What coincides", id="conclusions"),
        pytest.param("recommendations", "Recommendations", "What coincides", id="recommendations"),
    ],
)
def test_a_sentence_is_printed_in_its_own_section_after_the_tables_of_that_section(
    case, name, title, after
):
    plain = render_markdown(case)
    sentence = say(1, name, "A sentence.", **TYPED.get(name, {}))
    head = f"- S1 ({sentence.kind}): A sentence."

    markdown = printed(case, sentence)

    expected = list(BASELINE)
    if after is not None:  # no table writes this section: its heading is new
        expected.insert(expected.index(f"## {after}") + 1, f"## {title}")
    assert headings(markdown) == expected
    tables = section(plain, title) if after is None else []
    start = len(tables) + bool(tables)  # the tables, a blank line, then the sentence
    assert section(markdown, title)[:start] == [*tables, *([""] if tables else [])]
    assert section(markdown, title)[start] == head
    assert lines_of(markdown).count(head) == 1


def test_every_section_of_the_draft_prints_its_sentences_and_the_entries_they_cite(case, at):
    plain = render_markdown(case)
    kept = (
        say(1, "premise", "The brief and the change agree.", at["agrees"], at["agrees"]),
        say(2, "what_moved", "The change is -7.99%.", at["change"]),
        say(3, "range", "The change is beyond all earlier changes.", at["position"]),
        say(
            4,
            "where",
            "The *iOS* share of the change is 107.5%.",
            at["share"],
            at["base"],
            kind="accounts",
            segment=IOS,
        ),
        say(5, "coincides", "ev1 is dated 2026-11-23.", at["dates"], segment=IOS, event="ev1"),
        say(6, "reasons", "A release could hold it.", at["share"], **TYPED["reasons"]),
        say(7, "conclusions", "One week is read against one week.", at["basis"]),
        say(8, "recommendations", "Give the change log.", at["unchecked"], action="provide_data"),
    )

    markdown = printed(case, *kept)

    coincides = BASELINE.index("## What coincides") + 1
    assert headings(markdown) == [
        *BASELINE[:coincides],
        "## Reasons",
        "## Conclusions",
        "## Recommendations",
        *BASELINE[coincides:],
    ]
    assert section(markdown, "Premise") == [
        *section(plain, "Premise"),
        "",
        "- S1 (describes): The brief and the change agree.",
        f"  - {at['agrees']} [computed] size agrees: yes: the brief's 8% and the computed -7.99% "
        "agree at the brief's rounding",
    ]
    assert section(markdown, "What moved") == [
        *section(plain, "What moved"),
        "",
        "- S2 (describes): The change is -7.99%.",
        f"  - {at['change']} [computed] Daily active players, current against base, change pct "
        "(percent): -7.99",
    ]
    assert section(markdown, "Outside the usual range?") == [
        *section(plain, "Outside the usual range?"),
        "",
        "- S3 (describes): The change is beyond all earlier changes.",
        f"  - {at['position']} [computed] Daily active players, current against base, position: "
        "beyond_all",
    ]
    assert section(markdown, "Where") == [
        *section(plain, "Where"),
        "",
        r"- S4 (accounts, platform=iOS): The \*iOS\* share of the change is 107.5%.",
        f"  - {at['share']} [computed] {SHARE_LABEL}: 107.5",
        f"  - {at['base']} [computed] Daily active players, platform=iOS, current against base, "
        "share base (percent): 71.2",  # S4 cites each entry once, in order
    ]
    assert section(markdown, "What coincides") == [
        *section(plain, "What coincides"),
        "",
        "- S5 (coincides, platform=iOS, ev1): ev1 is dated 2026-11-23.",
        f"  - {at['dates']} [computed] current against base, dates: base 2026-11-16..2026-11-22 "
        "(2026-W47); current 2026-11-23..2026-11-29 (2026-W48)",
    ]
    assert section(markdown, "Reasons")[:2] == [
        "- S6 (hypothesis): A release could hold it.",
        f"  - {at['share']} [computed] {SHARE_LABEL}: 107.5",
    ]
    assert section(markdown, "Conclusions") == [
        "- S7 (describes): One week is read against one week.",
        f"  - {at['basis']} [computed] current against base, basis: week_over_week",
    ]
    assert section(markdown, "Recommendations") == [
        "- S8 (acts): Give the change log.",
        f"  - {at['unchecked']} [computed] (all), n not checkable (number): 3",
    ]


@pytest.mark.parametrize(
    ("label", "text", "shown"),
    [
        pytest.param("", "x" * 300, "x" * 300, id="300-characters-are-whole"),
        pytest.param("", "x" * 301, "x" * 300 + "...", id="301-are-cut"),
        pytest.param("a label", "y" * 300, "a label: " + "y" * 291 + "...", id="the-label-counts"),
    ],
)
def test_the_text_of_a_cited_entry_is_cut_at_300_characters(case, label, text, shown):
    fact = Fact(label=label, text=text, file="brief.md", location="paragraph 9", trust="parsed")
    ledger = case.ledger.extended([fact])
    cited = id_of(ledger, "paragraph 9")

    markdown = printed(replace(case, ledger=ledger), say(1, "conclusions", "A sentence.", cited))

    assert section(markdown, "Conclusions")[1] == f"  - {cited} [parsed] {shown}"


def test_recommendations_come_in_the_order_of_their_actions_and_in_answer_order_within_one(case):
    answered = [
        "product_action",
        "investigate",
        "provide_data",
        "monitor",
        "investigate",
        "run_check",
        "fix_tracking",
        "rerun_when_complete",
    ]
    kept = [say(n, "recommendations", f"Do {a}.", action=a) for n, a in enumerate(answered, 1)]

    markdown = printed(case, *kept)

    assert [line for line in section(markdown, "Recommendations") if line] == [
        *(
            f"- S{n} (acts): Do {action}."
            for n, action in (
                (3, "provide_data"),
                (8, "rerun_when_complete"),
                (7, "fix_tracking"),
                (4, "monitor"),
                (2, "investigate"),
                (5, "investigate"),
                (6, "run_check"),
                (1, "product_action"),
            )
        ),
        f"  {free_text_notice()}",  # the free-text action alone is followed by the notice
    ]


def test_a_sentence_that_cites_what_the_ledger_lacks_is_not_printed_without_its_cites(case):
    with pytest.raises(KeyError, match="E99999"):
        printed(case, say(1, "conclusions", "A sentence.", "E99999"))


# ----------------------------------------------------------------------------- the fit line


@pytest.mark.parametrize(
    ("segment", "predicts", "fit"),
    [
        pytest.param(
            IOS,
            "segment_holds_movement",
            "same sign, size not read (predicted by any cause confined to platform=iOS); "
            "entries read: {share}, {base}",
            id="a-segment-whose-share-is-above-its-share-of-the-base",
        ),
        pytest.param(
            "platform=Android",
            "segment_holds_movement",
            "cannot_say (the scope's share was not read); entries read: none",
            id="a-segment-whose-share-is-withheld",
        ),
        pytest.param(
            "platform=iOS;country=US",
            "segment_holds_movement",
            "cannot_say (the scope's share was not read); entries read: {crossed}",
            id="a-crossed-cell-has-no-share-of-the-base",
        ),
        pytest.param(
            IOS,
            None,
            "cannot_say (a test needs client and server counts; break location by install day); "
            "entries read: none",
            id="a-hypothesis-with-no-prediction-can-say-nothing",
        ),
    ],
)
def test_a_hypothesis_has_its_fit_line_after_the_entries_it_cites(case, at, segment, predicts, fit):
    kept = hypothesis(1, segment, predicts, at["share"])

    reasons = section(printed(case, kept), "Reasons")

    assert reasons == [
        f"- S1 (hypothesis, {segment}): A release could hold it.",
        f"  - {at['share']} [computed] {SHARE_LABEL}: 107.5",
        f"  - fit: release_content, {predicts or 'none'}: {fit.format(**at)}; check: rollback",
    ]


def test_the_fit_of_a_sentence_about_an_event_is_the_fit_of_its_gate(case, at):
    read = Fit(
        predicts="rate_moves_with_movement",
        state="does_not_fit",
        unread=None,
        reads=(at["own"],),
        scope=IOS,
        detail="the point estimate of platform=a|b has the opposite sign",
    )
    gate = EventGate(
        ev="ev1",
        conditions=(),
        state="open",
        open=True,
        rivals=(),
        fits=(read,),
        unread=(),
        line="",
    )
    kept = (
        hypothesis(1, None, "rate_moves_with_movement", event="ev1"),
        hypothesis(2, None, None, event="ev1"),
    )

    held = replace(case.gates, events=(gate, *case.gates.events[1:]))  # ev1 is the hand-made one

    reasons = section(printed(case, *kept, gates=held), "Reasons")

    assert reasons == [
        "- S1 (hypothesis, ev1): A release could hold it.",
        r"  - fit: release_content, rate_moves_with_movement: does_not_fit (the point estimate of "
        rf"platform=a\|b has the opposite sign); entries read: {at['own']}; check: rollback",
        "- S2 (hypothesis, ev1): A release could hold it.",
        "  - fit: release_content, none: cannot_say (a test needs client and server counts; break "
        "location by install day); entries read: none; check: rollback",
    ]


def test_a_hypothesis_outside_the_reasons_has_no_fit_line(case):
    asked = hypothesis(2, IOS, "segment_holds_movement", action="investigate")
    asked = replace(asked, section="recommendations")

    markdown = printed(case, hypothesis(1, IOS, "segment_holds_movement"), asked)

    fits = [line for line in lines_of(markdown) if line.startswith("  - fit:")]
    assert len(fits) == 1 and fits[0] in section(markdown, "Reasons")


def check_of(check, **expect):
    """A `run_check` sentence of iOS whose typed expectation is `expect` (unused values `none`)."""
    return say(
        1,
        "recommendations",
        "Run a check.",
        check=check,
        action="run_check",
        expect=Expect(
            metric=METRIC,
            segment=IOS,
            **{
                "relation": "none",
                "within_days": "none",
                "share_percent": "none",
                "duration_weeks": "none",
                **expect,
            },
        ),
    )


@pytest.mark.parametrize(
    ("check", "expect", "fall", "line"),
    [
        pytest.param(
            "rollback",
            {"relation": "inside_range", "within_days": "14"},
            True,
            "  - support: Daily active players for platform=iOS is back inside its usual range "
            "within 14 days",
            id="a-rollback-is-expected-back-inside-the-range",
        ),
        pytest.param(
            "pause",
            {"relation": "inside_range", "within_days": "7"},
            False,
            "  - support: Daily active players for platform=iOS is back inside its usual range "
            "within 7 days",
            id="a-pause-reads-the-same-for-a-rise",
        ),
        pytest.param(
            "holdout",
            {"relation": "outside_range", "share_percent": "10", "duration_weeks": "2"},
            True,
            "  - support: Daily active players for platform=iOS is higher in the holdout than in "
            "the exposed group after 2 weeks, with 10% of the scope held out",
            id="a-holdout-is-higher-for-a-fall",
        ),
        pytest.param(
            "ramp",
            {"relation": "outside_range", "share_percent": "5", "duration_weeks": "4"},
            False,
            "  - support: Daily active players for platform=iOS is lower in the holdout than in "
            "the exposed group after 4 weeks, with 5% of the scope held out",
            id="a-ramp-is-lower-for-a-rise",
        ),
        pytest.param(
            "experiment",
            {"relation": "outside_range", "share_percent": "20", "duration_weeks": "1"},
            True,
            "  - support: Daily active players for platform=iOS is higher in the holdout than in "
            "the exposed group after 1 weeks, with 20% of the scope held out",
            id="an-experiment-reads-as-a-holdout",
        ),
    ],
)
def test_the_support_line_of_a_run_check_is_written_from_its_check_and_its_expectation(
    check, expect, fall, line
):
    assert support_line(check_of(check, **expect), fall=fall) == line


def test_the_support_line_escapes_the_words_of_a_file():
    sentence = replace(
        check_of("rollback", relation="inside_range", within_days="7"),
        expect=Expect(
            metric="Players *new*",
            segment="platform=a|b",
            relation="inside_range",
            within_days="7",
            share_percent="none",
            duration_weeks="none",
        ),
    )

    assert support_line(sentence, fall=True) == (
        r"  - support: Players \*new\* for platform=a\|b is back inside its usual range "
        "within 7 days"
    )


# ----------------------------------------------------------------------------- not supported


def dropped_pair():
    """Two sentences that failed their checks: the first with a rule that failed twice."""
    first = Dropped(
        sentence=say(3, "where", "UNIQUE-TEXT of S3.", segment=IOS),
        problems=(
            Problem(code="D5", where="S3", message="UNIQUE-MESSAGE one"),
            Problem(code="D2", where="S3 text", message="UNIQUE-MESSAGE two"),
            Problem(code="D5", where="S3 cites", message="UNIQUE-MESSAGE three"),
        ),
    )
    second = Dropped(
        sentence=say(4, "reasons", "UNIQUE-TEXT of S4."),
        problems=(Problem(code="D15", where="S4", message="UNIQUE-MESSAGE four"),),
    )
    return first, second


def test_the_sentences_that_were_dropped_are_named_by_rule_and_place_and_never_by_text(case):
    markdown = render_markdown(replace(case, dropped=dropped_pair()))

    assert section(markdown, "Not supported") == [
        "- S3 (where): rules D5, D2",
        "  - [D5] S3",
        "  - [D2] S3 text",
        "  - [D5] S3 cites",
        "- S4 (reasons): rules D15",
        "  - [D15] S4",
    ]
    assert headings(markdown)[-3:] == ["## Not shown", "## Not supported", "## Provenance"]
    assert "- status: trimmed (2 sentence(s) not supported)" in markdown
    assert "UNIQUE" not in markdown


# ----------------------------------------------------------------------------- the JSON


def test_the_json_holds_the_kept_sentences_as_written_and_the_dropped_by_rule_and_place(case, at):
    asked = say(
        1,
        "recommendations",
        "Check iOS.",
        at["own"],
        kind="acts",
        metric=METRIC,
        windows="W1",
        segment=IOS,
        action="run_check",
        expect=Expect(
            metric=METRIC,
            segment=IOS,
            relation="outside_range",
            within_days="14",
            share_percent="none",
            duration_weeks="none",
        ),
    )
    twice = say(2, "where", "iOS fell.", at["own"], at["own"], segment=IOS)

    kept = DraftReport(sentences=(asked, twice))

    raw = render_json(replace(case, kept=kept, dropped=dropped_pair()))
    data = json.loads(raw)

    assert list(data["sentences"][0]) == [
        *("id", "section", "text", "cites", "kind", "metric", "windows", "segment", "event"),
        *("age", "cause_kind", "predicts", "check", "expect", "action"),
    ]
    assert data["sentences"][0] == {
        "id": "S1",
        "section": "recommendations",
        "text": "Check iOS.",
        "cites": [at["own"]],
        "kind": "acts",
        "metric": METRIC,
        "windows": "W1",
        "segment": IOS,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": {
            "metric": METRIC,
            "segment": IOS,
            "relation": "outside_range",
            "within_days": "14",
            "share_percent": "none",
            "duration_weeks": "none",
        },
        "action": "run_check",
    }
    assert data["sentences"][1]["cites"] == [at["own"], at["own"]]  # as the model wrote them
    assert data["sentences"][1]["expect"] is None
    assert data["dropped"] == [
        {
            "id": "S3",
            "section": "where",
            "problems": [
                {"code": "D5", "where": "S3"},
                {"code": "D2", "where": "S3 text"},
                {"code": "D5", "where": "S3 cites"},
            ],
        },
        {"id": "S4", "section": "reasons", "problems": [{"code": "D15", "where": "S4"}]},
    ]
    assert "UNIQUE" not in raw
    assert data["verification"] == {
        "rules": [f"D{n}" for n in range(1, 20)],
        "problems_left": [],
        "blockers_missing": [],
    }
    closed = data["mapping"]["closed_sets"]
    assert list(closed) == [
        *("sections", "metrics", "segments", "events", "offered_events", "ages"),
        *("dimensions", "read_sources", "audit_sources", "actions"),
    ]
    assert (closed["metrics"], closed["events"], closed["actions"]) == (
        [METRIC, "D1 retention of installs"],
        ["ev1", "ev2", "ev3", "ev4", "ev5", "ev6"],
        ["provide_data", "investigate", "run_check", "product_action"],
    )


# ----------------------------------------------------------------------------- the Mapping block

FULL = ClosedSets(
    sections=("premise", "what_moved", "range", "where", "coincides", "reasons"),
    metrics=(METRIC,),
    segments=("all", IOS),
    events=("ev1", "ev2"),
    offered_events=("ev2",),
    ages=(1, 7),
    dimensions=("platform", "country"),
    read_sources=("release_notes", "incident_log"),
    audit_sources=("server_logs",),
    actions=("provide_data", "investigate"),
)
EMPTY = replace(
    FULL,
    sections=(),
    segments=("a|b",),
    events=(),
    offered_events=(),
    ages=(),
    dimensions=(),
    audit_sources=(),
    actions=(),
)
EXPECT = (
    "  - expect: relation inside_range, outside_range; within_days 7, 14, 28; "
    "share_percent 5, 10, 20; duration_weeks 1, 2, 4"
)


@pytest.mark.parametrize(
    ("closed", "lines"),
    [
        pytest.param(
            FULL,
            [
                "- closed sets",
                "  - sections: premise, what_moved, range, where, coincides, reasons",
                f"  - metrics: {METRIC}",
                f"  - segments: all, {IOS}",
                "  - events: ev1, ev2 (offered)",
                "  - ages: 1, 7",
                "  - split_by: platform, country",
                "  - read_source: release_notes, incident_log",
                "  - instrumentation_audit: server_logs",
                "  - actions: provide_data, investigate",
                EXPECT,
            ],
            id="every-set-and-the-events-that-are-offered",
        ),
        pytest.param(
            EMPTY,
            [
                "- closed sets",
                "  - sections: none",
                f"  - metrics: {METRIC}",
                r"  - segments: a\|b",
                "  - events: none",
                "  - ages: none",
                "  - split_by: none",
                "  - read_source: release_notes, incident_log",
                "  - instrumentation_audit: none",
                "  - actions: none",
                EXPECT,
            ],
            id="a-set-with-no-value-and-a-word-of-a-file",
        ),
    ],
)
def test_the_mapping_block_ends_with_the_closed_sets_of_the_run(case, closed, lines):
    without = mapping_block(case.header, None, header_source="header.md")

    block = mapping_block(case.header, closed, header_source="header.md")

    assert block[: len(without)] == without
    assert block[len(without) :] == lines


def test_the_mapping_of_the_report_puts_the_closed_sets_before_what_the_run_did_not_use(case):
    mapping = section(render_markdown(case), "Mapping")

    start = mapping.index("- closed sets")
    assert mapping.index("- basis: week_over_week") < start
    assert all(line.startswith("  - ") for line in mapping[start + 1 : -1])
    assert mapping[-1] == "- premise: read"


# ----------------------------------------------------------------------------- hostile text


def planted(case, text):
    """The string in each place where a model or a file writes into the lines of a sentence: the
    sentence, its segment, its check, a cited entry and the place of a problem."""
    fact = Fact(label=text, text=text, file="brief.md", location="paragraph 9", trust="parsed")
    ledger = case.ledger.extended([fact])
    cited = id_of(ledger, "paragraph 9")
    segment = f"platform={text}"
    kept = (
        say(1, "conclusions", text, cited, segment=segment),
        hypothesis(2, segment, "segment_holds_movement", cited, check=f"split_by {text}"),
    )
    problem = Problem(code="D5", where=text, message=text)
    dropped = (Dropped(sentence=say(3, "where", text), problems=(problem,)),)
    return replace(case, ledger=ledger, kept=DraftReport(sentences=kept), dropped=dropped)


@pytest.mark.parametrize("name", HOSTILE)
def test_text_of_a_model_or_a_file_cannot_make_structure_in_the_lines_of_a_sentence(case, name):
    text = HOSTILE[name]

    plain = render_markdown(planted(case, "plain text"))
    hostile = render_markdown(planted(case, text))

    assert shape(hostile) == shape(plain)  # the same lines, marks and links
    assert not any(unicodedata.category(c) in INVISIBLE for c in hostile if c != "\n")
    assert not any(c in BLANK_LOOKING for c in hostile)
    raw = render_json(planted(case, text))
    raw.encode("utf-8")  # a lone surrogate must not make the file unwritable
    data = json.loads(raw)
    assert data["sentences"][0]["text"] == text  # the JSON holds it as it is
    assert data["dropped"][0]["problems"][0]["where"] == text


# ----------------------------------------------------------------------------- the final text


def test_text_of_a_model_cannot_stand_for_a_blocker_line_that_is_not_printed(case, at):
    must_hold = tuple(blocker_line(blocker) for blocker in blockers_printed(case.gates))
    kept = (
        say(1, "conclusions", "One week is read against one week.", at["basis"]),
        say(2, "recommendations", "Give the change log.", at["unchecked"], action="provide_data"),
    )
    assert missing_blockers(printed(case, *kept), must_hold) == ()  # the sections hide none
    forged = (say(3, "conclusions", f"Fine.\n{must_hold[0]}"),)
    unprinted = replace(case, gates=replace(case.gates, blockers=()))

    markdown = printed(unprinted, *forged)

    assert missing_blockers(markdown, must_hold) == must_hold
```

One more test file of an earlier task changes, because the onset that no day qualifies for (`none`) no longer reads like the onset that is not located. `tests/test_gate_states.py` of T28 pinned `the onset is not located` for both, in condition 4 and in the state of the gate; the contract gives those words to `not_located` only (4.3, 9.4), so its row `no-onset` now expects `no onset was found: the series does not move in the headline's direction on any day of the pair` and the row of the onset that is not located keeps the contract's words. One test is added: line 4 of the gate lines of ev1 and ev4 of the case, the two events on the Android series, which never fell. The file holds 30 tests of 82 rows and is quoted whole.

<!-- file: analyst-iv-diagnose/tests/test_gate_states.py -->
```python
"""The gate of every logged event: its seven conditions, its state, its rivals and fits, the three
entries it writes, the lines the report prints for it and the notice beside a free-text action.

The case is file set A, the files with a change log and no retention table and no players file, so
whatever needs those reads as not read. The states of the six events are the contract's own. A
change that the log or the ledger cannot give is made on the case's ledger, by a put at the
location of the entry, or by one more row in its log. Nothing here needs a network, a key or a
model.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import replace

import pytest

from analyst_iv_diagnose import hypotheses, tables
from analyst_iv_diagnose.diagnose import prepare
from analyst_iv_diagnose.draft import DraftReport
from analyst_iv_diagnose.gates import (
    compute_gates,
    gate_facts,
    offered_events,
    product_test_state,
    statement,
)
from analyst_iv_diagnose.hypotheses import CAUSE_KINDS, Fit
from analyst_iv_diagnose.locations import family_of, make
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.readers.changelog import Scope
from analyst_iv_diagnose.report import Diagnosis, render_markdown
from tests import recipes
from tests.case_data import file_set
from tests.test_log_pipeline import (
    QUOTES,
    M,
    ask,
    case,
    day_pair_run,
    ratio_run,
    relation,
    with_row,
)
from tests.test_report import HOSTILE, INVISIBLE, headings, section, shape
from tests.test_report_sections import say

SHARE = "the scope's share was not read"
RETENTION = "retention was not read"
NEW_PLAYERS = "new players were not read"
SAME_SIGN = "same sign, size not read"
NOT_CHECKABLE = "partial window, late-arriving data, definition or tracking change, players tie-out"
ACQUISITION = "acquisition_calendar, marketing_calendar or store_listing_history"
RELEASE_SOURCES = "release_notes or sdk_changelog"
NOTICE = (
    "This recommendation is in the model's own words and is checked only by the gate, the cites, "
    "the event frames and the word lists; a paraphrase of a causal recommendation can pass. "
    "Read it before it is used."
)
RELATIONS = "closed: relations are computed for additive headlines"
HOLIDAY = "closed: the cause kind holiday has no product test (9.1)"
CAMPAIGN = "closed: the campaign has no product test (9.1)"
DAY_PAIR = "closed: no onset on a day pair"
SCOPE_MOVED = "closed at condition 3: the scope did not move with the net change"
NOT_BEFORE = "closed at condition 4: the event does not precede the onset within 14 days"
NOT_LOCATED = "the onset is not located"
NO_ONSET = (
    "no onset was found: the series does not move in the headline's direction on any day of"
    " the pair"
)
STATES = {
    "ev1": SCOPE_MOVED,
    "ev2": NOT_BEFORE,
    "ev3": NOT_BEFORE,
    "ev4": SCOPE_MOVED,
    "ev5": "open",
    "ev6": HOLIDAY,
}
OPEN_TAIL = "; a product action only after condition 7 is met"
ACQUISITION_RIVAL = (
    f"acquisition: new_players_move_with_movement cannot_say ({NEW_PLAYERS}); "
    f"discharged only by a read_source of {ACQUISITION}"
)
RELEASE_RIVAL = (
    f"rate_moves_with_movement cannot_say ({RETENTION}); "
    f"discharged only by a read_source of {RELEASE_SOURCES}"
)
EV5 = [
    f"ev5 iOS 3.4 (release, scope platform=iOS): gate.state open{OPEN_TAIL}",
    f"  1 pass; not checkable, to be named: {NOT_CHECKABLE}",
    "  2 pass; beyond_all, n 12, p_min 0.0769 (at most 0.1); base window within"
    " (no base_window_unusual)",
    "  3 pass; scope_moved yes: 107.5% of the net change against 71.2% of the base",
    "  4 pass; onset 2026-11-23, lag 4 days, in the window",
    "  5 sentence; 2 other events within 14 days of the onset, 1 in its scope, the log may be"
    " incomplete; coverage caveat printed",
    f"  6 pass; segment_holds_movement {SAME_SIGN} (predicted by any cause confined to"
    " platform=iOS);",
    f"          rate_moves_with_movement cannot_say ({RETENTION})",
    "  7 order; rival acquisition: new_players_move_with_movement cannot_say"
    f" ({NEW_PLAYERS}), which does not discharge it;",
    "          needs an investigate sentence for platform=iOS with read_source"
    f" {ACQUISITION} earlier in the report",
]
EV5_FINAL = [
    *EV5[:-2],
    "  7 discharged by a recommendation (`gate.rival`), not by a reading: rival acquisition"
    f" cannot_say ({NEW_PLAYERS})",
]
FAILED_CHECK = recipes.Put(
    location=make("check", name="partial_window", stat="state"),
    text="failed: the last day is partial; checkable with: a complete window",
)
PAUSE = "2026-11-20,,campaign,platform=iOS,,iOS paid acquisition: paid user acquisition paused"
PUSH = "2026-11-20,,campaign,platform=iOS,,iOS paid push: a new paid campaign"


def put(location, text):
    return recipes.Put(location=location, text=text)


def range_of(stat):
    return make("range", metric=M, win="W1", seg="all", stat=stat)


def gates_with(*puts, prepared=None):
    """The gates of the case after these entries are put into its ledger."""
    prepared = prepared or case()
    recipe = recipes.LedgerRecipe(put=puts)
    ledger = recipes.apply(prepared.ledger, recipe, windows=prepared.windows)
    return compute_gates(
        ledger, header=prepared.header, events=prepared.computed.events, has_brief=True
    )


def gate_of(gates, ev):
    return next(g for g in gates.events if g.ev == ev)


def numbered(lines, number):
    """The line of one condition in a gate line."""
    return next(line for line in lines if line.startswith(f"  {number} "))


def row_run(tmp_path, row):
    """The case with one more row in its log."""
    return prepare(ask(with_row(tmp_path, row)), QUOTES)


# ----------------------------------------------------------------------------- the states


def test_the_six_events_of_the_case_have_these_gate_states_and_only_ev5_is_offered():
    gates = case().gates

    assert {g.ev: g.state for g in gates.events} == STATES
    assert [g.ev for g in gates.events if g.open] == ["ev5"]
    assert offered_events(gates) == ("ev5",)
    assert {"run_check", "product_action"} <= set(gates.actions)


@pytest.mark.parametrize(
    ("puts", "ev", "state", "number", "reading"),
    [
        pytest.param(
            [FAILED_CHECK],
            "ev5",
            "closed at condition 1: a data check failed",
            1,
            "FAIL; partial window failed",
            id="a-check-failed",
        ),
        pytest.param(
            [put(range_of("position"), "within")],
            "ev5",
            "closed at condition 2: the move is not outside the usual range with the history an"
            " action needs",
            2,
            "FAIL; within, n 12, p_min 0.0769 (needs beyond_all, n of at least 4, p_min of at"
            " most 0.1)",
            id="within-the-usual-range",
        ),
        pytest.param(
            [], "ev1", SCOPE_MOVED, 3, "FAIL; scope_moved no", id="the-scope-did-not-move"
        ),
        pytest.param(
            [
                put(relation("platform=iOS", "ev5", "scope_moved"), "cannot_say"),
                put(relation("platform=iOS", "ev5", "scope_share"), ""),
            ],
            "ev5",
            SCOPE_MOVED,
            3,
            "FAIL; scope_moved cannot_say",
            id="the-scope-cannot-say",
        ),
        pytest.param(
            [],
            "ev2",
            NOT_BEFORE,
            4,
            "FAIL; the event does not precede the onset within 14 days",
            id="the-event-is-too-old",
        ),
        pytest.param(
            [put(relation("platform=iOS", "ev5", "onset"), "none")],
            "ev5",
            f"closed at condition 4: {NO_ONSET}",
            4,
            f"FAIL; {NO_ONSET}",
            id="no-onset",
        ),
        pytest.param(
            [put(relation("platform=iOS", "ev5", "onset"), "not_located")],
            "ev5",
            f"closed at condition 4: {NOT_LOCATED}",
            4,
            f"FAIL; {NOT_LOCATED}",
            id="an-onset-that-is-not-located",
        ),
        pytest.param(
            [put(relation("platform=iOS", "ev5", "scope_share"), "-10.0")],
            "ev5",
            "closed at condition 6: segment_holds_movement does_not_fit",
            6,
            "FAIL; segment_holds_movement does_not_fit (platform=iOS moved against the net change:"
            " -10.0% of it)",
            id="a-prediction-does-not-fit",
        ),
    ],
)
def test_the_first_condition_that_fails_closes_the_event_with_its_reason(
    puts, ev, state, number, reading
):
    gates = gates_with(*puts)

    lines = tables.gate_line(gates, ev, final=False)

    assert (gate_of(gates, ev).state, gate_of(gates, ev).open) == (state, False)
    assert numbered(lines, number) == f"  {number} {reading}"
    assert lines[0].endswith(f"gate.state {state}")


@pytest.mark.parametrize(
    ("puts", "open_"),
    [
        pytest.param([put(range_of("n"), "4")], True, id="n-at-n-min"),
        pytest.param([put(range_of("n"), "3")], False, id="n-below-n-min"),
        pytest.param([put(range_of("p_min"), "0.1000")], True, id="p-min-at-p-min-act"),
        pytest.param([put(range_of("p_min"), "0.1001")], False, id="p-min-above-p-min-act"),
        pytest.param(
            [put(relation("platform=iOS", "ev5", "scope_share"), "-9.9")],
            True,
            id="a-share-above-minus-the-floor",
        ),
        pytest.param(
            [put(relation("platform=iOS", "ev5", "scope_share"), "-10.0")],
            False,
            id="a-share-at-minus-the-floor",
        ),
    ],
)
def test_ev5_stays_open_at_each_boundary_of_the_conditions_and_closes_beyond_it(puts, open_):
    assert gate_of(gates_with(*puts), "ev5").open is open_


def test_a_headline_with_no_relations_closes_every_event_before_any_other_rule():
    prepared = case()
    retention = replace(prepared.header, headline="retention")
    gates = compute_gates(
        prepared.ledger, header=retention, events=prepared.computed.events, has_brief=True
    )

    assert {g.state for g in gates.events} == {RELATIONS}
    assert {g.rivals for g in gates.events} == {()}
    assert {g.unread for g in gates.events} == {()}


def test_a_ratio_headline_has_no_relations_and_says_the_rival_was_not_computed(tmp_path):
    gates = ratio_run(tmp_path).gates

    assert [(g.ev, g.state, g.rival) for g in gates.events] == [
        ("ev1", RELATIONS, "acquisition: not computed")
    ]


def test_a_day_pair_closes_the_events_that_have_a_product_test_and_the_holiday_keeps_its_reason(
    tmp_path,
):
    gates = day_pair_run(tmp_path).gates

    assert {g.ev: g.state for g in gates.events} == {
        **{f"ev{n}": DAY_PAIR for n in range(1, 6)},
        "ev6": HOLIDAY,
    }
    assert {g.rival for g in gates.events} == {"acquisition: not computed"}


def test_a_failed_check_leaves_the_rival_not_read_and_nothing_unread():
    gates = gates_with(FAILED_CHECK)
    texts = {f.location: f.text for f in gate_facts(gates)}

    assert {(g.rival, g.unread) for g in gates.events} == {("acquisition: not read", ())}
    assert {texts[make("gate", ev=g.ev, stat="unread")] for g in gates.events} == {"nothing"}


@pytest.mark.parametrize(
    ("row", "state", "rivals"),
    [
        pytest.param(PAUSE, CAMPAIGN, ["acquisition", "ev4", "ev5"], id="a-campaign-that-pauses"),
        pytest.param(PUSH, "open", ["acquisition", "ev4", "ev5"], id="a-campaign-that-does-not"),
    ],
)
def test_a_campaign_has_a_product_test_only_when_its_text_holds_no_pause_word(
    tmp_path, row, state, rivals
):
    gates = row_run(tmp_path, row).gates

    assert gate_of(gates, "ev7").state == state
    assert [r.ev for r in gate_of(gates, "ev7").rivals] == rivals


def test_a_scope_that_is_no_column_of_the_table_has_no_relation_and_no_share(tmp_path):
    gates = row_run(tmp_path, "2026-11-20,,release,region=EU,,EU patch: a fix").gates

    ev7 = gate_of(gates, "ev7")
    lines = tables.gate_line(gates, "ev7", final=False)

    assert ev7.state == f"closed at condition 3: {SHARE}"
    assert [(f.predicts, f.state, f.unread) for f in ev7.fits] == [
        ("segment_holds_movement", "cannot_say", SHARE),
        ("rate_moves_with_movement", "cannot_say", SHARE),
    ]
    assert numbered(lines, 3) == f"  3 FAIL; not read ({ev7.state})"
    assert numbered(lines, 4) == f"  4 FAIL; not read ({ev7.state})"
    assert ev7.unread.count(SHARE) == 1  # two fits say it, and it is said once


@pytest.mark.parametrize(
    ("kind_", "text", "new_players", "closed"),
    [
        pytest.param("release", "iOS 3.4: a release", "cannot_say", None, id="a-release"),
        pytest.param("holiday", "Thanksgiving", "cannot_say", HOLIDAY, id="a-holiday"),
        pytest.param("campaign", "Halloween event", "cannot_say", None, id="a-campaign"),
        pytest.param(
            "campaign",
            "Halloween event: paid acquisition halted",
            "cannot_say",
            CAMPAIGN,
            id="a-campaign-with-a-pause-word",
        ),
        pytest.param(
            "campaign", "Halloween event", "fits", CAMPAIGN, id="a-campaign-whose-fit-fits"
        ),
    ],
)
def test_the_product_test_of_an_event_follows_its_cause_kind_its_words_and_its_own_fit(
    kind_, text, new_players, closed
):
    event = replace(case().computed.events[0], kind=kind_, text=text)
    fits = (
        Fit(
            predicts="new_players_move_with_movement",
            state=new_players,
            unread=None,
            reads=(),
            scope="all",
            detail="",
        ),
    )

    assert product_test_state(event, fits) == closed


# ----------------------------------------------------------------------------- fits and rivals


@pytest.mark.parametrize(
    ("ev", "expected"),
    [
        pytest.param(
            "ev5",
            [
                (
                    "segment_holds_movement",
                    SAME_SIGN,
                    None,
                    "predicted by any cause confined to platform=iOS",
                ),
                ("rate_moves_with_movement", "cannot_say", RETENTION, RETENTION),
            ],
            id="a-scope-with-a-share",
        ),
        pytest.param(
            "ev1",
            [
                ("segment_holds_movement", "cannot_say", SHARE, SHARE),
                ("rate_moves_with_movement", "cannot_say", RETENTION, RETENTION),
            ],
            id="a-withheld-share",
        ),
        pytest.param(
            "ev3",
            [
                ("segment_holds_movement", "cannot_say", SHARE, SHARE),
                ("new_players_move_with_movement", "cannot_say", NEW_PLAYERS, NEW_PLAYERS),
            ],
            id="a-campaign",
        ),
        pytest.param(
            "ev6", [("segment_holds_movement", "cannot_say", SHARE, SHARE)], id="a-holiday"
        ),
    ],
)
def test_an_event_has_a_fit_for_each_prediction_its_cause_kind_allows_but_none(ev, expected):
    gates = case().gates

    fits = gate_of(gates, ev).fits

    assert [(f.predicts, f.state, f.unread, f.detail) for f in fits] == expected


def test_the_fit_of_an_event_reads_the_entries_of_its_relation_and_nothing_else():
    prepared = case()
    ids = {e.location: e.id for e in prepared.ledger}
    share = gate_of(prepared.gates, "ev5").fits[0]

    assert share.reads == (
        ids[relation("platform=iOS", "ev5", "scope_share")],
        ids[relation("platform=iOS", "ev5", "scope_share_base")],
    )
    assert share.scope == "platform=iOS"


@pytest.mark.parametrize("moved", ["no", "cannot_say"])
def test_a_scope_that_did_not_move_with_the_net_change_is_never_read_as_the_same_sign(moved):
    # the share of ev5 (107.5%) is above its share of the base (71.2%), but the scope is not moved
    gates = gates_with(put(relation("platform=iOS", "ev5", "scope_moved"), moved))

    share = gate_of(gates, "ev5").fits[0]

    assert (share.predicts, share.state, share.unread) == (
        "segment_holds_movement",
        "cannot_say",
        SHARE,
    )


@pytest.mark.parametrize("kind_", CAUSE_KINDS)
def test_the_distinguishing_predictions_are_the_kinds_own_but_the_share_and_none(kind_):
    expected = {
        "release_content": ("rate_moves_with_movement",),
        "acquisition": ("new_players_move_with_movement",),
        "campaign": ("new_players_move_with_movement",),
    }

    assert hypotheses.distinguishing(kind_) == expected.get(kind_, ())


def test_the_rivals_of_a_release_are_acquisition_first_and_the_events_of_other_kinds_near_it():
    gates = case().gates

    assert [(r.ev, r.cause_kind, r.predicts) for r in gate_of(gates, "ev5").rivals] == [
        ("acquisition", "acquisition", "new_players_move_with_movement")
    ]
    window = gate_of(gates, "ev3").rivals
    release = ("release_notes", "sdk_changelog")
    assert [(r.ev, r.cause_kind, r.predicts, r.fit.state, r.sources) for r in window] == [
        (
            "acquisition",
            "acquisition",
            "new_players_move_with_movement",
            "cannot_say",
            ("acquisition_calendar", "marketing_calendar", "store_listing_history"),
        ),
        ("ev4", "release_content", "rate_moves_with_movement", "cannot_say", release),
        ("ev5", "release_content", "rate_moves_with_movement", "cannot_say", release),
    ]


@pytest.mark.parametrize(
    ("row", "rivals"),
    [
        pytest.param(PUSH, ["acquisition", "ev7"], id="a-campaign-in-the-window"),
        pytest.param(
            "2026-11-23,,campaign,all,,Black Friday: a sale",
            ["acquisition", "ev7"],
            id="a-campaign-on-the-onset-day",
        ),
        pytest.param(
            "2026-11-24,,campaign,all,,Black Friday: a sale",
            ["acquisition"],
            id="a-campaign-the-day-after-the-onset",
        ),
        pytest.param(
            "2026-11-05,2026-11-09,campaign,all,,Halloween again: a push",
            ["acquisition", "ev7"],
            id="a-campaign-that-ends-14-days-before-the-onset",
        ),
        pytest.param(
            "2026-11-05,2026-11-08,campaign,all,,Halloween again: a push",
            ["acquisition"],
            id="a-campaign-that-ends-15-days-before-the-onset",
        ),
        pytest.param(
            "2026-11-20,,release,platform=iOS,,iOS 3.4.1: a patch",
            ["acquisition"],
            id="an-event-of-the-same-cause-kind",
        ),
        pytest.param(
            "2026-11-20,,holiday,all,,Black Friday: a holiday",
            ["acquisition"],
            id="an-event-with-no-distinguishing-prediction",
        ),
    ],
)
def test_the_candidate_window_of_the_rivals_is_the_14_days_up_to_the_onset(tmp_path, row, rivals):
    gates = row_run(tmp_path, row).gates

    assert [r.ev for r in gate_of(gates, "ev5").rivals] == rivals


# ----------------------------------------------------------------------------- the entries


@pytest.mark.parametrize(
    ("ev", "rival", "unread"),
    [
        pytest.param(
            "ev5", ACQUISITION_RIVAL, f"{NOT_CHECKABLE}, {RETENTION}", id="the-open-event"
        ),
        pytest.param(
            "ev1",
            ACQUISITION_RIVAL,
            f"{NOT_CHECKABLE}, {SHARE}, {RETENTION}",
            id="a-withheld-share",
        ),
        pytest.param(
            "ev3",
            f"{ACQUISITION_RIVAL} / ev4 (release_content): {RELEASE_RIVAL}"
            f" / ev5 (release_content): {RELEASE_RIVAL}",
            f"{NOT_CHECKABLE}, {SHARE}, {NEW_PLAYERS}",
            id="a-campaign-with-two-rivals",
        ),
    ],
)
def test_each_event_has_three_gate_entries_with_its_state_its_rivals_and_what_was_not_read(
    ev, rival, unread
):
    ledger = case().ledger
    texts = {e.location: e.text for e in ledger}

    found = [texts[make("gate", ev=ev, stat=stat)] for stat in ("state", "rival", "unread")]

    assert found == [STATES[ev], rival, unread]


def test_the_gate_entries_come_after_every_other_family_three_for_each_event_in_log_order():
    entries = list(case().ledger)
    gate = [e for e in entries if family_of(e.location) == "gate"]

    assert entries[-len(gate) :] == gate
    assert [e.location for e in gate] == [
        make("gate", ev=f"ev{n}", stat=stat)
        for n in range(1, 7)
        for stat in ("state", "rival", "unread")
    ]


def test_new_players_not_read_is_a_blocker_while_the_rival_acquisition_cannot_say():
    gates = case().gates
    found = [b for b in gates.blockers if b.code == "new_players_not_read"]

    assert [(b.where, b.text) for b in found] == [
        (
            "",
            "new players were not read: the prediction new_players_move_with_movement is"
            " cannot_say",
        )
    ]
    assert [b.code for b in gates.blockers][-4:] == [
        "overlaps",
        "overlaps",
        "new_players_not_read",
        "time_of_year",
    ]
    assert "new_players_not_read" not in {b.code for b in case(log=False).gates.blockers}


# ----------------------------------------------------------------------------- the lines


def test_the_gate_line_of_the_open_event_has_seven_conditions_and_line_7_is_discharged_at_the_end():
    gates = case().gates

    assert tables.gate_line(gates, "ev5", final=False) == EV5
    assert tables.gate_line(gates, "ev5", final=True) == EV5_FINAL
    assert [(c.number, c.state) for c in gate_of(gates, "ev5").conditions] == [
        (1, "pass"),
        (2, "pass"),
        (3, "pass"),
        (4, "pass"),
        (5, "sentence"),
        (6, "pass"),
        (7, "order"),
    ]


def test_a_rival_that_still_fits_is_said_so_in_the_final_line():
    gates = case().gates
    ev5 = gate_of(gates, "ev5")
    rival = ev5.rivals[0]
    fits = replace(rival.fit, state="fits", unread=None, detail="the new players rose with it")
    held = replace(
        gates,
        events=tuple(
            replace(g, rivals=(replace(rival, fit=fits),)) if g.ev == "ev5" else g
            for g in gates.events
        ),
    )

    assert tables.gate_line(held, "ev5", final=True)[-1] == (
        "  7 discharged by a recommendation (`gate.rival`), not by a reading: rival acquisition"
        " still fits (the new players rose with it)"
    )


@pytest.mark.parametrize(
    ("ev", "header"),
    [
        pytest.param(
            "ev1",
            f"ev1 Android 3.1 (release, scope platform=Android): gate.state {SCOPE_MOVED}",
            id="ev1",
        ),
        pytest.param(
            "ev3", f"ev3 Halloween event (campaign, scope all): gate.state {NOT_BEFORE}", id="ev3"
        ),
        pytest.param(
            "ev6", f"ev6 US Thanksgiving (holiday, scope all): gate.state {HOLIDAY}", id="ev6"
        ),
    ],
)
def test_a_closed_event_prints_its_state_without_the_tail_and_always_seven_conditions(ev, header):
    lines = tables.gate_line(case().gates, ev, final=False)

    assert lines[0] == header
    assert [line[2] for line in lines if re.match(r"  \d ", line)] == list("1234567")


@pytest.mark.parametrize("ev", ["ev1", "ev4"])
def test_an_event_on_a_series_that_never_fell_reads_that_no_onset_was_found(ev):
    """Android has onset `none` in the case, and its relations say `in_window` no: the line reads
    the onset and not the window, and not the onset that is not located, which a move that began
    before the base window has."""
    lines = tables.gate_line(case().gates, ev, final=False)

    assert numbered(lines, 4) == f"  4 FAIL; {NO_ONSET}"


def test_the_statement_names_the_events_by_id_kind_and_state_and_never_by_the_logs_words():
    kinds = {"ev3": "campaign", "ev6": "holiday"}

    lines = statement(case().gates)

    assert lines[-6:] == [
        f"{ev} ({kinds.get(ev, 'release')}): gate.state {state}"
        + (OPEN_TAIL if state == "open" else "")
        for ev, state in STATES.items()
    ]


# A plain line, and the one line that holds a code span of code's own: `gate.rival`.
SAFE_LINES = [("text", [], []), ("text", ["`", "`"], [])]


@pytest.mark.parametrize("name", HOSTILE)
def test_the_words_of_the_log_and_the_brief_reach_the_report_escaped_and_never_the_statement(name):
    """The text is the event's name and scope and the quote that the brief names it by."""
    prepared, text = case(), HOSTILE[name]
    ev5 = replace(
        prepared.computed.events[4],
        name=text,
        text=f"{text}: x",
        scope=Scope(pairs=(("platform", text),)),
    )
    events = (*prepared.computed.events[:4], ev5, prepared.computed.events[5])
    recipe = recipes.LedgerRecipe(
        put=(
            put(make("premise", stat="cause_text"), text),
            put(
                make("event", ev="ev5", stat="description"),
                f"ev5 | 2026-11-23 | release | platform=iOS | {text}: x",
            ),
        )
    )
    ledger = recipes.apply(prepared.ledger, recipe, windows=prepared.windows)
    gates = compute_gates(ledger, header=prepared.header, events=events, has_brief=True)
    lines = [
        *tables.gate_line(gates, "ev5", final=False),
        *tables.gate_line(gates, "ev5", final=True),
    ]
    named = tables.named_cause_row(ledger, gates)

    assert shape("\n".join(named)) == [("item", [], [])]
    assert all(entry in SAFE_LINES for entry in shape("\n".join(lines)))
    assert not any(
        unicodedata.category(c) in INVISIBLE for c in "\n".join([*lines, *named]) if c != "\n"
    )
    assert text not in "\n".join(statement(gates))


# ----------------------------------------------------------------------------- the report


def run_of(prepared):
    return Diagnosis(
        header=prepared.header,
        records=(),
        ledger=prepared.ledger,
        computed=prepared.computed,
        gates=prepared.gates,
        closed=None,
        kept=None,
        dropped=(),
        questions=(),
        logs=(),
        parameters=PARAMETERS,
        no_model=False,
        replay_origin="hand-written",
    )


def printed(*sentences):
    return render_markdown(replace(run_of(case()), kept=DraftReport(sentences=sentences)))


def test_the_gate_line_of_every_event_is_printed_under_what_coincides_after_the_events_table():
    gates = case().gates
    markdown = printed()

    assert section(markdown, "What coincides") == [
        *tables.events_table(case().ledger),
        *(line for g in gates.events for line in ["", *tables.gate_line(gates, g.ev, final=False)]),
    ]


def test_a_kept_action_is_followed_by_the_gate_line_of_its_event_and_a_free_text_one_by_a_notice():
    act = {"cause_kind": "release_content", "segment": "platform=iOS", "event": "ev5"}
    check = say(1, "recommendations", "Run a check.", action="run_check", **act)
    product = say(2, "recommendations", "Do it.", action="product_action", **act)
    bare = say(3, "recommendations", "Do that.", action="product_action")
    monitor = say(4, "recommendations", "Watch it.", action="monitor")

    markdown = printed(product, bare, monitor, check)

    gate = tables.gate_line(case().gates, "ev5", final=True)
    assert section(markdown, "Recommendations") == [
        "- S4 (acts): Watch it.",
        "- S1 (acts, platform=iOS, ev5): Run a check.",
        "",
        *gate,
        "- S2 (acts, platform=iOS, ev5): Do it.",
        f"  {NOTICE}",
        "",
        *gate,
        "- S3 (acts): Do that.",
        f"  {NOTICE}",
    ]


@pytest.mark.parametrize(
    ("rows", "row"),
    [
        pytest.param(
            None,
            '- named cause: "the new tutorial that shipped in iOS 3.4 caused it"; resolved event:'
            " ev5 (iOS 3.4); fits: "
            f"segment_holds_movement {SAME_SIGN} (predicted by any cause confined to platform=iOS);"
            f" rate_moves_with_movement cannot_say ({RETENTION})",
            id="one-event-is-named",
        ),
        pytest.param(
            "2026-11-20,,release,platform=iOS,,iOS 3.4: a second row",
            '- named cause: "the new tutorial that shipped in iOS 3.4 caused it"; resolved event:'
            " none (matches: ev5, ev7)",
            id="two-events-have-the-name",
        ),
    ],
)
def test_the_premise_opens_with_the_named_cause_the_quote_its_event_and_the_fits(
    tmp_path, rows, row
):
    prepared = case() if rows is None else row_run(tmp_path, rows)

    markdown = render_markdown(run_of(prepared))

    assert tables.named_cause_row(prepared.ledger, prepared.gates) == [row]
    assert section(markdown, "Premise") == [row]
    assert headings(markdown).index("## Premise") < headings(markdown).index("## What moved")


def test_a_run_without_a_log_prints_no_gate_line_and_resolves_no_event_for_the_named_cause():
    prepared = case(log=False)

    markdown = render_markdown(run_of(prepared))

    assert "gate.state" not in markdown
    assert tables.named_cause_row(prepared.ledger, prepared.gates) == [
        '- named cause: "the new tutorial that shipped in iOS 3.4 caused it"; resolved event: none'
    ]


def test_a_brief_that_names_no_cause_has_no_named_cause_row():
    prepared = prepare(ask(file_set("A")), replace(QUOTES, cause=""))

    assert tables.named_cause_row(prepared.ledger, prepared.gates) == []
```

### Step 4 — run the tests and lint and watch them pass

```text
$ python -m pytest tests/test_gate_states_retention.py tests/test_report_sections.py tests/test_gate_states.py -q
........................................................................ [ 38%]
........................................................................ [ 76%]
.............................................                            [100%]
189 passed in 0.XXs
```

```text
$ python -m pytest tests/test_gate_seeds.py -q
......                                                                   [100%]
6 passed in 0.XXs
```

```text
$ python -m pytest tests/test_rules.py -q
........................................................................ [ 45%]
........................................................................ [ 91%]
..............                                                           [100%]
158 passed in 0.XXs
```

```text
$ ruff check src/analyst_iv_diagnose/hypotheses.py src/analyst_iv_diagnose/gates.py tests/test_gate_states_retention.py tests/test_gate_seeds.py tests/test_report_sections.py tests/test_gate_states.py
All checks passed!
```

The rules file adds 21 of the contract's example sentences, which brings the count that the rule files hold to 127 of 165 and leaves the rows of the battery at the 6 of the 9 that it held. The whole suite and the linter over everything built so far, which also run the scaffold's guard over the new files (nothing here imports Referee, numpy, scipy or yaml, and the only names taken from slice 1 are the ones the guard allows), are the last command; its output is not quoted, since it changes with every task.

```bash
python -m pytest -q && ruff check src tests
```

### Step 5, evidence (a record, not a step)

The writers made **43 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. Every one was refused by at least one test.
The changes are to the point estimate against the interval (which decides, a bound of exactly zero on either side, a provisional cell, the sign of the same-sign state), to the words of a contrast (its sign and its last cohort day), to the phrase of a contrast that was not read, to the floors of the rate term and of the installs and the sign of the rate term, to the installs (the lifecycle read first, below or above the base week, the wording of the final text), to the segment (which reading a headline takes, the age of its split, the state of its cell), to the event whose contrast is read, to each blocker (what raises it, which events get it, its days), to the campaign state, to the age that the range and the premise read, to the rounding and the sign of the points in the words of a fit, to the entries that the total of the case is read from and to the words of condition 4 for an onset that is `none` and for one that is not located, with the blocker that only the second raises.

Four example sentences of the contract are not rows of `contrast.json`: the D8 hypothesis and the two that edit the installs (`installs_up`, `installs_small`) can neither fail nor pass for the reason they stand for, since the harness keeps the gates of the case for a ledger recipe, and the closed gate at condition 4 repeats the row of `reasons.json` that has the case with no table. The rule each stands for is still refused when the code is broken: the D8 gate of a hypothesis by `tests/test_verify_gates.py` and the order rule's skip of a rival that does not fit by `tests/test_reasons_step5.py` (two of the changes above were made to show it). A fifth, the holdout beside a logged campaign, replaced the older wording of the same example in `reasons.json`, and one row of the report-section test, the fit line of a fit that read nothing, repeated the line of the segment whose share is withheld (the third change made to show it).

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/src/analyst_iv_diagnose/hypotheses.py analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py analyst-iv-diagnose/tests/test_gate_states_retention.py analyst-iv-diagnose/tests/test_gate_seeds.py analyst-iv-diagnose/tests/data/rules/contrast.json analyst-iv-diagnose/tests/data/rules/reasons.json analyst-iv-diagnose/tests/test_report_sections.py analyst-iv-diagnose/tests/test_gate_states.py &&
  git commit -m "feat(analyst-iv-diagnose): read the retention contrast and the installs in the fits and the gate states"
)
```

**Limits.**
- No real retention export or model has been used. The case's tables are synthetic, and the planted causes are the two-week table with the counts of one segment scaled by hand, on D1 only (D7 of the case is not observable), so how a cohort step and a period step differ at D7 is not tested.
- The installs fit is decided on the percent that the entry prints, so a change of 9.996% prints as -10.00 and counts as at the floor; the lifecycle's fit, for the whole, is decided on its two counts.
- The words of a segment's rate change and of its rate term, and the entries that each fit lists as read, are this task's own; the contract words the contrast and the installs only.
- Only seeds 44, 1 and 2 run on the two-week table, and no seed on the six-week table, where condition 6 closes ev5 on the case's own figures; whether it does on every seed is not known.
- A retention headline closes every event before a fit is read, so the rate term of a segment is read only for a hypothesis that names no event.
- Rows whose fixture is a ledger edit that changes what the gates read (a rise of the installs, a range that is within) cannot fail or pass a rule of the run, because the harness keeps the gates of the case for them; the rules they stand for are tested by hand-built gates in earlier tasks.
- The points in the words of a fit are rounded half up, as the entries are; the smallest p of the range in the gate lines (`p_min`, written with `:.4f`) is still rounded half to even, which differs from the entry only for a tie, such as 1/32 with 31 earlier changes (printed 0.0312, entry 0.0313).
- The words for an onset that is `none` are the plan's: the contract gives words to `not_located` only. They say that the series does not move in the headline's direction on any day of the pair, which is what `none` means when no day qualifies; the rule also returns `none` when a day of the 42 it needs is missing from the series, and the line then says the same. A series with a missing day is not in the case's files and is not tested.
- The changes of Step 5 are hand-made and not exhaustive.
