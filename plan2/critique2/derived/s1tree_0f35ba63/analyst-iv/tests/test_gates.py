"""What does Referee's verdict let the report say and recommend?

The gate rows run the real Referee on the clean synthetic exports of tests/clean_export.py: the
21-day export is the clear branch, the 14-day export the caution branch that the allow-list can
open, the 28-day and 5-day exports and the options of the generator (a covariate that differs
between the arms, a week in which one arm loses players) reach the states a test that ran short
or went wrong has, and the export committed in the sibling project is invalid. A row that needs a
state those runs do not reach (a window open on one arm, a third arm, a finding of another rule,
evidence of a shape Referee never writes, a hand-made effect table) edits the typed view of a real
run with dataclasses.replace. Nothing here needs a network or a key.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from typing import Any, NamedTuple

import pytest

from analyst_iv.gates import (
    ALLOW_LIST,
    EFFECT_TABLE_BLOCKERS,
    SHIP_BLOCKERS,
    Gates,
    compute_gates,
    no_verdict_gates,
    shown_codes,
    warning_on_allow_list,
)
from analyst_iv.referee_bridge import (
    AdjustedView,
    ArmView,
    CountsArm,
    CountsRun,
    EffectRow,
    FindingView,
    RefereeRun,
    run_counts,
)
from tests.clean_export import COVARIATE
from tests.referee_runs import CLEAN_EXPORTED_AT, clean_run, clean_spec, committed_run

BASE = ("criterion", "randomisation_from_brief", "design_after_data")  # printed on every run
ALLOWED = (*BASE, "allow_list_ship")  # a ship under caution says so instead of "short_plan"
SHORT = (*BASE, "short_plan")
SAFE = ("hold", "rerun", "fix_tracking")  # never closed
RULE, REASON = ALLOW_LIST[0].rule_id, ALLOW_LIST[0].reason
OTHER_REASON = "unit_not_independent"  # Referee's reason when the units are not independent


class Want(NamedTuple):
    """What the gates of one real run must say: the verdict, the codes that close ship, the
    caveats, the codes that close causal wording and the blocking rule ids."""

    verdict: str
    ship: tuple[str, ...] = ()
    caveats: tuple[str, ...] = BASE
    causal: tuple[str, ...] = ()
    blocking: tuple[str, ...] = ()


def clean(
    plan: int | None = None,
    *,
    days: int = 21,
    tolerance: float | None = None,
    edit: Callable[[dict[str, Any]], None] | None = None,
    exported_at: str | None = CLEAN_EXPORTED_AT,
    **export: Any,
) -> RefereeRun:
    """A real run of the clean export of that many days under a clean spec, edited by `edit`;
    `export` holds the options of the generator."""
    spec = clean_spec(plan, tolerance)
    if edit is not None:
        edit(spec)
    return clean_run(spec, days=days, exported_at=exported_at, **export)


def without_procedure(spec: dict[str, Any]) -> None:
    del spec["procedure"]  # the design review asks for a stopping rule; the results review does not


def expecting_a_decrease(spec: dict[str, Any]) -> None:
    spec["hypothesis"]["direction"] = "decrease"  # the effect of the export is an increase


def with_session_units(spec: dict[str, Any]) -> None:
    spec["population"]["randomization_unit"] = "session"


def two_sided(spec: dict[str, Any]) -> None:
    spec["hypothesis"]["direction"] = "two_sided"


def with_the_arms_swapped(spec: dict[str, Any]) -> None:
    """variant_b is the control now, so the arm called control falls from 32% to 21%."""
    del spec["arms"][0]["is_control"]
    spec["arms"][1]["is_control"] = True


def after_the_treatment(spec: dict[str, Any]) -> None:
    spec["population"]["exposure_timing"] = "post_treatment"


def with_a_start_date(spec: dict[str, Any]) -> None:
    spec["design"]["start_utc"] = "2026-04-12T00:00:00Z"  # a day after the first assignment


def with_a_pre_period_covariate(spec: dict[str, Any]) -> None:
    spec["design"]["pre_period_covariate"] = COVARIATE


def with_a_guardrail_that_cannot_be_verified(spec: dict[str, Any]) -> None:
    spec["guardrails"] = clean_spec(guardrail_tolerance=0.9)["guardrails"]  # within, not verified


def with_alpha(alpha: float) -> Callable[[dict[str, Any]], None]:
    def edit(spec: dict[str, Any]) -> None:
        spec["design"]["alpha"] = alpha

    return edit


def with_a_sequential_stopping_rule(spec: dict[str, Any]) -> None:
    spec["procedure"]["stopping_rule"] = "sequential"  # Referee has no test for repeated looks


def of_5_days(spec: dict[str, Any]) -> None:
    spec["design"]["min_duration_days"] = 5  # the export is shorter than the plan, not the minimum


def finding(
    evidence: dict[str, Any],
    *,
    rule: str = RULE,
    severity: str = "warning",
    review: str = "results",
) -> FindingView:
    return FindingView(
        review=review,
        rule_id=rule,
        severity=severity,
        title=rule,
        why_it_matters="",
        remediation="",
        evidence=evidence,
    )


def evidence(*tests: Any, flagged: int = 0) -> dict[str, Any]:
    return {"summary": {"flagged": flagged}, "tests": list(tests)}


def not_run(reason: str) -> dict[str, str]:
    """One entry of RES-007's `tests`, as Referee writes it when the check could not run."""
    return {
        "arm": "variant_b",
        "metric": "purchased_7d",
        "status": "not_evaluated",
        "reason": reason,
    }


