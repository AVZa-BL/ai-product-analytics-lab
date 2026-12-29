"""The closed table of claim paths: every leaf of Referee's spec plus four more.

A claim names one leaf of the spec by its path: `design.alpha`, or `arms[1].allocation` for an item
of a list (the index starts at 0, has no leading zero and stays below 20, so that a model cannot
ask for a billion items). The table is a copy of Referee's spec leaves, in Referee's order (this
module imports no Referee name: only `referee_bridge` does); tests/test_fields.py compares it
with Referee's own spec types and committed example specs, in both directions.

`required` means the mapping must claim the leaf before a spec can be built. `baseline_std` is not
marked: a metric needs it unless it is binary, which `required_paths` reads from the kinds claimed
so far. `arms[].is_control` is required of every arm, so that the control is stated and not
guessed. `inferable` is the whitelist of the paths that may be filled from the data under
review: only descriptive ones; every path that can change a Referee finding is document-only.

Values are strings everywhere, because the model writes strings; `assemble` types each by the kind
of its row. A string that does not read as its kind is passed on as it is, so that Referee refuses
it in its own words.

Two small tables say more of some paths: the amounts, whose value a document may write with a
currency sign, and the bounds, beyond which Referee's design review cannot work although its own
check of a spec lets the value through.
"""

from __future__ import annotations

import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from decimal import Decimal
from itertools import groupby
from typing import Any, Literal

FieldKind = Literal["text", "number", "int", "enum", "bool"]

STATED_RANDOMISED = "stated.randomised"  # non-spec claim: a document states random assignment
DATA_EXPORTED_AT = "data.exported_at_utc"  # non-spec claim: when the export was taken (UTC instant)
DATA_EXPERIMENT_ID = "data.experiment_id"  # non-spec claim: the experiment id in the export
DATA_OUTCOME_WINDOW_DAYS = "data.outcome_window_days"  # non-spec claim: the metric's window in days
NON_SPEC_PATHS = (
    STATED_RANDOMISED,
    DATA_EXPORTED_AT,
    DATA_EXPERIMENT_ID,
    DATA_OUTCOME_WINDOW_DAYS,
)

_SPEC_VERSION = 1  # Referee's referee_spec_version: a constant of this table, not a claim
_MIN_ARMS = 2
_MAX_ITEMS = 20  # a list index is below this; the pattern below reads at most two digits of it
_ITEM = re.compile(r"([a-z_]+)\[(0|[1-9][0-9]?)\]\.([a-z_]+)")


@dataclass(frozen=True, kw_only=True)
class FieldSpec:
    pattern: str  # "design.alpha" or "arms[].allocation" (an item is written arms[1].allocation)
    kind: FieldKind
    options: tuple[str, ...]  # enum values; empty otherwise
    required: bool  # a claim is needed before a spec can be built (baseline_std: required_paths)
    inferable: bool  # True only for id, title, owner, eligibility and exposure_trigger


def _row(
    pattern: str,
    kind: FieldKind,
    options: tuple[str, ...] = (),
    *,
    required: bool = False,
    inferable: bool = False,
) -> FieldSpec:
    return FieldSpec(
        pattern=pattern, kind=kind, options=options, required=required, inferable=inferable
    )


_UNITS = ("player", "user", "device", "session", "cluster")
_METRIC_KINDS = ("binary", "continuous", "ratio")
_FAMILIES = ("revenue_like", "count", "binary", "other")

