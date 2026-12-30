"""Does the number matcher read a number the way it was written, and see every wording that makes
one approximate?

D2 compares the numbers of a sentence with the entries it cites, and D4 refuses approximate
wording on an exact entry, so a number read wrongly here is a wrong number in a report and a
wording missed here is a hedge that passes. Each row of a table below is one way to get that wrong.
"""

import math
import time
import unicodedata

import pytest

from analyst_iv_diagnose.figures import (
    NumberFormatError,
    agrees,
    entry_figures,
    is_blank,
    read_figure,
    readings,
    scan,
    scan_dates,
    spelled_quantities,
    unescaped,
)
from tests.blanks import BLANK_CHARACTERS, BRAILLE_BLANK, RANGES

MINUS = "\N{MINUS SIGN}"  # the minus sign that spreadsheets and models write
ZERO_WIDTH = "\N{ZERO WIDTH SPACE}"
# Characters that read as a minus, and that a reader sees as one.
MINUS_SIGNS = (
    "\N{HEAVY MINUS SIGN}",
    "\N{MODIFIER LETTER MINUS SIGN}",
    "\N{HYPHEN BULLET}",
    "\N{TWO-EM DASH}",
    "\N{DOT MINUS}",
    "\N{SET MINUS}",
)
# Blocks of digits that carry a digit value and no decimal value, with the name of each block.
DIGIT_BLOCKS = (
    "DINGBAT NEGATIVE CIRCLED",
    "DINGBAT CIRCLED SANS-SERIF",
    "DINGBAT NEGATIVE CIRCLED SANS-SERIF",
    "DOUBLE CIRCLED",
)


def nine_eight_seven(block: str) -> str:
    """987 written with the digits of one block."""
    return "".join(
        unicodedata.lookup(f"{block} DIGIT {name}") for name in ("NINE", "EIGHT", "SEVEN")
    )


def seen(text: str) -> list[tuple]:
    """What scan returns, as rows of (text, value, decimals, unit)."""
    return [(f.text, f.value, f.decimals, f.unit) for f in scan(text)]


