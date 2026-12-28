"""What code prints for the first families: the Mapping block, the data checks, the parameters, the
movement and the splits of the case, a withheld cell and the failed checks it names, the rows beyond
the top ten, the blocker lines, and the escaping of every text that came from a file.

The case's own files are the fixture; the small tables of the floors, of the rows beyond the top and
of the hostile names are written in the test. Each expected output is typed here by hand.
"""

from dataclasses import replace
from fractions import Fraction

import pytest

from analyst_iv_diagnose.computed_table import Computed, facts, number_fact, withheld_ids
from analyst_iv_diagnose.decompose import additive_splits, analyse, movement
from analyst_iv_diagnose.gates import Blocker, compute_gates
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import make, parse
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.periods import build_windows, parse_period
from analyst_iv_diagnose.quality import WITHHOLDS, Check, run_checks
from analyst_iv_diagnose.readers.breakdown import read_breakdown
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.tables import (
    blocker_line,
    checks_table,
    code_span,
    escape_prose,
    mapping_block,
    movement_table,
    not_shown,
    parameters_table,
    split_tables,
)
from tests.case_data import file_set

M = "Daily active players"
MARGINAL = "marginal: the other dimensions are free to shift"
WHOLE = "residual: 0.0; values beyond the top: 0; shares withheld: no"
FLOOR = "withheld (share floor)"


def row(*cells):
    return "| " + " | ".join(cells) + " |"


def divider(width):
    return row(*["---"] * width)


@pytest.fixture(scope="module")
def header():
    path = file_set("A")["header"]
    return read_header(path.read_text(), source=path.name, flags={}).header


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


def ledger_of(computed):
    """The entries of a run, withheld as its failed checks and its floors say."""
    ledger = Ledger().extended(facts(computed))
    return ledger.withhold(withheld_ids(ledger, computed))


@pytest.fixture(scope="module")
def case_ledger(case):
    return ledger_of(case)


def failed(name, reason="r"):
    """A check that failed, with what its row of WITHHOLDS holds back."""
    held = WITHHOLDS[name]
    return Check(
        name=name,
        state="failed",
        reason=reason,
        needs="the corrected input",
        withholds=held.families,
        action=held.action,
    )


def failing(case, **reasons):
    """The case with the checks named in `reasons` failed, each with its reason."""
    checks = (failed(c.name, reasons[c.name]) if c.name in reasons else c for c in case.checks)
    return replace(case, checks=tuple(checks))


def two_weeks(columns, base, current):
    """A breakdown of the case's two weeks, one period each: a cell is its dimension values joined
    by commas."""
    lines = [f"period,{columns},value"]
    for period, cells in (("2026-W47", base), ("2026-W48", current)):
        lines += [f"{period},{cell},{value}" for cell, value in cells.items()]
    return "\n".join(lines) + "\n"


def computed_of(text, header, windows, checks=()):
    data = read_breakdown(read_table("breakdown.csv", text.encode()), header)
    return Computed(
        header=header,
        windows=windows,
        checks=checks,
        movements=(movement(data, windows, metric=header.metric, aggregation="as_given"),),
        additive=additive_splits(data, windows, aggregation="as_given", top=10),
    )


# ----------------------------------------------------------------------------- the Mapping block


def test_the_mapping_block_prints_the_header_the_windows_and_the_basis_of_the_case(header):
    two_ages = replace(header, retention=replace(header.retention, ages=(1, 7)))

    assert mapping_block(two_ages, None, header_source="header.md") == [
        "- header (source: `header.md`)",
        "  - metric: Daily active players",
        "  - headline: breakdown",
        "  - definition: distinct players with at least one session on a UTC calendar day, "
        "per day; weekly figure is the mean of the seven daily values",
        "  - current: 2026-11-23..2026-11-29",
        "  - base: 2026-11-16..2026-11-22",
        "  - basis: week_over_week",
        "  - aggregation: mean",
        "  - as_of: 2026-12-01",
        "  - time_zone: UTC (a label: nothing is converted)",
        "  - retention.metric: D1 retention of installs",
        "  - retention.kind: on",
        "  - retention.return_event: any session",
        "  - retention.anchor_event: install",
        "  - retention.denominator: all_installs",
        "  - retention.window_model: calendar",
        "  - retention.lag_days: 0",
        "  - retention.ages: 1, 7",
        "  - players.active: at least one session on the UTC calendar day",
        "  - players.first_seen: the UTC date of the first session",
        "- windows: current 2026-11-23..2026-11-29 (2026-W48); base 2026-11-16..2026-11-22 "
        "(2026-W47); the window before it 2026-11-09..2026-11-15 (2026-W46)",
        "- basis: week_over_week",
    ]