def evaluated() -> dict[str, str]:
    """One entry of RES-007's `tests` for a metric that was tested and not flagged."""
    return {"arm": "variant_b", "metric": "revenue", "status": "not_flagged"}


def with_finding(run: RefereeRun, found: FindingView) -> RefereeRun:
    return replace(run, findings=(*run.findings, found))


def with_observed_days(run: RefereeRun, days: int) -> RefereeRun:
    return replace(run, population=replace(run.population, observed_days=days))


def with_open_window(run: RefereeRun, arm: str) -> RefereeRun:
    return replace(run, effect=replace(run.effect, left_out={**run.effect.left_out, arm: 1}))


def without_results_findings(run: RefereeRun) -> RefereeRun:
    return replace(run, findings=tuple(f for f in run.findings if f.review == "design"))


def with_ignored_players(run: RefereeRun, players: int) -> RefereeRun:
    return replace(run, population=replace(run.population, ignored_before_start=players))


def taken_before_the_planned_end(run: RefereeRun) -> RefereeRun:
    return replace(run, population=replace(run.population, as_of_interim=True))


def with_a_third_arm(run: RefereeRun) -> RefereeRun:
    third = ArmView(name="variant_c", allocation=0.0, is_control=False)
    return replace(run, spec=replace(run.spec, arms=(*run.spec.arms, third)))


def assert_no_effect_number(gates: Gates) -> None:
    """The reasons are printed in the readout, which carries no effect number when the effect is
    withheld: so none of them has a digit (the arms of these rows are named without digits)."""
    for item in gates.significance:
        assert not any(character.isdigit() for character in item.reason), item.reason


def assert_consistent(gates: Gates) -> None:
    """The fields that must agree whatever the run: nothing is allowed that something closes."""
    assert_no_effect_number(gates)
    assert gates.ship_allowed is (gates.ship_blockers == ())
    assert gates.causal_allowed is (gates.causal_blockers == ())
    assert gates.allowed_actions == (("ship",) if gates.ship_allowed else ()) + SAFE
    assert gates.effect_withheld is (gates.verdict == "invalid")
    assert ("not_significant" in gates.ship_blockers) is not gates.primary_significant
    # Not randomised is two codes, the brief and the findings and the covariate check, and each
    # closes ship and causal wording alike.
    for blockers in (gates.ship_blockers, gates.causal_blockers):
        assert ("not_randomised" in blockers or "covariate_imbalance" in blockers) is (
            not gates.randomised
        )
    assert ("not_randomised" in gates.ship_blockers) is ("not_randomised" in gates.causal_blockers)
    assert ("covariate_imbalance" in gates.ship_blockers) is (
        "covariate_imbalance" in gates.causal_blockers
    )


