"""Ratio and funnel tables through the pipeline: the entries they give (the top of a split and the
fold of the rest), what is printed, what a failed check withholds, and the questions of a table
that gives no rate.

The case has no ratio or funnel table, so every table is written here, as a file, and read as a
person's files are. The exact arithmetic of the splits is tested in test_decompose_ratio.py and
test_funnel.py; every figure here is typed by hand, apart from the code. Nothing needs a network,
a key or a model.
"""

from collections import Counter
from datetime import date, timedelta
from fractions import Fraction

import pytest

from analyst_iv_diagnose import tables
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.locations import FAMILY_ORDER, family_of, make, parse
from analyst_iv_diagnose.problems import Question
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from tests.case_data import file_set

RATIO_HEADER = (
    "metric: Day-1 retention of installs\n"
    "definition: installs that return on day 1, over installs, per install day\n"
    "current: 2026-11-23..2026-11-29\n"
    "base: 2026-11-16..2026-11-22\n"
    "basis: week_over_week\n"
    "as_of: 2026-12-01\n"
    "time_zone: UTC\n"
)
STEPS = ("Visit", "Signup", "Checkout", "Purchase")
FUNNEL_HEADER = (
    "metric: Purchase conversion\n"
    "definition: users who purchase, over users who visit, per day\n"
    "current: 2026-11-23..2026-11-29\n"
    "base: 2026-11-16..2026-11-22\n"
    "basis: week_over_week\n"
    f"funnel_steps: {' > '.join(STEPS)}\n"
    "as_of: 2026-12-01\n"
    "time_zone: UTC\n"
)
M = "Day-1 retention of installs"
MARGINAL = "marginal: the other dimensions are free to shift"
REVERSAL = "the overall rate moves against the rate of every segment: read the splits as marginal"
WINDOW = "current against base"
SPLIT_HEADS = (
    "numerator base",
    "numerator current",
    "denominator base",
    "denominator current",
    "denominator change",
    "denominator change %",
    "rate base %",
    "rate current %",
    "rate change (x100 = pp)",
    "rate term (x100 = pp)",
    "share of base %",
    "share of current %",
    "rank",
)
FUNNEL_HEADS = ("step", "rate base %", "rate current %", "contribution (x100 = pp)")
NESTED = (1000, 600, 300, 150)  # the users at each step in the base window
LATER = (1000, 500, 300, 180)  # and in the current window: 15% end to end, then 18%


def row(*cells):
    return "| " + " | ".join(cells) + " |"


def divider(width):
    return row(*["---"] * width)


def ratio_csv(columns, base, current):
    """A ratio table of the two weeks: a cell is (*dimension values, numerator, denominator)."""
    head = ",".join(["period", *columns, "numerator", "denominator"])
    rows = [
        f"{period},{','.join(map(str, cell))}"
        for period, cells in (("2026-W47", base), ("2026-W48", current))
        for cell in cells
    ]
    return "\n".join([head, *rows]) + "\n"


def funnel_csv(base, current, steps=STEPS):
    """A funnel table of the two weeks, from the users at each step (first to last)."""
    rows = [
        f"{period},{step},{users}"
        for period, counts in (("2026-W47", base), ("2026-W48", current))
        for step, users in zip(steps, counts, strict=True)
    ]
    return "\n".join(["period,step,value", *rows]) + "\n"


D1 = ratio_csv(
    ("platform",),
    [("iOS", 1762, 3974), ("Android", 652, 2464)],
    [("iOS", 922, 2011), ("Android", 640, 2400)],
)
# Three platforms and two countries: Web has users in the current window only, and Android has
# none in the base window in ROW. Every cell of both windows has a row, the empty ones with 0 and 0.
REACH = ratio_csv(
    ("platform", "country"),
    [
        ("iOS", "US", 10, 20),
        ("iOS", "ROW", 4, 10),
        ("Android", "US", 6, 20),
        ("Android", "ROW", 0, 0),
        ("Web", "US", 0, 0),
        ("Web", "ROW", 0, 0),
    ],
    [
        ("iOS", "US", 6, 10),
        ("iOS", "ROW", 5, 10),
        ("Android", "US", 4, 10),
        ("Android", "ROW", 12, 40),
        ("Web", "US", 2, 10),
        ("Web", "ROW", 3, 10),
    ],
)


