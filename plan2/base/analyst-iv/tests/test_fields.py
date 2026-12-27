"""Does the closed table of claim paths stay in step with Referee's spec, and what may it infer?

The table is a copy of Referee's leaves (src imports no Referee name), so what keeps it honest is
here: Referee's own spec types and the example specs it commits, read in place, compared with the
table in both directions. Nothing here needs a network or a key.
"""

from __future__ import annotations

import dataclasses
import json
import re
import types
import typing
from pathlib import Path
from typing import Any

import pytest
from referee.spec import ExperimentSpec

from analyst_iv.fields import (
    FIELDS,
    NON_SPEC_PATHS,
    assemble,
    field_for,
    is_inferable,
    limits_broken,
    required_paths,
)
from analyst_iv.referee_bridge import spec_sha256, spec_violations
from tests.referee_runs import OFFER_SPEC_PATH, load_spec_file

EXAMPLES = OFFER_SPEC_PATH.parent
SPECS = sorted(EXAMPLES.rglob("*.yaml"))
assert SPECS, "no example specs found, so every round trip here would pass on nothing"

# Only descriptive text may be filled in from the data under review. Everything else can flip a
# Referee finding, so a document has to state it. Tried on Referee's offer-page example: 500
# eligible units a day instead of 135 turns the design review from revise to proceed, and leaving
# out the stopping rule adds PRO-001, post-treatment exposure DES-007, equal null and alternative
# hypotheses HYP-001.
INFERABLE = {"id", "title", "owner", "population.eligibility", "population.exposure_trigger"}
KINDS = {str: "text", int: "int", float: "number", bool: "bool"}


def spec_id(path: Path) -> str:
    return path.relative_to(EXAMPLES).as_posix()


def flatten(spec: dict[str, Any]) -> dict[str, str]:
    """A spec dict as claim paths and value strings, the way a model writes them."""
    flat: dict[str, str] = {}
    for key, value in spec.items():
        if key == "referee_spec_version":
            continue
        if isinstance(value, list):
            leaves = {
                f"{key}[{i}].{leaf}": v for i, item in enumerate(value) for leaf, v in item.items()
            }
        elif isinstance(value, dict):
            leaves = {f"{key}.{leaf}": v for leaf, v in value.items()}
        else:
            leaves = {key: value}
        flat.update(
            {p: json.dumps(v) if isinstance(v, bool) else str(v) for p, v in leaves.items()}
        )
    return flat


def without_none(hint: Any) -> Any:
    """`X | None` is X: an optional leaf is the same leaf."""
    if typing.get_origin(hint) in (typing.Union, types.UnionType):
        (hint,) = (arg for arg in typing.get_args(hint) if arg is not type(None))
    return hint


def describe(hint: Any) -> tuple[str, tuple[str, ...]]:
    """The kind and the options of a leaf, from its type annotation."""
    hint = without_none(hint)
    if typing.get_origin(hint) is typing.Literal:
        return "enum", typing.get_args(hint)
    return KINDS[hint], ()


def referee_leaves() -> dict[str, tuple[str, tuple[str, ...]]]:
    """Every leaf of Referee's spec as path pattern -> (kind, options), read from its own types."""
    leaves: dict[str, tuple[str, tuple[str, ...]]] = {}
    for name, hint in typing.get_type_hints(ExperimentSpec).items():
        hint = without_none(hint)
        if typing.get_origin(hint) is tuple:  # a list of items: arms, guardrails, ...
            section, prefix = typing.get_args(hint)[0], f"{name}[]."
        elif dataclasses.is_dataclass(hint):
            section, prefix = hint, f"{name}."
        else:
            if name != "referee_spec_version":
                leaves[name] = describe(hint)
            continue
        for leaf, leaf_hint in typing.get_type_hints(section).items():
            leaves[prefix + leaf] = describe(leaf_hint)
    return leaves


def value_at(spec: dict[str, Any], path: str) -> Any:
    """The value a claim path names in a nested spec dict."""
    for part in re.findall(r"[a-z_]+|[0-9]+", path):
        spec = spec[int(part)] if part.isdigit() else spec[part]
    return spec