LADDER = [
    # The clear branch, and what a plan of 14 days does under caution (the allow-list). The 21-day
    # and the 14-day rows and the 28-day row below are honest tests, each run to its plan: the
    # days Referee counts are rounded up, so none of them is read as short.
    pytest.param(lambda: clean(), Want("clear"), id="plan-21-clear"),
    pytest.param(
        lambda: clean(14, days=14), Want("caution", caveats=ALLOWED), id="plan-14-allow-list"
    ),
    pytest.param(
        lambda: clean(13, days=14), Want("caution", ("plan_too_short",), SHORT), id="plan-13"
    ),
    pytest.param(
        lambda: clean(14, days=14, edit=with_session_units),
        Want("caution", ("verdict_caution",), SHORT),
        id="plan-14-session-units",
    ),
    pytest.param(
        lambda: clean(14),
        Want("caution", ("data_spans_three_weeks",), SHORT),
        id="plan-14-on-a-21-day-export",
    ),
    pytest.param(
        lambda: with_observed_days(clean(14, days=14), 20),
        Want("caution", caveats=ALLOWED),
        id="data-span-20-days",
    ),
    pytest.param(
        lambda: clean(exported_at=None),
        Want("clear", caveats=(*BASE, "no_export_time")),
        id="no-export-time",
    ),
    pytest.param(lambda: clean(28, days=28), Want("clear"), id="plan-28-on-28-days"),
    pytest.param(
        lambda: clean(14, edit=with_a_start_date),  # the day before the start is no longer counted
        Want("caution", ("data_spans_three_weeks",), SHORT),
        id="plan-14-and-a-start-date-that-leaves-players-out",
    ),
    pytest.param(  # one player is enough under caution, and under clear nobody is a block
        lambda: with_ignored_players(clean(14, days=14), 1),
        Want("caution", ("data_spans_three_weeks",), SHORT),
        id="one-player-before-the-start-date-under-caution",
    ),
    pytest.param(
        lambda: with_ignored_players(clean(), 37),
        Want("clear"),
        id="players-before-the-start-date-under-clear",
    ),
    # A test that stopped before its plan: the export was taken before the planned end, or the
    # assignments span fewer days than the plan, whatever the verdict says.
    pytest.param(
        lambda: clean(28, exported_at="2026-05-12T00:00:00Z"),
        Want("clear", ("ran_short_of_plan",)),
        id="plan-28-exported-after-21-days",
    ),
    pytest.param(  # one day short is short, and the plan itself is not
        lambda: with_observed_days(clean(), 20),
        Want("clear", ("ran_short_of_plan",)),
        id="plan-21-on-20-days",
    ),
    pytest.param(
        lambda: clean(28, exported_at=None),
        Want("clear", ("ran_short_of_plan",), (*BASE, "no_export_time")),
        id="plan-28-on-21-days-and-no-export-time",
    ),
    pytest.param(
        lambda: clean(20, days=14),
        Want("caution", ("ran_short_of_plan",), SHORT),
        id="plan-20-on-14-days",
    ),
    pytest.param(
        lambda: clean(14, days=5, edit=of_5_days),
        Want("caution", ("ran_short_of_plan",), SHORT),
        id="plan-14-on-5-days",
    ),
    # The registered alpha, at the ceiling.
    pytest.param(lambda: clean(edit=with_alpha(0.1)), Want("clear"), id="alpha-at-the-ceiling"),
    # A stopping rule that Referee cannot check: its p value is for one look, at the planned end.
    pytest.param(
        lambda: clean(edit=with_a_sequential_stopping_rule),
        Want("clear", ("sequential_not_checked",)),
        id="sequential-stopping-rule",
    ),
    # Guardrails, and what the allow-list does when a warning is not alone.
    pytest.param(
        lambda: clean(tolerance=0.9),
        Want("clear", ("guardrail_not_verified",), (*BASE, "guardrail_not_verified")),
        id="guardrail-not-verified",
    ),
    pytest.param(
        lambda: clean(tolerance=0.5),
        Want("caution", ("verdict_caution", "guardrail_finding")),
        id="guardrail-breach-possible",
    ),
    pytest.param(
        lambda: with_finding(clean(13, days=14), finding({}, rule="RES-008")),
        Want("caution", ("verdict_caution",), SHORT),  # no allow-list in play: no plan_too_short
        id="a-second-warning-and-a-plan-of-13-days",
    ),
    pytest.param(  # beside the allowed warning, a severity that is none of the three counts as one
        lambda: with_finding(clean(14, days=14), finding({}, rule="RES-008", severity="notice")),
        Want("caution", ("verdict_caution",), SHORT),
        id="severity-outside-blocker-warning-info",
    ),
    pytest.param(
        lambda: without_results_findings(clean(14, days=14)),  # caution that no finding explains
        Want("caution", ("verdict_caution",), SHORT),
        id="caution-without-a-warning",
    ),
    pytest.param(  # the conditions of the allow-list belong to a verdict of caution
        lambda: with_finding(clean(), finding(evidence(not_run(REASON)))),
        Want("clear"),
        id="an-allowed-warning-under-clear",
    ),
    # What makes the comparison not randomised, or the effect not readable, or the arms not
    # comparable (Referee's own checks of the data, and of the design).
    pytest.param(
        lambda: clean(week_two_drift=True),  # the arms drift apart in the second week: RES-011
        Want(
            "caution",
            ("verdict_caution", "not_randomised"),
            ("criterion", "design_after_data"),
            ("not_randomised",),
        ),
        id="sample-ratio-drift-from-week-to-week",
    ),
    pytest.param(
        lambda: clean(edit=with_a_pre_period_covariate, covariate_shift=1.5),
        Want(
            "clear",
            ("not_significant", "covariate_imbalance"),
            ("criterion", "design_after_data"),
            ("covariate_imbalance",),
        ),
        id="covariate-differs-between-the-arms",
    ),
    pytest.param(
        lambda: clean(edit=after_the_treatment),
        Want(
            "clear", ("design_revise",), causal=("exposure_after_treatment",), blocking=("DES-007",)
        ),
        id="exposure-after-the-treatment",
    ),
    # Invalid, and the words that count as invalid. A sequential stopping rule is listed beside
    # the other codes under every verdict, between the verdict and the guardrail.
    pytest.param(
        lambda: with_open_window(
            clean(tolerance=0.3, edit=with_a_sequential_stopping_rule), "control"
        ),
        Want(
            "invalid",
            ("verdict_invalid", "sequential_not_checked", "guardrail_finding", "windows_open"),
            causal=("verdict_invalid",),
            blocking=("RES-004",),
        ),
        id="guardrail-breach-shown-and-a-window-open",
    ),
    pytest.param(
        lambda: replace(clean(), verdict="valid"),
        Want("invalid", ("verdict_invalid",), causal=("verdict_invalid",)),
        id="verdict-word-outside-clear-caution-invalid",
    ),
    pytest.param(
        committed_run,
        Want(
            "invalid",
            (
                "verdict_invalid",
                "design_revise",
                "not_significant",
                "not_randomised",
                "several_arms",
            ),
            ("criterion", "design_after_data"),
            causal=("verdict_invalid", "not_randomised"),
            blocking=("RES-001", "RES-002", "DES-001"),
        ),
        id="committed-export",
    ),
]