def test_a_day_pair_says_what_it_compares_and_the_text_of_a_file_cannot_make_structure(header):
    day_pair = replace(
        header,
        metric="Daily *active* players | [x](y)",
        current=parse_period("2026-11-29"),
        base=parse_period("2026-11-22"),
        basis="day_vs_week_earlier",
        aggregation=None,
        data_through="2026-11-29 14:00",
        funnel_steps=("visit", "signup", "buy"),
        retention=None,
        players=None,
    )

    assert mapping_block(day_pair, None, header_source="a`b.md") == [
        "- header (source: `a'b.md`)",
        r"  - metric: Daily \*active\* players \| \[x\](y)",
        "  - headline: breakdown",
        "  - definition: distinct players with at least one session on a UTC calendar day, "
        "per day; weekly figure is the mean of the seven daily values",
        "  - current: 2026-11-29",
        "  - base: 2026-11-22",
        "  - basis: day_vs_week_earlier",
        "  - as_of: 2026-12-01",
        "  - data_through: 2026-11-29 14:00",
        "  - time_zone: UTC (a label: nothing is converted)",
        r"  - funnel_steps: visit \> signup \> buy",
        "- windows: current 2026-11-29; base 2026-11-22; the window before it 2026-11-15",
        "- basis: day_vs_week_earlier (a day against the same weekday a week earlier)",
    ]


# ----------------------------------------------------------------------------- checks, parameters


def test_the_data_checks_name_the_input_that_would_make_each_checkable(case_ledger):
    assert checks_table(case_ledger) == [
        "| check | state | reason | checkable with |",
        "| --- | --- | --- | --- |",
        "| window shape | passed |  |  |",
        "| partial window | not_checkable | data_through is not given: date arithmetic alone "
        "cannot show that the last day is complete | data_through in the header |",
        "| missing or duplicate rows | passed |  |  |",
        "| parts sum to total | passed |  |  |",
        "| late-arriving data | not_checkable | no input of version 1 carries ingestion times | "
        "ingestion times or an earlier export |",
        "| definition or tracking change | not_checkable | no change log was given | "
        "a definition_change or tracking_change row in the change log |",
        "| players tie-out | not_checkable | no players file was given | "
        "a players file and a matching breakdown |",
        "",
        "3 passed, 0 failed, 4 not checkable",
    ]


def test_a_failed_check_is_a_row_with_its_reason_and_a_reason_cannot_break_the_row(case):
    ledger = ledger_of(
        failing(
            case,
            partial_window="as_of 2026-11-29 is not after the last day 2026-11-29",
            parts_sum_to_total="week 2026-W48: the parts add to 5 and the total is 6 | see\nrow 9",
        )
    )

    lines = checks_table(ledger)

    assert lines[3] == (
        "| partial window | failed | as_of 2026-11-29 is not after the last day 2026-11-29 | "
        "the corrected input |"
    )
    assert lines[5] == (
        r"| parts sum to total | failed | week 2026-W48: the parts add to 5 and the total is 6 "
        r"\| see\u000arow 9 | the corrected input |"
    )
    assert lines[-1] == "2 passed, 2 failed, 3 not checkable"


