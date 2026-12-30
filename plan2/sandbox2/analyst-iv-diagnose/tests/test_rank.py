"""The usual range of a series: where its change stands among the earlier changes, the onset of the
move, the looks, and what the report prints of them.

The rank is tried on changes written as exact fractions, and `series_range` on series of whole weeks
built by hand over the case's windows, so that every expected figure is worked out by hand and
typed here. The case's own files then give the entries, the blockers and the printed lines, typed
from a sum of the table that does not use the code. A day pair, a table of a rate written here, a
ratio table and a funnel table whose days weigh differently, the case cut to two weeks and the case
with a day missing show what the other kinds of table give. Nothing needs a network, a key or a
model.
"""

from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction

import pytest

from analyst_iv_diagnose.computed_table import facts
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.gates import RangeView, compute_gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.periods import DateRange, build_windows
from analyst_iv_diagnose.rank import (
    Looks,
    OnsetResult,
    count_looks,
    rank_changes,
    reachable_n,
    series_range,
)
from analyst_iv_diagnose.readers.changelog import Event, Scope
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.tables import looks_line, onset_lines, range_table
from tests.case_data import DAY_PAIR_FLAGS, edited, file_set

F = Fraction
METRIC = "Daily active players"
LAST = date(2026, 11, 29)
MONDAY = date(2026, 11, 23)  # the current window's first day
WINDOWS = build_windows(
    DateRange(first=MONDAY, last=LAST),
    DateRange(first=date(2026, 11, 16), last=date(2026, 11, 22)),
    "week_over_week",
)
DAY_PAIR = build_windows(
    DateRange(first=LAST, last=LAST),
    DateRange(first=date(2026, 11, 22), last=date(2026, 11, 22)),
    "day_vs_week_earlier",
)
FALLING = (90, 100, 100, 110, 100, 100, 100)  # the level of each week, the current week first
RISING = (110, 100, 100, 90, 100, 100, 100)
# Six weeks of a rate, the current week first, as (weekdays, weekend) and the denominators the same
# way: the weekend days weigh 750, 250, 100, 250, 750 and 100 where a weekday weighs 100. The
# current week's pooled rate is 19/400; its seven daily rates averaged with no weights give 2/25.
UNEVEN_RATES = (
    (F(1, 10), F(3, 100)),
    (F(1, 10), F(17, 100)),
    (F(1, 10), F(1, 10)),
    (F(1, 10), F(3, 100)),
    (F(1, 10), F(1, 10)),
    (F(1, 10), F(17, 100)),
)
UNEVEN_OVER = ((100, 750), (100, 250), (100, 100), (100, 250), (100, 750), (100, 100))
RANGE_BLOCKERS = (
    "history_short",
    "five_percent_unreachable",
    "base_window_unusual",
    "no_change_log",
)


def ask(files, **flags):
    """The request for the files of a set that the command reads so far."""
    return DiagnoseRequest(
        paths={r: p for r, p in files.items() if r in ("header", "brief", "breakdown")},
        current=flags.get("current"),
        base=flags.get("base"),
        no_model=True,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )


def weeks(*levels):
    """Whole weeks of daily values, the current window's week first: every day of a week holds the
    level of the week, or, for a week given as a pair, the weekdays the first and the Saturday and
    the Sunday the second, so that a window's value and its change are worked out by hand."""
    days = {}
    for back, level in enumerate(levels):
        weekday, weekend = level if isinstance(level, tuple) else (level, level)
        for day in range(7):  # from the Sunday that ends the week back to its Monday
            days[LAST - timedelta(days=7 * back + day)] = F(weekend if day < 2 else weekday)
    return days


def onset_result(onset, onset_days, days_checked=14):
    return OnsetResult(onset=onset, onset_days=onset_days, days_checked=days_checked)


def by_series(entries, family="range"):
    """The text and unit of the entries of a family, by statistic, for each (window, segment) in
    the order they were written."""
    by = {}
    for e in entries:
        if family_of(e.location) == family:
            keys = parse(e.location).keys
            by.setdefault((keys.get("win"), keys.get("seg")), {})[keys["stat"]] = (e.text, e.unit)
    return by