@pytest.mark.parametrize(("make", "want"), LADDER)
def test_gate_ladder_on_real_runs(make: Callable[[], RefereeRun], want: Want) -> None:
    gates = compute_gates(make(), randomisation_stated=True)
    assert (
        gates.verdict,
        gates.causal_blockers,
        gates.ship_blockers,
        gates.caveats,
        gates.blocking_rule_ids,
    ) == (want.verdict, want.causal, want.ship, want.caveats, want.blocking)
    assert_consistent(gates)


def several_faults(spec: dict[str, Any]) -> None:
    """Exposure after the treatment, a direction against the data, a sequential stopping rule and
    an alpha above the ceiling at once. The hypothesis is not two-sided: one spec has one direction,
    and a two-sided one would list `direction_unregistered` where a wrong one lists
    `not_significant`."""
    for edit in (
        after_the_treatment,
        expecting_a_decrease,
        with_a_sequential_stopping_rule,
        with_alpha(0.2),
    ):
        edit(spec)


def test_a_sequential_stopping_rule_is_listed_beside_every_other_code_in_the_tuple_order() -> None:
    run = with_a_third_arm(clean(edit=several_faults))

    gates = compute_gates(run, randomisation_stated=False)

    assert gates.ship_blockers == (
        "design_revise",
        "not_significant",
        "alpha_too_high",
        "sequential_not_checked",
        "not_randomised",
        "several_arms",
    )


# What closes ship besides the verdict, each run on both branches so that a condition read on one
# branch only fails: the clear 21-day run, and the 14-day caution run the allow-list opens. The
# window is left open on the first arm under clear and on the second under caution.
BRANCHES = {"clear": {"plan": None, "days": 21}, "caution": {"plan": 14, "days": 14}}
OPEN_ARM = {"clear": "control", "caution": "variant_b"}


