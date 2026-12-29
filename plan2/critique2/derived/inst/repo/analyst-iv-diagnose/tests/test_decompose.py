"""The additive split: the case's own figures, the Adtributor vectors, the identities that hold
exactly, the floors, and the windows a table cannot value.

The case's files are the fixture of the first run. The small tables are written here, with every
expected figure typed by hand, apart from the code.
"""

from dataclasses import replace
from datetime import date
from fractions import Fraction

import pytest

from analyst_iv_diagnose.decompose import additive_splits, analyse, movement, window_value
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.periods import DateRange, build_windows
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.table import read_table
from tests.case_data import file_set

NO_FLOORS = {"share_floor": Fraction(0), "gross_floor": Fraction(0)}


@pytest.fixture(scope="module")
def header():
    path = file_set("A")["header"]
    return read_header(path.read_text(), source=path.name, flags={}).header


@pytest.fixture(scope="module")
def windows(header):
    return build_windows(header.current, header.base, header.basis)


@pytest.fixture(scope="module")
def day_windows():
    last, before = date(2026, 11, 29), date(2026, 11, 22)
    return build_windows(
        DateRange(first=last, last=last),
        DateRange(first=before, last=before),
        "day_vs_week_earlier",
    )


@pytest.fixture(scope="module")
def case_lines():
    return file_set("A")["breakdown"].read_text().splitlines()


def table(text, header):
    return read_breakdown(read_table("breakdown.csv", text.encode()), header)


@pytest.fixture(scope="module")
def case_table(header, case_lines):
    return table("\n".join(case_lines) + "\n", header)


@pytest.fixture(scope="module")
def case_splits(windows, case_table):
    splits = additive_splits(case_table, windows, aggregation="mean", top=10)
    return {split.dim: split for split in splits}


@pytest.fixture(scope="module")
def weeks(header):
    """A table of the case's two weeks, one period each: `base` and `current` map a cell (its
    dimension values joined by commas) to its value."""

    def build(columns, base, current):
        lines = [f"period,{columns},value"]
        for period, cells in (("2026-W47", base), ("2026-W48", current)):
            lines += [f"{period},{cell},{value}" for cell, value in cells.items()]
        return table("\n".join(lines) + "\n", header)

    return build


def places(value, decimals, *, percent=False):
    """What a person reads: the value, or its percent, at that many decimals (None stays None)."""
    if value is None:
        return None
    return round(float(value * 100 if percent else value), decimals)


def shown(row):
    """A row the way the case's ledger prints it: values to one decimal, percents to two or one."""
    return {
        "base": places(row.base, 1),
        "current": places(row.current, 1),
        "change": places(row.change, 1),
        "own": places(row.own_change_pct, 2, percent=True),
        "contribution": places(row.contribution_pp, 2, percent=True),
        "share": places(row.share_of_change, 1, percent=True),
        "share_base": places(row.share_base, 1, percent=True),
        "share_current": places(row.share_current, 1, percent=True),
        "rank": row.rank,
    }


# What the case's ledger prints, in the order of the rank: per segment base, current, change, own
# change %, share of the change %, contribution (points of the base total), base and current share
# %. A crossed cell's contribution is its change over the whole base total: -289.0 / 5,688.7 =
# -5.08 for iOS;US.
COLUMNS = "base current change own share contribution share_base share_current".split()
CASE_SPLITS = [
    pytest.param(
        "platform",
        [
            ("platform=iOS", 4048.1, 3559.7, -488.4, -12.07, 107.5, -8.59, 71.2, 68.0),
            ("platform=Android", 1640.6, 1674.7, 34.1, 2.08, None, 0.60, 28.8, 32.0),
        ],
        id="platform",
    ),
    pytest.param(
        "country",
        [
            ("country=US", 2899.0, 2615.1, -283.9, -9.79, 62.5, -4.99, 51.0, 50.0),
            ("country=ROW", 2789.7, 2619.3, -170.4, -6.11, 37.5, -3.00, 49.0, 50.0),
        ],
        id="country",
    ),
    pytest.param(
        "(crossed)",
        [
            ("platform=iOS;country=US", 2503.6, 2214.6, -289.0, -11.54, 63.6, -5.08, 44.0, 42.3),
            ("platform=iOS;country=ROW", 1544.6, 1345.1, -199.4, -12.91, 43.9, -3.51, 27.2, 25.7),
            ("platform=Android;country=ROW", 1245.1, 1274.1, 29.0, 2.33, None, 0.51, 21.9, 24.3),
            ("platform=Android;country=US", 395.4, 400.6, 5.1, 1.30, None, 0.09, 7.0, 7.7),
        ],
        id="crossed",
    ),
]


