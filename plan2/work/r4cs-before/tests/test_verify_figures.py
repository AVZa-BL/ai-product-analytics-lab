"""D2, D3 and D4: does every figure, date and period token of a sentence equal a cited entry's at
the rounding the sentence states, does a figure carry the hedge of the figure it quotes, no more
and no less, and do parsed entries stand only in the premise?

The sentences are built by hand and checked against small ledgers written the way the readers and
the computed families write their entries (digits as the families print them, units as
`vocab.UNITS` gives them); the last test reads the ledger of the case. In the tables each row is a
faithful sentence and the one edit that makes it wrong. The faithful sentence must pass, so a row
cannot fail for any other reason. How a figure is read (signs, units, rounding, the hedge words)
has its own tests; a row here shows that the verifier applies them, and what it says when they
refuse. A message starts with the phrase that names its fault, which the rows of the rules assert.
"""

from __future__ import annotations

import re
from collections import Counter
from decimal import Decimal
from typing import Any

import pytest

from analyst_iv_diagnose import figures, verify_figures
from analyst_iv_diagnose.draft import SECTIONS, ClosedSets, DraftReport, Sentence
from analyst_iv_diagnose.figures import agrees as agrees_in_the_verifier
from analyst_iv_diagnose.figures import read_figure
from analyst_iv_diagnose.ledger import Fact, Ledger, build_ledger
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.verify_figures import check_figures
from analyst_iv_diagnose.vocab import Unit
from tests.blanks import BRAILLE_BLANK
from tests.rules_harness import fixture


