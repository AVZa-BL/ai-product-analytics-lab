"""What Referee's verdict lets the report say and recommend.

Two ways to a ship recommendation: verdict clear, or verdict caution when every warning of the
results review is on the allow-list below (Analyst's IV's own judgement, layered on Referee's
verdict; the report says so next to the recommendation). The second way has two conditions of its
own (the plan and the length of the data). Every ship, under clear as well, needs the test to have
run to its planned length (ran_short_of_plan), the outcome windows closed (windows_open: no
analysed player left out of the effect row because an outcome window was still open at the
export), a hypothesis that names a direction (direction_unregistered), an alpha of at most
ALPHA_CEILING, a stopping rule that Referee can check (sequential_not_checked: it has no test
for repeated looks, so its p value is for one look at the planned end) and no guardrail whose
breach the data cannot rule out. A per-arm summary has no Referee review at all:
`no_verdict_gates` closes causal wording and ship and leaves hold, rerun, fix_tracking open.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Literal

from analyst_iv.referee_bridge import (
    AdjustedView,
    CountsRun,
    EffectRow,
    EffectView,
    FindingView,
    Recommendation,
    RefereeRun,
    SpecView,
    Verdict,
)

GateVerdict = Verdict | Literal["none"]  # "none": no Referee review ran (a per-arm summary)
GateRecommendation = Recommendation | Literal["none"]
Action = Literal["ship", "hold", "rerun", "fix_tracking"]
ACTIONS: tuple[Action, ...] = ("ship", "hold", "rerun", "fix_tracking")

# Why ship or causal wording is closed (stable codes; REASONS, below, has a sentence for each).
SHIP_BLOCKERS = (
    "no_verdict",  # counts path: no Referee review ran
    "verdict_invalid",
    "verdict_caution",  # caution, and a warning of the results review is not on the allow-list
    "design_revise",
    "not_significant",
    "direction_unregistered",  # a two-sided hypothesis: a fall cannot be told from a win
    "alpha_too_high",  # the registered alpha is above ALPHA_CEILING
    "sequential_not_checked",  # a sequential stopping rule: Referee has no test for repeated looks
    "guardrail_finding",
    "guardrail_not_verified",  # within tolerance, but the data cannot rule out a breach
    "not_randomised",  # no document says assignment was random, or Referee found RES-001 or RES-011
    "covariate_imbalance",  # Referee says not to read the adjusted estimate: its covariate differs
    "several_arms",
    "plan_too_short",  # ship under caution only: planned days under ALLOW_LIST_MIN_PLAN_DAYS
    "ran_short_of_plan",  # any verdict: an interim export, or fewer days assigned than planned
    "windows_open",  # any verdict: analysed players left out, outcome window still open
    # Ship under caution only: observed days over the maximum, or players left out of every count
    # because they were assigned before the start date (their days cannot be seen).
    "data_spans_three_weeks",
)
# The codes whose condition reads Referee's effect table: its rows (the p value and the sign of each
# difference), the covariate check of its adjusted block and the players it left out of the effect
# row. While the effect is withheld nothing names them, neither the report nor the request to the
# model nor the verifier, so that what is said of ship is the same whatever the table holds;
# tests/test_gates.py keeps this list equal to the codes that a change of the table can change.
EFFECT_TABLE_BLOCKERS = ("not_significant", "covariate_imbalance", "windows_open")
# exposure_after_treatment: the design review's blocker DES-007, the arms are not comparable.
CAUSAL_BLOCKERS = (
    "no_verdict",
    "verdict_invalid",
    "not_randomised",
    "covariate_imbalance",
    "exposure_after_treatment",
)
# What a closed ship says in place of the reasons that read the effect table, wherever it is said.
TABLE_NOT_SHOWN = (
    "Reasons that read the effect table are left out, because that table is not shown."
)
# Caveats the report must print when they apply (stable codes; the report owns the sentences).
CAVEATS = (
    "criterion",  # what "significant" means here and its limits
    "randomisation_from_brief",  # randomisation is taken from the brief, not verified
    "design_after_data",  # the spec was written after the data
    "guardrail_not_verified",  # a guardrail the data cannot rule out a breach of
    "short_plan",  # a plan under 21 days: RES-007 did not run (not printed with allow_list_ship)
    "no_export_time",  # no export time: Referee checked no outcome window
    "allow_list_ship",  # ship under caution rests on the allow-list, not on Referee
    "units_basis",  # counts path: units are what the table's column counts, taken as independent
    "interval_method",  # counts path: Wilson and Wald intervals, a pooled z test, one comparison
    "small_counts",  # counts path: fewer than small_count_threshold successes or failures in an arm
)


@dataclass(frozen=True, kw_only=True)
class AllowedWarning:
    """One row of the ship allow-list: a warning that may stay under a ship recommendation."""

    rule_id: str  # the warning's rule, e.g. "RES-007"
    reason: str  # the reason code every not-run test of that finding must carry
    why: str  # one line the report prints beside the recommendation


# One row per allowed (rule, reason); tests/test_gates.py makes one test row per entry.
ALLOW_LIST: tuple[AllowedWarning, ...] = (
    AllowedWarning(
        rule_id="RES-007",
        reason="window_holds_fewer_than_3_blocks",
        why="the stated plan is shorter than 21 days, so the cohort check did not run: a limit of "
        "the plan, not a finding about the data",
    ),
)
ALLOW_LIST_MIN_PLAN_DAYS = 14  # under caution a shorter plan never ships (plan_too_short)
# Under caution, data that span more days than this never ship (data_spans_three_weeks): the plan
# the brief states hides that the data could hold three weekly cohorts (RES-007 reads the plan).
# So do data of which Referee leaves players out for being assigned before the start date: the
# days of those players are not counted.
ALLOW_LIST_MAX_OBSERVED_DAYS = 20
ALPHA_CEILING = 0.10  # a registered alpha above this never ships (alpha_too_high)
# Three weekly blocks, the least RES-007 needs: a plan under this many days cannot run the check.
_SHORT_PLAN_DAYS = 21


# Why each code of SHIP_BLOCKERS and CAUSAL_BLOCKERS closes ship or causal wording, in a sentence
# that has no number computed from the data. A gate lists its codes in the order of the tuples, so
# the first is the most basic one: no review, then the verdict. The verifier gives the model these
# sentences and the report prints them beside the codes, so that they cannot differ.
REASONS: dict[str, str] = {
    "no_verdict": "no Referee review ran",
    "verdict_invalid": "Referee's verdict is invalid",
    "verdict_caution": "Referee's verdict is caution and a warning is not on the allow-list",
    "design_revise": "Referee's design review recommends revise",
    "not_significant": (
        "not every comparison of the primary metric is significant by Analyst's IV's own criterion"
    ),
    "direction_unregistered": (
        "the registered hypothesis is two-sided, so it names no direction and a fall cannot be "
        "told from a win: register increase or decrease to allow a ship"
    ),
    "alpha_too_high": (
        f"the registered alpha is above {ALPHA_CEILING}, so a chance win is too likely"
    ),
    "sequential_not_checked": (
        "the spec registers a sequential stopping rule, which Referee cannot check: its p value "
        "is for one look at the planned end; a ship needs a test that was analysed once, at its "
        "planned end"
    ),
    "guardrail_finding": "Referee has a finding on a guardrail (RES-004)",
    "guardrail_not_verified": (
        "a guardrail is within its tolerance but the data cannot rule out a breach (Referee counts "
        "it as not verified)"
    ),
    "not_randomised": "the comparison is not shown to be randomised",
    "covariate_imbalance": (
        "Referee says not to read the adjusted estimate, because the covariate differs between "
        "the arms, so the comparison is not shown to be randomised"
    ),
    "several_arms": "the test has more than two arms",
    "plan_too_short": (
        f"the allow-list does not apply: the plan is shorter than {ALLOW_LIST_MIN_PLAN_DAYS} days"
    ),
    "ran_short_of_plan": (
        "the test did not run to its planned length: Referee marks the export as taken before the "
        "planned end, or the assignments span fewer days than the plan"
    ),
    "windows_open": (
        "Referee left analysed players out of the effect row because their outcome window was "
        "still open at the export, so ship waits for an export taken after the last window closes"
    ),
    "data_spans_three_weeks": (
        f"the allow-list does not apply: the data span more than {ALLOW_LIST_MAX_OBSERVED_DAYS} "
        "days, or players assigned before the start date are left out of every count, so the "
        "plan the brief states is not the test that ran (state the plan that was run)"
    ),
    "exposure_after_treatment": (
        "Referee's design review has a blocker (DES-007): exposure is recorded after the "
        "treatment starts acting, so the arms are not comparable"
    ),
}


@dataclass(frozen=True, kw_only=True)
class ArmSignificance:
    arm: str
    significant: bool
    row: Literal["adjusted", "unadjusted"]  # the CUPED block is used when it applied
    # Referee says not to read this arm's adjusted estimate (its covariate differs between the
    # arms): the one place that the report, the ledger, the request and the verifier read it from.
    not_to_be_read: bool
    # One sentence with no number and no arm, since the arm's name is the sender's: the readout
    # prints it with the arm, and an effect may be withheld.
    detail: str

    @property
    def reason(self) -> str:
        """The detail with the arm and the row it is about in front of it."""
        return f"{self.arm} ({self.row} row): {self.detail}"


@dataclass(frozen=True, kw_only=True)
class Gates:
    verdict: GateVerdict
    design_recommendation: GateRecommendation
    effect_withheld: bool  # invalid verdict, or a flagged sample ratio check: no effect number
    randomised: bool  # stated in a document, no RES-001 or RES-011, no covariate not to be read
    primary_significant: bool  # Analyst's IV's own criterion on Referee's effect row
    significance: tuple[ArmSignificance, ...]
    causal_allowed: bool
    ship_allowed: bool
    allowed_actions: tuple[Action, ...]  # hold, rerun and fix_tracking are never closed
    ship_blockers: tuple[str, ...]  # subset of SHIP_BLOCKERS, empty when ship_allowed
    causal_blockers: tuple[str, ...]  # subset of CAUSAL_BLOCKERS, empty when causal_allowed
    caveats: tuple[str, ...]  # subset of CAVEATS
    blocking_rule_ids: tuple[str, ...]  # results blockers, then design blockers


def _get(value: object, key: str) -> Any:
    """value[key] for a mapping, None for anything else: evidence is not trusted to have a shape."""
    return value.get(key) if isinstance(value, Mapping) else None


def warning_on_allow_list(finding: FindingView) -> bool:
    """True when a warning of the results review is covered by an ALLOW_LIST row.

    Reads only the finding's evidence, over every entry of evidence["tests"] (never
    evidence["plans"]): summary.flagged is 0, tests is not empty, and each test has status
    "not_evaluated" and a reason that an ALLOW_LIST row of this rule allows. Any other rule,
    severity or review is False, and so is evidence of another shape (a missing key, a tests
    entry without a reason): the predicate never raises.
    """
    if (finding.review, finding.severity) != ("results", "warning"):
        return False
    # A tuple, not a set: a reason that is a list is compared, not hashed.
    reasons = tuple(row.reason for row in ALLOW_LIST if row.rule_id == finding.rule_id)
    tests = _get(finding.evidence, "tests")
    return (
        _get(_get(finding.evidence, "summary"), "flagged") == 0
        and isinstance(tests, list)
        and len(tests) > 0
        and all(
            _get(test, "status") == "not_evaluated" and _get(test, "reason") in reasons
            for test in tests
        )
    )


def p_value_name(effect: EffectView) -> str:
    """What a sentence of the gates or of the report calls the p value of an arm: adjusted only when
    the spec registers a correction for its comparisons (with none, Referee's adjusted p value is
    the plain one)."""
    return "the adjusted p value" if effect.adjustment != "none" else "the p value"


def _arm_significance(effect: EffectView, row: EffectRow, spec: SpecView) -> ArmSignificance:
    """The criterion for one arm: the row Referee prints (the CUPED block when it applied) must have
    an adjusted p below the registered alpha and a difference in the registered direction, and an
    adjusted estimate that Referee does not mark as not to be read. A two-sided hypothesis
    registers no direction: its arm is significant by the p value alone (ship is closed by
    `direction_unregistered`). The p value is called adjusted only when the spec registers a
    correction for the comparisons."""
    used: Literal["adjusted", "unadjusted"] = (
        "adjusted" if effect.covariate_applied else "unadjusted"
    )
    estimate = row.adjusted if effect.covariate_applied else row
    p_name = p_value_name(effect)
    significant = not_to_be_read = False
    if not effect.readable:
        detail = "Referee does not call the effect table readable"
    elif estimate is None or estimate.adjusted_p_value is None or estimate.difference is None:
        said = row.error or (estimate.error if estimate is not None else None) or "no estimate"
        detail = f"Referee gives no estimate ({said})"
    elif isinstance(estimate, AdjustedView) and estimate.balance_flagged:
        not_to_be_read = True
        detail = (
            "Referee says not to read the adjusted estimate, because the covariate differs "
            "between the arms"
        )
    else:
        p, difference = estimate.adjusted_p_value, estimate.difference
        below_alpha = p < spec.alpha  # equal is not significant
        in_direction = {"increase": difference > 0, "decrease": difference < 0, "two_sided": True}[
            spec.direction
        ]
        significant = below_alpha and in_direction
        if not below_alpha:
            detail = f"{p_name} is not below the registered alpha"
        elif not in_direction:
            detail = f"the difference is not in the registered direction ({spec.direction})"
        elif spec.direction == "two_sided":
            detail = (
                f"{p_name} is below the registered alpha; the hypothesis is two-sided, so it "
                "registers no direction"
            )
        else:
            detail = (
                f"{p_name} is below the registered alpha and the difference is in the "
                f"registered direction ({spec.direction})"
            )
    return ArmSignificance(
        arm=row.arm,
        significant=significant,
        row=used,
        not_to_be_read=not_to_be_read,
        detail=detail,
    )


def _listed(order: tuple[str, ...], applies: Mapping[str, bool]) -> tuple[str, ...]:
    """The codes of `order` that apply, in the order the module declares them."""
    return tuple(code for code in order if applies.get(code))


def table_not_shown(gates: Gates) -> bool:
    """True while the report does not show Referee's effect table: an invalid verdict withholds it.
    A per-arm summary whose sample ratio check flagged withholds its effect too, but it has no
    effect table, and none of its codes reads one."""
    return gates.effect_withheld and gates.verdict != "none"


def shown_codes(gates: Gates, codes: tuple[str, ...]) -> tuple[str, ...]:
    """The codes that may be said to a reader, to the model or in a message of the verifier. While
    the effect table is not shown the codes that read it are left out, whatever the table holds, and
    whoever says the others says that some were left out (`TABLE_NOT_SHOWN`)."""
    if not table_not_shown(gates):
        return codes
    return tuple(code for code in codes if code not in EFFECT_TABLE_BLOCKERS)


def compute_gates(run: RefereeRun, *, randomisation_stated: bool) -> Gates:
    """Decide what a Referee run lets the report say and recommend; pure, no I/O.

    Causal wording needs a verdict of clear or caution, a randomised comparison and no design
    blocker that makes the arms incomparable (DES-007, exposure recorded after the treatment
    acts). A comparison is randomised when a document says so and Referee raised neither sample
    ratio finding (RES-001, RES-011) nor a covariate imbalance that makes the adjusted estimate
    not to be read; they are two codes (`not_randomised`, `covariate_imbalance`), the second of
    which reads the effect table. Ship needs verdict clear, or caution with at least one warning
    of the results review, all of them on the allow-list, and, on that path only, a plan of at
    least ALLOW_LIST_MIN_PLAN_DAYS and data over at most ALLOW_LIST_MAX_OBSERVED_DAYS from which
    no player was left out for being assigned before the start date. On both paths ship needs a
    design recommendation of proceed, a significant primary metric, a hypothesis that names a
    direction, an alpha of at most ALPHA_CEILING, a stopping rule that is not sequential, no
    RES-004 finding of any severity, no guardrail whose breach the data cannot rule out, a
    randomised comparison, exactly two arms, a test that ran to its planned length (Referee did
    not mark the export interim and the assignments span at least the planned days) and no
    outcome window left open. A spec with no stopping rule at all is Referee's own design
    blocker (PRO-001), which closes ship through the design recommendation. Every condition is
    evaluated whatever the others say, so a closed ship lists every code that applies. A verdict
    word outside clear, caution and invalid is treated as invalid and a design word other than
    proceed as revise (the closed defaults).
    """
    verdict: Verdict = run.verdict if run.verdict in ("clear", "caution") else "invalid"
    design: Recommendation = "proceed" if run.design_recommendation == "proceed" else "revise"
    # Two reasons for a comparison that is not shown to be randomised: the brief and Referee's two
    # findings, and the covariate check, which reads the effect table.
    stated = randomisation_stated and not any(
        found.rule_id in ("RES-001", "RES-011") for found in run.findings
    )
    imbalance = bool(run.effect.covariate_balance_flagged_arms)
    randomised = stated and not imbalance
    significance = tuple(_arm_significance(run.effect, row, run.spec) for row in run.effect.rows)
    primary_significant = bool(significance) and all(item.significant for item in significance)
    # Every warning of the results review must be on the allow-list; a severity that is neither
    # blocker, warning nor info counts as a warning, and an info finding is not looked at.
    warnings = [
        found
        for found in run.findings
        if found.review == "results" and found.severity not in ("blocker", "info")
    ]
    # A verdict of caution that no warning explains is not on the list: nothing was checked.
    allow_list_path = (
        verdict == "caution" and bool(warnings) and all(map(warning_on_allow_list, warnings))
    )
    guardrails = run.statistics.guardrails
    population = run.population
    ship_blockers = _listed(
        SHIP_BLOCKERS,
        {
            "verdict_invalid": verdict == "invalid",
            "verdict_caution": verdict == "caution" and not allow_list_path,
            "design_revise": design == "revise",
            "not_significant": not primary_significant,
            "direction_unregistered": run.spec.direction == "two_sided",
            "alpha_too_high": run.spec.alpha > ALPHA_CEILING,
            "sequential_not_checked": run.spec.stopping_rule == "sequential",
            "guardrail_finding": any(found.rule_id == "RES-004" for found in run.findings),
            "guardrail_not_verified": guardrails is not None and guardrails.not_verified > 0,
            "not_randomised": not stated,
            "covariate_imbalance": imbalance,
            "several_arms": len(run.spec.arms) != 2,
            "plan_too_short": allow_list_path
            and run.spec.planned_duration_days < ALLOW_LIST_MIN_PLAN_DAYS,
            # Without an export time Referee cannot call the export interim: the days still count.
            # It counts them rounded up, so a test less than a day short of its plan is not short.
            "ran_short_of_plan": bool(population.as_of_interim)
            or population.observed_days < run.spec.planned_duration_days,
            "windows_open": any(players > 0 for players in run.effect.left_out.values()),
            "data_spans_three_weeks": allow_list_path
            and (
                population.observed_days > ALLOW_LIST_MAX_OBSERVED_DAYS
                or population.ignored_before_start > 0
            ),
        },
    )
    causal_blockers = _listed(
        CAUSAL_BLOCKERS,
        {
            "verdict_invalid": verdict == "invalid",
            "not_randomised": not stated,
            "covariate_imbalance": imbalance,
            "exposure_after_treatment": "DES-007" in run.design_blocking_rule_ids,
        },
    )
    ship_allowed = not ship_blockers
    allow_list_ship = verdict == "caution" and ship_allowed
    return Gates(
        verdict=verdict,
        design_recommendation=design,
        effect_withheld=verdict == "invalid",
        randomised=randomised,
        primary_significant=primary_significant,
        significance=significance,
        causal_allowed=not causal_blockers,
        ship_allowed=ship_allowed,
        allowed_actions=tuple(action for action in ACTIONS if action != "ship" or ship_allowed),
        ship_blockers=ship_blockers,
        causal_blockers=causal_blockers,
        caveats=_listed(
            CAVEATS,
            {
                "criterion": True,
                "randomisation_from_brief": randomised,
                "design_after_data": True,
                "guardrail_not_verified": guardrails is not None and guardrails.not_verified > 0,
                "short_plan": run.spec.planned_duration_days < _SHORT_PLAN_DAYS
                and not allow_list_ship,
                "no_export_time": run.population.as_of_time is None,
                "allow_list_ship": allow_list_ship,
            },
        ),
        blocking_rule_ids=run.blocking_rule_ids + run.design_blocking_rule_ids,
    )


def no_verdict_gates(run: CountsRun) -> Gates:
    """Gates of a counts-level readout: causal wording and ship closed (no_verdict), hold, rerun and
    fix_tracking open, effect_withheld when the sample ratio check flagged. Pure, no I/O."""
    small = any(
        min(arm.successes, arm.units - arm.successes) < run.small_count_threshold
        for arm in (run.control, run.treatment)
    )
    return Gates(
        verdict="none",
        design_recommendation="none",
        effect_withheld=run.srm is not None and run.srm.flagged,
        randomised=False,
        primary_significant=False,
        significance=(),
        causal_allowed=False,
        ship_allowed=False,
        allowed_actions=("hold", "rerun", "fix_tracking"),
        ship_blockers=("no_verdict",),
        causal_blockers=("no_verdict",),
        caveats=_listed(
            CAVEATS, {"units_basis": True, "interval_method": True, "small_counts": small}
        ),
        blocking_rule_ids=(),
    )
