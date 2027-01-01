"""Rules of D15 and D16 that no other test pins: what a reason may investigate, the faults kept when
the cause kind is missing, the allowed actions that a refusal names, the cites that must be of the
event, the scope of a share of the total, and the clause of what could not be checked."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

import pytest

from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_reasons import check_reasons
from tests.rules_harness import fixture, typed
from tests.test_reasons_step5 import CITE_5, FREE, HOLDOUT, judged
from tests.test_verify_gates import METRIC, gates_of, refused
from tests.test_verify_reasons import OWN_IOS, PLAIN, RANGE_POSITION, REASON, said

NO_STATEMENT = "D16 typed test: a clause that is no frame or statement"


def relation(seg: str, ev: str, stat: str) -> str:
    return make("relation", metric=METRIC, win="W1", seg=seg, ev=ev, stat=stat)


@pytest.mark.parametrize("check", ["split_by platform", "break_location_by_age"])
def test_a_reason_may_split_or_break_the_location_by_age_where_its_cause_kind_lists_it(
    check: str,
) -> None:
    """An acquisition reason whose check is a split or a break by age is no fault."""
    assert said([OWN_IOS], **(REASON | {"check": check})) == []


def test_a_hypothesis_with_no_cause_kind_is_refused_for_its_other_faults_too() -> None:
    """The missing cause kind is one problem line among those of the sentence, not the only one."""
    found = said([OWN_IOS], **(REASON | {"cause_kind": None, "check": None}))

    assert refused(found, "D15 a hypothesis needs a cause kind")
    assert refused(found, "D15 a hypothesis needs a check")


@pytest.mark.parametrize(
    ("actions", "listed"),
    [
        pytest.param(("investigate", "run_check"), "investigate, run_check", id="some"),
        pytest.param((), "none", id="none"),
    ],
)
def test_a_refused_action_names_the_actions_that_the_run_allows(
    actions: tuple[str, ...], listed: str
) -> None:
    """The line of a refused action ends with the list of the actions of the gates, or `none`."""
    gates = replace(gates_of(), actions=actions)

    found = said([RANGE_POSITION], gates=gates, **(PLAIN | {"action": "monitor"}))

    (line,) = [line for line in found if line.startswith("D16 action monitor is not allowed")]
    assert line.endswith(f"this run allows {listed}")


@pytest.mark.parametrize(
    ("row", "old", "new", "why"),
    [
        pytest.param(
            HOLDOUT,
            relation("platform=iOS", "ev5", "overlaps"),
            relation("all", "ev3", "overlaps"),
            CITE_5,
            id="the-overlaps-of-another-event",
        ),
        pytest.param(
            HOLDOUT,
            'parameters|name="L"|stat="value"',
            'parameters|name="n_min"|stat="value"',
            CITE_5,
            id="another-parameter-than-L",
        ),
        pytest.param(
            HOLDOUT,
            'gate|ev="ev5"|stat="unread"',
            'gate|ev="ev1"|stat="unread"',
            "D16 the event's gate entry is not cited",
            id="the-gate-of-another-event",
        ),
        pytest.param(
            FREE,
            relation("platform=iOS", "ev5", "lag_start"),
            relation("all", "ev6", "lag_start"),
            "D16 free text: the lag is not cited",
            id="the-lag-of-another-event",
        ),
    ],
)
def test_a_cited_entry_that_a_condition_reads_is_the_one_of_the_event_and_the_parameter(
    row: dict[str, Any], old: str, new: str, why: str
) -> None:
    """An entry of the same statistic for another event or parameter is not the cite asked for."""
    cites = [new if cite == old else cite for cite in row["cites"]]

    assert judged(row, {"cites": cites}, why) is None


def test_a_share_of_all_is_held_out_of_new_players() -> None:
    """For the segment `all` the scope of a holdout is written `new players`, with one space."""
    made = fixture("noretention")
    events = tuple(
        replace(gate, scope="all") if gate.ev == "ev5" else gate for gate in made.gates.events
    )
    row = {
        **HOLDOUT,
        "segment": "all",
        "text": HOLDOUT["text"].replace("new iOS players", "new players"),
        "expect": {**HOLDOUT["expect"], "segment": "all"},
        "prior": [[*HOLDOUT["prior"][0][:3], "all"]],
    }
    report = typed(row)

    found = check_reasons(report, made.ledger, made.closed, replace(made.gates, events=events))

    assert [p.message for p in found if p.where == report.sentences[-1].id] == []


def test_a_clause_of_no_name_that_could_not_be_checked_is_no_statement() -> None:
    """`could not be checked` with no check and no phrase before it says nothing was named."""
    text = HOLDOUT["text"].replace("; the log", "; could not be checked; the log")

    assert judged(HOLDOUT, {"text": text}, NO_STATEMENT) is None


def test_a_clause_of_one_name_that_could_not_be_checked_is_a_statement() -> None:
    """One name is enough: an event whose gate leaves one phrase unread is met by one name."""
    made = fixture("noretention")
    events = tuple(
        replace(gate, unread=("partial window",)) if gate.ev == "ev5" else gate
        for gate in made.gates.events
    )
    text = HOLDOUT["text"].split("; partial window")[0] + "; partial window could not be checked."
    report = typed({**HOLDOUT, "text": text})

    found = check_reasons(report, made.ledger, made.closed, replace(made.gates, events=events))

    assert [p.message for p in found if p.where == report.sentences[-1].id] == []