def section(markdown, title):
    lines = markdown.splitlines()
    start = lines.index(f"## {title}") + 2  # the heading and the blank line under it
    end = next((n for n in range(start, len(lines)) if lines[n].startswith("## ")), len(lines))
    return lines[start : end - 1]  # without the blank line that ends the section


def without(*prefixes):
    """An edit that removes the lines of a file that start with one of these."""
    return lambda text: "".join(
        line for line in text.splitlines(keepends=True) if not line.startswith(prefixes)
    )


# ----------------------------------------------------------------------------- the arithmetic


@pytest.mark.parametrize("n", [2, 4, 19])
def test_the_smallest_p_is_one_over_the_changes_counted(n):
    rank = rank_changes(F(1), (F(0),) * n)

    assert (rank.n, rank.p_min, rank.five_percent_n) == (n, F(1, n + 1), 19)


@pytest.mark.parametrize(
    ("args", "n"),
    [
        pytest.param((60,), 1199, id="sixty-looks"),
        pytest.param((1, F(1, 10)), 9, id="a-level-of-ten-percent"),
    ],
)
def test_the_history_that_m_looks_need_to_reach_a_level(args, n):
    assert reachable_n(*args) == n


@pytest.mark.parametrize(
    ("current", "earlier", "options", "expected"),
    [
        pytest.param(
            F(-3, 10),
            (F(1, 10), F(0), F(-1, 10), F(2, 10)),
            {},
            ("beyond_all", F(0), F(-1, 10), F(2, 10)),
            id="beyond-all-below",
        ),
        pytest.param(
            F(3, 10),
            (F(1, 10), F(0), F(-1, 10), F(-2, 10)),
            {},
            ("beyond_all", F(0), F(-2, 10), F(1, 10)),
            id="beyond-all-above",
        ),
        pytest.param(
            F(2, 10),
            (F(1, 10), F(0), F(-1, 10), F(2, 10)),
            {},
            ("within", F(1, 10), F(-1, 10), F(2, 10)),
            id="at-the-top-of-the-range",
        ),
        pytest.param(
            F(-1, 10),
            (F(1, 10), F(0), F(-1, 10), F(2, 10)),
            {},
            ("within", F(0), F(-1, 10), F(2, 10)),
            id="at-the-bottom-of-the-range",
        ),
        pytest.param(
            F(3),
            (F(-10), F(0), F(1), F(2)),
            {},
            ("edge", F(1), F(-10), F(2)),
            id="edge-nearer-the-median-than-the-farthest",
        ),
        pytest.param(
            F(-1, 10),
            (F(1), F(11, 10), F(9, 10), F(6, 5)),
            {},
            ("beyond_all", F(1), F(9, 10), F(6, 5)),
            id="distance-is-from-the-median-not-from-zero",
        ),
        pytest.param(
            F(100),
            (F(0), F(1), F(2)),
            {},
            ("cannot_be_judged", F(3, 2), F(0), F(2)),
            id="below-n-min",
        ),
        pytest.param(
            F(100),
            (F(0), F(1), F(2)),
            {"n_min": 3},
            ("beyond_all", F(3, 2), F(0), F(2)),
            id="n-min-is-a-parameter",
        ),
    ],
)
def test_the_rank_of_a_change_among_the_earlier_ones(current, earlier, options, expected):
    rank = rank_changes(current, earlier, **options)

    assert (rank.position, rank.median, rank.low, rank.high) == expected
    assert (rank.current, rank.n) == (current, len(earlier))


@pytest.mark.parametrize(
    ("series", "intervals", "contrasts", "expected"),
    [
        pytest.param(
            (True, False, True, False),
            (True, False, False),
            (),
            (7, 3, 4, 3, 0),
            id="with-a-retention-table",
        ),
        pytest.param(
            (True, False, True, False, True),
            (True, False, False),
            (False, True),
            (10, 5, 5, 3, 2),
            id="with-the-contrasts-of-two-events",
        ),
    ],
)
def test_the_looks_of_a_run(series, intervals, contrasts, expected):
    m, k, m_series, m_intervals, m_contrasts = expected

    assert count_looks(series, intervals, contrasts) == Looks(
        m=m, k=k, m_series=m_series, m_intervals=m_intervals, m_contrasts=m_contrasts
    )


