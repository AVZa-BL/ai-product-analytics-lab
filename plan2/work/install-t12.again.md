## Task T12 — Ratio and funnel through the pipeline

**Why.** Step 2 of the build order (design 12) makes the first command work on a ratio table and on a funnel table: the entries of the ratio and funnel families, written from the typed results under the classes of contract 3.4 and the definitions of contract 4.5, with the top of contract 3.1 for a ratio dimension (the ten largest segments by the size of their rate term and the rest as one `(other)` row); the tables that print them (contract 10 names every row of each split, the crossed split, the reading rule of a reversal and the funnel, and this task prints the effects of contract 4.5 beneath each split); and the `reversal` and `segments_outside_top` blockers of contract 9.5, the first of which a split gives for each dimension and for the crossed cells. At the start of this task `facts` refuses these results as results of a later step and `prepare` turns four refusals of the arithmetic into input errors; the risk is medium, because a ratio's split has the dimensions of an additive one and other entries, units and counts, and its rows beyond the top are in the printed table and not in the ledger, so the tests are tables written by hand with every figure worked out apart from the code, tables of twelve segments whose rest is typed in full, two planted causes of a ratio and a funnel through the command, a table that fails a check, and the ids of the case, which must not move.

**Files.**
- Create: `analyst-iv-diagnose/tests/test_ratio_pipeline.py`, `analyst-iv-diagnose/tests/test_planted_ratio.py`
- Copy from slice 1: no file
- Modify: `analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py`, `analyst-iv-diagnose/src/analyst_iv_diagnose/report.py` and `analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py`, each quoted whole in Step 3, replacing the quote of the earlier task. The first lines of `tables.py` and `report.py`, which name the definitions copied or adapted from slice 1, are not changed.

**Depends on.** T07, T08, T10, T11. From T07, `computed_table.py` (`Computed`, `facts`, `top_cut`, `_WRITERS`) and `gates.py` (`compute_gates`, the blockers); from T08, `tables.py`; from T10, `diagnose.py` (`prepare`, `run_diagnosis`), the command of `cli.py` and, through T09, `report.py`; from T11, `decompose.py` (`RatioSplit`, `RatioRow`, `TotalEffects`, `FunnelStep` and the `ValueError`s of `analyse`). Through them T03 (`locations.py`: the location of each statistic and its class; `parameters.py`: `TOP_SEGMENTS`) and T05 (`quality.py`: what a failed check withholds).

### Step 1 — write the failing tests

The two files hold 14 tests and 21 rows (a row is one case of a parametrized test, and a test with no parameters is one row). The case has no ratio or funnel table, so every table is written in the tests, as the files of a run, and every figure that a test expects is typed by hand from arithmetic done apart from the code, in exact fractions. The arithmetic of the splits is tested by T11 (`tests/test_decompose_ratio.py` and `tests/test_funnel.py`); these tests hold what the pipeline writes and prints from it. `test_ratio_pipeline.py` calls `prepare`, `run_diagnosis` and the table functions; `test_planted_ratio.py` calls `main` and reads `diagnosis.md` back as a person reads it, and takes its tables from the first file. Nothing here needs the network, a key or a model.

| Test | Guards | Missed without it |
| --- | --- | --- |
| `test_a_ratio_table_needs_no_aggregation_and_gives_the_entries_of_its_splits_and_effects` | A table of day-1 retention by platform (iOS 1,762 of 3,974 installs in the base week and 922 of 2,011 in the current week, Android 652 of 2,464 and 640 of 2,400) and a header with no aggregation: no question; the movement entries (37.50, 35.41 and a change of -0.020846 in the unit `pp`); and the split by platform in full and in order: the whole (no value beyond the top, rate effect 0.009053, mix effect -0.029900, reversal `yes`, entry and exit `none`), the 13 entries of iOS (rank 1) and of Android (rank 2), and the two effects of the table as a whole under `(total)` (-0.162746 for the numerator, 0.141900 for the denominator). The families stay in the order of the 18, with 20, 10, 10, 3 and 33 entries of the families parameters, window, check, movement and split. | A ratio table that is asked for an aggregation it never uses, or refused as a result of a later step; a rate written as a count, or a change in points as a percent; the segments in name order and not in rank order; the two effects written under each other's names; a dimension with nothing beyond its top given no count of its values beyond the top; a family out of its place, which moves the ids of everything after it. |
| `test_counts_that_are_not_whole_numbers_are_written_to_one_decimal_in_every_dimension` | Two platforms and two countries with half a user in some cells: the platform counts add up to whole numbers (1, 2, 2 and 2 of 10) and the country counts do not (1.5, 1.5, 1.5 and 2.5 of 10), and every count and every change of a denominator, of the platform segments as of the country segments, is written with one decimal (`1.0`, `1.5`, `10.0`, `0.0`), because a table decides once for all its splits. | A column of counts that mixes `1.5` and `10`, a half cut to a whole number, the choice made by the first dimension alone. |
| `test_two_dimensions_give_a_split_each_and_the_crossed_cells_give_effects_only` | Three platforms and two countries, where Web has users in the current week only and Android has none in the base week in the rest of the world: the splits come in the order platform, country, crossed cells, total; the wholes are typed in full (platform 0 values beyond the top, 0.043815, -0.088259, `yes` and `platform=Web`; country 0, -0.028889, -0.015556, `no` and `none`; crossed 0.066667, -0.111111, `yes` and the three cells that have users in one week only, with no count of values beyond the top), then the effects of the table; the crossed cells hold the whole and no row; and the reversal is a blocker of the platform split and of the crossed cells, each with its place and its text, and of no other. | A crossed cell given a row of its own or a count of values beyond the top, a segment of one week only left out of entry and exit, a reversal blocker for a dimension that has no reversal or none for the crossed cells. |
| `test_a_ratio_dimension_keeps_its_ten_largest_segments_and_folds_the_rest` (4 rows) | Four tables of platforms through `prepare`, each with ten that have 90 installs in both weeks and 4 to 16 more returns in the current week (so that the rate terms, and the ranks, come in the order of the rises). With two more, p05 and p02, the first table has twelve values: p05 has the rate term of p04, the tenth, so that the name decides the cut, and p02 has installs in the current week only and half a user among its returns. The platform split is typed in full: the whole (2 values beyond the top, rate effect 0.085500, mix effect -0.089100, reversal `yes`, entry and exit `platform=p02`, all of them over the twelve rows), the ten largest with ranks 1 to 10 in that order and then `platform=(other)` with its 12 entries (the counts 50.0, 79.5, 100.0 and 350.0, a change of the denominator of 250.0 or 250.00 percent, rates of 50.00 and 22.71 with a change of -0.272857, the rate term 0.003600, which is the sum of those of p05 and p02, and the shares 10.0 and 28.0) and with no rank; and the blocker `segments_outside_top` of platform, `platform has 12 values; 2 are outside the top 10`. In the second table the two beyond the top have installs in the current week only and in the third in the base week only: the rest has no denominator in one window and takes the rate of the other (a change of 0.000000, in the second with no percent change of its denominator and in the third with -100.00), and the blocker is still given. The fourth table has ten values: no `(other)`, 0 values beyond the top, no blocker. | A ratio dimension that writes every segment, so that its entries grow with its values; the ten largest taken in name order, or a tie at the cut decided by anything but the name; the rest written with a rank, or not written; its rates the sum or the mean of those of its rows and not the rates of the sums, a window with no denominator giving it a rate of 0 or a division by zero, its rate term or its shares not the sums of those of its rows, its counts whole when one count of the table is not; the effects, the flag or entry and exit of the dimension taken over the top alone; a count of values beyond the top that is wrong; a row for the rest written when the dimension has exactly ten values; a blocker that is not given for values beyond the top, or given for none, or in other words. |
| `test_the_tables_print_every_row_of_a_ratio_split_with_its_effects_beneath` | The two-dimension table of the third test as the table functions print it, compared line for line: the movement in the columns of a rate (`base %`, `current %`, `change (x100 = pp)`); each split as a table of 14 columns (the dimension and the 13 statistics) with a row for each segment in rank order (Web, which has no users in the base week, has `n/a` for the percent change of its denominator, the rate of the current week for both of its rates and 0.0 for its share of the base), then one line of its whole (rate effect, mix effect, reversal, entry and exit and the number of values beyond the top, 0 for both) and, after a reversal, the reading rule `the overall rate moves against the rate of every segment: read the splits as marginal`; the crossed cells as one line of effects, with the rule; and the effects of the numerator and the denominator as the last line. | The columns of an additive headline over a rate, a unit missing from a head, a percent divided by zero, a segment of one week only that keeps a rate of 0, a split with no effects under it or with no count of values beyond the top, the rule printed under a split that is no reversal or missing under one that is, the crossed cells printed as a table of rows. |
| `test_the_tables_print_the_rows_beyond_the_top_from_the_typed_rows_and_not_the_rest` | The table of twelve platforms of the fourth test as the table function prints it: a row for each of the 12 platforms in rank order, the ten largest and then p05 and p02, and no row for `(other)`; the first row and the last two typed in full, with the counts to one decimal in every row (the half user of p02, which is beyond the top, decides) and `n/a` for the percent change of the denominator of p02, which has no users in the base week; and the line of the whole ending `values beyond the top: 2`. | A printed table that stops at the ten largest, or prints the rest as a row, so that the rows that contract 10 says the table holds are not in it; a row beyond the top with its counts cut to whole numbers or its percent change divided by zero; a split that does not say how many values lie beyond its top. |
| `test_a_segment_name_from_the_file_cannot_change_the_structure_of_a_ratio_table` | A segment whose name is `a`, a vertical bar and `b`, with users in the current week only: the head, the rule and the two segments all keep their 14 cells, the row of that segment begins with its name written as text (the bar escaped), and the line of the whole holds the same name after `entry and exit: platform=`. | A name from a file that splits a row of the table into more cells or ends a cell of the line. |
| `test_a_failed_check_withholds_the_entries_of_a_ratio_table_and_every_printed_cell_says_so` | The table of twelve platforms with `data_through: 2026-11-28 12:00`, which fails the partial-window check: every movement and split entry has no text and is withheld, the count of values beyond the top and the entries of `platform=(other)` among them; no reversal blocker and no blocker for values beyond the top stand (a flag that nothing says is no reversal, and a count that nothing says is no value beyond the top); every cell of the 12 rows, the two beyond the top included, the line of the whole and the line of the effects of the table say `withheld (check failed: partial window)`; and no reading rule is printed. | A figure of a ratio table printed though a failed check withholds it, a row beyond the top printed from the typed results with its figures, a cell that does not say why, a blocker or a rule made from a flag or a count that is withheld. |
| `test_a_funnel_that_is_not_nested_fails_the_rows_check_and_offers_fix_tracking` | A funnel in which more users bought than reached the checkout fails `rows_complete` with its reason typed in full (`2026-W48 (total): Purchase has more users than Checkout`), `fix_tracking` is offered, and the movement and the funnel table say `withheld (check failed: missing or duplicate rows)` in every cell. | A funnel that is not nested analysed as if it were, a failed check that offers no way to mend the tracking, funnel cells that are printed or that do not say why they are not. |
| `test_a_table_that_gives_no_rate_asks_a_question_instead_of_failing` (4 rows) | A window with no denominator, a funnel whose first step has no users, a funnel of seven steps and a funnel table whose header names no steps each end the run as `needs_answers` with one question, typed in full (its kind, its path and its words), and no computed results. | A table that gives no rate refused as a bad input (an `InputError`, status 2, with no question to answer), or a question whose words do not say what to give. |
| `test_the_day_series_of_a_ratio_table_reaches_the_computed_results` | A table of fourteen days of iOS and Android: the day series of the computed results holds `all` (7/20 in each day of the base week, 9/20 in the current week) and `platform=iOS` (1/2, then 3/5). | A series of days that the arithmetic gives and `prepare` does not hand on, which the range and onset of a later task would find empty. |
| `test_the_ledger_of_the_case_keeps_the_ids_it_had_before_the_ratio_families_were_written` | The case (file set A, an additive headline) through `prepare`: the first entry of each family keeps its id (E1 the lines of the files, E21 parameters, E41 window, E51 check, E61 movement, E65 split), the last entry is E118, the change of the headline is E64, iOS's share of the change is E73, and the gates hold no `reversal` blocker. | An entry written for an additive table that only a ratio has (a reversal flag, an effect of the whole table), which would move the id of every entry after it in a ledger that the model reads by id. |
| `test_the_command_prints_what_a_planted_cause_of_a_ratio_leaves_in_the_effects` (2 rows) | The command on two tables, read back from `diagnosis.md`: two platforms that offset each other (iOS -20 points and Android +20 with the same installs: 50.00 to 50.00, no change, Android's rate term 0.100000 and iOS's -0.100000, both effects 0.000000, no reversal); and the first test's table, whose total falls although both platforms rose. Each ends with status 0 and prints its lines; only the second prints `- reversal: platform: the overall rate moves against the rate of every segment: read the splits as marginal. Clears with: none: a reading rule, the splits are marginal.` and the rule under its table. | A command that fails on a ratio table, a change or an effect of exactly zero that the entries hold and the report leaves out, a reversal blocker printed for a table that has none or missing for one that has, a blocker that says wrongly what clears it. |
| `test_the_command_prints_the_contribution_of_each_step_of_a_funnel` | The command on a funnel of four steps (1,000, 600, 300 and 150 users in the base week; 1,000, 500, 300 and 180 in the current week) and a header with `funnel_steps`: status 0, the end-to-end row (15.00, 18.00, 0.030000), and the funnel table as a head, a rule and one row each for Signup, Checkout and Purchase (rates 60.00 and 50.00, 50.00 and 60.00, 50.00 and 60.00; contributions -0.030333, 0.030167 and 0.030167), in the order of the funnel, which is not the order of the names, in a section of its own between What moved and Not shown. | A funnel that the report leaves out or puts in another place, a step missing or in another order, a contribution under another step's name, the first step given a row. |

`tests/test_ratio_pipeline.py`, the entries and the tables:

