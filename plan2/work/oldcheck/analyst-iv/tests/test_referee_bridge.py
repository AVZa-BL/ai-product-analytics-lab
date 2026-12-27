"""Does the bridge hand Referee's two reviews to the rest of the project as typed data, unchanged?

Every test runs the real Referee on a real export: the one committed in the sibling project, whose
review is invalid, or one of the clean synthetic exports that tests/clean_export.py writes.
"""

from __future__ import annotations

import csv
import json
import random
import statistics
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

import analyst_iv.referee_bridge as bridge
from analyst_iv.referee_bridge import (
    RefereeRefusal,
    RefereeRun,
    SpecView,
    referee_version,
    run_referee,
    spec_sha256,
    spec_violations,
)
from tests.clean_export import COVARIATE, EXPERIMENT_ID, write_export
from tests.referee_runs import (
    CLEAN_EXPORTED_AT,
    FIXTURE_DIR,
    clean_run,
    clean_spec,
    committed_run,
    offer_spec,
)

GOLDEN = FIXTURE_DIR.parents[1] / "golden" / "offer-page-results.json"
NO_ONE_LEFT_OUT = {"control": 0, "variant_b": 0}
WINDOW_BLOCKS = "window_holds_fewer_than_3_blocks"
Rows = list[list[str]]


def assert_same(actual: Any, expected: Any, where: str = "$") -> None:
    """Equal in layout and in text, floats to nine digits, as Referee's own golden test compares."""
    if isinstance(expected, dict):
        assert isinstance(actual, dict), where
        assert list(actual) == list(expected), where
        for key in expected:
            assert_same(actual[key], expected[key], f"{where}.{key}")
    elif isinstance(expected, list):
        assert isinstance(actual, list), where
        assert len(actual) == len(expected), where
        for i, (a, e) in enumerate(zip(actual, expected, strict=True)):
            assert_same(a, e, f"{where}[{i}]")
    elif isinstance(expected, float):
        assert actual == pytest.approx(expected, rel=1e-9, abs=1e-12), where
    else:
        assert type(actual) is type(expected), where
        assert actual == expected, where


def assert_registered(view: SpecView, spec: dict[str, Any]) -> None:
    """The view holds what the spec dict registered, each value under its own name."""
    design = spec["design"]
    assert (view.id, view.direction) == (spec["id"], spec["hypothesis"]["direction"])
    assert (view.alpha, view.sided) == (design["alpha"], design["sided"])
    assert (view.planned_duration_days, view.min_duration_days) == (
        design["planned_duration_days"],
        design["min_duration_days"],
    )
    assert [(a.name, a.allocation, a.is_control) for a in view.arms] == [
        (a["name"], a["allocation"], a.get("is_control", False)) for a in spec["arms"]
    ]
    assert view.primary_metric == spec["primary_metric"]["name"]
    assert view.randomization_unit == spec["population"]["randomization_unit"]
    assert view.has_covariate is ("pre_period_covariate" in design)
    # No procedure block, or no stopping rule in it, is a legal spec: Referee's design review
    # blocks it (PRO-001), and the view says None.
    assert view.stopping_rule == spec.get("procedure", {}).get("stopping_rule")


def results_findings(run: RefereeRun) -> list:
    return [f for f in run.findings if f.review == "results"]


def without(spec: dict[str, Any], key: str) -> dict[str, Any]:
    del spec[key]
    return spec


def with_units(spec: dict[str, Any], unit: str) -> dict[str, Any]:
    spec["population"]["randomization_unit"] = unit
    return spec


def with_other_registered_values(spec: dict[str, Any]) -> dict[str, Any]:
    spec["hypothesis"]["direction"] = "decrease"
    spec["design"].update(alpha=0.01, sided="one_sided")
    spec["procedure"]["stopping_rule"] = "sequential"
    return with_units(spec, "session")


def rewrite_outcomes(folder: Path, change: Callable[[Rows], Rows]) -> None:
    """Change the rows of the outcomes file (header first) of an export in a folder."""
    path = folder / "experiment_outcomes.csv"
    with path.open(encoding="utf-8", newline="") as handle:
        rows = change(list(csv.reader(handle)))
    with path.open("w", encoding="utf-8", newline="") as handle:
        csv.writer(handle, lineterminator="\n").writerows(rows)