def hedges_of(text: str) -> tuple[str, ...]:
    """The distinct hedge words that scan attaches to the figures of a text, in order."""
    return tuple(dict.fromkeys(f.hedge for f in scan(text) if f.hedge is not None))


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # sign, unit and decimals are kept as written
        pytest.param(
            f"+3.2%, -3.2% and {MINUS}3.2%",
            [
                ("+3.2%", 3.2, 1, "percent"),
                ("-3.2%", -3.2, 1, "percent"),
                (f"{MINUS}3.2%", -3.2, 1, "percent"),
            ],
            id="signs",
        ),
        pytest.param(
            "4.20 percent, 4.20 per cent, 2.27 pp, 2.27pp, 2.27 percentage points",
            [
                ("4.20 percent", 4.2, 2, "percent"),
                ("4.20 per cent", 4.2, 2, "percent"),
                ("2.27 pp", 2.27, 2, "pp"),
                ("2.27pp", 2.27, 2, "pp"),
                ("2.27 percentage points", 2.27, 2, "pp"),
            ],
            id="percent-and-points-keep-the-zero",
        ),
        pytest.param(
            "$1,234.50, 0.71 USD, 3 EUR, 4 GBP, €5, £2",
            [
                ("$1,234.50", 1234.5, 2, "money"),
                ("0.71 USD", 0.71, 2, "money"),
                ("3 EUR", 3.0, 0, "money"),
                ("4 GBP", 4.0, 0, "money"),
                ("€5", 5.0, 0, "money"),
                ("£2", 2.0, 0, "money"),
            ],
            id="money",
        ),
        pytest.param(
            "2,824 of 3,974",
            [("2,824", 2824.0, 0, None), ("3,974", 3974.0, 0, None)],
            id="thousands",
        ),
        pytest.param(
            "p = 6.72961e-10 or 2.5E+3",
            [("6.72961e-10", 6.72961e-10, 5, None), ("2.5E+3", 2500.0, 1, None)],
            id="scientific-is-one-figure",
        ),
        pytest.param(
            ".5 and 5.",
            [(".5", 0.5, 1, None), ("5", 5.0, 0, None)],
            id="bare-decimal-and-full-stop",
        ),
        pytest.param(
            "1/3, a \N{VULGAR FRACTION ONE HALF}, 1/0",
            [
                ("1/3", 1 / 3, 16, None),
                ("1\N{FRACTION SLASH}2", 0.5, 1, None),
                ("1", 1.0, 0, None),
                ("0", 0.0, 0, None),
            ],
            id="fractions-are-the-quotient",
        ),
        pytest.param(
            "10000000000000000/1",
            [("10000000000000000/1", 1e16, 0, None)],
            id="a-quotient-that-python-prints-with-an-exponent-has-no-decimals",
        ),
        pytest.param(
            "21 days at 5%",
            [("21", 21.0, 0, None), ("5%", 5.0, 0, "percent")],
            id="days-and-percent-are-claims",
        ),
        # what is not a claim about the data
        pytest.param("E12 and E7 rose 2.3% (E7)", [("2.3%", 2.3, 1, "percent")], id="ledger-ids"),
        pytest.param("RES-001, DES-003", [], id="rule-ids"),
        pytest.param(
            "on 2026-11-27, at 2026-05-20T00:00:00Z and at 2026-04-11 00:02:25+00",
            [],
            id="iso-dates",
        ),
        pytest.param("Referee 0.1.0 and v2.0", [], id="versions"),
        pytest.param(
            "\N{DIGIT NINE FULL STOP}\N{DIGIT EIGHT FULL STOP}\N{DIGIT SEVEN FULL STOP}",
            [],
            id="digits-with-full-stops-read-as-a-version-and-are-no-number",
        ),
        pytest.param("a 7-day, 3-week, 24-hour, 6-month or 2-year window", [], id="durations"),
        pytest.param(
            "the 95% interval, a 95% confidence interval, a 95% Wilson interval, a 95% CI "
            "and with 95% confidence",
            [("95%", 95.0, 0, "percent")] * 5,
            id="ninety-five-percent-is-a-figure-before-interval-and-confidence",
        ),
        pytest.param(
            "a 2 arms test, a 3-arm test, 4 variants, 5 groups, 6 checks, 7 comparisons, 8 rules "
            "and 9 reviews",
            [(f"{n}", float(n), 0, None) for n in range(2, 10)],
            id="a-count-before-a-noun-of-a-test-is-a-figure",
        ),
        # a number must be seen however it is written, and no digit may vanish
        pytest.param(
            f"4{ZERO_WIDTH}.2%, "
            "\N{FULLWIDTH DIGIT FOUR}.\N{FULLWIDTH DIGIT TWO}\N{FULLWIDTH PERCENT SIGN} and "
            "\N{ARABIC-INDIC DIGIT FOUR}\N{ARABIC-INDIC DIGIT SIX}",
            [("4.2%", 4.2, 1, "percent"), ("4.2%", 4.2, 1, "percent"), ("46", 46.0, 0, None)],
            id="hidden-digits",
        ),
        pytest.param(
            ", ".join(f"{blank}987" for blank in BLANK_CHARACTERS),
            [("987", 987.0, 0, None)] * len(BLANK_CHARACTERS),
            id="a-blank-character-before-a-number-is-not-a-letter",
        ),
        pytest.param(
            ", ".join(f"4{blank}.2%" for blank in BLANK_CHARACTERS if blank != BRAILLE_BLANK),
            [("4.2%", 4.2, 1, "percent")] * (len(BLANK_CHARACTERS) - 1),
            id="a-character-that-draws-as-nothing-is-no-gap-in-a-number",
        ),
        pytest.param(
            "assigned\N{BRAILLE PATTERN BLANK}987",
            [("987", 987.0, 0, None)],
            id="a-braille-blank-is-a-space-between-a-word-and-a-number",
        ),
        pytest.param(
            ", ".join(nine_eight_seven(block) for block in DIGIT_BLOCKS),
            [("987", 987.0, 0, None)] * len(DIGIT_BLOCKS),
            id="digits-of-every-block-that-has-a-digit-value",
        ),
        pytest.param(
            "_987_, __987__, _987 and 400_,000",
            [("987", 987.0, 0, None)] * 3 + [("400", 400.0, 0, None), ("000", 0.0, 0, None)],
            id="a-number-in-underscores-is-a-number-and-an-underscore-joins-no-digits",
        ),
        pytest.param(
            "x_987, E12, v2, purchases_7d, a_1, x__987 and __init__2",
            [],
            id="a-number-after-a-letter-and-an-underscore-is-a-name",
        ),
        pytest.param(
            "reached\N{HORIZONTAL ELLIPSIS}99%",
            [("99%", 99.0, 0, "percent")],
            id="after-an-ellipsis",
        ),
        pytest.param(
            "1,5 and 12,3456",
            [
                ("1", 1.0, 0, None),
                ("5", 5.0, 0, None),
                ("12", 12.0, 0, None),
                ("3456", 3456.0, 0, None),
            ],
            id="no-decimal-comma-and-no-vanishing-digit",
        ),
        # a renderer shows what a character reference stands for, so the scanner reads that
        pytest.param(
            "&minus;3.2&percnt;, &#x39;&#x39;.5&#37; and &#52;&#46;&#50;%",
            [
                (f"{MINUS}3.2%", -3.2, 1, "percent"),
                ("99.5%", 99.5, 1, "percent"),
                ("4.2%", 4.2, 1, "percent"),
            ],
            id="character-references",
        ),
        # a reference to a number that is no character (above U+10FFFF) is no number of the text,
        # however many digits it has
        pytest.param(
            "Baseline conversion is 5% and the note says &#" + "9" * 5000 + "; ends.",
            [("5%", 5.0, 0, "percent")],
            id="a-reference-with-more-digits-than-python-reads-is-no-number",
        ),
        pytest.param(
            "1\N{VULGAR FRACTION ONE HALF}%",
            [("1", 1.0, 0, None), ("1\N{FRACTION SLASH}2%", 0.5, 1, "percent")],
            id="a-vulgar-fraction-after-a-digit-is-a-number-of-its-own",
        ),
        # a unit after the digits makes them a number whatever stands before them; a name with
        # digits and no unit (x10, N99) is not read
        pytest.param(
            "x99%, _12%_, p7 percent, \N{GREEK CAPITAL LETTER DELTA}5 pp, x0.11 pts, x$5 and "
            "p3 bps, but x10, N99, the E12 points, the x3 percentage and the p95 percentile are "
            "names",
            [
                ("99%", 99.0, 0, "percent"),
                ("12%", 12.0, 0, "percent"),
                ("7 percent", 7.0, 0, "percent"),
                ("5 pp", 5.0, 0, "pp"),
                ("0.11 pts", 0.11, 2, "pp"),
                ("$5", 5.0, 0, "money"),
                ("3 bps", 3.0, 0, "basis_points"),
            ],
            id="a-unit-makes-a-number-after-a-letter-a-figure",
        ),
        # every word that means points is the unit pp, and every word that means percent is the
        # unit percent, with white space or a hyphen between the words and before the unit
        pytest.param(
            "an 11-point gain, 11 ppt, 11 ppts, 11 pps, 11 pts, 11 pt, 11 p.p., "
            "11 percentage-point, 11-percentage-points, 11 percent points, 11PP and "
            "11\N{NON-BREAKING HYPHEN}point",
            [
                ("11-point", 11.0, 0, "pp"),
                ("11 ppt", 11.0, 0, "pp"),
                ("11 ppts", 11.0, 0, "pp"),
                ("11 pps", 11.0, 0, "pp"),
                ("11 pts", 11.0, 0, "pp"),
                ("11 pt", 11.0, 0, "pp"),
                ("11 p.p.", 11.0, 0, "pp"),
                ("11 percentage-point", 11.0, 0, "pp"),
                ("11-percentage-points", 11.0, 0, "pp"),
                ("11 percent points", 11.0, 0, "pp"),
                ("11PP", 11.0, 0, "pp"),
                ("11\N{HYPHEN}point", 11.0, 0, "pp"),
            ],
            id="every-word-for-points-is-the-unit-pp",
        ),
        pytest.param(
            "32.25 pct, 32.25 per-cent, 32.25 percents, 32.25 percentage, 32.25 percentages, "
            "5\N{ARABIC PERCENT SIGN} and 5\N{SMALL PERCENT SIGN}",
            [
                ("32.25 pct", 32.25, 2, "percent"),
                ("32.25 per-cent", 32.25, 2, "percent"),
                ("32.25 percents", 32.25, 2, "percent"),
                ("32.25 percentage", 32.25, 2, "percent"),
                ("32.25 percentages", 32.25, 2, "percent"),
                ("5\N{ARABIC PERCENT SIGN}", 5.0, 0, "percent"),
                ("5%", 5.0, 0, "percent"),
            ],
            id="every-word-and-sign-for-percent-is-the-unit-percent",
        ),
        # the word in may stand between the digits and a unit word or a percent sign
        pytest.param(
            "11 in pp, 11 in points, 11 in percentage points, 32.25 in percent, 32.25 IN PERCENT, "
            "32.25 in %, 0.11 in bps and 5 in 7 players",
            [
                ("11 in pp", 11.0, 0, "pp"),
                ("11 in points", 11.0, 0, "pp"),
                ("11 in percentage points", 11.0, 0, "pp"),
                ("32.25 in percent", 32.25, 2, "percent"),
                ("32.25 IN PERCENT", 32.25, 2, "percent"),
                ("32.25 in %", 32.25, 2, "percent"),
                ("0.11 in bps", 0.11, 2, "basis_points"),
                ("5", 5.0, 0, None),
                ("7", 7.0, 0, None),
            ],
            id="the-word-in-may-come-before-the-unit",
        ),
        pytest.param(
            "the 0.3225 percentile, 95 percentiles and the 95th percentile",
            [
                ("0.3225 percentile", 0.3225, 4, "percentile"),
                ("95 percentiles", 95.0, 0, "percentile"),
                ("95", 95.0, 0, None),
            ],
            id="a-percentile-is-a-unit-that-no-entry-has",
        ),
        pytest.param(
            "11 bp, 11 bps, 11 basis points and 11-basis-point",
            [
                ("11 bp", 11.0, 0, "basis_points"),
                ("11 bps", 11.0, 0, "basis_points"),
                ("11 basis points", 11.0, 0, "basis_points"),
                ("11-basis-point", 11.0, 0, "basis_points"),
            ],
            id="basis-points-are-a-unit-that-no-entry-has-either",
        ),
        pytest.param(
            "a 5-point scale",
            [("5-point", 5.0, 0, "pp")],
            id="a-number-before-point-is-points-whatever-the-noun",
        ),
        # a size suffix or word scales the value, which keeps the digits it was written with
        pytest.param(
            "400k, 24.3K, 2M, 1.5B, 3bn, 7mn, 5 thousand, 2 million, 4 billion, 1 trillion, "
            "6 hundred and $2.5M",
            [
                ("400k", 400000.0, 0, None),
                ("24.3K", 24300.0, 1, None),
                ("2M", 2000000.0, 0, None),
                ("1.5B", 1500000000.0, 1, None),
                ("3bn", 3000000000.0, 0, None),
                ("7mn", 7000000.0, 0, None),
                ("5 thousand", 5000.0, 0, None),
                ("2 million", 2000000.0, 0, None),
                ("4 billion", 4000000000.0, 0, None),
                ("1 trillion", 1000000000000.0, 0, None),
                ("6 hundred", 600.0, 0, None),
                ("$2.5M", 2500000.0, 1, "money"),
            ],
            id="a-size-suffix-or-word-scales-the-value",
        ),
        pytest.param(
            "400 mil, 400MM, 400 mio, 400 lakh, 400 lac, 400 crore, 400 Mrd, 400 tn and 400_000",
            [
                ("400 mil", 4e8, 0, None),
                ("400MM", 4e8, 0, None),
                ("400 mio", 4e8, 0, None),
                ("400 lakh", 4e7, 0, None),
                ("400 lac", 4e7, 0, None),
                ("400 crore", 4e9, 0, None),
                ("400 Mrd", 4e11, 0, None),
                ("400 tn", 4e14, 0, None),
                ("400_000", 400000.0, 0, None),
            ],
            id="more-sizes-and-digits-in-groups-of-three-with-underscores",
        ),
        # an abbreviation that cannot be taken for a unit of length or time may stand after one
        # space of any kind: bn, mn, MM and the upper case K, M and B
        pytest.param(
            "400 K, 400 M, 400 B, 400 mn, 400 bn, 400 MM, 400\N{NO-BREAK SPACE}K and 1.5 B",
            [
                ("400 K", 4e5, 0, None),
                ("400 M", 4e8, 0, None),
                ("400 B", 4e11, 0, None),
                ("400 mn", 4e8, 0, None),
                ("400 bn", 4e11, 0, None),
                ("400 MM", 4e8, 0, None),
                ("400 K", 4e5, 0, None),
                ("1.5 B", 1.5e9, 1, None),
            ],
            id="a-size-abbreviation-after-one-space",
        ),
        pytest.param(
            "1_234_567.5 and 1_000",
            [("1_234_567.5", 1234567.5, 1, None), ("1_000", 1000.0, 0, None)],
            id="underscores-join-groups-of-three",
        ),
        pytest.param(
            "a share of 47.9% (47.9%), (1,021), (2.00 pp lower), (+0.4 pp) and (-1.2 pp)",
            [
                ("47.9%", 47.9, 1, "percent"),
                ("47.9%", 47.9, 1, "percent"),
                ("1,021", 1021.0, 0, None),
                ("2.00 pp", 2.0, 2, "pp"),
                ("+0.4 pp", 0.4, 1, "pp"),
                ("-1.2 pp", -1.2, 1, "pp"),
            ],
            id="brackets-around-more-than-unsigned-points-are-not-a-minus",
        ),
        pytest.param(
            "400m, 5 k, 7 m, 7 b, 90km, 10 mm, 10mm and 5 MB",
            [
                ("400", 400.0, 0, None),
                ("5", 5.0, 0, None),
                ("7", 7.0, 0, None),
                ("7", 7.0, 0, None),
                ("90", 90.0, 0, None),
                ("10", 10.0, 0, None),
                ("10", 10.0, 0, None),
                ("5", 5.0, 0, None),
            ],
            id="a-lower-case-m-or-b-a-spaced-k-and-a-unit-of-length-are-not-sizes",
        ),
        # a dash right before the digits is a minus; a dash between two numbers is a range
        pytest.param(
            "\N{EN DASH}2.00 pp, (\N{EM DASH}3%), \N{HYPHEN}4 pp and \N{NON-BREAKING HYPHEN}5 pp, "
            "but 6\N{EN DASH}7% is a range",
            [
                ("\N{EN DASH}2.00 pp", -2.0, 2, "pp"),
                ("\N{EM DASH}3%", -3.0, 0, "percent"),
                ("\N{HYPHEN}4 pp", -4.0, 0, "pp"),
                ("\N{HYPHEN}5 pp", -5.0, 0, "pp"),
                ("6", 6.0, 0, None),
                ("7%", 7.0, 0, "percent"),
            ],
            id="a-dash-before-a-number-is-a-minus",
        ),
        pytest.param(
            ", ".join(f"{sign}11 pp" for sign in MINUS_SIGNS)
            + ", minus 11 pp, negative 11 pp, Negative 2.00 pp, treatment minus control was 0.4 pp,"
            " minus-5 pp and minus5 pp",
            [(f"{sign}11 pp", -11.0, 0, "pp") for sign in MINUS_SIGNS]
            + [
                ("minus 11 pp", -11.0, 0, "pp"),
                ("negative 11 pp", -11.0, 0, "pp"),
                ("Negative 2.00 pp", -2.0, 2, "pp"),
                ("0.4 pp", 0.4, 1, "pp"),
                ("5 pp", 5.0, 0, "pp"),
                ("5 pp", 5.0, 0, "pp"),
            ],
            id="a-minus-written-as-a-sign-or-a-word-before-the-digits-is-a-minus",
        ),
        # emphasis between a sign and its digits is dropped, so that it cannot hide the sign; the
        # marks stay where they are anywhere else
        pytest.param(
            f"-**11 pp**, minus **11 pp**, negative `11 pp`, {MINUS}_11 pp_, **minus** 11 pp, "
            "-~~$0.5~~, -**.5 pp**, minus **$2** and a **7 pp** gain",
            [
                ("-11 pp", -11.0, 0, "pp"),
                ("minus 11 pp", -11.0, 0, "pp"),
                ("negative 11 pp", -11.0, 0, "pp"),
                (f"{MINUS}11 pp", -11.0, 0, "pp"),
                ("minus 11 pp", -11.0, 0, "pp"),
                ("-$0.5", -0.5, 1, "money"),
                ("-.5 pp", -0.5, 1, "pp"),
                ("minus $2", -2.0, 0, "money"),
                ("7 pp", 7.0, 0, "pp"),
            ],
            id="emphasis-between-a-sign-and-its-digits-does-not-hide-the-sign",
        ),
        # a sign word is a sign only right before a figure: a name that scan leaves out stays out
        pytest.param(
            "no negative 7-day effect, minus 0.1.0 releases, minus "
            "2026-05-20, minus RES-001 and negative 7 pp",
            [("negative 7 pp", -7.0, 0, "pp")],
            id="a-sign-word-before-a-name-is-a-plain-word",
        ),
    ],
)
def test_scan_reads_each_number_as_it_is_written(text, expected) -> None:
    assert seen(text) == expected