<!-- file: analyst-iv-diagnose/tests/test_ratio_pipeline.py -->
```python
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
from analyst_iv.problems import Question
from analyst_iv.repair import DEFAULT_MAX_REPAIRS

from analyst_iv_diagnose import tables
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.locations import FAMILY_ORDER, family_of, make, parse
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

    entries = list(run.ledger)
    first = {}
    for entry in entries:
        first.setdefault(family_of(entry.location), entry.id)
    assert first == {
        None: "E1",  # the lines of the files
        "parameters": "E21",
        "window": "E41",
        "check": "E51",
        "movement": "E61",
        "split": "E65",
    }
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
```

`tests/test_planted_ratio.py`, the command:

<!-- file: analyst-iv-diagnose/tests/test_planted_ratio.py -->
```python
"""Two planted causes of a ratio, and a funnel, through the command: what each leaves in
diagnosis.md.

The tables are written here, as the files of a run, and the report is read back as a person reads
it. The tables and the figures of the printed lines are typed by hand, apart from the code; what
each table function prints in full is tested in test_ratio_pipeline.py. Nothing needs a network, a
key or a model.
"""

import pytest

from analyst_iv_diagnose.cli import main
from tests.test_ratio_pipeline import (
    D1,
    FUNNEL_HEADER,
    LATER,
    NESTED,
    RATIO_HEADER,
    REVERSAL,
    WINDOW,
    M,
    funnel_csv,
    ratio_csv,
    row,
)

# iOS loses 20 points of retention and Android gains them, with the same installs on both.
OFFSET = ratio_csv(
    ("platform",),
    [("iOS", 60, 100), ("Android", 40, 100)],
    [("iOS", 40, 100), ("Android", 60, 100)],
)
BLOCKER = (
    f"- reversal: platform: {REVERSAL}. Clears with: none: a reading rule, the splits are marginal."
)

PLANTED = [
    pytest.param(
        OFFSET,
        [
            row(M, WINDOW, "50.00", "50.00", "0.000000"),
            row(
                *["Android", "40", "60", "100", "100", "0", "0.00", "40.00", "60.00"],
                *["0.200000", "0.100000", "50.0", "50.0", "1"],
            ),
            row(
                *["iOS", "60", "40", "100", "100", "0", "0.00", "60.00", "40.00"],
                *["-0.200000", "-0.100000", "50.0", "50.0", "2"],
            ),
            "rate effect (x100 = pp): 0.000000; mix effect (x100 = pp): 0.000000; "
            "reversal: no; entry and exit: none; values beyond the top: 0",
        ],
        False,
        id="two-segments-offset-each-other",
    ),
    pytest.param(
        D1,
        [
            row(M, WINDOW, "37.50", "35.41", "-0.020846"),
            "rate effect (x100 = pp): 0.009053; mix effect (x100 = pp): -0.029900; "
            "reversal: yes; entry and exit: none; values beyond the top: 0",
            REVERSAL,
            BLOCKER,
        ],
        True,
        id="the-total-moves-against-every-segment",
    ),
]


def report(folder, header, table):
    """The status of the command on a header and a breakdown, and the lines of its report."""
    (folder / "header.md").write_text(header)
    (folder / "breakdown.csv").write_text(table)
    out = folder / "out"
    status = main(
        [
            *["diagnose", "--header", str(folder / "header.md")],
            *["--breakdown", str(folder / "breakdown.csv"), "--no-model", "--out", str(out)],
        ]
    )
    written = out / "diagnosis.md"
    return status, written.read_text(encoding="utf-8").splitlines() if written.exists() else []


@pytest.mark.parametrize(("table", "printed", "reversal"), PLANTED)
def test_the_command_prints_what_a_planted_cause_of_a_ratio_leaves_in_the_effects(
    tmp_path, table, printed, reversal
):
    status, lines = report(tmp_path, RATIO_HEADER, table)

    assert status == 0
    assert [line for line in printed if line not in lines] == []
    # the blocker is a line of Not shown, and only a table whose total moves against its segments
    # has it
    assert [line for line in lines if line.startswith("- reversal:")] == (
        [BLOCKER] if reversal else []
    )


def test_the_command_prints_the_contribution_of_each_step_of_a_funnel(tmp_path):
    status, lines = report(tmp_path, FUNNEL_HEADER, funnel_csv(NESTED, LATER))

    assert status == 0
    assert row("Purchase conversion", WINDOW, "15.00", "18.00", "0.030000") in lines
    # the table is the whole of its section, between what moved and what is not shown
    start = lines.index("## Funnel") + 2
    assert lines[start : start + 5] == [
        row("step", "rate base %", "rate current %", "contribution (x100 = pp)"),
        row(*["---"] * 4),
        row("Signup", "60.00", "50.00", "-0.030333"),
        row("Checkout", "50.00", "60.00", "0.030167"),
        row("Purchase", "50.00", "60.00", "0.030167"),
    ]
    headings = [line for line in lines if line.startswith("## ")]
    assert (
        headings.index("## What moved")
        < headings.index("## Funnel")
        < headings.index("## Not shown")
    )
```

### Step 2 — run them and watch them fail

```bash
# expect: fail
python -m pytest tests/test_ratio_pipeline.py tests/test_planted_ratio.py -q
```

The first of the failures:

```text
    def test_a_ratio_table_needs_no_aggregation_and_gives_the_entries_of_its_splits_and_effects(
        tmp_path,
    ):
>       run = prepared(tmp_path, RATIO_HEADER, D1)
              ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

tests/test_ratio_pipeline.py:249: 
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 
tests/test_ratio_pipeline.py:172: in prepared
    return prepare(written(folder, header, breakdown))
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
src/analyst_iv_diagnose/diagnose.py:132: in prepare
    ledger = parsed.extended(facts(computed))
                             ^^^^^^^^^^^^^^^
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ 

computed = Computed(header=Header(metric='Day-1 retention of installs', headline='breakdown', definition='installs that return on...e=None, events=(), relations=(), candidates=(), coverage=None, lifecycle=None, retention=(), installs=(), contrasts=())

    def facts(computed: Computed) -> tuple[Fact, ...]:
        """Every family but `gate`, in the family order; the ranges of the total and the looks too."""
        for name, family in NOT_YET.items():
            if getattr(computed, name):
>               raise ValueError(
                    f"{name} holds results of the {family} family, written by a later step"
                )
E               ValueError: ratio holds results of the split family, written by a later step

src/analyst_iv_diagnose/computed_table.py:182: ValueError
```

One of the four tables that give no rate, which is still refused as a bad input:

```text
        checks = run_checks(header, windows, breakdown)
        stopped = replace(stopped, checks=checks)
        try:
            analysis = analyse(breakdown, windows, header)
        except ValueError as error:  # the table cannot give what the header asks of it
>           raise InputError(str(error)) from error
E           analyst_iv.errors.InputError: the denominator of 2026-11-16..2026-11-22 is 0, so no rate is defined

src/analyst_iv_diagnose/diagnose.py:120: InputError
```

and the summary:

```text
=========================== short test summary info ============================
FAILED tests/test_ratio_pipeline.py::test_a_ratio_table_needs_no_aggregation_and_gives_the_entries_of_its_splits_and_effects
FAILED tests/test_ratio_pipeline.py::test_counts_that_are_not_whole_numbers_are_written_to_one_decimal_in_every_dimension
FAILED tests/test_ratio_pipeline.py::test_two_dimensions_give_a_split_each_and_the_crossed_cells_give_effects_only
FAILED tests/test_ratio_pipeline.py::test_a_ratio_dimension_keeps_its_ten_largest_segments_and_folds_the_rest[the-rest-holds-a-platform-of-one-week]
FAILED tests/test_ratio_pipeline.py::test_a_ratio_dimension_keeps_its_ten_largest_segments_and_folds_the_rest[the-rest-has-no-installs-in-the-base-week]
FAILED tests/test_ratio_pipeline.py::test_a_ratio_dimension_keeps_its_ten_largest_segments_and_folds_the_rest[the-rest-has-no-installs-in-the-current-week]
FAILED tests/test_ratio_pipeline.py::test_a_ratio_dimension_keeps_its_ten_largest_segments_and_folds_the_rest[ten-platforms-have-no-rest]
FAILED tests/test_ratio_pipeline.py::test_the_tables_print_every_row_of_a_ratio_split_with_its_effects_beneath
FAILED tests/test_ratio_pipeline.py::test_the_tables_print_the_rows_beyond_the_top_from_the_typed_rows_and_not_the_rest
FAILED tests/test_ratio_pipeline.py::test_a_segment_name_from_the_file_cannot_change_the_structure_of_a_ratio_table
FAILED tests/test_ratio_pipeline.py::test_a_failed_check_withholds_the_entries_of_a_ratio_table_and_every_printed_cell_says_so
FAILED tests/test_ratio_pipeline.py::test_a_funnel_that_is_not_nested_fails_the_rows_check_and_offers_fix_tracking
FAILED tests/test_ratio_pipeline.py::test_a_table_that_gives_no_rate_asks_a_question_instead_of_failing[a-window-with-no-denominator]
FAILED tests/test_ratio_pipeline.py::test_a_table_that_gives_no_rate_asks_a_question_instead_of_failing[a-funnel-whose-first-step-has-no-users]
FAILED tests/test_ratio_pipeline.py::test_a_table_that_gives_no_rate_asks_a_question_instead_of_failing[a-funnel-of-seven-steps]
FAILED tests/test_ratio_pipeline.py::test_a_table_that_gives_no_rate_asks_a_question_instead_of_failing[a-funnel-with-no-step-names]
FAILED tests/test_ratio_pipeline.py::test_the_day_series_of_a_ratio_table_reaches_the_computed_results
FAILED tests/test_planted_ratio.py::test_the_command_prints_what_a_planted_cause_of_a_ratio_leaves_in_the_effects[two-segments-offset-each-other]
FAILED tests/test_planted_ratio.py::test_the_command_prints_what_a_planted_cause_of_a_ratio_leaves_in_the_effects[the-total-moves-against-every-segment]
FAILED tests/test_planted_ratio.py::test_the_command_prints_the_contribution_of_each_step_of_a_funnel
20 failed, 1 passed in 0.XXs
```

Twenty rows fail and one passes, which is the right outcome: `facts` still refuses a ratio, an effect and a funnel result as results of a later step (the first quote; the four rows of the top and the rest fail on the same refusal), the four refusals of the arithmetic still end the run as input errors (the second quote is one of the four), and the command ends with status 3 on both kinds of table. The row that passes is the one of the ids of the case, which holds before this task and has to hold after it.

### Step 3 — write the implementation

