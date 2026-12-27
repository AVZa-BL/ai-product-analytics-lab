"""Which numbers of Referee's output may be cited, and which never reach the ledger.

The runs are real: the committed export under Referee's example spec (verdict invalid), the
generated clean export with its guardrail variants (tests/referee_runs.py) and Referee's own
counts-level functions. The numbers in the tables are literals that Referee printed; a finding's
title is read from the run (`@RES-001` below), because the titles are Referee's words and not what
is guarded here. A case that no export gives (a CUPED block, a row with an error, a revenue metric
whose verdict is not invalid) is a real run with one view edited by hand, and the test says so.
"""

from __future__ import annotations

import dataclasses
import itertools
import math
import re
from collections.abc import Mapping

import pytest

from analyst_iv import figures
from analyst_iv.computed import COMPUTED_SOURCES, computed_counts_facts, computed_facts
from analyst_iv.ledger import Fact
from analyst_iv.referee_bridge import AdjustedView, CountsArm, CountsRun, RefereeRun, run_counts
from tests.referee_runs import clean_run, clean_spec, committed_run, offer_spec

Row = tuple[str, str, str | None, str]  # label, text, unit, location

# The keys under which Referee puts an estimate of the effect or of a harm, in an effect row and in
# the evidence of a finding. Everything below one of them counts, so `within_week` and `harm` stand
# for the lists and mappings they hold.
EFFECT_KEYS = frozenset(
    "difference ci_low ci_high relative_difference mean_treatment mean_control mean_arm mean means"
    " estimate effect_seen within_week without_late_exposed harm measured".split()
)
NUMBER = re.compile(r"-?\d+(?:\.\d+)?(?:e[-+]?\d+)?", re.IGNORECASE)
UNDERFLOW = ", underflowed (the true value is below about 1e-300)"


def table(text: str) -> list[Row]:
    """Rows written as `label | text | unit | location`; the unit `-` is no unit."""
    cells = [[cell.strip() for cell in line.split(" | ")] for line in text.strip().splitlines()]
    return [(label, text, None if unit == "-" else unit, at) for label, text, unit, at in cells]


def rows_of(facts: tuple[Fact, ...]) -> list[Row]:
    return [(f.label, f.text, f.unit, f.location) for f in facts]


def floats_below(node: object, effect_like: bool = False) -> set[float]:
    """Every float of a report that sits under an effect-like key (or is given as one)."""
    if isinstance(node, Mapping):
        found: set[float] = set()
        for key, item in node.items():
            found |= floats_below(item, effect_like or key in EFFECT_KEYS)
        return found
    if isinstance(node, list):
        return set().union(*(floats_below(item, effect_like) for item in node))
    return {node} if effect_like and isinstance(node, float) else set()


def effect_like_floats(run: RefereeRun) -> set[float]:
    """The unredacted run's effect numbers: its effect rows and the evidence of every finding.

    A whole number (an adjusted p of 1.0) is left out: a scan would take every count for it.
    """
    rows = [dataclasses.asdict(row) for row in run.effect.rows]
    found = floats_below(rows, True) | floats_below([f.evidence for f in run.findings])
    return {number for number in found if number != int(number)}


def counts_floats(run: CountsRun) -> set[float]:
    """The unredacted counts run's rates, interval ends, difference, z and p."""
    parts = (run.control_rate, run.treatment_rate, run.difference)
    found = {v for part in parts for v in dataclasses.astuple(part) if isinstance(v, float)}
    return {number for number in found if number != int(number)}


def leaked(facts: tuple[Fact, ...], numbers: set[float]) -> list[tuple[str, float]]:
    """The (label, number) of every entry whose value or text holds one of the numbers."""
    found = []
    for fact in facts:
        written = [float(token) for token in NUMBER.findall(fact.text)]
        written += [] if fact.value is None else [fact.value]
        found += [
            (fact.label, number)
            for number in written
            if any(math.isclose(number, other, rel_tol=1e-5) for other in numbers)
        ]
    return found


def observed_shares_spec() -> dict:
    """The committed spec with its allocation set to the observed shares: only RES-002 blocks."""
    spec = offer_spec()
    for arm, share in zip(spec["arms"], (0.353045, 0.370397, 0.276558), strict=True):
        arm["allocation"] = share
    return spec


def breach_run() -> RefereeRun:
    """The clean export with a guardrail on purchases that the data breach (a RES-004 blocker)."""
    return clean_run(clean_spec(guardrail_tolerance=0.3))