@pytest.mark.parametrize(
    "run",
    [
        pytest.param("1" + "_" * 200_000 + "1", id="underscores-between-two-digits"),
        pytest.param("x" + "_" * 200_000 + "x", id="underscores-between-two-letters"),
        pytest.param("*" * 200_000, id="asterisks"),
        pytest.param("K" * 200_000, id="capital-letters"),
        pytest.param("x" + "1" * 200_000, id="digits-after-a-letter"),
    ],
)
def test_a_long_run_of_one_mark_is_read_in_a_moment(run: str) -> None:
    # The text of a cited entry is read whole, so one long line of marks in a brief must cost a pass
    # over the line: a pattern that scans on from each of its characters needed minutes for 200,000
    # underscores between two word characters, 269 seconds for asterisks when the dash of a range
    # was looked for anywhere between two figures, 91 seconds for capital letters and 87 for digits
    # that follow a letter (the linear code takes a second at most). The bound is five seconds, more
    # than four times what the code takes here.
    text = f"Control converted at 4.2% {run} and treatment at 4.6%."
    started = time.process_time()

    found = scan(text)
    spelled_quantities(text)
    scan_dates(text)
    readings(text)

    assert time.process_time() - started < 5
    assert [f.text for f in found if not math.isnan(f.value)][:1] == ["4.2%"]