`facts` writes a ratio table as the typed results hold it: for each dimension the whole (the number of values beyond the top, the rate effect and the mix effect, the reversal flag and the segments of one window only, all taken over every row of the split), then a row of 13 entries for each of the ten largest segments in rank order (a percent change of a denominator that was 0 has no entry) and, when the dimension has more values than that, the rest as one row `<dimension>=(other)` (contract 3.1: the largest are those with the greatest `abs(rate_term_pp)`, and ties go by name); for the crossed cells the whole, with no count of values beyond the top, and nothing else; and, under `(total)`, the effects of the numerator and of the denominator; the funnel family gives each step but the first its two rates and its contribution. The rest has the entries of a segment but its rank: its counts and its shares are the sums of the rows it holds, its two rates are those of the sums (a window in which it has no denominator takes the rate of the other window, as contract 4.5 has it for a segment of one window) and its rate term is the sum of the terms of its rows. The counts of a table are written with no decimal when every one is a whole number and with one decimal when any is not, the rows beyond the top counted, so that a column never mixes the two. `tables.py` prints the same entries (the movement in the columns of a rate; each ratio split as a table of every row, the ten largest from the entries and the rows beyond the top from the typed results, which `ratio_cells` gives the text that their entries would hold, and with no row for the rest, and beneath it the effects, the number of values beyond the top and, after a reversal, the reading rule; the crossed cells and the effects of the table as one line each; and the funnel as a table that `report.py` puts between Where and Not shown), `gates.py` reads the reversal flag of each dimension, the crossed cells included, as a blocker that clears with a reading rule and asks for no input, and the count of values beyond the top of a ratio dimension as the blocker `segments_outside_top` of contract 9.5, which clears with nothing since the printed table holds every row, and `diagnose.py` turns the four refusals of the arithmetic into questions.

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py -->
```python
"""Typed results to `Fact`s, in the fixed order of the families, with withholding and top cuts.

The one place a result becomes an entry. Ids are assigned by the Ledger, never typed in code;
code finds an entry by its location.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from typing import Final

from analyst_iv.ledger import Fact, Ledger
from analyst_iv.vocab import Unit

from analyst_iv_diagnose.decompose import (
    AdditiveRow,
    AdditiveSplit,
    FunnelStep,
    Movement,
    RatioRow,
    RatioSplit,
    TotalEffects,
)
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.locations import (
    FAMILIES,
    FAMILY_ORDER,
    family_of,
    make,
    parse,
    stat_class,
)
from analyst_iv_diagnose.parameters import PARAMETERS, SHARE_FLOOR, TOP_SEGMENTS, EntryClass
from analyst_iv_diagnose.periods import DateRange, Windows
from analyst_iv_diagnose.quality import WITHHOLDS, Check

FILE: Final[str] = "analyst-iv-diagnose"  # the `file` of every computed entry


@dataclass(frozen=True, kw_only=True)
class Computed:
    """Every typed result of one run. The fields of the later families default to empty."""

    header: Header
    windows: Windows
    checks: tuple[Check, ...]
    movements: tuple[Movement, ...] = ()  # the headline's, then the other metric's at each age
    additive: tuple[AdditiveSplit, ...] = ()
    ratio: tuple[RatioSplit, ...] = ()
    total_effects: TotalEffects | None = None
    funnel: tuple[FunnelStep, ...] = ()
    daily: Mapping[str, Mapping[date, Fraction]] = field(default_factory=dict)  # "all", "dim=value"
    # The range entry sets beyond the total's pair: the log's scopes, the retention totals.
    ranges: tuple[object, ...] = ()
    premise: object | None = None
    events: tuple[object, ...] = ()
    relations: tuple[object, ...] = ()
    candidates: tuple[object, ...] = ()
    coverage: object | None = None
    lifecycle: tuple[object, ...] | None = None
    retention: tuple[object, ...] = ()
    installs: tuple[object, ...] = ()
    contrasts: tuple[object, ...] = ()


# A field of Computed that a later step turns into entries, and the family of those entries. A
# result given in one of them is refused: leaving it out of the ledger without a word would move
# the ids of every later entry when that step comes.
NOT_YET: Final[Mapping[str, str]] = {
    "ranges": "range",
    "premise": "premise",
    "events": "event",
    "relations": "relation",
    "candidates": "candidates",
    "coverage": "coverage",
    "lifecycle": "lifecycle",
    "retention": "retention",
    "installs": "installs",
    "contrasts": "contrast",
}

# For each numeric class: the decimals written, the factor from the result to the number written
# (a percent is the fraction times 100), the `Fact.unit` and the unit in words of the label.
_CLASSES: Final[Mapping[EntryClass, tuple[int, int, Unit | None, str]]] = {
    "cnt": (0, 1, None, "number"),
    "val": (1, 1, None, "number"),
    "pct2": (2, 100, "percent", "percent"),
    "pct1": (1, 100, "percent", "percent"),
    "pp": (6, 1, "pp", "percentage points"),
    "p4": (4, 1, None, "number"),
    "ratio2": (2, 1, None, "number"),
    "day": (0, 1, None, "days"),
}
_WINDOW_WORDS: Final[Mapping[str, str]] = {
    "W1": "current against base",
    "W0": "base against the window before it",
}
_PARAMETER_CLASS: Final[Mapping[str, EntryClass]] = {p.name: p.klass for p in PARAMETERS}
_DAY_PAIR: Final[str] = " (a day against the same weekday a week earlier)"
_CROSSED: Final[str] = "(crossed)"
# The statistics of a crossed cell; a dimension's segment has them all.
_CROSSED_STATS: Final[frozenset[str]] = frozenset({"change", "own_change_pct", "share_of_change"})
_BLANK: Final[str] = ""  # a value written as an entry with no text: a share under its floor
_SHARES: Final[frozenset[tuple[str, str]]] = frozenset({("split", "share_of_change")})


def number_fact(location: str, klass: EntryClass, value: Fraction | int | float) -> Fact:
    """A fact whose text, value and unit are those of the class; rounded half up once, here."""
    decimals, scale, unit, _ = _CLASSES[klass]
    exact = Decimal(repr(float(value))) * scale
    rounded = exact.quantize(Decimal(1).scaleb(-decimals), rounding=ROUND_HALF_UP)
    text = str(abs(rounded) if rounded == 0 else rounded)  # a zero has no sign
    return _fact(location, klass, text, float(text), unit)


def words_fact(location: str, text: str) -> Fact:
    """A fact of class `words`: a date, a phrase, `yes` or `no`."""
    return _fact(location, "words", text)


def _fact(
    location: str,
    klass: EntryClass,
    text: str,
    value: float | None = None,
    unit: Unit | None = None,
) -> Fact:
    return Fact(
        label=_label(location, klass),
        text=text,
        file=FILE,
        location=location,
        trust="computed",
        value=value,
        unit=unit,
    )


def label_of(location: str, *, windows: Windows) -> str:
    """The label: metric, segment, window in words, age, event and stat with its unit.

    The words of a window are the same for every pair of dates, so `windows` is not read."""
    loc = parse(location)
    if loc.kind == "parameters" and loc.keys["stat"] == "value":
        return _label(location, _PARAMETER_CLASS[loc.keys["name"]])
    return _label(location, stat_class(loc.kind, loc.keys["stat"]))


def _label(location: str, klass: EntryClass) -> str:
    keys = parse(location).keys
    seg, dim = keys.get("seg", "all"), keys.get("dim")
    stat = keys["stat"].replace("_", " ")
    parts = [
        keys.get("metric"),
        None if seg == "all" else seg,
        _WINDOW_WORDS.get(keys.get("win", "")),
        f"D{keys['age']}" if "age" in keys else None,
        keys.get("ev"),
        keys.get("name") or keys.get("step"),
        dim if dim is not None and (seg == "all" or dim in (_CROSSED, "(total)")) else None,
        stat if klass == "words" else f"{stat} ({_CLASSES[klass][3]})",
    ]
    return ", ".join(part for part in parts if part)


def top_cut[T](rows: Sequence[T], top: int) -> tuple[tuple[T, ...], int]:
    """The largest `top` rows and how many fall into `(other)`; rows are ranked already."""
    return tuple(rows[:top]), max(0, len(rows) - top)


def facts(computed: Computed) -> tuple[Fact, ...]:
    """Every family but `gate`, in the family order; the ranges of the total and the looks too."""
    for name, family in NOT_YET.items():
        if getattr(computed, name):
            raise ValueError(
                f"{name} holds results of the {family} family, written by a later step"
            )
    written: list[Fact] = []
    for family in FAMILY_ORDER:
        if family in _WRITERS:
            written += _WRITERS[family](computed)
    return tuple(written)


def withheld_ids(ledger: Ledger, computed: Computed) -> tuple[str, ...]:
    """The ids of the entries a failed check or a share floor withholds."""
    ids = []
    for entry in ledger:
        family = family_of(entry.location)
        if family is None:  # an entry parsed from an input has the file's own location
            continue
        keys = parse(entry.location).keys
        under_floor = not entry.text and (family, keys["stat"]) in _SHARES
        held = any(_held_back(check, family, keys.get("win")) for check in computed.checks)
        if under_floor or held:
            ids.append(entry.id)
    return tuple(ids)


def _held_back(check: Check, family: str, win: str | None) -> bool:
    """Whether this check withholds an entry of this family and window: only a failed check has
    families to withhold, and an entry with no window (the contrast) is withheld whole."""
    scope = WITHHOLDS[check.name].windows
    return family in check.withholds and (
        scope == "every" or (scope == "W1" and win in ("W1", None))
    )


def _entries(
    kind: str,
    keys: Mapping[str, str],
    values: Mapping[str, object],
    *,
    rate: bool = False,
    whole: bool = True,
) -> list[Fact]:
    """The entries of one location: the statistics of the family that `values` holds, in the order
    of the family's list. A value of None is undefined and has no entry; `_BLANK` is an entry with
    no text. `rate` and `whole` pick the class of a statistic that has two."""
    written = []
    for stat in FAMILIES[kind].stats:
        value = values.get(stat)
        if value is None:
            continue
        location = make(kind, **keys, stat=stat)
        klass = stat_class(kind, stat, rate=rate, whole=whole)
        if value == _BLANK:
            written.append(_fact(location, klass, ""))
        elif klass == "words":
            written.append(words_fact(location, str(value)))
        else:
            assert isinstance(value, Fraction | int | float)
            written.append(number_fact(location, klass, value))
    return written


def _parameters(computed: Computed) -> list[Fact]:
    written = []
    for p in PARAMETERS:
        location = make("parameters", name=p.name, stat=p.stat)
        if isinstance(p.value, str):
            written.append(words_fact(location, p.text))
        else:
            written.append(number_fact(location, p.klass, p.value))
    return written


def _windows(computed: Computed) -> list[Fact]:
    windows, header = computed.windows, computed.header
    pair = _DAY_PAIR if windows.basis == "day_vs_week_earlier" else ""
    written = []
    for win, base, current in (
        ("W1", windows.base, windows.current),
        ("W0", windows.before, windows.base),
    ):
        values = {
            "dates": f"base {_dates(base)}; current {_dates(current)}{pair}",
            "basis": f"{windows.basis}{pair}",
            "length_days": current.days,
            "as_of": header.as_of.isoformat(),
            "data_through": header.data_through,
            "time_zone": header.time_zone,
        }
        written += _entries("window", {"win": win}, values)
    return written


def _dates(window: DateRange) -> str:
    label = window.week_label()
    return window.iso() if label is None else f"{window.iso()} ({label})"


def _checks(computed: Computed) -> list[Fact]:
    written = []
    for check in computed.checks:
        text = (
            "passed"
            if check.state == "passed"
            else f"{check.state}: {check.reason}; checkable with: {check.needs}"
        )
        written += _entries("check", {"name": check.name}, {"state": text})
    count = Counter(check.state for check in computed.checks)
    totals = {
        "n_passed": count["passed"],
        "n_failed": count["failed"],
        "n_not_checkable": count["not_checkable"],
    }
    return written + _entries("check", {"name": "(all)"}, totals)


def _movements(computed: Computed) -> list[Fact]:
    written = []
    for movement in computed.movements:
        keys = {"metric": movement.metric, "win": "W1", "seg": "all"}
        if movement.age is not None:
            keys["age"] = str(movement.age)
        values = {
            "base": movement.base,
            "current": movement.current,
            "change": movement.change,
            "change_pct": movement.change_pct,
            "change_pp": movement.change_pp,
        }
        written += _entries("movement", keys, values, rate=movement.kind != "additive")
    return written


def _splits(computed: Computed) -> list[Fact]:
    keys = {"metric": computed.header.metric, "win": "W1"}
    written = []
    for split in computed.additive:
        written += _split(keys | {"dim": split.dim}, split)
    whole = _whole(computed.ratio)
    for ratio in computed.ratio:
        written += _ratio_split(keys | {"dim": ratio.dim}, ratio, whole)
    if computed.total_effects is not None:
        effects = {
            "numerator_effect_pp": computed.total_effects.numerator_effect_pp,
            "denominator_effect_pp": computed.total_effects.denominator_effect_pp,
        }
        written += _entries("split", keys | {"dim": "(total)", "seg": "all"}, effects)
    return written


def _split(keys: dict[str, str], split: AdditiveSplit) -> list[Fact]:
    """One split: the entries of the whole (a dimension's only), then each of the largest rows by
    rank, then the rest of the rows as `(other)`."""
    crossed = split.dim == _CROSSED
    kept, cut = top_cut(split.rows, TOP_SEGMENTS)
    written = []
    if not crossed:
        whole = {
            "residual": split.residual,
            "cuts": cut,
            "shares_withheld": "yes" if split.shares_withheld else "no",
        }
        written += _entries("split", keys | {"seg": "all"}, whole)
    for row in kept:
        values = _values(row) | {"rank": row.rank}
        written += _entries("split", keys | {"seg": row.seg}, _kept(values, crossed))
    if cut:
        other = _other(split, split.rows[len(kept) :])
        seg = "(other)" if crossed else f"{split.dim}=(other)"
        written += _entries("split", keys | {"seg": seg}, _kept(_values(other), crossed))
    return written


def _kept(values: Mapping[str, object], crossed: bool) -> dict[str, object]:
    return {stat: v for stat, v in values.items() if not crossed or stat in _CROSSED_STATS}


def _values(row: AdditiveRow) -> dict[str, object]:
    return {
        "base": row.base,
        "current": row.current,
        "change": row.change,
        "own_change_pct": row.own_change_pct,
        "contribution_pp": row.contribution_pp,
        # a share under its floor is an entry with no text, withheld with the failed checks'
        "share_of_change": _BLANK if row.share_of_change is None else row.share_of_change,
        "share_base": row.share_base,
        "share_current": row.share_current,
    }


def _other(split: AdditiveSplit, rest: Sequence[AdditiveRow]) -> AdditiveRow:
    """The rows beyond the top taken as one row, with each figure as the split takes it."""
    base = sum((row.base for row in rest), start=Fraction(0))
    current = sum((row.current for row in rest), start=Fraction(0))
    base_total = sum((row.base for row in split.rows), start=Fraction(0))
    current_total = sum((row.current for row in split.rows), start=Fraction(0))
    net = current_total - base_total
    change = current - base
    shared = not split.shares_withheld and abs(change) >= SHARE_FLOOR * abs(net)
    return AdditiveRow(
        seg=f"{split.dim}=(other)",
        base=base,
        current=current,
        change=change,
        own_change_pct=change / base if base else None,
        contribution_pp=change / base_total,
        share_of_change=change / net if shared else None,
        share_base=base / base_total,
        share_current=current / current_total,
        rank=0,  # the rest has no rank entry
    )


def _whole(splits: Sequence[RatioSplit]) -> bool:
    """Whether every count of the table is a whole number: then the counts are written as whole
    numbers, and else with one decimal, all of them alike."""
    return all(
        count.denominator == 1
        for split in splits
        for row in split.rows
        for count in (
            row.numerator_base,
            row.numerator_current,
            row.denominator_base,
            row.denominator_current,
        )
    )


def _ratio_split(keys: dict[str, str], split: RatioSplit, whole: bool) -> list[Fact]:
    """One ratio split: the entries of the whole (a dimension's cuts, then the two effects, the
    reversal flag and the segments of one window only, of every row), then each of the largest
    segments by rank, then the rest as `(other)`. The crossed cells have the whole, with no cuts,
    and nothing else."""
    crossed = split.dim == _CROSSED
    kept, cut = top_cut(split.rows, TOP_SEGMENTS)
    effects = {
        "cuts": None if crossed else cut,
        "rate_effect_pp": split.rate_effect_pp,
        "mix_effect_pp": split.mix_effect_pp,
        "reversal": "yes" if split.reversal else "no",
        "entry_exit": ", ".join(split.entry_exit) or "none",
    }
    written = _entries("split", keys | {"seg": "all"}, effects)
    if not crossed:
        for row in kept:
            written += _entries("split", keys | {"seg": row.seg}, _ratio_values(row), whole=whole)
        if cut:
            other = _ratio_other(split, split.rows[len(kept) :])
            values = _ratio_values(other) | {"rank": None}  # the rest has no rank entry
            written += _entries("split", keys | {"seg": other.seg}, values, whole=whole)
    return written


def _ratio_other(split: RatioSplit, rest: Sequence[RatioRow]) -> RatioRow:
    """The rows beyond the top taken as one row, with each figure as the split takes it: the counts
    and the shares add up, a rate is that of the sums (a window with no denominator takes the
    other window's rate), and the rate term is the sum of the terms."""

    def total(name: str) -> Fraction:
        return sum((getattr(row, name) for row in rest), start=Fraction(0))

    a0, a1 = total("numerator_base"), total("numerator_current")
    b0, b1 = total("denominator_base"), total("denominator_current")
    r0 = a0 / b0 if b0 else a1 / b1
    r1 = a1 / b1 if b1 else r0
    return RatioRow(
        seg=f"{split.dim}=(other)",
        numerator_base=a0,
        numerator_current=a1,
        denominator_base=b0,
        denominator_current=b1,
        rate_base=r0,
        rate_current=r1,
        rate_change_pp=r1 - r0,
        rate_term_pp=total("rate_term_pp"),
        share_base=total("share_base"),
        share_current=total("share_current"),
        rank=0,
    )


def ratio_cells(
    computed: Computed, dim: str, shown: Mapping[str, object]
) -> dict[str, dict[str, str]]:
    """The text that the entries of each row of the ratio split of a dimension hold, for the rows
    that are not among the `shown` segments (the ledger folds them into `(other)`); a statistic
    that is undefined is left out."""
    whole = _whole(computed.ratio)  # the class of the counts is the table's, decided once
    keys = {"metric": computed.header.metric, "win": "W1", "dim": dim}
    return {
        row.seg: {
            parse(fact.location).keys["stat"]: fact.text
            for fact in _entries("split", keys | {"seg": row.seg}, _ratio_values(row), whole=whole)
        }
        for split in computed.ratio
        if split.dim == dim
        for row in split.rows
        if row.seg not in shown
    }


def _ratio_values(row: RatioRow) -> dict[str, object]:
    change = row.denominator_current - row.denominator_base
    return {
        "numerator_base": row.numerator_base,
        "numerator_current": row.numerator_current,
        "denominator_base": row.denominator_base,
        "denominator_current": row.denominator_current,
        "denominator_change": change,
        # a segment that had no denominator in the base window has no percent change of it
        "denominator_change_pct": change / row.denominator_base if row.denominator_base else None,
        "rate_base": row.rate_base,
        "rate_current": row.rate_current,
        "rate_change_pp": row.rate_change_pp,
        "rate_term_pp": row.rate_term_pp,
        "share_base": row.share_base,
        "share_current": row.share_current,
        "rank": row.rank,
    }


def _funnel(computed: Computed) -> list[Fact]:
    """The rates of each step but the first and its contribution to the end-to-end change."""
    keys = {"metric": computed.header.metric, "win": "W1"}
    written = []
    for step in computed.funnel:
        values = {
            "rate_base": step.rate_base,
            "rate_current": step.rate_current,
            "contribution_pp": step.contribution_pp,
        }
        written += _entries("funnel", keys | {"step": step.step}, values)
    return written


_WRITERS: Final[Mapping[str, Callable[[Computed], list[Fact]]]] = {
    "parameters": _parameters,
    "window": _windows,
    "check": _checks,
    "movement": _movements,
    "split": _splits,
    "funnel": _funnel,
}
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py -->
```python
# copy: analyst-iv/src/analyst_iv/report.py
# same: _INVISIBLE=d82a69a7 _MARKS=0de9ed2b _LEAD=62f8c895 _escape=69999c8c escape_prose=9a8a9917
# same: _protect=0b5ddf45
# adapted: _controls=41f3cd3e _code=34cb4ae3
"""What code prints: the tables, lines and fixed texts of the report. Pure.

Every table is built from ledger entries read by location, so a table never shows a figure the
ledger does not hold. The one exception is `split_tables`, which prints the rows beyond the top
segments from the typed splits. A table returns its lines, with no heading: the report orders them.
A cell that holds a text from a file or a model is escaped, so that it cannot change the structure
of the table or of the page.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterator, Mapping, Sequence
from typing import Final

from analyst_iv.ledger import Entry, Ledger

from analyst_iv_diagnose.computed_table import Computed, number_fact, ratio_cells
from analyst_iv_diagnose.decompose import AdditiveRow, AdditiveSplit
from analyst_iv_diagnose.gates import REVERSAL_READING, Blocker, Gates, blockers_printed
from analyst_iv_diagnose.header import HEADER_KEYS, Header
from analyst_iv_diagnose.locations import family_of, make, parse, stat_class
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.periods import DateRange
from analyst_iv_diagnose.quality import CHECK_NAMES, SHORT_NAMES, WITHHOLDS

MARGINAL: Final[str] = "marginal: the other dimensions are free to shift"
_CROSSED: Final[str] = "(crossed)"
_TOTAL: Final[str] = "(total)"
_WINDOW_WORDS: Final[Mapping[str, str]] = {
    "W1": "current against base",
    "W0": "base against the window before it",
}
_DAY_PAIR: Final[str] = " (a day against the same weekday a week earlier)"
# The columns of the movement table: an additive headline's, and a ratio's or a funnel's.
_MOVEMENT_HEADS: Final[Mapping[str, str]] = {
    "base": "base",
    "current": "current",
    "change": "change",
    "change_pct": "change %",
}
_RATE_HEADS: Final[Mapping[str, str]] = {
    "base": "base %",
    "current": "current %",
    "change_pp": "change (x100 = pp)",
}
# The statistics of a segment of a split, in the order of the entries, and of a crossed cell.
_SPLIT_STATS: Final[Mapping[str, str]] = {
    "base": "base",
    "current": "current",
    "change": "change",
    "own_change_pct": "own change %",
    "contribution_pp": "contribution (x100 = pp)",
    "share_of_change": "share of change %",
    "share_base": "share of base %",
    "share_current": "share of current %",
    "rank": "rank",
}
_CROSSED_STATS: Final[tuple[str, ...]] = ("change", "own_change_pct", "share_of_change")
_WHOLE_STATS: Final[tuple[str, ...]] = ("residual", "cuts", "shares_withheld")
# The same for a ratio's segment, then what a ratio split or its crossed cells say as a whole.
_RATIO_STATS: Final[Mapping[str, str]] = {
    "numerator_base": "numerator base",
    "numerator_current": "numerator current",
    "denominator_base": "denominator base",
    "denominator_current": "denominator current",
    "denominator_change": "denominator change",
    "denominator_change_pct": "denominator change %",
    "rate_base": "rate base %",
    "rate_current": "rate current %",
    "rate_change_pp": "rate change (x100 = pp)",
    "rate_term_pp": "rate term (x100 = pp)",
    "share_base": "share of base %",
    "share_current": "share of current %",
    "rank": "rank",
}
_EFFECTS: Final[Mapping[str, str]] = {
    "rate_effect_pp": "rate effect (x100 = pp)",
    "mix_effect_pp": "mix effect (x100 = pp)",
    "reversal": "reversal",
    "entry_exit": "entry and exit",
}
_BEYOND: Final[Mapping[str, str]] = {"cuts": "values beyond the top"}
_OVERALL: Final[Mapping[str, str]] = {
    "numerator_effect_pp": "numerator effect (x100 = pp)",
    "denominator_effect_pp": "denominator effect (x100 = pp)",
}
_FUNNEL_HEADS: Final[Mapping[str, str]] = {
    "rate_base": "rate base %",
    "rate_current": "rate current %",
    "contribution_pp": "contribution (x100 = pp)",
}

# ----------------------------------------------------------------------------- escaping

_INVISIBLE = ("Cc", "Zl", "Zp", "Cs")  # control, line breaks, surrogates
# Marks that open a link, an image, HTML, a code span, emphasis, a table cell, a quote or a
# character reference (&#x39; is a 9 to a renderer); an underscore only when it is not inside a
# word (so variant_b stays readable).
_MARKS = re.compile(r"[\\`*~\[\]<>|&]|(?<![^\W_])_|_(?![^\W_])")
# What starts a heading, a list item or a thematic break at the start of a line (CommonMark needs
# a space or the end of the line after a marker, so -3.5% and 0.5/0.5 are left as they are).
_LEAD = re.compile(r"^(?:#{1,6}(?=\s|$)|[-+](?=[\s-]|$)|\d{1,9}[.)](?=\s|$))")
# The characters that draw as nothing or as a blank: the ranges of default-ignorable code points of
# Unicode that hold a code point outside the format category (the Hangul fillers, which are
# letters, marks such as the variation selectors, and code points that are reserved), written once
# as ranges because the standard library has no such property; the format characters (category
# Cf: the soft hyphen, the zero-width space and joiners, the controls of the direction of text and
# the musical controls among them); and the Braille blank, a symbol that is drawn as a blank.
# Slice 1 keeps a longer table next to its reader of figures, which this project does not import:
# it lists the format characters too.
_IGNORABLE = frozenset(
    code
    for low, high in (
        (0x034F, 0x034F),  # combining grapheme joiner
        (0x115F, 0x1160),  # Hangul choseong and jungseong fillers
        (0x17B4, 0x17B5),  # Khmer inherent vowels
        (0x180B, 0x180F),  # Mongolian free variation selectors and vowel separator
        (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
        (0x3164, 0x3164),  # Hangul filler
        (0xFE00, 0xFE0F),  # variation selectors
        (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
        (0xFFF0, 0xFFF8),  # unassigned
        (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
    )
    for code in range(low, high + 1)
)
_BRAILLE_BLANK = "\N{BRAILLE PATTERN BLANK}"


def _is_blank(char: str) -> bool:
    """True for a character that draws as nothing or as a blank: a code point of the table, a format
    character (category Cf) or the Braille blank."""
    return ord(char) in _IGNORABLE or char == _BRAILLE_BLANK or unicodedata.category(char) == "Cf"


def _escape(char: str) -> str:
    """A character that is written by its number: \\uXXXX, and \\UXXXXXXXX above U+FFFF, where
    four digits after \\u would read as another character and a digit."""
    code = ord(char)
    return f"\\u{code:04x}" if code <= 0xFFFF else f"\\U{code:08x}"


def _controls(text: str) -> str:
    """Control, line-break and surrogate characters, and every character that draws as nothing or as
    a blank (`_is_blank`: zero-width and format characters, the Hangul fillers, variation selectors
    and the Braille blank), become \\uXXXX (\\UXXXXXXXX above U+FFFF)."""
    return "".join(
        _escape(char) if unicodedata.category(char) in _INVISIBLE or _is_blank(char) else char
        for char in text
    )


def escape_prose(text: str) -> str:
    """Make model or document text safe inside a Markdown line: it cannot change the structure."""
    text = _MARKS.sub(lambda found: "\\" + found.group(), text.strip())
    text = _LEAD.sub(lambda found: _protect(found.group()), text)
    return _controls(text)


def _protect(marker: str) -> str:
    """A backslash before a marker that would start a block (before the dot of 1.)."""
    return marker[:-1] + "\\" + marker[-1] if marker[0].isdigit() else "\\" + marker


def code_span(text: str) -> str:
    """A code span that holds the text whatever it contains: nothing inside can close it."""
    return "`" + _controls(text).replace("`", "'") + "`"


# ----------------------------------------------------------------------------- pieces of a table


def _table(heads: Sequence[str], rows: Sequence[Sequence[str]]) -> list[str]:
    """A pipe table: the heads, the rule under them and one line per row."""

    def line(cells: Sequence[str]) -> str:
        return "| " + " | ".join(cells) + " |"

    return [line(heads), line(["---"] * len(heads)), *(line(cells) for cells in rows)]


def _index(ledger: Ledger) -> dict[str, Entry]:
    return {entry.location: entry for entry in ledger}


def _entries_of(ledger: Ledger, family: str) -> Iterator[tuple[Entry, dict[str, str]]]:
    """The entries of one family with the keys of their locations, in ledger order."""
    for entry in ledger:
        if family_of(entry.location) == family:
            yield entry, parse(entry.location).keys


def _held_by(found: Mapping[str, Entry], family: str, win: str | None) -> str:
    """The short names of the failed checks that withhold the entries of this family and window,
    joined by commas; empty when no failed check does."""
    names = []
    for name in CHECK_NAMES:
        entry = found.get(make("check", name=name, stat="state"))
        rule = WITHHOLDS[name]
        if entry is None or not entry.text.startswith("failed:") or family not in rule.families:
            continue
        if rule.windows == "every" or (rule.windows == "W1" and win == "W1"):
            names.append(SHORT_NAMES[name])
    return ", ".join(names)


def _withheld(held: str, floor: str = "") -> str:
    """The word `withheld` and why: the failed checks, else the floor, else nothing."""
    why = f"check failed: {held}" if held else floor
    return f"withheld ({why})" if why else "withheld"


def _show(entry: Entry | None, held: str, floor: str = "") -> str:
    """The text of an entry as the ledger holds it (a figure, which no file can write); `n/a` when
    the ledger holds none; and when the entry has no text, `withheld` and why."""
    if entry is None:
        return "n/a"
    return _withheld(held, floor) if entry.withheld else entry.text


# ----------------------------------------------------------------------------- the Mapping block


def _range_words(window: DateRange) -> str:
    label = window.week_label()
    return window.iso() if label is None else f"{window.iso()} ({label})"


def mapping_block(header: Header, closed: object | None, *, header_source: str) -> list[str]:
    """The header as parsed, the windows, the basis. `closed`, the closed sets of the run, is not
    printed yet: nothing is, for a run that has no draft."""
    values: dict[str, str | None] = {
        "metric": header.metric,
        "headline": header.headline,
        "definition": header.definition,
        "current": header.current.iso(),
        "base": header.base.iso(),
        "basis": header.basis,
        "aggregation": header.aggregation,
        "as_of": header.as_of.isoformat(),
        "data_through": header.data_through,
        "time_zone": header.time_zone,
        "funnel_steps": " > ".join(header.funnel_steps),
    }
    if (retention := header.retention) is not None:
        values |= {
            "retention.metric": retention.metric,
            "retention.kind": retention.kind,
            "retention.return_event": retention.return_event,
            "retention.anchor_event": retention.anchor_event,
            "retention.denominator": retention.denominator,
            "retention.window_model": retention.window_model,
            "retention.lag_days": str(retention.lag_days),
            "retention.ages": ", ".join(str(age) for age in retention.ages),
        }
    if (players := header.players) is not None:
        values |= {"players.active": players.active, "players.first_seen": players.first_seen}
    lines = [f"- header (source: {code_span(header_source)})"]
    for key in HEADER_KEYS:
        if value := values.get(key):
            note = " (a label: nothing is converted)" if key == "time_zone" else ""
            lines.append(f"  - {key}: {escape_prose(value)}{note}")
    windows = (
        ("current", header.current),
        ("base", header.base),
        ("the window before it", header.base.shifted(-7)),
    )
    lines.append("- windows: " + "; ".join(f"{name} {_range_words(w)}" for name, w in windows))
    lines.append(
        f"- basis: {header.basis}{_DAY_PAIR if header.basis == 'day_vs_week_earlier' else ''}"
    )
    return lines


# ----------------------------------------------------------------------------- checks, parameters


def _check_text(text: str) -> tuple[str, str, str]:
    """The state, the reason and the input of a `check` entry: `passed`, or `<state>: <reason>;
    checkable with: <input>`."""
    if text == "passed":
        return text, "", ""
    state, _, rest = text.partition(": ")
    reason, _, needs = rest.rpartition("; checkable with: ")
    return state, reason, needs


def checks_table(ledger: Ledger) -> list[str]:
    """The `check` entries; each state names the input that would make it checkable."""
    found = _index(ledger)
    rows = []
    for name in CHECK_NAMES:
        state, reason, needs = _check_text(found[make("check", name=name, stat="state")].text)
        rows.append([SHORT_NAMES[name], state, escape_prose(reason), needs])
    passed, failed, unread = (
        found[make("check", name="(all)", stat=stat)].text
        for stat in ("n_passed", "n_failed", "n_not_checkable")
    )
    return [
        *_table(["check", "state", "reason", "checkable with"], rows),
        "",
        f"{passed} passed, {failed} failed, {unread} not checkable",
    ]


def parameters_table(ledger: Ledger) -> list[str]:
    """The `parameters` entries."""
    found = _index(ledger)
    rows = []
    for parameter in PARAMETERS:
        entry = found[make("parameters", name=parameter.name, stat=parameter.stat)]
        value = entry.text + ("%" if entry.unit == "percent" else "")
        rows.append([code_span(parameter.name), value, parameter.used_by, parameter.note])
    return _table(["name", "value", "used by", "note"], rows)


# ----------------------------------------------------------------------------- movement, splits


def movement_table(ledger: Ledger) -> list[str]:
    """The `movement` entries: one row for each metric and window, in the columns of a rate (the
    change in percentage points) when the ledger holds a change in points, else of an additive
    headline."""
    found = _index(ledger)
    rate = any(keys["stat"] == "change_pp" for _, keys in _entries_of(ledger, "movement"))
    heads = _RATE_HEADS if rate else _MOVEMENT_HEADS
    rows = []
    for metric, win in dict.fromkeys(
        (keys["metric"], keys["win"]) for _, keys in _entries_of(ledger, "movement")
    ):
        held = _held_by(found, "movement", win)
        cells = [
            _show(found.get(make("movement", metric=metric, win=win, seg="all", stat=stat)), held)
            for stat in heads
        ]
        rows.append([escape_prose(metric), _WINDOW_WORDS[win], *cells])
    return _table(["metric", "window", *heads.values()], rows)


def split_tables(ledger: Ledger, computed: Computed | None) -> list[str]:
    """Every row of each split, labelled marginal, the crossed cells last; for a ratio, the effects
    beneath each split (a dimension's end with the number of values beyond the top) and the effects
    of the numerator and the denominator at the end.
    A split with more values than the top is printed with each row beyond the top from `computed`
    in place of the row the ledger folds them into."""
    found = _index(ledger)
    splits: dict[str, dict[str, dict[str, Entry]]] = {}
    for entry, keys in _entries_of(ledger, "split"):
        splits.setdefault(keys["dim"], {}).setdefault(keys["seg"], {})[keys["stat"]] = entry
    held = _held_by(found, "split", "W1")
    typed = {split.dim: split for split in computed.additive} if computed else {}
    metric = computed.header.metric if computed else ""
    lines: list[str] = []
    for dim, segs in splits.items():
        if lines:
            lines.append("")
        if dim == _TOTAL:
            lines.append(f"no segments: {_effects(segs['all'], _OVERALL, held)}")
        elif "rate_effect_pp" in segs.get("all", {}):  # a ratio's split: its whole is its effects
            lines += _ratio_block(dim, segs, computed, held)
        else:
            lines += _split_block(dim, segs, typed.get(dim), held, metric)
    return lines


def _effects(whole: Mapping[str, Entry], stats: Mapping[str, str], held: str) -> str:
    """`<words>: <the text of the entry>; ...` for each statistic of a whole, `withheld` and why
    in place of the text of an entry that has none. The names of segments, which a file gives,
    are escaped."""
    return "; ".join(
        f"{words}: {escape_prose(_show(whole.get(stat), held))}" for stat, words in stats.items()
    )


def _ratio_block(
    dim: str,
    segs: Mapping[str, Mapping[str, Entry]],
    computed: Computed | None,
    held: str,
) -> list[str]:
    """A ratio split: a row for each segment in rank order, the rows beyond the top in place of the
    row the ledger folds them into, then the effects of the whole and the number of values beyond
    the top. The crossed cells have the effects only. The reading rule follows a reversal."""
    whole = segs["all"]
    crossed = dim == _CROSSED
    lines = [MARGINAL, ""]
    if crossed:
        lines.append(f"crossed cells (effects only): {_effects(whole, _EFFECTS, held)}")
    else:
        beyond = ratio_cells(computed, dim, segs) if computed else {}
        shown = {
            seg: [_show(cells.get(stat), held) for stat in _RATIO_STATS]
            for seg, cells in segs.items()
            if seg != "all"
        }
        if beyond:
            shown.pop(f"{dim}=(other)", None)
        for seg, cells in beyond.items():
            shown[seg] = [
                _withheld(held) if held else cells.get(stat, "n/a") for stat in _RATIO_STATS
            ]
        rows = [[escape_prose(seg.removeprefix(f"{dim}=")), *cells] for seg, cells in shown.items()]
        heads = [escape_prose(dim), *_RATIO_STATS.values()]
        lines += [*_table(heads, rows), "", _effects(whole, {**_EFFECTS, **_BEYOND}, held)]
    if whole["reversal"].text == "yes":
        lines += ["", REVERSAL_READING]
    return lines


def _split_block(
    dim: str,
    segs: Mapping[str, Mapping[str, Entry]],
    typed: AdditiveSplit | None,
    held: str,
    metric: str,
) -> list[str]:
    crossed = dim == _CROSSED
    stats = _CROSSED_STATS if crossed else tuple(_SPLIT_STATS)
    whole = segs.get("all", {})
    flag = whole.get("shares_withheld")
    # a dimension says in its own entries whether the gross floor holds back its shares; the
    # crossed cells say it in the typed split only, and without it the reason is not known
    gross = flag.text == "yes" if flag is not None else getattr(typed, "shares_withheld", None)
    floor = {None: "", True: "gross floor", False: "share floor"}[gross]
    shown = {
        seg: {
            stat: _show(entry, held, floor if stat == "share_of_change" else "")
            for stat, entry in cells.items()
        }
        for seg, cells in segs.items()
        if seg != "all"
    }
    if typed is not None:
        beyond = [row for row in typed.rows if row.seg not in segs]
        if beyond:
            shown.pop("(other)" if crossed else f"{dim}=(other)", None)
        for row in beyond:
            shown[row.seg] = _typed_cells(metric, typed, row, held, floor)
    rows = [
        [
            escape_prose(seg if crossed else seg.removeprefix(f"{dim}=")),
            *(cells.get(stat, "n/a") for stat in stats),
        ]
        for seg, cells in shown.items()
    ]
    heads = [escape_prose("cell" if crossed else dim), *(_SPLIT_STATS[stat] for stat in stats)]
    lines = [MARGINAL, "", *_table(heads, rows)]
    if not crossed:
        residual, cuts, shares = (_show(whole.get(stat), held) for stat in _WHOLE_STATS)
        lines += [
            "",
            f"residual: {residual}; values beyond the top: {cuts}; shares withheld: {shares}",
        ]
    return lines


def _typed_cells(
    metric: str, split: AdditiveSplit, row: AdditiveRow, held: str, floor: str
) -> dict[str, str]:
    """The cells of a row that has no entry: its figures written by the writer of the entries, a
    share under its floor withheld, and every cell withheld when a failed check holds the split."""
    cells = {}
    for stat in _SPLIT_STATS:
        value = getattr(row, stat)
        if held:
            cells[stat] = _withheld(held)
        elif value is None:
            cells[stat] = _withheld("", floor) if stat == "share_of_change" else "n/a"
        else:
            location = make("split", metric=metric, win="W1", dim=split.dim, seg=row.seg, stat=stat)
            cells[stat] = number_fact(location, stat_class("split", stat), value).text
    return cells


def funnel_table(ledger: Ledger) -> list[str]:
    """The `funnel` entries: a row for each step but the first. Empty when the run has no funnel."""
    found = _index(ledger)
    steps: dict[str, dict[str, Entry]] = {}
    for entry, keys in _entries_of(ledger, "funnel"):
        steps.setdefault(keys["step"], {})[keys["stat"]] = entry
    held = _held_by(found, "funnel", "W1")
    rows = [
        [escape_prose(step), *(_show(cells.get(stat), held) for stat in _FUNNEL_HEADS)]
        for step, cells in steps.items()
    ]
    return _table(["step", *_FUNNEL_HEADS.values()], rows) if rows else []


# ----------------------------------------------------------------------------- Not shown


def blocker_line(blocker: Blocker) -> str:
    """The line `- <code>: <text> Clears with: <input>.` that the final text must hold. The text
    ends in a full stop; the clearing input is the code's own words and keeps its code spans."""
    text = escape_prose(blocker.text)
    stop = "" if text.endswith(".") else "."
    return f"- {blocker.code}: {text}{stop} Clears with: {blocker.clears}."


def not_shown(gates: Gates) -> list[str]:
    """Every blocker with its clearing input."""
    return [blocker_line(blocker) for blocker in blockers_printed(gates)]
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py -->
```python
"""What code decides may be said: checks, ranges, blockers, the premise state, the allowed
actions, the seven conditions and the `gate` entries.

Check states are read from the `check` entries of the ledger, never passed in.
"""

from __future__ import annotations

import re
from collections.abc import Mapping
from dataclasses import dataclass
from fractions import Fraction
from typing import Final, Literal

from analyst_iv.ledger import Entry, Fact, Ledger

from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.parameters import TOP_SEGMENTS
from analyst_iv_diagnose.quality import (
    CHECK_NAMES,
    SHORT_NAMES,
    WITHHOLDS,
    Check,
    CheckName,
    CheckState,
)

Action = Literal[
    "provide_data",
    "rerun_when_complete",
    "fix_tracking",
    "monitor",
    "investigate",
    "run_check",
    "product_action",
]
ACTIONS: Final[tuple[Action, ...]] = (
    "provide_data",
    "rerun_when_complete",
    "fix_tracking",
    "monitor",
    "investigate",
    "run_check",
    "product_action",
)
BlockerCode = Literal[
    "check_failed",
    "check_not_checkable",
    "history_short",
    "five_percent_unreachable",
    "base_window_unusual",
    "reversal",
    "no_change_log",
    "relations_not_computed",
    "onset_not_located",
    "log_coverage",
    "overlaps",
    "experiment_ramp_overlaps",
    "new_players_not_read",
    "contrast_not_comparable",
    "cells_not_observable",
    "segment_sum_failed",
    "identities_failed",
    "shares_withheld",
    "no_segment_above_floor",
    "segments_outside_top",
    "lifecycle_basis",
    "time_of_year",
    "retention_no_history",
]
BLOCKER_CODES: Final[tuple[BlockerCode, ...]] = (
    "check_failed",
    "check_not_checkable",
    "history_short",
    "five_percent_unreachable",
    "base_window_unusual",
    "reversal",
    "no_change_log",
    "relations_not_computed",
    "onset_not_located",
    "log_coverage",
    "overlaps",
    "experiment_ramp_overlaps",
    "new_players_not_read",
    "contrast_not_comparable",
    "cells_not_observable",
    "segment_sum_failed",
    "identities_failed",
    "shares_withheld",
    "no_segment_above_floor",
    "segments_outside_top",
    "lifecycle_basis",
    "time_of_year",
    "retention_no_history",
)

# The reading rule of a reversal, as the blocker states it and as the tables print it.
REVERSAL_READING: Final[str] = (
    "the overall rate moves against the rate of every segment: read the splits as marginal"
)

# Each blocker code to (the text, with <placeholders> that code fills; the input that clears it).
TABLE_NOT_SHOWN: Final[Mapping[BlockerCode, tuple[str, str]]] = {
    "check_failed": (
        "the check <short name> failed: <reason>",
        "the corrected input",
    ),
    "check_not_checkable": (
        "the check <short name> could not be run: <reason>",
        "the input in the check's entry",
    ),
    "history_short": (
        "the headline has <n> earlier changes; fewer than <n_min> cannot be judged: history too "
        "short",
        "more earlier periods",
    ),
    "five_percent_unreachable": (
        "a 5% level needs 19 earlier changes and there are <n>",
        "19 earlier changes",
    ),
    "base_window_unusual": (
        "the base window is beyond all <n> earlier changes of its own",
        "a current window after the break: `--current` and `--base` moved by whole weeks "
        "(another base is out of version 1)",
    ),
    "reversal": (
        f"<dimension>: {REVERSAL_READING}",
        "none: a reading rule, the splits are marginal",
    ),
    "no_change_log": (
        "no change log was given and the headline is beyond all earlier changes",
        "`--changelog`",
    ),
    "relations_not_computed": (
        "a change log is given, but relations, the gate and product actions need an additive "
        "headline on 7-day windows",
        "none: relations, the gate and product actions need an additive headline on 7-day windows",
    ),
    "onset_not_located": (
        "the onset of <series> is not located: the move began on or just before the base "
        "window's first day",
        "`--current` and `--base` moved so that the base window starts before the fall",
    ),
    "log_coverage": (
        "The change log lists <N> events from <D1> to <D2>; it may be incomplete: a cause that "
        "is not logged cannot be found, and an event that precedes the movement is a filter "
        "result, not a finding.",
        "none: a standing caveat",
    ),
    "overlaps": (
        "<ev> has <overlaps> other events within <L> days of the onset, <overlaps_in_scope> in "
        "its scope",
        "none: the log's own completeness",
    ),
    "experiment_ramp_overlaps": (
        "<ev> (experiment_ramp) overlaps the onset",
        "its readout (`read_source experiment_readout`)",
    ),
    "new_players_not_read": (
        "new players were not read: the prediction new_players_move_with_movement is cannot_say",
        "a retention table (any cohort grain), or a players file on single-day windows",
    ),
    "contrast_not_comparable": (
        "<ev> has no retention contrast: fewer than <contrast_min_days> comparable cohort days "
        "a side",
        "retention cohorts for 7 days before and 7 days from the event's start, whole weeks",
    ),
    "cells_not_observable": (
        "<n> retention cells are not yet observable or provisional",
        "wait, or `retention.lag_days`",
    ),
    "segment_sum_failed": (
        "the rows of <dimension> do not add to the all row",
        "a corrected export",
    ),
    "identities_failed": (
        "a lifecycle identity fails",
        "a corrected players file",
    ),
    "shares_withheld": (
        "the shares of <dimension> are withheld: the net change is small against the gross "
        "movements",
        "none: a reading rule",
    ),
    "no_segment_above_floor": (
        "no segment of <dimension> reaches the share floor",
        'none: "no single segment accounts for the change"',
    ),
    "segments_outside_top": (
        "<dimension> has <v> values; <v - top_segments> are outside the top <top_segments>",
        "none: the printed table holds every row",
    ),
    "lifecycle_basis": (
        "lifecycle is not offered on this basis",
        "single-day windows or a weekly distinct headline",
    ),
    "time_of_year": (
        "time of year was not assessed",
        "not assessed: no annual seasonality or holiday model",
    ),
    "retention_no_history": (
        "the retention range cannot be judged: fewer than <n_min + 2> observable windows",
        "earlier cohorts at the declared age",
    ),
}


@dataclass(frozen=True, kw_only=True)
class Blocker:
    """Something code cannot read, with the input that would clear it."""

    code: BlockerCode
    text: str  # the template of TABLE_NOT_SHOWN with its placeholders filled
    clears: str  # "none: a reading rule" is a valid value
    where: str = ""  # the check, event, series or dimension it is about; "" for a standing one


@dataclass(frozen=True, kw_only=True)
class RangeView:
    """What the gates read of the headline's `range` entries."""

    position: object
    n: int
    p_min: Fraction | None
    base_position: object  # the base window's own rank
    base_window_unusual: bool


@dataclass(frozen=True, kw_only=True)
class Condition:
    """One of the seven conditions for one event."""

    number: int  # 1..7
    state: Literal["pass", "FAIL", "sentence", "order"]  # 5 is a sentence, 7 an order property
    text: str  # the reading printed after the state


@dataclass(frozen=True, kw_only=True)
class EventGate:
    """The gate of one logged event."""

    ev: str
    conditions: tuple[Condition, ...]  # 1..7
    state: str  # the words of `gate.state`
    open: bool  # conditions 1 to 4 and 6 hold and the cause kind has a product test
    rivals: tuple[object, ...]
    fits: tuple[object, ...]
    unread: tuple[str, ...]  # the not_checkable checks by short name, then the unread phrases
    line: str  # the gate line as printed before the draft


@dataclass(frozen=True, kw_only=True)
class Gates:
    """Everything the model may and may not say, decided by code."""

    checks: tuple[Check, ...]  # rebuilt from the `check` entries, never passed in
    range: RangeView
    blockers: tuple[Blocker, ...]
    premise_state: Literal["none", "no brief", "read"]
    actions: tuple[Action, ...]  # the actions the gates allow this run
    events: tuple[EventGate, ...]  # one per logged event; () without a log


# What a `check.state` entry reads: `passed`, or the state, the reason and the input that would
# make it checkable. A reason may hold a line break (it quotes a cell of the table).
_CHECK_TEXT: Final = re.compile(
    r"passed|(failed|not_checkable): (.*); checkable with: (.*)", re.DOTALL
)


def compute_gates(
    ledger: Ledger, *, header: Header, events: tuple[object, ...], has_brief: bool
) -> Gates:
    """Read every family but `gate` from the ledger; recomputed after any ledger edit."""
    checks = _checks(ledger)
    found = [*_check_blockers(checks), *_dimension_blockers(ledger), _blocker("time_of_year")]
    allowed = {check.action for check in checks}
    if any(check.state == "not_checkable" for check in checks):
        allowed.add("provide_data")
    return Gates(
        checks=checks,
        # the range of the headline is read from its entries once those exist
        range=RangeView(
            position=None, n=0, p_min=None, base_position=None, base_window_unusual=False
        ),
        # the codes in their order, the instances of one code in the order they were found
        blockers=tuple(sorted(found, key=lambda blocker: BLOCKER_CODES.index(blocker.code))),
        premise_state=_premise_state(ledger, has_brief),
        actions=tuple(action for action in ACTIONS if action in allowed),
        events=(),
    )


def gate_facts(gates: Gates) -> tuple[Fact, ...]:
    """Three `gate` entries per event (state, rival, unread), appended with Ledger.extended."""
    return ()  # no event has a gate yet


def blockers_printed(gates: Gates) -> tuple[Blocker, ...]:
    """The blockers whose lines the final text must hold, in the order of BLOCKER_CODES."""
    return gates.blockers


def _checks(ledger: Ledger) -> tuple[Check, ...]:
    """The checks as the entries say them, in CHECK_NAMES order."""
    entries = {entry.location: entry for entry in ledger}
    checks = []
    for name in CHECK_NAMES:
        entry = entries.get(make("check", name=name, stat="state"))
        if entry is None:  # a gate that cannot see a check must not read as clear
            raise ValueError(f"the ledger has no entry for the check {name}")
        checks.append(_check_of(name, entry.text))
    return tuple(checks)


def _check_of(name: CheckName, text: str) -> Check:
    found = _CHECK_TEXT.fullmatch(text)
    if found is None:
        raise ValueError(
            f"the entry of the check {name} reads {text!r}: expected passed, or failed or"
            " not_checkable with a reason and the input that would make it checkable"
        )
    word, reason, needs = found.groups()
    if word is None:
        return Check(name=name, state="passed", reason="", needs="", withholds=(), action=None)
    state: CheckState = "failed" if word == "failed" else "not_checkable"
    failed = state == "failed"
    return Check(
        name=name,
        state=state,
        reason=reason,
        needs=needs,
        withholds=WITHHOLDS[name].families if failed else (),
        action=WITHHOLDS[name].action if failed else None,
    )


def _blocker(
    code: BlockerCode,
    where: str = "",
    fill: Mapping[str, str] | None = None,
    clears: str | None = None,
) -> Blocker:
    """The blocker of a code: its text with the placeholders filled, and the input that clears it
    (the table's, or the one given)."""
    text, clearing = TABLE_NOT_SHOWN[code]
    for placeholder, value in (fill or {}).items():
        text = text.replace(f"<{placeholder}>", value)
    return Blocker(code=code, text=text, clears=clears or clearing, where=where)


def _check_blockers(checks: tuple[Check, ...]) -> list[Blocker]:
    found = []
    for check in checks:
        fill = {"short name": SHORT_NAMES[check.name], "reason": check.reason}
        if check.state == "failed":
            found.append(_blocker("check_failed", check.name, fill))
        elif check.state == "not_checkable":
            found.append(_blocker("check_not_checkable", check.name, fill, clears=check.needs))
    return found


def _dimension_blockers(ledger: Ledger) -> list[Blocker]:
    """What the current window's split by each dimension says of its shares, its rows and its
    reversal. A dimension whose entries hold no text (a failed check withheld them) says nothing,
    and nor do the crossed cells of an additive table, which have no entry for the whole."""
    splits: dict[str, dict[tuple[str, str], Entry]] = {}
    for entry in ledger:
        if family_of(entry.location) != "split":
            continue
        keys = parse(entry.location).keys
        if keys["win"] == "W1":
            splits.setdefault(keys["dim"], {})[(keys["seg"], keys["stat"])] = entry
    found = []
    for dim, entries in splits.items():
        fill = {"dimension": dim}
        reversal = entries.get(("all", "reversal"))
        if reversal is not None and reversal.text == "yes":
            found.append(_blocker("reversal", dim, fill))
        whole = entries.get(("all", "shares_withheld"))
        flag = whole.text if whole is not None else ""  # a ratio split has no shares
        if flag == "yes":
            found.append(_blocker("shares_withheld", dim, fill))
        elif flag:
            # the rest of the rows is no segment: it holds the rows that no segment of the top is
            shares = [
                entry
                for (seg, stat), entry in entries.items()
                if stat == "share_of_change" and seg != f"{dim}=(other)"
            ]
            if not any(entry.text for entry in shares):
                found.append(_blocker("no_segment_above_floor", dim, fill))
        beyond = entries.get(("all", "cuts"))  # none for the crossed cells; no text if withheld
        cuts = int(beyond.text) if beyond is not None and beyond.text else 0
        if cuts:
            values = TOP_SEGMENTS + cuts
            fill = {
                "dimension": dim,
                "v - top_segments": str(cuts),
                "v": str(values),
                "top_segments": str(TOP_SEGMENTS),
            }
            found.append(_blocker("segments_outside_top", dim, fill))
    return found


def _premise_state(ledger: Ledger, has_brief: bool) -> Literal["none", "no brief", "read"]:
    if not has_brief:
        return "no brief"
    read = any(family_of(entry.location) == "premise" for entry in ledger)
    return "read" if read else "none"
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/report.py -->
```python
# copy: analyst-iv/src/analyst_iv/report.py
# same: Status=0101f0dc _section=bc456fbe
# adapted: REPORT_VERSION=7037a113 OUTPUT_NAMES=b5f0f6c1 render_markdown=484cc32b
# adapted: _headline=0c9eaf4c _inputs=3b098966 _mapping=301a2daa _questions=f3c54726
# adapted: _attempt_line=5bc3679b _provenance=3b83793d _attempts_json=c0116453
# adapted: _gates_json=26ea81eb render_json=e9ce0edc missing_blockers=abb80feb
# adapted: write_outputs=381cde9b
"""The report: diagnosis.md and diagnosis.json from one Diagnosis, the check of the final text and
the files.

Every table is printed by `tables` from ledger entries; this module orders the sections and writes
a line of its own only where no table fits: the headline, Inputs, Questions, the lines that follow
the Mapping block and Provenance. A section is written only when it has something to put in it. A
string that a file wrote reaches the Markdown through `escape_prose` or `code_span`, and the JSON
holds it as it is. A run that stopped for answers prints what it knows.
"""

from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass
from fractions import Fraction
from pathlib import Path
from typing import Any, Final, Literal

from analyst_iv import __version__ as ANALYST_IV_VERSION
from analyst_iv.ledger import InputRecord, Ledger
from analyst_iv.problems import Question
from analyst_iv.repair import Attempt, AttemptLog

from analyst_iv_diagnose import __version__ as VERSION
from analyst_iv_diagnose.computed_table import Computed, number_fact, words_fact
from analyst_iv_diagnose.gates import EventGate, Gates
from analyst_iv_diagnose.header import HEADER_KEYS, Header
from analyst_iv_diagnose.locations import family_of, make
from analyst_iv_diagnose.parameters import Parameter
from analyst_iv_diagnose.tables import (
    checks_table,
    code_span,
    funnel_table,
    mapping_block,
    movement_table,
    not_shown,
    parameters_table,
    split_tables,
)
from analyst_iv_diagnose.tables import escape_prose as escape_prose  # re-exported

Status = Literal["ok", "trimmed", "needs_answers"]
REPORT_VERSION: Final[int] = 1
OUTPUT_NAMES: Final[tuple[str, str]] = ("diagnosis.md", "diagnosis.json")

_NO_MODEL: Final[str] = "no model: the premise and the draft were not requested"
# The kinds of run, by what the run did: what the headline says and what Provenance says.
_RUN_WORDS: Final[dict[str, str]] = {
    "stopped": "stopped: answers are needed",
    "no_model": _NO_MODEL,
    "live": "with a model",
    "replayed": "replayed from {origin} answers",
}
_ANSWER_WORDS: Final[dict[str, str]] = {
    "stopped": "none were used; the run stopped for answers.",
    "no_model": "none were asked (--no-model).",
    "live": "from a live model call; nothing was replayed.",
    "replayed": "replayed from {origin} replay files; no model was called.",
}
_PREMISE_WORDS: Final[dict[str, str]] = {
    "no brief": "no brief",
    "read": "read",
    "none": _NO_MODEL,  # a brief was given and no premise was read
}


@dataclass(frozen=True, kw_only=True)
class Diagnosis:
    """Everything one run produced and the report prints."""

    header: Header | None  # None when a question stopped the run before the header was usable
    records: tuple[InputRecord, ...]
    ledger: Ledger
    computed: Computed | None  # the typed splits: the printed table holds rows beyond the top
    gates: Gates | None
    closed: object | None  # the closed sets of a run that drafts
    kept: object | None  # the draft that passed the checks; None for a run that asked no model
    dropped: tuple[object, ...]  # the sentences that did not
    questions: tuple[Question, ...]
    logs: tuple[AttemptLog, ...]  # the premise task, then the draft
    parameters: tuple[Parameter, ...]  # the rows the run used: the 14 values, then the six lists
    no_model: bool
    replay_origin: str | None = None  # "hand-written", or None for a live run
    notes: tuple[str, ...] = ()  # what was not read, in words: `Inputs.notes`


# ----------------------------------------------------------------------------- Markdown


def _section(title: str, body: list[str]) -> list[str]:
    return [f"## {title}", "", *body, ""]


def render_markdown(diagnosis: Diagnosis) -> str:
    """The sections in order; a section is written only when it has something to put in it."""
    ledger = diagnosis.ledger
    sections = (
        ("Inputs", _inputs(diagnosis)),
        ("Mapping", _mapping(diagnosis)),
        ("Questions", _questions(diagnosis)),
        ("Data checks", checks_table(ledger) if _holds(ledger, "check") else []),
        ("Parameters", parameters_table(_parameter_ledger(diagnosis.parameters))),
        ("What moved", movement_table(ledger) if _holds(ledger, "movement") else []),
        ("Where", split_tables(ledger, diagnosis.computed)),
        ("Funnel", funnel_table(ledger)),
        ("Not shown", [] if diagnosis.gates is None else not_shown(diagnosis.gates)),
        ("Provenance", _provenance(diagnosis)),
    )
    lines = [*_headline(diagnosis), ""]
    for title, body in sections:
        if body:
            lines += _section(title, body)
    return "\n".join(lines).rstrip("\n") + "\n"


def _holds(ledger: Ledger, family: str) -> bool:
    """Whether the ledger holds an entry of the family: a run that stopped holds none computed."""
    return any(family_of(entry.location) == family for entry in ledger)


def _status(diagnosis: Diagnosis) -> Status:
    if diagnosis.questions:
        return "needs_answers"
    return "trimmed" if diagnosis.dropped else "ok"


def _kind(diagnosis: Diagnosis) -> str:
    """What the run did, as the keys of the two tables of words say it."""
    if diagnosis.questions:
        return "stopped"
    if diagnosis.no_model:
        return "no_model"
    return "live" if diagnosis.replay_origin is None else "replayed"


def _words(table: dict[str, str], diagnosis: Diagnosis) -> str:
    origin = escape_prose(diagnosis.replay_origin or "")
    return table[_kind(diagnosis)].format(origin=origin)


def _headline(diagnosis: Diagnosis) -> list[str]:
    """The title, then the status and the kind of run."""
    title = "# Analyst's IV diagnosis"
    if diagnosis.header is not None:
        title += f": {escape_prose(diagnosis.header.metric)}"
    status = _status(diagnosis)
    if status == "trimmed":
        status = f"trimmed ({len(diagnosis.dropped)} sentence(s) not supported)"
    return [title, "", f"- status: {status}", f"- run: {_words(_RUN_WORDS, diagnosis)}"]


def _inputs(diagnosis: Diagnosis) -> list[str]:
    files = [
        f"- {escape_prose(item.file)}: {item.kind}, {item.bytes:,} bytes, sha256 {item.sha256}"
        for item in diagnosis.records
    ]
    return files + [f"- {escape_prose(note)}" for note in diagnosis.notes]


def _mapping(diagnosis: Diagnosis) -> list[str]:
    """What is known of the header, then what the run did not use of it and the premise."""
    header, computed, gates = diagnosis.header, diagnosis.computed, diagnosis.gates
    if header is None:
        return []
    lines = mapping_block(header, diagnosis.closed, header_source=header.source)
    if computed is not None:  # only a run that read its files can say that a key was not read
        if header.retention is not None and not computed.retention:
            lines.append(f"- not used: {code_span('retention.*')} (no retention table was read)")
        if header.players is not None and computed.lifecycle is None:
            lines.append(f"- not used: {code_span('players.*')} (no players file was read)")
    if gates is not None:
        lines.append(f"- premise: {_PREMISE_WORDS[gates.premise_state]}")
    return lines


def _questions(diagnosis: Diagnosis) -> list[str]:
    return [
        f"- {question.kind}, {code_span(question.path)}: {escape_prose(question.text)}"
        for question in diagnosis.questions
    ]


def _parameter_ledger(parameters: tuple[Parameter, ...]) -> Ledger:
    """The `parameters` entries of the run, written as the ledger's own are: a run that stopped has
    no entry of the computed families, and its report prints the parameters all the same."""
    written = []
    for parameter in parameters:
        location = make("parameters", name=parameter.name, stat=parameter.stat)
        if isinstance(parameter.value, str):
            written.append(words_fact(location, parameter.text))
        else:
            written.append(number_fact(location, parameter.klass, parameter.value))
    return Ledger().extended(written)


def _attempt_line(log: AttemptLog, attempt: Attempt) -> str:
    found = len(attempt.problems)
    usage = attempt.response.usage
    sent = f" ({usage['input_tokens']} in, {usage['output_tokens']} out)" if usage else ""
    outcome = f"{found} problem(s) to repair" if found else "no problems"
    return f"{log.task} attempt {attempt.number}: {outcome}{sent}"


def _provenance(diagnosis: Diagnosis) -> list[str]:
    lines = [
        f"- Analyst's IV Diagnose {VERSION}",
        f"- Analyst's IV {ANALYST_IV_VERSION}",
        f"- Answers: {_words(_ANSWER_WORDS, diagnosis)}",
    ]
    attempts = [_attempt_line(log, a) for log in diagnosis.logs for a in log.attempts]
    if attempts:
        lines += ["", "Model calls:", "", *[f"- {line}" for line in attempts]]
    return lines


# ----------------------------------------------------------------------------- JSON


def _header_values(header: Header) -> dict[str, str]:
    """The keys of the header that hold a value, in the order of HEADER_KEYS: the values that
    `tables.mapping_block` prints, as they are."""
    values: dict[str, str | None] = {
        "metric": header.metric,
        "headline": header.headline,
        "definition": header.definition,
        "current": header.current.iso(),
        "base": header.base.iso(),
        "basis": header.basis,
        "aggregation": header.aggregation,
        "as_of": header.as_of.isoformat(),
        "data_through": header.data_through,
        "time_zone": header.time_zone,
        "funnel_steps": " > ".join(header.funnel_steps),
    }
    if (retention := header.retention) is not None:
        values |= {
            "retention.metric": retention.metric,
            "retention.kind": retention.kind,
            "retention.return_event": retention.return_event,
            "retention.anchor_event": retention.anchor_event,
            "retention.denominator": retention.denominator,
            "retention.window_model": retention.window_model,
            "retention.lag_days": str(retention.lag_days),
            "retention.ages": ", ".join(str(age) for age in retention.ages),
        }
    if (players := header.players) is not None:
        values |= {"players.active": players.active, "players.first_seen": players.first_seen}
    return {key: value for key in HEADER_KEYS if (value := values.get(key))}


def _mapping_json(diagnosis: Diagnosis) -> dict[str, Any]:
    header, gates = diagnosis.header, diagnosis.gates
    known: dict[str, Any] = dict.fromkeys(("header", "source", "windows", "basis"))
    if header is not None:
        known = {
            "header": _header_values(header),
            "source": header.source,
            "windows": {
                "current": header.current.iso(),
                "base": header.base.iso(),
                "before": header.base.shifted(-7).iso(),
            },
            "basis": header.basis,
        }
    return {
        **known,
        "premise_state": None if gates is None else gates.premise_state,
        "closed_sets": None,
    }


def _event_json(event: EventGate) -> dict[str, Any]:
    return {
        "ev": event.ev,
        "state": event.state,
        "open": event.open,
        "conditions": [asdict(condition) for condition in event.conditions],
        "rivals": list(event.rivals),
        "fits": list(event.fits),
        "unread": list(event.unread),
        "line": event.line,
    }


def _gates_json(gates: Gates) -> dict[str, Any]:
    return {
        "checks": [
            {"name": c.name, "state": c.state, "reason": c.reason, "needs": c.needs}
            for c in gates.checks
        ],
        "range": asdict(gates.range),
        "blockers": [asdict(blocker) for blocker in gates.blockers],
        "premise_state": gates.premise_state,
        "actions": list(gates.actions),
        "events": [_event_json(event) for event in gates.events],
    }


def _attempts_json(diagnosis: Diagnosis) -> list[dict[str, Any]]:
    return [
        {
            "task": log.task,
            "subject": log.subject,
            "attempts": [
                {
                    "number": a.number,
                    "model": a.response.model,
                    "usage": a.response.usage,
                    "answer": a.response.text,
                    "problems": [problem.line() for problem in a.problems],
                    "feedback_sent": list(a.feedback_sent),
                }
                for a in log.attempts
            ],
        }
        for log in diagnosis.logs
    ]


def _default(value: object) -> str:
    """What `json.dumps` cannot write itself: a Fraction is the string `numerator/denominator`."""
    if isinstance(value, Fraction):
        return f"{value.numerator}/{value.denominator}"
    raise TypeError(f"{type(value).__name__} is not JSON serializable")


def render_json(diagnosis: Diagnosis) -> str:
    """The text of diagnosis.json: fixed key order, indent 2, no NaN, one final newline.

    The keys, in this order, are report_version, analyst_iv_diagnose_version, analyst_iv_version,
    status, replay_origin, inputs, mapping, questions, parameters, gates, ledger, sentences,
    dropped, verification and attempts. A run that stopped has the same keys, with gates null.
    The text of a file or a model is written as it is; a lone surrogate, which UTF-8 cannot write,
    is written as the JSON escape that reads back as the same string."""
    document = {
        "report_version": REPORT_VERSION,
        "analyst_iv_diagnose_version": VERSION,
        "analyst_iv_version": ANALYST_IV_VERSION,
        "status": _status(diagnosis),
        "replay_origin": diagnosis.replay_origin,
        "inputs": [
            {"file": i.file, "kind": i.kind, "bytes": i.bytes, "sha256": i.sha256}
            for i in diagnosis.records
        ],
        "mapping": _mapping_json(diagnosis),
        "questions": [asdict(question) for question in diagnosis.questions],
        "parameters": [
            {"name": p.name, "stat": p.stat, "text": p.text, "used_by": p.used_by, "note": p.note}
            for p in diagnosis.parameters
        ],
        "gates": None if diagnosis.gates is None else _gates_json(diagnosis.gates),
        "ledger": diagnosis.ledger.to_json(),
        "sentences": [],
        "dropped": [],
        "verification": {"rules": [], "problems_left": [], "blockers_missing": []},
        "attempts": _attempts_json(diagnosis),
    }
    text = json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False, default=_default)
    return (text + "\n").encode("utf-8", "backslashreplace").decode("utf-8")