def a_two_sided_fall(spec: dict[str, Any]) -> None:
    two_sided(spec)
    with_the_arms_swapped(spec)


AXIS = [
    pytest.param(without_procedure, None, True, "design_revise", id="design-revise"),
    pytest.param(
        None,
        lambda run, branch: replace(run, design_recommendation="valid"),
        True,
        "design_revise",
        id="design-word-outside-proceed-and-revise",
    ),
    pytest.param(expecting_a_decrease, None, True, "not_significant", id="wrong-direction"),
    # A two-sided hypothesis names no direction, so a fall cannot be told from a win.
    pytest.param(two_sided, None, True, "direction_unregistered", id="two-sided-rise"),
    pytest.param(a_two_sided_fall, None, True, "direction_unregistered", id="two-sided-fall"),
    pytest.param(with_alpha(0.11), None, True, "alpha_too_high", id="alpha-above-the-ceiling"),
    pytest.param(
        with_a_sequential_stopping_rule,
        None,
        True,
        "sequential_not_checked",
        id="sequential-stopping-rule",
    ),
    pytest.param(
        with_a_guardrail_that_cannot_be_verified,
        None,
        True,
        "guardrail_not_verified",
        id="guardrail-not-verified",
    ),
    pytest.param(None, None, False, "not_randomised", id="randomisation-not-stated"),
    pytest.param(
        None, lambda run, branch: with_a_third_arm(run), True, "several_arms", id="three-arms"
    ),
    pytest.param(
        None,
        lambda run, branch: with_finding(run, finding({}, rule="RES-004", severity="info")),
        True,
        "guardrail_finding",
        id="guardrail-info-finding",
    ),
    pytest.param(
        None,
        lambda run, branch: with_open_window(run, OPEN_ARM[branch]),
        True,
        "windows_open",
        id="window-open-on-one-arm",
    ),
    pytest.param(
        None,
        lambda run, branch: taken_before_the_planned_end(run),
        True,
        "ran_short_of_plan",
        id="export-before-the-planned-end",
    ),
]


@pytest.mark.parametrize("branch", list(BRANCHES))
@pytest.mark.parametrize(("spec_edit", "view_edit", "stated", "closes"), AXIS)
def test_each_other_ship_condition_closes_ship_alone_on_both_branches(
    branch: str,
    spec_edit: Callable[[dict[str, Any]], None] | None,
    view_edit: Callable[[RefereeRun, str], RefereeRun] | None,
    stated: bool,
    closes: str,
) -> None:
    run = clean(**BRANCHES[branch], edit=spec_edit)
    if view_edit is not None:
        run = view_edit(run, branch)
    gates = compute_gates(run, randomisation_stated=stated)
    assert gates.verdict == branch  # the branches are named after the verdict word they give
    assert gates.ship_blockers == (closes,)
    assert gates.causal_allowed is (closes != "not_randomised")  # an open window is not a cause
    assert gates.design_recommendation == ("revise" if closes == "design_revise" else "proceed")
    assert_consistent(gates)


def with_a_different_table(**changes: Any) -> Callable[[RefereeRun], RefereeRun]:
    """The run with its effect table (what Referee prints, as the report withholds it) changed."""

    def edit(run: RefereeRun) -> RefereeRun:
        return replace(run, effect=replace(run.effect, **changes))

    return edit


def with_rows(**changes: Any) -> Callable[[RefereeRun], RefereeRun]:
    """The run whose effect table has these figures in every row."""

    def edit(run: RefereeRun) -> RefereeRun:
        rows = tuple(replace(row, **changes) for row in run.effect.rows)
        return replace(run, effect=replace(run.effect, rows=rows))

    return edit


# Everything the table can say, each as the edit of a clear, significant run.
TABLE_EDITS = {
    "a-p-value-above-alpha": with_rows(adjusted_p_value=0.6),
    "a-fall-against-a-registered-rise": with_rows(difference=-0.1),
    "no-estimate": with_rows(difference=None),
    "a-table-that-is-not-readable": with_a_different_table(readable=False),
    "a-window-open-on-one-arm": lambda run: with_open_window(run, "variant_b"),
    "a-covariate-that-differs": with_a_different_table(
        covariate_balance_flagged_arms=("variant_b",)
    ),
}


