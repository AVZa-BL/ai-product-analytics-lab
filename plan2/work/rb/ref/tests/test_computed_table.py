"""The case ledger: how a result becomes an entry (the text, the value and the unit of each class,
the label), the families in their order, what a failed check or a floor withholds, the values beyond
the top that fold into `(other)`, and the refusal of a family that a later step writes.

The case's own files are the fixture of the first run, and the figures of its entries are typed
here by hand, apart from the code. The small tables of the fold and of the floors are written in
the test.
"""

from collections import Counter
from dataclasses import replace
from fractions import Fraction

import pytest

from analyst_iv_diagnose.computed_table import (
    NOT_YET,
    Computed,
    facts,
    label_of,
    number_fact,
    top_cut,
    withheld_ids,
    words_fact,
)
from analyst_iv_diagnose.decompose import Movement, additive_splits, analyse, movement
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import FAMILY_ORDER, family_of, make, parse
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.periods import build_windows, parse_period
from analyst_iv_diagnose.quality import WITHHOLDS, Check, run_checks
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

M = "Daily active players"


@pytest.fixture(scope="module")
def header_read():
    path = file_set("A")["header"]
    return read_header(path.read_text(), source=path.name, flags={})


@pytest.fixture(scope="module")
def header(header_read):
    return header_read.header


@pytest.fixture(scope="module")
def windows(header):
    return build_windows(header.current, header.base, header.basis)


@pytest.fixture(scope="module")
def case(header, windows):
    path = file_set("A")["breakdown"]
    data = read_breakdown(read_table(path.name, path.read_bytes()), header)
    analysis = analyse(data, windows, header)
    return Computed(
        header=header,
        windows=windows,
        checks=run_checks(header, windows, data),
        movements=(analysis.movement,),
        additive=analysis.additive,
    )


@pytest.fixture(scope="module")
def case_facts(case):
    return facts(case)


@pytest.fixture(scope="module")
def case_ledger(case, header_read):
    return withheld_ledger(case, header_read.facts)


def withheld_ledger(computed, before=()):
    """The ledger of a run: what came before it, then the computed entries, withheld as the failed
    checks and the floors say."""
    ledger = Ledger().extended(before).extended(facts(computed))
    return ledger.withhold(withheld_ids(ledger, computed))


def split(dim, seg, stat):
    return make("split", metric=M, win="W1", dim=dim, seg=seg, stat=stat)


def move(stat):
    return make("movement", metric=M, win="W1", seg="all", stat=stat)


# What a person reads for each class: the class, the result as the code holds it, and the text, the
# value and the unit of the entry. A tie goes up, away from zero, on the decimal text of a float.
NUMBERS = [
    pytest.param("cnt", 12, "12", 12.0, None, id="a-count"),
    pytest.param("val", Fraction(39821, 7), "5688.7", 5688.7, None, id="a-value-to-one-decimal"),
    pytest.param("pct2", Fraction(-3180, 39821), "-7.99", -7.99, "percent", id="a-change"),
    pytest.param("pct1", Fraction(3419, 3180), "107.5", 107.5, "percent", id="a-share"),
    pytest.param("pp", Fraction(-3419, 39821), "-0.085859", -0.085859, "pp", id="a-difference"),
    pytest.param("p4", Fraction(1, 13), "0.0769", 0.0769, None, id="a-p-value"),
    pytest.param("ratio2", Fraction(147, 100), "1.47", 1.47, None, id="a-ratio"),
    pytest.param("day", -4, "-4", -4.0, None, id="a-lag-may-be-negative"),
    pytest.param("val", Fraction(1, 4), "0.3", 0.3, None, id="a-tie-goes-up"),
    pytest.param(
        "val", Fraction(-1, 4), "-0.3", -0.3, None, id="a-negative-tie-goes-away-from-zero"
    ),
    pytest.param(
        "pct2", 0.01005, "1.01", 1.01, "percent", id="a-float-is-read-as-its-decimal-text"
    ),
    pytest.param("pct2", Fraction(-1, 100000), "0.00", 0.0, "percent", id="a-zero-has-no-sign"),
]


