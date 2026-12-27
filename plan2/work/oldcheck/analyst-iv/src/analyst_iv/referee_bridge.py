"""The only module that imports Referee or reads the keys of its reports.

Everything else in analyst_iv reads the typed views below. The bridge runs the design review and
the results review on a spec dict and a folder of contract-shaped CSVs, adds the statistics a clean
run's JSON omits (srm_test, the power plan, guardrail_report), and returns Referee's output
UNREDACTED: Referee labels, the consumers withhold (computed.py keys on the verdict).

The same module calls Referee's counts-level functions for a per-arm summary (`run_counts`): no
review runs, so there is no verdict, only the sample ratio check and a two-proportion difference.
Two allow-lists read the raw evidence of single findings: computed.py (the ledger) and gates.py (the
ship allow-list); no other module reads FindingView.evidence.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import datetime
from pathlib import Path
from typing import Any, Literal

from referee import __version__
from referee.data import DataError, export_file_hashes, load_export, parse_utc
from referee.guardrails import SMALL_COUNT
from referee.methods import (
    SMALL_EXPECTED_COUNT,
    SRM_ALPHA,
    StatsError,
    proportion_interval,
    srm_test,
    two_proportion_difference,
)
from referee.report import design_report, results_report
from referee.results import ResultsContext, ResultsError
from referee.review import origin_sensitivity, review_context, review_design
from referee.rules.guardrails import guardrail_report
from referee.spec import ExperimentSpec, SpecError

Verdict = Literal["clear", "caution", "invalid"]
Recommendation = Literal["proceed", "revise"]
Severity = Literal["blocker", "warning", "info"]
Review = Literal["design", "results"]
Stage = Literal["spec", "data", "review", "counts"]


class RefereeRefusal(ValueError):
    """Referee refused the spec or the data (exit status 2); `problems` lists every one."""

    stage: Stage
    header: str  # Referee's own first line, e.g. "the experiment export has 5 problems"
    problems: tuple[str, ...]

    def __init__(self, stage: Stage, header: str, problems: tuple[str, ...]) -> None:
        super().__init__(header)
        self.stage = stage
        self.header = header
        self.problems = problems


@dataclass(frozen=True, kw_only=True)
class FindingView:
    """A Referee finding with the severity AFTER escalation."""

    review: Review
    rule_id: str  # "RES-001", "DES-001", ...
    severity: Severity
    title: str
    why_it_matters: str
    remediation: str
    evidence: Mapping[str, Any]  # raw JSON types; only the allow-lists of computed and gates


@dataclass(frozen=True, kw_only=True)
class AdjustedView:
    """The CUPED-adjusted estimate of one arm (when a covariate is registered and usable)."""

    difference: float | None
    ci_low: float | None
    ci_high: float | None
    relative_difference: float | None
    p_value: float | None
    adjusted_p_value: float | None
    error: str | None
    # Referee: the covariate differs between the arms by more than chance allows, so this estimate
    # is not to be read (None when the block has no estimate).
    balance_flagged: bool | None


@dataclass(frozen=True, kw_only=True)
class EffectRow:
    """One non-control arm against control, unadjusted; numbers are None when error is set."""

    arm: str
    mean_treatment: float | None
    mean_control: float | None
    difference: float | None  # treatment minus control
    ci_low: float | None
    ci_high: float | None
    relative_difference: float | None  # a fraction (0.354 is +35.4%); None when control mean <= 0
    p_value: float | None  # two-sided
    adjusted_p_value: float | None  # Bonferroni over arms, or p_value if adjustment is "none"
    error: str | None
    adjusted: AdjustedView | None


@dataclass(frozen=True, kw_only=True)
class EffectView:
    """Referee's effect table, as Referee prints it even when the verdict is invalid."""

    metric: str
    kind: Literal["binary", "continuous"]
    population: str
    adjustment: Literal["bonferroni", "none"]
    comparisons: int
    rows: tuple[EffectRow, ...]
    readable: bool
    covariate_applied: bool
    # The arms whose adjusted estimate Referee says not to read (the covariate differs by arm).
    covariate_balance_flagged_arms: tuple[str, ...]
    left_out: Mapping[str, int]  # arm -> analysed players left out (window open at the export)