def platforms(rows):
    """A ratio table of the two weeks by platform: a row is (platform, numerator and denominator
    of the base week, numerator and denominator of the current week); a platform with no users in
    a week has 0 and 0 there."""
    return ratio_csv(
        ("platform",),
        [(name, a0, b0) for name, a0, b0, _, _ in rows],
        [(name, a1, b1) for name, _, _, a1, b1 in rows],
    )


# Ten platforms with 90 installs in each week, 45 of which return in the base week and 45 plus the
# rise below in the current week. A platform with the same installs in both weeks has the rate
# term rise * (1 / B0 + 1 / B1) / 2, where B0 and B1 are the installs of all the platforms in the
# base and the current week: the terms come in the order of the rises, and p04 has the least.
RISES = {"p12": 16, "p03": 14, "p09": 12, "p07": 10, "p01": 9}
RISES |= {"p10": 8, "p06": 7, "p11": 6, "p08": 5, "p04": 4}
TEN = [(name, 45, 90, 45 + rise, 90) for name, rise in RISES.items()]
TOP_TEN = [f"platform={name}" for name in RISES]
# Two more platforms fall into (other). p05 has the rate term of p04 (4 more returns of 100
# installs, against 4 more of 90), so that they tie at the cut and the name puts p04 first; p02 has
# installs in the current week only, and half a user among its returns, so that every count of the
# table is written with a decimal.
TWELVE = platforms([*TEN, ("p05", 50, 100, 54, 100), ("p02", 0, 0, "25.5", 250)])
# The same ten with two platforms that have installs in the current week only, and with two that
# have installs in the base week only: the rest has no installs in one of the two weeks.
NEW = platforms([*TEN, ("p02", 0, 0, 20, 100), ("p05", 0, 0, "34.5", 125)])
LOST = platforms([*TEN, ("p02", 20, 100, 0, 0), ("p05", 35, 125, 0, 0)])


def request(folder):
    return DiagnoseRequest(
        paths={"header": folder / "header.md", "breakdown": folder / "breakdown.csv"},
        current=None,
        base=None,
        no_model=True,
        max_repairs=DEFAULT_MAX_REPAIRS,
    )


def written(folder, header, breakdown):
    (folder / "header.md").write_text(header)
    (folder / "breakdown.csv").write_text(breakdown)
    return request(folder)


def prepared(folder, header, breakdown):
    return prepare(written(folder, header, breakdown))


def entries_of(ledger, family):
    """The entries of one family in ledger order: the keys of the location, the text, the unit."""
    return [
        (parse(entry.location).keys, entry.text, entry.unit)
        for entry in ledger
        if family_of(entry.location) == family
    ]


def movement_entries(ledger):
    return [(keys["stat"], text, unit) for keys, text, unit in entries_of(ledger, "movement")]


def split_entries(ledger):
    return [
        (keys["dim"], keys["seg"], keys["stat"], text, unit)
        for keys, text, unit in entries_of(ledger, "split")
    ]


def families(ledger):
    """The family of every computed entry, in ledger order."""
    return [family for entry in ledger if (family := family_of(entry.location))]


# The statistics of a segment of a ratio split, in the order of its entries, and their units.
RATIO_STATS = (
    ("numerator_base", None),
    ("numerator_current", None),
    ("denominator_base", None),
    ("denominator_current", None),
    ("denominator_change", None),
    ("denominator_change_pct", "percent"),
    ("rate_base", "percent"),
    ("rate_current", "percent"),
    ("rate_change_pp", "pp"),
    ("rate_term_pp", "pp"),
    ("share_base", "percent"),
    ("share_current", "percent"),
    ("rank", None),
)