# ----------------------------------------------------------------------------- one series


@pytest.mark.parametrize(
    ("kind", "levels", "win", "options", "expected", "onset"),
    [
        pytest.param(
            "additive",
            FALLING,
            "W1",
            {},
            (F(-1, 10), 5, F(0), F(-1, 11), F(1, 10), "edge"),
            onset_result(MONDAY, 7),
            id="a-fall-on-the-edge",
        ),
        pytest.param(
            "additive",
            FALLING,
            "W0",
            {},
            (F(0), 4, F(0), F(-1, 11), F(1, 10), "within"),
            None,
            id="the-base-window-has-no-onset",
        ),
        pytest.param(
            "additive",
            RISING,
            "W1",
            {"age": 1},
            (F(1, 10), 5, F(0), F(-1, 10), F(1, 9), "within"),
            onset_result(MONDAY, 7),
            id="a-rise-is-searched-as-a-rise",
        ),
        pytest.param(
            "rate",
            (F(1, 10), 0, 0, F(1, 20), 0, 0, 0),
            "W1",
            {},
            (F(1, 10), 5, F(0), F(-1, 20), F(1, 20), "beyond_all"),
            onset_result(MONDAY, 7),
            id="a-rate-from-nothing-is-a-change",
        ),
        pytest.param(
            "rate",
            (F(27, 100), F(30, 100), F(30, 100), F(31, 100), F(30, 100), F(30, 100), F(30, 100)),
            "W1",
            {"windows": DAY_PAIR, "with_onset": False},
            (F(-3, 100), 5, F(0), F(-1, 100), F(1, 100), "beyond_all"),
            None,
            id="a-rate-over-windows-of-one-day",
        ),
        pytest.param(
            "rate",
            UNEVEN_RATES,
            "W1",
            {"denominators": weeks(*UNEVEN_OVER), "with_onset": False},
            (F(-7, 80), 4, F(-1, 50), F(-7, 200), F(7, 200), "beyond_all"),
            None,
            id="a-rate-weighs-each-day-by-its-denominator",
        ),
        pytest.param(
            "additive",
            (0, 100, 100, 110, 100, 100, 100),
            "W1",
            {},
            (F(-1), 5, F(0), F(-1, 11), F(1, 10), "beyond_all"),
            onset_result(MONDAY, 7),
            id="a-current-window-of-nothing",
        ),
        pytest.param(
            "additive",
            FALLING[:4],
            "W1",
            {},
            (F(-1, 10), 2, F(-1, 11), F(-1, 11), F(0), "cannot_be_judged"),
            onset_result("none", None, 0),
            id="a-short-history-has-no-onset",
        ),
        pytest.param(
            "additive",
            (90, 100, 100, 0, 100, 100, 100),
            "W1",
            {},
            (F(-1, 10), 4, F(0), F(-1), F(0), "within"),
            onset_result("none", None),
            id="a-change-from-nothing-is-left-out",
        ),
    ],
)
def test_a_series_ranked_over_a_pair_of_windows(kind, levels, win, options, expected, onset):
    options = dict(options)
    windows = options.pop("windows", WINDOWS)
    daily = weeks(*levels)
    if kind == "rate":  # every day over 100 unless the row says what its days weigh
        options.setdefault("denominators", {day: F(100) for day in daily})

    ranged = series_range(METRIC, win, "all", kind, daily, windows, **options)

    rank = ranged.rank
    assert (rank.current, rank.n, rank.median, rank.low, rank.high, rank.position) == expected
    assert ranged.onset == onset
    assert (ranged.metric, ranged.win, ranged.seg) == (METRIC, win, "all")
    assert ranged.age == options.get("age")