@dataclass(frozen=True, kw_only=True)
class PopulationView:
    assigned: Mapping[str, int]  # arm -> players, in spec order
    analysed: Mapping[str, int]
    observed_days: int
    planned_duration_days: int
    as_of_time: str | None  # None: Referee was given no export time, so it checked no window
    as_of_planned_end: str | None  # the planned days and the last outcome window after the origin
    as_of_interim: bool | None  # True: the export was taken before the planned end (None: no time)
    ignored_before_start: int  # players assigned before design.start_utc, who are in no count


@dataclass(frozen=True, kw_only=True)
class SrmView:
    """srm_test on the assigned counts (recomputed; the JSON carries it only when RES-001 fires)."""

    observed: Mapping[str, int]
    expected: Mapping[str, float]
    chi_square: float
    degrees_of_freedom: int
    p_value: float
    method: Literal["chi_square", "exact"]
    flagged: bool


@dataclass(frozen=True, kw_only=True)
class PowerView:
    """plan_power on the spec (recomputed; the JSON carries it only inside RES-002 or DES-001)."""

    required_per_arm: Mapping[str, int]
    required_total: int
    required_days: int
    achievable_total: int
    achievable_mde_relative: float | None
    is_powered: bool


@dataclass(frozen=True, kw_only=True)
class GuardrailView:
    """guardrail_report(...)["summary"]; None in RefereeRun when the spec has no guardrail."""

    tests: int
    breach_shown: int
    breach_possible: int
    within_tolerance: int
    not_evaluated: int
    not_verified: int  # within tolerance, but the interval cannot rule out a breach
    line: str


@dataclass(frozen=True, kw_only=True)
class StatisticsView:
    srm: SrmView
    power: PowerView | None  # None when Referee cannot size the design (unattainable effect)
    guardrails: GuardrailView | None


@dataclass(frozen=True, kw_only=True)
class ArmView:
    name: str
    allocation: float
    is_control: bool


@dataclass(frozen=True, kw_only=True)
class SpecView:
    """The registered values the gates and the report read from the spec that was run."""

    id: str
    sha256: str
    direction: Literal["increase", "decrease", "two_sided"]
    alpha: float
    sided: str
    planned_duration_days: int
    min_duration_days: int
    arms: tuple[ArmView, ...]
    primary_metric: str
    randomization_unit: str
    has_covariate: bool
    # None when the spec has no stopping rule, which Referee's design review blocks (PRO-001).
    stopping_rule: Literal["fixed_horizon", "sequential"] | None


@dataclass(frozen=True, kw_only=True)
class RefereeRun:
    """Both reviews of one spec on one export, plus the recomputed statistics."""

    experiment_id: str
    referee_version: str
    spec: SpecView
    verdict: Verdict  # results review
    design_recommendation: Recommendation  # design review (independent of the results review)
    blocking_rule_ids: tuple[str, ...]  # results blockers, severity after escalation
    design_blocking_rule_ids: tuple[str, ...]
    findings: tuple[FindingView, ...]  # design findings, then results, each in Referee's order
    summary_lines: tuple[str, ...]  # RES-004, RES-007, RES-008: one line each, even when quiet
    population: PopulationView
    effect: EffectView
    statistics: StatisticsView


@dataclass(frozen=True, kw_only=True)
class CountsArm:
    """One arm of a per-arm summary: the table's own name for it and two whole numbers."""

    name: str
    units: int  # at least 1
    successes: int  # 0 <= successes <= units


@dataclass(frozen=True, kw_only=True)
class RateView:
    """proportion_interval on one arm: its rate and 95% Wilson interval (fractions)."""

    successes: int
    n: int
    rate: float
    ci_low: float
    ci_high: float
    confidence: float


@dataclass(frozen=True, kw_only=True)
class DifferenceView:
    """two_proportion_difference, treatment minus control (fractions, so 0.004 is 0.4 pp)."""

    difference: float
    ci_low: float  # unpooled Wald interval
    ci_high: float
    z_statistic: float  # pooled
    p_value: float  # two-sided
    confidence: float


