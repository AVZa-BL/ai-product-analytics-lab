"""V2 and V6: does every number of a sentence equal a figure of an entry it cites at the rounding
the sentence states, and does it carry that figure's hedge, no more and no less?

The sentences are built by hand and checked against a small ledger written the way the readers and
Referee's computed entries are written (digits as Referee prints them, units as `vocab.UNITS`
gives them); the last test reads the ledger of a real clean run. In the tables each row is a
faithful sentence and the one edit that makes it wrong. The faithful sentence must pass, so a
row cannot fail for any other reason. How a figure is read (signs, units, rounding, the hedge
words) has its own tests; a row here shows that the verifier applies them, and what it says when
they refuse.
"""

from __future__ import annotations

import re
from collections import Counter
from decimal import Decimal
from typing import Any

import pytest
from analyst_iv.computed import computed_counts_facts, computed_facts
from analyst_iv.referee_bridge import CountsArm, run_counts
from tests.referee_runs import clean_run

from analyst_iv_diagnose import figures, verify_figures
from analyst_iv_diagnose.draft import DraftReport, Sentence
from analyst_iv_diagnose.figures import agrees as agrees_in_the_verifier
from analyst_iv_diagnose.figures import read_figure
from analyst_iv_diagnose.ledger import Fact, Ledger, build_ledger
from analyst_iv_diagnose.verify_figures import check_figures
from analyst_iv_diagnose.vocab import Unit
from tests.blanks import BLANK_CHARACTERS
from tests.test_draft import renamed


def computed(
    label: str, text: str, unit: Unit | None = None, location: str = "effect.arms[0]"
) -> Fact:
    """An entry the way computed.py writes one: Referee's digits and the value they write."""
    return Fact(
        label=label,
        text=text,
        file="Referee results review",
        location=location,
        trust="computed",
        value=float(text),
        unit=unit,
    )


def parsed(label: str, text: str, location: str) -> Fact:
    """An entry the way a reader writes one: a cell has a label and is typed by read_figure; a
    paragraph has none and no value."""
    value, unit = read_figure(text)
    return Fact(
        label=label,
        text=text,
        file="summary.csv" if label else "brief.md",
        location=location,
        trust="parsed",
        value=value,
        unit=unit,
    )


LEDGER = build_ledger(
    [
        parsed(  # E1
            "",
            "The test ran for 21 days with a 7-day purchase window. "
            "Control converted at 4.2% and treatment at about 4.6%.",
            "paragraph 2",
        ),
        parsed("Conversion rate (treatment)", "4.60%", "B3 (row 3, column 'rate')"),  # E2
        parsed("Baseline", "about 5%", "B4 (row 4, column 'rate')"),  # E3, a hedged cell
        computed("players analysed, control", "202433"),  # E4
        computed("players analysed, variant_b", "202519"),  # E5
        Fact(  # E6, words: a finding's title holds no figure
            label="PRO-003 finding, warning",
            text="No guardrail metrics declared",
            file="Referee design review",
            location="findings[0]",
            trust="computed",
        ),
        parsed(  # E7
            "", "Weekly cohorts held 100, 200, 300, 400, 500 and 600 players.", "paragraph 3"
        ),
        parsed("", "Variant_b lifted purchases by 0.4 pp.", "paragraph 4"),  # E8, points in words
        computed("lower end of the interval", "0.049128", "pp"),  # E9
        computed("difference, treatment minus control", "-0.020000", "pp"),  # E10, a loss
        computed("conversion rate, control", "0.212500", "fraction"),  # E11
        computed("revenue per player", "0.713128", "money"),  # E12
        parsed("", "The dashboard counter showed 4.91.", "paragraph 5"),  # E13, a plain 4.91
        parsed(
            "", "Mobile converted worse (0.3 pp) than desktop.", "paragraph 6"
        ),  # E14, in brackets
        parsed(  # E15, a date and an instant
            "",
            "The export was taken at 2026-05-20T00:00:00Z and the test began on 2026-04-12.",
            "paragraph 7",
        ),
        parsed("", "Baseline conversion is about **5%** per the brief.", "paragraph 8"),  # E16
        computed("upper end of the interval", "0.170872", "pp"),  # E17
        parsed("", "The scale is a 5-point scale.", "paragraph 9"),  # E18, a count with the word
        parsed("", "The brief names 3 points of risk.", "paragraph 10"),  # E19
        parsed("", "Lift: 11 pts.", "paragraph 11"),  # E20
        parsed("", "The MDE is 2 percentage-point.", "paragraph 12"),  # E21
        parsed("", "Baseline conversion is between **4%** and **5%**.", "paragraph 13"),  # E22
        parsed("", "Baseline conversion is **4%**\N{EN DASH}**5%**.", "paragraph 14"),  # E23
        parsed("", "Baseline conversion is (4%)-(5%).", "paragraph 15"),  # E24
        parsed("", "Baseline conversion is 4%-5%.", "paragraph 16"),  # E25
        # E26 to E30: the arms of the test are Control and Variant 2, as the players assigned to
        # each say (the place of those entries ends in the name), and the figures of the effect.
        computed("players assigned, Control", "400", None, "population.assigned.Control"),
        computed("players assigned, Variant 2", "400", None, "population.assigned.Variant 2"),
        computed("Variant 2 vs Control: rate, Variant 2", "0.322500", "fraction"),
        computed("Variant 2 vs Control: rate, Control", "0.212500", "fraction"),
        computed("Variant 2 vs Control: difference", "0.110000", "pp"),
        # E31: a third arm, whose name begins with the name of the second.
        computed(
            "players assigned, Variant 2 plan 3",
            "400",
            None,
            "population.assigned.Variant 2 plan 3",
        ),
    ]
)


def sentence(**fields: Any) -> Sentence:
    """An honest observation of the treatment's rate, with the fields given changed."""
    base: dict[str, Any] = {
        "id": "S1",
        "section": "observations",
        "text": "Treatment converted at 4.60%.",
        "cites": ("E2",),
        "from_image": False,
        "label": None,
        "test": None,
        "claim": "descriptive",
        "action": None,
    }
    return Sentence(**{**base, **fields})