@pytest.mark.parametrize(("klass", "result", "text", "value", "unit"), NUMBERS)
def test_a_number_is_written_in_the_text_the_value_and_the_unit_of_its_class(
    klass, result, text, value, unit
):
    fact = number_fact(make("parameters", name="n_min", stat="value"), klass, result)

    # the repr of the value tells -0.0 from 0.0 and 0.3 from 0.30000000000000004
    assert (fact.text, repr(fact.value), fact.unit) == (text, repr(value), unit)


LABELS = [
    pytest.param(
        split("platform", "platform=iOS", "own_change_pct"),
        f"{M}, platform=iOS, current against base, own change pct (percent)",
        id="a-segment",
    ),
    pytest.param(
        split("platform", "all", "residual"),
        f"{M}, current against base, platform, residual (number)",
        id="a-dimension-names-itself-where-the-segment-is-all",
    ),
    pytest.param(
        split("(crossed)", "platform=iOS;country=US", "change"),
        f"{M}, platform=iOS;country=US, current against base, (crossed), change (number)",
        id="a-crossed-cell",
    ),
    pytest.param(
        split("(total)", "platform=iOS", "change"),
        f"{M}, platform=iOS, current against base, (total), change (number)",
        id="a-total-names-itself-whatever-the-segment",
    ),
    pytest.param(
        make("window", win="W0", stat="dates"),
        "base against the window before it, dates",
        id="the-base-window-and-words-with-no-unit",
    ),
    pytest.param(
        make("window", win="W1", stat="length_days"),
        "current against base, length days (number)",
        id="a-count",
    ),
    pytest.param(
        make("parameters", name="share_floor", stat="value"),
        "share_floor, value (percent)",
        id="a-parameter-has-the-class-of-its-row",
    ),
    pytest.param(
        make("relation", metric=M, win="W1", seg="platform=iOS", ev="ev5", stat="lag_start"),
        f"{M}, platform=iOS, current against base, ev5, lag start (days)",
        id="an-event-and-days",
    ),
    pytest.param(
        make("contrast", ev="ev5", age="1", seg="platform=iOS", stat="rate_before"),
        "platform=iOS, D1, ev5, rate before (percent)",
        id="the-age-comes-before-the-event",
    ),
    pytest.param(
        make("funnel", metric="Conversion", win="W1", step="Signup", stat="rate_base"),
        "Conversion, current against base, Signup, rate base (percent)",
        id="a-step",
    ),
    pytest.param(
        make("range", metric=M, win="W1", seg="all", stat="p_min"),
        f"{M}, current against base, p min (number)",
        id="a-p-value",
    ),
    pytest.param(
        make(
            "lifecycle",
            metric="Active players in the window",
            win="W1",
            seg="all",
            stat="quick_ratio",
        ),
        "Active players in the window, current against base, quick ratio (number)",
        id="a-ratio",
    ),
]


@pytest.mark.parametrize(("location", "label"), LABELS)
def test_the_label_lists_the_parts_of_the_location_in_order(windows, location, label):
    assert label_of(location, windows=windows) == label


@pytest.mark.parametrize(
    ("rows", "top", "kept", "cut"),
    [
        pytest.param(list(range(12)), 10, tuple(range(10)), 2, id="two-fall-into-other"),
        pytest.param(list(range(10)), 10, tuple(range(10)), 0, id="exactly-the-top-is-no-cut"),
        pytest.param([1, 2, 3], 10, (1, 2, 3), 0, id="fewer-than-the-top"),
        pytest.param(["d", "a", "c", "b"], 2, ("d", "a"), 2, id="the-rows-are-ranked-already"),
    ],
)
def test_the_top_rows_are_kept_in_their_order_and_the_rest_is_counted(rows, top, kept, cut):
    assert top_cut(rows, top) == (kept, cut)


