"""The actions that the checks, the range of the headline and the open events allow, and the
statement of the gates that the prompt holds.

The case is run as the command runs it. A state that the case does not reach is the case's ledger
with the text of some entries of its checks or of the range of its total changed, as the verifier's
fixtures edit it; the events are written in the test. Nothing needs a network, a key or a model.
"""

from dataclasses import replace

import pytest

from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.gates import (
    ACTION_RULES,
    ACTIONS,
    EventGate,
    allowed_actions,
    compute_gates,
    offered_events,
    statement,
)
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import family_of, make
from analyst_iv_diagnose.quality import CHECK_NAMES
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from tests.case_data import file_set

METRIC = "Daily active players"
PASSED = {name: "passed" for name in CHECK_NAMES}
FAILED = "failed: the reason of the failure; checkable with: the corrected input"


def ask(files):
    """The request for the files of a set that the command reads so far."""
    return DiagnoseRequest(
        paths={
            role: path for role, path in files.items() if role in ("header", "brief", "breakdown")
        },
        current=None,
        base=None,
        no_model=True,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )


@pytest.fixture(scope="module")
def case():
    """The case through the steps of the command: the diagnosis that the report prints."""
    return run_diagnosis(ask(file_set("A"))).diagnosis


def with_states(ledger, states):
    """The ledger as a recipe edits it: the check entries of these names hold these texts."""
    texts = {make("check", name=name, stat="state"): text for name, text in states.items()}
    return Ledger(replace(entry, text=texts.get(entry.location, entry.text)) for entry in ledger)


def with_range(ledger, texts):
    """The ledger with the text of some entries of the total's range replaced, by window and
    statistic."""
    changed = {
        make("range", metric=METRIC, win=win, seg="all", stat=stat): text
        for (win, stat), text in texts.items()
    }
    return Ledger(replace(entry, text=changed.get(entry.location, entry.text)) for entry in ledger)


def without_range(ledger):
    """The ledger as a failed check leaves it: the entries of the range hold nothing."""
    return ledger.withhold(e.id for e in ledger if family_of(e.location) == "range")


def gates_of(case, ledger):
    return compute_gates(ledger, header=case.header, events=(), has_brief=False)


def history(position, n, p_min):
    """The range of the total in the current window: where it stands, the earlier changes it is
    ranked against and the smallest p that the rank can give with them."""
    return {("W1", "position"): position, ("W1", "n"): str(n), ("W1", "p_min"): p_min}


# n = 19 is the first history with a smallest p of 5%, the level that a recommendation to provide
# more history stops at.
BEYOND_ALL = history("beyond_all", 19, "0.0500")
WITHIN = history("within", 19, "0.0500")


@pytest.mark.parametrize(
    ("states", "texts", "actions"),
    [
        pytest.param({}, {}, ("provide_data", "investigate"), id="the-case-as-run"),
        pytest.param(PASSED, BEYOND_ALL, ("investigate",), id="beyond-all-with-a-5-percent-level"),
        pytest.param(
            PASSED,
            history("beyond_all", 18, "0.0526"),
            ("provide_data", "investigate"),
            id="beyond-all-with-a-smallest-p-just-above-5-percent",
        ),
        pytest.param(PASSED, WITHIN, ("monitor",), id="within-is-monitored"),
        pytest.param(PASSED, history("edge", 19, "0.0500"), (), id="edge-allows-nothing"),
        pytest.param(
            PASSED,
            history("cannot_be_judged", 2, "0.3333"),
            ("provide_data", "investigate"),
            id="a-history-below-n-min-asks-for-data-and-a-split",
        ),
        pytest.param(
            {**PASSED, "partial_window": FAILED},
            BEYOND_ALL,
            ("rerun_when_complete",),
            id="a-partial-window-is-run-again-and-nothing-is-investigated",
        ),
        pytest.param(
            {**PASSED, "players_tie_out": FAILED},
            BEYOND_ALL,
            ("fix_tracking",),
            id="a-failed-check-of-the-players-withholds-too",
        ),
        pytest.param(
            {**PASSED, "definition_or_tracking_change": FAILED},
            BEYOND_ALL,
            ("fix_tracking", "investigate"),
            id="a-changed-definition-withholds-nothing-so-it-is-still-investigated",
        ),
        pytest.param(
            {**PASSED, "definition_or_tracking_change": FAILED},
            WITHIN,
            ("fix_tracking",),
            id="a-changed-definition-is-not-monitored",
        ),
    ],
)
def test_the_actions_follow_the_checks_and_the_range_of_the_headline(case, states, texts, actions):
    ledger = with_range(with_states(case.ledger, states), texts)

    assert gates_of(case, ledger).actions == actions