@pytest.mark.parametrize(("dim", "expected"), CASE_SPLITS)
def test_the_case_splits_by_platform_by_country_and_by_cell(case_splits, dim, expected):
    split = case_splits[dim]

    got = [(row.seg, *(shown(row)[column] for column in COLUMNS)) for row in split.rows]
    assert got == expected  # a share that is None is withheld under the share floor
    assert [row.rank for row in split.rows] == list(range(1, len(expected) + 1))
    # the cells add up to the (total) row, nothing lies beyond the top, the gross floor holds off
    assert (split.residual, split.cuts, split.shares_withheld) == (0, 0, False)


def test_the_movement_of_the_headline_is_the_current_window_against_the_base_window(
    header, windows, case_table
):
    # the case's week against the week before it: 5688.7 to 5234.4, -454.3, -7.99%
    got = movement(case_table, windows, metric=header.metric, aggregation="mean")

    assert (got.metric, got.kind, got.age) == ("Daily active players", "additive", None)
    assert (got.base, got.current, got.change, got.change_pct, got.change_pp) == (
        Fraction(39821, 7),
        Fraction(36641, 7),
        Fraction(-3180, 7),
        Fraction(-3180, 39821),
        None,
    )


@pytest.mark.parametrize(
    ("aggregation", "pair", "seg", "base", "current"),
    [
        pytest.param("sum", "week", "all", 39821, 36641, id="sum-of-seven-days"),
        pytest.param("mean", "day", "all", 5997, 5201, id="mean-of-one-day"),
        pytest.param("mean", "day", "platform=iOS", 4275, 3472, id="mean-of-one-day-of-a-segment"),
        pytest.param("as_given", "day", "all", 5997, 5201, id="the-day-as-given"),
    ],
)
def test_a_window_is_the_sum_or_the_mean_of_its_days_or_its_period(
    windows, day_windows, case_table, aggregation, pair, seg, base, current
):
    wanted = {"week": windows, "day": day_windows}[pair]

    def of(which):
        return window_value(case_table, wanted, aggregation=aggregation, which=which, seg=seg)

    assert (of("W0"), of("W1")) == (base, current)  # the base window, then the current one


@pytest.mark.parametrize(
    ("seg", "which", "value"),
    [
        pytest.param("country=US", "W1", Fraction(18306, 7), id="a-country"),
        pytest.param("platform=iOS;country=US", "W1", Fraction(15502, 7), id="a-cell"),
    ],
)
def test_a_segment_is_the_sum_of_its_cells(windows, case_table, seg, which, value):
    got = window_value(case_table, windows, aggregation="mean", which=which, seg=seg)

    assert got == value


def test_the_cells_the_shares_and_the_total_row_add_up_exactly(header, windows, case_table):
    whole = movement(case_table, windows, metric=header.metric, aggregation="mean")

    splits = additive_splits(case_table, windows, aggregation="mean", top=10, **NO_FLOORS)

    for split in splits:
        rows = split.rows
        assert sum(row.base for row in rows) == whole.base  # the cells make the (total) row
        assert sum(row.current for row in rows) == whole.current
        assert sum(row.change for row in rows) == whole.change
        assert sum(row.contribution_pp for row in rows) == whole.change_pct
        assert sum(row.share_of_change for row in rows) == 1
        assert sum(row.share_base for row in rows) == 1
        assert sum(row.share_current for row in rows) == 1