def test_the_case_ledger_has_its_families_in_order_and_every_location_once(case_facts, windows):
    here = {"parameters", "window", "check", "movement", "split"}  # the families written so far
    families = [family for fact in case_facts if (family := family_of(fact.location)) in here]

    assert families == sorted(families, key=FAMILY_ORDER.index)
    assert Counter(families) == {
        "parameters": 20,
        "window": 10,
        "check": 10,
        "movement": 4,
        "split": 54,
    }
    locations = [fact.location for fact in case_facts]
    assert len(set(locations)) == len(locations)
    for fact in case_facts:
        parse(fact.location)  # every location is inside the grammar
        assert (fact.file, fact.trust) == ("analyst-iv-diagnose", "computed")
        assert fact.label == label_of(fact.location, windows=windows)


CASE_ENTRIES = [
    pytest.param(move("base"), "5688.7", 5688.7, None, id="movement-base"),
    pytest.param(move("current"), "5234.4", 5234.4, None, id="movement-current"),
    pytest.param(move("change"), "-454.3", -454.3, None, id="movement-change"),
    pytest.param(move("change_pct"), "-7.99", -7.99, "percent", id="movement-change-pct"),
    pytest.param(split("platform", "platform=iOS", "base"), "4048.1", 4048.1, None, id="ios-base"),
    pytest.param(
        split("platform", "platform=iOS", "current"), "3559.7", 3559.7, None, id="ios-current"
    ),
    pytest.param(
        split("platform", "platform=iOS", "change"), "-488.4", -488.4, None, id="ios-change"
    ),
    pytest.param(
        split("platform", "platform=iOS", "own_change_pct"),
        "-12.07",
        -12.07,
        "percent",
        id="ios-own",
    ),
    pytest.param(
        split("platform", "platform=iOS", "contribution_pp"),
        "-0.085859",
        -0.085859,
        "pp",
        id="ios-contribution",
    ),
    pytest.param(
        split("platform", "platform=iOS", "share_of_change"),
        "107.5",
        107.5,
        "percent",
        id="ios-share",
    ),
    pytest.param(
        split("platform", "platform=iOS", "share_base"),
        "71.2",
        71.2,
        "percent",
        id="ios-share-base",
    ),
    pytest.param(
        split("platform", "platform=iOS", "share_current"),
        "68.0",
        68.0,
        "percent",
        id="ios-share-current",
    ),
    pytest.param(split("platform", "platform=iOS", "rank"), "1", 1.0, None, id="ios-rank"),
    pytest.param(split("platform", "platform=Android", "rank"), "2", 2.0, None, id="android-rank"),
    pytest.param(split("platform", "all", "residual"), "0.0", 0.0, None, id="the-parts-add-up"),
    pytest.param(split("platform", "all", "cuts"), "0", 0.0, None, id="no-cut-is-written-as-0"),
    pytest.param(split("platform", "all", "shares_withheld"), "no", None, None, id="gross-floor"),
    pytest.param(
        split("(crossed)", "platform=iOS;country=ROW", "change"),
        "-199.4",
        -199.4,
        None,
        id="crossed-change",
    ),
    pytest.param(
        split("(crossed)", "platform=iOS;country=ROW", "own_change_pct"),
        "-12.91",
        -12.91,
        "percent",
        id="crossed-own",
    ),
    pytest.param(
        split("(crossed)", "platform=iOS;country=ROW", "share_of_change"),
        "43.9",
        43.9,
        "percent",
        id="crossed-share",
    ),
    pytest.param(make("check", name="(all)", stat="n_passed"), "3", 3.0, None, id="checks-passed"),
    pytest.param(make("check", name="(all)", stat="n_failed"), "0", 0.0, None, id="checks-failed"),
    pytest.param(
        make("check", name="(all)", stat="n_not_checkable"),
        "4",
        4.0,
        None,
        id="checks-not-checkable",
    ),
]


@pytest.mark.parametrize(("location", "text", "value", "unit"), CASE_ENTRIES)
def test_the_case_entries_hold_the_figures_of_the_case(case_facts, location, text, value, unit):
    got = {fact.location: fact for fact in case_facts}[location]

    assert (got.text, got.value, got.unit) == (text, value, unit)


def test_the_parameters_are_the_registered_rows_in_their_order(case_facts):
    got = [(f.location, f.text) for f in case_facts if family_of(f.location) == "parameters"]

    assert got == [(make("parameters", name=p.name, stat=p.stat), p.text) for p in PARAMETERS]


