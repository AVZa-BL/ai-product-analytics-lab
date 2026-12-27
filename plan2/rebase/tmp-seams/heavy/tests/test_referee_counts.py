"""Does run_counts call Referee's counts-level functions the way Referee's own effect row does?

The reference values are literals. Referee 0.1.0 printed them and a second script of plain
formulas (the `math` module only: a Wilson interval, a pooled z test, an exact chi-square tail for
one degree of freedom) agrees with them to about 1e-15. Floats compare at 1e-9 relative.
"""

from __future__ import annotations

import csv
from collections import Counter
from operator import attrgetter
from pathlib import Path

import pytest
from referee.guardrails import SMALL_COUNT

from analyst_iv.referee_bridge import CountsArm, RefereeRefusal, run_counts
from tests.clean_export import write_export
from tests.referee_runs import clean_run

WORKED_EXAMPLE = {
    "control_rate.successes": 1021,
    "control_rate.n": 24310,
    "control_rate.rate": 0.04199917729329494,
    "control_rate.ci_low": 0.03954920019099886,
    "control_rate.ci_high": 0.044593877828393844,
    "control_rate.confidence": 0.95,
    "treatment_rate.successes": 1111,
    "treatment_rate.n": 24150,
    "treatment_rate.rate": 0.046004140786749484,
    "treatment_rate.ci_low": 0.04343339565005046,
    "treatment_rate.ci_high": 0.04871929412459587,
    "treatment_rate.confidence": 0.95,
    "difference.difference": 0.004004963493454541,
    "difference.ci_low": 0.00035269858778996105,
    "difference.ci_high": 0.007657228399119122,
    "difference.z_statistic": 2.1494430230669437,
    "difference.p_value": 0.03159929809125807,
    "difference.confidence": 0.95,
    "srm.chi_square": 0.5282707387536112,
    "srm.degrees_of_freedom": 1,
    "srm.p_value": 0.46733478543464146,
    "srm.method": "chi_square",
    "srm.flagged": False,
    "allocation": (0.5, 0.5),
    "small_count_threshold": SMALL_COUNT,
}
# Treatment 0 of 100 against control 10 of 100, and no allocation stated: no sample ratio check.
ZERO_SUCCESS_ARM = {
    "control_rate.ci_low": 0.0552291370606751,
    "control_rate.ci_high": 0.17436566150491345,
    "treatment_rate.rate": 0.0,
    "treatment_rate.ci_low": 0.0,
    "treatment_rate.ci_high": 0.03699349820698568,
    "difference.difference": -0.1,
    "difference.ci_low": -0.15879891953620162,
    "difference.ci_high": -0.04120108046379838,
    "difference.z_statistic": -3.244428422615251,
    "difference.p_value": 0.0011768659106247378,
    "srm": None,
    "allocation": None,
}


def arms(control: tuple[int, int], treatment: tuple[int, int]) -> tuple[CountsArm, CountsArm]:
    """The two arms from (units, successes) pairs."""
    return (
        CountsArm(name="Original", units=control[0], successes=control[1]),
        CountsArm(name="Offer page", units=treatment[0], successes=treatment[1]),
    )


@pytest.mark.parametrize(
    ("control", "treatment", "allocation", "expected"),
    [
        pytest.param((24310, 1021), (24150, 1111), (0.5, 0.5), WORKED_EXAMPLE, id="worked-example"),
        pytest.param((100, 10), (100, 0), None, ZERO_SUCCESS_ARM, id="zero-success-arm"),
    ],
)
def test_the_reference_values_are_what_referees_functions_print(
    control, treatment, allocation, expected
) -> None:
    pair = arms(control, treatment)
    run = run_counts(*pair, allocation=allocation)
    assert {path: attrgetter(path)(run) for path in expected} == pytest.approx(expected, rel=1e-9)
    assert (run.control, run.treatment) == pair