@pytest.mark.parametrize(
    ("char", "blank"),
    [
        # both ends of every range of the default-ignorable code points, the Braille blank and a
        # format character that is in no range, which was removed before too
        *[
            pytest.param(chr(code), True, id=f"U+{code:04X}")
            for code in sorted({code for low, high in RANGES for code in (low, high)})
        ],
        # the character next to each range draws something, so it is no blank: a range that ran one
        # code point too far would hide it from the scanner and write it as \uXXXX in the report (a
        # registered sign, a Hangul vowel, a Mongolian digit); one that is not assigned yet or is a
        # format character is left out, the second being a blank through its category
        *[
            pytest.param(chr(code), False, id=f"next-to-U+{code:04X}")
            for code in sorted({c for low, high in RANGES for c in (low - 1, high + 1)})
            if unicodedata.category(chr(code)) not in ("Cn", "Cf")
        ],
        pytest.param(BRAILLE_BLANK, True, id="the-braille-blank"),
        pytest.param("\N{ARABIC NUMBER SIGN}", True, id="a-format-character-outside-the-ranges"),
        # what draws something, or is a space already, is none
        pytest.param("a", False, id="a-letter"),
        pytest.param("5", False, id="a-digit"),
        pytest.param(" ", False, id="a-space"),
        pytest.param("\N{NO-BREAK SPACE}", False, id="a-no-break-space"),
        pytest.param("\N{COMBINING ACUTE ACCENT}", False, id="an-accent"),
        pytest.param("\N{HYPHEN-MINUS}", False, id="a-hyphen"),
    ],
)
def test_a_character_is_blank_when_it_draws_as_nothing_or_as_a_blank(char, blank) -> None:
    assert is_blank(char) is blank


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Control converted at 4.60%.", ("",)),
        ("4.60\N{ZERO WIDTH SPACE}%", ("", " ")),
        ("assigned\N{HANGUL FILLER}987", ("", " ")),  # NFKC makes it the choseong filler
        ("assigned&#x200b;987 and &#8203;", ("", " ")),  # a reference to a blank character
        ("5\N{BRAILLE PATTERN BLANK}%", ("", " ")),
        (
            "a caf\N{COMBINING ACUTE ACCENT} at &amp;#x200b;",
            ("",),
        ),  # an accent draws; &amp; is one step
        ("5% and &#" + "9" * 5000 + ";", ("",)),  # a number that is no character is no blank
    ],
)
def test_a_text_has_a_second_reading_only_when_it_holds_a_blank_character(text, expected) -> None:
    assert readings(text) == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("&amp; &quot;a&quot; &#8212; &#x201C;", '& "a" \u2014 \u201c'),
        # Python stops at a decimal reference of more than 4,300 digits; it is a reference to no
        # character, written as html.unescape writes any number above U+10FFFF, and every other
        # reference of the text is written out.
        ("a&amp;b &#" + "9" * 5000 + "; &quot;c&quot;", 'a&b \ufffd "c"'),
        ("&#" + "9" * 4301 + "x", "\ufffdx"),  # with no semicolon
        ("&#" + "0" * 5000 + "86;ariant", "Variant"),  # zeros in front do not make a number big
        # the number 0 is written as U+FFFD, as html.unescape writes &#0;, however many zeros
        ("&#" + "0" * 5000 + ";", "\ufffd"),
        # seven digits can still be a character (U+10FFFD), and stay one beside a long reference
        ("&#" + "9" * 5000 + "; &#1114109;", "\ufffd \U0010fffd"),
    ],
)
def test_a_character_reference_is_written_out_however_many_digits_it_has(text, expected) -> None:
    assert unescaped(text) == expected


@pytest.mark.parametrize(
    "written",
    [
        "1.234.567",
        "400_0000",
        "400__000",
        "400_00",
        "400_7",
        "1_234_567_8",
        "1_23",
        "4000_000",
        "1.5e3 million",
    ],
)
def test_digits_that_are_no_number_are_kept_whole_and_match_nothing(written) -> None:
    """A dotted chain that is not a version, digits joined by underscores that are no groups of
    three and a number with an exponent and a size are one figure that cannot be compared, so that
    no digit of it can be changed unseen."""
    (chain,) = scan(f"there were {written} players")
    assert chain.text == written
    assert math.isnan(chain.value)
    assert not agrees(chain, chain)


def agree(sentence: str, entry_text: str, value: float | None, unit: str | None) -> bool:
    """Does the one number of the sentence match an entry written as (entry_text, value, unit)?"""
    (written,) = scan(sentence)
    (source,) = entry_figures(entry_text, value, unit)
    return agrees(written, source)