@pytest.mark.parametrize(
    ("make_run", "readable"),
    [
        pytest.param(committed_run, False, id="committed-spec"),
        pytest.param(  # Referee reads the effect here, although RES-002 makes the verdict invalid
            lambda: committed_run(observed_shares_spec()), True, id="observed-shares"
        ),
        pytest.param(breach_run, True, id="guardrail-breach"),
    ],
)
def test_no_effect_like_number_of_an_invalid_run_reaches_the_ledger(make_run, readable) -> None:
    run = make_run()
    assert (run.verdict, run.effect.readable) == ("invalid", readable)
    numbers = effect_like_floats(run)
    assert len(numbers) > 15  # a scan against an empty set passes whatever the code does
    facts = computed_facts(run)

    assert leaked(facts, numbers) == []
    assert not [fact for fact in facts if fact.location.startswith("effect")]
    assert "sample ratio check: p value" in {fact.label for fact in facts}  # the sample stays


def with_row(run: RefereeRun, **changes) -> RefereeRun:
    """A real run whose first effect row is edited by hand."""
    row = dataclasses.replace(run.effect.rows[0], **changes)
    effect = dataclasses.replace(run.effect, rows=(row, *run.effect.rows[1:]))
    return dataclasses.replace(run, effect=effect)


def revenue_run(metric: str = "revenue_usd_7d") -> RefereeRun:
    """The committed export's revenue effect (two arms), its verdict set to clear by hand."""
    run = dataclasses.replace(committed_run(), verdict="clear")
    return dataclasses.replace(run, effect=dataclasses.replace(run.effect, metric=metric))


def reversed_arms(run: RefereeRun) -> RefereeRun:
    """The same run with the registered arms in the other order (a hand-made view)."""
    return dataclasses.replace(run, spec=dataclasses.replace(run.spec, arms=run.spec.arms[::-1]))