@dataclass(frozen=True, kw_only=True)
class CountsRun:
    """Referee's counts-level functions on one control and one treatment, UNREDACTED.

    No Referee review ran: there is no verdict, no finding and no spec. `srm` is None when no
    document stated the allocation. The consumers withhold the effect numbers (rates, intervals,
    difference, z, p) when `srm.flagged`; Referee labels, the consumers withhold, as for "invalid".
    """

    referee_version: str
    control: CountsArm
    treatment: CountsArm
    allocation: tuple[float, float] | None  # (control share, treatment share), from a document
    srm: SrmView | None  # srm_test on (control units, treatment units); observed keyed by arm name
    control_rate: RateView
    treatment_rate: RateView
    difference: DifferenceView
    small_count_threshold: int  # Referee's guardrails.SMALL_COUNT (10): fewer successes or failures


def _validated(spec: Mapping[str, Any]) -> ExperimentSpec:
    try:
        return ExperimentSpec.from_dict(spec)
    except SpecError as error:
        raise RefereeRefusal("spec", str(error).splitlines()[0], error.violations) from error


def spec_violations(spec: Mapping[str, Any]) -> tuple[str, ...]:
    """Return every violation ExperimentSpec.from_dict lists for this spec dict (empty: valid)."""
    try:
        ExperimentSpec.from_dict(spec)
    except SpecError as error:
        return error.violations
    return ()


def spec_sha256(spec: Mapping[str, Any]) -> str:
    """Return Referee's fingerprint of the spec; raises RefereeRefusal(stage="spec") if invalid."""
    return _validated(spec).sha256()


def referee_version() -> str:
    """Return the installed Referee version, for the report's provenance."""
    return __version__


def _export_time(exported_at: str | None) -> datetime | None:
    if exported_at is None:
        return None
    try:
        return parse_utc(exported_at)
    except ValueError as error:
        raise RefereeRefusal(
            "data", "the export time cannot be used", (f"exported_at: {error}",)
        ) from error


def _could_not_run(error: Exception) -> RefereeRefusal:
    """What an exception of Referee's own functions is, on values that its check of a spec lets
    through: a refusal that says so and names the exception, and not a bug of this project. Only
    what Referee raises is read so: the bridge's own reading of Referee's reports stays a bug. The
    advice names every value that can fail and does not say which one did: an alpha near zero, a
    baseline of 1e-300 and a file that cannot be read all end here."""
    first = (str(error).strip().splitlines() or [""])[0][:200]
    shown = f"{type(error).__name__}: {first}" if first else type(error).__name__
    return RefereeRefusal(
        "review",
        f"Referee could not run on the registered values ({shown}): check the values registered "
        "for the design (alpha, the minimum detectable effect, the baseline, the planned "
        "duration)",
        (),
    )


def run_referee(
    spec: Mapping[str, Any],
    export_dir: str | Path,
    *,
    experiment_id: str,
    exported_at: str | None = None,
) -> RefereeRun:
    """Run both reviews; raises RefereeRefusal listing every problem Referee lists, none cut, and
    one that names the exception when Referee itself fails on the registered values.

    export_dir holds experiment_assignments.csv, experiment_exposures.csv and
    experiment_outcomes.csv (staging.stage writes them). exported_at is an ISO 8601 UTC instant
    taken from a document; None means Referee will say no outcome window was checked.
    """
    referee_spec = _validated(spec)
    spec_view = _spec_view(referee_spec)
    try:
        design = design_report(referee_spec, review_design(referee_spec))
    except Exception as error:  # Referee's own check of a spec accepts values that it cannot review
        raise _could_not_run(error) from error
    as_of = _export_time(exported_at)
    try:
        data = load_export(export_dir, experiment_id)
        hashes = export_file_hashes(export_dir)
        if as_of is not None:
            data = replace(data, exported_at=as_of)
        context = ResultsContext.of(referee_spec, data)
        review = review_context(context)
        sensitivity = origin_sensitivity(referee_spec, data, review)
    except DataError as error:
        noun = "problem" if error.total == 1 else "problems"
        header = f"the experiment export has {error.total:,} {noun}"
        raise RefereeRefusal("data", header, error.problems) from error
    except ResultsError as error:
        raise RefereeRefusal("review", error.header, error.problems) from error
    except Exception as error:
        raise _could_not_run(error) from error
    try:
        report = results_report(
            review,
            context,
            file_hashes=hashes,
            as_of_source="command line" if as_of is not None else "manifest",
            sensitivity=sensitivity,
        )
    except Exception as error:
        raise _could_not_run(error) from error
    return RefereeRun(
        experiment_id=report["experiment_id"],
        referee_version=report["referee_version"],
        spec=spec_view,
        verdict=report["verdict"],
        design_recommendation=design["recommendation"],
        blocking_rule_ids=tuple(report["blocking_rule_ids"]),
        design_blocking_rule_ids=tuple(design["blocking_rule_ids"]),
        findings=(
            *(_finding("design", found) for found in design["findings"]),
            *(_finding("results", found) for found in report["findings"]),
        ),
        summary_lines=tuple(report["summary_lines"]),
        population=_population(report),
        effect=_effect(report["effect"], registers_covariate=spec_view.has_covariate),
        statistics=_statistics(referee_spec, context, report["population"]["assigned"]),
    )