def test_the_codes_that_the_effect_table_can_change_are_the_ones_the_report_leaves_out() -> None:
    base = compute_gates(clean(), randomisation_stated=True)
    assert base.ship_blockers == ()

    changed: set[str] = set()
    for edit in TABLE_EDITS.values():
        gates = compute_gates(edit(clean()), randomisation_stated=True)
        changed |= set(gates.ship_blockers)

    assert changed == set(EFFECT_TABLE_BLOCKERS)
    assert set(EFFECT_TABLE_BLOCKERS) <= set(SHIP_BLOCKERS)


ALLOW_LIST_ROWS = [
    pytest.param(
        finding(evidence(not_run(entry.reason)), rule=entry.rule_id),
        True,
        id=f"table-row-{entry.rule_id}-{entry.reason}",
    )
    for entry in ALLOW_LIST
] + [
    pytest.param(finding(evidence(not_run(REASON), flagged=1)), False, id="flagged"),
    pytest.param(
        finding(evidence({**not_run(REASON), "status": "not_flagged"})), False, id="evaluated-entry"
    ),
    pytest.param(
        finding(evidence(not_run(REASON), evaluated(), not_run(REASON))),
        False,
        id="a-tested-metric-between-two-not-run-ones",
    ),
    pytest.param(finding(evidence()), False, id="empty-tests"),
    pytest.param(
        finding(
            {
                **evidence(not_run(OTHER_REASON)),
                "plans": {"variant_b": {"reason": REASON}},  # the plan's reason does not change
            }
        ),
        False,
        id="the-reason-of-the-plan-is-not-the-reason-of-the-test",
    ),
    pytest.param(finding(evidence(not_run(REASON)), rule="RES-004"), False, id="another-rule"),
    pytest.param(finding(evidence(not_run(REASON)), severity="info"), False, id="info"),
    pytest.param(finding(evidence(not_run(REASON)), review="design"), False, id="design-review"),
    pytest.param(finding({}), False, id="no-evidence"),
    pytest.param(finding({"tests": [not_run(REASON)]}), False, id="no-summary"),
    pytest.param(
        finding({"summary": {"flagged": 0}, "tests": (not_run(REASON),)}), False, id="tests-a-tuple"
    ),
    pytest.param(finding(evidence({"status": "not_evaluated"})), False, id="entry-without-reason"),
    pytest.param(finding(evidence("not_evaluated")), False, id="entry-not-a-mapping"),
    pytest.param(
        finding(evidence({"status": "not_evaluated", "reason": [REASON]})),
        False,
        id="reason-not-hashable",
    ),
]


@pytest.mark.parametrize(("found", "on_the_list"), ALLOW_LIST_ROWS)
def test_allow_list(found: FindingView, on_the_list: bool) -> None:
    assert warning_on_allow_list(found) is on_the_list


def row(
    arm: str = "variant_b",
    *,
    difference: float | None = 0.1,
    adjusted_p: float | None = 0.001,
    p: float | None = None,
    error: str | None = None,
    cuped: AdjustedView | None = None,
) -> EffectRow:
    return EffectRow(
        arm=arm,
        mean_treatment=0.3,
        mean_control=0.2,
        difference=difference,
        ci_low=0.0,
        ci_high=0.2,
        relative_difference=0.5,
        p_value=adjusted_p if p is None else p,
        adjusted_p_value=adjusted_p,
        error=error,
        adjusted=cuped,
    )


def cuped(
    *,
    difference: float | None = 0.1,
    adjusted_p: float | None = 0.001,
    error: str | None = None,
    flagged: bool = False,
) -> AdjustedView:
    return AdjustedView(
        difference=difference,
        ci_low=0.0,
        ci_high=0.2,
        relative_difference=0.5,
        p_value=adjusted_p,
        adjusted_p_value=adjusted_p,
        error=error,
        balance_flagged=None if error is not None else flagged,
    )