# The example of the Adtributor paper (Bhagwan et al., 2014, Tables 2 to 4): a forecast F and an
# actual A of one metric, totals F 100 and A 50, so the net change is -50, and the paper's
# explanatory power of a value is (A - F) / (A total - F total). The base week holds F, the current
# week A. Per dimension: each value's (F, A), its explanatory power, and the values whose change
# lies under a tenth of the net change (the share floor withholds those).
ADTRIBUTOR = [
    pytest.param(
        "datacenter",
        {"X": (94, 47), "Y": (6, 3)},
        {"X": "0.94", "Y": "0.06"},
        {"Y"},
        id="data-center",
    ),
    pytest.param(
        "advertiser",
        {"ad1": (50, 24), "ad2": (20, 21), "ad3": (20, 4), "ad4": (10, 1)},
        {"ad1": "0.52", "ad2": "-0.02", "ad3": "0.32", "ad4": "0.18"},
        {"ad2"},
        id="advertiser",
    ),
    pytest.param(
        "device",
        {"PC": (50, 49), "Mobile": (25, 1), "Tablet": (25, 0)},
        {"PC": "0.02", "Mobile": "0.48", "Tablet": "0.50"},
        {"PC"},
        id="device",
    ),
]


@pytest.mark.parametrize(("dimension", "vectors", "power", "under_floor"), ADTRIBUTOR)
def test_the_shares_are_the_explanatory_power_of_the_adtributor_paper(
    windows, weeks, dimension, vectors, power, under_floor
):
    data = weeks(
        dimension,
        {value: forecast for value, (forecast, _) in vectors.items()},
        {value: actual for value, (_, actual) in vectors.items()},
    )

    exact = additive_splits(data, windows, aggregation="as_given", top=10, **NO_FLOORS)
    floored = additive_splits(data, windows, aggregation="as_given", top=10)

    assert [split.dim for split in exact] == [dimension]  # one dimension: no crossed split
    got = {row.seg.partition("=")[2]: row.share_of_change for row in exact[0].rows}
    assert got == {value: Fraction(text) for value, text in power.items()}
    kept = {row.seg.partition("=")[2]: row.share_of_change for row in floored[0].rows}
    assert kept == {
        value: None if value in under_floor else Fraction(text) for value, text in power.items()
    }


# Cells of one dimension as (base, current) in the order of the file, the share of each segment
# (None: withheld), whether the whole dimension is withheld, and the order of the rank.
FLOORS = [
    pytest.param(
        {"A": (200, 190), "B": (200, 110)},
        {"A": "0.1", "B": "0.9"},
        False,
        ["B", "A"],
        id="a-change-at-the-share-floor-keeps-its-share",
    ),
    pytest.param(
        {"A": (200, "190.1"), "B": (200, "109.9")},
        {"A": None, "B": "0.901"},
        False,
        ["B", "A"],
        id="a-change-under-the-share-floor-is-withheld",
    ),
    pytest.param(
        {"A": (100, 155), "B": (100, 55)},
        {"A": "5.5", "B": "-4.5"},
        False,
        ["A", "B"],
        id="a-net-change-at-the-gross-floor-keeps-the-shares",
    ),
    pytest.param(
        {"A": (100, 154), "B": (100, 54)},
        {"A": None, "B": None},
        True,
        ["A", "B"],
        id="offsetting-segments-give-a-gross-above-the-net",
    ),
    pytest.param(
        {"B": (100, 90), "A": (100, 110)},
        {"A": None, "B": None},
        True,
        ["A", "B"],
        id="no-net-change-and-a-tie-ranked-by-name",
    ),
    pytest.param(
        {"A": (100, 100), "B": (50, 50)},
        {"A": None, "B": None},
        True,
        ["A", "B"],
        id="nothing-changed-is-not-a-division-by-zero",
    ),
    pytest.param(
        {"A": (100, 160), "B": (100, 55), "C": (100, 105)},
        {"A": "3", "B": "-2.25", "C": "0.25"},
        False,
        ["A", "B", "C"],
        id="the-share-floor-is-a-tenth-of-the-net-not-of-the-gross",
    ),
]