THE_WEEK = "base 2026-11-16..2026-11-22 (2026-W47); current 2026-11-23..2026-11-29 (2026-W48)"
THE_WEEK_BEFORE = (
    "base 2026-11-09..2026-11-15 (2026-W46); current 2026-11-16..2026-11-22 (2026-W47)"
)
SAME_WEEKDAY = " (a day against the same weekday a week earlier)"
WEEKS = [
    ("W1", "dates", THE_WEEK),
    ("W1", "basis", "week_over_week"),
    ("W1", "length_days", "7"),
    ("W1", "as_of", "2026-12-01"),
    ("W1", "time_zone", "UTC"),
    ("W0", "dates", THE_WEEK_BEFORE),
    ("W0", "basis", "week_over_week"),
    ("W0", "length_days", "7"),
    ("W0", "as_of", "2026-12-01"),
    ("W0", "time_zone", "UTC"),
]
DAYS = [
    ("W1", "dates", f"base 2026-11-22; current 2026-11-29{SAME_WEEKDAY}"),
    ("W1", "basis", f"day_vs_week_earlier{SAME_WEEKDAY}"),
    ("W1", "length_days", "1"),
    ("W1", "as_of", "2026-12-01"),
    ("W1", "data_through", "2026-11-30 06:00"),
    ("W1", "time_zone", "UTC"),
    ("W0", "dates", f"base 2026-11-15; current 2026-11-22{SAME_WEEKDAY}"),
    ("W0", "basis", f"day_vs_week_earlier{SAME_WEEKDAY}"),
    ("W0", "length_days", "1"),
    ("W0", "as_of", "2026-12-01"),
    ("W0", "data_through", "2026-11-30 06:00"),
    ("W0", "time_zone", "UTC"),
]


def window_rows(header, current, base, basis, data_through=None):
    """The `window` entries of a header with these windows, as (window, statistic, text)."""
    header = replace(
        header,
        current=parse_period(current),
        base=parse_period(base),
        basis=basis,
        data_through=data_through,
    )
    windows = build_windows(header.current, header.base, header.basis)
    rows = []
    for fact in facts(Computed(header=header, windows=windows, checks=())):
        if family_of(fact.location) == "window":
            keys = parse(fact.location).keys
            rows.append((keys["win"], keys["stat"], fact.text))
    return rows


@pytest.mark.parametrize(
    ("current", "base", "basis", "data_through", "expected"),
    [
        pytest.param(
            "2026-11-23..2026-11-29",
            "2026-11-16..2026-11-22",
            "week_over_week",
            None,
            WEEKS,
            id="a-week-against-a-week",
        ),
        pytest.param(
            "2026-11-29",
            "2026-11-22",
            "day_vs_week_earlier",
            "2026-11-30 06:00",
            DAYS,
            id="a-day-against-a-week-earlier-with-data-through",
        ),
    ],
)
def test_the_window_entries_say_which_days_each_pair_covers(
    header, current, base, basis, data_through, expected
):
    assert window_rows(header, current, base, basis, data_through) == expected


def test_a_check_entry_reads_passed_or_names_the_reason_and_the_input_that_would_clear_it(
    header, windows
):
    failed = Check(
        name="rows_complete",
        state="failed",
        reason="2026-10-10 has no rows",
        needs="the tables",
        withholds=WITHHOLDS["rows_complete"].families,
        action="fix_tracking",
    )
    unread = Check(
        name="partial_window",
        state="not_checkable",
        reason="data_through is not given",
        needs="data_through in the header",
        withholds=(),
        action=None,
    )
    passed = Check(
        name="window_shape", state="passed", reason="", needs="", withholds=(), action=None
    )

    entries = facts(Computed(header=header, windows=windows, checks=(passed, failed, unread)))

    got = [(f.location, f.text) for f in entries if family_of(f.location) == "check"]
    assert got == [
        (make("check", name="window_shape", stat="state"), "passed"),
        (
            make("check", name="rows_complete", stat="state"),
            "failed: 2026-10-10 has no rows; checkable with: the tables",
        ),
        (
            make("check", name="partial_window", stat="state"),
            "not_checkable: data_through is not given; checkable with: data_through in the header",
        ),
        (make("check", name="(all)", stat="n_passed"), "1"),
        (make("check", name="(all)", stat="n_failed"), "1"),
        (make("check", name="(all)", stat="n_not_checkable"), "1"),
    ]