NO_NUMBERS = dict.fromkeys(
    "mean_treatment mean_control difference ci_low ci_high relative_difference p_value"
    " adjusted_p_value adjusted".split()
)
NO_ESTIMATE = "every unit has the same outcome, so nothing can be tested"
NO_CUPED_ESTIMATE = "the covariate does not vary, so nothing can be adjusted for"
# The numbers of the clean export with a pre-period covariate (those of test_referee_bridge.py).
CUPED = AdjustedView(
    difference=0.119969,
    ci_low=0.048464,
    ci_high=0.191475,
    relative_difference=0.610753,
    p_value=0.001044889789882409,
    adjusted_p_value=0.001044889789882409,
    error=None,
    balance_flagged=False,
)
CUPED_ERROR = AdjustedView(
    difference=None,
    ci_low=None,
    ci_high=None,
    relative_difference=None,
    p_value=None,
    adjusted_p_value=None,
    error=NO_CUPED_ESTIMATE,
    balance_flagged=None,
)
NAME = "variant_b vs control, purchased_7d"
CLEAN_EFFECT = table(f"""
{NAME}: rate, variant_b | 0.322500 | fraction | effect.arms[0].mean_treatment
{NAME}: rate, control | 0.212500 | fraction | effect.arms[0].mean_control
{NAME}: difference, unadjusted, treatment minus control | 0.110000 | pp | effect.arms[0].difference
{NAME}: difference, unadjusted, 95% interval: low | 0.049128 | pp | effect.arms[0].ci_low
{NAME}: difference, unadjusted, 95% interval: high | 0.170872 | pp | effect.arms[0].ci_high
{NAME}: relative difference, unadjusted, as a fraction of the control rate | 0.517647 | fraction \
| effect.arms[0].relative_difference
{NAME}: p value, unadjusted, two-sided | 0.000440872 | - | effect.arms[0].p_value
{NAME}: p value, unadjusted, two-sided, corrected for 1 comparison (bonferroni) | 0.000440872 \
| - | effect.arms[0].adjusted_p_value
""")
CUPED_EFFECT = table(f"""
{NAME}: difference, CUPED-adjusted, treatment minus control | 0.119969 | pp \
| effect.arms[0].adjusted.difference
{NAME}: difference, CUPED-adjusted, 95% interval: low | 0.048464 | pp \
| effect.arms[0].adjusted.ci_low
{NAME}: difference, CUPED-adjusted, 95% interval: high | 0.191475 | pp \
| effect.arms[0].adjusted.ci_high
{NAME}: relative difference, CUPED-adjusted, as a fraction of the control rate | 0.610753 \
| fraction | effect.arms[0].adjusted.relative_difference
{NAME}: p value, CUPED-adjusted, two-sided | 0.00104489 | - | effect.arms[0].adjusted.p_value
{NAME}: p value, CUPED-adjusted, two-sided, corrected for 1 comparison (bonferroni) | 0.00104489 \
| - | effect.arms[0].adjusted.adjusted_p_value
""")
# A continuous metric: its amounts are money when the metric's name says which currency.
REVENUE = "variant_b vs control, revenue_usd_7d"
REVENUE_C = "variant_c vs control, revenue_usd_7d"
REVENUE_EFFECT = table(f"""
{REVENUE}: mean, variant_b | 1.861703 | money | effect.arms[0].mean_treatment
{REVENUE}: mean, control | 1.148575 | money | effect.arms[0].mean_control
{REVENUE}: difference, unadjusted, treatment minus control | 0.713128 | money \
| effect.arms[0].difference
{REVENUE}: difference, unadjusted, 95% interval: low | -0.246964 | money | effect.arms[0].ci_low
{REVENUE}: difference, unadjusted, 95% interval: high | 1.673221 | money | effect.arms[0].ci_high
{REVENUE}: relative difference, unadjusted, as a fraction of the control mean | 0.620881 \
| fraction | effect.arms[0].relative_difference
{REVENUE}: p value, unadjusted, two-sided | 0.145332 | - | effect.arms[0].p_value
{REVENUE}: p value, unadjusted, two-sided, corrected for 2 comparisons (bonferroni) | 0.290664 \
| - | effect.arms[0].adjusted_p_value
{REVENUE_C}: mean, variant_c | 1.407004 | money | effect.arms[1].mean_treatment
{REVENUE_C}: mean, control | 1.148575 | money | effect.arms[1].mean_control
{REVENUE_C}: difference, unadjusted, treatment minus control | 0.258430 | money \
| effect.arms[1].difference
{REVENUE_C}: difference, unadjusted, 95% interval: low | -0.743926 | money | effect.arms[1].ci_low
{REVENUE_C}: difference, unadjusted, 95% interval: high | 1.260785 | money | effect.arms[1].ci_high
{REVENUE_C}: relative difference, unadjusted, as a fraction of the control mean | 0.225000 \
| fraction | effect.arms[1].relative_difference
{REVENUE_C}: p value, unadjusted, two-sided | 0.613049 | - | effect.arms[1].p_value
{REVENUE_C}: p value, unadjusted, two-sided, corrected for 2 comparisons (bonferroni) | 1 | - \
| effect.arms[1].adjusted_p_value
""")
# A continuous metric that names no currency has plain numbers; "neurons" holds "eur" and is no one
SESSIONS_EFFECT = [
    (label.replace("revenue_usd_7d", "neurons_7d"), text, None if unit == "money" else unit, at)
    for label, text, unit, at in REVENUE_EFFECT
]
NO_RELATIVE_DIFFERENCE = [row for row in CLEAN_EFFECT if "relative difference" not in row[0]]