def test_the_history_of_a_series_stops_at_a_window_with_a_day_missing():
    daily = weeks(*FALLING)
    del daily[date(2026, 10, 28)]  # a day of the fifth window back, 2026-10-26..2026-11-01

    rank = series_range(METRIC, "W1", "all", "additive", daily, WINDOWS).rank

    assert (rank.n, rank.position) == (2, "cannot_be_judged")


@pytest.mark.parametrize(
    ("kind", "levels", "options", "message"),
    [
        pytest.param(
            "additive",
            (90, 0, 100, 100, 100, 100),
            {},
            "the older not 0",
            id="a-base-window-of-nothing",
        ),
        pytest.param(
            "rate",
            (F(1, 10),) * 6,
            {},
            "needs its daily denominators",
            id="a-rate-with-no-denominators",
        ),
        pytest.param(
            "rate",
            (F(1, 10),) * 6,
            {"denominators": weeks(*[100] * 5)},  # the oldest of the six weeks has none
            "no denominator on 2026-10-19",
            id="a-rate-with-a-week-over-nothing",
        ),
    ],
)
def test_a_change_that_cannot_be_taken_is_refused(kind, levels, options, message):
    with pytest.raises(ValueError, match=message):
        series_range(METRIC, "W1", "all", kind, weeks(*levels), WINDOWS, **options)


# ----------------------------------------------------------------------------- the case

CASE_TOTAL = {
    ("W1", "all"): {
        "current": ("-7.99", "percent"),
        "n": ("12", None),
        "p_min": ("0.0769", None),
        "five_percent_n": ("19", None),
        "median": ("0.49", "percent"),
        "min": ("-1.95", "percent"),
        "max": ("2.36", "percent"),
        "position": ("beyond_all", None),
        "onset": ("2026-11-25", None),
        "onset_days": ("5", None),
    },
    ("W0", "all"): {
        "current": ("0.14", "percent"),
        "n": ("11", None),
        "p_min": ("0.0833", None),
        "five_percent_n": ("19", None),
        "median": ("0.86", "percent"),
        "min": ("-1.95", "percent"),
        "max": ("2.36", "percent"),
        "position": ("within", None),
    },
}
CASE_SCOPES = {
    ("W1", "platform=iOS"): {
        "current": ("-12.07", "percent"),
        "n": ("12", None),
        "p_min": ("0.0769", None),
        "five_percent_n": ("19", None),
        "median": ("0.58", "percent"),
        "min": ("-1.67", "percent"),
        "max": ("3.19", "percent"),
        "position": ("beyond_all", None),
        "onset": ("2026-11-23", None),
        "onset_days": ("7", None),
    },
    ("W1", "platform=Android"): {
        "current": ("2.08", "percent"),
        "n": ("12", None),
        "p_min": ("0.0769", None),
        "five_percent_n": ("19", None),
        "median": ("0.30", "percent"),
        "min": ("-3.47", "percent"),
        "max": ("4.31", "percent"),
        "position": ("within", None),
        "onset": ("none", None),
    },
}


def looks_of(m, k, m_series):
    counts = {"m": m, "k": k, "m_series": m_series, "m_intervals": 0, "m_contrasts": 0}
    return {(None, None): {stat: (str(count), None) for stat, count in counts.items()}}


@pytest.fixture(scope="module")
def case():
    """The case through the steps of the command: the diagnosis that the report prints."""
    return run_diagnosis(ask(file_set("A"))).diagnosis


def test_the_case_is_beyond_all_earlier_changes_and_its_base_window_is_not(case):
    ledger = case.ledger

    assert list(by_series(ledger).items()) == list(CASE_TOTAL.items())
    assert by_series(ledger, "looks") == looks_of(2, 1, 2)  # the command has no log yet
    # the ids of the other families stay where they were: the range follows the splits
    assert list(dict.fromkeys(family_of(e.location) for e in ledger)) == [
        None,
        "parameters",
        "window",
        "check",
        "movement",
        "split",
        "range",
        "looks",
    ]