# Referee's leaves in Referee's order: the order of its spec file and of `ExperimentSpec.to_dict`.
_SPEC_FIELDS = (
    _row("id", "text", required=True, inferable=True),
    _row("title", "text", required=True, inferable=True),
    _row("owner", "text", required=True, inferable=True),
    _row("hypothesis.null", "text", required=True),
    _row("hypothesis.alternative", "text", required=True),
    _row("hypothesis.direction", "enum", ("increase", "decrease", "two_sided"), required=True),
    _row("population.randomization_unit", "enum", _UNITS, required=True),
    _row("population.analysis_unit", "enum", _UNITS),  # Referee's default: the randomisation unit
    _row("population.eligibility", "text", required=True, inferable=True),
    _row("population.daily_eligible_units", "int", required=True),
    _row("population.exposure_trigger", "text", required=True, inferable=True),
    _row("population.exposure_timing", "enum", ("pre_treatment", "post_treatment")),
    _row("population.interference", "enum", ("none_expected", "possible")),
    _row("population.kind", "enum", ("new_users", "existing_users", "mixed")),
    _row("arms[].name", "text", required=True),
    _row("arms[].allocation", "number", required=True),
    _row("arms[].is_control", "bool", required=True),
    _row("primary_metric.name", "text", required=True),
    _row("primary_metric.kind", "enum", _METRIC_KINDS, required=True),
    _row("primary_metric.baseline", "number", required=True),
    _row("primary_metric.baseline_std", "number"),
    _row("primary_metric.column", "text"),
    _row("primary_metric.family", "enum", _FAMILIES),
    _row("primary_metric.governed_reference", "text"),
    _row("guardrails[].name", "text", required=True),
    _row("guardrails[].kind", "enum", _METRIC_KINDS, required=True),
    _row("guardrails[].baseline", "number", required=True),
    _row("guardrails[].baseline_std", "number"),
    _row("guardrails[].column", "text"),
    _row("guardrails[].family", "enum", _FAMILIES),
    _row("guardrails[].harmful_direction", "enum", ("increase", "decrease"), required=True),
    _row("guardrails[].tolerance_relative", "number", required=True),
    _row("design.mde_relative", "number", required=True),
    _row("design.alpha", "number", required=True),
    _row("design.power", "number", required=True),
    _row("design.sided", "enum", ("two_sided", "one_sided"), required=True),
    _row("design.planned_duration_days", "int", required=True),
    _row("design.min_duration_days", "int", required=True),
    _row("design.alpha_adjustment", "enum", ("none", "bonferroni", "dunnett")),
    _row("design.pre_period_covariate", "text"),
    _row("design.start_utc", "text"),
    _row("procedure.stopping_rule", "enum", ("fixed_horizon", "sequential")),
    _row("procedure.srm_check_cadence", "enum", ("daily", "weekly", "none")),
    _row("procedure.bucketing_salt", "text"),
    _row("secondary_metrics[].name", "text", required=True),
    _row("secondary_metrics[].kind", "enum", _METRIC_KINDS, required=True),
    _row("secondary_metrics[].column", "text"),
    _row("secondary_metrics[].family", "enum", _FAMILIES),
)
_CLAIM_ONLY_FIELDS = (
    _row(STATED_RANDOMISED, "bool"),
    _row(DATA_EXPORTED_AT, "text"),
    _row(DATA_EXPERIMENT_ID, "text"),
    _row(DATA_OUTCOME_WINDOW_DAYS, "int"),
)

# Every row of the table: the spec leaves, then the four claims that are not spec leaves.
FIELDS: tuple[FieldSpec, ...] = (*_SPEC_FIELDS, *_CLAIM_ONLY_FIELDS)

# The rows whose value is an amount of what a metric measures (money, for a revenue): a document
# writes it with a currency sign or code ($1.90, 1.90 USD), and the value is the plain number.
AMOUNTS = frozenset(
    {
        "primary_metric.baseline",
        "primary_metric.baseline_std",
        "guardrails[].baseline",
        "guardrails[].baseline_std",
    }
)

# Where Referee's design review stops working, though its check of a spec lets the value through,
# as (lowest, highest) with None for no limit on that side: an alpha of 1e-16 makes the quantile of
# its test the quantile of 1 (a StatisticsError), a minimum detectable effect of 1e-20 or the rate
# of 1e-300 makes the sample size divide by zero, and a plan of 1e8 days needs more memory than a
# machine has. A baseline is bounded only when its metric is binary, a rate; the mean of a
# continuous metric has no such limit. 0.000001 is the least of alpha, the effect and a rate.
MIN_RATE = 0.000001
MAX_PLANNED_DAYS = 3650
BOUNDS: dict[str, tuple[float | None, int | None]] = {
    "design.alpha": (MIN_RATE, None),
    "design.mde_relative": (MIN_RATE, None),
    "design.planned_duration_days": (None, MAX_PLANNED_DAYS),
    "primary_metric.baseline": (MIN_RATE, None),
    "guardrails[].baseline": (MIN_RATE, None),
}
_PLAIN = {row.pattern: row for row in FIELDS if "[]" not in row.pattern}
_LISTED = {row.pattern: row for row in FIELDS if "[]" in row.pattern}


def field_for(path: str) -> FieldSpec | None:
    """Return the table row of a claim path (list indexes allowed), or None if unknown."""
    item = _ITEM.fullmatch(path)
    if item is None:
        return _PLAIN.get(path)
    name, index, leaf = item.groups()
    return _LISTED.get(f"{name}[].{leaf}") if int(index) < _MAX_ITEMS else None