@pytest.mark.parametrize(("cells", "shares", "withheld", "order"), FLOORS)
def test_a_floor_withholds_a_share_and_a_withheld_share_is_absent_not_zero(
    windows, weeks, cells, shares, withheld, order
):
    data = weeks(
        "segment",
        {seg: base for seg, (base, _) in cells.items()},
        {seg: current for seg, (_, current) in cells.items()},
    )

    (split,) = additive_splits(data, windows, aggregation="as_given", top=10)

    assert split.shares_withheld is withheld
    assert [row.seg for row in split.rows] == [f"segment={seg}" for seg in order]
    assert [row.rank for row in split.rows] == list(range(1, len(order) + 1))
    assert {row.seg: row.share_of_change for row in split.rows} == {
        f"segment={seg}": None if text is None else Fraction(text) for seg, text in shares.items()
    }


def test_the_gross_floor_is_an_argument(windows, weeks):
    data = weeks("segment", {"A": 100, "B": 100}, {"A": 154, "B": 54})  # net 8 of a gross 100

    (split,) = additive_splits(
        data, windows, aggregation="as_given", top=10, gross_floor=Fraction(1, 20)
    )

    assert split.shares_withheld is False  # 8 is more than a twentieth of 100
    assert [row.share_of_change for row in split.rows] == [Fraction(27, 4), Fraction(-23, 4)]


@pytest.mark.parametrize(
    ("base", "current", "own", "share_base", "share_current"),
    [
        pytest.param({"A": 100}, {"A": 80, "B": 10}, None, 0, Fraction(1, 9), id="enters"),
        pytest.param({"A": 80, "B": 10}, {"A": 100}, Fraction(-1), Fraction(1, 9), 0, id="exits"),
    ],
)
def test_a_segment_in_one_window_only_is_kept_and_has_no_change_to_divide_by_when_it_enters(
    windows, weeks, base, current, own, share_base, share_current
):
    (split,) = additive_splits(
        weeks("segment", base, current), windows, aggregation="as_given", top=10
    )

    row = next(row for row in split.rows if row.seg == "segment=B")
    assert (row.own_change_pct, row.share_base, row.share_current) == (
        own,
        share_base,
        share_current,
    )


@pytest.mark.parametrize(
    ("total", "residual", "headline"),
    [
        pytest.param(37, 3, 37, id="a-total-row-above-the-parts"),
        pytest.param(31, -3, 31, id="a-total-row-below-the-parts"),
        pytest.param(None, None, 34, id="no-total-row"),
    ],
)
def test_the_residual_is_the_total_rows_change_less_the_parts_and_the_total_row_wins(
    header, windows, weeks, total, residual, headline
):
    # the parts go from 30 (10 + 20) to 34 (12 + 22), the (total) row from 30 to `total`
    current = {"A": 12, "B": 22} | ({} if total is None else {"(total)": total})
    base = {"A": 10, "B": 20} | ({} if total is None else {"(total)": 30})
    data = weeks("segment", base, current)

    (split,) = additive_splits(data, windows, aggregation="as_given", top=10)
    moved = movement(data, windows, metric=header.metric, aggregation="as_given")

    assert split.residual == residual
    assert moved.current == headline


def test_cuts_count_the_values_beyond_the_top_and_the_rows_stay_whole(windows, case_table):
    splits = additive_splits(case_table, windows, aggregation="mean", top=3)

    # two values, two values, and four cells: only the cells go beyond a top of three
    assert [split.cuts for split in splits] == [0, 0, 1]
    assert [len(split.rows) for split in splits] == [2, 2, 4]