def segment(dim, seg, texts):
    """The entries of one segment: a text of None is a statistic that has no entry."""
    return [
        (dim, f"{dim}={seg}", stat, text, unit)
        for (stat, unit), text in zip(RATIO_STATS, texts, strict=True)
        if text is not None
    ]


def whole(dim, rate, mix, reversal, entry_exit, cuts=None):
    """The entries of a dimension as a whole: the number of values beyond its top (the crossed
    cells have none), its two effects, the reversal flag, entry and exit."""
    return [
        *([(dim, "all", "cuts", cuts, None)] if cuts is not None else []),
        (dim, "all", "rate_effect_pp", rate, "pp"),
        (dim, "all", "mix_effect_pp", mix, "pp"),
        (dim, "all", "reversal", reversal, None),
        (dim, "all", "entry_exit", entry_exit, None),
    ]


def overall(numerator, denominator):
    return [
        ("(total)", "all", "numerator_effect_pp", numerator, "pp"),
        ("(total)", "all", "denominator_effect_pp", denominator, "pp"),
    ]


def test_a_ratio_table_needs_no_aggregation_and_gives_the_entries_of_its_splits_and_effects(
    tmp_path,
):
    run = prepared(tmp_path, RATIO_HEADER, D1)

    assert run.questions == ()
    assert movement_entries(run.ledger) == [
        ("base", "37.50", "percent"),
        ("current", "35.41", "percent"),
        ("change_pp", "-0.020846", "pp"),
    ]
    assert split_entries(run.ledger) == [
        *whole("platform", "0.009053", "-0.029900", "yes", "none", cuts="0"),
        *segment(
            "platform",
            "iOS",
            ["1762", "922", "3974", "2011", "-1963", "-49.40", "44.34", "45.85"]
            + ["0.015096", "0.008101", "61.7", "45.6", "1"],
        ),
        *segment(
            "platform",
            "Android",
            ["652", "640", "2464", "2400", "-64", "-2.60", "26.46", "26.67"]
            + ["0.002056", "0.000953", "38.3", "54.4", "2"],
        ),
        *overall("-0.162746", "0.141900"),
    ]
    # the families are written in the order of the 18
    assert families(run.ledger) == sorted(families(run.ledger), key=FAMILY_ORDER.index)
    assert Counter(families(run.ledger)) == {
        "parameters": 20,
        "window": 10,
        "check": 10,
        "movement": 3,
        "split": 33,
    }


def test_counts_that_are_not_whole_numbers_are_written_to_one_decimal_in_every_dimension(tmp_path):
    # the platform counts add up to whole numbers and the country counts do not: the table decides
    table = ratio_csv(
        ("platform", "country"),
        [("A", "X", "0.5", 5), ("A", "Y", "0.5", 5), ("B", "X", 1, 5), ("B", "Y", 1, 5)],
        [("A", "X", 1, 5), ("A", "Y", 1, 5), ("B", "X", "0.5", 5), ("B", "Y", "1.5", 5)],
    )

    run = prepared(tmp_path, RATIO_HEADER, table)

    counts = ("numerator_base", "numerator_current", "denominator_base", "denominator_current")
    counts += ("denominator_change",)
    got = {}
    for _, seg, stat, text, _ in split_entries(run.ledger):
        if stat in counts:
            got.setdefault(seg, []).append(text)
    assert got == {
        "platform=A": ["1.0", "2.0", "10.0", "10.0", "0.0"],
        "platform=B": ["2.0", "2.0", "10.0", "10.0", "0.0"],
        "country=X": ["1.5", "1.5", "10.0", "10.0", "0.0"],
        "country=Y": ["1.5", "2.5", "10.0", "10.0", "0.0"],
    }