def test_the_committed_export_reviews_to_the_committed_golden() -> None:
    run = committed_run()
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))

    # What Referee concludes: the sample ratio and the sample size block the results review, the
    # design review wants a revision, and the design findings come before the results findings.
    assert (run.verdict, run.blocking_rule_ids) == ("invalid", ("RES-001", "RES-002"))
    assert (run.design_recommendation, run.design_blocking_rule_ids) == ("revise", ("DES-001",))
    assert [(f.review, f.rule_id, f.severity) for f in run.findings] == [
        ("design", "DES-001", "blocker"),
        ("design", "DES-005", "warning"),
        ("design", "DES-008", "warning"),
        ("design", "HYP-002", "warning"),
        ("results", "RES-001", "blocker"),
        ("results", "RES-002", "blocker"),
        ("results", "RES-007", "warning"),
        ("results", "RES-008", "warning"),
        ("results", "RES-012", "warning"),
        ("results", "RES-013", "warning"),
    ]

    # What it says, unchanged: the results findings with their evidence, the summary lines, who was
    # assigned and analysed, when the export was taken, and the effect table.
    for finding, wanted in zip(results_findings(run), golden["findings"], strict=True):
        wanted.pop("references")  # the view has no field for them
        assert_same({key: getattr(finding, key) for key in wanted}, wanted)
    assert list(run.summary_lines) == golden["summary_lines"]
    population = golden["population"]
    assert list(run.population.assigned.items()) == list(population["assigned"].items())
    assert list(run.population.analysed.items()) == list(population["analysed"].items())
    assert (run.population.observed_days, run.population.planned_duration_days) == (21, 21)
    assert run.population.as_of_time == golden["as_of"]["time"]
    effect = golden["effect"]
    assert (run.effect.metric, run.effect.kind, run.effect.population) == (
        effect["metric"],
        effect["kind"],
        effect["population"],
    )
    assert (run.effect.adjustment, run.effect.comparisons) == (
        effect["adjustment"],
        effect["comparisons"],
    )
    assert run.effect.readable is False
    assert (run.effect.covariate_applied, run.effect.left_out) == (False, effect["left_out"])
    for row, wanted in zip(run.effect.rows, effect["arms"], strict=True):
        for name in ("confidence", "n_treatment", "n_control"):
            wanted.pop(name)  # a constant and two counts of Referee's tables, not in the view
        assert_same({key: getattr(row, key) for key in wanted}, wanted)

    # Who ran: the experiment, Referee's version and the spec's fingerprint, which the bridge also
    # gives before any review runs.
    assert (run.experiment_id, run.referee_version) == (
        golden["experiment_id"],
        golden["referee_version"],
    )
    assert referee_version() == run.referee_version
    assert run.spec.sha256 == golden["spec"]["sha256"] == spec_sha256(offer_spec())
    assert_registered(run.spec, offer_spec())