def test_the_parameters_table_lists_the_twenty_entries_with_their_values_and_notes(case_ledger):
    lines = parameters_table(case_ledger)

    assert lines[:2] == ["| name | value | used by | note |", "| --- | --- | --- | --- |"]
    assert [line.split(" | ")[0] for line in lines[2:]] == [f"| `{p.name}`" for p in PARAMETERS]
    assert [line for line in lines if line.startswith(("| `n_min`", "| `p_ref", "| `max_s"))] == [
        "| `n_min` | 4 | the usual range | the rank is refused below it |",
        "| `p_reference` | 5.0% | the 5% line (`five_percent_unreachable`, `provide_data`) | "
        "`five_percent_n` (19) is derived from it, not a parameter |",
        "| `max_sentences` | premise 5, what_moved 4, range 4, where 16, coincides 6, reasons 6, "
        "conclusions 4, recommendations 6 (51 in all) | the draft | one cap per section so that "
        "the last sections are not the ones cut |",
    ]


# ----------------------------------------------------------------------------- movement


def test_the_movement_table_prints_the_entries_of_the_case(case_ledger):
    assert movement_table(case_ledger) == [
        "| metric | window | base | current | change | change % |",
        "| --- | --- | --- | --- | --- | --- |",
        "| Daily active players | current against base | 5688.7 | 5234.4 | -454.3 | -7.99 |",
    ]


@pytest.mark.parametrize(
    ("checks", "current_cell", "base_cell"),
    [
        pytest.param(
            {"partial_window": "r"},
            "withheld (check failed: partial window)",
            "withheld",
            id="a-check-of-the-current-window-leaves-the-base-pair-alone",
        ),
        pytest.param(
            {"rows_complete": "r"},
            "withheld (check failed: missing or duplicate rows)",
            "withheld (check failed: missing or duplicate rows)",
            id="a-check-of-every-window-pair",
        ),
        pytest.param(
            {"partial_window": "r", "parts_sum_to_total": "r"},
            "withheld (check failed: partial window, parts sum to total)",
            "withheld (check failed: parts sum to total)",
            id="two-checks-are-both-named",
        ),
        pytest.param(
            {"partial_window": "r", "players_tie_out": "r"},
            "withheld (check failed: partial window)",
            "withheld",
            id="a-failed-check-of-another-family-is-not-named",
        ),
    ],
)
def test_a_withheld_cell_names_the_failed_checks_that_hold_back_its_window(
    case, checks, current_cell, base_cell
):
    ledger = ledger_of(failing(case, **checks))
    # the base pair, which no movement entry of the case holds yet: written and withheld by hand
    ledger = ledger.extended(
        number_fact(make("movement", metric=M, win="W0", seg="all", stat=stat), klass, value)
        for stat, klass, value in (
            ("base", "val", 1000),
            ("current", "val", 1100),
            ("change", "val", 100),
            ("change_pct", "pct2", Fraction(1, 10)),
        )
    )
    ledger = ledger.withhold(e.id for e in ledger if parse(e.location).keys.get("win") == "W0")

    assert movement_table(ledger)[2:] == [
        row(M, "current against base", *[current_cell] * 4),
        row(M, "base against the window before it", *[base_cell] * 4),
    ]


# ----------------------------------------------------------------------------- splits


def test_the_splits_of_the_case_are_every_row_marginal_with_the_crossed_cells_beside_them(
    case, case_ledger
):
    heads = ("base", "current", "change", "own change %", "contribution (x100 = pp)")
    heads += ("share of change %", "share of base %", "share of current %", "rank")

    assert split_tables(case_ledger, case) == [
        MARGINAL,
        "",
        row("platform", *heads),
        divider(10),
        row(
            "iOS", "4048.1", "3559.7", "-488.4", "-12.07", "-0.085859", "107.5", "71.2", "68.0", "1"
        ),
        row("Android", "1640.6", "1674.7", "34.1", "2.08", "0.006002", FLOOR, "28.8", "32.0", "2"),
        "",
        WHOLE,
        "",
        MARGINAL,
        "",
        row("country", *heads),
        divider(10),
        row("US", "2899.0", "2615.1", "-283.9", "-9.79", "-0.049898", "62.5", "51.0", "50.0", "1"),
        row("ROW", "2789.7", "2619.3", "-170.4", "-6.11", "-0.029959", "37.5", "49.0", "50.0", "2"),
        "",
        WHOLE,
        "",
        MARGINAL,
        "",
        row("cell", "change", "own change %", "share of change %"),
        divider(4),
        row("platform=iOS;country=US", "-289.0", "-11.54", "63.6"),
        row("platform=iOS;country=ROW", "-199.4", "-12.91", "43.9"),
        row("platform=Android;country=ROW", "29.0", "2.33", FLOOR),
        row("platform=Android;country=US", "5.1", "1.30", FLOOR),
    ]