def test_two_dimensions_give_a_split_each_and_the_crossed_cells_give_effects_only(tmp_path):
    run = prepared(tmp_path, RATIO_HEADER, REACH)

    got = split_entries(run.ledger)
    assert list(dict.fromkeys(dim for dim, *_ in got)) == [
        "platform",
        "country",
        "(crossed)",
        "(total)",
    ]
    # the wholes are first in their dimension; the crossed cells have nothing but the whole
    assert [entry for entry in got if entry[1] == "all"] == [
        *whole("platform", "0.043815", "-0.088259", "yes", "platform=Web", cuts="0"),
        *whole("country", "-0.028889", "-0.015556", "no", "none", cuts="0"),
        *whole(
            "(crossed)",
            "0.066667",
            "-0.111111",
            "yes",
            "platform=Android;country=ROW, platform=Web;country=ROW, platform=Web;country=US",
        ),
        *overall("0.186667", "-0.231111"),
    ]
    assert {seg for dim, seg, *_ in got if dim == "(crossed)"} == {"all"}
    # the reversal is a blocker of each dimension in which it holds, the crossed cells included
    assert [(b.where, b.text) for b in run.gates.blockers if b.code == "reversal"] == [
        ("platform", f"platform: {REVERSAL}"),
        ("(crossed)", f"(crossed): {REVERSAL}"),
    ]


# What each table of platforms gives: the whole of the dimension (the values beyond the top, the
# rate effect, the mix effect, the reversal flag, entry and exit), the rest as one row (its thirteen
# statistics, the rank being none), and the blockers of the values beyond the top.
OUTSIDE = [("segments_outside_top", "platform", "platform has 12 values; 2 are outside the top 10")]
FOLDS = [
    pytest.param(
        TWELVE,
        ("2", "0.085500", "-0.089100", "yes", "platform=p02"),
        ["50.0", "79.5", "100.0", "350.0", "250.0", "250.00", "50.00", "22.71", "-0.272857"]
        + ["0.003600", "10.0", "28.0", None],
        OUTSIDE,
        id="the-rest-holds-a-platform-of-one-week",
    ),
    pytest.param(
        NEW,
        ("2", "0.091000", "-0.061667", "no", "platform=p02, platform=p05"),
        ["0.0", "54.5", "0.0", "225.0", "225.0", None, "24.22", "24.22", "0.000000"]
        + ["0.000000", "0.0", "20.0", None],
        OUTSIDE,
        id="the-rest-has-no-installs-in-the-base-week",
    ),
    pytest.param(
        LOST,
        ("2", "0.091000", "0.061222", "no", "platform=p02, platform=p05"),
        ["55", "0", "225", "0", "-225", "-100.00", "24.44", "24.44", "0.000000"]
        + ["0.000000", "20.0", "0.0", None],
        OUTSIDE,
        id="the-rest-has-no-installs-in-the-current-week",
    ),
    pytest.param(
        platforms(TEN),
        ("0", "0.101111", "0.000000", "no", "none"),
        None,
        [],
        id="ten-platforms-have-no-rest",
    ),
]


@pytest.mark.parametrize(("table", "figures", "other", "blockers"), FOLDS)
def test_a_ratio_dimension_keeps_its_ten_largest_segments_and_folds_the_rest(
    tmp_path, table, figures, other, blockers
):
    run = prepared(tmp_path, RATIO_HEADER, table)

    got = [entry for entry in split_entries(run.ledger) if entry[0] == "platform"]
    # the whole, then the ten largest in rank order (p05 ties with p04 and the name decides),
    # then the rest
    assert list(dict.fromkeys(seg for _, seg, *_ in got)) == [
        "all",
        *TOP_TEN,
        *(["platform=(other)"] if other else []),
    ]
    cuts, *effects = figures
    assert [entry for entry in got if entry[1] == "all"] == whole("platform", *effects, cuts=cuts)
    assert [text for _, _, stat, text, _ in got if stat == "rank"] == [
        str(rank) for rank in range(1, 11)
    ]
    assert [entry for entry in got if entry[1] == "platform=(other)"] == (
        segment("platform", "(other)", other) if other else []
    )
    # no blocker of shares for a ratio, and the reversal is tested with the crossed cells
    gave = [
        (b.code, b.where, b.text)
        for b in run.gates.blockers
        if b.where == "platform" and b.code != "reversal"
    ]
    assert gave == blockers