def computed(
    label: str, text: str, unit: Unit | None = None, location: str = "effect.arms[0]"
) -> Fact:
    """An entry the way a computed family writes one: its digits and the value they write."""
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
    paragraph has none and no value (the reader types no paragraph, a lone `1,5` included)."""
    value, unit = read_figure(text) if label else (None, None)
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
        parsed("", "1,5", "paragraph 17"),  # E26, a number in a format that is not read
    ]
)


def sentence(**fields: Any) -> Sentence:
    """An honest sentence about the treatment's rate, with the fields given changed. It stands in
    the premise: the entries of this ledger are parsed, and only a premise sentence may cite one."""
    base: dict[str, Any] = {
        "id": "S1",
        "section": "premise",
        "text": "Treatment converted at 4.60%.",
        "cites": ("E2",),
        "kind": "describes",
        "metric": None,
        "windows": None,
        "segment": None,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": None,
        "action": None,
    }
    return Sentence(**{**base, **fields})


# The closed sets are part of the signature of a check; this one reads the names from the entries.
CLOSED = ClosedSets(
    sections=SECTIONS,
    metrics=(),
    segments=("all",),
    events=(),
    offered_events=(),
    ages=(),
    dimensions=(),
    read_sources=(),
    audit_sources=(),
    actions=(),
)


def lines(*sentences: Sentence, ledger: Ledger = LEDGER) -> list[str]:
    """The problem lines (what the repair loop sends back to the model) for these sentences."""
    return [p.line() for p in check_figures(DraftReport(sentences=sentences), ledger, CLOSED)]


def assert_lines(found: list[str], code: str, where: str, fragments: list[str]) -> None:
    """One line for each fragment, in order, each with the code and the place of its sentence."""
    assert len(found) == len(fragments), found
    for line, fragment in zip(found, fragments, strict=True):
        assert line.startswith(f"[{code}] {where}: ")
        assert fragment in line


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
            "with its minus sign, or next to one of the words that say a fall"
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
    # A count of the parts of a test is a figure like any other: the entry must hold it.
    pytest.param(
        {"text": "Treatment converted at 4.60%.", "cites": ("E2",)},
        {"text": "In a 3-arm test of 5 checks, treatment converted at 4.60% in 2 groups."},
        [
            "3 is not 4.60% (E2) at the stated rounding",
            "5 is not 4.60% (E2) at the stated rounding",
            "2 is not 4.60% (E2) at the stated rounding",
        ],
        id="a-count-of-the-parts-of-a-test-is-a-figure",
    ),
    # a brief that holds `1,5` alone is no number: its digits are two figures, and 1.5 is neither
    pytest.param(
        {"text": "The brief gives 1 and 5.", "cites": ("E26",)},
        {"text": "The brief gives 1.5."},
        ["1.5 is not 1 (E26), 5 (E26) at the stated rounding"],
        id="a-lone-number-in-a-format-that-is-not-read-has-no-decimal-comma",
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
def test_D2_a_number_must_equal_a_cited_entry_at_the_stated_rounding(
    faithful: dict[str, Any], edit: dict[str, Any], fragments: list[str]
) -> None:
    assert lines(sentence(**faithful)) == []
    assert_lines(lines(sentence(**{**faithful, **edit})), "D2", "S1", fragments)


D4 = [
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


@pytest.mark.parametrize(("faithful", "edit", "fragments"), D4)
def test_D4_a_figure_carries_the_hedge_of_the_entry_it_quotes(
    faithful: dict[str, Any], edit: dict[str, Any], fragments: list[str]
) -> None:
    assert lines(sentence(**faithful)) == []
    assert_lines(lines(sentence(**{**faithful, **edit})), "D4", "S1", fragments)


@pytest.mark.parametrize(
    ("text", "cites"),
    [
        # E1 says 4.6% with a hedge and E2 says it without one: quoting either is quoting one
        pytest.param("Treatment converted at 4.6%.", ("E1", "E2"), id="exactly-where-one-is-exact"),
        pytest.param(
            "Treatment converted at about 4.6%.", ("E1", "E2"), id="hedged-where-one-is-hedged"
        ),
        pytest.param(
            "Control had 202,433 players.", ("E4", "E99"), id="a-cite-the-ledger-lacks-is-for-D1"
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


# Two of the characters, not all of them: `figures.is_blank` is what says a character is blank and
# tests/test_figures.py holds every one of them, so what is tried here is the places. The Braille
# blank is the one character with a branch of its own there, a zero-width space stands for the rest.
VERIFIER_BLANKS = (chr(0x200B), BRAILLE_BLANK)


@pytest.mark.parametrize("blank", VERIFIER_BLANKS, ids=[f"U+{ord(c):04X}" for c in VERIFIER_BLANKS])
@pytest.mark.parametrize(("right", "wrong", "cites", "passes"), BLANK_PLACES)
def test_D2_a_character_that_draws_as_nothing_is_read_as_nothing_and_as_a_space(
    blank: str, right: str, wrong: str, cites: tuple[str, ...], passes: bool
) -> None:
    assert (lines(sentence(text=right.format(c=blank), cites=cites)) == []) is passes
    refused = lines(sentence(text=wrong.format(c=blank), cites=cites))
    assert refused and all(line.startswith("[D2] S1: ") for line in refused)


def test_every_problem_names_its_sentence_in_order_and_can_be_repaired() -> None:
    wrong = sentence(id="S1", text="Treatment converted at 4.7%.")
    honest = sentence(id="S2")
    hedged = sentence(id="S3", text="Treatment converted at over 5%.")

    found = check_figures(DraftReport(sentences=(wrong, honest, hedged)), LEDGER, CLOSED)

    assert [(p.code, p.where) for p in found] == [("D2", "S1"), ("D4", "S3")]
    assert all(p.repairable for p in found)  # the model can fix each, so each goes back to it


def quoted_forms(entry: Any) -> list[str]:
    """How a sentence may quote a numeric entry: as the family prints it, or as a percent or in
    points (a fraction as the computed difference of two proportions is, two places moved)."""
    if entry.unit == "percent":
        return [f"{entry.text}%"]
    if entry.unit == "pp":
        return [f"{Decimal(entry.text).scaleb(2):f} pp"]
    return [entry.text]


def test_every_number_of_the_case_can_be_quoted_and_a_changed_one_cannot() -> None:
    ledger = fixture("case").ledger
    quotable = [entry for entry in ledger if entry.value is not None]
    assert {entry.unit for entry in quotable} >= {None, "percent", "pp"}
    for entry in quotable:
        for form in quoted_forms(entry):
            made = sentence(text=f"The ledger holds {form}.", cites=(entry.id,))
            assert lines(made, ledger=ledger) == [], (entry.id, form)
        changed = re.sub(r"\d", lambda m: str((int(m[0]) + 1) % 10), entry.text, count=1)
        wrong = sentence(text=f"The ledger holds {changed}.", cites=(entry.id,))
        found = lines(wrong, ledger=ledger)
        assert len(found) == 1 and found[0].startswith("[D2] S1: figure: "), (entry.id, found)


TOO_MANY = "[D2] S1: figure: a sentence states at most 50 figures; split it"


@pytest.fixture
def calls(monkeypatch: pytest.MonkeyPatch) -> list[Any]:
    """The figures that D2 sets against a cited figure, one for each call of `agrees`."""
    found: list[Any] = []

    def counted(figure: Any, source: Any) -> bool:
        found.append(figure)
        return agrees_in_the_verifier(figure, source)

    monkeypatch.setattr("analyst_iv_diagnose.verify_figures.agrees", counted)
    return found


def test_D2_reads_the_first_fifty_figures_of_a_sentence_and_says_once_that_there_are_more(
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
    assert wrong[0] == TOO_MANY and len(wrong) == 21
    assert wrong[1].startswith("[D2] S1: figure: 1 is not")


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
    quote = "[D2] S1: figure: {} is not 400 (E1) at the stated rounding; "
    wanted = [
        quote.format(n) + f"it is a figure of E{n - 1000}, which the sentence does not cite; "
        "cite that entry, or change the number"
        for n in held
    ]
    wanted += [quote.format(n) + "quote the figure as the evidence writes it" for n in absent]
    wanted += [
        "[D2] S1: period token: 2026-01-01 is not a date or time of any cited entry; "
        "quote it as the evidence writes it",
        "[D2] S1: period token: 2026-01-02 is not a date or time of any cited entry; it is a "
        "figure of E301, "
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
def test_D2_says_how_many_it_left_out_only_when_it_did_leave_some_out(
    wrong: int, lines_said: int
) -> None:
    # Control had 202433 players, and `wrong` numbers that are none of E4's: at most 20 lines
    # of them are said, and then one that counts the rest.
    numbers = " and ".join(str(n) for n in range(1, wrong + 1))
    found = lines(sentence(text=f"Control had {numbers} players.", cites=("E4",)))

    assert len(found) == lines_said
    rest = f"and {wrong - 20} more (not listed; mend the ones above first)"
    assert found[-1].endswith(rest) is (wrong > 20)


# The entries of the computed families and of the sender's files, as the case writes them (the
# location is the carrier of the metric, the segment and the event).
def family(kind: str, text: str, value: float | None, unit: Unit | None, **keys: str) -> Fact:
    return Fact(
        label="",
        text=text,
        file="analyst-iv-diagnose",
        location=make(kind, **keys),
        trust="computed",
        value=value,
        unit=unit,
    )


DAU = "Daily active players"
D1 = "D1 retention of installs"
WHERE = {"metric": DAU, "win": "W1", "seg": "all"}
RETAINED = {"metric": D1, "win": "W1", "age": "1", "seg": "all"}
IOS = {"metric": DAU, "win": "W1", "dim": "platform", "seg": "platform=iOS"}
ANDROID = {**IOS, "seg": "platform=Android"}
TIER = {"metric": DAU, "win": "W1", "dim": "tier", "seg": "tier=2"}
WINDOWS = "base 2026-11-16..2026-11-22 (2026-W47); current 2026-11-23..2026-11-29 (2026-W48)"
EVENT = "ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial and SDK update"
FAMILIES = build_ledger(
    [
        family("movement", "-7.99", -7.99, "percent", stat="change_pct", **WHERE),  # E1
        family("movement", "5688.7", 5688.7, None, stat="base", **WHERE),  # E2
        family("movement", "5234.4", 5234.4, None, stat="current", **WHERE),  # E3
        family("split", "-12.07", -12.07, "percent", stat="own_change_pct", **IOS),  # E4
        family("split", "2.08", 2.08, "percent", stat="own_change_pct", **ANDROID),  # E5
        family("window", WINDOWS, None, None, win="W1", stat="dates"),  # E6
        family("event", EVENT, None, None, ev="ev5", stat="description"),  # E7
        # E8, a dimension whose value is the digit-only name 2
        family("split", "-3.10", -3.1, "percent", stat="own_change_pct", **TIER),
        family("movement", "-0.020800", -0.0208, "pp", stat="change_pp", **RETAINED),  # E9
        family("retention", "-0.039200", -0.0392, "pp", stat="newcombe_low", **RETAINED),  # E10
        family("retention", "-0.002400", -0.0024, "pp", stat="newcombe_high", **RETAINED),  # E11
        family("retention", "95.0", 95.0, "percent", stat="interval_level", **RETAINED),  # E12
        Fact(  # E13, the brief
            label="",
            text="Daily active players fell 8% week over week, and iOS looks worst.",
            file="brief.md",
            location="paragraph 2",
            trust="parsed",
        ),
        Fact(  # E14, a header line
            label="metric",
            text="Daily active players",
            file="header.md",
            location="line 1",
            trust="parsed",
        ),
        Fact(  # E15, another paragraph of the brief
            label="",
            text="The dashboard was checked twice.",
            file="brief.md",
            location="paragraph 3",
            trust="parsed",
        ),
        # E16, an event whose id is a number
        family(
            "event",
            "7 | 2026-11-19 | release | all | Release 12: bug fixes",
            None,
            None,
            ev="7",
            stat="description",
        ),
        Fact(  # E17, a paragraph of the brief with a quotation of exactly eight characters
            label="",
            text="iOS fell 12% last week.",
            file="brief.md",
            location="paragraph 4",
            trust="parsed",
        ),
        # E18, a metric whose name holds a figure
        family(
            "movement",
            "-0.020800",
            -0.0208,
            "pp",
            stat="change_pp",
            metric="Day 1 retention",
            win="W1",
            age="1",
            seg="all",
        ),
    ]
)


def lines_of(
    text: str, cites: tuple[str, ...], section: str = "conclusions", **fields: Any
) -> list[str]:
    """The lines for one sentence of these families. It stands in `conclusions`, where a sentence
    needs no figure, unless the row says another section."""
    return lines(sentence(text=text, cites=cites, section=section, **fields), ledger=FAMILIES)


def assert_lines_of(found: list[str], expected: list[str]) -> None:
    """One line for each expected opening, in order: the code, the place and the phrase."""
    assert len(found) == len(expected), found
    for line, opening in zip(found, expected, strict=True):
        assert line.startswith(opening), line


DIRECTION = [
    *[
        pytest.param(f"Daily active players {word} 7.99%.", ("E1",), [], id=f"{word}-over-a-fall")
        for word in ("fell", "dropped", "lost", "down", "fell by")
    ],
    *[
        pytest.param(f"Android {word} 2.08%.", ("E5",), [], id=f"{word}-over-a-rise")
        for word in ("rose", "gained", "up", "rose by")
    ],
    pytest.param(
        "Daily active players fell 7.99% from 5,688.7 to 5,234.4.",
        ("E1", "E2", "E3"),
        [],
        id="the-figures-after-from-and-to-are-compared-as-written",
    ),
    pytest.param(
        "Daily active players were 7.99% below the base.",
        ("E1",),
        [],
        id="below-reads-the-figure-before-it",
    ),
    pytest.param(
        "Android fell +2.08%.", ("E5",), [], id="a-figure-with-a-plus-sign-is-compared-as-written"
    ),
    pytest.param(
        "Daily active players had a markdown 7.99%.",
        ("E1",),
        ["[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding"],
        id="a-word-that-ends-in-a-direction-word-is-not-one",
    ),
    pytest.param(
        "Daily active players fell -7.99% and rose -7.99%.",
        ("E1",),
        [],
        id="a-signed-figure-is-compared-as-written",
    ),
    *[
        pytest.param(
            f"Daily active players {word} 7.99%.",
            ("E1",),
            [f"[D2] S1: direction: '{word}' reads 7.99% as a rise, but E1 holds -7.99, which is"],
            id=f"{word}-over-a-fall-is-refused",
        )
        for word in ("rose", "gained", "up")
    ],
    *[
        pytest.param(
            f"Android {word} 2.08%.",
            ("E5",),
            [f"[D2] S1: direction: '{word}' reads 2.08% as a fall, but E5 holds 2.08, which is"],
            id=f"{word}-over-a-rise-is-refused",
        )
        for word in ("fell", "dropped", "lost", "down")
    ],
    pytest.param(
        "Daily active players were 7.99% above the base.",
        ("E1",),
        ["[D2] S1: direction: 'above' reads 7.99% as a rise, but E1 holds -7.99"],
        id="above-reads-the-figure-before-it",
    ),
    pytest.param(
        "Daily active players rose by 7.99%.",
        ("E1",),
        ["[D2] S1: direction: 'rose' reads 7.99% as a rise"],
        id="a-direction-word-with-by-is-read",
    ),
    pytest.param(
        "Daily active players fell below 7.99%.",
        ("E1",),
        ["[D4] S1: hedge: 7.99% is written with 'below', but E1 writes it without a hedge"],
        id="below-before-a-figure-is-a-hedge-and-a-fall",
    ),
    pytest.param(
        "Android was above 2.08%.",
        ("E5",),
        ["[D4] S1: hedge: 2.08% is written with 'above', but E5 writes it without a hedge"],
        id="above-before-a-figure-is-a-hedge-and-a-rise",
    ),
    pytest.param(
        "Daily active players were above 7.99%.",
        ("E1",),
        ["[D2] S1: direction: 'above' reads 7.99% as a rise, but E1 holds -7.99"],
        id="above-before-a-figure-reads-it-as-a-rise",
    ),
    pytest.param(
        "Daily active players fell by about 7.99%.",
        ("E1",),
        ["[D4] S1: hedge: 7.99% is written with 'about', but E1 writes it without a hedge"],
        id="a-hedge-after-by-is-the-hedge-of-the-figure",
    ),
    pytest.param(
        "Daily active players rose by about 7.99%.",
        ("E1",),
        ["[D2] S1: direction: 'rose' reads 7.99% as a rise"],
        id="a-direction-word-with-by-and-a-hedge-is-read",
    ),
    pytest.param(
        "Daily active players fell 7.98%.",
        ("E1",),
        ["[D2] S1: figure: 7.98% is not -7.99 (E1) at the stated rounding"],
        id="a-wrong-figure-after-the-right-word-is-a-wrong-figure",
    ),
    pytest.param(
        "Daily active players fell 7.98%.",
        ("E1", "E1"),
        ["[D2] S1: figure: 7.98% is not -7.99 (E1) at the stated rounding"],
        id="an-entry-cited-twice-is-read-once",
    ),
    pytest.param(
        "The change was 7.99%.",
        ("E1",),
        ["[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding; E1 is negative: "],
        id="an-unsigned-figure-with-no-direction-word-is-compared-as-written",
    ),
    pytest.param(
        "Daily active players are 7.99% down on the week.",
        ("E1",),
        [],
        id="down-after-the-figure-reads-it-as-a-fall",
    ),
    pytest.param(
        "Android is 2.08% up on the week.",
        ("E5",),
        [],
        id="up-after-the-figure-reads-it-as-a-rise",
    ),
    pytest.param(
        "Android is 2.08% down on the week.",
        ("E5",),
        ["[D2] S1: direction: 'down' reads 2.08% as a fall, but E5 holds 2.08, which is a rise"],
        id="down-after-the-figure-over-a-rise-is-refused",
    ),
    pytest.param(
        "Daily active players are 7.99% up on the week.",
        ("E1",),
        ["[D2] S1: direction: 'up' reads 7.99% as a rise, but E1 holds -7.99, which is a fall"],
        id="up-after-the-figure-over-a-fall-is-refused",
    ),
    pytest.param(
        "Daily active players fell from 5,688.7 down to 5,234.4.",
        ("E1", "E2", "E3"),
        [],
        id="down-to-after-a-figure-is-no-direction-of-that-figure",
    ),
    pytest.param(
        "Daily active players are at 5,234.4 down by 7.99%.",
        ("E1", "E3"),
        [],
        id="down-by-after-a-figure-is-the-direction-of-the-next-figure",
    ),
    pytest.param(
        "Daily active players declined 7.99%.",
        ("E1",),
        [
            "[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding; E1 is negative: "
            "quote it with its minus sign, or next to one of the words that say a fall (fell, "
            "dropped, lost, down, below; no other word is read)"
        ],
        id="a-word-that-is-not-read-is-told-with-the-words-that-are",
    ),
    *[
        pytest.param(
            f"Daily active players fell {written}.",
            ("E1",),
            [
                "[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding; E1 is negative, "
                f"and the figure stands in {markup}, which comes between it and the word that says"
            ],
            id=f"a-figure-in-{name}-is-told-to-be-plain-text",
        )
        for written, markup, name in (
            ("**7.99%**", "Markdown emphasis", "emphasis"),
            ("`7.99%`", "a code span", "a-code-span"),
        )
    ],
    pytest.param(
        "**Daily active players declined 7.99%**",
        ("E1",),
        [
            "[D2] S1: figure: 7.99% is not -7.99 (E1) at the stated rounding; E1 is negative: "
            "quote it with its minus sign"
        ],
        id="emphasis-that-does-not-touch-the-figure-is-not-the-cause",
    ),
    pytest.param(
        "Android: 2.08% downloaded the update.",
        ("E5",),
        [],
        id="a-word-that-starts-with-down-after-a-figure-is-no-direction-word",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), DIRECTION)
def test_D2_an_unsigned_figure_after_a_direction_word_is_a_magnitude_of_that_direction(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


PERIOD = "[D2] S1: period token: {} is not written in the text of any cited entry; "
PERIODS = [
    pytest.param(
        "In 2026-w48 the base was 2026-11-16..2026-11-22.",
        ("E6",),
        [],
        id="a-lower-case-week-and-a-range",
    ),
    pytest.param(
        "In 2026-w49 mean daily active players were 5,234.4.",
        ("E3", "E6"),
        [PERIOD.format("2026-w49") + "write it as a cited entry does"],
        id="a-lower-case-week-that-no-cited-entry-writes",
    ),
    pytest.param(
        "In 2026-W48 mean daily active players were 5,234.4.",
        ("E3",),
        [
            PERIOD.format("2026-W48") + "it is written in E6, which the sentence does not cite; "
            "cite that entry (the window entry for a window), or change the period"
        ],
        id="a-week-of-a-window-that-is-not-cited",
    ),
    pytest.param(
        "The base was 2026-11-16..2026-11-22.",
        ("E3",),
        [PERIOD.format("2026-11-16..2026-11-22") + "it is written in E6, which the sentence"],
        id="a-range-of-a-window-that-is-not-cited-is-said-once",
    ),
    pytest.param(
        "In 2026-W49 mean daily active players were 5,234.4.",
        ("E3", "E6"),
        [PERIOD.format("2026-W49") + "write it as a cited entry does"],
        id="a-week-no-cited-entry-writes",
    ),
    pytest.param(
        "The base was 2026-11-16..2026-11-23.",
        ("E6",),
        [PERIOD.format("2026-11-16..2026-11-23") + "write it as a cited entry does"],
        id="a-range-that-no-cited-entry-writes-though-it-holds-both-dates",
    ),
    pytest.param(
        "The current window began on 2026-11-24.",
        ("E6",),
        ["[D2] S1: period token: 2026-11-24 is not 2026-11-16 (E6), 2026-11-22 (E6), 2026-11-23"],
        id="a-date-no-cited-entry-holds",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), PERIODS)
def test_D2_a_week_a_range_and_a_date_are_taken_out_and_must_be_written_by_a_cited_entry(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


FIGURE = "[D2] S1: figure: "
NAMES = [
    pytest.param("iOS 3.4 is dated 2026-11-19.", ("E7",), [], id="an-event-name-with-a-figure"),
    pytest.param("ios 3.4 is dated 2026-11-19.", ("E7",), [], id="the-name-ignores-case"),
    pytest.param(
        "iOS 3.4 is dated 2026-11-19.",
        ("E3",),
        [FIGURE + "3.4 is not 5234.4 (E3)", "[D2] S1: period token: 2026-11-19 is not"],
        id="an-event-name-that-no-cited-entry-holds-is-a-figure",
    ),
    pytest.param(
        "iOS 3.41 is dated 2026-11-19.",
        ("E7",),
        [FIGURE + "3.41 is not a figure of any cited entry"],
        id="a-longer-name-is-another-name",
    ),
    pytest.param(
        "biOS 3.4 is dated 2026-11-19.",
        ("E7",),
        [FIGURE + "3.4 is not a figure of any cited entry"],
        id="a-name-inside-a-longer-word-is-no-name",
    ),
    pytest.param(
        "The count was 3.",
        ("E7",),
        [FIGURE + "3 is not a figure of any cited entry; quote the figure as the evidence"],
        id="the-3-of-an-event-name-is-no-figure-of-its-description",
    ),
    pytest.param(
        "iOS fell 12.07% in Daily active players.", ("E4",), [], id="a-metric-and-a-segment-value"
    ),
    pytest.param(
        "Release 12 is dated 2026-11-19.", ("E16",), [], id="an-event-name-of-digits-after-a-word"
    ),
    pytest.param(
        "The count was 7.",
        ("E16",),
        [FIGURE + "7 is not a figure of any cited entry"],
        id="the-id-of-an-event-is-no-figure-of-its-description",
    ),
    pytest.param("Tier `2` fell 3.10%.", ("E8",), [], id="a-digit-only-name-between-backticks"),
    pytest.param(
        "Tier 2 fell 3.10%.",
        ("E8",),
        [FIGURE + "2 is not -3.10 (E8) at the stated rounding"],
        id="a-digit-only-name-with-no-backticks-is-a-figure",
    ),
    pytest.param(
        "Tier `3` fell 3.10%.",
        ("E8",),
        [FIGURE + "3 is not -3.10 (E8) at the stated rounding"],
        id="a-digit-only-name-that-no-cited-entry-holds-is-a-figure",
    ),
    pytest.param(
        "Tier `2` fell 12.07%.",
        ("E4",),
        [FIGURE + "2 is not -12.07 (E4) at the stated rounding"],
        id="a-digit-only-name-of-an-entry-that-is-not-cited-is-a-figure",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), NAMES)
def test_D2_the_names_that_a_cited_entry_holds_are_taken_out_and_the_others_are_figures(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


INTERVAL = (
    "The Newcombe interval of the -2.08 pp change in D1 retention of installs is {} "
    "at the 95% level."
)
INTERVALS = [
    pytest.param("-3.92 to -0.24 pp", [], id="the-unit-written-once-is-the-unit-of-both"),
    pytest.param(
        "-3.92 to -0.24%",
        [FIGURE + "-3.92 is not ", FIGURE + "-0.24% is not "],  # both ends are percent, not pp
        id="the-unit-of-the-second-end-is-the-unit-of-both",
    ),
    pytest.param(
        "-3.92 pp to -0.24%",
        [FIGURE + "-3.92 pp to -0.24% writes a different unit at each end"],
        id="two-units-are-refused-once-for-the-two-ends",
    ),
]


@pytest.mark.parametrize(("interval", "expected"), INTERVALS)
def test_D2_the_unit_written_once_after_the_second_end_of_an_interval_is_the_unit_of_both(
    interval: str, expected: list[str]
) -> None:
    # E9 is the change, E10 and E11 the ends and E12 the level
    found = lines_of(INTERVAL.format(interval), ("E9", "E10", "E11", "E12"))
    assert_lines_of(found, expected)


AGES = [
    pytest.param("D1 retention fell 2.08 pp.", ("E9",), [], id="D1-is-no-figure"),
    pytest.param("Wk2 retention fell 2.08 pp.", ("E9",), [], id="Wk2-is-no-figure"),
    pytest.param("1-day retention fell 2.08 pp.", ("E9",), [], id="N-day-is-left-to-D19"),
    pytest.param(
        "Day-1 retention fell 2.08 pp.",
        ("E9",),
        [FIGURE + "1 is not -0.020800 (E9) at the stated rounding"],
        id="Day-1-is-the-figure-1",
    ),
    pytest.param(
        "Day 1 retention fell 2.08 pp.",
        ("E9",),
        [FIGURE + "1 is not -0.020800 (E9) at the stated rounding"],
        id="day-1-is-the-figure-1",
    ),
    pytest.param(
        "Day 1 retention fell 2.08 pp.",
        ("E18",),
        [],
        id="a-metric-that-a-cited-entry-holds-is-a-name",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), AGES)
def test_D2_an_age_written_D_n_is_no_figure_and_day_1_is_the_figure_1(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites), expected)


def test_D3_parsed_entries_may_be_cited_by_a_premise_sentence_only() -> None:
    brief = 'The brief says "fell 8% week over week".'
    assert lines_of(brief, ("E13",), section="premise") == []
    outside = "[D3] S1: parsed entry outside the premise: E13 (paragraph 2) is a brief paragraph"
    for section in ("what_moved", "range", "where", "coincides", "conclusions"):
        # the quotation is the brief's words in the premise only: elsewhere it is read
        found = lines_of(brief, ("E13",), section=section)
        assert len(found) == 2, (section, found)
        assert found[0].startswith(outside), section
        assert found[1].startswith("[D2] S1: direction: 'fell' reads 8% as a fall"), section
    header = lines_of("The metric is Daily active players.", ("E14", "E1"), section="where")
    assert header[0].startswith("[D3] S1: parsed entry outside the premise: E14 (line 1) is")
    cites = ("E13", "E14", "E15", "E1")
    many = lines_of("The metric is Daily active players.", cites, section="where")
    assert "E13 (paragraph 2), E14 (line 1), E15 (paragraph 3) is" in many[0]


QUOTES = [
    pytest.param(
        'The brief says "fell 8% week over week".', ("E13",), [], id="a-verbatim-quotation"
    ),
    pytest.param(
        "The brief says \N{LEFT DOUBLE QUOTATION MARK}Fell 8% week over  week"
        "\N{RIGHT DOUBLE QUOTATION MARK}.",
        ("E13",),
        [],
        id="curly-marks-case-and-spacing-are-no-difference",
    ),
    pytest.param(
        "The brief says fell 8% week over week.",
        ("E13",),
        ["[D2] S1: direction: 'fell' reads 8% as a fall, but E13 holds 8%, which is a rise"],
        id="the-same-words-without-quotation-marks-are-read",
    ),
    pytest.param(
        'The brief says "fell 9% week over week".',
        ("E13",),
        [FIGURE + "9% is not 8% (E13) at the stated rounding"],
        id="a-quotation-that-is-not-verbatim-is-read",
    ),
    pytest.param(
        'The brief says "fell 8%".',
        ("E13",),
        ["[D2] S1: direction: 'fell' reads 8% as a fall"],
        id="a-quotation-under-eight-characters-is-read",
    ),
    pytest.param(
        'The brief says " fell 8% ".',
        ("E13",),
        ["[D2] S1: direction: 'fell' reads 8% as a fall"],
        id="the-spaces-in-the-marks-are-not-counted",
    ),
    pytest.param(
        'The brief says "fell 12%".',
        ("E17",),
        [],
        id="a-quotation-of-eight-characters-is-not-read",
    ),
    pytest.param(
        'The brief says "fell 8% week over week".',
        ("E15",),
        [FIGURE + "8% is not a figure of any cited entry"],
        id="a-quotation-of-a-paragraph-that-the-sentence-does-not-cite-is-read",
    ),
]


@pytest.mark.parametrize(("text", "cites", "expected"), QUOTES)
def test_D3_a_verbatim_quotation_of_a_cited_brief_paragraph_is_not_read_in_the_premise(
    text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites, section="premise"), expected)


NO_FIGURE = "[D2] S1: no figure: the sentence writes no figure or date that a cited entry holds"
NO_FIGURES = [
    pytest.param("what_moved", "describes", "iOS fell 12.07%.", ("E4",), [], id="a-figure"),
    pytest.param(
        "where", "describes", "The window ran 2026-11-23..2026-11-29.", ("E6",), [], id="a-period"
    ),
    pytest.param("where", "describes", "The window began on 2026-11-23.", ("E6",), [], id="a-date"),
    *[
        pytest.param(
            section,
            kind,
            "Android stays about where it was.",
            ("E5",),
            [NO_FIGURE],
            id=f"none-in-{section}-{kind}",
        )
        for section, kind in (
            ("what_moved", "describes"),
            ("range", "describes"),
            ("where", "describes"),
            ("where", "accounts"),
        )
    ],
    pytest.param(
        "conclusions",
        "describes",
        "Android stays about where it was.",
        ("E5",),
        [],
        id="none-needed-in-another-section",
    ),
    pytest.param(
        "where",
        "coincides",
        "Android stays about where it was.",
        ("E5",),
        [],
        id="none-needed-in-another-kind",
    ),
    pytest.param(
        "where",
        "describes",
        "Android fell 2.08%.",
        ("E5",),
        ["[D2] S1: direction: 'fell' reads 2.08% as a fall, but E5 holds 2.08"],
        id="a-figure-of-the-wrong-direction-is-held-all-the-same",
    ),
    pytest.param(
        "what_moved",
        "describes",
        "Daily active players fell about 7.99%.",
        ("E1",),
        ["[D4] S1: hedge: 7.99% is written with 'about', but E1 writes it without a hedge"],
        id="a-figure-of-the-wrong-hedge-is-held-all-the-same",
    ),
    *[
        pytest.param(
            "where",
            "describes",
            f"iOS is the only platform that {word}.",
            ("E4",),
            [],
            id=f"the-enumeration-that-{word}-needs-none",
        )
        for word in ("fell", "rose")
    ],
    pytest.param(
        "range",
        "describes",
        "The change cannot be judged: history too short.",
        ("E3",),
        [],
        id="the-registered-phrase-needs-none",
    ),
    pytest.param(
        "where",
        "describes",
        "Android fell 9.99%.",
        ("E5",),
        [FIGURE + "9.99% is not 2.08 (E5)", NO_FIGURE],
        id="a-wrong-figure-holds-nothing",
    ),
]


@pytest.mark.parametrize(("section", "kind", "text", "cites", "expected"), NO_FIGURES)
def test_D2_a_sentence_of_what_moved_range_and_where_writes_a_figure_or_date_a_cited_entry_holds(
    section: str, kind: str, text: str, cites: tuple[str, ...], expected: list[str]
) -> None:
    assert_lines_of(lines_of(text, cites, section=section, kind=kind), expected)


def test_D2_a_quantity_in_words_is_refused_whatever_it_counts() -> None:
    spelled = "[D2] S1: spelled quantity: '{}' is a quantity written in words"
    found = lines_of("Two data checks could not be run.", ("E1",))
    assert_lines_of(found, [spelled.format("Two data checks")])
    assert lines_of("Daily active players fell 7.99%, one hypothesis for it.", ("E1",)) == []
    assert lines_of("A change of -7.99%, which is one of 6 listed events.", ("E1",))[0].startswith(
        FIGURE + "6 is not"
    )