def test_a_range_that_no_entry_says_allows_no_action_of_its_own(case):
    ledger = without_range(case.ledger)

    assert gates_of(case, ledger).actions == ("provide_data",)


def test_every_action_has_its_rule_in_the_order_in_which_the_actions_are_offered():
    assert tuple(ACTION_RULES) == ACTIONS
    assert all(rule.strip() for rule in ACTION_RULES.values())


def event_gate(ev, state):
    return EventGate(
        ev=ev,
        conditions=(),
        state=state,
        open=state == "open",
        rivals=(),
        fits=(),
        unread=(),
        line=f"{ev} gate line: {state}",
    )


CLOSED = "closed at condition 3: the split does not concentrate in the scope"
EV1, EV2, EV3 = event_gate("ev1", "open"), event_gate("ev2", CLOSED), event_gate("ev3", "open")


def with_events(gates, *events):
    """The gates of a run with a log: the events and the actions that they and the rest allow."""
    edited_gates = replace(gates, events=events)
    return replace(edited_gates, actions=allowed_actions(edited_gates))


@pytest.mark.parametrize(
    ("events", "offered", "actions"),
    [
        pytest.param((EV2,), (), ("provide_data", "investigate"), id="no-event-is-open"),
        pytest.param(
            (EV1, EV2, EV3),
            ("ev1", "ev3"),
            ("provide_data", "investigate", "run_check", "product_action"),
            id="the-open-events-are-offered-in-the-order-of-the-log",
        ),
    ],
)
def test_the_open_events_are_offered_and_open_the_two_actions_that_need_one(
    case, events, offered, actions
):
    gates = with_events(case.gates, *events)

    assert offered_events(gates) == offered
    assert allowed_actions(gates) == actions


def test_the_statement_holds_the_checks_the_range_the_blockers_the_actions_and_the_events(case):
    assert statement(case.gates) == [
        "window shape: passed",
        "partial window: not_checkable",
        "missing or duplicate rows: passed",
        "parts sum to total: passed",
        "late-arriving data: not_checkable",
        "definition or tracking change: not_checkable",
        "players tie-out: not_checkable",
        "usual range: beyond_all, n 12, p_min 0.0769; base window within",
        "blockers: check_not_checkable, five_percent_unreachable, no_change_log, time_of_year",
        "actions allowed: provide_data, investigate",
        "events offered: none",
    ]


def test_the_statement_names_the_events_offered_and_ends_with_the_gate_line_of_each(case):
    gates = with_events(case.gates, EV1, EV2, EV3)

    lines = statement(gates)

    assert lines[-5:] == [
        "actions allowed: provide_data, investigate, run_check, product_action",
        "events offered: ev1, ev3",
        EV1.line,
        EV2.line,
        EV3.line,
    ]


def test_the_statement_of_a_range_that_no_entry_says_reads_it_as_not_read_and_allows_none(case):
    ledger = without_range(with_states(case.ledger, PASSED))

    lines = statement(gates_of(case, ledger))

    assert "usual range: not read" in lines
    assert "actions allowed: none" in lines