@pytest.mark.parametrize(
    ("units", "allocation", "p_value", "method", "flagged"),
    [
        pytest.param(
            (5164, 4836), (0.5, 0.5), 0.0010380708664139455, "chi_square", False, id="above"
        ),
        pytest.param(
            (5165, 4835), (0.5, 0.5), 0.0009668482847675553, "chi_square", True, id="below"
        ),
        pytest.param((40, 60), (0.5, 0.5), 0.05688793364097851, "exact", False, id="exact"),
        pytest.param((900, 100), (0.9, 0.1), 1.0, "chi_square", False, id="control-share-first"),
    ],
)
def test_the_sample_ratio_check_is_the_one_referee_runs_on_assigned_counts(
    units, allocation, p_value, method, flagged
) -> None:
    run = run_counts(
        *arms((units[0], units[0] // 10), (units[1], units[1] // 10)), allocation=allocation
    )
    total = sum(units)
    expected = {"Original": total * allocation[0], "Offer page": total * allocation[1]}
    assert run.srm.observed == {"Original": units[0], "Offer page": units[1]}
    assert run.srm.expected == pytest.approx(expected)
    assert (run.srm.method, run.srm.flagged) == (method, flagged)
    assert run.srm.p_value == pytest.approx(p_value, rel=1e-9)


def test_the_counts_of_the_clean_export_reproduce_referees_effect_row(tmp_path: Path) -> None:
    write_export(tmp_path)  # the bytes clean_run reads; here they are counted with the csv module
    with (tmp_path / "experiment_assignments.csv").open(encoding="utf-8", newline="") as handle:
        arm_of = {row["player_id"]: row["arm"] for row in csv.DictReader(handle)}
    units, successes = Counter(), Counter()
    with (tmp_path / "experiment_outcomes.csv").open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            units[arm_of[row["player_id"]]] += 1
            successes[arm_of[row["player_id"]]] += int(row["purchases_7d"]) > 0
    run = run_counts(
        CountsArm(name="control", units=units["control"], successes=successes["control"]),
        CountsArm(name="variant_b", units=units["variant_b"], successes=successes["variant_b"]),
        allocation=(0.5, 0.5),
    )

    row = clean_run().effect.rows[0]
    assert run.referee_version == clean_run().referee_version
    assert (units["control"], units["variant_b"]) == (400, 400)
    assert run.difference.p_value == row.p_value  # the same function on the same counts
    assert run.difference.difference == pytest.approx(row.difference, abs=5e-7)
    assert run.difference.ci_low == pytest.approx(row.ci_low, abs=5e-7)
    assert run.difference.ci_high == pytest.approx(row.ci_high, abs=5e-7)
    assert run.control_rate.rate == pytest.approx(row.mean_control, abs=5e-7)
    assert run.treatment_rate.rate == pytest.approx(row.mean_treatment, abs=5e-7)


@pytest.mark.parametrize(
    ("control", "treatment", "allocation", "problem"),
    [
        pytest.param(
            (100, 10),
            (100, 120),
            (0.5, 0.5),
            "treatment: 120 successes out of 100 is not possible",
            id="more-successes-than-units",
        ),
        pytest.param(
            (100, 0),
            (100, 0),
            None,
            "every unit has the same outcome, so nothing can be tested",
            id="nothing-varies",
        ),
        pytest.param(
            (100, 10),
            (100, 20),
            (0.5, 0.6),
            "allocation shares must be positive and sum to 1, got [0.5, 0.6]",
            id="allocation-does-not-sum-to-one",
        ),
    ],
)
def test_counts_that_cannot_be_tested_are_refused_in_referees_words(
    control, treatment, allocation, problem
) -> None:
    with pytest.raises(RefereeRefusal) as refusal:
        run_counts(*arms(control, treatment), allocation=allocation)
    assert refusal.value.stage == "counts"
    assert refusal.value.header == "the counts cannot be tested"
    assert refusal.value.problems == (problem,)