# ----------------------------------------------------------------------------- the final text


def missing_blockers(text: str, must_hold: tuple[str, ...]) -> tuple[str, ...]:
    """The lines of `must_hold` that the final text does not print, in their order.

    A line is printed when some line of the text equals it once both are stripped: naming it in a
    sentence, quoting it or going on after it is not printing it. The text is cut at newlines
    only, so that a line separator inside a line (U+2028) cannot start a line of its own. The
    caller builds `must_hold` from the lines it made (the blocker lines, later the notices and
    the gate lines); a result that is not empty is a bug of the run, not a problem of a sentence.
    """
    held = {line.strip() for line in text.split("\n")}
    return tuple(line for line in must_hold if line.strip() not in held)


def write_outputs(
    diagnosis: Diagnosis, out_dir: str | Path, *, force: bool = False
) -> tuple[str, ...]:
    """Write diagnosis.md and diagnosis.json into out_dir; refuse to replace results without force.

    Both texts are made, and the folder is looked at, before anything is written, so a report
    that cannot be made leaves nothing, not even the folder. The two files are then written under
    temporary names, which needs permission to create new files in the folder, and renamed one
    after the other. A write that fails before the renames leaves no half-written file and the
    old results as they were. If the second rename fails (a full disk, a directory or an
    immutable file where diagnosis.json goes) the first file is in place already: a new
    diagnosis.md without a diagnosis.json or, with force, beside the old diagnosis.json. Nothing
    is rolled back (a rollback could fail too); the error names the file, and a run with force
    after the cause is mended replaces both. The folder may stay, empty, when it was made.

    Raises FileExistsError("{out_dir} already holds results; use --force to replace them").
    Returns the names written.
    """
    folder = Path(out_dir)
    if not force and any((folder / name).exists() for name in OUTPUT_NAMES):
        raise FileExistsError(f"{out_dir} already holds results; use --force to replace them")
    texts = (render_markdown(diagnosis), render_json(diagnosis))
    folder.mkdir(parents=True, exist_ok=True)
    parts = [folder / f".{name}.part" for name in OUTPUT_NAMES]
    try:
        for part, text in zip(parts, texts, strict=True):
            part.write_text(text, encoding="utf-8")
        for part, name in zip(parts, OUTPUT_NAMES, strict=True):
            os.replace(part, folder / name)
    finally:
        for part in parts:
            part.unlink(missing_ok=True)
    return OUTPUT_NAMES
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py -->
```python
"""The pipeline: read, premise, compute, gates, draft, verify, report.

`prepare` is the part that needs no model: the files, the header, the windows, the breakdown, the
checks, the arithmetic, the ledger and the gates. `run_diagnosis` puts what it returns into the
`Diagnosis` that the report prints and looks at the final text before anything is written.

A run that cannot go on for want of answers stops where it is. The `Prepared` that it returns holds
what exists by then and the questions; its ledger holds the parsed entries and the lines of the
header, and nothing after the stop has been computed.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final

from analyst_iv.errors import InputError
from analyst_iv.ledger import Ledger
from analyst_iv.problems import Question, QuestionKind
from analyst_iv.proposers import Proposer
from analyst_iv.repair import Attempt

from analyst_iv_diagnose.computed_table import Computed, facts, withheld_ids
from analyst_iv_diagnose.decompose import analyse
from analyst_iv_diagnose.gates import Gates, blockers_printed, compute_gates, gate_facts
from analyst_iv_diagnose.header import Header, HeaderRead, leading_header, read_header
from analyst_iv_diagnose.inputs import Inputs, Role, read_inputs
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.periods import Windows, build_windows
from analyst_iv_diagnose.quality import Check, run_checks, window_shape_questions
from analyst_iv_diagnose.readers.breakdown import Breakdown, read_breakdown
from analyst_iv_diagnose.report import Diagnosis, Status, missing_blockers, render_markdown
from analyst_iv_diagnose.tables import blocker_line

LEDGER_CHARACTERS: Final[int] = 400_000  # the most that the rendered ledger may hold

_NEEDS_AGGREGATION: Final = Question(
    kind="missing",
    path="header.aggregation",
    text="the header has no aggregation; give how a window's value is made from the table"
    " (sum, mean or as_given)",
)
# The refusals of `analyse` that a table or a header answers with a question, not an error: how
# the text of a refusal begins, and the kind and the path of the question it becomes.
_ASKED: Final[tuple[tuple[str, QuestionKind, str], ...]] = (
    ("the denominator of ", "data", "breakdown"),
    ("the first step of ", "data", "breakdown"),
    ("a funnel has at most ", "data", "header.funnel_steps"),
    ("a funnel breakdown needs funnel_steps", "missing", "header.funnel_steps"),
)


@dataclass(frozen=True, kw_only=True)
class DiagnoseRequest:
    """What the command line asked for."""

    paths: Mapping[Role, str | Path]
    current: str | None  # --current and --base give the windows instead of the header keys
    base: str | None
    no_model: bool
    max_repairs: int


@dataclass(frozen=True, kw_only=True)
class DiagnoseResult:
    """The run's outcome; an input error, a bug or a model failure is raised, not returned."""

    status: Status
    diagnosis: Diagnosis
    questions: tuple[Question, ...]


@dataclass(frozen=True, kw_only=True)
class Prepared:
    """The first half of the pipeline: everything up to and including the gates, no model."""

    inputs: Inputs
    header: Header | None  # None when questions stop the run
    windows: Windows | None
    breakdown: Breakdown | None  # None for a retention headline
    checks: tuple[Check, ...]
    computed: Computed | None
    ledger: Ledger
    gates: Gates | None
    questions: tuple[Question, ...]


def prepare(request: DiagnoseRequest, premise: object | None = None) -> Prepared:
    """Read, compute and gate without a model.

    `premise`, the accepted premise quotes, is taken from the premise step on; until then it is
    accepted and not read.
    """
    inputs = read_inputs(request.paths)
    read = _read_header(inputs, request)
    parsed = inputs.ledger.extended(read.facts)
    stopped = Prepared(
        inputs=inputs,
        header=None,
        windows=None,
        breakdown=None,
        checks=(),
        computed=None,
        ledger=parsed,
        gates=None,
        questions=read.questions,
    )
    header = read.header
    if header is None:
        return stopped
    stopped = replace(stopped, header=header)
    windows = build_windows(header.current, header.base, header.basis)
    if windows is None:
        return replace(stopped, questions=window_shape_questions(header))
    stopped = replace(stopped, windows=windows)
    _refuse_roles(header, request)
    breakdown = read_breakdown(inputs.tables["breakdown"], header)
    stopped = replace(stopped, breakdown=breakdown)
    if breakdown.kind == "additive" and header.aggregation is None:
        return replace(stopped, questions=(_NEEDS_AGGREGATION,))
    checks = run_checks(header, windows, breakdown)
    stopped = replace(stopped, checks=checks)
    try:
        analysis = analyse(breakdown, windows, header)
    except ValueError as error:  # the table cannot give what the header asks of it
        for start, kind, path in _ASKED:
            if str(error).startswith(start):
                return replace(
                    stopped, questions=(Question(kind=kind, path=path, text=str(error)),)
                )
        raise InputError(str(error)) from error
    computed = Computed(
        header=header,
        windows=windows,
        checks=checks,
        movements=(analysis.movement,),
        additive=analysis.additive,
        ratio=analysis.ratio,
        total_effects=analysis.effects,
        funnel=analysis.funnel,
        daily=analysis.daily,
    )
    ledger = parsed.extended(facts(computed))
    ledger = ledger.withhold(withheld_ids(ledger, computed))
    gates = compute_gates(ledger, header=header, events=(), has_brief="brief" in request.paths)
    ledger = ledger.extended(gate_facts(gates))
    size = len(ledger.render())
    if size > LEDGER_CHARACTERS:
        return replace(stopped, questions=(_too_large(ledger, size),))
    return replace(stopped, computed=computed, ledger=ledger, gates=gates)


def run_diagnosis(
    request: DiagnoseRequest,
    proposer: Proposer | None = None,
    *,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> DiagnoseResult:
    """Run the whole pipeline; no proposer or no_model skips the premise and the draft."""
    prepared = prepare(request)
    diagnosis = Diagnosis(
        header=prepared.header,
        records=prepared.inputs.records,
        ledger=prepared.ledger,
        computed=prepared.computed,
        gates=prepared.gates,
        closed=None,
        kept=None,
        dropped=(),
        questions=prepared.questions,
        logs=(),
        parameters=PARAMETERS,
        no_model=request.no_model or proposer is None,
        notes=prepared.inputs.notes,
    )
    if prepared.gates is not None:
        must_hold = tuple(blocker_line(blocker) for blocker in blockers_printed(prepared.gates))
        lost = missing_blockers(render_markdown(diagnosis), must_hold)
        if lost:
            raise RuntimeError(
                f"the final text leaves out {len(lost)} line(s) it must print: {lost}"
            )
    return DiagnoseResult(
        status="needs_answers" if prepared.questions else "ok",
        diagnosis=diagnosis,
        questions=prepared.questions,
    )


def _read_header(inputs: Inputs, request: DiagnoseRequest) -> HeaderRead:
    """The header file's lines, else the leading lines of the brief, else no lines at all."""
    flags = {
        key: value
        for key, value in (("current", request.current), ("base", request.base))
        if value is not None
    }
    if "header" in request.paths:
        text, source = inputs.texts["header"], Path(request.paths["header"]).name
    elif "brief" in request.paths:
        text, _ = leading_header(inputs.texts["brief"])
        source = f"{Path(request.paths['brief']).name} (leading lines)"
    else:
        text, source = "", "header"
    return read_header(text, source=source, flags=flags)


def _refuse_roles(header: Header, request: DiagnoseRequest) -> None:
    """The files that were given against the files that the header's headline reads."""
    if header.headline == "retention":
        if "breakdown" in request.paths:
            raise InputError(
                "a breakdown is not read when the headline is retention; leave out --breakdown"
            )
        if "retention" not in request.paths:
            raise InputError("headline: retention needs --retention FILE")
    elif "breakdown" not in request.paths:
        raise InputError(
            "a breakdown is needed: pass --breakdown FILE"
            " (or set headline: retention in the header and pass --retention FILE)"
        )


def _too_large(ledger: Ledger, size: int) -> Question:
    """The Question of a ledger over its limit: the files that hold it, the largest first."""
    sizes: dict[str, int] = {}
    for entry, line in zip(ledger, ledger.render().split("\n"), strict=True):
        sizes[entry.file] = sizes.get(entry.file, 0) + len(line)
    parts = ", ".join(
        f"{file} ({characters:,} characters)"
        for file, characters in sorted(sizes.items(), key=lambda part: -part[1])
    )
    return Question(
        kind="data",
        path="ledger",
        text=f"the ledger renders to {size:,} characters and the limit is {LEDGER_CHARACTERS:,};"
        f" collapse the largest parts: {parts}",
    )
```