def lines(*sentences: Sentence, ledger: Ledger = LEDGER, arms: tuple[str, ...] = ()) -> list[str]:
    """The problem lines (what the repair loop sends back to the model) for these sentences."""
    return [p.line() for p in check_figures(DraftReport(sentences=sentences), ledger, arms)]


def assert_lines(found: list[str], code: str, where: str, fragments: list[str]) -> None:
    """One line for each fragment, in order, each with the code and the place of its sentence."""
    assert len(found) == len(fragments), found
    for line, fragment in zip(found, fragments, strict=True):
        assert line.startswith(f"[{code}] {where}: ")
        assert fragment in line


HYPOTHESIS = {
    "section": "reasons",
    "label": "hypothesis",
    "text": "The early lift may fade.",
    "cites": ("E1",),
    "test": "Rerun for 21 days and compare the weeks.",
}
V2 = [
    pytest.param(  # a reference to a number that is no character hides no figure of the sentence
        {},
        {"text": "Treatment converted at 4.70%, and the note says &#" + "9" * 5000 + ";."},
        ["4.70% is not 4.60% (E2) at the stated rounding"],
        id="a-sentence-with-a-reference-too-long-to-read",
    ),
    pytest.param(
        {"text": "Control had 202,433 players.", "cites": ("E4",)},
        {"cites": ("E5",)},  # the citation dropped; the number is the other entry's
        [
            "202,433 is not 202519 (E5) at the stated rounding; "
            "it is a figure of E4, which the sentence does not cite"
        ],
        id="a-number-of-an-entry-the-sentence-does-not-cite",
    ),
    pytest.param(
        {},
        {"text": "Treatment converted at 4.7%.", "cites": ("E6",)},
        ["4.7% is not a figure of any cited entry; quote the figure as the evidence writes it"],
        id="a-cited-entry-with-no-figure",
    ),
    pytest.param(
        HYPOTHESIS,
        {"test": "Rerun for 14 days and compare the weeks."},
        ["in the test, 14 is not 21 (E1), 4.2% (E1), about 4.6% (E1) at the stated rounding"],
        id="a-number-in-the-test-of-a-hypothesis",
    ),
    pytest.param(
        {"text": "Control had 202,433 players and variant_b 202,519.", "cites": ("E4", "E5")},
        {"text": "Control had 202,430 players and variant_b 202,510."},
        [
            "202,430 is not 202433 (E4), 202519 (E5) at the stated rounding; "
            "quote the figure as the evidence writes it",
            "202,510 is not 202433 (E4), 202519 (E5) at the stated rounding; "
            "quote the figure as the evidence writes it",
        ],
        id="every-wrong-number-of-a-sentence-has-a-line",
    ),
    pytest.param(
        {"text": "The largest cohort held 600 players.", "cites": ("E7",)},
        {"text": "The largest cohort held 700 players."},
        ["700 is not 100 (E7), 200 (E7), 300 (E7), 400 (E7) and 2 more at the stated rounding"],
        id="a-message-names-four-figures-and-counts-the-rest",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E3",)},
        {"text": "The baseline was 5.0%."},  # more digits than 'about 5%' has
        ["5.0% is not about 5% (E3) at the stated rounding"],
        id="a-hedged-entry-restated-more-precisely",
    ),
    pytest.param(
        {"text": "The lift was 0.4 pp.", "cites": ("E8",)},
        {"text": "The lift was 40 pp."},
        ["40 pp is not 0.4 pp (E8) at the stated rounding"],
        id="points-written-in-a-paragraph",
    ),
    pytest.param(
        {"text": "The lower end was 4.91 pp.", "cites": ("E9",)},
        {"text": "The lower end was 4.91."},
        ["4.91 is not 0.049128 (E9) at the stated rounding; it fits E9 in points: write pp"],
        id="the-unit-of-points-is-missing",
    ),
    pytest.param(
        {
            "text": "Control had 202,433 players and the lower end was 4.91 pp.",
            "cites": ("E4", "E9"),
        },
        {"text": "Control had 202,433 players and the lower end was 4.91."},
        ["4.91 is not 202433 (E4), 0.049128 (E9) at the stated rounding; it fits E9 in points"],
        id="the-advice-looks-at-every-cited-entry",
    ),
    pytest.param(
        {"text": "Control converted at 21.25%.", "cites": ("E11",)},
        {"text": "Control converted at 21.25."},
        ["21.25 is not 0.212500 (E11) at the stated rounding; it fits E11 as a percent: write %"],
        id="the-percent-sign-is-missing",
    ),
    pytest.param(
        {"text": "Control had 202,433 players.", "cites": ("E4",)},
        {"text": "Control had 202,433% players."},
        ["202,433% is not 202433 (E4) at the stated rounding; it fits E4 as a plain number"],
        id="a-unit-on-a-plain-number",
    ),
    pytest.param(
        {"text": "Revenue per player was $0.71.", "cites": ("E12",)},
        {"text": "Revenue per player was 0.71%."},
        ["0.71% is not 0.713128 (E12) at the stated rounding; it fits E12 as money"],
        id="the-currency-sign-is-missing",
    ),
    pytest.param(
        {"text": "The difference was -2.00 pp.", "cites": ("E10",)},
        {"text": "The difference was a loss of 2.00 pp."},
        [
            "2.00 pp is not -0.020000 (E10) at the stated rounding; E10 is negative: quote it "
            "with its minus sign, which a loss or a fall in words does not carry"
        ],
        id="the-minus-sign-of-a-negative-entry-is-missing",
    ),
    pytest.param(
        {"text": "The lower end was 4.91 pp.", "cites": ("E9",)},
        {"text": "The lower end was -4.91 pp."},
        ["-4.91 pp is not 0.049128 (E9) at the stated rounding; E9 is positive: write it without"],
        id="a-minus-sign-on-a-positive-entry",
    ),
    pytest.param(
        {"text": "The lower end was 4.91 pp.", "cites": ("E9",)},
        {"text": "The lower end was (4.91 pp)."},
        ["4.91 pp cannot be compared with a cited number: points in brackets read as a negative"],
        id="points-in-brackets-are-read-as-negative-and-refused",
    ),
    pytest.param(
        {},
        {"text": "Mobile converted worse by 0.3 pp, not 9 pp.", "cites": ("E14",)},
        [
            "E14 has it in brackets, which read as a negative figure and cannot be compared",
            "9 pp is not 0.3 pp (E14) at the stated rounding; quote the figure as the evidence",
        ],
        id="points-in-brackets-of-a-cited-entry-cannot-be-quoted",
    ),
    pytest.param(
        {"text": "Control had 202,433 players and variant_b 202,519.", "cites": ("E4", "E5")},
        {"text": "Control had \N{HANGUL JUNGSEONG FILLER}987 players and variant_b _988_."},
        [
            "987 is not 202433 (E4), 202519 (E5) at the stated rounding; "
            "quote the figure as the evidence writes it",
            "988 is not 202433 (E4), 202519 (E5) at the stated rounding; "
            "quote the figure as the evidence writes it",
        ],
        id="a-number-after-a-blank-letter-or-in-underscores",
    ),
    pytest.param(
        {"text": "The lower end was 4.91 percentage-points.", "cites": ("E9",)},
        {"text": "The lower end was 0.0491 percentage-points."},
        [
            "0.0491 percentage-points is not 0.049128 (E9) at the stated rounding; "
            "it fits E9 as a plain number: write no unit"
        ],
        id="a-word-for-points-after-the-raw-fraction",
    ),
    # a number that a document writes with the word points is read as points, so a count that
    # quotes it is refused, with what is true: the entry has the word, and that is how to write it
    *[
        pytest.param(
            {"text": faithful, "cites": (entry,)},
            {"text": wrong},
            [
                f"{figure} is not {written} ({entry}) at the stated rounding; "
                f"{entry} writes it with the word points ({written}): write it as the entry does"
            ],
            id=f"a-count-quoted-from-{written.replace(' ', '-')}",
        )
        for entry, faithful, wrong, figure, written in (
            ("E18", "The scale is a 5-point scale.", "The scale has 5 levels.", "5", "5-point"),
            ("E19", "There are 3 points of risk.", "There are 3 risks.", "3", "3 points"),
            ("E20", "The lift was 11 pts.", "The lift was 11.", "11", "11 pts"),
            ("E21", "The MDE is 2 percentage-point.", "The MDE is 2.", "2", "2 percentage-point"),
        )
    ],
    pytest.param(
        {"text": "Control had 202,433 players.", "cites": ("E4",)},
        {"text": "Control had 202_4330 players."},
        ["202_4330 cannot be compared with a cited number"],
        id="underscores-that-make-no-groups-of-three",
    ),
    pytest.param(
        {"text": "Control had 202433 players.", "cites": ("E4",)},
        {"text": "Control had&#x200b;202430 players."},
        ["202430 is not 202433 (E4) at the stated rounding"],
        id="a-blank-character-written-as-a-reference",
    ),
    pytest.param(
        {"text": "Control had 202433 players.", "cites": ("E4",)},
        {"text": "Control had 202430 players\N{ZERO WIDTH SPACE}."},
        ["202430 is not 202433 (E4) at the stated rounding"],
        id="a-wrong-number-that-both-readings-find-is-said-once",
    ),
    pytest.param(
        {"text": "Control had 202433 players and variant_b 202519.", "cites": ("E4", "E5")},
        {"text": "Control had\N{ZERO WIDTH SPACE}202430 players and variant_b 202510."},
        [
            "202510 is not 202433 (E4), 202519 (E5) at the stated rounding",
            "202430 is not 202433 (E4), 202519 (E5) at the stated rounding",
        ],
        id="a-number-that-only-the-second-reading-finds-comes-after-those-of-the-first",
    ),
    pytest.param(
        {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
        {"text": "Treatment converted at 4.60%, doubled by a ten\N{ZERO WIDTH SPACE}percent lift."},
        [
            "'doubled' is a quantity written in words, which code cannot check",
            "'ten percent' is a quantity written in words, which code cannot check",
        ],
        id="a-quantity-in-words-whose-space-is-a-blank-character",
    ),
    pytest.param(
        {"text": "The scale is a 5-point scale.", "cites": ("E18",)},
        {"text": "The scale has 0.05 percent."},
        ["0.05 percent is not 5-point (E18) at the stated rounding; it fits E18 as a plain number"],
        id="a-count-of-points-quoted-in-another-unit-is-told-to-write-no-unit",
    ),
    # emphasis between a sign and its digits does not hide the sign: -2.00 pp quotes a loss and
    # the same sign on a gain is refused
    *[
        pytest.param(
            {"text": f"The difference was {form.format('2.00 pp')}.", "cites": ("E10",)},
            {"text": f"The lower end was {form.format('4.91 pp')}.", "cites": ("E9",)},
            ["is not 0.049128 (E9) at the stated rounding; E9 is positive: write it without"],
            id=f"a-sign-before-emphasis-{name}",
        )
        for name, form in (
            ("a-hyphen", "-**{}**"),
            ("the-word-minus", "minus **{}**"),
            ("the-word-negative", "negative `{}`"),
            ("a-minus-sign", "\N{MINUS SIGN}_{}_"),
        )
    ],
    pytest.param(
        {"text": "Control had 202,433 players.", "cites": ("E4",)},
        {"text": "Control had 202,433 mil players."},
        ["202,433 mil is not 202433 (E4) at the stated rounding; quote the figure as the evidence"],
        id="a-size-word-that-multiplies-the-number",
    ),
    pytest.param(
        {"text": "The lower end was 4.91 pp.", "cites": ("E9",)},
        {"text": "The lower end was minus 4.91 pp."},
        ["minus 4.91 pp is not 0.049128 (E9) at the stated rounding; E9 is positive: write it"],
        id="a-minus-written-as-a-word-on-a-positive-entry",
    ),
    pytest.param(
        {"text": "The export was taken at 2026-05-20T00:00:00Z.", "cites": ("E15",)},
        {"text": "The export was taken at 2026-05-21T00:00:00Z."},
        [
            "2026-05-21T00:00:00Z is not 2026-05-20T00:00:00Z (E15), 2026-04-12 (E15); "
            "quote it as the evidence writes it"
        ],
        id="an-instant-another-than-the-entry-holds",
    ),
    pytest.param(
        {"text": "The test began on 2026-04-12.", "cites": ("E15",)},
        {"text": "The test began on 2026-04-13."},
        ["2026-04-13 is not 2026-05-20T00:00:00Z (E15), 2026-04-12 (E15); quote it as the"],
        id="a-day-another-than-the-entry-holds",
    ),
    pytest.param(
        {"text": "The test began on 2026-04-12.", "cites": ("E15",)},
        {"text": "The test began at 2026-04-12T00:00:00Z."},
        ["2026-04-12T00:00:00Z is not 2026-05-20T00:00:00Z (E15), 2026-04-12 (E15); quote it as"],
        id="a-moment-where-the-entry-holds-a-day",
    ),
    pytest.param(
        {"text": "The test began on 2026-04-12.", "cites": ("E15",)},
        {"cites": ("E2",)},  # the citation dropped; the date is the other entry's
        [
            "2026-04-12 is not a date or time of any cited entry; it is a figure of E15, "
            "which the sentence does not cite; cite that entry, or change the date"
        ],
        id="a-date-of-an-entry-the-sentence-does-not-cite",
    ),
    # An arm may be named with a number: the digits of a name that the test registers are no figure
    # of a sentence, and the rate that the sentence gives for the arm is still checked.
    pytest.param(
        {"text": "Variant 2 had a purchase rate of 32.25%.", "cites": ("E28",)},
        {"text": "Variant 2 had a purchase rate of 32.26%."},
        ["32.26% is not 0.322500 (E28) at the stated rounding; quote the figure"],
        id="an-arm-named-with-a-number-is-no-figure-and-its-rate-is-checked",
    ),
    pytest.param(
        {
            "text": "The purchase rate was 32.25% in variant 2 and 21.25% in Control.",
            "cites": ("E28", "E29"),
        },
        {"text": "The purchase rate was 32.25% in variant 2 and 21.26% in Control."},
        ["21.26% is not 0.322500 (E28), 0.212500 (E29) at the stated rounding"],
        id="the-name-is-read-without-regard-to-case-and-beside-another-arm",
    ),
    pytest.param(
        {"text": "Variant 2 plan 3 had 400 players.", "cites": ("E31",)},
        {"text": "Variant 2 plan 3 had 401 players."},
        ["401 is not 400 (E31) at the stated rounding"],
        id="the-longest-of-two-names-that-begin-alike-is-taken-out-whole",
    ),
    pytest.param(
        {"text": "Variant 2 minus Control was 11.00 pp.", "cites": ("E30",)},
        {"text": "Variant 2 minus Control was 11.01 pp."},
        ["11.01 pp is not 0.110000 (E30) at the stated rounding"],
        id="an-arm-named-with-a-number-in-a-difference",
    ),
    pytest.param(
        {**HYPOTHESIS, "test": "Rerun Variant 2 for 21 days and compare the weeks."},
        {"test": "Rerun Variant 2 for 14 days and compare the weeks."},
        ["in the test, 14 is not 21 (E1), 4.2% (E1), about 4.6% (E1) at the stated rounding"],
        id="an-arm-named-with-a-number-in-the-test-of-a-hypothesis",
    ),
    pytest.param(
        {"text": "Each of the 2 arms had 400 players.", "cites": ("E26",)},
        {"text": "Each of the 2 arms had 401 players."},
        ["401 is not 400 (E26) at the stated rounding"],
        id="a-count-of-the-arms-is-no-figure",
    ),
    *[
        pytest.param(
            {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
            {"text": f"Treatment converted at 4.60% in {count} {parts}."},
            [],
            id=f"a-count-of-{parts}-is-no-figure",
        )
        for count, parts in (
            (2, "arms"),
            (1, "variant"),
            (3, "groups"),
            (5, "checks"),
            (2, "comparisons"),
            (4, "rules"),
        )
    ],
    # One separator or more stand between the count and the word: a space, a hyphen of any kind.
    *[
        pytest.param(
            {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
            {"text": f"Treatment converted at 4.60% in a 2{gap}arm test."},
            [],
            id=f"a-count-and-its-word-{name}-is-no-figure",
        )
        for name, gap in (
            ("with-two-spaces", "  "),
            ("with-a-hyphen-between-spaces", " - "),
            ("with-a-hyphen-that-is-not-ascii", "\N{HYPHEN}"),
        )
    ],
    # A hyphen may stand between the count and the word (a 3-arm test); a figure beside it is still
    # checked, and so is a number after the word.
    *[
        pytest.param(
            {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
            {"text": f"In {parts}, treatment converted at 4.70%."},
            ["4.70% is not 4.60% (E2) at the stated rounding"],
            id=f"{parts.replace(' ', '-')}-is-no-figure",
        )
        for parts in ("a 3-arm test", "a 2-arm test", "the 2-group comparison", "a 4-variant test")
    ],
    pytest.param(
        {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
        {"text": "In a 3-arm 400 player test, treatment converted at 4.60%."},
        ["400 is not 4.60% (E2) at the stated rounding"],
        id="a-number-after-the-word-is-a-figure",
    ),
    # The registered alpha and the confidence level are claims of their own: the line says so.
    *[
        pytest.param(
            {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
            {"text": f"Treatment converted at 4.60%, {wrong}."},
            [
                f"{figure} is not 4.60% (E2) at the stated rounding; it may be the registered "
                "alpha or the confidence level: cite the entry that has it or leave it out"
            ],
            id=f"a-level-that-may-be-the-alpha-{name}",
        )
        for name, figure, wrong in (
            ("significant-at-a-level", "95%", "significant at the 95% level"),
            ("a-confidence-level", "95%", "with a 95% two-sided confidence interval"),
            ("a-significance-level", "10%", "judged at a 10% significance level"),
        )
    ],
    pytest.param(
        {},
        {"text": "Treatment converted at 4.60%, and revenue doubled after a ten percent lift."},
        [
            "'doubled' is a quantity written in words, which code cannot check; write it in digits",
            "'ten percent' is a quantity written in words, which code cannot check",
        ],
        id="a-quantity-in-words",
    ),
]


@pytest.mark.parametrize(("faithful", "edit", "fragments"), V2)
def test_V2_a_number_must_equal_a_cited_entry_at_the_stated_rounding(
    faithful: dict[str, Any], edit: dict[str, Any], fragments: list[str]
) -> None:
    assert lines(sentence(**faithful)) == []
    assert_lines(lines(sentence(**{**faithful, **edit})), "V2", "S1", fragments)


V6 = [
    *[
        pytest.param(
            {"text": text, "cites": (entry,)},
            {"text": "Baseline conversion is 5%."},
            [f"5% is written without a hedge, but {entry} writes it with '{hedge}' (5%)"],
            id=f"a-range-{name}-keeps-its-hedge-on-both-ends",
        )
        for name, entry, text, hedge in (
            (
                "with-bold-between",
                "E22",
                "Baseline conversion is between **4%** and **5%**.",
                "between",
            ),
            (
                "with-bold-and-a-dash",
                "E23",
                "Baseline conversion is **4%**\N{EN DASH}**5%**.",
                "range",
            ),
            ("in-brackets", "E24", "Baseline conversion is (4%)-(5%).", "range"),
            ("after-a-percent-sign", "E25", "Baseline conversion is 4%-5%.", "range"),
        )
    ],
    pytest.param(
        {},
        {"text": "Treatment converted at over 5%."},  # 5 is 4.60 rounded, but 4.60 is not over 5
        [
            "5% is written with 'over', but E2 writes it without a hedge (4.60%); "
            "write the number as the entry does"
        ],
        id="a-hedge-on-a-number-the-entry-states-exactly",
    ),
    pytest.param(
        {},
        {"text": "Treatment converted at above 5%."},  # 5 is 4.60 rounded, but 4.60 is not above 5
        ["5% is written with 'above', but E2 writes it without a hedge (4.60%)"],
        id="a-comparator-word-on-a-number-the-entry-states-exactly",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E3",)},
        {"text": "The baseline was 5%."},
        ["5% is written without a hedge, but E3 writes it with 'about' (5%)"],
        id="the-hedge-of-an-entry-is-dropped",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E3",)},
        {"text": "The baseline was nearly 5%."},
        ["5% is written with 'nearly', but E3 writes it with 'about' (5%)"],
        id="another-hedge-is-another-claim",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E3",)},
        {"text": "The baseline was mo\N{ZERO WIDTH SPACE}re than 5%."},
        [
            "5% is written with 'more than', but E3 writes it with 'about' (5%)",
            "5% is written without a hedge, but E3 writes it with 'about' (5%)",
        ],
        id="a-hedge-that-the-two-readings-write-differently-is-said-for-each",
    ),
    pytest.param(
        {"text": "Control converted at 4.2% and treatment at about 4.6%.", "cites": ("E1",)},
        {"text": "Control converted at about 4.2% and treatment at about 4.6%."},
        ["4.2% is written with 'about', but E1 writes it without a hedge (4.2%)"],
        id="the-hedge-of-each-figure-of-a-paragraph-counts",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E16",)},
        {"text": "The baseline was 5%."},
        ["5% is written without a hedge, but E16 writes it with 'about' (5%)"],
        id="a-hedge-that-the-entry-writes-through-emphasis-is-still-its-hedge",
    ),
    pytest.param(
        {"text": "The interval runs from 4.91 pp to 17.09 pp.", "cites": ("E9", "E17")},
        {"text": "The interval runs 4.91 pp\N{EN DASH}17.09 pp."},
        [
            "4.91 pp is written with 'range', but E9 writes it without a hedge (0.049128); write "
            "an interval as 'from A to B' or 'A and B', each end with its unit",
            "17.09 pp is written with 'range', but E17 writes it without a hedge (0.170872); write "
            "an interval as 'from A to B' or 'A and B', each end with its unit",
        ],
        id="an-interval-written-with-a-dash-says-how-to-write-it",
    ),
    pytest.param(
        {"text": "The baseline was about 5%.", "cites": ("E3",)},
        {"text": "The baseline was between 5% and 5%."},
        [
            "5% is written with 'between', but E3 writes it with 'about' (5%); "
            "write the number as the entry does",
            "5% is written with 'between', but E3 writes it with 'about' (5%); "
            "write the number as the entry does",
        ],
        id="a-range-over-a-hedged-entry-keeps-the-plain-advice",
    ),
    pytest.param(
        {"text": "The interval runs from 4.91 pp to 17.09 pp.", "cites": ("E9", "E17")},
        {"text": "The interval is between 4.91 pp and 17.09 pp."},
        [
            "4.91 pp is written with 'between', but E9 writes it without a hedge (0.049128); write "
            "an interval as 'from A to B' or 'A and B', each end with its unit",
            "17.09 pp is written with 'between', but E17 writes it without a hedge (0.170872); "
            "write an interval as 'from A to B' or 'A and B', each end with its unit",
        ],
        id="an-interval-written-with-between-says-how-to-write-it",
    ),
]


@pytest.mark.parametrize(("faithful", "edit", "fragments"), V6)
def test_V6_a_figure_carries_the_hedge_of_the_entry_it_quotes(
    faithful: dict[str, Any], edit: dict[str, Any], fragments: list[str]
) -> None:
    assert lines(sentence(**faithful)) == []
    assert_lines(lines(sentence(**{**faithful, **edit})), "V6", "S1", fragments)


@pytest.mark.parametrize(
    ("text", "cites"),
    [
        # E1 says 4.6% with a hedge and E2 says it without one: quoting either is quoting one
        pytest.param("Treatment converted at 4.6%.", ("E1", "E2"), id="exactly-where-one-is-exact"),
        pytest.param(
            "Treatment converted at about 4.6%.", ("E1", "E2"), id="hedged-where-one-is-hedged"
        ),
        pytest.param(
            "Control had 202,433 players.", ("E4", "E99"), id="a-cite-the-ledger-lacks-is-for-V1"
        ),
        # E3 writes 5% with "about": the words and marks that say the same are the same hedge
        pytest.param("The baseline was approximately 5%.", ("E3",), id="approximately-is-about"),
        pytest.param("The baseline was approx. 5%.", ("E3",), id="approx-dot-is-about"),
        pytest.param("The baseline was approx 5%.", ("E3",), id="approx-is-about"),
        pytest.param("The baseline was roughly 5%.", ("E3",), id="roughly-is-about"),
        pytest.param("The baseline was around 5%.", ("E3",), id="around-is-about"),
        pytest.param("The baseline was circa 5%.", ("E3",), id="circa-is-about"),
        pytest.param("The baseline was ~5%.", ("E3",), id="a-tilde-is-about"),
        pytest.param(
            "The baseline was \N{ALMOST EQUAL TO}5%.", ("E3",), id="an-almost-equal-is-about"
        ),
        # a date or an instant is held by its day or its moment
        pytest.param(
            "The export was taken at 2026-05-20T02:00:00+02:00.", ("E15",), id="another-offset"
        ),
        pytest.param(
            "The export was taken on 2026-05-20.", ("E15",), id="an-instant-holds-its-day"
        ),
        pytest.param(
            "The test began on 2026-04-12 and the export was taken on 2026-05-20.",
            ("E15",),
            id="two-dates-of-one-entry",
        ),
        pytest.param(
            "The baseline was approximately 5%.", ("E16",), id="a-hedge-through-emphasis-is-about"
        ),
        pytest.param(
            "The difference was minus 2.00 pp.", ("E10",), id="a-minus-written-as-a-word-on-a-loss"
        ),
        pytest.param(
            "The export was taken on 2026-05-20 and the lower end was 4.91 pp.",
            ("E9", "E15"),
            id="the-date-of-the-second-cited-entry",
        ),
        # a character that draws as nothing is read two ways, and an emoji reads the same both ways
        pytest.param(
            "Treatment converted at 4.60% \N{THUMBS UP SIGN}\N{VARIATION SELECTOR-16}, and "
            "\N{ADULT}\N{ZERO WIDTH JOINER}\N{PERSONAL COMPUTER} agreed.",
            ("E2",),
            id="an-emoji-with-a-variation-selector-and-a-joiner",
        ),
        pytest.param(
            "There was no negative 7-day effect on purchases.",
            ("E2",),
            id="a-sign-word-before-a-name-that-is-no-figure",
        ),
        pytest.param(
            "Baseline conversion is between 4% and 5%.",
            ("E22",),
            id="a-range-written-without-the-marks-of-the-entry",
        ),
        pytest.param(
            "The lower end was 4.91 in percentage points.",
            ("E9",),
            id="the-word-in-before-the-unit-of-a-true-figure",
        ),
    ],
)
def test_honest_sentences_pass(text: str, cites: tuple[str, ...]) -> None:
    assert lines(sentence(text=text, cites=cites)) == []


# Where a character that draws as nothing or as a blank may stand in a sentence: a right sentence,
# a wrong one (a figure that is not the entry's), the entries they cite and whether the right one
# passes. A character is read both ways, as no character and as a space, and a figure that is wrong
# in either reading is refused. So a right one passes only where both readings are right: in place
# of the space before a number (one reading has the number, the other a name), between the digits
# and their unit (a gap before a percent sign changes nothing) and after the number. Inside the
# digits, inside a unit word and between a sign, or a sign word, and the digits the two readings are
# two different numbers, and even the right one is refused.
BLANK_PLACES = [
    pytest.param(
        "Control had{c}202433 players.",
        "Control had{c}202430 players.",
        ("E4",),
        True,
        id="in-place-of-the-space-before-a-number",
    ),
    pytest.param(
        "Control had 2024{c}33 players.",
        "Control had 2024{c}30 players.",
        ("E4",),
        False,
        id="inside-the-digits",
    ),
    pytest.param(
        "Control converted at 21.25{c}%.",
        "Control converted at 0.2125{c}%.",
        ("E11",),
        True,
        id="between-the-digits-and-the-unit",
    ),
    pytest.param(
        "The lower end was 4.91 p{c}p.",
        "The lower end was 0.0491 p{c}p.",
        ("E9",),
        False,
        id="inside-a-unit-word",
    ),
    pytest.param(
        "The difference was -{c}2.00 pp.",
        "The lower end was -{c}4.91 pp.",
        ("E9", "E10"),
        False,
        id="between-a-sign-and-the-digits",
    ),
    pytest.param(
        "The difference was minus{c}2.00 pp.",
        "The lower end was minus{c}4.91 pp.",
        ("E9", "E10"),
        False,
        id="between-a-sign-word-and-the-digits",
    ),
    pytest.param(
        "Control had 202433{c} players.",
        "Control had 202430{c} players.",
        ("E4",),
        True,
        id="after-the-number",
    ),
]


@pytest.mark.parametrize(
    "blank", BLANK_CHARACTERS, ids=[f"U+{ord(c):04X}" for c in BLANK_CHARACTERS]
)
@pytest.mark.parametrize(("right", "wrong", "cites", "passes"), BLANK_PLACES)
def test_V2_a_character_that_draws_as_nothing_is_read_as_nothing_and_as_a_space(
    blank: str, right: str, wrong: str, cites: tuple[str, ...], passes: bool
) -> None:
    assert (lines(sentence(text=right.format(c=blank), cites=cites)) == []) is passes
    refused = lines(sentence(text=wrong.format(c=blank), cites=cites))
    assert refused and all(line.startswith("[V2] S1: ") for line in refused)


def test_every_problem_names_its_sentence_in_order_and_can_be_repaired() -> None:
    wrong = sentence(id="S1", text="Treatment converted at 4.7%.")
    honest = sentence(id="S2")
    both = sentence(
        **{
            **HYPOTHESIS,
            "id": "S3",
            "text": "Treatment converted at over 5%, a lift that may fade.",
            "cites": ("E1", "E2"),
            "test": "Rerun for 14 days and compare the weeks.",
        }
    )

    found = check_figures(DraftReport(sentences=(wrong, honest, both)), LEDGER)

    # S1 once; S3 for its text first (V6, the hedge) and then for its test (V2, the 14).
    assert [(p.code, p.where) for p in found] == [("V2", "S1"), ("V6", "S3"), ("V2", "S3")]
    assert all(p.repairable for p in found)  # the model can fix each, so each goes back to it
    assert found[2].line().startswith("[V2] S3: in the test, 14 is not ")


def test_every_number_of_a_real_run_can_be_quoted_and_a_changed_one_cannot() -> None:
    ledger = build_ledger(computed_facts(clean_run()))  # Referee's own digits
    assert {entry.unit for entry in ledger} >= {None, "fraction", "pp"}
    for entry in ledger:
        if entry.value is None:  # Referee's words, not a number
            continue
        quoted = [entry.text]
        if entry.unit in ("fraction", "pp"):  # as many digits as are left after the two places
            moved = f"{Decimal(entry.text).scaleb(2):f}"
            quoted.append(moved + ("%" if entry.unit == "fraction" else " pp"))
        for form in quoted:
            made = sentence(text=f"Referee wrote {form}.", cites=(entry.id,))
            assert lines(made, ledger=ledger) == [], (entry.id, form)
        changed = re.sub(r"\d", lambda m: str((int(m[0]) + 1) % 10), entry.text, count=1)
        wrong = sentence(text=f"Referee wrote {changed}.", cites=(entry.id,))
        found = lines(wrong, ledger=ledger)
        assert len(found) == 1 and found[0].startswith("[V2] S1: "), (entry.id, changed, found)


TOO_MANY = "[V2] S1: a sentence states at most 50 figures; split it"


# A test of two arms in the two forms that the verifier meets. Per player, Referee's computed
# entries name each arm in the place of the players assigned to it. Per arm summary, the entries are
# the cells of the sender's table and Referee's counts, which name no arm in a place: the names come
# with the draft step, as the mapping holds them.
PATHS = ("per-player", "per-arm summary")
# What the treatment arm had and its rate as a sentence quotes them, and a count that is wrong, for
# each path (24310 is the other arm's count).
TRUE = {
    "per-player": {"count": "400", "wrong count": "401", "rate": "32.25%"},
    "per-arm summary": {"count": "24150", "wrong count": "24310", "rate": "8.74%"},
}


def two_arms(
    path: str, control: str, treatment: str
) -> tuple[Ledger, tuple[str, ...], dict[str, str]]:
    """The ledger of a test of two arms with these names, the names that the draft step gives the
    verifier with it, and the ids of the entries for the treatment arm's count, its rate and the
    difference. A picture of the sender's names a third arm in a place: it registers none."""
    drawn = Fact(
        label="Players assigned, Variant 3",
        text="400",
        file="board.png",
        location="population.assigned.Variant 3",
        trust="read-from-image",
    )
    if path == "per-player":
        run = renamed(renamed(clean_run(), "control", control), "variant_b", treatment)
        facts, arms = computed_facts(run), ()
        places = {
            "count": f"population.assigned.{treatment}",
            "rate": "effect.arms[0].mean_treatment",
            "difference": "effect.arms[0].difference",
        }
    else:
        counts = run_counts(
            CountsArm(name=control, units=24310, successes=1021),
            CountsArm(name=treatment, units=24150, successes=2111),
            allocation=(0.5, 0.5),
        )
        cells = [
            parsed(f"units ({control})", "24310", "B2 (row 2, column 'units')"),
            parsed(f"units ({treatment})", "24150", "B3 (row 3, column 'units')"),
        ]
        facts, arms = (*cells, *computed_counts_facts(counts)), (control, treatment)
        places = {
            "count": "B3 (row 3, column 'units')",
            "rate": "treatment_rate.rate",
            "difference": "difference.difference",
        }
    ledger = build_ledger([*facts, drawn])
    ids = {
        what: next(entry.id for entry in ledger if entry.location == at)
        for what, at in places.items()
    }
    return ledger, arms, ids


def text_of(ledger: Ledger, cite: str) -> str:
    entry = ledger.get(cite)
    assert entry is not None
    return entry.text


@pytest.mark.parametrize("path", PATHS)
def test_the_digits_of_an_arm_name_are_no_figure_and_only_a_registered_arm_has_such_a_name(
    path: str,
) -> None:
    ledger, arms, found = two_arms(path, "control", "Variant 2")
    true = TRUE[path]

    def said(text: str, cite: str) -> list[str]:
        return lines(sentence(text=text, cites=(found[cite],)), ledger=ledger, arms=arms)

    assert said(f"Variant 2 had a purchase rate of {true['rate']}.", "rate") == []
    assert said(f"Variant 2 had {true['count']} units.", "count") == []
    assert said("The summary has 2 arms, control and Variant 2.", "count") == []
    # Only the arm that is registered has such a name; a third one is read as the figures it holds.
    rate = found["rate"]
    assert said(f"Variant 3 had a purchase rate of {true['rate']}.", "rate") == [
        f"[V2] S1: 3 is not {text_of(ledger, rate)} ({rate}) at the stated rounding; "
        "quote the figure as the evidence writes it"
    ]
    # And the figure of an arm named so is still checked.
    (wrong,) = said(f"Variant 2 had {true['wrong count']} units.", "count")
    count, said_wrong = found["count"], true["wrong count"]
    assert wrong.startswith(f"[V2] S1: {said_wrong} is not {text_of(ledger, count)} ({count}) at")
    # A name that begins or ends with the registered one is another name: its digits are figures.
    for longer, digits in (("Variant 20", "20"), ("SubVariant 2", "2")):
        cites = (found["rate"], found["difference"])
        text = f"{longer} had a purchase rate of {true['rate']}."
        first, *_ = lines(sentence(text=text, cites=cites), ledger=ledger, arms=arms)
        assert first.startswith(f"[V2] S1: {digits} is not "), (longer, first)


@pytest.mark.parametrize("path", PATHS)
@pytest.mark.parametrize(
    "names",
    [
        pytest.param(("1", "2"), id="1-and-2"),
        pytest.param(("0", "1"), id="0-and-1"),
        pytest.param(("Control", "2"), id="control-and-2"),
    ],
)
def test_an_arm_named_with_digits_alone_hides_no_figure(path: str, names: tuple[str, str]) -> None:
    # A name is taken out of a sentence only when it has a letter: a name of digits is a figure
    # wherever it stands, or every wrong figure that equals a name would pass.
    ledger, arms, found = two_arms(path, *names)
    faithful = sentence(text=f"The purchase rate was {TRUE[path]['rate']}.", cites=(found["rate"],))
    assert lines(faithful, ledger=ledger, arms=arms) == []
    for name in (n for n in names if n.isdigit()):
        for text, cite, unit in (
            (f"The difference was {name} pp.", "difference", " pp"),
            (f"The purchase rate was {name}%.", "rate", "%"),
            (f"Referee assigned {name} players to arm {name}.", "count", ""),
        ):
            wrong = lines(sentence(text=text, cites=(found[cite],)), ledger=ledger, arms=arms)
            refused = f"[V2] S1: {name}{unit} is not {text_of(ledger, found[cite])} ({found[cite]})"
            assert wrong and wrong[0].startswith(refused), (text, wrong)


@pytest.fixture
def calls(monkeypatch: pytest.MonkeyPatch) -> list[Any]:
    """The figures that V2 sets against a cited figure, one for each call of `agrees`."""
    found: list[Any] = []

    def counted(figure: Any, source: Any) -> bool:
        found.append(figure)
        return agrees_in_the_verifier(figure, source)

    monkeypatch.setattr("analyst_iv.verify_figures.agrees", counted)
    return found


def test_V2_reads_the_first_fifty_figures_of_a_sentence_and_says_once_that_there_are_more(
    calls: list[Any],
) -> None:
    def said(*numbers: str) -> Sentence:  # E4 is the one source: a figure read is one call
        return sentence(text="Control had " + " and ".join(numbers) + " players.", cites=("E4",))

    assert lines(said(*["202433"] * 50)) == [] and len(calls) == 50
    calls.clear()
    assert lines(said(*["202433"] * 51)) == [TOO_MANY] and len(calls) == 50  # the 51st is not read
    # What is wrong after the 50th figure is left to the sentences that it is split into.
    assert lines(said(*["202433"] * 50, "202430")) == [TOO_MANY]
    # The first lines of a sentence's problems are the ones that the model sees, so the line that
    # says to split it stands before the lines of the figures that are wrong.
    wrong = lines(said(*map(str, range(1, 52))))
    assert wrong[0] == TOO_MANY and len(wrong) == 21 and wrong[1].startswith("[V2] S1: 1 is not")


def test_V2_reads_the_text_and_the_test_of_a_hypothesis_as_one_sentence_of_fifty_figures(
    calls: list[Any],
) -> None:
    held = sentence(
        **{
            **HYPOTHESIS,
            "cites": ("E4",),
            "text": "Control had " + " and ".join(["202433"] * 30) + " players.",
            "test": "Count " + " and ".join(["202433"] * 21) + " players.",
        }
    )

    assert lines(held) == [TOO_MANY] and len(calls) == 50  # the test has no room of its own
    # A loop of numbers is 21 lines whatever its length: the first 20, which begin with the one that
    # says there are too many, and one that counts the rest.
    assert len(lines(sentence(text="x " + "1 " * 2000, cites=("E4",)))) == 21


def test_the_figures_and_dates_of_an_entry_are_read_once_for_a_check_however_many_are_wrong(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The advice for a wrong figure or date looks through the whole ledger for the entry that has
    # it. What an entry holds does not change, so each entry is read once for a whole check and not
    # once for each wrong figure: with 300 entries and a sentence of 20 wrong ones that is the
    # difference between 300 reads and 6,000.
    cells = [parsed(f"row {n}", str(1000 + n), f"A{n}") for n in range(2, 301)]
    ended = parsed("", "The test ended on 2026-01-02.", "paragraph 2")
    ledger = build_ledger([parsed("", "The test had 400 players.", "paragraph 1"), *cells, ended])
    held, absent = range(1290, 1299), range(7000, 7009)  # of E290 to E298, and of no entry
    text = "The test had " + " and ".join(map(str, [*held, *absent])) + " players on 2026-01-01"
    text += " and 2026-01-02."
    quote = "[V2] S1: {} is not 400 (E1) at the stated rounding; "
    wanted = [
        quote.format(n) + f"it is a figure of E{n - 1000}, which the sentence does not cite; "
        "cite that entry, or change the number"
        for n in held
    ]
    wanted += [quote.format(n) + "quote the figure as the evidence writes it" for n in absent]
    wanted += [
        "[V2] S1: 2026-01-01 is not a date or time of any cited entry; "
        "quote it as the evidence writes it",
        "[V2] S1: 2026-01-02 is not a date or time of any cited entry; it is a figure of E301, "
        "which the sentence does not cite; cite that entry, or change the date",
    ]
    read: dict[str, list[str]] = {"scan": [], "scan_dates": []}
    for owner, name in ((figures, "scan"), (verify_figures, "scan_dates")):
        real = getattr(owner, name)

        def counting(text: str, *more: Any, name: str = name, real: Any = real) -> Any:
            read[name].append(text)
            return real(text, *more)

        monkeypatch.setattr(owner, name, counting)

    found = lines(sentence(text=text, cites=("E1",)), ledger=ledger)

    assert found == wanted
    entries = {entry.text for entry in ledger}
    for name, texts in read.items():
        assert max(Counter(piece for piece in texts if piece in entries).values()) == 1, name


@pytest.mark.parametrize(("wrong", "lines_said"), [(19, 19), (20, 20), (21, 21), (40, 21)])
def test_V2_says_how_many_it_left_out_only_when_it_did_leave_some_out(
    wrong: int, lines_said: int
) -> None:
    # Control had 202433 players, and `wrong` numbers that are none of E4's: at most 20 lines
    # of them are said, and then one that counts the rest.
    numbers = " and ".join(str(n) for n in range(1, wrong + 1))
    found = lines(sentence(text=f"Control had {numbers} players.", cites=("E4",)))

    assert len(found) == lines_said
    assert found[-1].endswith("more (not listed; mend the ones above first)") is (wrong > 20)