NO_ROW = "every unit has the same outcome, so nothing can be tested"
NO_BLOCK = "the covariate does not vary, so nothing can be adjusted for"
SIGNIFICANCE = [
    # (the arms' effect rows, changes to the registered spec, a covariate was applied, the table is
    # readable): the arms found significant, and a text the reason must show and one it must not.
    pytest.param((row(adjusted_p=0.0499),), {}, False, True, (True,), None, id="just-below-alpha"),
    pytest.param(
        (row(adjusted_p=0.05),),
        {},
        False,
        True,
        (False,),
        "not below the registered alpha",
        id="equal-to-alpha",
    ),
    pytest.param(
        (row(adjusted_p=0.02),), {"alpha": 0.01}, False, True, (False,), None, id="registered-alpha"
    ),
    pytest.param(
        (row(adjusted_p=0.06, p=0.03),),  # two comparisons: the raw p is half of the adjusted one
        {},
        False,
        True,
        (False,),
        None,
        id="adjusted-p-not-raw-p",
    ),
    pytest.param(
        (row(difference=-0.1),),
        {},
        False,
        True,
        (False,),
        "not in the registered direction",
        id="wrong-sign",
    ),
    pytest.param(
        (row(difference=-0.1),),
        {"direction": "decrease"},
        False,
        True,
        (True,),
        None,
        id="decrease",
    ),
    # Referee shows a difference rounded to six digits: one of exactly 0.0 is in no direction.
    pytest.param(
        (row(difference=0.0),),
        {},
        False,
        True,
        (False,),
        "not in the registered direction",
        id="zero-difference-is-no-rise",
    ),
    pytest.param(
        (row(difference=0.0),),
        {"direction": "decrease"},
        False,
        True,
        (False,),
        "not in the registered direction",
        id="zero-difference-is-no-fall",
    ),
    pytest.param(
        (row(difference=-0.1),),
        {"direction": "two_sided"},
        False,
        True,
        (True,),  # significant by its p value alone: the sign is not looked at
        "registers no direction",
        id="two-sided",
    ),
    pytest.param(
        (row(error=NO_ROW, difference=None, adjusted_p=None, cuped=None),),
        {},
        True,  # a covariate was applied, and this arm has no block to read
        True,
        (False,),
        "same outcome",
        id="row-error-and-a-covariate",
    ),
    pytest.param(
        (row(difference=None), row("variant_c", adjusted_p=None)),
        {},
        False,
        True,
        (False, False),
        None,
        id="half-an-estimate",
    ),
    pytest.param((row(),), {}, False, False, (False,), None, id="not-readable"),
    pytest.param(
        (row(adjusted_p=0.3, difference=-0.1, cuped=cuped(adjusted_p=0.001, difference=0.1)),),
        {},
        True,
        True,
        (True,),
        None,
        id="cuped-block-is-the-row-used",
    ),
    pytest.param(
        (row(cuped=cuped(error=NO_BLOCK, difference=None, adjusted_p=None)),),
        {},
        True,
        True,
        (False,),
        "does not vary",
        id="cuped-block-without-an-estimate",
    ),
    pytest.param(
        (row(cuped=cuped(flagged=True)),),
        {},
        True,
        True,
        (False,),
        "not to read the adjusted estimate",
        id="cuped-block-that-referee-says-not-to-read",
    ),
    pytest.param(
        (row("variant_b"), row("variant_c", adjusted_p=0.2), row("variant_d")),
        {},
        False,
        True,
        (True, False, True),
        None,
        id="an-arm-in-the-middle-is-not-significant",
    ),
    pytest.param((), {}, False, True, (), None, id="no-rows"),
]


@pytest.mark.parametrize(
    ("rows", "registered", "applied", "readable", "significant", "shown"), SIGNIFICANCE
)
def test_significance_is_a_named_criterion(
    rows: tuple[EffectRow, ...],
    registered: dict[str, Any],
    applied: bool,
    readable: bool,
    significant: tuple[bool, ...],
    shown: str | None,
) -> None:
    base = clean()  # clear, two arms, direction increase, alpha 0.05: nothing else closes ship
    run = replace(
        base,
        spec=replace(base.spec, **registered),
        effect=replace(base.effect, rows=rows, covariate_applied=applied, readable=readable),
    )
    gates = compute_gates(run, randomisation_stated=True)
    assert tuple(s.significant for s in gates.significance) == significant
    assert tuple(s.arm for s in gates.significance) == tuple(r.arm for r in rows)
    assert {s.row for s in gates.significance} <= {"adjusted" if applied else "unadjusted"}
    assert gates.primary_significant is (significant != () and all(significant))
    # Significance alone: a two-sided hypothesis is significant by its p value and never ships.
    not_significant = () if gates.primary_significant else ("not_significant",)
    two_sided_blocker = (
        ("direction_unregistered",) if registered == {"direction": "two_sided"} else ()
    )
    assert gates.ship_blockers == (*not_significant, *two_sided_blocker)
    assert_no_effect_number(gates)
    # Referee's own word that an adjusted estimate is not to be read is a field of its arm, and the
    # reason begins with the arm and the row, which the request to the model leaves out.
    assert tuple(s.not_to_be_read for s in gates.significance) == tuple(
        applied and r.adjusted is not None and r.adjusted.balance_flagged is True for r in rows
    )
    for item in gates.significance:
        assert item.reason == f"{item.arm} ({item.row} row): {item.detail}"
    if shown is not None:  # a reason that fails says which condition failed
        assert shown in gates.significance[0].reason


