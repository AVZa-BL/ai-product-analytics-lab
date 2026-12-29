"""The location grammar and the 18 entry families as data.

The only module that writes or reads a location.

location = kind { "|" key "=" json_string }. Keys come only from KEY_ORDER and in that order; a
location with an unknown key, a key out of order, a repeat or a missing required key is refused.
Values are JSON strings written with ensure_ascii False.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final

from analyst_iv_diagnose.parameters import EntryClass

KEY_ORDER: Final[tuple[str, ...]] = (
    "metric",
    "win",
    "dim",
    "seg",
    "ev",
    "age",
    "step",
    "name",
    "stat",
)
# The order in which the families are built and numbered; `gate` reads every other one.
FAMILY_ORDER: Final[tuple[str, ...]] = (
    "parameters",
    "window",
    "check",
    "movement",
    "split",
    "funnel",
    "range",
    "looks",
    "premise",
    "event",
    "relation",
    "candidates",
    "coverage",
    "lifecycle",
    "retention",
    "installs",
    "contrast",
    "gate",
)


class LocationError(ValueError):
    """A location outside the grammar."""


@dataclass(frozen=True, kw_only=True)
class Location:
    """A parsed location: its kind and its keys, in KEY_ORDER."""

    kind: str
    keys: Mapping[str, str]


@dataclass(frozen=True, kw_only=True)
class FamilySpec:
    """The keys and the statistics of one family."""

    required: tuple[str, ...]  # keys every location of the family holds, `stat` among them
    optional: tuple[str, ...]  # keys only some statistics hold
    # stat -> its classes. One class, or two where a statistic is written two ways: the first for
    # an additive series (or whole numbers), the second for a rate series (or fractional numbers).
    # `parameters` `value` takes the class of its Parameter row and lists every class in use.
    stats: Mapping[str, tuple[EntryClass, ...]]


_W: Final[tuple[EntryClass, ...]] = ("words",)
_N: Final[tuple[EntryClass, ...]] = ("cnt",)
_D: Final[tuple[EntryClass, ...]] = ("day",)
_P2: Final[tuple[EntryClass, ...]] = ("pct2",)
_P1: Final[tuple[EntryClass, ...]] = ("pct1",)
_PP: Final[tuple[EntryClass, ...]] = ("pp",)
_V: Final[tuple[EntryClass, ...]] = ("val",)
_COUNT: Final[tuple[EntryClass, ...]] = ("cnt", "val")  # whole numbers, else the metric's value
_LEVEL: Final[tuple[EntryClass, ...]] = ("val", "pct2")  # additive series, rate series
_CHANGE: Final[tuple[EntryClass, ...]] = ("pct2", "pp")  # additive series, rate series

FAMILIES: Final[Mapping[str, FamilySpec]] = {
    "parameters": FamilySpec(
        required=("name", "stat"),
        optional=(),
        stats={"value": ("cnt", "val", "pct1"), "list": _W},
    ),
    "window": FamilySpec(
        required=("win", "stat"),
        optional=(),
        stats={
            "dates": _W,
            "basis": _W,
            "length_days": _N,
            "as_of": _W,
            "data_through": _W,
            "time_zone": _W,
        },
    ),
    "check": FamilySpec(
        required=("name", "stat"),
        optional=(),
        stats={"state": _W, "n_passed": _N, "n_failed": _N, "n_not_checkable": _N},
    ),
    "movement": FamilySpec(
        required=("metric", "win", "seg", "stat"),
        optional=("age",),
        stats={
            "base": _LEVEL,
            "current": _LEVEL,
            "change": _V,
            "change_pct": _P2,
            "change_pp": _PP,
        },
    ),
    "split": FamilySpec(
        required=("metric", "win", "dim", "seg", "stat"),
        optional=("age",),
        # one order from which each list of the contract for this family can be read off in its own
        # order: `share_base`, `share_current` and `rank` close the additive list and the ratio list
        stats={
            "base": _V,
            "current": _V,
            "change": _V,
            "own_change_pct": _P2,
            "contribution_pp": _PP,
            "share_of_change": _P1,
            "residual": _V,
            "cuts": _N,
            "shares_withheld": _W,
            "numerator_base": _COUNT,
            "numerator_current": _COUNT,
            "denominator_base": _COUNT,
            "denominator_current": _COUNT,
            "denominator_change": _COUNT,
            "denominator_change_pct": _P2,
            "rate_base": _P2,
            "rate_current": _P2,
            "rate_change_pp": _PP,
            "rate_term_pp": _PP,
            "share_base": _P1,
            "share_current": _P1,
            "rank": _N,
            "rate_effect_pp": _PP,
            "mix_effect_pp": _PP,
            "reversal": _W,
            "entry_exit": _W,
            "numerator_effect_pp": _PP,
            "denominator_effect_pp": _PP,
        },
    ),
    "funnel": FamilySpec(
        required=("metric", "win", "step", "stat"),
        optional=(),
        stats={"rate_base": _P2, "rate_current": _P2, "contribution_pp": _PP},
    ),
    "range": FamilySpec(
        required=("metric", "win", "seg", "stat"),
        optional=("age",),
        stats={
            "current": _CHANGE,
            "n": _N,
            "p_min": ("p4",),
            "five_percent_n": _N,
            "median": _CHANGE,
            "min": _CHANGE,
            "max": _CHANGE,
            "position": _W,
            "onset": _W,
            "onset_days": _N,
        },
    ),
    "looks": FamilySpec(
        required=("stat",),
        optional=(),
        stats={"m": _N, "k": _N, "m_series": _N, "m_intervals": _N, "m_contrasts": _N},
    ),
    "premise": FamilySpec(
        required=("stat",),
        optional=("metric",),
        stats={
            "size_brief": _W,
            "size_agrees": _W,
            "direction_agrees": _W,
            "cause_text": _W,
            "cause_event": _W,
            "other_metric_text": _W,
            "other_metric_agrees": _W,
        },
    ),
    "event": FamilySpec(
        required=("ev", "stat"),
        optional=(),
        stats={"description": _W, "start": _W, "end": _W, "rollout_share": _W},
    ),
    "relation": FamilySpec(
        required=("metric", "win", "seg", "ev", "stat"),
        optional=(),
        stats={
            "onset_series": _W,
            "onset": _W,
            "lag_start": _D,
            "lag_end": _D,
            "in_window": _W,
            "scope_share": _P1,
            "scope_share_base": _P1,
            "scope_moved": _W,
            "overlaps": _N,
            "overlaps_in_scope": _N,
            "installs_lag": _D,
        },
    ),
    "candidates": FamilySpec(
        required=("win", "seg", "stat"),
        optional=(),
        stats={
            "n_in_L": _N,
            "n_window_scope": _N,
            "n_on_onset_day": _N,
            "n_days_at_least": _N,
            "n_days_checked": _N,
        },
    ),
    "coverage": FamilySpec(
        required=("stat",),
        optional=(),
        stats={"events_listed": _N, "first_date": _W, "last_date": _W, "caveat": _W},
    ),
    "lifecycle": FamilySpec(
        required=("metric", "win", "seg", "stat"),
        optional=(),
        stats={
            "active_before": _N,
            "active_after": _N,
            "change": _N,
            "new": _N,
            "new_previous": _N,
            "new_vs_previous": _N,
            "retained": _N,
            "retained_previous": _N,
            "retained_vs_previous": _N,
            "resurrected": _N,
            "resurrected_previous": _N,
            "resurrected_vs_previous": _N,
            "churned": _N,
            "churned_previous": _N,
            "churned_vs_previous": _N,
            "new_change_pct": _P2,
            "quick_ratio": ("ratio2",),
            "quick_ratio_previous": ("ratio2",),
            "identities": _W,
        },
    ),
    "retention": FamilySpec(
        required=("metric", "win", "age", "seg", "stat"),
        optional=("dim",),
        stats={
            "cell_state": _W,
            "cohort_size_base": _N,
            "cohort_size_current": _N,
            "retained_base": _N,
            "retained_current": _N,
            "wilson_low_base": _P2,
            "wilson_high_base": _P2,
            "wilson_low_current": _P2,
            "wilson_high_current": _P2,
            "newcombe_low": _PP,
            "newcombe_high": _PP,
            "interval_level": _P1,
            "definition": _W,
            "segment_sum": _W,
        },
    ),
    "installs": FamilySpec(
        required=("win", "seg", "stat"),
        optional=("dim",),
        stats={
            "base": _N,
            "current": _N,
            "change_pct": _P2,
            "first_day_below_base": _W,
            "days_below_base": _N,
            "installs_onset": _W,
            "first_day_above_base": _W,
            "days_above_base": _N,
        },
    ),
    "contrast": FamilySpec(
        required=("ev", "age", "seg", "stat"),
        optional=(),
        stats={
            "rate_before": _P2,
            "rate_from": _P2,
            "change_pp": _PP,
            "low": _PP,
            "high": _PP,
            "interval_level": _P1,
            "days_each_side": _N,
        },
    ),
    "gate": FamilySpec(
        required=("ev", "stat"),
        optional=(),
        stats={"state": _W, "rival": _W, "unread": _W},
    ),
}


_DECODER = json.JSONDecoder()


def _family(kind: str) -> FamilySpec:
    try:
        return FAMILIES[kind]
    except KeyError:
        raise LocationError(f"unknown kind {kind!r}") from None


def _classes(kind: str, stat: str) -> tuple[EntryClass, ...]:
    try:
        return _family(kind).stats[stat]
    except KeyError:
        raise LocationError(f"{kind} has no statistic {stat!r}") from None


def _position(key: str) -> int:
    try:
        return KEY_ORDER.index(key)
    except ValueError:
        raise LocationError(f"unknown key {key!r}") from None


def _written(key: str, value: str) -> str:
    return f"{key}={json.dumps(value, ensure_ascii=False)}"


def _check(kind: str, keys: Mapping[str, str]) -> None:
    """The rules of the family for the keys of one location, whoever wrote it."""
    spec = _family(kind)
    for key, value in keys.items():
        _position(key)
        if key not in spec.required and key not in spec.optional:
            raise LocationError(f"{kind} takes no key {key!r}")
        if not isinstance(value, str):
            raise LocationError(f"the value of {key!r} is not a JSON string")
    for key in spec.required:
        if key not in keys:
            raise LocationError(f"{kind} needs the key {key!r}")
    _classes(kind, keys["stat"])


def make(kind: str, **keys: str) -> str:
    """Write a location; the keys are written in KEY_ORDER whatever the order of the call."""
    _check(kind, keys)
    return "|".join([kind, *(_written(key, keys[key]) for key in KEY_ORDER if key in keys)])


def parse(text: str) -> Location:
    """Read a location back, decoding each JSON string in place; raises LocationError."""
    kind = text.partition("|")[0]
    keys: dict[str, str] = {}
    last = -1
    end = len(kind)
    while end < len(text):  # text[end] is a "|"
        start = end + 1
        equals = text.find("=", start)
        if equals < 0:
            raise LocationError(f"no = in {text[start:]!r}")
        key = text[start:equals]
        rank = _position(key)
        if key in keys:
            raise LocationError(f"the key {key!r} is repeated")
        if rank < last:
            raise LocationError(f"the key {key!r} is out of order")
        last = rank
        try:
            keys[key], end = _DECODER.raw_decode(text, equals + 1)
        except json.JSONDecodeError:
            raise LocationError(f"the value of {key!r} is not a JSON string") from None
        if end < len(text) and text[end] != "|":
            raise LocationError(f"text after a value in {text!r}")
    _check(kind, keys)
    return Location(kind=kind, keys=keys)


def family_of(location: str) -> str | None:
    """The family of a location, or None for a parsed entry (its location is the file's own)."""
    kind = location.partition("|")[0]
    return kind if kind in FAMILIES else None


def stat_class(kind: str, stat: str, *, rate: bool = False, whole: bool = True) -> EntryClass:
    """The class of a statistic: `rate` picks the rate form, `whole=False` the val form."""
    classes = _classes(kind, stat)
    if len(classes) > 2:  # `parameters` `value`: the class of its Parameter row
        raise LocationError(f"{kind} {stat} has the class of its parameter row")
    if len(classes) == 1:
        return classes[0]
    second = not whole if classes == _COUNT else rate
    return classes[1] if second else classes[0]