def test_the_tables_print_every_row_of_a_ratio_split_with_its_effects_beneath(tmp_path):
    run = prepared(tmp_path, RATIO_HEADER, REACH)

    assert tables.movement_table(run.ledger) == [
        row("metric", "window", "base %", "current %", "change (x100 = pp)"),
        divider(5),
        row(M, WINDOW, "40.00", "35.56", "-0.044444"),
    ]
    assert tables.split_tables(run.ledger, run.computed) == [
        MARGINAL,
        "",
        row("platform", *SPLIT_HEADS),
        divider(14),
        row(
            *["iOS", "14", "11", "30", "20", "-10", "-33.33", "46.67", "55.00"],
            *["0.083333", "0.034259", "60.0", "22.2", "1"],
        ),
        row(
            *["Android", "6", "16", "20", "50", "30", "150.00", "30.00", "32.00"],
            *["0.020000", "0.009556", "40.0", "55.6", "2"],
        ),
        row(
            *["Web", "0", "5", "0", "20", "20", "n/a", "25.00", "25.00"],
            *["0.000000", "0.000000", "0.0", "22.2", "3"],
        ),
        "",
        "rate effect (x100 = pp): 0.043815; mix effect (x100 = pp): -0.088259; "
        "reversal: yes; entry and exit: platform=Web; values beyond the top: 0",
        "",
        REVERSAL,
        "",
        MARGINAL,
        "",
        row("country", *SPLIT_HEADS),
        divider(14),
        row(
            *["ROW", "4", "20", "10", "60", "50", "500.00", "40.00", "33.33"],
            *["-0.066667", "-0.028889", "20.0", "66.7", "1"],
        ),
        row(
            *["US", "16", "12", "40", "30", "-10", "-25.00", "40.00", "40.00"],
            *["0.000000", "0.000000", "80.0", "33.3", "2"],
        ),
        "",
        "rate effect (x100 = pp): -0.028889; mix effect (x100 = pp): -0.015556; "
        "reversal: no; entry and exit: none; values beyond the top: 0",
        "",
        MARGINAL,
        "",
        "crossed cells (effects only): rate effect (x100 = pp): 0.066667; "
        "mix effect (x100 = pp): -0.111111; reversal: yes; entry and exit: "
        "platform=Android;country=ROW, platform=Web;country=ROW, platform=Web;country=US",
        "",
        REVERSAL,
        "",
        "no segments: numerator effect (x100 = pp): 0.186667; "
        "denominator effect (x100 = pp): -0.231111",
    ]


def test_the_tables_print_the_rows_beyond_the_top_from_the_typed_rows_and_not_the_rest(tmp_path):
    run = prepared(tmp_path, RATIO_HEADER, TWELVE)

    lines = tables.split_tables(run.ledger, run.computed)

    rows = [line for line in lines if line.startswith("|")][2:]  # without the head and the rule
    names = [*RISES, "p05", "p02"]
    assert [line.split(" | ")[0] for line in rows] == [f"| {name}" for name in names]
    # the counts have a decimal in every row: the half user of p02 decides, and it is beyond the top
    assert rows[0] == row(
        *["p12", "45.0", "61.0", "90.0", "90.0", "0.0", "0.00", "50.00", "67.78"],
        *["0.177778", "0.014400", "9.0", "7.2", "1"],
    )
    assert rows[-2:] == [
        row(
            *["p05", "50.0", "54.0", "100.0", "100.0", "0.0", "0.00", "50.00", "54.00"],
            *["0.040000", "0.003600", "10.0", "8.0", "11"],
        ),
        row(
            *["p02", "0.0", "25.5", "0.0", "250.0", "250.0", "n/a", "10.20", "10.20"],
            *["0.000000", "0.000000", "0.0", "20.0", "12"],
        ),
    ]
    assert [line for line in lines if line.startswith("rate effect")] == [
        "rate effect (x100 = pp): 0.085500; mix effect (x100 = pp): -0.089100; "
        "reversal: yes; entry and exit: platform=p02; values beyond the top: 2"
    ]