def test_scopes_given_by_hand_add_their_series_and_the_looks_that_they_make(case):
    computed = case.computed
    scopes = tuple(
        series_range(METRIC, "W1", seg, "additive", computed.daily[seg], computed.windows)
        for seg in ("platform=iOS", "platform=Android")
    )

    written = facts(replace(computed, ranges=scopes))

    assert list(by_series(written).items()) == list((CASE_TOTAL | CASE_SCOPES).items())
    assert by_series(written, "looks") == looks_of(4, 2, 4)
    ledger = Ledger().extended(written)
    assert onset_lines(ledger)[:3] == [
        "- onset of the total: 2026-11-25; onset days: 5",
        "- onset of iOS: 2026-11-23; onset days: 7",
        "- onset of Android: none",
    ]
    assert looks_line(ledger) == ["2 of 4 looks exceeded"]
    # a scope's own range is not the headline's: the blockers read the total's alone
    gates = compute_gates(ledger, header=case.header, events=(), has_brief=False)
    assert [b.text for b in gates.blockers if b.code in RANGE_BLOCKERS] == [five(12), NO_LOG]


@pytest.mark.parametrize(
    ("seg", "least", "greatest"),
    [
        pytest.param("country=US", "-2.40", "4.28", id="US"),
        pytest.param("country=ROW", "-1.50", "4.04", id="ROW"),
    ],
)
def test_the_earlier_changes_of_a_country_run_from_the_least_to_the_greatest(
    case, seg, least, greatest
):
    """The twelve weekly changes of each country, as percents of the week before at two decimals:
    counted from the case's weekly sums apart from the code, as CASE_SCOPES has the platforms'."""
    computed = case.computed

    rank = series_range(METRIC, "W1", seg, "additive", computed.daily[seg], computed.windows).rank

    assert (f"{float(rank.low) * 100:.2f}", f"{float(rank.high) * 100:.2f}") == (least, greatest)


def test_a_change_on_the_edge_is_not_a_look_that_exceeded(case):
    windows = case.computed.windows
    edge = series_range(METRIC, "W1", "platform=Edge", "additive", weeks(*FALLING), windows)

    written = facts(replace(case.computed, ranges=(edge,)))

    assert edge.rank.position == "edge"
    assert by_series(written, "looks") == looks_of(3, 1, 3)


def test_the_case_prints_the_blockers_of_its_range(case):
    lines = render_markdown(case).splitlines()

    assert (
        "- five_percent_unreachable: a 5% level needs 19 earlier changes and there are 12."
        " Clears with: 19 earlier changes."
    ) in lines
    assert (
        "- no_change_log: no change log was given and the headline is beyond all earlier changes."
        " Clears with: `--changelog`."
    ) in lines
    assert not [line for line in lines if line.startswith(("- history_short", "- base_window_un"))]
    assert case.gates.range == RangeView(
        position="beyond_all",
        n=12,
        p_min=F("0.0769"),
        base_position="within",
        base_window_unusual=False,
    )


def with_range(ledger, texts):
    """The ledger with the text of some entries of the total's range replaced, by window and
    statistic: a variant of the case's, as the verifier's fixtures edit it."""
    changed = {
        make("range", metric=METRIC, win=win, seg="all", stat=stat): text
        for (win, stat), text in texts.items()
    }
    return Ledger(replace(e, text=changed.get(e.location, e.text)) for e in ledger)


def short(n):
    return f"the headline has {n} earlier changes; fewer than 4 cannot be judged: history too short"


def five(n):
    return f"a 5% level needs 19 earlier changes and there are {n}"


def unusual(n):
    return f"the base window is beyond all {n} earlier changes of its own"


NO_LOG = "no change log was given and the headline is beyond all earlier changes"
LOGGED = Event(
    id="ev1",
    start=date(2026, 11, 19),
    end=date(2026, 11, 19),
    end_given=False,
    kind="release",
    scope=Scope(pairs=()),
    rollout_share=None,
    text="App 3.4: a release",
    name="App 3.4",
)