def test_a_share_withheld_by_the_gross_floor_says_so(header, windows):
    # +100 and -95 make a net change of 5 against a gross movement of 195: a tenth is 19.5
    text = two_weeks("platform", {"A": 100, "B": 100}, {"A": 200, "B": 5})
    computed = computed_of(text, header, windows)

    lines = split_tables(ledger_of(computed), computed)

    gross = "withheld (gross floor)"
    assert lines[4:] == [
        row("A", "100.0", "200.0", "100.0", "100.00", "0.500000", gross, "50.0", "97.6", "1"),
        row("B", "100.0", "5.0", "-95.0", "-95.00", "-0.475000", gross, "50.0", "2.4", "2"),
        "",
        "residual: n/a; values beyond the top: 0; shares withheld: yes",
    ]


TWELVE = [f"p{n:02d}" for n in range(1, 13)]
# twelve platforms of 100 that gain 20, 19, ... 9: a net change of 174, so a tenth is 17.4
GAINS = dict(zip(TWELVE, range(20, 8, -1), strict=True))
TWELVE_WEEKS = two_weeks(
    "platform", {p: 100 for p in TWELVE}, {p: 100 + gain for p, gain in GAINS.items()}
)


def test_the_rows_beyond_the_top_come_from_the_typed_split_and_the_fold_stays_in_the_ledger(
    header, windows
):
    computed = computed_of(TWELVE_WEEKS, header, windows)
    ledger = ledger_of(computed)

    lines = split_tables(ledger, computed)

    assert lines[-6:-2] == [
        row("p09", "100.0", "112.0", "12.0", "12.00", "0.010000", FLOOR, "8.3", "8.2", "9"),
        row("p10", "100.0", "111.0", "11.0", "11.00", "0.009167", FLOOR, "8.3", "8.1", "10"),
        row("p11", "100.0", "110.0", "10.0", "10.00", "0.008333", FLOOR, "8.3", "8.0", "11"),
        row("p12", "100.0", "109.0", "9.0", "9.00", "0.007500", FLOOR, "8.3", "7.9", "12"),
    ]
    assert lines[-1] == "residual: n/a; values beyond the top: 2; shares withheld: no"
    assert "(other)" not in "\n".join(lines)
    # without the typed split the table holds what the ledger holds: the ten, then the fold
    assert split_tables(ledger, None)[-3] == row(
        "(other)", "200.0", "219.0", "19.0", "9.50", "0.015833", "10.9", "16.7", "15.9", "n/a"
    )


def test_the_rows_beyond_the_top_are_withheld_by_the_same_failed_check_as_the_ledger_rows(
    header, windows
):
    computed = computed_of(TWELVE_WEEKS, header, windows, checks=(failed("parts_sum_to_total"),))
    held = "withheld (check failed: parts sum to total)"

    lines = split_tables(ledger_of(computed), computed)

    assert [lines[-6], lines[-4], lines[-3]] == [row(p, *[held] * 9) for p in ("p09", "p11", "p12")]
    assert lines[-1] == f"residual: n/a; values beyond the top: {held}; shares withheld: {held}"


