"""D7, D8 and D18 (the gate part): what the failed checks, the range of the headline and the state
of the brief allow a sentence to say.

The rows of the rules that the case can type are in tests/data/rules/gates.json and are run by
test_rules.py. Here are the rules that need a state the case does not reach (a failed check, a
headline that is within its range, a short history), which is put into the gates by hand, and
their boundaries. A sentence is built by hand on the ledger of the case, and each case says one
thing and asserts the phrase that starts the problem line, which is what a row of the rules
asserts.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace
from fractions import Fraction
from typing import Any

import pytest

from analyst_iv_diagnose.draft import DraftReport, Sentence
from analyst_iv_diagnose.gates import Gates, allowed_actions
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.parameters import N_MIN, P_MIN_ACT, P_REFERENCE
from analyst_iv_diagnose.quality import WITHHOLDS, Check, CheckName
from analyst_iv_diagnose.rank import Position
from analyst_iv_diagnose.verify_gates import check_gates
from tests.rules_harness import fixture, id_of

METRIC = "Daily active players"
D1 = "D1 retention of installs"
IOS = "platform=iOS"
OWN_IOS = make("split", metric=METRIC, win="W1", dim="platform", seg=IOS, stat="own_change_pct")
RANGE_N = make("range", metric=METRIC, win="W1", seg="all", stat="n")
DATES = make("window", win="W1", stat="dates")
SIZE_AGREES = make("premise", stat="size_agrees")
DIRECTION_AGREES = make("premise", stat="direction_agrees")
OTHER_AGREES = make("premise", stat="other_metric_agrees")
CAUSE_TEXT = make("premise", stat="cause_text")
FAILABLE: tuple[CheckName, ...] = (
    "partial_window",
    "rows_complete",
    "parts_sum_to_total",
    "late_arriving_data",
    "definition_or_tracking_change",
    "players_tie_out",
)


def check_entry(name: str) -> str:
    return make("check", name=name, stat="state")


def gates_of(
    *,
    failed: Sequence[str] = (),
    unread: Sequence[str] = (),
    position: Position = "beyond_all",
    n: int = 12,
    p_min: Fraction | None = Fraction(769, 10000),
    premise: Any = "read",
) -> Gates:
    """The gates of the case with these checks failed or unable to run, this range of the
    headline and this state of the brief; the actions are those that such gates allow."""
    base = fixture("case").gates
    checks = []
    for check in base.checks:
        failure = check.name in failed
        state = "failed" if failure else "not_checkable" if check.name in unread else "passed"
        withhold = WITHHOLDS[check.name]
        checks.append(
            Check(
                name=check.name,
                state=state,
                reason="" if state == "passed" else "a reason",
                needs="" if state == "passed" else "an input",
                withholds=withhold.families if failure else (),
                action=withhold.action if failure else None,
            )
        )
    view = replace(base.range, position=position, n=n, p_min=p_min)
    gates = replace(base, checks=tuple(checks), range=view, premise_state=premise)
    return replace(gates, actions=allowed_actions(gates))


def sentence(
    text: str, cites: Sequence[str], ledger: Ledger, *, id: str = "S1", **fields: Any
) -> Sentence:
    typed: dict[str, Any] = {
        "section": "recommendations",
        "kind": "describes",
        "metric": METRIC,
        "windows": "W1",
        "segment": None,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": None,
        "action": None,
    } | fields
    cited = tuple(id_of(ledger, cite) for cite in cites)
    return Sentence(id=id, text=text, cites=cited, **typed)


def said(cites: Sequence[str], *, gates: Gates | None = None, **fields: Any) -> list[str]:
    """The problems of one sentence typed by hand on the ledger of the case, as `code message`
    lines."""
    ledger = fixture("case").ledger
    report = DraftReport(sentences=(sentence("x", cites, ledger, **fields),))
    found = check_gates(report, ledger, gates or gates_of())
    return [f"{problem.code} {problem.message}" for problem in found]


def refused(found: list[str], start: str) -> bool:
    return any(line.startswith(start) for line in found)


HYPOTHESIS = {
    "section": "reasons",
    "kind": "hypothesis",
    "segment": IOS,
    "cause_kind": "acquisition",
    "check": "read_source acquisition_calendar",
}
INSTRUMENTATION = HYPOTHESIS | {
    "cause_kind": "instrumentation",
    "event": "ev5",
    "check": "instrumentation_audit sdk_changelog",
}
COINCIDES = {"section": "coincides", "kind": "coincides"}
PRODUCT_ACTION = {"kind": "acts", "cause_kind": "release_content", "action": "product_action"}
RUN_CHECK = HYPOTHESIS | {
    "cause_kind": "release_content",
    "action": "run_check",
    "check": "holdout",
}
FIRST_D7 = "D7 hypothesis after a failed check"


@pytest.mark.parametrize(
    ("failed", "unread", "fields", "phrase"),
    [
        *(
            pytest.param((name,), (), HYPOTHESIS, FIRST_D7, id=f"{name}-failed")
            for name in FAILABLE
        ),
        pytest.param(
            (), FAILABLE, HYPOTHESIS, None, id="a-check-that-could-not-run-closes-nothing"
        ),
        pytest.param(
            ("rows_complete",), (), {"kind": "describes"}, None, id="a-description-is-not-refused"
        ),
        pytest.param(
            ("definition_or_tracking_change",),
            (),
            INSTRUMENTATION,
            None,
            id="an-instrumentation-hypothesis-stays-open-after-a-changed-definition",
        ),
        pytest.param(
            ("partial_window",),
            (),
            INSTRUMENTATION,
            FIRST_D7,
            id="an-instrumentation-hypothesis-is-closed-by-another-failure",
        ),
        pytest.param(
            ("definition_or_tracking_change", "rows_complete"),
            (),
            INSTRUMENTATION,
            FIRST_D7,
            id="an-instrumentation-hypothesis-is-closed-when-another-check-failed-too",
        ),
        pytest.param(
            ("definition_or_tracking_change",),
            (),
            INSTRUMENTATION | {"cause_kind": "release_content"},
            FIRST_D7,
            id="no-other-hypothesis-stays-open-after-a-changed-definition",
        ),
    ],
)
def test_no_hypothesis_stands_after_a_failed_check_but_an_instrumentation_one_after_a_change(
    failed: tuple[str, ...], unread: tuple[str, ...], fields: dict[str, Any], phrase: str | None
) -> None:
    found = said([OWN_IOS], gates=gates_of(failed=failed, unread=unread), **fields)

    assert refused(found, phrase) if phrase else found == []


@pytest.mark.parametrize("fields", [PRODUCT_ACTION, RUN_CHECK], ids=["free-text", "typed"])
def test_no_product_action_stands_after_a_failed_check_and_it_is_one_problem(
    fields: dict[str, Any],
) -> None:
    found = said([OWN_IOS], gates=gates_of(failed=("rows_complete",)), **fields)

    assert [line for line in found if line.startswith("D7")] == [found[0]]
    assert found[0].startswith("D7 product action after a failed check")


@pytest.mark.parametrize(
    ("failed", "action", "cites", "clean"),
    [
        pytest.param(
            ("partial_window",),
            "rerun_when_complete",
            [check_entry("partial_window"), DATES],
            True,
            id="the-rerun-cites-the-partial-window",
        ),
        pytest.param(
            ("partial_window",),
            "rerun_when_complete",
            [DATES],
            False,
            id="the-rerun-names-no-check",
        ),
        pytest.param(
            ("rows_complete",),
            "fix_tracking",
            [check_entry("rows_complete")],
            True,
            id="the-fix-cites-the-failed-check",
        ),
        pytest.param(
            ("rows_complete",),
            "fix_tracking",
            [check_entry("partial_window")],
            False,
            id="the-fix-cites-a-check-that-passed",
        ),
        pytest.param(
            ("partial_window", "rows_complete"),
            "fix_tracking",
            [check_entry("partial_window")],
            False,
            id="the-fix-cites-a-failed-check-that-is-run-again-not-fixed",
        ),
        pytest.param(
            ("rows_complete",),
            "rerun_when_complete",
            [DATES],
            True,
            id="a-rerun-that-no-failed-check-asks-for-is-for-the-rule-of-the-allowed-actions",
        ),
    ],
)
def test_the_action_after_a_failed_check_cites_the_check_that_failed(
    failed: tuple[str, ...], action: str, cites: list[str], clean: bool
) -> None:
    found = said(cites, gates=gates_of(failed=failed), action=action)

    assert (found == []) if clean else refused(found, "D7 the action must cite the failed check")


def test_a_cite_that_is_no_computed_entry_is_left_to_the_evidence_check() -> None:
    ledger = fixture("case").ledger
    held = sentence("x", ["paragraph 2", OWN_IOS], ledger)  # a paragraph of the brief is no family
    unknown = replace(held, cites=(*held.cites, "E999999"))

    assert check_gates(DraftReport(sentences=(unknown,)), ledger, gates_of()) == ()


def test_a_problem_names_the_sentence_that_has_it_and_the_sentences_without_one_give_none() -> None:
    ledger = fixture("case").ledger
    clean = sentence("x", [OWN_IOS], ledger, id="S1", segment=IOS)
    faulty = sentence("x", [OWN_IOS], ledger, id="S2", **HYPOTHESIS)

    found = check_gates(
        DraftReport(sentences=(clean, faulty)), ledger, gates_of(failed=("rows_complete",))
    )

    assert [(problem.code, problem.where) for problem in found] == [("D7", "S2")]


@pytest.mark.parametrize(
    ("fields", "range_", "phrase"),
    [
        pytest.param(HYPOTHESIS, {}, None, id="a-hypothesis-beyond-all-of-a-history-of-twelve"),
        pytest.param(
            HYPOTHESIS, {"n": N_MIN}, None, id="n-min-is-the-shortest-history-that-can-be-judged"
        ),
        pytest.param(
            HYPOTHESIS,
            {"n": N_MIN - 1},
            "D8 hypothesis needs beyond_all",
            id="one-earlier-change-fewer-cannot-be-judged",
        ),
        pytest.param(
            HYPOTHESIS, {"position": "within"}, "D8 hypothesis needs beyond_all", id="within"
        ),
        pytest.param(HYPOTHESIS, {"position": "edge"}, "D8 hypothesis needs beyond_all", id="edge"),
        pytest.param(
            HYPOTHESIS,
            {"position": "cannot_be_judged", "n": 2, "p_min": Fraction(1, 3)},
            "D8 hypothesis needs beyond_all",
            id="a-history-too-short",
        ),
        pytest.param(
            HYPOTHESIS,
            {"p_min": Fraction(1, 5)},
            None,
            id="only-a-product-action-needs-the-smallest-p-to-be-low",
        ),
        pytest.param(COINCIDES, {}, None, id="a-coincidence-beyond-all"),
        pytest.param(
            COINCIDES,
            {"position": "within"},
            "D8 coincides sentence needs beyond_all",
            id="a-coincidence-within",
        ),
        pytest.param({"kind": "describes"}, {"position": "within"}, None, id="a-description"),
        pytest.param(PRODUCT_ACTION, {"p_min": P_MIN_ACT}, None, id="p-min-act-itself"),
        pytest.param(
            PRODUCT_ACTION,
            {"p_min": P_MIN_ACT + Fraction(1, 1000)},
            "D8 product action needs p_min",
            id="p-min-just-above-p-min-act",
        ),
        pytest.param(
            PRODUCT_ACTION,
            {"p_min": None},
            "D8 product action needs p_min",
            id="a-p-min-that-no-entry-says",
        ),
        pytest.param(
            PRODUCT_ACTION,
            {"position": "within"},
            "D8 product action needs beyond_all",
            id="a-product-action-within",
        ),
        pytest.param(
            RUN_CHECK, {"position": "edge"}, "D8 product action needs beyond_all", id="a-run-check"
        ),
    ],
)
def test_hypotheses_coincidences_and_product_actions_need_the_headline_beyond_all(
    fields: dict[str, Any], range_: dict[str, Any], phrase: str | None
) -> None:
    found = said([OWN_IOS], gates=gates_of(**range_), **fields)

    assert refused(found, phrase) if phrase else found == []


@pytest.mark.parametrize(
    ("range_", "unread", "cites", "phrase"),
    [
        pytest.param(
            {"n": 12, "p_min": Fraction(769, 10000)},
            (),
            [RANGE_N],
            None,
            id="p-min-above-5-percent",
        ),
        pytest.param(
            {"n": 19, "p_min": P_REFERENCE},
            (),
            [RANGE_N],
            "D8 provide_data needs",
            id="a-smallest-p-of-5-percent-asks-for-nothing",
        ),
        pytest.param(
            {"n": 19, "p_min": P_REFERENCE + Fraction(1, 10000)},
            (),
            [RANGE_N],
            None,
            id="a-smallest-p-just-above-5-percent",
        ),
        pytest.param(
            {"n": N_MIN - 1, "p_min": None}, (), [RANGE_N], None, id="a-history-below-n-min"
        ),
        pytest.param(
            {"n": 19, "p_min": None},
            (),
            [RANGE_N],
            "D8 provide_data needs",
            id="a-p-min-that-no-entry-says-is-not-above-5-percent",
        ),
        pytest.param(
            {"n": 19, "p_min": P_REFERENCE},
            ("partial_window",),
            [check_entry("partial_window")],
            None,
            id="a-cited-check-that-could-not-run",
        ),
        pytest.param(
            {"n": 19, "p_min": P_REFERENCE},
            ("partial_window",),
            [RANGE_N],
            "D8 provide_data needs",
            id="a-check-that-could-not-run-and-is-not-cited",
        ),
        pytest.param(
            {"n": 19, "p_min": P_REFERENCE},
            ("partial_window",),
            [check_entry("rows_complete")],
            "D8 provide_data needs",
            id="a-cited-check-that-passed",
        ),
    ],
)
def test_provide_data_needs_a_short_history_a_smallest_p_above_5_percent_or_a_cited_unread_check(
    range_: dict[str, Any], unread: tuple[str, ...], cites: list[str], phrase: str | None
) -> None:
    found = said(cites, gates=gates_of(unread=unread, **range_), action="provide_data")

    assert refused(found, phrase) if phrase else found == []


@pytest.mark.parametrize(
    ("section", "metric", "cites", "premise", "phrase"),
    [
        pytest.param("premise", METRIC, [SIZE_AGREES, DIRECTION_AGREES], "read", None, id="size"),
        pytest.param("premise", D1, [OTHER_AGREES], "read", None, id="the-other-metric"),
        pytest.param("premise", METRIC, [CAUSE_TEXT], "read", None, id="the-cause-is-no-metrics"),
        pytest.param(
            "premise",
            D1,
            [SIZE_AGREES],
            "read",
            "D18 premise entry of another metric",
            id="the-size-of-the-headline-in-a-sentence-of-another-metric",
        ),
        pytest.param(
            "premise",
            METRIC,
            [OTHER_AGREES],
            "read",
            "D18 premise entry of another metric",
            id="the-other-metric-in-a-sentence-of-the-headline",
        ),
        pytest.param(
            "recommendations",
            METRIC,
            [SIZE_AGREES],
            "read",
            "D18 premise entries are cited only in the premise section",
            id="a-premise-entry-outside-the-premise-section",
        ),
        pytest.param(
            "premise",
            METRIC,
            [SIZE_AGREES],
            "no brief",
            "D18 premise sentence needs the brief read",
            id="no-brief",
        ),
        pytest.param(
            "premise",
            METRIC,
            [SIZE_AGREES],
            "none",
            "D18 premise sentence needs the brief read",
            id="a-brief-that-was-not-read",
        ),
    ],
)
def test_a_premise_sentence_reads_the_entries_of_its_own_metric_and_only_a_read_brief(
    section: str, metric: str, cites: list[str], premise: str, phrase: str | None
) -> None:
    found = said(cites, gates=gates_of(premise=premise), section=section, metric=metric)

    assert refused(found, phrase) if phrase else found == []