### Step 4 — run the tests and lint and watch them pass

```text
$ python -m pytest tests/test_ratio_pipeline.py tests/test_planted_ratio.py -q
.....................                                                    [100%]
21 passed in 0.XXs
```

```text
$ ruff check src/analyst_iv_diagnose/computed_table.py src/analyst_iv_diagnose/tables.py src/analyst_iv_diagnose/gates.py src/analyst_iv_diagnose/report.py src/analyst_iv_diagnose/diagnose.py tests/test_ratio_pipeline.py tests/test_planted_ratio.py
All checks passed!
```

The whole suite and the linter over everything built so far, which also run the earlier tests of the five files that this task changes (the entries, the tables, the gates, the report and the command for the additive case, which must not move) and the copy-drift test over the first lines of `tables.py` and `report.py`. The output is not quoted: it changes with every task.

```bash
python -m pytest -q && ruff check src tests
```

### Step 5, evidence (a record, not a step)

The writers made **95 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. 94 were refused by at least one test and 1 was refused by no test; the 1 is listed with the reason given for it under *Mutation evidence*.
The changes are to what is written into the ledger (the splits of a ratio, the effects of the table as a whole or the funnel left out; the counts written whole and with one decimal exchanged, chosen by the first dimension or by the top of each split alone, or written whole in the rows beyond the top; the rate effect and the mix effect, or the numerator effect and the denominator effect, under each other's names; the reversal flag turned round; the segments of entry and exit joined without a space; the movement of a rate written in the classes of a count; the sign of the change of a denominator and a percent change divided by a base of 0; a crossed cell given the entries of a segment; a reversal entry given to a split of an additive table, which moves every id after it; the segments, the whole of a split and the effects of the table in another order; the steps of a funnel in the order of their names or with no contribution; and a rate effect, a mix effect or a change in points of exactly zero taken for a missing figure), to the top of a ratio dimension (no top, nine or eleven segments kept, a row for the rest at exactly ten values, the top taken by name and not by rate term, the count of values beyond it left out, one too many or given to the crossed cells, the rest not named `(other)`, holding a segment of the top, given a rank or no rate term, its rate term or its share a mean and not a sum, its rates the means of the rates of its rows, a rate of 0 in a window in which it has no denominator, the rate effect or the entry and exit of the dimension taken over its top alone, and no reversal for a dimension that has values beyond its top), to what the tables print (the columns of the movement of a rate, a unit or the rank column left out, the reading rule never printed, printed under every split or under a split whose flag is withheld, the crossed cells printed as a table of rows, the line of the effects of the table left out, the funnel left out or printed in the order of the names, the cells and the lines of a withheld split or funnel that do not say which check failed, the names of segments left unescaped in a row and in a line; the rows beyond the top left out, printed in the order of their names, printed as the rest or printed though a failed check withholds them, an undefined figure of one printed as 0, and the line under a split with no count of the values beyond the top), to the blockers (a reversal never given, given for a split with no flag or one whose flag is withheld, left out for the crossed cells, with no dimension as its place, the words of its rule, the words that say what clears it; the values beyond the top never given, given for a dimension with none or one whose count is withheld, or counted as the top alone, and a ratio dimension read as one with shares), to the report (the Funnel section missing, after Not shown or before Where) and to the pipeline (each of the four refusals of the arithmetic left as an input error, the kind and the path of two of the questions, the splits, the effects, the funnel and the day series not handed on to the computed results, and an aggregation asked of a ratio table).

The one change that no test refuses is the Funnel section placed before Where. A funnel is summed to its total, so no run has both a split and a funnel, and a section is written only when it has something in it: the order of the two cannot be seen in any report. Of the three changes that T10 left unrefused, two are refused here: the clause that asks for an aggregation only of an additive breakdown (a ratio table that is asked for one) and the handing on of the ratio, effect, funnel and daily results (four changes, one each for the splits, the effects of the table, the steps of a funnel and the day series); the third, the gate entries, waits for T27.

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/src/analyst_iv_diagnose/computed_table.py analyst-iv-diagnose/src/analyst_iv_diagnose/tables.py analyst-iv-diagnose/src/analyst_iv_diagnose/gates.py analyst-iv-diagnose/src/analyst_iv_diagnose/report.py analyst-iv-diagnose/src/analyst_iv_diagnose/diagnose.py analyst-iv-diagnose/tests/test_ratio_pipeline.py analyst-iv-diagnose/tests/test_planted_ratio.py &&
  git commit -m "feat(analyst-iv-diagnose): run ratio and funnel tables through the pipeline"
)
```

**Limits.**
- Not built here: the entries of the twelve families that later steps write (the ranges, the looks, the premise, the events, the relations, the candidates, the coverage, the lifecycle, the retention, the installs, the contrast and the gate: none is written yet, and `facts` still refuses a result in each of the ten that `Computed` has a field for), the splits of a retention headline, which carry an age in their location and in the movement table (T34; the movement table of this task changes its columns for the whole table when the ledger holds a change in points, and a table with an age in it is not one it can print yet), and the arithmetic itself, which T11 tests. The rows of `split_tables` and `funnel_table` are those of the current window, the only one that is written.
- Where the contract is silent this task took a default: a ratio dimension has the top of an additive one, its ten largest segments by `abs(rate_term_pp)` (ties by name) and the rest as one `<dimension>=(other)` row, whose counts and shares are the sums of its rows, whose rates are those of the sums (a window with no denominator takes the rate of the other window), whose rate term is the sum of the terms of its rows and which has no rank, while the effects, the reversal flag and entry and exit of the dimension are those of every row; the whole of a ratio dimension has one more statistic, `cuts`, the number of values beyond the top, which contract 3.4 lists for an additive dimension only and which the blocker `segments_outside_top` of contract 9.5 reads, and the crossed cells of a ratio, which write no row in the ledger, have no cut and no `cuts`; the counts of a table are all whole or all with one decimal, decided over every row of every split, the rows beyond the top included although the ledger writes only their sum (the contract says `val` or `cnt` and not which; no test holds the share of the crossed cells in that decision); the crossed cells of a ratio have a reversal flag and a blocker of their own, as a dimension has; the reading rule is printed under each split whose flag is `yes`; the effects of contract 4.5 are printed as one line beneath each split, which ends with the number of values beyond the top for a dimension, and one line for the table, in a form of this task's own (contract 10 names the rows, the crossed split and the rule, not the effects); no aggregation is asked of a ratio or a funnel breakdown, and one that the header gives is read and not used; and the kind, the path and the words of the four questions (the first two at `breakdown`, the third and the fourth at `header.funnel_steps`, the words those of the refusals), found by the beginning of the refusal's text, so that a change to those words in `decompose.py` turns a question back into an input error, which the four rows of the test of the questions would show. Their words were not compared with a published text.
- Not tried: a planted mix shift with no rate moving through the command (the arithmetic is tested by T11 and the entries and tables take any figures, but no test here types that case), a ratio dimension with thousands of values (no test runs one, and its printed table holds every row), a dimension whose name holds marks (the name of a segment is tested, and the head of the table is escaped by the same call but no test holds it), a value of a dimension that is itself named `(other)` (the rest of a cut dimension is written under that name, so that the two are not told apart in the ledger or in the table), real exported data, the base window's pair of the family (no entry is written for it), and the retention ages named above.
- None of the contract's 165 example sentences and none of its 9 battery rows can pass yet: the run writes no sentence.
- Nothing here needs the network, a key or a model. This task adds no module of slice 1 to what the five modules import (`diagnose.py` takes `QuestionKind` beside `Question` from `analyst_iv.problems`), and the tests import `Question` and `DEFAULT_MAX_REPAIRS` from slice 1; none of the attributes of what they import is assigned to. The changes of Step 5 are hand-made and not exhaustive.