@pytest.mark.parametrize("path", SPECS, ids=spec_id)
def test_every_leaf_of_a_committed_spec_assembles_back(path: Path) -> None:
    spec = load_spec_file(path)

    assembled = assemble(dict(reversed(flatten(spec).items())))  # claims arrive in any order

    assert json.dumps(assembled) == json.dumps(spec)  # the same leaves, types and order
    assert spec_sha256(assembled) == spec_sha256(spec)


def test_the_table_is_referees_spec_leaf_for_leaf() -> None:
    table = {
        row.pattern: (row.kind, row.options) for row in FIELDS if row.pattern not in NON_SPEC_PATHS
    }
    referee = referee_leaves()

    differences = [
        (pattern, table.get(pattern), referee.get(pattern))
        for pattern in sorted(table | referee)
        if table.get(pattern) != referee.get(pattern)
    ]
    assert differences == []


@pytest.mark.parametrize("path", SPECS, ids=spec_id)
def test_the_required_paths_are_enough_for_referee(path: Path) -> None:
    values = flatten(load_spec_file(path))

    needed = {p: values[p] for p in required_paths(values)}

    assert spec_violations(assemble(needed)) == ()


@pytest.mark.parametrize(
    ("values", "needed", "not_needed"),
    [
        pytest.param(
            {},
            [
                "id",
                "hypothesis.direction",
                "design.alpha",
                "arms[0].name",
                "arms[1].is_control",
                "primary_metric.baseline_std",
            ],
            [
                "arms[2].name",
                "guardrails[0].name",
                "secondary_metrics[0].name",
                "population.analysis_unit",
                "population.exposure_timing",
                "design.alpha_adjustment",
                "procedure.stopping_rule",
            ],
            id="nothing-claimed-yet",
        ),
        pytest.param(
            {"guardrails[1].name": "refunds"},
            [
                "guardrails[0].name",
                "guardrails[0].baseline",
                "guardrails[1].baseline",
                "guardrails[1].harmful_direction",
                "guardrails[1].tolerance_relative",
            ],
            ["guardrails[2].name"],
            id="a-guardrail-after-a-gap-is-complete",
        ),
        pytest.param(
            {
                "primary_metric.kind": "binary",
                "guardrails[0].kind": "binary",
                "guardrails[1].kind": "continuous",
            },
            ["guardrails[1].baseline_std"],
            ["primary_metric.baseline_std", "guardrails[0].baseline_std"],
            id="each-metric-has-its-own-kind",
        ),
        pytest.param(
            {"arms[20].name": "variant_u", "design.alfa": "0.05"},
            [],
            ["arms[2].name"],
            id="a-path-outside-the-table-adds-nothing",
        ),
    ],
)
def test_required_paths_follow_the_metric_kinds_and_the_items_present(
    values: dict[str, str], needed: list[str], not_needed: list[str]
) -> None:
    paths = required_paths(values)

    assert set(needed) <= set(paths)
    assert not set(not_needed) & set(paths)


def test_only_descriptive_paths_may_be_inferred() -> None:
    paths = [row.pattern.replace("[]", "[0]") for row in FIELDS]

    assert {row.pattern for row in FIELDS if row.inferable} == INFERABLE
    assert {path for path in paths if is_inferable(path)} == INFERABLE
    assert not is_inferable("population.eligibility_rule")  # a path outside the table


@pytest.mark.parametrize(
    ("path", "pattern"),
    [
        pytest.param("arms[19].name", "arms[].name", id="the-last-item-of-a-list"),
        pytest.param("stated.randomised", "stated.randomised", id="a-claim-that-is-no-spec-leaf"),
        pytest.param("arms[20].name", None, id="one-item-too-many"),
        pytest.param("arms[" + "9" * 5000 + "].name", None, id="an-index-of-5000-digits"),
        pytest.param("arms[01].name", None, id="a-leading-zero"),
        pytest.param("arms[-1].name", None, id="a-negative-index"),
        pytest.param("arms[].name", None, id="the-tables-own-spelling"),
        pytest.param("arms[0].tolerance_relative", None, id="a-leaf-of-another-list"),
        pytest.param("arms[0].name\n", None, id="text-after-the-path"),
    ],
)
def test_a_claim_path_is_known_only_in_its_canonical_spelling(
    path: str, pattern: str | None
) -> None:
    row = field_for(path)

    assert (row.pattern if row else None) == pattern