# twelve cells of 100 that move +10 and -9 in turn: a net change of 6 against a gross of 114
CELLS = [f"p{p},c{c}" for p in range(1, 5) for c in range(1, 4)]
CROSSED_WEEKS = two_weeks(
    "platform,country",
    {cell: 100 for cell in CELLS},
    {cell: 100 + (10 if n % 2 == 0 else -9) for n, cell in enumerate(CELLS)},
)


def test_the_crossed_cells_beyond_the_top_come_from_computed_with_the_reason_only_it_knows(
    header, windows
):
    computed = computed_of(CROSSED_WEEKS, header, windows)
    ledger = ledger_of(computed)

    block = split_tables(ledger, computed)[-16:]

    gross = "withheld (gross floor)"
    assert block[2] == row("cell", "change", "own change %", "share of change %")
    assert block[-3:] == [
        row("platform=p3;country=c2", "-9.0", "-9.00", gross),
        row("platform=p4;country=c1", "-9.0", "-9.00", gross),
        row("platform=p4;country=c3", "-9.0", "-9.00", gross),
    ]
    assert "(other)" not in "\n".join(block)
    # the ledger holds no flag for the crossed cells: without computed no reason is given
    assert split_tables(ledger, None)[-1] == row("(other)", "-18.0", "-9.00", "withheld")


def test_a_name_from_a_file_cannot_break_a_table(header, windows):
    text = two_weeks("plat*form", {"x|y": 100, "[a](b)": 100}, {"x|y": 130, "[a](b)": 90})
    computed = computed_of(text, replace(header, metric="Daily *active* | players"), windows)
    ledger = ledger_of(computed)

    lines = split_tables(ledger, computed)

    assert movement_table(ledger)[2].startswith(r"| Daily \*active\* \| players | current ")
    assert lines[2].startswith(r"| plat\*form | base | ")
    assert lines[4].startswith(r"| x\|y | 100.0 | ")
    assert lines[5].startswith(r"| \[a\](b) | 100.0 | ")


# ----------------------------------------------------------------------------- Not shown


@pytest.mark.parametrize(
    ("blocker", "line"),
    [
        pytest.param(
            Blocker(
                code="five_percent_unreachable",
                text="a 5% level needs 19 earlier changes and there are 12",
                clears="19 earlier changes",
            ),
            "- five_percent_unreachable: a 5% level needs 19 earlier changes and there are 12. "
            "Clears with: 19 earlier changes.",
            id="a-text-with-no-full-stop-gets-one",
        ),
        pytest.param(
            Blocker(
                code="log_coverage",
                text="The change log lists 7 events from 2026-10-01 to 2026-11-19; it may be "
                "incomplete: a cause that is not logged cannot be found.",
                clears="none: a standing caveat",
            ),
            "- log_coverage: The change log lists 7 events from 2026-10-01 to 2026-11-19; it may "
            "be incomplete: a cause that is not logged cannot be found. "
            "Clears with: none: a standing caveat.",
            id="a-text-with-one-keeps-it",
        ),
        pytest.param(
            Blocker(
                code="segment_sum_failed",
                text="the rows of a*b do not add to the all row",
                clears="a corrected export",
                where="a*b",
            ),
            r"- segment_sum_failed: the rows of a\*b do not add to the all row. "
            "Clears with: a corrected export.",
            id="a-name-from-a-file-is-escaped",
        ),
        pytest.param(
            Blocker(
                code="no_change_log",
                text="no change log was given and the headline is beyond all earlier changes",
                clears="`--changelog`",
            ),
            "- no_change_log: no change log was given and the headline is beyond all earlier "
            "changes. Clears with: `--changelog`.",
            id="the-clearing-input-keeps-its-code-span",
        ),
    ],
)
def test_a_blocker_line_is_the_code_the_text_and_the_input_that_clears_it(blocker, line):
    assert blocker_line(blocker) == line