def test_a_segment_name_from_the_file_cannot_change_the_structure_of_a_ratio_table(tmp_path):
    # a segment with users in the current window only: a row of the table and a name in a line
    table = ratio_csv(
        ("platform",),
        [("iOS", 5, 10), ("a|b", 0, 0)],
        [("iOS", 6, 10), ("a|b", 3, 10)],
    )

    run = prepared(tmp_path, RATIO_HEADER, table)

    lines = tables.split_tables(run.ledger, run.computed)
    rows = [line for line in lines if line.startswith("|")]
    # the head, the rule and two segments, each of fourteen cells: the bar of the name is text
    assert [line.count(" | ") for line in rows] == [13] * 4
    assert rows[3].startswith("| a\\|b | 0 | 3 | 0 | 10 | ")
    effects = [line for line in lines if line.startswith("rate effect")]
    assert [line.rsplit("; ", 2)[1] for line in effects] == ["entry and exit: platform=a\\|b"]


def test_a_failed_check_withholds_the_entries_of_a_ratio_table_and_every_printed_cell_says_so(
    tmp_path,
):
    # the export ends before the last day of the current window; this table is a reversal, and
    # two of its twelve platforms are beyond the top
    header = RATIO_HEADER + "data_through: 2026-11-28 12:00\n"

    run = prepared(tmp_path, header, TWELVE)

    assert [c.state for c in run.checks if c.name == "partial_window"] == ["failed"]
    shown = [entry for entry in run.ledger if family_of(entry.location) in ("movement", "split")]
    assert [(entry.text, entry.withheld) for entry in shown] == [("", True)] * len(shown)
    # the count of the values beyond the top and the rest of them are written, and withheld too
    assert {("all", "cuts"), ("platform=(other)", "rate_term_pp")} <= {
        (seg, stat) for _, seg, stat, _, _ in split_entries(run.ledger)
    }
    # a flag that is withheld is no reversal and a count that is withheld is no value beyond the
    # top: no blocker, and no sentence under the table
    assert [b for b in run.gates.blockers if b.code in ("reversal", "segments_outside_top")] == []
    withheld = "withheld (check failed: partial window)"
    assert tables.movement_table(run.ledger)[2:] == [row(M, WINDOW, *[withheld] * 3)]
    assert tables.split_tables(run.ledger, run.computed) == [
        MARGINAL,
        "",
        row("platform", *SPLIT_HEADS),
        divider(14),
        *[row(name, *[withheld] * 13) for name in [*RISES, "p05", "p02"]],
        "",
        f"rate effect (x100 = pp): {withheld}; mix effect (x100 = pp): {withheld}; "
        f"reversal: {withheld}; entry and exit: {withheld}; values beyond the top: {withheld}",
        "",
        f"no segments: numerator effect (x100 = pp): {withheld}; "
        f"denominator effect (x100 = pp): {withheld}",
    ]


def test_a_funnel_that_is_not_nested_fails_the_rows_check_and_offers_fix_tracking(tmp_path):
    # more users bought than reached the checkout
    run = prepared(tmp_path, FUNNEL_HEADER, funnel_csv(NESTED, (1000, 500, 300, 400)))

    assert [(c.state, c.reason) for c in run.checks if c.name == "rows_complete"] == [
        ("failed", "2026-W48 (total): Purchase has more users than Checkout")
    ]
    assert "fix_tracking" in run.gates.actions
    withheld = "withheld (check failed: missing or duplicate rows)"
    assert tables.funnel_table(run.ledger) == [
        row(*FUNNEL_HEADS),
        divider(4),
        row("Signup", *[withheld] * 3),
        row("Checkout", *[withheld] * 3),
        row("Purchase", *[withheld] * 3),
    ]
    assert tables.movement_table(run.ledger)[2:] == [
        row("Purchase conversion", WINDOW, *[withheld] * 3)
    ]