@pytest.mark.parametrize(
    ("texts", "events", "expected"),
    [
        pytest.param(
            {("W1", "n"): "3", ("W1", "position"): "cannot_be_judged"},
            (),
            [short(3), five(3)],
            id="three-changes",
        ),
        pytest.param({("W1", "n"): "4"}, (), [five(4), NO_LOG], id="n-min-changes"),
        pytest.param({("W1", "n"): "18"}, (), [five(18), NO_LOG], id="one-short-of-five-percent"),
        pytest.param({("W1", "n"): "19"}, (), [NO_LOG], id="five-percent-is-reachable"),
        pytest.param(
            {("W0", "position"): "beyond_all"},
            (),
            [five(12), unusual(11), NO_LOG],
            id="an-unusual-base-window",
        ),
        pytest.param(
            {("W0", "position"): "edge"},
            (),
            [five(12), NO_LOG],
            id="a-base-window-on-the-edge",
        ),
        pytest.param({("W1", "position"): "edge"}, (), [five(12)], id="a-change-on-the-edge"),
        pytest.param({}, (LOGGED,), [five(12)], id="a-log-is-given"),
    ],
)
def test_the_four_blockers_of_the_range(case, texts, events, expected):
    ledger = with_range(case.ledger, texts)

    gates = compute_gates(ledger, header=case.header, events=events, has_brief=False)

    assert [b.text for b in gates.blockers if b.code in RANGE_BLOCKERS] == expected


# ----------------------------------------------------------------------------- what is printed

TABLE = [
    "| metric | series | window | change % | earlier changes | smallest p | median % | min % |"
    " max % | position |",
    "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    "| Daily active players | all | current against base | -7.99 | 12 | 0.0769 | 0.49 | -1.95 |"
    " 2.36 | beyond_all |",
    "| Daily active players | all | base against the window before it | 0.14 | 11 | 0.0833 |"
    " 0.86 | -1.95 | 2.36 | within |",
]
NOTE = (
    "The median is that of all the changes, the current one included; min and max are those of"
    " the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check"
    " can give for exchangeable changes: it is not a false-alarm rate."
)
ONSET_RATES = [
    "In series with no change at all (98 days of independent daily values with 3% noise, or of a"
    " level that walks 1% a day under the same noise; 1,000,000 series each) an onset exists in"
    " the shares below, the first of each pair for independent values and the second for the"
    " walking level:",
    "- a fall fixed in advance: 20.0% and 23.8%",
    "- a series of a change-log scope, in the direction of its change: 26.3% and 37.7%",
    "- a change beyond all 12 earlier changes: 38.7% and 62.1% (not located 0.00% and 0.16%,"
    " onset_days above 7 in 0.01% and 6.69%), more with more earlier changes"
    " (34% and 45% with 4, 41% and 72% with 25, 44% and 78% with 51); this run has 12",
]


def test_the_report_prints_the_usual_range_between_what_moved_and_where(case):
    markdown = render_markdown(case)

    assert [line for line in markdown.splitlines() if line.startswith("## ")] == [
        "## Inputs",
        "## Mapping",
        "## Data checks",
        "## Parameters",
        "## What moved",
        "## Outside the usual range?",
        "## Where",
        "## Not shown",
        "## Provenance",
    ]
    assert section(markdown, "Outside the usual range?") == [
        *TABLE,
        "",
        NOTE,
        "",
        "- onset of the total: 2026-11-25; onset days: 5",
        "",
        *ONSET_RATES,
        "",
        "An onset is a timing aid, never a test.",
        "",
        "1 of 2 looks exceeded",
    ]


# ----------------------------------------------------------------------------- other tables


def test_a_day_pair_is_ranked_among_the_earlier_days_and_has_no_onset():
    diagnosis = run_diagnosis(ask(file_set("day_pair"), **DAY_PAIR_FLAGS)).diagnosis

    # the Sundays of the case, the last day of each of its weeks; no onset is looked for
    assert by_series(diagnosis.ledger)[("W1", "all")] == {
        "current": ("-13.27", "percent"),
        "n": ("12", None),
        "p_min": ("0.0769", None),
        "five_percent_n": ("19", None),
        "median": ("1.01", "percent"),
        "min": ("-4.27", "percent"),
        "max": ("3.89", "percent"),
        "position": ("beyond_all", None),
    }
    # no onset, so no block for it: the note and the looks line are one blank line apart
    assert section(render_markdown(diagnosis), "Outside the usual range?")[-3:] == [
        NOTE,
        "",
        "1 of 2 looks exceeded",
    ]


