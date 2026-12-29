"""The location grammar and the 18 families: keys, statistics and classes.

TABLE is the reference. It is typed by hand, apart from the code, so that an edit of the code's data
alone fails here, and so does a statistic that is added, lost, renamed, moved or given another
class. In a class written `a/b`, `a` is the class of an additive series (or of whole numbers) and
`b` the class of a rate series (or of numbers with a fraction); `parameters.value` takes the class
of its parameter row, so it lists three.
"""

import json

import pytest

from analyst_iv_diagnose.locations import (
    FAMILIES,
    FAMILY_ORDER,
    KEY_ORDER,
    Location,
    LocationError,
    family_of,
    make,
    parse,
    stat_class,
)

# family -> (required keys, optional keys, statistics in the order they are written); the families
# in the order they are emitted: gate is last because it reads the fits of every other family
TABLE = {
    "parameters": ("name stat", "", "value=cnt/val/pct1 list=words"),
    "window": (
        "win stat",
        "",
        "dates=words basis=words length_days=cnt as_of=words data_through=words time_zone=words",
    ),
    "check": ("name stat", "", "state=words n_passed=cnt n_failed=cnt n_not_checkable=cnt"),
    "movement": (
        "metric win seg stat",
        "age",
        "base=val/pct2 current=val/pct2 change=val change_pct=pct2 change_pp=pp",
    ),
    "split": (
        "metric win dim seg stat",
        "age",
        "base=val current=val change=val own_change_pct=pct2 contribution_pp=pp "
        "share_of_change=pct1 residual=val cuts=cnt "
        "shares_withheld=words numerator_base=cnt/val numerator_current=cnt/val "
        "denominator_base=cnt/val denominator_current=cnt/val denominator_change=cnt/val "
        "denominator_change_pct=pct2 rate_base=pct2 rate_current=pct2 rate_change_pp=pp "
        "rate_term_pp=pp share_base=pct1 share_current=pct1 rank=cnt "
        "rate_effect_pp=pp mix_effect_pp=pp reversal=words entry_exit=words "
        "numerator_effect_pp=pp denominator_effect_pp=pp",
    ),
    "funnel": (
        "metric win step stat",
        "",
        "rate_base=pct2 rate_current=pct2 contribution_pp=pp",
    ),
    "range": (
        "metric win seg stat",
        "age",
        "current=pct2/pp n=cnt p_min=p4 five_percent_n=cnt median=pct2/pp min=pct2/pp "
        "max=pct2/pp position=words onset=words onset_days=cnt",
    ),
    "looks": ("stat", "", "m=cnt k=cnt m_series=cnt m_intervals=cnt m_contrasts=cnt"),
    "premise": (
        "stat",
        "metric",
        "size_brief=words size_agrees=words direction_agrees=words cause_text=words "
        "cause_event=words other_metric_text=words other_metric_agrees=words",
    ),
    "event": ("ev stat", "", "description=words start=words end=words rollout_share=words"),
    "relation": (
        "metric win seg ev stat",
        "",
        "onset_series=words onset=words lag_start=day lag_end=day in_window=words "
        "scope_share=pct1 scope_share_base=pct1 scope_moved=words overlaps=cnt "
        "overlaps_in_scope=cnt installs_lag=day",
    ),
    "candidates": (
        "win seg stat",
        "",
        "n_in_L=cnt n_window_scope=cnt n_on_onset_day=cnt n_days_at_least=cnt n_days_checked=cnt",
    ),
    "coverage": ("stat", "", "events_listed=cnt first_date=words last_date=words caveat=words"),
    "lifecycle": (
        "metric win seg stat",
        "",
        "active_before=cnt active_after=cnt change=cnt new=cnt new_previous=cnt "
        "new_vs_previous=cnt retained=cnt retained_previous=cnt retained_vs_previous=cnt "
        "resurrected=cnt resurrected_previous=cnt resurrected_vs_previous=cnt churned=cnt "
        "churned_previous=cnt churned_vs_previous=cnt new_change_pct=pct2 quick_ratio=ratio2 "
        "quick_ratio_previous=ratio2 identities=words",
    ),
    "retention": (
        "metric win age seg stat",
        "dim",
        "cell_state=words cohort_size_base=cnt cohort_size_current=cnt retained_base=cnt "
        "retained_current=cnt wilson_low_base=pct2 wilson_high_base=pct2 wilson_low_current=pct2 "
        "wilson_high_current=pct2 newcombe_low=pp newcombe_high=pp interval_level=pct1 "
        "definition=words segment_sum=words",
    ),
    "installs": (
        "win seg stat",
        "dim",
        "base=cnt current=cnt change_pct=pct2 first_day_below_base=words days_below_base=cnt "
        "installs_onset=words first_day_above_base=words days_above_base=cnt",
    ),
    "contrast": (
        "ev age seg stat",
        "",
        "rate_before=pct2 rate_from=pct2 change_pp=pp low=pp high=pp interval_level=pct1 "
        "days_each_side=cnt",
    ),
    "gate": ("ev stat", "", "state=words rival=words unread=words"),
}
# (family, statistic, classes), one row for each statistic name
STATISTICS = [
    (family, stat, tuple(classes.split("/")))
    for family, (_, _, stats) in TABLE.items()
    for stat, classes in (pair.split("=") for pair in stats.split())
]