@pytest.mark.parametrize(
    ("days", "spec", "verdict", "findings", "design_blockers", "guardrails"),
    [
        pytest.param(21, clean_spec(), "clear", [], (), None, id="plan-21-days"),
        # The data are longer than the plan: Referee says caution, the gates close it.
        pytest.param(21, clean_spec(14), "caution", ["RES-007 warning"], (), None, id="plan-14"),
        # The design review wants a stopping rule; the results review does not read the design.
        pytest.param(
            21, without(clean_spec(), "procedure"), "clear", [], ("PRO-001",), None, id="no-stop"
        ),
        # A guardrail breach the data cannot rule out, one that is possible, one that is shown.
        pytest.param(
            21,
            clean_spec(guardrail_tolerance=0.9),
            "clear",
            ["RES-008 info"],
            (),
            (1, 0, 0, 1, 0, 1),
            id="guardrail-not-verified",
        ),
        pytest.param(
            21,
            clean_spec(guardrail_tolerance=0.5),
            "caution",
            ["RES-004 warning", "RES-008 info"],
            (),
            (1, 0, 1, 0, 0, 0),
            id="guardrail-breach-possible",
        ),
        pytest.param(
            21,
            clean_spec(guardrail_tolerance=0.3),
            "invalid",
            ["RES-004 blocker", "RES-008 info"],
            (),
            (1, 1, 0, 0, 0, 0),
            id="guardrail-breach-shown",
        ),
        # 14 days of data: the plan, the minimum and every other registered value come through.
        pytest.param(14, clean_spec(14), "caution", ["RES-007 warning"], (), None, id="14-days"),
        pytest.param(14, clean_spec(13), "caution", ["RES-007 warning"], (), None, id="13-days"),
        pytest.param(
            14,
            with_other_registered_values(clean_spec(14)),
            "caution",
            ["RES-007 warning"],
            (),
            None,
            id="other-registered-values",
        ),
    ],
)
def test_the_clean_exports_climb_the_ladder_from_clear_to_invalid(
    days, spec, verdict, findings, design_blockers, guardrails
) -> None:
    run = clean_run(spec, days=days)
    assert run.verdict == verdict
    assert [f"{f.rule_id} {f.severity}" for f in results_findings(run)] == findings
    assert run.design_blocking_rule_ids == design_blockers
    assert run.design_recommendation == ("revise" if design_blockers else "proceed")
    assert run.blocking_rule_ids == tuple(  # read from its own key, not from the other review's
        f.rule_id for f in results_findings(run) if f.severity == "blocker"
    )
    assert run.population.observed_days == days
    assert run.population.planned_duration_days == spec["design"]["planned_duration_days"]
    assert run.effect.left_out == NO_ONE_LEFT_OUT  # every outcome window had closed
    assert (run.population.as_of_interim, run.population.ignored_before_start) == (False, 0)
    assert_registered(run.spec, spec)
    summary = run.statistics.guardrails
    counted = None
    if summary is not None:
        counted = (
            summary.tests,
            summary.breach_shown,
            summary.breach_possible,
            summary.within_tolerance,
            summary.not_evaluated,
            summary.not_verified,
        )
    assert counted == guardrails


@pytest.mark.parametrize(
    ("unit", "reason"),
    [("player", WINDOW_BLOCKS), ("session", "unit_not_independent")],
)
def test_the_cohort_finding_carries_the_evidence_the_allow_list_reads(unit, reason) -> None:
    run = clean_run(with_units(clean_spec(14), unit), days=14)
    (finding,) = results_findings(run)
    evidence = finding.evidence
    assert (finding.rule_id, finding.severity) == ("RES-007", "warning")
    assert evidence["summary"]["flagged"] == 0
    assert [(t["arm"], t["metric"], t["status"], t["reason"]) for t in evidence["tests"]] == [
        ("variant_b", "purchased_7d", "not_evaluated", reason)
    ]
    # The plan's own reason does not change with the unit, which is why a predicate on it is wrong.
    assert evidence["plans"]["variant_b"]["reason"] == WINDOW_BLOCKS


def test_the_recomputed_statistics_are_the_ones_referee_prints_in_its_findings() -> None:
    run = committed_run()
    evidence = {f.rule_id: f.evidence for f in results_findings(run)}
    srm, power, guardrails = run.statistics.srm, run.statistics.power, run.statistics.guardrails
    assert dict(srm.observed) == evidence["RES-001"]["assigned"]
    assert {arm: round(n, 2) for arm, n in srm.expected.items()} == evidence["RES-001"]["expected"]
    assert round(srm.chi_square, 4) == evidence["RES-001"]["chi_square"]
    assert srm.p_value == pytest.approx(evidence["RES-001"]["p_value"], rel=1e-9)
    assert (srm.degrees_of_freedom, srm.method, srm.flagged) == (2, "chi_square", True)
    assert dict(power.required_per_arm) == evidence["RES-002"]["required"]
    assert power.required_total == sum(evidence["RES-002"]["required"].values()) == 6321
    assert (power.achievable_total, power.is_powered) == (2835, False)
    assert guardrails.line == run.summary_lines[0]  # RES-004's line, though the rule is quiet
    assert (guardrails.tests, guardrails.within_tolerance, guardrails.not_verified) == (2, 2, 0)

    # A clean run has none of it in its findings, and still has all of it.
    clean = clean_run().statistics
    assert dict(clean.srm.observed) == {"control": 400, "variant_b": 400}
    assert (clean.srm.flagged, clean.power.required_total, clean.power.is_powered) == (
        False,
        418,
        True,
    )
    assert clean.guardrails is None