def test_a_rate_movement_is_in_percent_and_points_and_names_its_age(header, windows):
    rate = Movement(
        metric="D1 retention of installs",
        kind="retention",
        age=1,
        base=Fraction(3, 8),
        current=Fraction(7, 20),
        change=None,
        change_pct=None,
        change_pp=Fraction(-1, 40),
    )

    entries = facts(Computed(header=header, windows=windows, checks=(), movements=(rate,)))

    got = [(f.label, f.text, f.unit) for f in entries if family_of(f.location) == "movement"]
    start = "D1 retention of installs, current against base, D1"
    assert got == [
        (f"{start}, base (percent)", "37.50", "percent"),
        (f"{start}, current (percent)", "35.00", "percent"),
        (f"{start}, change pp (percentage points)", "-0.025000", "pp"),
    ]


E_FAMILIES = (
    "movement",
    "split",
    "funnel",
    "range",
    "relation",
    "candidates",
    "installs",
    "retention",
    "contrast",
)
# One entry of each family that a failed check can reach, for each window, and the entries that
# no check ever withholds.
ONE_EACH = {
    "movement": {"metric": M, "seg": "all", "stat": "base"},
    "split": {"metric": M, "dim": "platform", "seg": "platform=iOS", "stat": "base"},
    "funnel": {"metric": M, "step": "Signup", "stat": "rate_base"},
    "range": {"metric": M, "seg": "all", "stat": "n"},
    "relation": {"metric": M, "seg": "all", "ev": "ev5", "stat": "overlaps"},
    "candidates": {"seg": "all", "stat": "n_in_L"},
    "installs": {"seg": "all", "stat": "base"},
    "retention": {"metric": M, "age": "1", "seg": "all", "stat": "cohort_size_base"},
    "lifecycle": {"metric": "Active players in the window", "seg": "all", "stat": "change"},
}
NEVER = [
    make("check", name="rows_complete", stat="state"),
    make("window", win="W1", stat="dates"),
    make("window", win="W0", stat="dates"),
    make("parameters", name="n_min", stat="value"),
    make("looks", stat="m"),
    make("event", ev="ev5", stat="start"),
    make("coverage", stat="events_listed"),
    make("gate", ev="ev5", stat="state"),
]
EVERYTHING = {(f, win) for f in E_FAMILIES if f != "contrast" for win in ("W1", "W0")} | {
    ("contrast", None)
}  # the contrast has no window, so it goes whole
THE_CURRENT_PAIR = {pair for pair in EVERYTHING if pair[1] != "W0"} | {("lifecycle", "W1")}
LIFECYCLE = {("lifecycle", "W1"), ("lifecycle", "W0")}


def one_of_each(header, windows, checks):
    computed = Computed(header=header, windows=windows, checks=checks)
    entries = [
        words_fact(make(kind, win=win, **keys), "x")
        for kind, keys in ONE_EACH.items()
        for win in ("W1", "W0")
    ]
    entries.append(
        words_fact(make("contrast", ev="ev5", age="1", seg="all", stat="rate_before"), "x")
    )
    entries += [words_fact(location, "x") for location in NEVER]
    ledger = Ledger().extended(entries)
    return ledger, withheld_ids(ledger, computed)


@pytest.mark.parametrize(
    ("name", "withheld"),
    [
        pytest.param("partial_window", THE_CURRENT_PAIR, id="partial-window-the-current-pair-only"),
        pytest.param("rows_complete", EVERYTHING, id="rows-complete-both-pairs"),
        pytest.param("players_tie_out", LIFECYCLE, id="players-tie-out-the-lifecycle"),
    ],
)
def test_a_failed_check_withholds_the_families_and_the_windows_of_its_row(
    header, windows, name, withheld
):
    row = WITHHOLDS[name]
    failed = Check(
        name=name,
        state="failed",
        reason="r",
        needs="n",
        withholds=row.families,
        action=row.action,
    )

    ledger, ids = one_of_each(header, windows, (failed,))

    got = {
        (parse(entry.location).kind, parse(entry.location).keys.get("win"))
        for entry in ledger
        if entry.id in ids
    }
    assert got == withheld