@pytest.mark.parametrize(
    ("sentence", "entry_text", "value", "unit", "expected"),
    [
        # a fraction is quoted as a percent, with at most the digits it has, never as points
        ("35.4%", "0.354", 0.354, "fraction", True),
        ("35.40%", "0.354", 0.354, "fraction", False),  # one decimal of percent is all it has
        ("35.4 pp", "0.354", 0.354, "fraction", False),
        ("50%", "0.5", 0.5, "fraction", True),  # a whole percent is always allowed
        # a tie goes up, away from zero, and not to the even digit; 1.005 is a tie, not 1.00499
        ("1.3%", "0.0125", 0.0125, "fraction", True),
        ("-1.3%", "-0.0125", -0.0125, "fraction", True),
        ("1.01", "1.005", 1.005, None, True),
        # a difference of rates is quoted in points or as it is, never as a percent; the sign counts
        ("2.27 pp", "0.02267", 0.02267, "pp", True),
        ("0.02267", "0.02267", 0.02267, "pp", True),
        ("2.27%", "0.02267", 0.02267, "pp", False),
        ("3.2 pp", "-0.032", -0.032, "pp", False),
        # a count is a plain number; money has no percent sign
        ("2,824", "2824", 2824.0, None, True),
        ("2,824%", "2824", 2824.0, None, False),
        ("$0.71", "0.713128", 0.713128, "money", True),
        ("0.71", "0.713128", 0.713128, "money", True),
        ("0.71%", "0.713128", 0.713128, "money", False),
        # a percent written by the sender is quoted as a percent, never as a bare number
        ("4.2 percent", "4.20%", 4.2, "percent", True),
        ("0.042", "4.20%", 4.2, "percent", False),
        ("4.2", "4.20%", 4.2, "percent", False),
        ("4.2 pp", "4.20%", 4.2, "percent", False),
        # scientific notation is compared at the digits of its significand
        ("6.73e-10", "6.72961e-10", 6.72961e-10, None, True),
        (f"6.73e{MINUS}10", "6.72961e-10", 6.72961e-10, None, True),
        ("6.7296100e-10", "6.72961e-10", 6.72961e-10, None, False),
        # a/b is the exact quotient: right for 1/2, wrong for a rounding of 1/3
        ("1/2", "0.5", 0.5, "fraction", True),
        ("1/3", "0.333333", 0.333333, "fraction", False),
        # a size suffix or word scales the figure and the places it may be rounded to
        ("24.3k", "24310", 24310.0, None, True),
        ("16.1k", "16100", 16100.0, None, True),  # 16.1 times 1000 in floats is 16100.000000000002
        ("0.4 million", "400000", 400000.0, None, True),
        ("400k", "400", 400.0, None, False),
        ("400 thousand", "400", 400.0, None, False),
        ("400 mil", "400", 400.0, None, False),
        ("400 mil", "400000000", 400000000.0, None, True),
        ("418 lakh", "41830000", 41830000.0, None, True),
        ("400_000", "400", 400.0, None, False),
        ("400_000", "400,000", 400000.0, None, True),
        ("400_0000", "400", 400.0, None, False),  # an underscore that is no group of three
        # a size after one space is a size: a million, a billion, a thousand
        ("400 mn", "400", 400.0, None, False),
        ("400 mn", "400000000", 400000000.0, None, True),
        ("400 bn", "400", 400.0, None, False),
        ("400 bn", "400000000000", 400000000000.0, None, True),
        ("400 MM", "400", 400.0, None, False),
        ("400 MM", "400000000", 400000000.0, None, True),
        ("400 K", "400", 400.0, None, False),
        ("400 K", "400000", 400000.0, None, True),
        # points written in a document are quoted as written or as the fraction they are
        ("0.4 pp", "a lift of 0.4 pp", None, None, True),
        ("0.004", "a lift of 0.4 pp", None, None, True),
        ("0.40 pp", "a lift of 0.4 pp", None, None, False),  # no more decimals than it writes
        ("40 pp", "a lift of 0.4 pp", None, None, False),
        # a tie goes up, as for a computed entry
        ("0.3 pp", "a lift of 0.35 pp", None, None, False),
        # a word for points or percent is the unit it means: the raw fraction of the ledger is no
        # number of points or of percent, whatever word follows it
        ("an 11-point gain", "0.110000", 0.11, "pp", True),
        ("11 percentage-points", "0.110000", 0.11, "pp", True),
        ("0.11 points", "0.110000", 0.11, "pp", False),
        ("0.11 in percent", "0.110000", 0.11, "pp", False),
        ("0.11 in percentage points", "0.110000", 0.11, "pp", False),
        ("0.11 in points", "0.110000", 0.11, "pp", False),
        ("0.11 in pp", "0.110000", 0.11, "pp", False),
        ("0.11 pps", "0.110000", 0.11, "pp", False),
        ("0.11 bps", "0.110000", 0.11, "pp", False),
        ("0.3225 percentages", "0.322500", 0.3225, "fraction", False),
        ("0.3225 percents", "0.322500", 0.3225, "fraction", False),
        ("11 in percentage points", "0.110000", 0.11, "pp", True),
        ("11 pps", "0.110000", 0.11, "pp", True),
        ("32.25 in percent", "0.322500", 0.3225, "fraction", True),
        ("0.11\N{BRAILLE PATTERN BLANK}%", "0.110000", 0.11, "pp", False),
        ("32.25 pct", "0.322500", 0.3225, "fraction", True),
        ("0.3225 pct", "0.322500", 0.3225, "fraction", False),
        ("0.3225 percentile", "0.322500", 0.3225, "fraction", False),
        ("32.25 percentile", "0.322500", 0.3225, "fraction", False),
        # a text that writes a percentile can be quoted as written, and no entry has one otherwise
        ("the 95 percentile", "the 95 percentile", None, None, True),
        ("25 bps", "a lift of 25 bps", None, None, True),
        ("25 bps", "a lift of 25 pp", None, None, False),
        # a number of points in a paragraph is quoted as the number it is
        ("a 5-point", "a 5-point scale", None, None, True),
        # a dash before the digits is a minus; points in brackets are read as no figure
        ("\N{EN DASH}2.00 pp", "-0.020000", -0.02, "pp", True),
        ("\N{EN DASH}2.00 pp", "0.020000", 0.02, "pp", False),
        ("(2.00 pp)", "0.020000", 0.02, "pp", False),
        # hostile literals are refused, never an error
        ("1e999", "5", 5.0, None, False),
        ("0e99999999", "5", 5.0, None, False),
        ("0e" + "9" * 5000, "5", 5.0, None, False),
    ],
)
def test_a_sentence_figure_matches_an_entry_only_at_the_rounding_it_states(
    sentence, entry_text, value, unit, expected
) -> None:
    assert agree(sentence, entry_text, value, unit) is expected