def limits_broken(values: Mapping[str, str]) -> dict[str, str]:
    """The paths whose value lies beyond its bounds, each with the limit in words ("at least
    0.000001", "at most 3650"). The baseline of a metric whose kind is `binary` in `values` is a
    rate and is bounded; the baseline of any other metric is not."""
    found = {}
    for path, value in values.items():
        row = field_for(path)
        if row is None or row.pattern not in BOUNDS:
            continue
        if (
            row.pattern.endswith("baseline")
            and values.get(f"{path.rpartition('.')[0]}.kind") != "binary"
        ):
            continue
        low, high = BOUNDS[row.pattern]
        number = _typed(value, row.kind)
        if isinstance(number, str):  # not a number: the rules of its kind have said so
            continue
        if low is not None and number < low:
            found[path] = f"at least {Decimal(str(low)):f}"
        elif high is not None and number > high:
            found[path] = f"at most {high}"
    return found


def is_inferable(path: str) -> bool:
    """True if the path may be filled from the data under review."""
    row = field_for(path)
    return row is not None and row.inferable


def required_paths(values: Mapping[str, str]) -> tuple[str, ...]:
    """Return every path the spec needs given the values so far (baseline_std unless binary).

    A list holds as many items as its highest claimed index asks for (at least two arms), and
    every item is complete; a path outside the table asks for nothing.
    """
    counts = _item_counts(values)
    counts["arms"] = max(counts.get("arms", 0), _MIN_ARMS)
    return tuple(path for row, path in _paths(counts) if _needed(row, path, values))


def assemble(values: Mapping[str, str]) -> dict[str, Any]:
    """Build the nested spec dict in Referee's key order from path -> value strings.

    The order the claims arrive in does not matter. A path that is no spec leaf (the four
    non-spec claims, anything outside the table) is left out.
    """
    counts = _item_counts(values)
    spec: dict[str, Any] = {"referee_spec_version": _SPEC_VERSION}
    for row, path in _paths(counts):
        if path in values:
            head, _, leaf = path.rpartition(".")
            _node(spec, head, counts)[leaf] = _typed(values[path], row.kind)
    return spec


def _section(row: FieldSpec) -> str:
    return row.pattern.rpartition(".")[0]  # "design", "arms[]", or "" for id, title and owner


def _paths(counts: Mapping[str, int]) -> Iterator[tuple[FieldSpec, str]]:
    """The spec rows with their paths, in Referee's order: a list's rows once for each of its
    items (`counts` says how many), item by item."""
    for section, group in groupby(_SPEC_FIELDS, _section):
        rows = tuple(group)
        if not section.endswith("[]"):
            yield from ((row, row.pattern) for row in rows)
            continue
        for index in range(counts.get(section.removesuffix("[]"), 0)):
            yield from ((row, row.pattern.replace("[]", f"[{index}]")) for row in rows)


def _item_counts(values: Mapping[str, str]) -> dict[str, int]:
    """How many items each list needs for these claims: one more than its highest claimed index."""
    counts: dict[str, int] = {}
    for path in values:
        item = _ITEM.fullmatch(path)
        if item is not None and field_for(path) is not None:
            counts[item[1]] = max(counts.get(item[1], 0), int(item[2]) + 1)
    return counts


def _needed(row: FieldSpec, path: str, values: Mapping[str, str]) -> bool:
    if row.pattern.endswith(".baseline_std"):  # a binary metric's variance follows its rate
        return values.get(path.removesuffix("baseline_std") + "kind") != "binary"
    return row.required


def _node(spec: dict[str, Any], head: str, counts: Mapping[str, int]) -> dict[str, Any]:
    """The mapping a leaf is written into: the spec itself, `design`, or `arms[1]`."""
    if not head:
        return spec
    name, bracket, index = head.partition("[")
    if not bracket:
        section: dict[str, Any] = spec.setdefault(name, {})
        return section
    items: list[dict[str, Any]] = spec.setdefault(name, [{} for _ in range(counts[name])])
    return items[int(index.rstrip("]"))]


def _typed(text: str, kind: FieldKind) -> Any:
    """The text as the type of its kind: a number, a fraction `a/b` as its quotient, a whole
    number, true or false in any case. Text that does not read as its kind stays as it is."""
    try:
        if kind == "number":
            top, slash, bottom = text.partition("/")
            return float(top) / float(bottom) if slash else float(top)
        if kind == "int":
            return int(text)
        if kind == "bool" and text.strip().casefold() in ("true", "false"):
            return text.strip().casefold() == "true"
    except (ValueError, ZeroDivisionError):
        pass
    return text