@pytest.mark.parametrize(
    ("adjustment", "p_value"),
    [("bonferroni", "the adjusted p value"), ("none", "the p value")],
)
@pytest.mark.parametrize(("adjusted_p", "says"), [(0.001, "is below"), (0.6, "is not below")])
def test_the_reason_names_the_p_value_that_the_spec_corrects_or_does_not(
    adjustment: str, p_value: str, adjusted_p: float, says: str
) -> None:
    base = clean()
    effect = replace(base.effect, adjustment=adjustment, rows=(row(adjusted_p=adjusted_p),))

    (item,) = compute_gates(replace(base, effect=effect), randomisation_stated=True).significance

    assert f"{p_value} {says} the registered alpha" in item.detail
    assert ("the adjusted p value" in item.detail) is (adjustment == "bonferroni")


def test_the_codes_that_read_the_table_are_hidden_only_while_the_table_is_not_shown() -> None:
    codes = ("verdict_invalid", "not_significant", "not_randomised", "covariate_imbalance")
    invalid = compute_gates(committed_run(), randomisation_stated=True)
    clear = compute_gates(clean(), randomisation_stated=True)
    flagged_summary = no_verdict_gates(counts((5165, 516), (4835, 483)))

    assert shown_codes(invalid, codes) == ("verdict_invalid", "not_randomised")
    assert shown_codes(clear, codes) == codes
    # A per-arm summary whose sample ratio check flagged withholds its effect too, but it has no
    # effect table that its codes read.
    assert flagged_summary.effect_withheld
    assert shown_codes(flagged_summary, ("no_verdict",)) == ("no_verdict",)
    assert [code in EFFECT_TABLE_BLOCKERS for code in codes] == [False, True, False, True]


def counts(
    control: tuple[int, int],
    treatment: tuple[int, int],
    allocation: tuple[float, float] | None = (0.5, 0.5),
    **changes: Any,
) -> CountsRun:
    """Referee's counts-level functions on (units, successes) pairs, with fields edited by hand."""
    run = run_counts(
        CountsArm(name="Original", units=control[0], successes=control[1]),
        CountsArm(name="Offer page", units=treatment[0], successes=treatment[1]),
        allocation=allocation,
    )
    return replace(run, **changes)


NO_VERDICT = [
    # (the readout, effect withheld, a small count is printed)
    pytest.param(counts((5165, 516), (4835, 483)), True, False, id="sample-ratio-flagged"),
    pytest.param(
        counts((100, 10), (100, 0), None), False, True, id="no-allocation-zero-success-arm"
    ),
    pytest.param(counts((500, 480), (500, 495)), False, True, id="495-of-500"),
    pytest.param(counts((100, 10), (100, 90)), False, False, id="10-successes-and-10-failures"),
    pytest.param(
        counts((100, 15), (100, 30), small_count_threshold=20), False, True, id="threshold-of-run"
    ),
]


@pytest.mark.parametrize(("run", "withheld", "small"), NO_VERDICT)
def test_no_verdict_gates(run: CountsRun, withheld: bool, small: bool) -> None:
    gates = no_verdict_gates(run)
    assert (gates.verdict, gates.design_recommendation) == ("none", "none")
    assert (gates.causal_allowed, gates.ship_allowed) == (False, False)
    assert (gates.causal_blockers, gates.ship_blockers) == (("no_verdict",), ("no_verdict",))
    assert gates.allowed_actions == SAFE
    assert (gates.randomised, gates.primary_significant) == (False, False)
    assert (gates.significance, gates.blocking_rule_ids) == ((), ())
    assert gates.effect_withheld is withheld
    assert gates.caveats == (
        "units_basis",
        "interval_method",
        *(("small_counts",) if small else ()),
    )