def _spec_view(spec: ExperimentSpec) -> SpecView:
    return SpecView(
        id=spec.id,
        sha256=spec.sha256(),
        direction=spec.hypothesis.direction,
        alpha=spec.design.alpha,
        sided=spec.design.sided,
        planned_duration_days=spec.design.planned_duration_days,
        min_duration_days=spec.design.min_duration_days,
        arms=tuple(
            ArmView(name=arm.name, allocation=arm.allocation, is_control=arm.is_control)
            for arm in spec.arms
        ),
        primary_metric=spec.primary_metric.name,
        randomization_unit=spec.population.randomization_unit,
        has_covariate=spec.design.pre_period_covariate is not None,
        stopping_rule=spec.procedure.stopping_rule,
    )


def _finding(review: Review, found: Mapping[str, Any]) -> FindingView:
    return FindingView(
        review=review,
        rule_id=found["rule_id"],
        severity=found["severity"],
        title=found["title"],
        why_it_matters=found["why_it_matters"],
        remediation=found["remediation"],
        evidence=found["evidence"],
    )


def _population(report: Mapping[str, Any]) -> PopulationView:
    population, as_of = report["population"], report["as_of"]
    return PopulationView(
        assigned=population["assigned"],
        analysed=population["analysed"],
        observed_days=population["observed_days"],
        planned_duration_days=population["planned_duration_days"],
        as_of_time=as_of["time"],
        as_of_planned_end=as_of["planned_end"],
        as_of_interim=as_of["interim"],
        ignored_before_start=len(population["ignored_before_start"]),
    )


_ROW_NUMBERS = (
    "mean_treatment",
    "mean_control",
    "difference",
    "ci_low",
    "ci_high",
    "relative_difference",
    "p_value",
    "adjusted_p_value",
)
_ADJUSTED_NUMBERS = _ROW_NUMBERS[2:]


def _effect_row(row: Mapping[str, Any]) -> EffectRow:
    """A row with an `error` has only its arm and counts, so every number is read with get."""
    adjusted = row.get("adjusted")
    return EffectRow(
        arm=row["arm"],
        error=row.get("error"),
        adjusted=None
        if adjusted is None
        else AdjustedView(
            error=adjusted.get("error"),
            balance_flagged=None if "error" in adjusted else adjusted["balance_flagged"],
            **{key: adjusted.get(key) for key in _ADJUSTED_NUMBERS},
        ),
        **{key: row.get(key) for key in _ROW_NUMBERS},
    )


def _effect(effect: Mapping[str, Any], *, registers_covariate: bool) -> EffectView:
    """Referee's effect table. Its `covariate` block is there exactly when the spec registers a
    covariate, so a block or a key that Referee moves raises here and is never read as a default."""
    covariate = effect["covariate"] if registers_covariate else None
    return EffectView(
        metric=effect["metric"],
        kind=effect["kind"],
        population=effect["population"],
        adjustment=effect["adjustment"],
        comparisons=effect["comparisons"],
        rows=tuple(_effect_row(row) for row in effect["arms"]),
        readable=effect["readable"],
        covariate_applied=covariate["applied"] if covariate is not None else False,
        covariate_balance_flagged_arms=(
            tuple(covariate["balance_flagged_arms"]) if covariate is not None else ()
        ),
        left_out=effect["left_out"],
    )


