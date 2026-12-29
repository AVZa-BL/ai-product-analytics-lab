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