def test_a_share_under_the_floor_is_withheld_and_nothing_else_of_the_case_is(case_ledger):
    withheld = [entry for entry in case_ledger if entry.withheld]

    assert [entry.location for entry in withheld] == [
        split("platform", "platform=Android", "share_of_change"),
        split("(crossed)", "platform=Android;country=ROW", "share_of_change"),
        split("(crossed)", "platform=Android;country=US", "share_of_change"),
    ]
    assert {(entry.text, entry.value, entry.unit) for entry in withheld} == {("", None, None)}


def two_weeks(columns, base, current):
    """A breakdown of the case's two weeks, one period each: a cell is its dimension values joined
    by commas."""
    lines = [f"period,{columns},value"]
    for period, cells in (("2026-W47", base), ("2026-W48", current)):
        lines += [f"{period},{cell},{value}" for cell, value in cells.items()]
    return "\n".join(lines) + "\n"


def computed_of(text, header, windows):
    data = read_breakdown(read_table("breakdown.csv", text.encode()), header)
    return Computed(
        header=header,
        windows=windows,
        checks=(),
        movements=(movement(data, windows, metric=M, aggregation="as_given"),),
        additive=additive_splits(data, windows, aggregation="as_given", top=10),
    )


def by_segment(ledger, dim, stat):
    """The entries of one statistic of the split by `dim`, by segment, in ledger order."""
    found = {}
    for entry in ledger:
        if family_of(entry.location) != "split":
            continue
        keys = parse(entry.location).keys
        if (keys["dim"], keys["stat"]) == (dim, stat):
            found[keys["seg"]] = entry
    return found


def test_the_values_beyond_the_top_are_folded_into_other(header, windows):
    # twelve platforms of 100 that gain 20, 19, ... 9: a net change of 174, so a tenth is 17.4
    cells = [f"p{n:02d},US" for n in range(1, 13)]
    text = two_weeks(
        "platform,country",
        {cell: 100 for cell in cells},
        {cell: 100 + gain for cell, gain in zip(cells, range(20, 8, -1), strict=True)},
    )

    ledger = withheld_ledger(computed_of(text, header, windows))

    ranked = [f"platform=p{n:02d}" for n in range(1, 11)]
    assert list(by_segment(ledger, "platform", "base")) == [*ranked, "platform=(other)"]
    assert list(by_segment(ledger, "platform", "rank")) == ranked  # the rest has no rank
    assert by_segment(ledger, "platform", "cuts")["all"].text == "2"
    assert by_segment(ledger, "country", "cuts")["all"].text == "0"  # one value: nothing falls out
    stats = ("base", "current", "change", "own_change_pct", "contribution_pp", "share_of_change")
    assert {
        stat: by_segment(ledger, "platform", stat)["platform=(other)"].text
        for stat in (*stats, "share_base", "share_current")
    } == {
        "base": "200.0",
        "current": "219.0",
        "change": "19.0",
        "own_change_pct": "9.50",
        "contribution_pp": "0.015833",
        "share_of_change": "10.9",
        "share_base": "16.7",
        "share_current": "15.9",
    }
    # the crossed cells fold the same way and keep their three statistics
    assert {
        stat: by_segment(ledger, "(crossed)", stat)["(other)"].text
        for stat in ("change", "own_change_pct", "share_of_change")
    } == {"change": "19.0", "own_change_pct": "9.50", "share_of_change": "10.9"}
    # a share under a tenth of the net change (17.4) is withheld: 17 and every change below it
    shares = by_segment(ledger, "platform", "share_of_change")
    assert [seg for seg, entry in shares.items() if entry.withheld] == ranked[3:]