QUESTIONS = [
    pytest.param(
        RATIO_HEADER,
        ratio_csv(
            ("platform",),
            [("iOS", 0, 0), ("Android", 0, 0)],
            [("iOS", 922, 2011), ("Android", 640, 2400)],
        ),
        Question(
            kind="data",
            path="breakdown",
            text="the denominator of 2026-11-16..2026-11-22 is 0, so no rate is defined",
        ),
        id="a-window-with-no-denominator",
    ),
    pytest.param(
        FUNNEL_HEADER,
        funnel_csv((0, 0, 0, 0), LATER),
        Question(
            kind="data",
            path="breakdown",
            text="the first step of 2026-11-16..2026-11-22 has no users, so no rate is defined",
        ),
        id="a-funnel-whose-first-step-has-no-users",
    ),
    pytest.param(
        FUNNEL_HEADER.replace(" > ".join(STEPS), " > ".join(f"S{k}" for k in range(7))),
        funnel_csv(
            [1000 - 100 * k for k in range(7)],
            [1000 - 90 * k for k in range(7)],
            tuple(f"S{k}" for k in range(7)),
        ),
        Question(
            kind="data",
            path="header.funnel_steps",
            text="a funnel has at most 6 steps, and funnel_steps names 7",
        ),
        id="a-funnel-of-seven-steps",
    ),
    pytest.param(
        RATIO_HEADER,
        funnel_csv(NESTED, LATER),
        Question(
            kind="missing",
            path="header.funnel_steps",
            text="a funnel breakdown needs funnel_steps: the step names, first to last",
        ),
        id="a-funnel-with-no-step-names",
    ),
]


@pytest.mark.parametrize(("header", "table", "question"), QUESTIONS)
def test_a_table_that_gives_no_rate_asks_a_question_instead_of_failing(
    tmp_path, header, table, question
):
    result = run_diagnosis(written(tmp_path, header, table))

    assert (result.status, result.questions) == ("needs_answers", (question,))
    assert result.diagnosis.computed is None


def test_the_day_series_of_a_ratio_table_reaches_the_computed_results(tmp_path):
    days = [date(2026, 11, 16) + timedelta(days=n) for n in range(14)]
    current = date(2026, 11, 23)
    table = "period,platform,numerator,denominator\n"
    for day in days:
        ios, android = (6, 3) if day >= current else (5, 2)
        table += f"{day},iOS,{ios},10\n{day},Android,{android},10\n"

    run = prepared(tmp_path, RATIO_HEADER, table)

    daily = run.computed.daily
    assert daily["all"] == {
        day: Fraction(9, 20) if day >= current else Fraction(7, 20) for day in days
    }
    assert daily["platform=iOS"] == {
        day: Fraction(3, 5) if day >= current else Fraction(1, 2) for day in days
    }


def test_the_ledger_of_the_case_keeps_the_ids_it_had_before_the_ratio_families_were_written():
    files = file_set("A")
    run = prepare(
        DiagnoseRequest(
            paths={role: files[role] for role in ("header", "brief", "breakdown")},
            current=None,
            base=None,
            no_model=True,
            max_repairs=DEFAULT_MAX_REPAIRS,
        )
    )

    first_ids = {
        None: "E1",  # the lines of the files
        "parameters": "E21",
        "window": "E41",
        "check": "E51",
        "movement": "E61",
        "split": "E65",
    }
    entries = [entry for entry in run.ledger if family_of(entry.location) in first_ids]
    first = {}
    for entry in entries:
        first.setdefault(family_of(entry.location), entry.id)
    assert first == first_ids
    assert entries[-1].id == "E118"
    by_location = {entry.location: entry.id for entry in entries}
    metric = "Daily active players"
    change = make("movement", metric=metric, win="W1", seg="all", stat="change_pct")
    assert by_location[change] == "E64"
    share = make(
        "split",
        metric=metric,
        win="W1",
        dim="platform",
        seg="platform=iOS",
        stat="share_of_change",
    )
    assert by_location[share] == "E73"
    # an additive headline has no entry that says `reversal`
    assert "reversal" not in {blocker.code for blocker in run.gates.blockers}