@pytest.mark.parametrize(
    ("stated", "written", "expected"),
    [
        # a date is held by the same day, an instant of that day included
        ("2026-05-20", "the export was taken at 2026-05-20T00:00:00Z", True),
        ("2025-05-20", "2026-05-20", False),
        # an instant is held by the same moment, whatever offset or form it is written in
        ("2026-05-20T02:00:00+02:00", "2026-05-20T00:00:00Z", True),
        ("2026-05-19T20:00:00-0400", "2026-05-20T00:00:00Z", True),
        ("2026-05-20 00:00Z", "2026-05-20T00:00:00Z", True),
        ("2026-05-20T00:00:00.000", "2026-05-20T00:00:00Z", True),
        ("2026-05-20T00:00:00.5Z", "2026-05-20T00:00:00.500Z", True),
        ("2026-05-20T00:00:00.5Z", "2026-05-20T00:00:00Z", False),
        ("\N{FULLWIDTH DIGIT TWO}026-05-20", "2026-05-20", True),
        ("2026-05-20T00:00:00.1234567Z", "2026-05-20T00:00:00.123456Z", True),
        ("2026-05-20T05:30:00+05:30", "2026-05-20T00:00:00Z", True),
        ("2026-05-20T12:00:00+05:00", "2026-05-20T00:00:00Z", False),
        ("2026-05-20T00:00:01Z", "2026-05-20T00:00:00Z", False),
        ("2026-05-20T00:00:00Z", "2026-05-20", False),
        # a date or time that does not exist is only the text it is written as
        ("2026-13-45", "2026-13-45", True),
        ("2026-13-45", "2026-05-20", False),
        ("2026-13-45", "2026-13-46", False),
        ("0001-01-01T00:00:00+05:00", "0001-01-01T00:00:00+06:00", False),
        ("2026-05-20T24:00:00Z", "2026-05-20", False),
        ("2026-05-20T00:00:00+99:00", "2026-05-20T00:00:00Z", False),
    ],
)
def test_a_date_is_held_by_its_day_and_an_instant_by_its_moment(stated, written, expected) -> None:
    (said,) = scan_dates(stated)
    assert any(held.holds(said) for held in scan_dates(written)) is expected


@pytest.mark.parametrize(
    ("text", "days"),
    [
        # a day and a month that exist and four digits of year are a date, in the order of the text
        ("the week that began on 23.11.2026.", ["2026-11-23"]),
        ("between 1.1.2025 and 07.01.2025", ["2025-01-01", "2025-01-07"]),
        ("from 31.12.2026 to 2026-12-30", ["2026-12-31", "2026-12-30"]),
        # a day that is none is only the text it is written as
        ("on 31.02.2026", ["31.02.2026"]),
        # the bounds of a day and of a month
        ("on 32.12.2026, 31.13.2026, 0.12.2026 and 12.0.2026", []),
        # every other dotted chain is a version number
        ("in iOS 3.4.1, 0.1.0 and v1.12.2026, as in 01.01.25 and 10.0.12.2026", []),
        ("in builds 1.12.2026.1 and 1.12.20265", []),
    ],
)
def test_a_date_written_with_dots_is_a_date_and_any_other_dotted_chain_is_a_version(
    text, days
) -> None:
    assert [stamp.day for stamp in scan_dates(text)] == days
    assert scan(text) == ()


@pytest.mark.parametrize(
    ("text", "value", "unit", "expected"),
    [
        # an entry with a value is its number with its unit and the decimals its text writes
        ("0.354", 0.354, "fraction", [(0.354, 3, "fraction", None)]),
        # an entry without one (a paragraph) is the figures of its text, each with its hedge
        (
            "rose from 4.2% to about 4.6%",
            None,
            None,
            [(4.2, 1, "percent", None), (4.6, 1, "percent", "about")],
        ),
    ],
)
def test_an_entry_is_quoted_as_its_value_or_as_the_figures_of_its_text(
    text, value, unit, expected
) -> None:
    figures = entry_figures(text, value, unit)
    assert [(f.value, f.decimals, f.unit, f.hedge) for f in figures] == expected


@pytest.mark.parametrize(
    ("cell", "expected"),
    [
        # read: percent, thousands, currency, sign, a bare decimal, a space before the percent
        ("4.20%", (4.2, "percent")),
        ("24,310", (24310.0, None)),
        ("$1,234.50", (1234.5, "money")),
        (f"{MINUS}5", (-5.0, None)),
        ("-5", (-5.0, None)),
        (".5", (0.5, None)),
        ("5 %", (5.0, "percent")),
        # a cell that hedges is read; the hedge stays in its text, where the verifier finds it
        ("about 5%", (5.0, "percent")),
        ("<0.001", (0.001, None)),
        ("5% (about)", (5.0, "percent")),
        # anything else stays text: float() would read most of these as numbers
        ("NaN", (None, None)),
        ("1_000", (None, None)),
        ("1e3", (None, None)),
        ("24X7", (None, None)),  # a letter between digits is no number format
        ("2026-11-01", (None, None)),
        ("\N{FULLWIDTH DIGIT ONE}\N{FULLWIDTH DIGIT TWO}", (None, None)),
        ("1.", (None, None)),
        ("1" * 80, (float("1" * 80), None)),  # the longest cell that is one number
        ("1" + "0" * 400, (None, None)),  # too long for one number, and infinite as a float
        # a sentence that holds figures is not one number
        ("rose about 5% to 4.6%", (None, None)),
    ],
)
def test_a_cell_is_read_as_one_number_or_kept_as_text(cell, expected) -> None:
    assert read_figure(cell) == expected


FORMAT = "is a number in a format this tool does not read"
# What a cell that is a chain of dotted groups of digits, of groups set apart by spaces or a list
# of numbers is called: the dates and the version numbers that a brief and a table hold.
DATE_OR_VERSION = (
    "looks like a date or a version number: write a date as 2026-11-30 and a version with a word "
    "(v2.3.1), or put the text in a sentence"
)


