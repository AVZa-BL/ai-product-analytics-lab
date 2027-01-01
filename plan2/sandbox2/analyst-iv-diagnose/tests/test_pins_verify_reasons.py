"""Rules of D15 and D16 that the rest of the suite left unpinned: what a reason may investigate,
the faults kept when the cause kind is missing, the actions that a refusal names, the cites that
must be of the event, the scope of a share, and the clauses of the installs and of what could not
be checked.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any

import pytest

from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_reasons import check_reasons
from tests import recipes
from tests.recipes import LedgerRecipe, Where
from tests.rules_harness import fixture, typed
from tests.test_reasons_step5 import CITE_5, FREE, HOLDOUT, REASONS, judged
from tests.test_verify_gates import METRIC, OWN_IOS, gates_of, refused
from tests.test_verify_reasons import PLAIN, RANGE_POSITION, REASON, said


def relation(seg: str, ev: str, stat: str) -> str:
    return make("relation", metric=METRIC, win="W1", seg=seg, ev=ev, stat=stat)


def gated(row: dict[str, Any], **gate: Any) -> list[str]:
    """The problems of the row's sentence, `code message`, when the gate of ev5 is changed so."""
    made = fixture(row["fixture"])
    events = tuple(replace(g, **gate) if g.ev == "ev5" else g for g in made.gates.events)
    report = typed(row)
    found = check_reasons(report, made.ledger, made.closed, replace(made.gates, events=events))
    return [f"{p.code} {p.message}" for p in found if p.where == report.sentences[-1].id]


@pytest.mark.parametrize(
    "check",
    [
        pytest.param("split_by platform", id="split-by"),
        pytest.param("break_location_by_age", id="break-location-by-age"),
    ],
)
def test_an_acquisition_reason_may_split_or_break_the_location_by_age(check: str) -> None:
    assert said([OWN_IOS], **(REASON | {"check": check})) == []


def test_a_hypothesis_with_no_cause_kind_is_refused_for_its_other_faults_too() -> None:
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
    cites = [new if cite == old else cite for cite in row["cites"]]

    assert judged(row, {"cites": cites}, why) is None


def test_a_share_of_all_is_held_out_of_new_players() -> None:
    """For the segment `all` the scope of a holdout is `new players`, with one space."""
    row = {
        **HOLDOUT,
        "segment": "all",
        "text": HOLDOUT["text"].replace("new iOS players", "new players"),
        "expect": {**HOLDOUT["expect"], "segment": "all"},
        "prior": [[*HOLDOUT["prior"][0][:3], "all"]],
    }

    assert gated(row, scope="all") == []


NAMELESS = HOLDOUT["text"].replace("; the log", "; could not be checked; the log")
ONE_NAME = HOLDOUT["text"].split("; partial window")[0] + "; partial window could not be checked."
ELSEWHERE = (
    HOLDOUT["text"]
    .replace("partial window, ", "")
    .replace(
        "; the log may be incomplete;", "; the log may be incomplete; partial window was logged;"
    )
)


@pytest.mark.parametrize(
    ("text", "unread", "faults"),
    [
        pytest.param(NAMELESS, None, ["typed test"], id="a-clause-of-no-name-is-no-statement"),
        pytest.param(ONE_NAME, ("partial window",), [], id="one-name-is-enough"),
        pytest.param(
            ELSEWHERE,
            None,
            ["typed test", "condition 6"],
            id="a-phrase-named-in-another-clause-is-not-named-as-not-checked",
        ),
    ],
)
def test_the_clause_of_what_could_not_be_checked_names_the_phrases_of_the_gate(
    text: str, unread: tuple[str, ...] | None, faults: list[str]
) -> None:
    gate = {} if unread is None else {"unread": unread}

    found = gated({**HOLDOUT, "text": text}, **gate)

    assert [line.removeprefix("D16 ").split(":")[0] for line in found] == faults


def test_the_first_clause_of_a_free_text_action_states_nothing_that_a_later_clause_must() -> None:
    """An event of the name `log` lets the first clause be `the log may be incomplete`, and it
    still does not say it for condition 5."""
    later = FREE["text"].partition("; ")[2].replace("; the log may be incomplete", "")
    row = {**FREE, "text": f"the log may be incomplete; {later}"}

    found = gated(row, name="log")

    (line,) = [line for line in found if "condition 5" in line]
    assert "may be incomplete" in line


# The `weekcohorts` ledger reads no day of the installs. A typed run_check of it says that the daily
# installs of the scope were not read.
ROW = next(
    row
    for row in REASONS
    if row["id"] == "D16-installs" and row["ok"] and row["kind"] == "hypothesis"
)
DAILY = "the daily installs of the scope were not read"
NONE = "the installs of the scope were not read"
ANDROID = (
    "Android installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 "
    "days, first on 2026-11-23"
)
# The days of the installs of iOS, the scope, are not read; those of the other segments are.
IOS_WEEKS_ONLY = LedgerRecipe(
    remove=(
        Where(
            families=("installs",),
            seg="platform=iOS",
            stats=("first_day_below_base", "days_below_base"),
        ),
    )
)


@pytest.mark.parametrize(
    ("ledger", "clause", "problems"),
    [
        pytest.param("case", DAILY, ["typed test", "iOS installs ..."], id="days-below-read"),
        pytest.param("rise", DAILY, ["typed test", "iOS installs ..."], id="days-above-read"),
        pytest.param("ios_weeks_only", DAILY, [], id="the-days-of-another-segment-are-not-read"),
        pytest.param("weekcohorts", NONE, ["typed test", DAILY], id="only-the-weeks-read"),
        pytest.param(
            "case", "iOS installs were fine", ["typed test", "iOS installs ..."], id="not-whole"
        ),
        pytest.param("case", ANDROID, ["typed test", "iOS installs ..."], id="of-another-segment"),
    ],
)
def test_a_rival_that_fits_is_told_the_installs_clause_that_the_ledger_allows_for_the_scope(
    monkeypatch: pytest.MonkeyPatch, ledger: str, clause: str, problems: list[str]
) -> None:
    """The repair line names, between backticks, the clause that the scope's own ledger allows."""
    monkeypatch.setitem(recipes.LEDGER, "ios_weeks_only", IOS_WEEKS_ONLY)
    made = fixture(ledger)
    report = typed({**ROW, "fixture": ledger, "text": ROW["text"].replace(DAILY, clause)})

    found = check_reasons(report, made.ledger, made.closed, made.gates)

    lines = [p.message for p in found if p.code == "D16" and p.where == report.sentences[-1].id]
    written = [
        line.split("`")[1] if line.startswith("installs statement") else line.split(":")[0]
        for line in lines
    ]
    assert written == problems