def test_the_sample_ratio_check_is_exact_when_few_players_are_expected() -> None:
    spec = clean_spec(14)
    spec["arms"][0]["allocation"], spec["arms"][1]["allocation"] = 0.1, 0.9  # 56 expected
    run = clean_run(spec, days=14)
    (evidence,) = [f.evidence for f in results_findings(run) if f.rule_id == "RES-001"]
    srm = run.statistics.srm
    assert (srm.method, srm.flagged) == (evidence["method"], True) == ("exact", True)
    assert srm.p_value == pytest.approx(evidence["p_value"], rel=1e-9)


def test_a_design_that_cannot_be_sized_has_no_power_plan() -> None:
    spec = clean_spec(14)
    spec["primary_metric"]["baseline"] = 0.7  # +60% of 70% is more than every player
    run = clean_run(spec, days=14)
    assert run.statistics.power is None
    assert run.design_blocking_rule_ids == ("DES-001",)  # Referee's own words for it


def two_times_of_every_player_without_an_offset(spec: dict[str, Any], folder: Path) -> None:
    for name in ("experiment_assignments.csv", "experiment_exposures.csv"):
        path = folder / name
        path.write_text(path.read_text(encoding="utf-8").replace("Z,", ","), encoding="utf-8")


def an_unknown_arm_and_a_missing_metric(spec: dict[str, Any], folder: Path) -> None:
    path = folder / "experiment_assignments.csv"
    text = path.read_text(encoding="utf-8").replace(",variant_b,", ",variant_z,", 1)
    path.write_text(text, encoding="utf-8")
    spec["primary_metric"]["name"] = "levels_cleared"


def four_violations(spec: dict[str, Any]) -> None:
    spec["referee_spec_version"] = 2
    spec["hypothesis"]["direction"] = "up"
    spec["arms"][1]["allocation"] = 0.4
    spec["extra_key"] = 1


SPEC_VIOLATIONS = (
    "referee_spec_version: unsupported version 2; this Referee reads version 1",
    "hypothesis.direction: must be one of increase, decrease, two_sided; got 'up'",
    "arms: allocations must sum to 1 (within 1e-09), got 0.9",
    "spec: unknown key 'extra_key'",
)
# 560 players: 560 assignment times and 560 exposure times, more than the 1,000 lines Referee's
# own command prints before it says "and N more".
EVERY_TIME_WITHOUT_AN_OFFSET = tuple(
    f"{name}:{line}: column '{column}': must carry a UTC offset (Z, +00 or +00:00)"
    for name, column in (
        ("experiment_assignments.csv", "assigned_at_utc"),
        ("experiment_exposures.csv", "exposed_at_utc"),
    )
    for line in range(2, 562)
)


@pytest.mark.parametrize(
    ("edit", "exported_at", "stage", "header", "problems"),
    [
        pytest.param(
            lambda spec, folder: four_violations(spec),
            CLEAN_EXPORTED_AT,
            "spec",
            "invalid experiment spec: 4 violations",
            SPEC_VIOLATIONS,
            id="spec",
        ),
        pytest.param(
            two_times_of_every_player_without_an_offset,
            CLEAN_EXPORTED_AT,
            "data",
            "the experiment export has 1,120 problems",
            EVERY_TIME_WITHOUT_AN_OFFSET,
            id="data-every-problem",
        ),
        pytest.param(
            lambda spec, folder: rewrite_outcomes(folder, lambda rows: [r[:3] for r in rows]),
            CLEAN_EXPORTED_AT,
            "data",
            "the experiment export has 1 problem",
            ("experiment_outcomes.csv: missing required columns ['first_purchase_at_utc']",),
            id="data-one-problem",
        ),
        pytest.param(
            an_unknown_arm_and_a_missing_metric,
            CLEAN_EXPORTED_AT,
            "review",
            "the export cannot be reviewed against the spec: 2 problems",
            (
                "the export has arms the spec does not list: ['variant_z']",
                "primary_metric.name: 'levels_cleared' cannot be read (column_missing)",
            ),
            id="review",
        ),
        pytest.param(
            lambda spec, folder: None,
            "2026-05-20",
            "data",
            "the export time cannot be used",
            ("exported_at: must carry a UTC offset (Z, +00 or +00:00), got '2026-05-20'",),
            id="export-time",
        ),
    ],
)
def test_a_refusal_carries_its_stage_its_header_and_every_problem(
    edit, exported_at, stage, header, problems, tmp_path
) -> None:
    write_export(tmp_path, days=14)
    spec = clean_spec(14)
    edit(spec, tmp_path)
    with pytest.raises(RefereeRefusal) as refusal:
        run_referee(spec, tmp_path, experiment_id=EXPERIMENT_ID, exported_at=exported_at)
    assert (refusal.value.stage, refusal.value.header) == (stage, header)
    assert len(refusal.value.problems) == len(problems)
    assert all(
        found.startswith(start)
        for found, start in zip(refusal.value.problems, problems, strict=True)
    )