@pytest.mark.parametrize(
    ("sign", "rest", "share"),
    [
        pytest.param(1, 10, "10.0", id="a-rise-of-exactly-a-tenth-of-the-net-change"),
        pytest.param(1, 9, "", id="a-rise-under-a-tenth"),
        pytest.param(-1, 10, "10.0", id="a-fall-of-exactly-a-tenth"),
        pytest.param(-1, 9, "", id="a-fall-under-a-tenth"),
    ],
)
def test_one_value_beyond_the_top_is_the_other_row_and_its_share_follows_the_floor(
    header, windows, sign, rest, share
):
    # nine values move by 20, one by -90 the other way and the last by `rest`: the net change is
    # 100 (or 99), so a tenth of it is 10 (or 9.9)
    names = [f"p{n:02d}" for n in range(1, 12)]
    swings = [sign * swing for swing in [20] * 9 + [-90, rest]]
    text = two_weeks(
        "platform",
        {p: 100 for p in names},
        {p: 100 + swing for p, swing in zip(names, swings, strict=True)},
    )

    ledger = withheld_ledger(computed_of(text, header, windows))

    other = by_segment(ledger, "platform", "share_of_change")["platform=(other)"]
    assert by_segment(ledger, "platform", "cuts")["all"].text == "1"
    assert (other.text, other.withheld) == (share, not share)


def test_the_other_row_has_no_own_change_when_its_values_had_no_base(header, windows):
    names = [f"p{n:02d}" for n in range(1, 12)]  # the eleventh value is new in the current week
    text = two_weeks(
        "platform",
        {p: 100 for p in names[:10]},
        {p: 120 for p in names[:10]} | {names[10]: 5},
    )

    ledger = withheld_ledger(computed_of(text, header, windows))

    assert by_segment(ledger, "platform", "base")["platform=(other)"].text == "0.0"
    assert "platform=(other)" not in by_segment(ledger, "platform", "own_change_pct")


TWELVE = [f"p{n:02d}" for n in range(1, 13)]
# The changes of the twelve values in rank order: +210 and -180 make a net change of 30 against a
# gross movement of 390, a tenth of which is 39.
SWINGS = [60, -55, 50, -45, 40, -35, 30, -25, 20, -15, 10, -5]
GROSS_FLOOR_TABLES = [
    # +100 and -95 make a net change of 5 against a gross movement of 195: a tenth of it is 19.5
    pytest.param(
        two_weeks("platform", {"A": 100, "B": 100}, {"A": 200, "B": 5}),
        {"platform=A": "0.500000", "platform=B": "-0.475000"},
        {"platform=A", "platform=B"},
        id="two-values",
    ),
    pytest.param(
        two_weeks(
            "platform",
            {p: 100 for p in TWELVE},
            {p: 100 + swing for p, swing in zip(TWELVE, SWINGS, strict=True)},
        ),
        {"platform=p01": "0.050000", "platform=p02": "-0.045833", "platform=(other)": "0.004167"},
        {f"platform=p{n:02d}" for n in range(1, 11)} | {"platform=(other)"},
        id="twelve-values-so-the-rest-has-no-share-either",
    ),
]


@pytest.mark.parametrize(("text", "contributions", "withheld"), GROSS_FLOOR_TABLES)
def test_the_gross_floor_withholds_every_share_of_the_dimension_and_nothing_else(
    header, windows, text, contributions, withheld
):
    ledger = withheld_ledger(computed_of(text, header, windows))

    shares = by_segment(ledger, "platform", "share_of_change")
    assert {seg for seg, entry in shares.items() if entry.withheld} == withheld
    assert sum(entry.withheld for entry in ledger) == len(withheld)
    assert by_segment(ledger, "platform", "shares_withheld")["all"].text == "yes"
    got = by_segment(ledger, "platform", "contribution_pp")
    assert {seg: got[seg].text for seg in contributions} == contributions


@pytest.mark.parametrize("field", sorted(NOT_YET))
def test_a_family_that_a_later_step_writes_is_refused_by_name(header, windows, field):
    computed = Computed(header=header, windows=windows, checks=(), **{field: (object(),)})

    assert NOT_YET[field] in FAMILY_ORDER  # the family it names is one of the grammar
    with pytest.raises(ValueError, match=f"{field}.*{NOT_YET[field]}"):
        facts(computed)