# An invalid verdict is the first test's. `caution` and the rows that edit the clean run by hand
# carry the eight entries of its effect row (CLEAN_EFFECT); the rows with a currency in the name or
# none are the committed export's revenue metric, its verdict set to clear by hand.
@pytest.mark.parametrize(
    ("make_run", "verdict", "expected"),
    [
        pytest.param(  # a word that is not one of Referee's verdicts is as closed as invalid
            lambda: dataclasses.replace(clean_run(), verdict="valid"),
            "valid",
            [],
            id="unknown-verdict",
        ),
        pytest.param(  # the 14-day plan: Referee's cohort check cannot run, the effect is the same
            lambda: clean_run(clean_spec(14)), "caution", CLEAN_EFFECT, id="caution"
        ),
        pytest.param(
            lambda: with_row(clean_run(), adjusted=CUPED),
            "clear",
            [*CLEAN_EFFECT, *CUPED_EFFECT],
            id="cuped-block",
        ),
        pytest.param(
            lambda: with_row(clean_run(), adjusted=CUPED_ERROR),
            "clear",
            [
                *CLEAN_EFFECT,
                (
                    f"{NAME}: no estimate, CUPED-adjusted",
                    NO_CUPED_ESTIMATE,
                    None,
                    "effect.arms[0].adjusted.error",
                ),
            ],
            id="cuped-block-with-an-error",
        ),
        pytest.param(
            lambda: with_row(clean_run(), error=NO_ESTIMATE, **NO_NUMBERS),
            "clear",
            [(f"{NAME}: no estimate", NO_ESTIMATE, None, "effect.arms[0].error")],
            id="row-with-an-error",
        ),
        pytest.param(  # the control's mean is not above 0: nothing to divide by
            lambda: with_row(clean_run(), relative_difference=None),
            "clear",
            NO_RELATIVE_DIFFERENCE,
            id="no-relative-difference",
        ),
        pytest.param(  # a capital letter does not hide the currency (the usual name: quotable)
            lambda: revenue_run("Revenue_USD"),
            "clear",
            [(a.replace("revenue_usd_7d", "Revenue_USD"), *b) for a, *b in REVENUE_EFFECT],
            id="amounts-in-a-currency",
        ),
        pytest.param(
            lambda: revenue_run("neurons_7d"), "clear", SESSIONS_EFFECT, id="plain-numbers"
        ),
        pytest.param(  # the control is the arm that is flagged as one, not the first arm
            lambda: reversed_arms(clean_run()), "clear", CLEAN_EFFECT, id="control-not-first"
        ),
    ],
)
def test_effect_entries_name_their_row(make_run, verdict, expected) -> None:
    run = make_run()
    assert run.verdict == verdict
    facts = computed_facts(run)
    assert rows_of(tuple(f for f in facts if f.location.startswith("effect"))) == expected


UNVERIFIED = "guardrail comparisons within the tolerance, interval reaches beyond it (not verified)"
COMMITTED_SAMPLE = table(f"""
players assigned, control | 997 | - | population.assigned.control
players assigned, variant_b | 1046 | - | population.assigned.variant_b
players assigned, variant_c | 781 | - | population.assigned.variant_c
players analysed, control | 926 | - | population.analysed.control
players analysed, variant_b | 969 | - | population.analysed.variant_b
players analysed, variant_c | 731 | - | population.analysed.variant_c
sample ratio check: expected players, control | 941.33 | - | statistics.srm.expected.control
sample ratio check: expected players, variant_b | 941.33 | - | statistics.srm.expected.variant_b
sample ratio check: expected players, variant_c | 941.33 | - | statistics.srm.expected.variant_c
sample ratio check: chi-square | 42.2387 | - | statistics.srm.chi_square
sample ratio check: degrees of freedom | 2 | - | statistics.srm.degrees_of_freedom
sample ratio check: p value | 6.72961e-10 | - | statistics.srm.p_value
players required by the registered design, control | 2107 | - \
| statistics.power.required_per_arm.control
players required by the registered design, variant_b | 2107 | - \
| statistics.power.required_per_arm.variant_b
players required by the registered design, variant_c | 2107 | - \
| statistics.power.required_per_arm.variant_c
players required by the registered design, in all | 6321 | - | statistics.power.required_total
players achievable in the planned duration, in all | 2835 | - | statistics.power.achievable_total
guardrail comparisons | 2 | - | statistics.guardrails.tests
guardrail comparisons with a breach shown | 0 | - | statistics.guardrails.breach_shown
guardrail comparisons with a breach possible | 0 | - | statistics.guardrails.breach_possible
guardrail comparisons within the tolerance | 2 | - | statistics.guardrails.within_tolerance
guardrail comparisons not evaluated | 0 | - | statistics.guardrails.not_evaluated
{UNVERIFIED} | 0 | - | statistics.guardrails.not_verified
""")
# The order of the table: each group with the source it names, in the order the groups come.
GROUPS = [
    ("Referee results review", "population"),
    ("Referee statistics (recomputed)", "statistics.srm"),
    ("Referee statistics (recomputed)", "statistics.power"),
    ("Referee statistics (recomputed)", "statistics.guardrails"),
    ("Referee results review", "summary_lines"),
    ("Referee design review", "findings"),
    ("Referee results review", "findings"),
    ("Referee results review", "effect"),
]


def group_of(fact: Fact) -> tuple[str, str]:
    path = fact.location.split("[")[0].split(".")
    return fact.file, ".".join(path[: 2 if path[0] == "statistics" else 1])