@pytest.mark.parametrize(
    ("table_of", "pair", "aggregation", "refusal"),
    [
        pytest.param("case", "week", None, "needs an aggregation", id="none-given"),
        pytest.param("weeks", "week", "sum", "needs aggregation as_given", id="weeks-summed"),
        pytest.param("case", "week", "as_given", "is not one day", id="a-week-as-given-days"),
        pytest.param("weeks", "day", "as_given", "is not one week", id="a-day-as-given-weeks"),
    ],
)
def test_a_window_the_table_cannot_value_is_refused_in_words(
    windows, day_windows, case_table, weeks, table_of, pair, aggregation, refusal
):
    data = case_table if table_of == "case" else weeks("segment", {"A": 1}, {"A": 2})
    wanted = {"week": windows, "day": day_windows}[pair]

    with pytest.raises(ValueError, match=refusal):
        window_value(data, wanted, aggregation=aggregation, which="W1")


@pytest.mark.parametrize(
    ("base", "current", "window", "change", "change_pct"),
    [
        pytest.param({"A": 0, "B": 0}, {"A": 1, "B": 2}, "base", 3, None, id="nothing-in-the-base"),
        pytest.param(
            {"A": 1, "B": 2}, {"A": 0, "B": 0}, "current", -3, -1, id="nothing-in-current"
        ),
    ],
)
def test_a_window_with_nothing_in_it_has_no_shares_to_give_and_no_percent_from_zero(
    header, windows, weeks, base, current, window, change, change_pct
):
    data = weeks("segment", base, current)

    with pytest.raises(ValueError, match=f"the total of the {window} window is 0"):
        additive_splits(data, windows, aggregation="as_given", top=10)
    moved = movement(data, windows, metric=header.metric, aggregation="as_given")
    assert (moved.change, moved.change_pct) == (change, change_pct)


def test_analyse_gives_the_movement_the_splits_and_nothing_of_the_other_kinds(
    header, windows, case_table
):
    got = analyse(case_table, windows, header)

    assert (got.movement.metric, got.movement.change) == (
        "Daily active players",
        Fraction(-3180, 7),
    )
    assert [split.dim for split in got.additive] == ["platform", "country", "(crossed)"]
    assert [split.cuts for split in got.additive] == [0, 0, 0]  # the top is ten
    assert (got.ratio, got.effects, got.funnel) == ((), None, ())


def test_the_daily_series_are_the_total_and_each_value_of_each_dimension(
    header, windows, case_table
):
    daily = analyse(case_table, windows, header).daily

    assert set(daily) == {"all", "platform=iOS", "platform=Android", "country=US", "country=ROW"}
    assert {len(days) for days in daily.values()} == {98}  # every day of the table
    last = date(2026, 11, 29)
    assert {key: days[last] for key, days in daily.items()} == {
        "all": 5201,
        "platform=iOS": 3472,
        "platform=Android": 1729,
        "country=US": 2619,
        "country=ROW": 2582,
    }


def a_total_of_5160(lines):
    return [
        line.replace("2026-08-24,(total),(total),5163", "2026-08-24,(total),(total),5160")
        for line in lines
    ]


def no_total_rows(lines):
    return [line for line in lines if "(total)" not in line]


@pytest.mark.parametrize(
    ("edit", "total"),
    [
        pytest.param(a_total_of_5160, 5160, id="the-total-row-when-given"),
        pytest.param(no_total_rows, 5163, id="else-the-sum-of-the-cells"),
    ],
)
def test_the_daily_total_is_the_total_row_else_the_sum_of_the_cells(
    header, windows, case_lines, edit, total
):
    data = table("\n".join(edit(case_lines)) + "\n", header)

    daily = analyse(data, windows, header).daily

    assert daily["all"][date(2026, 8, 24)] == total


def test_a_week_table_without_a_dimension_has_its_movement_and_neither_split_nor_daily_series(
    header, windows
):
    data = table("period,value\n2026-W47,10\n2026-W48,12\n", header)

    got = analyse(data, windows, replace(header, aggregation="as_given"))

    assert (got.movement.base, got.movement.current) == (10, 12)
    assert (got.additive, got.daily) == ((), {})