@pytest.mark.parametrize(
    ("cell", "dated"),
    [
        *((cell, False) for cell in ("1,5", "4,20%", "-1,5", "$1,5", "1 021", "1.234,56")),
        *(
            (cell, False)
            for cell in ("24'310", "24\N{RIGHT SINGLE QUOTATION MARK}310", "(5)", "5-")
        ),
        *((cell, True) for cell in ("12,34,567", "1.2.3", "30.11.2026", "30.11.26", "2026.11.30")),
        *((cell, True) for cell in ("10.0.0.1", "1,2,3", "2025, 2026", "30 11 2026")),
    ],
)
def test_a_cell_in_a_number_format_this_tool_does_not_read_is_refused(cell, dated) -> None:
    with pytest.raises(NumberFormatError) as refused:
        read_figure(cell)
    assert cell in str(refused.value)
    assert (DATE_OR_VERSION in str(refused.value), FORMAT in str(refused.value)) == (
        dated,
        not dated,
    )


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # one row per word that makes a number approximate
        ("about 5%", ("about",)),
        ("roughly 5%", ("roughly",)),
        ("approximately 5%", ("approximately",)),
        ("approx. 5%", ("approx.",)),
        ("around 5%", ("around",)),
        ("circa 5%", ("circa",)),
        ("nearly 5%", ("nearly",)),
        ("almost 5%", ("almost",)),
        ("over 5%", ("over",)),
        ("under 5%", ("under",)),
        ("less than 5%", ("less than",)),
        ("more than 5%", ("more than",)),
        ("at least 5%", ("at least",)),
        ("at most 5%", ("at most",)),
        ("up to 5%", ("up to",)),
        ("close to 5%", ("close to",)),
        ("give or take 100 players", ("give or take",)),
        ("5% give or take", ("give or take",)),
        ("5 or so", ("or so",)),
        ("5% (about)", ("about",)),
        ("~5%", ("~",)),
        ("≈5%", ("≈",)),
        ("±0.5 pp", ("±",)),
        ("+/-0.5 pp", ("+/-",)),
        ("between 5% and 7%", ("between",)),
        ("5-7%", ("range",)),
        # a comparator, whatever the quantity: p < 0.001 is not the p value
        ("p < 0.001", ("<",)),
        ("p<0.001", ("<",)),
        ("p > 0.5", (">",)),
        ("p <= 0.05", ("<=",)),
        ("p >= 0.05", (">=",)),
        ("p ≤ 0.05", ("≤",)),
        ("p ≥ 0.05", ("≥",)),
        # a comparator in words before the figure: the sentence says more or less than the entry,
        # which rounds to the same digits
        ("above 5 pp", ("above",)),
        ("below 17 pp", ("below",)),
        ("beyond 5 pp", ("beyond",)),
        ("exceed 5 pp", ("exceed",)),
        ("exceeds 5 pp", ("exceeds",)),
        ("exceeded 5 pp", ("exceeded",)),
        ("exceeding 5 pp", ("exceeding",)),
        ("greater than 5 pp", ("greater than",)),
        ("higher than 5 pp", ("higher than",)),
        ("lower than 17 pp", ("lower than",)),
        ("fewer than 17 players", ("fewer than",)),
        ("smaller than 17 pp", ("smaller than",)),
        ("larger than 5 pp", ("larger than",)),
        ("in excess of 5 pp", ("in excess of",)),
        ("upwards of 5 pp", ("upwards of",)),
        ("upward of 5 pp", ("upward of",)),
        # and after it
        ("5 pp or more", ("or more",)),
        ("5 pp or less", ("or less",)),
        ("5 pp or higher", ("or higher",)),
        ("5 pp or lower", ("or lower",)),
        ("5 or fewer players", ("or fewer",)),
        ("5 pp or better", ("or better",)),
        ("5 pp or worse", ("or worse",)),
        ("5 pp or above", ("or above",)),
        ("5 pp or below", ("or below",)),
        ("5 pp or over", ("or over",)),
        ("5 pp or under", ("or under",)),
        ("5 pp and above", ("and above",)),
        ("5 pp and below", ("and below",)),
        # a hedge may take an article, and its case does not matter
        ("about a 10% lift", ("about",)),
        ("about an 8% lift", ("about",)),
        ("ABOUT 5%", ("about",)),
        # emphasis, quotes, brackets, commas and dashes between the hedge and its figure are
        # skipped (a brief is Markdown or Word), and the article may be "the"; a full stop, another
        # word and a hedge mark are not skipped
        ("about **5%**", ("about",)),
        ("about 0.11 in percent", ("about",)),
        ("roughly _5%_", ("roughly",)),
        ("approximately `5%`", ("approximately",)),
        ("approximately (5%)", ("approximately",)),
        ('nearly "5%"', ("nearly",)),
        ("nearly \N{LEFT DOUBLE QUOTATION MARK}5%\N{RIGHT DOUBLE QUOTATION MARK}", ("nearly",)),
        ("about, 5%", ("about",)),
        ("about - 5%", ("about",)),
        ("roughly the 5% mark", ("roughly",)),
        ("at least **209** players", ("at least",)),
        ("over **5%**", ("over",)),
        ("5% **or so**", ("or so",)),
        ("p < **0.001**", ("<",)),
        ("about < 5%", ("<",)),
        ("about. 5%", ()),
        ("about every 5%", ()),
        # the article "the" belongs to a word that says about, not to a comparator: the sentence
        # compares with the figure, which is exact
        ("more than the 418 required", ()),
        ("below the 0.05 threshold", ()),
        # a currency code, or a sign that a space sets off from the digits, stands between the hedge
        # and its figure and hides nothing: the hedge is the same as before $1.90
        ("about USD 1.90", ("about",)),
        ("at least USD 2", ("at least",)),
        ("at least EUR 2", ("at least",)),
        ("roughly GBP 2", ("roughly",)),
        ("at least \N{EURO SIGN} 2", ("at least",)),
        ("at least \N{EURO SIGN}2", ("at least",)),
        ("at least $ 2", ("at least",)),
        ("up to USD 2", ("up to",)),
        ("under USD 2", ("under",)),
        ("over USD 2", ("over",)),
        ("about 1.90 USD", ("about",)),
        ("$ 1 then about USD 2", ("about",)),
        ("baseline USD 1.90", ()),
        ("baseline 1.90 USD", ()),
        ("about $ USD 2", ()),
        # no hedge: an interval written with "to", words that only look like hedges, a hedge word
        # that has no number to hedge
        ("the interval is 1.2 to 3.4 pp", ()),
        ("recover 5%", ()),
        ("5 or something", ()),
        ("we care about it", ()),
    ],
)
def test_each_word_that_hedges_a_number_is_seen(text, expected) -> None:
    assert hedges_of(text) == expected


@pytest.mark.parametrize(
    ("text", "hedges"),
    [
        ("from 4.2% to about 4.6%", (None, "about")),
        ("4.2% (about) and 4.6%", ("about", None)),
        ("between 4% and 5%", ("between", "between")),
        ("between 4% AND 5%", ("between", "between")),
        ("4-5%", ("range", "range")),
        ("4\N{EN DASH}5%", ("range", "range")),
        ("4\N{EM DASH}5%", ("range", "range")),
        ("4\N{FIGURE DASH}5%", ("range", "range")),
        ("4 - 5%", ("range", "range")),
        # a range keeps its hedge on both ends when its ends are set off by marks: emphasis,
        # quotes, brackets, a comma, a colon, a semicolon
        ("between **4%** and **5%**", ("between", "between")),
        (
            "between (4%) and \N{LEFT DOUBLE QUOTATION MARK}5%\N{RIGHT DOUBLE QUOTATION MARK}",
            ("between", "between"),
        ),
        ("between 4%, and 5%", ("between", "between")),
        ("**4%**\N{EN DASH}**5%**", ("range", "range")),
        ("(4%)-(5%)", ("range", "range")),
        ("4%-5%", ("range", "range")),
        ("4%\N{EN DASH}5%", ("range", "range")),
        ("4% and 5%", (None, None)),
        (
            "[about] 1% and about [2%] and {about} 3% and about {4%} and (about) 5% and about (6%) "
            "and \N{LEFT SINGLE QUOTATION MARK}about\N{RIGHT SINGLE QUOTATION MARK} 7% and about "
            "\N{LEFT SINGLE QUOTATION MARK}8%\N{RIGHT SINGLE QUOTATION MARK} and "
            "\N{LEFT DOUBLE QUOTATION MARK}about\N{RIGHT DOUBLE QUOTATION MARK} 9% and about "
            "\N{LEFT DOUBLE QUOTATION MARK}10%\N{RIGHT DOUBLE QUOTATION MARK} and about '11%' and "
            "about: 12% and about; 13% and about \N{EM DASH} 14%",
            ("about",) * 14,
        ),
    ],
)
def test_a_hedge_belongs_to_the_figure_it_stands_next_to(text, hedges) -> None:
    assert tuple(f.hedge for f in scan(text)) == hedges


NUMBER_WORDS = (
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
    "sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety "
    "hundred thousand million billion trillion"
).split()