@pytest.mark.parametrize(
    ("path", "text", "value"),
    [
        pytest.param("arms[0].allocation", "1/3", 1 / 3, id="a-fraction-is-its-quotient"),
        pytest.param("arms[0].is_control", "True", True, id="a-boolean-in-any-case"),
        pytest.param("design.planned_duration_days", "21.5", "21.5", id="not-a-whole-number"),
        pytest.param("design.mde_relative", "50%", "50%", id="a-percent-is-not-scaled-for-you"),
        pytest.param("design.alpha", "1/0", "1/0", id="a-fraction-of-nothing"),
        pytest.param("arms[1].is_control", "yes", "yes", id="not-a-boolean"),
    ],
)
def test_a_value_is_typed_by_its_kind_and_kept_as_written_when_it_does_not_read(
    path: str, text: str, value: Any
) -> None:
    got = value_at(assemble({path: text}), path)

    assert (type(got), got) == (type(value), value)


def test_claims_that_are_not_spec_leaves_stay_out_of_the_spec() -> None:
    claims = {
        "stated.randomised": "true",
        "data.exported_at_utc": "2026-06-30T00:00:00Z",
        "data.experiment_id": "hybrid_offer_page",
        "data.outcome_window_days": "7",
        "design.alfa": "0.05",
    }

    assert assemble(claims) == {"referee_spec_version": 1}
    assert {row.pattern: row.kind for row in FIELDS if row.pattern in NON_SPEC_PATHS} == {
        "stated.randomised": "bool",
        "data.exported_at_utc": "text",
        "data.experiment_id": "text",
        "data.outcome_window_days": "int",
    }


# What Referee's design review cannot work with although its own check of a spec lets it through:
# each path of the bounds has a limit on one side, and the baseline of a metric is a rate only when
# the claims call the metric binary.
@pytest.mark.parametrize(
    ("values", "broken"),
    [
        pytest.param({"design.alpha": "0.000001"}, {}, id="the-smallest-alpha"),
        pytest.param(
            {"design.alpha": "0.0000009"},
            {"design.alpha": "at least 0.000001"},
            id="a-smaller-alpha",
        ),
        pytest.param(
            {"design.alpha": "1/10000000"},
            {"design.alpha": "at least 0.000001"},
            id="an-alpha-written-as-a-fraction",
        ),
        pytest.param(
            {"design.mde_relative": "0.0000009"},
            {"design.mde_relative": "at least 0.000001"},
            id="a-smaller-effect",
        ),
        pytest.param({"design.planned_duration_days": "3650"}, {}, id="the-longest-plan"),
        pytest.param(
            {"design.planned_duration_days": "3651"},
            {"design.planned_duration_days": "at most 3650"},
            id="a-longer-plan",
        ),
        pytest.param({"design.alpha": "0.9", "design.power": "0.999"}, {}, id="no-upper-limit"),
        pytest.param(
            {"primary_metric.baseline": "0.0000001", "primary_metric.kind": "binary"},
            {"primary_metric.baseline": "at least 0.000001"},
            id="the-rate-of-a-binary-metric",
        ),
        pytest.param(
            {"guardrails[0].baseline": "0.0000001", "guardrails[0].kind": "binary"},
            {"guardrails[0].baseline": "at least 0.000001"},
            id="the-rate-of-a-binary-guardrail",
        ),
        pytest.param(
            {"primary_metric.baseline": "0.0000001", "primary_metric.kind": "continuous"},
            {},
            id="the-mean-of-a-continuous-metric",
        ),
        pytest.param(
            {"guardrails[0].baseline": "0.0000001", "primary_metric.kind": "binary"},
            {},
            id="the-kind-of-another-metric",
        ),
        pytest.param({"design.alpha": "x", "design.planned_duration_days": "21.5"}, {}, id="text"),
    ],
)
def test_a_value_beyond_what_the_design_review_can_work_with_is_named_with_its_limit(
    values: dict[str, str], broken: dict[str, str]
) -> None:
    assert limits_broken(values) == broken