# What Referee's own functions raise on values that its check of a spec lets through (an alpha of
# 1e-16, a minimum detectable effect of 1e-20, a plan of 1e8 days): all three come from its design
# review, and the two other places where the bridge calls Referee are guarded alike. They are stood
# in for here, so that no test runs the sample size of a value that would fill the memory of the
# machine.
FAILURES = [
    pytest.param(
        "design_report",
        statistics.StatisticsError("p must be in the range 0.0 < p < 1.0"),
        "StatisticsError: p must be in the range 0.0 < p < 1.0",
        id="an-alpha-that-no-test-can-have",
    ),
    pytest.param(
        "design_report",
        ZeroDivisionError("float division by zero"),
        "ZeroDivisionError: float division by zero",
        id="a-sample-size-that-divides-by-zero",
    ),
    pytest.param("design_report", MemoryError(), "MemoryError", id="a-plan-that-fills-memory"),
    pytest.param(
        "review_context",
        ZeroDivisionError("float division by zero"),
        "ZeroDivisionError: float division by zero",
        id="the-review-of-the-data",
    ),
    pytest.param("results_report", MemoryError(), "MemoryError", id="the-results-report"),
    # What Referee reads from a file fails here too, and the advice fits it as it fits a value.
    pytest.param(
        "load_export",
        OSError("[Errno 13] Permission denied: 'experiment_outcomes.csv'"),
        "OSError: [Errno 13] Permission denied: 'experiment_outcomes.csv'",
        id="a-file-that-cannot-be-read",
    ),
    # The text of the exception is cut where the header repeats it.
    pytest.param(
        "design_report",
        ValueError("x" * 5_000),
        "ValueError: " + "x" * 200,
        id="an-exception-with-a-text-of-5000-characters",
    ),
    # An interrupt and an exit are no failure of the review: the run stops, as the user asked.
    pytest.param("design_report", KeyboardInterrupt(), None, id="an-interrupt"),
    pytest.param("review_context", SystemExit(2), None, id="an-exit"),
    pytest.param("results_report", KeyboardInterrupt(), None, id="an-interrupt-in-the-report"),
]