def test_statistics_and_counts_become_entries() -> None:
    run = committed_run()
    facts = computed_facts(run)
    assert len({f.label for f in facts}) == len(facts)  # other tests look an entry up by its label
    sample = [f for f in facts if f.location.split(".")[0] in ("population", "statistics")]
    assert rows_of(tuple(sample)) == COMMITTED_SAMPLE

    # Referee's own line for RES-004, RES-007 and RES-008, kept whether the rule fired or not
    lines = [f for f in facts if f.location.startswith("summary_lines")]
    assert [line.split(":")[0] for line in run.summary_lines] == ["RES-004", "RES-007", "RES-008"]
    assert rows_of(tuple(lines)) == [
        (f"{line.split(':')[0]} summary line", line, None, f"summary_lines[{n}]")
        for n, line in enumerate(run.summary_lines)
    ]

    # a guardrail within its tolerance whose interval cannot rule a breach out is counted
    facts = computed_facts(clean_run(clean_spec(guardrail_tolerance=0.9)))
    assert {fact.label: fact.text for fact in facts}[UNVERIFIED] == "1"
    assert [key for key, _ in itertools.groupby(group_of(f) for f in facts)] == GROUPS
    assert {fact.trust for fact in facts} == {"computed"}
    assert {fact.file for fact in facts} <= set(COMPUTED_SOURCES)
    assert not [f for f in computed_facts(clean_run()) if "guardrail" in f.label]  # none declared

    # a design that cannot be sized has no power plan (a hand-made view: test_referee_bridge.py
    # shows how it arises)
    run = clean_run()
    unsized = dataclasses.replace(run, statistics=dataclasses.replace(run.statistics, power=None))
    assert not [f for f in computed_facts(unsized) if f.location.startswith("statistics.power")]
    assert len(computed_facts(unsized)) == len(computed_facts(run)) - 4


LATE = "first exposed after their first purchase"
COMMITTED_FINDINGS = table(f"""
DES-001 finding, blocker | @DES-001 | - | findings[0]
DES-005 finding, warning | @DES-005 | - | findings[1]
DES-008 finding, warning | @DES-008 | - | findings[2]
HYP-002 finding, warning | @HYP-002 | - | findings[3]
RES-001 finding, blocker | @RES-001 | - | findings[0]
RES-002 finding, blocker | @RES-002 | - | findings[1]
players missing against the registered size, control | 1181 | - \
| findings[1].evidence.missing.control
players missing against the registered size, variant_b | 1138 | - \
| findings[1].evidence.missing.variant_b
players missing against the registered size, variant_c | 1376 | - \
| findings[1].evidence.missing.variant_c
RES-007 finding, warning | @RES-007 | - | findings[2]
RES-008 finding, warning | @RES-008 | - | findings[3]
RES-012 finding, warning | @RES-012 | - | findings[4]
players {LATE}, control | 71 | - | findings[4].evidence.late.control
players {LATE}, variant_b | 77 | - | findings[4].evidence.late.variant_b
players {LATE}, variant_c | 50 | - | findings[4].evidence.late.variant_c
players {LATE}, in all | 198 | - | findings[4].evidence.late_total
share of exposed players {LATE}, control | 0.0712 | fraction \
| findings[4].evidence.late_share_of_exposed.control
share of exposed players {LATE}, variant_b | 0.0736 | fraction \
| findings[4].evidence.late_share_of_exposed.variant_b
share of exposed players {LATE}, variant_c | 0.0640 | fraction \
| findings[4].evidence.late_share_of_exposed.variant_c
share of assigned players {LATE} | 0.0701 | fraction | findings[4].evidence.share_of_assigned
share of purchasers {LATE} | 0.3542 | fraction | findings[4].evidence.share_of_purchasers
RES-013 finding, warning | @RES-013 | - | findings[5]
players on configuration version 1, variant_b | 540 | - \
| findings[5].evidence.arms.variant_b.versions[0].players
players on configuration version 2, variant_b | 429 | - \
| findings[5].evidence.arms.variant_b.versions[1].players
""")
# RES-004 is a warning that Referee escalates to a blocker when the data show a breach; its
# evidence holds the arms' means and the harm estimates, and none of it is cited.
BREACH_FINDINGS = table("""
DES-008 finding, warning | @DES-008 | - | findings[0]
HYP-002 finding, warning | @HYP-002 | - | findings[1]
RES-004 finding, blocker | @RES-004 | - | findings[0]
RES-008 finding, info | @RES-008 | - | findings[1]
""")