def test_a_day_missing_from_the_history_withholds_the_range_and_stops_nothing(tmp_path):
    files = edited(file_set("A"), "breakdown", without("2026-10-10,"), tmp_path)

    prepared = prepare(ask(files))

    ranges = [e for e in prepared.ledger if family_of(e.location) == "range"]
    assert ranges and all(e.withheld for e in ranges)
    assert all(
        cell.startswith("withheld (check failed: missing or duplicate rows)")
        for line in range_table(prepared.ledger)[2:4]
        for cell in line.split(" | ")[3:]
    )
    assert onset_lines(prepared.ledger) == []
    codes = [blocker.code for blocker in prepared.gates.blockers]
    assert "check_failed" in codes and not set(RANGE_BLOCKERS) & set(codes)


def test_a_day_missing_from_the_base_window_leaves_no_range(tmp_path):
    files = edited(file_set("A"), "breakdown", without("2026-11-20,"), tmp_path)

    prepared = prepare(ask(files))

    assert not [e for e in prepared.ledger if family_of(e.location) in ("range", "looks")]
    assert [range_table(prepared.ledger), onset_lines(prepared.ledger)] == [[], []]
    assert looks_line(prepared.ledger) == []
    assert not set(RANGE_BLOCKERS) & {blocker.code for blocker in prepared.gates.blockers}


def test_a_table_of_weeks_has_no_daily_series_and_so_no_range(case):
    written = facts(replace(case.computed, daily={}))

    assert not [fact for fact in written if family_of(fact.location) in ("range", "looks")]


RATE_HEADER = (
    "metric: Day-1 retention of installs\n"
    "definition: installs that return on day 1, over installs, per install day\n"
    "current: 2026-11-23..2026-11-29\n"
    "base: 2026-11-16..2026-11-22\n"
    "basis: week_over_week\n"
    "as_of: 2026-12-01\n"
    "time_zone: UTC\n"
)


def prepared_from(tmp_path, header, lines):
    """The run of a header and the lines of a breakdown written under `tmp_path`."""
    (tmp_path / "header.md").write_text(header)
    (tmp_path / "breakdown.csv").write_text("\n".join(lines) + "\n")
    return prepare(ask({"header": tmp_path / "header.md", "breakdown": tmp_path / "breakdown.csv"}))


def test_the_range_of_a_rate_is_in_points(tmp_path):
    levels = (27, 30, 30, 30, 31, 30, 30, 30)  # returns of 100 installs a day, current week first
    days = sorted(
        (LAST - timedelta(days=7 * back + day), level)
        for back, level in enumerate(levels)
        for day in range(7)
    )
    lines = ["period,platform,numerator,denominator"]
    lines += [f"{d},{p},{level},100" for d, level in days for p in ("iOS", "Android")]

    prepared = prepared_from(tmp_path, RATE_HEADER, lines)

    assert range_table(prepared.ledger)[0] == (
        "| metric | series | window | change (x100 = pp) | earlier changes | smallest p |"
        " median (x100 = pp) | min (x100 = pp) | max (x100 = pp) | position |"
    )
    assert onset_lines(prepared.ledger)[-3].endswith("; this run has 6")
    total = by_series(prepared.ledger)[("W1", "all")]
    assert total == {
        "current": ("-0.030000", "pp"),
        "n": ("6", None),
        "p_min": ("0.1429", None),
        "five_percent_n": ("19", None),
        "median": ("0.000000", "pp"),
        "min": ("-0.010000", "pp"),
        "max": ("0.010000", "pp"),
        "position": ("beyond_all", None),
        "onset": ("2026-11-23", None),
        "onset_days": ("7", None),
    }
    movement = make(
        "movement", metric=prepared.header.metric, win="W1", seg="all", stat="change_pp"
    )
    assert [e.text for e in prepared.ledger if e.location == movement] == [total["current"][0]]