def _srm_view(names: tuple[str, ...], result: Any) -> SrmView:
    """The result of srm_test, its counts and expected counts keyed by arm name."""
    return SrmView(
        observed=dict(zip(names, result.observed, strict=True)),
        expected=dict(zip(names, result.expected, strict=True)),
        chi_square=result.chi_square,
        degrees_of_freedom=result.degrees_of_freedom,
        p_value=result.p_value,
        method=result.method,
        flagged=result.flagged,
    )


def _statistics(
    spec: ExperimentSpec, context: ResultsContext, assigned: Mapping[str, int]
) -> StatisticsView:
    """What a clean run's JSON leaves out: the sample ratio test of RES-001 on every assigned
    player (the call it makes), the power plan Referee built for the context (RES-002 reads it)
    and the summary of the guardrail report (RES-004 prints only its line when it is quiet)."""
    names = tuple(arm.name for arm in spec.arms)
    srm = srm_test(
        [assigned[name] for name in names],
        [arm.allocation for arm in spec.arms],
        alpha=SRM_ALPHA,
        exact_below=SMALL_EXPECTED_COUNT,
    )
    plan = context.plan
    summary = guardrail_report(context)["summary"] if spec.guardrails else None
    return StatisticsView(
        srm=_srm_view(names, srm),
        power=None
        if plan is None
        else PowerView(
            required_per_arm=dict(plan.required_per_arm),
            required_total=plan.required_total,
            required_days=plan.required_days,
            achievable_total=plan.achievable_total,
            achievable_mde_relative=plan.achievable_mde_relative,
            is_powered=plan.is_powered,
        ),
        guardrails=None
        if summary is None
        else GuardrailView(
            tests=summary["tests"],
            breach_shown=summary["breach_shown"],
            breach_possible=summary["breach_possible"],
            within_tolerance=summary["within_tolerance"],
            not_evaluated=summary["not_evaluated"],
            not_verified=summary["not_verified"],
            line=summary["line"],
        ),
    )


def run_counts(
    control: CountsArm, treatment: CountsArm, *, allocation: tuple[float, float] | None
) -> CountsRun:
    """Call two_proportion_difference (treatment first), srm_test (exact_below=100, only with an
    allocation) and proportion_interval for each arm; raises RefereeRefusal(stage="counts") with
    Referee's own words when a count cannot be tested.

    The difference goes first because it checks every count and names the arm in its message
    ("treatment: 120 successes out of 100 is not possible"); the interval's message names none.
    """
    try:
        difference = two_proportion_difference(
            treatment.successes, treatment.units, control.successes, control.units
        )
        srm = None
        if allocation is not None:
            result = srm_test(
                (control.units, treatment.units),
                allocation,
                alpha=SRM_ALPHA,
                exact_below=SMALL_EXPECTED_COUNT,
            )
            srm = _srm_view((control.name, treatment.name), result)
        rates = [proportion_interval(arm.successes, arm.units) for arm in (control, treatment)]
    except StatsError as error:
        raise RefereeRefusal("counts", "the counts cannot be tested", (str(error),)) from error
    control_rate, treatment_rate = (
        RateView(
            successes=rate.successes,
            n=rate.n,
            rate=rate.rate,
            ci_low=rate.ci_low,
            ci_high=rate.ci_high,
            confidence=rate.confidence,
        )
        for rate in rates
    )
    return CountsRun(
        referee_version=__version__,
        control=control,
        treatment=treatment,
        allocation=allocation,
        srm=srm,
        control_rate=control_rate,
        treatment_rate=treatment_rate,
        difference=DifferenceView(
            difference=difference.difference,
            ci_low=difference.ci_low,
            ci_high=difference.ci_high,
            z_statistic=difference.z_statistic,
            p_value=difference.p_value,
            confidence=difference.confidence,
        ),
        small_count_threshold=SMALL_COUNT,
    )