def other_shapes_run() -> RefereeRun:
    """The committed run with the evidence of two findings in shapes Referee also writes: RES-002
    of a design that cannot be sized has no `missing`, and RES-012 has no share for an arm that
    nobody was exposed in."""
    run = committed_run()
    changed = {
        "RES-002": lambda e: {k: v for k, v in e.items() if k != "missing"},
        "RES-012": lambda e: {
            **e,
            "late_share_of_exposed": {**e["late_share_of_exposed"], "variant_c": None},
        },
    }
    findings = tuple(
        dataclasses.replace(f, evidence=changed[f.rule_id](dict(f.evidence)))
        if f.rule_id in changed
        else f
        for f in run.findings
    )
    return dataclasses.replace(run, findings=findings)


OTHER_SHAPES = [
    row
    for row in COMMITTED_FINDINGS
    if not row[0].startswith("players missing")
    and row[0] != f"share of exposed players {LATE}, variant_c"
]


@pytest.mark.parametrize(
    ("make_run", "expected"),
    [
        pytest.param(committed_run, COMMITTED_FINDINGS, id="committed-export"),
        pytest.param(breach_run, BREACH_FINDINGS, id="guardrail-breach"),
        pytest.param(other_shapes_run, OTHER_SHAPES, id="evidence-of-other-shapes"),
    ],
)
def test_findings_become_entries(make_run, expected) -> None:
    run = make_run()
    title = {f.rule_id: f.title for f in run.findings}
    facts = [f for f in computed_facts(run) if f.location.startswith("findings[")]
    assert rows_of(tuple(facts)) == [
        (label, title[text[1:]] if text.startswith("@") else text, unit, at)
        for label, text, unit, at in expected
    ]


def counts_run(control: tuple[int, int], treatment: tuple[int, int], allocation=(0.5, 0.5)):
    """Referee's counts-level functions on (units, successes) of two arms of one table."""
    return run_counts(
        CountsArm(name="Original", units=control[0], successes=control[1]),
        CountsArm(name="Offer page", units=treatment[0], successes=treatment[1]),
        allocation=allocation,
    )


WORKED = counts_run((24310, 1021), (24150, 1111))
COUNTS_TABLE = table("""
sample ratio check: expected units, Original | 24230.00 | - | srm.expected.control
sample ratio check: expected units, Offer page | 24230.00 | - | srm.expected.treatment
sample ratio check: chi-square | 0.5283 | - | srm.chi_square
sample ratio check: degrees of freedom | 1 | - | srm.degrees_of_freedom
sample ratio check: p value | 0.467335 | - | srm.p_value
Original: rate | 0.041999 | fraction | control_rate.rate
Original: rate, 95% Wilson interval, low | 0.039549 | fraction | control_rate.ci_low
Original: rate, 95% Wilson interval, high | 0.044594 | fraction | control_rate.ci_high
Offer page: rate | 0.046004 | fraction | treatment_rate.rate
Offer page: rate, 95% Wilson interval, low | 0.043433 | fraction | treatment_rate.ci_low
Offer page: rate, 95% Wilson interval, high | 0.048719 | fraction | treatment_rate.ci_high
difference, treatment minus control | 0.004005 | pp | difference.difference
difference, 95% interval (Wald): low | 0.000353 | pp | difference.ci_low
difference, 95% interval (Wald): high | 0.007657 | pp | difference.ci_high
difference: two-sided p value (pooled z test) | 0.0315993 | - | difference.p_value
""")
# 997 against 781 at 50/50: the sample ratio check flags, so nothing of the comparison is cited
FLAGGED = counts_run((997, 100), (781, 90))
FLAGGED_TABLE = table("""
sample ratio check: expected units, Original | 889.00 | - | srm.expected.control
sample ratio check: expected units, Offer page | 889.00 | - | srm.expected.treatment
sample ratio check: chi-square | 26.2407 | - | srm.chi_square
sample ratio check: degrees of freedom | 1 | - | srm.degrees_of_freedom
sample ratio check: p value | 3.014e-07 | - | srm.p_value
""")
UNEQUAL_TABLE = table("""
sample ratio check: expected units, Original | 900.00 | - | srm.expected.control
sample ratio check: expected units, Offer page | 100.00 | - | srm.expected.treatment
""")
# Counts so large that a p value is exactly 0.0 (an underflow, not an impossible p value)
SRM_UNDERFLOW_ROW = table(f"sample ratio check: p value{UNDERFLOW} | 0 | - | srm.p_value")[0]
DIFFERENCE_UNDERFLOW_ROW = table(
    f"difference: two-sided p value (pooled z test){UNDERFLOW} | 0 | - | difference.p_value"
)[0]