FUNNEL_STEPS = ("Visit", "Signup", "Checkout", "Purchase")
FUNNEL_HEADER = (
    "metric: Purchase conversion\n"
    "definition: users who purchase, over users who visit, per day\n"
    "current: 2026-11-23..2026-11-29\n"
    "base: 2026-11-16..2026-11-22\n"
    "basis: week_over_week\n"
    "funnel_steps: Visit > Signup > Checkout > Purchase\n"
    "as_of: 2026-12-01\n"
    "time_zone: UTC\n"
)
# Three weeks, the oldest first, of what each day counts over and what it counts of that, from the
# Monday: installs and the returns of them, or visits and the purchases of them. The days weigh 400
# to 5,000, the current week's Wednesday is a spike, and the weeks as a whole are 24/275, 31/290
# and 361/4900.
UNEVEN_WEEKS = (
    [(500, 60)] * 5 + [(1500, 90)] * 2,
    [(1000, 100)] * 5 + [(400, 60)] * 2,
    [(1000, 90), (1000, 90), (5000, 250), (1000, 90), (1000, 90), (400, 56), (400, 56)],
)
UNEVEN_DAYS = [
    (MONDAY + timedelta(weeks=week - 2, days=n), over, kept)
    for week, days in enumerate(UNEVEN_WEEKS)
    for n, (over, kept) in enumerate(days)
]
RATIO_LINES = ["period,numerator,denominator"]
RATIO_LINES += [f"{day},{kept},{over}" for day, over, kept in UNEVEN_DAYS]
FUNNEL_LINES = ["period,step,value"]
FUNNEL_LINES += [
    f"{day},{step},{users}"
    for day, over, kept in UNEVEN_DAYS
    for step, users in zip(FUNNEL_STEPS, (over, over * 6 // 10, over * 3 // 10, kept), strict=True)
]


@pytest.mark.parametrize(
    ("header", "lines"),
    [
        pytest.param(RATE_HEADER, RATIO_LINES, id="a-ratio"),
        pytest.param(FUNNEL_HEADER, FUNNEL_LINES, id="a-funnel"),
    ],
)
def test_the_range_of_a_ratio_and_a_funnel_is_that_of_the_movement(tmp_path, header, lines):
    prepared = prepared_from(tmp_path, header, lines)

    total = by_series(prepared.ledger)
    movement = make(
        "movement", metric=prepared.header.metric, win="W1", seg="all", stat="change_pp"
    )
    assert [(e.text, e.unit) for e in prepared.ledger if e.location == movement] == [
        ("-0.033223", "pp")
    ]
    assert total[("W1", "all")]["current"] == ("-0.033223", "pp")
    assert total[("W0", "all")]["current"] == ("0.019624", "pp")


def test_a_table_of_two_weeks_has_no_earlier_change_to_rank_against(tmp_path):
    files = edited(
        file_set("A"),
        "breakdown",
        lambda text: "".join(
            line for line in text.splitlines(keepends=True) if line[:10] >= "2026-11-16"
        ),
        tmp_path,
    )

    prepared = prepare(ask(files))

    assert by_series(prepared.ledger) == {
        ("W1", "all"): {
            "current": ("-7.99", "percent"),
            "n": ("0", None),
            "p_min": ("1.0000", None),
            "five_percent_n": ("19", None),
            "median": ("-7.99", "percent"),
            "position": ("cannot_be_judged", None),
        }
    }
    assert range_table(prepared.ledger)[2] == (
        "| Daily active players | all | current against base | -7.99 | 0 | 1.0000 | -7.99 |"
        " n/a | n/a | cannot_be_judged |"
    )
    assert [b.text for b in prepared.gates.blockers if b.code in RANGE_BLOCKERS] == [
        short(0),
        five(0),
    ]
    assert prepared.gates.range.base_position == "cannot_be_judged"  # the base window has no range