@pytest.mark.parametrize(("call", "error", "shown"), FAILURES)
def test_a_review_that_fails_on_the_registered_values_is_a_refusal_and_no_bug(
    call: str,
    error: BaseException,
    shown: str | None,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    write_export(tmp_path, days=21)

    def fails(*args: Any, **kwargs: Any) -> Any:
        raise error

    monkeypatch.setattr(bridge, call, fails)

    if shown is None:
        with pytest.raises(type(error)):
            run_referee(
                clean_spec(), tmp_path, experiment_id=EXPERIMENT_ID, exported_at=CLEAN_EXPORTED_AT
            )
        return
    with pytest.raises(RefereeRefusal) as refusal:
        run_referee(
            clean_spec(), tmp_path, experiment_id=EXPERIMENT_ID, exported_at=CLEAN_EXPORTED_AT
        )

    assert refusal.value.stage == "review"
    # The advice names every value that can fail, and is the same whatever the exception is.
    assert refusal.value.header == (
        f"Referee could not run on the registered values ({shown}): check the values registered "
        "for the design (alpha, the minimum detectable effect, the baseline, the planned duration)"
    )
    assert len(refusal.value.header) <= 400
    assert refusal.value.problems == ()


def test_a_spec_is_checked_without_running_a_review() -> None:
    spec = clean_spec()
    assert spec_violations(spec) == ()
    four_violations(spec)
    assert spec_violations(spec) == SPEC_VIOLATIONS
    with pytest.raises(RefereeRefusal) as refusal:
        spec_sha256(spec)
    assert (refusal.value.stage, refusal.value.problems) == ("spec", SPEC_VIOLATIONS)


@pytest.mark.parametrize(
    (
        "plan",
        "days",
        "exported_at",
        "verdict",
        "findings",
        "left_out",
        "estimate",
        "as_of",
    ),
    [
        pytest.param(  # without a time nothing is checked and nobody is left out
            28,
            28,
            None,
            "clear",
            [],
            NO_ONE_LEFT_OUT,
            (0.132143, 0.0003800735070058563),
            (None, None),
            id="no-time",
        ),
        pytest.param(  # Referee says the plan is short, and nothing about the open windows
            14,
            14,
            "2026-04-27T00:00:00Z",
            "caution",
            ["RES-007"],
            {"control": 93, "variant_b": 101},
            (0.1264, 0.006164740732974893),
            (True, "2026-05-02T01:52:27Z"),
            id="windows-open-under-caution",
        ),
        pytest.param(  # Referee is silent: clear, no finding, and 78 of 560 players left out
            28,
            28,
            "2026-05-12T00:00:00Z",
            "clear",
            [],
            {"control": 36, "variant_b": 42},
            (0.11441, 0.004263446600884063),
            (True, "2026-05-16T03:44:54Z"),
            id="windows-open-under-clear",
        ),
    ],
)
def test_the_export_time_decides_who_is_left_out_of_the_effect_row(
    plan, days, exported_at, verdict, findings, left_out, estimate, as_of
) -> None:
    run = clean_run(clean_spec(plan), days=days, exported_at=exported_at)
    row = run.effect.rows[0]
    assert (run.verdict, [f.rule_id for f in results_findings(run)]) == (verdict, findings)
    assert run.population.observed_days == days
    # Referee calls the export interim when it was taken before the planned end, which is the plan
    # and the seven days of the last outcome window after the first assignment; with no time it
    # cannot say.
    assert (run.population.as_of_interim, run.population.as_of_planned_end) == as_of
    assert run.effect.left_out == left_out
    assert (row.difference, row.p_value) == pytest.approx(estimate, rel=1e-9)
    assert run.population.as_of_time == exported_at
    assert ("no outcome window was checked" in run.effect.population) is (exported_at is None)


def test_a_start_date_leaves_out_the_players_assigned_before_it() -> None:
    spec = clean_spec(14)
    spec["design"]["start_utc"] = "2026-04-12T00:00:00Z"  # a day after the first assignment
    run = clean_run(spec)  # the 21-day export
    population = run.population
    assert population.ignored_before_start == 37
    assert sum(population.assigned.values()) == 800 - 37  # in no count, as Referee prints it
    assert population.observed_days == 20  # the day before the start is no longer in the span


def add_prior_purchases(rows: Rows) -> Rows:
    """A pre-period covariate for each player: purchases before the test, likelier for buyers."""
    rnd = random.Random(7)
    return [
        [*rows[0], "prior_purchases"],
        *([*row, str(int(rnd.random() < (0.35 if row[2] == "1" else 0.15)))] for row in rows[1:]),
    ]


def add_a_covariate_that_does_not_vary(rows: Rows) -> Rows:
    return [[*rows[0], "prior_purchases"], *([*row, "1"] for row in rows[1:])]


@pytest.mark.parametrize(
    ("change", "column", "applied", "adjusted", "shift", "flagged"),
    [
        pytest.param(
            add_prior_purchases,
            "prior_purchases",
            True,
            {
                "difference": 0.119969,
                "ci_low": 0.048464,
                "ci_high": 0.191475,
                "relative_difference": 0.610753,
                "p_value": 0.001044889789882409,
                "balance_flagged": False,
                "error": None,
            },
            None,
            (),
            id="usable",
        ),
        pytest.param(  # Referee applies it, and says on the arm's row that it could not
            add_a_covariate_that_does_not_vary,
            "prior_purchases",
            True,
            {
                "difference": None,
                "p_value": None,
                "balance_flagged": None,
                "error": "the covariate does not vary, so nothing can be adjusted for",
            },
            None,
            (),
            id="does-not-vary",
        ),
        pytest.param(lambda rows: rows, "no_such_column", False, None, None, (), id="not-in-file"),
        pytest.param(  # the covariate is 1.5 higher in variant_b: Referee says not to read it
            lambda rows: rows,
            COVARIATE,
            True,
            {"balance_flagged": True, "error": None},
            1.5,
            ("variant_b",),
            id="differs-between-the-arms",
        ),
    ],
)
def test_a_registered_covariate_adds_an_adjusted_estimate_only_when_it_can_be_used(
    change, column, applied, adjusted, shift, flagged, tmp_path
) -> None:
    write_export(tmp_path, days=14, covariate_shift=shift)
    rewrite_outcomes(tmp_path, change)
    spec = clean_spec(14)
    spec["design"]["pre_period_covariate"] = column
    run = run_referee(spec, tmp_path, experiment_id=EXPERIMENT_ID, exported_at=CLEAN_EXPORTED_AT)
    row = run.effect.rows[0]
    assert run.spec.has_covariate  # registered, whether or not it could be used
    assert run.effect.covariate_applied is applied
    assert run.effect.covariate_balance_flagged_arms == flagged
    assert row.difference == pytest.approx(0.132143, abs=5e-7)  # the unadjusted row stays
    assert (row.adjusted is None) is (adjusted is None)
    if adjusted is not None:
        assert {key: getattr(row.adjusted, key) for key in adjusted} == pytest.approx(
            adjusted, rel=1e-9
        )


# Where Referee keeps what the gates read; a row takes the key out of its report.
KEYS = [
    pytest.param(("as_of", "interim"), id="interim"),
    pytest.param(("as_of", "planned_end"), id="planned-end"),
    pytest.param(("population", "ignored_before_start"), id="ignored-before-start"),
    pytest.param(("effect", "covariate"), id="covariate-block"),
    pytest.param(("effect", "covariate", "applied"), id="covariate-applied"),
    pytest.param(("effect", "covariate", "balance_flagged_arms"), id="flagged-arms"),
    pytest.param(("effect", "arms", 0, "adjusted", "balance_flagged"), id="flagged-row"),
]


@pytest.mark.parametrize("path", KEYS)
def test_a_key_that_referee_moves_stops_the_run_instead_of_reading_a_default(
    path, tmp_path, monkeypatch
) -> None:
    write_export(tmp_path, days=14, covariate_shift=0.0)
    spec = clean_spec(14)
    spec["design"]["pre_period_covariate"] = COVARIATE
    real = bridge.results_report

    def without_the_key(*args: Any, **kwargs: Any) -> dict[str, Any]:
        report = real(*args, **kwargs)
        holder = report
        for step in path[:-1]:
            holder = holder[step]
        del holder[path[-1]]
        return report

    monkeypatch.setattr(bridge, "results_report", without_the_key)
    with pytest.raises(KeyError, match=str(path[-1])):
        run_referee(spec, tmp_path, experiment_id=EXPERIMENT_ID, exported_at=CLEAN_EXPORTED_AT)


def test_an_arm_without_an_estimate_is_a_row_with_its_error(tmp_path: Path) -> None:
    write_export(tmp_path, days=14)
    rewrite_outcomes(tmp_path, lambda rows: [rows[0], *([*row[:2], "0", ""] for row in rows[1:])])
    run = run_referee(
        clean_spec(14), tmp_path, experiment_id=EXPERIMENT_ID, exported_at=CLEAN_EXPORTED_AT
    )
    row = run.effect.rows[0]
    assert row.error == "every unit has the same outcome, so nothing can be tested"
    assert (row.difference, row.ci_low, row.p_value, row.adjusted_p_value) == (None,) * 4
    assert row.adjusted is None