@pytest.mark.parametrize(
    ("run", "count", "expected"),
    [
        pytest.param(WORKED, 15, dict(enumerate(COUNTS_TABLE)), id="worked-example"),
        pytest.param(  # no document states the allocation: no sample ratio check
            counts_run((24310, 1021), (24150, 1111), allocation=None),
            10,
            dict(enumerate(COUNTS_TABLE[5:])),
            id="no-allocation",
        ),
        pytest.param(FLAGGED, 5, dict(enumerate(FLAGGED_TABLE)), id="flagged"),
        pytest.param(  # the control's share is the control's expected count
            counts_run((900, 90), (100, 10), allocation=(0.9, 0.1)),
            15,
            dict(enumerate(UNEQUAL_TABLE)),
            id="unequal-allocation",
        ),
        pytest.param(
            counts_run((10_000_000, 1_000_000), (1_000_000, 200_000)),
            5,
            {4: SRM_UNDERFLOW_ROW},
            id="sample-ratio-p-underflows",
        ),
        pytest.param(
            counts_run((10_000_000, 1_000_000), (10_000_000, 2_000_000), allocation=None),
            10,
            {9: DIFFERENCE_UNDERFLOW_ROW},
            id="difference-p-underflows",
        ),
    ],
)
def test_counts_entries(run, count, expected) -> None:
    facts = computed_counts_facts(run)
    rows = rows_of(facts)
    assert len(rows) == count
    assert {index: rows[index] for index in expected} == expected
    assert {f.file for f in facts} == {"Referee statistics (counts)"}
    if run is FLAGGED:
        assert len(counts_floats(run)) > 5  # the scan has something to look for
        assert leaked(facts, counts_floats(run)) == []


SOURCES = {
    "clean": lambda: computed_facts(clean_run()),
    "committed": lambda: computed_facts(committed_run()),
    "revenue": lambda: computed_facts(revenue_run()),
    "counts": lambda: computed_counts_facts(WORKED),
}
# where | the entry's label | forms of its number a sentence may write | forms it may not write
QUOTABLE = f"""
clean | {NAME}: difference, unadjusted, treatment minus control \
| 11 pp; 11.0 percentage points; 0.11 | 11%; 0.11 pp; 11.1 pp
clean | {NAME}: rate, variant_b | 32.25%; 32.3 percent; 0.3225 | 32.25 pp; 32.2%
clean | {NAME}: p value, unadjusted, two-sided | 0.00044; 0.000440872 | 0.044%; 0.0005
committed | sample ratio check: p value | 6.73e-10; 6.72961e-10 | 6.8e-10; 6.73e-9
committed | players assigned, variant_b | 1046; 1,046 | 1,047; 1046%
committed | share of exposed players {LATE}, variant_b | 7.36%; 7.4% | 7.36 pp; 7.37%
revenue | {REVENUE}: difference, unadjusted, treatment minus control \
| $0.71; 0.71 USD; 0.71 | 71%; $0.72
counts | Offer page: rate | 4.6%; 4.60%; 0.046 | 4.6 pp; 4.7%
counts | difference, treatment minus control | 0.4 pp; 0.4005 pp | 0.4%; 0.5 pp
"""


def agrees(form: str, source: figures.Figure) -> bool:
    (sentence,) = figures.scan(form)
    return figures.agrees(sentence, source)


def test_numbers_are_quotable() -> None:
    for make_facts in SOURCES.values():  # a number is the one its text writes, whatever its unit
        for fact in make_facts():
            assert fact.value is None or fact.value == float(fact.text)

    wrong = []
    for line in QUOTABLE.strip().splitlines():
        where, label, accepted, refused = line.split(" | ")
        (fact,) = [f for f in SOURCES[where]() if f.label == label]
        (source,) = figures.entry_figures(fact.text, fact.value, fact.unit)
        wrong += [(label, f, "refused") for f in accepted.split("; ") if not agrees(f, source)]
        wrong += [(label, f, "accepted") for f in refused.split("; ") if agrees(f, source)]
    assert wrong == []