@pytest.mark.parametrize("word", NUMBER_WORDS)
def test_every_number_word_is_listed_before_percent_and_from_three_up_alone(word) -> None:
    assert spelled_quantities(f"a {word} percent lift") == (f"{word} percent",)
    # Alone, a word counts from three up (one-sided and two sided are plain prose).
    small = word in ("zero", "one", "two")
    assert spelled_quantities(f"{word} sided") == (() if small else (word,))


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        # a percent or a multiple, written with number words
        ("up ten per cent", ("ten per cent",)),
        ("three times as many", ("three times",)),
        ("ten x the traffic", ("ten x",)),
        ("two percentage points", ("two percentage points",)),
        ("twenty-five percent", ("twenty-five percent",)),
        ("one hundred twenty five percent", ("one hundred twenty five percent",)),
        ("twelve% and one %", ("twelve%", "one %")),
        ("a tenfold increase", ("tenfold",)),
        ("a two-fold increase", ("two-fold",)),
        ("it was halved", ("halved",)),
        ("it was double", ("double",)),
        ("it was doubled", ("doubled",)),
        ("it was twice", ("twice",)),
        ("it was triple", ("triple",)),
        ("it was tripled", ("tripled",)),
        ("it was thrice", ("thrice",)),
        ("it quadrupled, then trebled", ("quadrupled", "trebled")),
        ("a doubling and a halving", ("doubling", "halving")),
        (
            "quintuple, sextupled, septuples, octupling and decuple",
            ("quintuple", "sextupled", "septuples", "octupling", "decuple"),
        ),
        ("_ten percent_ and __doubled__", ("ten percent", "doubled")),
        # a hyphen between the number word and its unit is no way to hide it
        (
            "a twenty-percent lift, a ten-percentage-point gain and a three-times lift",
            ("twenty-percent", "ten-percentage-point", "three-times"),
        ),
        # the words that are plain English too (point, percentage) count behind a hyphen, as they
        # count right after digits
        (
            "a twelve-point lift, a twelve-points lift, a twenty-percentage lift and twenty-bps",
            ("twelve-point", "twelve-points", "twenty-percentage", "twenty-bps"),
        ),
        # a size word after digits is part of the figure, and a run of number words that goes on
        # after it is a quantity in words
        (
            "4 hundred thousand, 4 hundred and fifty, 4 hundred twenty, 4 hundred million",
            ("hundred thousand", "hundred and fifty", "hundred twenty", "hundred million"),
        ),
        (
            "it doubles and triples, tripling; quadruple and quadrupling; treble, trebling",
            ("doubles", "triples", "tripling", "quadruple", "quadrupling", "treble", "trebling"),
        ),
        ("to halve it, or split it in halves", ("halve", "halves")),
        # half, and a fraction after a or an or a number word, written as a word or with a hyphen
        ("Half of the players", ("Half",)),
        ("one-half of them", ("one-half",)),
        (
            "a third, an eighth, two thirds and three quarters",
            ("a third", "an eighth", "two thirds", "three quarters"),
        ),
        ("one-fifth of the players", ("one-fifth",)),
        (
            "a fourth, a sixth, a seventh, a ninth and a tenth",
            ("a fourth", "a sixth", "a seventh", "a ninth", "a tenth"),
        ),
        (
            "four fifths, five sixths, six sevenths, seven eighths, eight ninths, nine tenths",
            (
                "four fifths",
                "five sixths",
                "six sevenths",
                "seven eighths",
                "eight ninths",
                "nine tenths",
            ),
        ),
        # a ratio
        ("one in five and nine out of ten", ("one in five", "nine out of ten")),
        # a count: from three up, a run of words with and, the big units alone or in the plural
        ("nine hundred and one players", ("nine hundred and one",)),
        ("a dozen, dozens of and two dozen players", ("dozen", "dozens", "two dozen players")),
        ("hundreds of players and scores of days", ("hundreds", "scores")),
        ("three checkpoints", ("three",)),
        # the eight nouns of a test make no count a part of a test: each count is a quantity
        (
            "three arms, four variants, five groups, six reviews, seven checks and eight rules",
            ("three", "four", "five", "six", "seven", "eight"),
        ),
        ("nine comparisons and a four sided test", ("nine", "four")),
        ("a third variant, the third week and a fourth group", ("a third", "a fourth")),
        (f"a te{ZERO_WIDTH}n percent lift", ("ten percent",)),
        # not quantities: a size after digits (it is part of the figure that scan reads), a count
        # of the parts of a test, an ordinal, a conjunction, and a word that is part of a longer one
        ("Revenue &amp; costs: $1.2 million, 3 hundred players and 202.4 thousand", ()),
        ("two arms", ()),
        ("once the window closed, and a double-blind, three-week test, one-sided", ()),
        pytest.param(
            "a ninety-day test and a twelve-hour window",
            (),
            id="a-number-word-with-a-time-unit-is-a-name-like-7-day-and-is-accepted",
        ),
        ("$1.2 million and 3 hundred players", ()),
        ("at one point there were two points of concern, not the one percentage that matters", ()),
        ("the propensity scores differ", ()),
        ("on behalf of the team", ()),
    ],
)
def test_a_quantity_written_in_words_is_listed_and_a_count_of_things_is_not(text, expected) -> None:
    assert spelled_quantities(text) == expected


# The nouns of the ledger that a count may name (one and two before one of them are a quantity in
# words), each with its plural.
COUNTED = {
    "check": "checks",
    "event": "events",
    "segment": "segments",
    "cohort": "cohorts",
    "day": "days",
    "week": "weeks",
    "install": "installs",
    "player": "players",
    "platform": "platforms",
    "source": "sources",
    "change": "changes",
    "look": "looks",
    "dimension": "dimensions",
    "metric": "metrics",
    "country": "countries",
    "cell": "cells",
    "age": "ages",
    "step": "steps",
    "cut": "cuts",
    "blocker": "blockers",
    "sentence": "sentences",
}


@pytest.mark.parametrize(("noun", "plural"), COUNTED.items())
def test_one_or_two_before_a_noun_of_the_run_is_a_quantity_in_words_and_digits_are_a_figure(
    noun, plural
) -> None:
    assert spelled_quantities(f"Two {plural} moved") == (f"Two {plural}",)
    assert spelled_quantities(f"one {noun} moved") == (f"one {noun}",)
    assert seen(f"2 {plural} moved") == [("2", 2.0, 0, None)]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        pytest.param(
            "Two data checks could not be run",
            ("Two data checks",),
            id="a-word-between-the-number-and-the-noun",
        ),
        pytest.param(
            "One other listed event lies within 14 days of the onset.",
            ("One other listed event",),
            id="two-words-between-is-the-farthest",
        ),
        pytest.param(
            "one other very late event",
            (),
            id="three-words-between-is-too-far",
        ),
        pytest.param("Two windows were compared", (), id="a-comparison-has-two-windows"),
        pytest.param("a change is one hypothesis for the fall", (), id="one-hypothesis"),
        pytest.param(
            "the change is one of 6 listed events", (), id="one-of-a-number-of-listed-events"
        ),
        pytest.param("someone cut the sample", (), id="a-word-that-ends-in-one"),
    ],
)
def test_one_and_two_read_two_words_ahead_for_a_noun_of_the_run_and_not_further(
    text, expected
) -> None:
    assert spelled_quantities(text) == expected
