"""The data gate: the blockers with their text and the input that clears them, the checks read back
from the entries of the ledger, the premise state and the actions that the checks allow.

The case's own files are the fixture of the first run, and the hole is cut from them. The tables of
the rows that give a dimension its blockers are written in the test.
"""

from dataclasses import replace

import pytest
from analyst_iv_diagnose.ledger import Ledger

from analyst_iv_diagnose.computed_table import Computed, facts, withheld_ids, words_fact
from analyst_iv_diagnose.decompose import analyse
from analyst_iv_diagnose.gates import (
    ACTIONS,
    BLOCKER_CODES,
    TABLE_NOT_SHOWN,
    blockers_printed,
    compute_gates,
    gate_facts,
)
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.periods import build_windows
from analyst_iv_diagnose.quality import CHECK_NAMES, run_checks
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

CODES = (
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
# The codes that a table gives, and the actions that the checks allow: a later step adds the codes
# and the actions that the ranges and the events decide, and these tests do not look at those.
GIVEN_BY_A_TABLE = {
    "check_failed",
    "check_not_checkable",
    "shares_withheld",
    "no_segment_above_floor",
    "segments_outside_top",
    "time_of_year",
}
ALLOWED_BY_CHECKS = ("provide_data", "rerun_when_complete", "fix_tracking")
THE_CORRECTED_INPUT = "the corrected input"


def test_the_table_has_the_23_codes_in_order_each_with_its_text_and_the_input_that_clears_it():
    assert BLOCKER_CODES == CODES  # typed again here, by hand
    assert tuple(TABLE_NOT_SHOWN) == CODES
    for code, (text, clears) in TABLE_NOT_SHOWN.items():
        assert text.strip(), code
        assert clears.strip(), code


def test_the_seven_actions_are_in_the_order_in_which_they_are_offered():
    assert ACTIONS == (
        "provide_data",
        "rerun_when_complete",
        "fix_tracking",
        "monitor",
        "investigate",
        "run_check",
        "product_action",
    )


@pytest.fixture(scope="module")
def header_read():
    path = file_set("A")["header"]
    return read_header(path.read_text(), source=path.name, flags={})


@pytest.fixture(scope="module")
def header(header_read):
    return header_read.header


@pytest.fixture(scope="module")
def windows(header):
    return build_windows(header.current, header.base, header.basis)


@pytest.fixture(scope="module")
def case_lines():
    return file_set("A")["breakdown"].read_text().splitlines()


@pytest.fixture(scope="module")
def case(header_read, windows, case_lines):
    return run("\n".join(case_lines) + "\n", header_read, windows)


def run(text, header_read, windows, aggregation=None):
    """The checks, and the ledger of a run on this breakdown: the entries of the header, then the
    computed ones, withheld as the failed checks and the floors say."""
    header = replace(header_read.header, aggregation=aggregation or header_read.header.aggregation)
    data = read_breakdown(read_table("breakdown.csv", text.encode()), header)
    checks = run_checks(header, windows, data)
    analysis = analyse(data, windows, header)
    computed = Computed(
        header=header,
        windows=windows,
        checks=checks,
        movements=(analysis.movement,),
        additive=analysis.additive,
    )
    ledger = Ledger().extended(header_read.facts).extended(facts(computed))
    return checks, ledger.withhold(withheld_ids(ledger, computed))


def gates_of(ledger, header, *, has_brief=False):
    return compute_gates(ledger, header=header, events=(), has_brief=has_brief)


def blockers(gates):
    """The (code, where, text, clears) of the blockers that a table gives, in the order printed."""
    return [
        (b.code, b.where, b.text, b.clears)
        for b in blockers_printed(gates)
        if b.code in GIVEN_BY_A_TABLE
    ]


def allowed_by_checks(gates):
    return [action for action in gates.actions if action in ALLOWED_BY_CHECKS]


UNREAD = [
    (
        "check_not_checkable",
        "partial_window",
        "the check partial window could not be run: data_through is not given:"
        " date arithmetic alone cannot show that the last day is complete",
        "data_through in the header",
    ),
    (
        "check_not_checkable",
        "late_arriving_data",
        "the check late-arriving data could not be run:"
        " no input of version 1 carries ingestion times",
        "ingestion times or an earlier export",
    ),
    (
        "check_not_checkable",
        "definition_or_tracking_change",
        "the check definition or tracking change could not be run: no change log was given",
        "a definition_change or tracking_change row in the change log",
    ),
    (
        "check_not_checkable",
        "players_tie_out",
        "the check players tie-out could not be run: no players file was given",
        "a players file and a matching breakdown",
    ),
]
NOT_ASSESSED = (
    "time_of_year",
    "",
    "time of year was not assessed",
    "not assessed: no annual seasonality or holiday model",
)


def test_the_case_has_four_checks_to_provide_and_the_notice_that_time_of_year_was_not_assessed(
    case, header
):
    checks, ledger = case

    gates = gates_of(ledger, header)

    assert gates.checks == checks
    assert blockers(gates) == [*UNREAD, NOT_ASSESSED]
    assert allowed_by_checks(gates) == ["provide_data"]
    assert (gates.premise_state, gates.events, gate_facts(gates)) == ("no brief", (), ())


def test_a_hole_in_the_table_fails_two_checks_that_ask_for_the_corrected_input_and_fix_tracking(
    header_read, windows, case_lines
):
    lines = [line for line in case_lines if not line.startswith("2026-11-20,Android,ROW,")]

    checks, ledger = run("\n".join(lines) + "\n", header_read, windows)

    gates = gates_of(ledger, header_read.header)
    assert gates.checks == checks
    assert [check.name for check in checks if check.state == "failed"] == [
        "rows_complete",
        "parts_sum_to_total",
    ]
    assert blockers(gates) == [
        (
            "check_failed",
            "rows_complete",
            "the check missing or duplicate rows failed:"
            " 2026-11-20 has no row for platform=Android;country=ROW",
            THE_CORRECTED_INPUT,
        ),
        (
            "check_failed",
            "parts_sum_to_total",
            "the check parts sum to total failed:"
            " the parts of 2026-11-20 do not sum to the (total) row",
            THE_CORRECTED_INPUT,
        ),
        *UNREAD,
        NOT_ASSESSED,
    ]  # the withheld shares of the dimensions give no blocker of their own
    assert allowed_by_checks(gates) == ["provide_data", "fix_tracking"]


def weeks(base, current, columns="platform"):
    """A breakdown of the case's two weeks, one period each, with its (total) row: a cell (its
    dimension values joined by commas) and its value in each week."""
    lines = [f"period,{columns},value"]
    total = ",".join(["(total)"] * (columns.count(",") + 1))
    for period, cells in (("2026-W47", base), ("2026-W48", current)):
        lines += [f"{period},{cell},{value}" for cell, value in cells.items()]
        lines.append(f"{period},{total},{sum(cells.values())}")
    return "\n".join(lines) + "\n"


TWENTY = [f"p{n:02d}" for n in range(20)]
ELEVEN = TWENTY[:11]
PAIRS = [f"{p},c{p[1:]}" for p in ELEVEN]  # eleven platforms and eleven countries, one cell each
DIMENSIONS = [
    pytest.param(
        weeks({p: 100 for p in ELEVEN}, {p: 200 if p == "p00" else 101 for p in ELEVEN}),
        [
            (
                "segments_outside_top",
                "platform",
                "platform has 11 values; 1 are outside the top 10",
                "none: the printed table holds every row",
            )
        ],
        id="one-value-outside-the-top-and-a-segment-above-the-floor",
    ),
    pytest.param(
        weeks({"A": 100, "B": 100}, {"A": 200, "B": 5}),
        [
            (
                "shares_withheld",
                "platform",
                "the shares of platform are withheld:"
                " the net change is small against the gross movements",
                "none: a reading rule",
            )
        ],
        id="a-net-change-of-5-against-a-gross-movement-of-195",
    ),
    pytest.param(
        weeks({p: 100 for p in TWENTY}, {p: 101 for p in TWENTY}),
        [
            (
                "no_segment_above_floor",
                "platform",
                "no segment of platform reaches the share floor",
                'none: "no single segment accounts for the change"',
            ),
            (
                "segments_outside_top",
                "platform",
                "platform has 20 values; 10 are outside the top 10",
                "none: the printed table holds every row",
            ),
        ],
        id="twenty-segments-that-add-a-twentieth-each-and-the-rest-above-the-floor",
    ),
    pytest.param(
        weeks(
            {pair: 100 for pair in PAIRS},
            {pair: 200 if pair == PAIRS[0] else 101 for pair in PAIRS},
            "platform,country",
        ),
        [
            (
                "segments_outside_top",
                dim,
                f"{dim} has 11 values; 1 are outside the top 10",
                "none: the printed table holds every row",
            )
            for dim in ("platform", "country")
        ],
        id="two-dimensions-each-with-a-value-outside-the-top-in-the-order-of-the-columns",
    ),
]


@pytest.mark.parametrize(("table", "expected"), DIMENSIONS)
def test_a_dimension_gives_its_blockers(header_read, windows, table, expected):
    _, ledger = run(table, header_read, windows, aggregation="as_given")

    gates = gates_of(ledger, header_read.header)

    assert blockers(gates) == [*UNREAD, *expected, NOT_ASSESSED]


def test_a_split_of_the_base_window_gives_no_blocker(case, header):
    _, ledger = case
    base_window = [
        words_fact(
            make("split", metric=header.metric, win="W0", dim="platform", seg="all", stat=stat),
            text,
        )
        for stat, text in (("shares_withheld", "yes"), ("cuts", "3"))
    ]

    gates = gates_of(ledger.extended(base_window), header)

    assert blockers(gates) == [*UNREAD, NOT_ASSESSED]


@pytest.mark.parametrize(
    ("has_brief", "premise", "state"),
    [
        pytest.param(False, False, "no brief", id="no-brief"),
        pytest.param(True, False, "none", id="a-brief-that-gave-no-premise"),
        pytest.param(True, True, "read", id="a-brief-with-a-premise"),
    ],
)
def test_the_premise_state_follows_the_brief_and_the_premise_entries(
    case, header, has_brief, premise, state
):
    _, ledger = case
    if premise:
        ledger = ledger.extended([words_fact(make("premise", stat="size_brief"), "8%")])

    assert gates_of(ledger, header, has_brief=has_brief).premise_state == state


def with_states(ledger, states):
    """The ledger as a recipe edits it: the check entries of these names hold these texts."""
    texts = {make("check", name=name, stat="state"): text for name, text in states.items()}
    return Ledger(replace(entry, text=texts.get(entry.location, entry.text)) for entry in ledger)


PARTIAL = (
    "failed: as_of 2026-11-29 is not after the last day 2026-11-29;"
    " checkable with: data_through in the header"
)


@pytest.mark.parametrize(
    ("states", "actions"),
    [
        pytest.param(
            {"partial_window": PARTIAL},
            ["provide_data", "rerun_when_complete"],
            id="a-partial-window-is-run-again-when-complete",
        ),
        pytest.param(
            {name: "passed" for name in CHECK_NAMES},
            [],
            id="checks-that-all-passed-allow-none-of-them",
        ),
    ],
)
def test_the_actions_follow_the_states_of_the_checks(case, header, states, actions):
    _, ledger = case

    gates = gates_of(with_states(ledger, states), header)

    assert allowed_by_checks(gates) == actions


def test_a_reason_that_quotes_a_cell_may_hold_a_semicolon_and_a_line_break(case, header):
    _, ledger = case
    reason = 'no row for platform="a; b\nc"'
    text = f"failed: {reason}; checkable with: {THE_CORRECTED_INPUT}"

    gates = gates_of(with_states(ledger, {"rows_complete": text}), header)

    check = next(check for check in gates.checks if check.name == "rows_complete")
    assert (check.state, check.reason, check.needs) == ("failed", reason, THE_CORRECTED_INPUT)


def test_a_ledger_that_holds_no_check_entry_is_refused_not_read_as_clear(header_read, header):
    ledger = Ledger().extended(header_read.facts)

    with pytest.raises(ValueError, match="window_shape"):
        gates_of(ledger, header)


@pytest.mark.parametrize(
    "text",
    [
        pytest.param("", id="a-blank-entry"),
        pytest.param("failed: no input is named", id="a-failure-that-names-no-input"),
        pytest.param("passed: with a reason", id="a-pass-with-a-reason"),
    ],
)
def test_a_check_entry_that_is_not_in_the_words_of_the_checks_is_refused(case, header, text):
    _, ledger = case

    with pytest.raises(ValueError, match="partial_window"):
        gates_of(with_states(ledger, {"partial_window": text}), header)