# names that break a writer that escapes too little (a backslash, a line break), a reader that
# splits on `|` or ends a value at the first quote that a `|` follows, and a writer that drops an
# empty value
AWKWARD = {
    "backslash": "a\\b",
    "line break": "a\r\nb",
    "pipe, equals sign and quotes that look like the rest of a location": 'x"|stat="y',
    "empty": "",
}


def raw(kind, pairs):
    """A location as a producer that does not use `make` would write it: nothing is checked."""
    return "|".join([kind, *(f"{key}={json.dumps(value)}" for key, value in pairs)])


def test_the_keys_and_the_families_come_in_the_fixed_orders():
    assert KEY_ORDER == ("metric", "win", "dim", "seg", "ev", "age", "step", "name", "stat")
    assert FAMILY_ORDER == tuple(TABLE)
    assert tuple(FAMILIES) == FAMILY_ORDER
    assert len(STATISTICS) == 145  # the number of statistic names, to check the typing above


@pytest.mark.parametrize("family", TABLE)
def test_a_family_has_its_keys_and_statistics_and_needs_its_required_keys(family):
    required, optional, stats = (part.split() for part in TABLE[family])
    spec = FAMILIES[family]
    assert set(spec.required) == set(required)
    assert set(spec.optional) == set(optional)
    assert list(spec.stats) == [pair.split("=")[0] for pair in stats]

    keys = {key: "x" for key in required} | {"stat": stats[0].split("=")[0]}
    text = make(family, **keys)
    assert family_of(text) == family
    assert parse(text) == Location(kind=family, keys=keys)
    with_optional = keys | {key: "y" for key in optional}
    parsed = parse(make(family, **with_optional))
    assert parsed.keys == with_optional
    assert list(parsed.keys) == [key for key in KEY_ORDER if key in with_optional]
    for missing in required:
        short = {key: value for key, value in keys.items() if key != missing}
        with pytest.raises(LocationError, match="needs"):
            make(family, **short)
        with pytest.raises(LocationError, match="needs"):
            parse(raw(family, [(key, short[key]) for key in KEY_ORDER if key in short]))


@pytest.mark.parametrize(
    ("family", "stat", "classes"), STATISTICS, ids=[f"{f}.{s}" for f, s, _ in STATISTICS]
)
def test_a_statistic_has_the_class_of_the_table(family, stat, classes):
    if len(classes) == 3:  # the class of a parameter's value is the class of its row
        assert FAMILIES[family].stats[stat] == classes
        with pytest.raises(LocationError, match="parameter"):
            stat_class(family, stat)
        return
    by_count = classes == ("cnt", "val")  # picked by `whole`, any other pair by `rate`
    picks = {"whole": False} if by_count else {"rate": True}
    ignored = {"rate": True} if by_count else {"whole": False}
    assert stat_class(family, stat) == classes[0]
    assert stat_class(family, stat, **ignored) == classes[0]
    assert stat_class(family, stat, **picks) == classes[-1]


def test_a_location_is_written_with_its_keys_in_the_fixed_order_and_non_ascii_as_written():
    keys = {"stat": "change", "seg": "city=Zürich", "dim": "city", "win": "W1", "metric": "Players"}
    text = make("split", **keys)
    assert text == 'split|metric="Players"|win="W1"|dim="city"|seg="city=Zürich"|stat="change"'
    assert parse(text) == Location(kind="split", keys=keys)


@pytest.mark.parametrize("name", list(AWKWARD.values()), ids=list(AWKWARD))
def test_a_name_with_awkward_characters_survives_the_round_trip(name):
    keys = {"metric": name, "win": "W1", "seg": name, "ev": name, "stat": "onset"}
    text = make("relation", **keys)
    assert "\n" not in text and "\r" not in text
    assert parse(text) == Location(kind="relation", keys=keys)
    assert make("relation", **parse(text).keys) == text


@pytest.mark.parametrize(
    ("reason", "kind", "pairs"),
    [
        ("unknown kind", "bogus", [("stat", "x")]),
        ("unknown key", "window", [("win", "W1"), ("week", "1"), ("stat", "dates")]),
        ("takes no key", "looks", [("metric", "m"), ("stat", "m")]),
        ("no statistic", "window", [("win", "W1"), ("stat", "bogus")]),
        ("JSON string", "window", [("win", 1), ("stat", "dates")]),
    ],
)
def test_a_location_outside_the_grammar_is_refused_by_make_and_by_parse(reason, kind, pairs):
    with pytest.raises(LocationError, match=reason):
        make(kind, **dict(pairs))
    with pytest.raises(LocationError, match=reason):
        parse(raw(kind, pairs))


@pytest.mark.parametrize(
    ("reason", "text"),
    [
        ("out of order", 'window|stat="dates"|win="W1"'),
        ("repeated", 'window|win="W1"|win="W0"|stat="dates"'),
        ("JSON string", 'window|win="W\n1"|stat="dates"'),
        ("after a value", 'window|win="W1"x|stat="dates"'),
        ("no =", 'window|win="W1"|stat="dates"|'),
    ],
)
def test_a_location_that_is_not_written_as_the_grammar_says_is_refused_by_parse(reason, text):
    with pytest.raises(LocationError, match=reason):
        parse(text)


@pytest.mark.parametrize("location", ["window_data.csv, row 2", 'bogus|stat="x"'])
def test_a_location_that_is_no_family_belongs_to_none(location):
    assert family_of(location) is None