def test_not_shown_holds_the_line_of_every_blocker_of_the_case(case_ledger, header):
    gates = compute_gates(case_ledger, header=header, events=(), has_brief=False)

    assert not_shown(gates) == [
        "- check_not_checkable: the check partial window could not be run: data_through is not "
        "given: date arithmetic alone cannot show that the last day is complete. "
        "Clears with: data_through in the header.",
        "- check_not_checkable: the check late-arriving data could not be run: no input of "
        "version 1 carries ingestion times. Clears with: ingestion times or an earlier export.",
        "- check_not_checkable: the check definition or tracking change could not be run: no "
        "change log was given. Clears with: a definition_change or tracking_change row in the "
        "change log.",
        "- check_not_checkable: the check players tie-out could not be run: no players file was "
        "given. Clears with: a players file and a matching breakdown.",
        "- time_of_year: time of year was not assessed. "
        "Clears with: not assessed: no annual seasonality or holiday model.",
    ]


# ----------------------------------------------------------------------------- escaping

MARKS = "[a](http://x) <b>x</b> & `y` | *z* ~w~"
MARKS_SHOWN = r"\[a\](http\://x) \<b\>x\</b\> \& \`y\` \| \*z\* \~w\~"


@pytest.mark.parametrize(
    ("text", "shown"),
    [
        ("variant_b and purchases_7d", "variant_b and purchases_7d"),  # identifiers stay readable
        ("_open and close_", r"\_open and close\_"),
        ("-3.5% and 0.5/0.5", "-3.5% and 0.5/0.5"),
        ("2024. a year", r"2024\. a year"),
        ("1) first", r"1\) first"),
        ("- item", r"\- item"),
        ("+ plus", r"\+ plus"),
        ("---", r"\---"),
        ("## Two", r"\## Two"),
        ("  indented  ", "indented"),
        (MARKS, MARKS_SHOWN),
        ("a\\b", "a\\\\b"),
        ("one\r\ntwo\x85three\u2028four", r"one\u000d\u000atwo\u0085three\u2028four"),
    ],
)
def test_prose_escaping_keeps_what_a_reader_needs_and_nothing_that_makes_structure(text, shown):
    assert escape_prose(text) == shown


@pytest.mark.parametrize(
    ("char", "escape"),
    [
        pytest.param("\x1b", r"\u001b", id="a-control"),
        pytest.param("\u2029", r"\u2029", id="a-paragraph-separator"),
        pytest.param("\ud800", r"\ud800", id="a-lone-surrogate"),
        pytest.param("\u200b", r"\u200b", id="a-zero-width-space"),
        pytest.param("\u034f", r"\u034f", id="the-combining-grapheme-joiner"),
        pytest.param("\u1160", r"\u1160", id="a-hangul-jungseong-filler"),
        pytest.param("\u17b4", r"\u17b4", id="a-khmer-inherent-vowel"),
        pytest.param("\u180b", r"\u180b", id="a-mongolian-variation-selector"),
        pytest.param("\u2065", r"\u2065", id="an-unassigned-point-among-the-invisible-operators"),
        pytest.param("\u3164", r"\u3164", id="the-hangul-filler"),
        pytest.param("\ufe0f", r"\ufe0f", id="a-variation-selector"),
        pytest.param("\uffa0", r"\uffa0", id="the-halfwidth-hangul-filler"),
        pytest.param("\ufff0", r"\ufff0", id="an-unassigned-special"),
        pytest.param("\u2800", r"\u2800", id="the-braille-blank"),
        pytest.param("\U000e0100", r"\U000e0100", id="a-variation-selector-of-the-supplement"),
    ],
)
def test_a_hidden_character_is_written_as_the_escape_that_reads_back_as_it(char, escape):
    for shown in (escape_prose(f"a{char}b"), code_span(f"a{char}b")):
        assert escape in shown and char not in shown


@pytest.mark.parametrize(
    ("text", "shown"),
    [
        ("header.md", "`header.md`"),
        ("a`b", "`a'b`"),
        ("``", "`''`"),
    ],
)
def test_a_code_span_holds_the_text_whatever_it_contains(text, shown):
    assert code_span(text) == shown
