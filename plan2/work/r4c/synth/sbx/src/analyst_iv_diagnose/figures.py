# Origin: slice 1's figures.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/figures.py`, lines 1911 to 2604 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: every other definition.
# Adapted here: _EXEMPT, _PARTS, _SPELLED, spelled_quantities (its docstring only), scan_dates.
# New here: _COUNTED, _DOTTED.
"""Literal-preserving number matcher, cell grammar and hedge detection (pure leaf).

Everything that decides "is this the same number at the stated rounding" lives here, so D2 and D4
(`verify_figures`) and the other modules that read digits all read them the same way. Imports only
`vocab`.

Reading. A number is read as it is written: sign, decimals (4.20 has two), unit (a percent sign or
word, points, a currency sign or code), a size (24.3k, 2 million, 400 lakh, 400 K) and nothing
more. 6.72961e-10 is one figure whose decimals are those of its significand; a/b is the quotient; a
dash of any kind right before the digits, or the word minus or negative right before a figure, is
a minus. The text is first made plain: character references decoded, NFKC, every character that has
a digit value written 0 to 9, the underscores of emphasis (_5_, __5__) read as spaces, the emphasis
between a sign and its digits dropped, and a character that draws as nothing or as a blank (see
`is_blank`) read as nothing, or as a space for the Braille blank. A text that holds such a
character can be read two ways, as nothing and as a space (see `readings`), and the verifier reads
it both ways, so that the character cannot be at once the gap before a number and a part of it.
Not returned, because they are not claims about the data: ledger ids, rule ids (RES-001),
versions, "7-day", ISO dates and dates written with dots (23.11.2026), which `scan_dates`
reads. Returned: "21 days", "5%", "95%
interval", "3 arms", "5 checks", every other number. A unit makes a number a figure wherever it
stands (x99%, p7 percent); a number with no unit that follows a letter, a digit or the underscore
of a name is a name (x10, x_5) and is not read; digits joined by underscores that are no groups of
three (400_0000) are one figure that cannot be compared, like a dotted chain that is no version
(1.234.567).

Units. The words that mean points are the unit pp (pp, ppt, pps, pts, point, percentage point,
with white space or a hyphen between the digits and the unit and between the words), the words that
mean percent are the unit percent, and basis points and a percentile are units that no entry has,
so that they equal nothing but the same words in a text. The word in may stand before a unit (11 in
pp, 32.25 in percent). A word that is plain English too (point, percentage) is a unit right after
digits only.

Matching. A sentence figure agrees with a source when it equals the source rounded to the decimals
the sentence writes, and the sentence writes no more decimals than the source has. The tie rule is
half up on the decimal representation: a tie goes away from zero (1.25 gives 1.3, -1.25 gives
-1.3), and the digits of a float are the ones Python prints for it, never its binary expansion.

Limits, stated in the README: a comma decimal is not read (1,5 is the figures 1 and 5); a range
written with "to" is two exact figures (an interval is written that way); a hedge is attached to
the figure it stands next to, through emphasis marks, quotes, brackets, commas and dashes, and
with another word between them it is not; a name such as RES-001, x1000 or a 90-day period keeps
its digits; a minus separated from its digits by a space is a dash; a quantity in words is found
by `spelled_quantities` from three up, as a big unit, a fraction, a ratio or a multiple, and for one
or two only within two words before a noun that the ledger counts (two checks, one other listed
event); not for a vague amount (most), a name or a size after digits (1.2 million is a figure).
"""

from __future__ import annotations

import html
import math
import re
import unicodedata
from dataclasses import dataclass, replace
from datetime import date, datetime, time, timedelta, timezone
from decimal import ROUND_HALF_UP, Decimal

from analyst_iv_diagnose.vocab import Unit

_MINUS = "\N{MINUS SIGN}"  # the minus sign that spreadsheets and models write
_NEAR = 40  # how far from a figure a hedge is looked for (the longest hedge has 12 characters)
_LONGEST_NUMBER = 80  # a longer cell is text: no number is written in so many characters


class NumberFormatError(ValueError):
    """A cell looks like a number but is in a format this tool does not read (1,5 or 1 021)."""


@dataclass(frozen=True, kw_only=True)
class Figure:
    """One number exactly as written in a text, with what was written around it."""

    text: str  # the characters as written, e.g. "-3.2%" or "6.72961e-10"
    start: int  # offset of text in the scanned string (the plain text, as `scan` reads it)
    end: int
    value: float  # signed, as written: "-3.2%" is -3.2; "1/3" is 0.3333333333333333
    decimals: int  # digits after the decimal point as written; scientific: those of the significand
    unit: Unit | None  # "percent", "pp", "money", "basis_points" or "percentile": only when written
    hedge: str | None  # hedge or comparator attached to it ("about", "over", "~"), else None


_SIGN = r"[+\-\N{MINUS SIGN}]"  # the sign of a cell and of an exponent
# In a sentence any dash from the hyphen to the horizontal bar may stand for a minus, and so may the
# other characters that look like one (a heavy, a modifier and a dot minus, a hyphen bullet, a
# two-em dash, a set minus) and the words minus and negative.
_TEXT_SIGN = (
    r"[+\-\N{MINUS SIGN}\N{HYPHEN}-\N{HORIZONTAL BAR}\N{HEAVY MINUS SIGN}"
    r"\N{MODIFIER LETTER MINUS SIGN}\N{HYPHEN BULLET}\N{TWO-EM DASH}\N{DOT MINUS}\N{SET MINUS}]"
)
_CURRENCY = r"[$€£]"
_EXPONENT = rf"[eE]{_SIGN}?[0-9]+"
_WRITTEN_EXPONENT = re.compile(rf"[eE]({_SIGN}?[0-9]+)")
# Digits in groups of three are joined by commas (24,310) or by single underscores (400_000).
_INTEGER = r"(?:[0-9]{1,3}(?:(?:,[0-9]{3})+|(?:_[0-9]{3})+)(?![0-9])|[0-9]+)"
_GROUPED = r"[0-9]{1,3}(?:_[0-9]{3})+(?!_*[0-9])"
# A size after the digits: 24.3k means 24,300. A lower case k is a size only right after the digits;
# bn, mn, MM and the upper case K, M and B may follow after one space, but a lower case m or b is a
# metre, a minute or a letter, a lower case mm a millimetre and a spaced k no size. Beyond the
# English words: mil and mio are a million, Mrd a billion, tn a trillion, lakh and lac a hundred
# thousand and crore ten million.
_OTHER_SIZES = "mil|mio|mrd|tn|lakh|lac|crore"
_SIZE = (
    rf"(?:\s?(?P<suffix>(?<!\s)(?:k|(?i:{_OTHER_SIZES}))|[KMB]|MM|(?i:bn|mn))\b"
    rf"|\s+(?P<word>(?i:thousand|million|billion|trillion|hundred|{_OTHER_SIZES}))\b)"
)
_WRITTEN_SIZE = re.compile(rf"(?<=[0-9.]){_SIZE}")
_POWER = {
    "k": 3,
    "m": 6,
    "mm": 6,
    "mil": 6,
    "mio": 6,
    "mn": 6,
    "b": 9,
    "bn": 9,
    "mrd": 9,
    "tn": 12,
    "lac": 5,
    "lakh": 5,
    "crore": 7,
    "hundred": 2,
    "thousand": 3,
    "million": 6,
    "billion": 9,
    "trillion": 12,
}

# A hedge stands right before its figure (about 5%, p < 0.001) or right after it (5% give or take).
# A comparator is a hedge too: above 5 pp is false for 4.91, which rounds to 5.
_APPROXIMATORS = r"about|roughly|approximately|approx\.?|around|circa|nearly|almost|close\s+to"
_HEDGE_WORDS = (
    rf"{_APPROXIMATORS}|over|under|less\s+than|more\s+than|at\s+least|at\s+most|up\s+to"
    r"|give\s+or\s+take|between|above|below|beyond|exceed(?:s|ed|ing)?|in\s+excess\s+of"
    r"|upwards?\s+of|(?:greater|higher|lower|fewer|smaller|larger)\s+than"
)
_HEDGE_MARKS = r"<=|>=|[~≈±<>≤≥]|\+/-"
_BEFORE = rf"(?:(?<!\w)(?i:{_HEDGE_WORDS})|{_HEDGE_MARKS})"
_AFTER = (
    r"(?:(?i:give\s+or\s+take|or\s+so"
    r"|or\s+(?:more|less|higher|lower|fewer|better|worse|above|below|over|under)"
    r"|and\s+(?:above|below))(?!\w)|\(\s*(?i:about)\s*\))"
)
_ARTICLE = r"(?:(?i:an?)\s+)?"
# A hedge in a brief may be set off from its figure by emphasis, quotes, brackets, commas or dashes
# (about **5%**, nearly "5%", roughly a 5% mark; the underscores of emphasis are spaces by then),
# and so may the two ends of a range (between **4%** and **5%**, (4%)-(5%)), which keep their hedge.
# A full stop, a letter and a hedge mark are not among them: "about. 5%" is two sentences and
# "about every 5%" is no hedge. The article the may stand between a word that says about and its
# figure (roughly the 5% mark) but not between a comparator and its figure: "more than the 418
# required" compares with 418, which is exact.
_MARK_CHARS = (
    r"\s*`'\"\N{LEFT SINGLE QUOTATION MARK}\N{RIGHT SINGLE QUOTATION MARK}"
    r"\N{LEFT DOUBLE QUOTATION MARK}\N{RIGHT DOUBLE QUOTATION MARK}()\[\]{},:;"
)
_DASHES = r"\-\N{HYPHEN}-\N{HORIZONTAL BAR}"
_JOIN = r"[\s\-\N{HYPHEN}]"  # between the words of a unit, and between a count and its word
_MARKS = rf"[{_MARK_CHARS}]"
_SKIPPED = rf"[{_MARK_CHARS}{_DASHES}]"
_HEDGE_BEFORE = re.compile(rf"(?P<hedge>{_BEFORE}){_SKIPPED}*(?:(?i:an?){_SKIPPED}+)?\Z")
_HEDGE_BEFORE_THE = re.compile(
    rf"(?P<hedge>(?<!\w)(?i:{_APPROXIMATORS})){_SKIPPED}*(?i:the){_SKIPPED}+\Z"
)
_HEDGE_AFTER = re.compile(rf"{_SKIPPED}*(?P<hedge>{_AFTER})")

# An ISO date, with a time and a zone when it has them. `scan` drops it, because its digits are no
# figure, and `scan_dates` reads it.
_DATE = (
    r"(?P<year>[0-9]{4})-(?P<month>[0-9]{2})-(?P<day>[0-9]{2})"
    r"(?:[T ](?P<hour>[0-9]{2}):(?P<minute>[0-9]{2})"
    r"(?::(?P<second>[0-9]{2})(?:\.(?P<subsecond>[0-9]+))?)?"
    r"(?:Z|(?P<zsign>[+-])(?P<zhour>[0-9]{2})(?::?(?P<zminute>[0-9]{2}))?)?)?"
)
_STAMPS = re.compile(_DATE)
# A date written with dots, day first (23.11.2026): a day and a month that exist and four digits of
# year. `scan` drops it with the dotted chains that are versions, and `scan_dates` reads it like an
# ISO date. A chain with a two-digit year (01.01.25) and every other (3.4.1, 0.1.0) stays a version.
_DOTTED = re.compile(
    r"(?<![\w.])(?P<day>0?[1-9]|[12][0-9]|3[01])\.(?P<month>0?[1-9]|1[0-2])\."
    r"(?P<year>[0-9]{4})(?!\.?[0-9])"
)
# What is not a claim about the data. Each alternative is matched and dropped before a number is
# looked for, so its digits are never returned.
_EXEMPT = (
    r"(?<![A-Z])[A-Z]{2,}-[0-9]+"  # a rule id: RES-001 (from the first capital of a run)
    rf"|{_DATE}"
    r"|[0-9]{1,2}(?:\.[0-9]{1,2}){2,}"  # a version: 0.1.0
    r"|(?<![0-9])[0-9]+-(?i:day|week|hour|month|year)\b"  # 7-day
)
# The same without group names, to look ahead: a sign word before one of them is a plain word.
_EXEMPT_AHEAD = re.sub(r"\(\?P<\w+>", "(?:", _EXEMPT)
# The words of a unit, one list for each unit, right after the digits with white space or a hyphen
# between them and between the words (11 percentage-point, an 11-point gain, 32.25 pct), and the
# word in may stand before them (11 in pp, 32.25 in percent). Words that are also plain English
# (point, percentage) are a unit right after digits only, not after a letter or a number word (E12
# points to, at one point), and the spelled form of a number reads them behind a hyphen
# (twelve-point). Basis points and a percentile are units that no entry has, so they equal nothing
# but the same words in a text.
_POINT_WORDS = rf"(?:percent(?:age)?{_JOIN}+points?|pp(?:ts?|s)?|p\.p\.|pts?)"
_PERCENT_WORDS = rf"(?:per{_JOIN}?cents?|pct)"
_BASIS_WORDS = rf"(?:bps?|basis{_JOIN}+points?)"
_PLAIN_POINTS = "points?"
_PLAIN_PERCENT = "percentages?"
_POINTS = rf"(?i:{_POINT_WORDS}|{_PLAIN_POINTS})(?!\w)"
_PERCENT = rf"(?i:{_PERCENT_WORDS}|{_PLAIN_PERCENT})(?!\w)"
_BASIS = rf"(?i:{_BASIS_WORDS})(?!\w)"
_PERCENT_SIGNS = r"[%\N{ARABIC PERCENT SIGN}]"
_PERCENTILE = r"(?i:percentiles?)(?!\w)"
_CODE = r"(?i:USD|EUR|GBP)\b"
# One currency sign or code at the end of the text before a figure, and the white space behind it:
# a code before the digits (USD 2) and a sign that a space sets off (€ 2, $ 2) are no part of the
# figure, and a hedge stands before them (about USD 2) as it does before $2.
_CURRENCY_BEFORE = re.compile(rf"(?:{_CURRENCY}|(?<!\w){_CODE})\s*\Z")
_UNIT_AFTER = (
    rf"(?:{_JOIN}*(?:(?i:{_POINT_WORDS}|{_PERCENT_WORDS}|{_BASIS_WORDS})(?!\w)|{_PERCENT_SIGNS})"
    rf"|\s*{_CODE})"
)
# A figure may not start right after a letter, a digit or an underscore (E12, v2 and x1000 keep
# their digits) nor right after "digit." (the 15 of 3.14.15), but it may follow a full stop or an
# ellipsis. A number that carries a unit (x99%, p7 percent, x$5) cannot be a name, so it is a
# figure wherever it stands.
_CARRIES_A_UNIT = rf"(?={_CURRENCY}|[0-9][0-9,.]*{_UNIT_AFTER})"
_EDGE = rf"(?:(?<!\w)(?<!\d\.)|(?<=[^\W\d]){_CARRIES_A_UNIT})"
# A dotted chain that is not a version (1.234.567) and digits joined by underscores that are no
# groups of three (400_0000, 400__000) are not a number this tool reads: each is one figure that is
# not a number, so that no digit of it can be changed unseen.
_CHAIN = rf"(?P<chain>{_EDGE}(?:[0-9]+(?:\.[0-9]+){{2,}}|(?!{_GROUPED})[0-9]+(?:_+[0-9]+)+))"
_FIGURE = (
    rf"{_EDGE}"
    rf"(?P<sign>(?<!/)(?<!{_PERCENT_SIGNS}){_TEXT_SIGN}|(?i:minus|negative)\s+(?!{_EXEMPT_AHEAD}))?"
    rf"(?P<currency>{_CURRENCY})?"
    r"(?P<number>"
    r"(?P<numerator>[0-9]+)[/\N{FRACTION SLASH}]"
    r"(?P<denominator>[0-9]*[1-9][0-9]*)"
    r"|(?P<digits>"
    rf"(?:{_INTEGER}(?:\.(?P<fraction>[0-9]+))?|(?<!\.)\.(?P<bare>[0-9]+))(?:{_EXPONENT})?"
    rf"){_SIZE}?"
    r")"
    rf"(?:{_JOIN}*(?i:in\s+)?(?:(?P<points>{_POINTS})|(?P<basis>{_BASIS})"
    rf"|(?P<percentile>{_PERCENTILE})|(?P<percent>{_PERCENT}|{_PERCENT_SIGNS}))"
    rf"|\s*(?P<code>{_CODE}))?"
)
_TOKEN = re.compile(rf"(?P<exempt>{_EXEMPT})|{_CHAIN}|{_FIGURE}")
# The vulgar fractions: NFKC would glue the digit before one to its numerator (1½ is 11/2).
_VULGAR = re.compile(
    r"(?<=\d)(?=[\N{VULGAR FRACTION ONE QUARTER}-\N{VULGAR FRACTION THREE QUARTERS}"
    r"\N{VULGAR FRACTION ONE SEVENTH}-\N{FRACTION NUMERATOR ONE}\N{VULGAR FRACTION ZERO THIRDS}])"
)
_BRACKET_OPEN = re.compile(r"\(\s*\Z")
_BRACKET_CLOSE = re.compile(r"\s*\)")
# The characters that draw as nothing or as a blank: the default-ignorable code points of Unicode
# (format characters, the Hangul fillers, which are letters, and marks such as the variation
# selectors), written once as ranges because the standard library has no such property; the other
# format characters; and the Braille blank, a symbol that is drawn as a blank. Such a character can
# cut the digits, the unit and the sign of a figure from each other, or stand for the space before
# a number, without a trace.
_IGNORABLE = frozenset(
    code
    for low, high in (
        (0x00AD, 0x00AD),  # soft hyphen
        (0x034F, 0x034F),  # combining grapheme joiner
        (0x061C, 0x061C),  # Arabic letter mark
        (0x115F, 0x1160),  # Hangul choseong and jungseong fillers
        (0x17B4, 0x17B5),  # Khmer inherent vowels
        (0x180B, 0x180F),  # Mongolian free variation selectors and vowel separator
        (0x200B, 0x200F),  # zero-width space and joiners, left-to-right and right-to-left marks
        (0x202A, 0x202E),  # embeddings and overrides of the text direction
        (0x2060, 0x206F),  # word joiner, invisible operators, isolates, deprecated controls
        (0x3164, 0x3164),  # Hangul filler
        (0xFE00, 0xFE0F),  # variation selectors
        (0xFEFF, 0xFEFF),  # zero-width no-break space
        (0xFFA0, 0xFFA0),  # halfwidth Hangul filler
        (0xFFF0, 0xFFF8),  # unassigned
        (0x1BCA0, 0x1BCA3),  # shorthand format controls
        (0x1D173, 0x1D17A),  # musical symbol beam and slur controls
        (0xE0000, 0xE0FFF),  # tags and variation selectors supplement
    )
    for code in range(low, high + 1)
)
_BRAILLE_BLANK = "\N{BRAILLE PATTERN BLANK}"


def is_blank(char: str) -> bool:
    """True for a character that draws as nothing or as a blank: a default-ignorable code point, any
    other format character (category Cf) or the Braille blank. The report shows each as \\uXXXX, and
    the word rules of the verifier read the same characters through this predicate."""
    return ord(char) in _IGNORABLE or char == _BRAILLE_BLANK or unicodedata.category(char) == "Cf"


# A decimal character reference, as `html.unescape` finds it.
_DECIMAL_REFERENCE = re.compile(r"&#([0-9]+);?")


def _within_the_limit(found: re.Match[str]) -> str:
    """A decimal reference without the zeros in front, and U+FFFD for a number above U+10FFFF, which
    has at least 8 digits: `html.unescape` writes that character for it too, but it stops with
    ValueError at a reference of more than 4,300 digits."""
    digits = found[1].lstrip("0")
    return "\ufffd" if len(digits) > 7 else f"&#{digits or '0'};"


def unescaped(text: str) -> str:
    """The text with its character references written out (`&nbsp;`, `&#8212;`, `&#x201C;`), as a
    renderer shows them. Python refuses a decimal reference of more than 4,300 digits, which is no
    character: that one is written as U+FFFD, as `html.unescape` writes any number above U+10FFFF,
    and every other reference is written out as before. Every reader of a sentence, a paragraph or
    a cell that writes the references out calls this and no other."""
    try:
        return html.unescape(text)
    except ValueError:
        return html.unescape(_DECIMAL_REFERENCE.sub(_within_the_limit, text))


def _folded(text: str) -> str:
    """The text with its character references decoded, in NFKC, a space put between a digit and a
    vulgar fraction, which NFKC would glue to its numerator."""
    return unicodedata.normalize("NFKC", _VULGAR.sub(" ", unescaped(text)))


def readings(text: str) -> tuple[str, ...]:
    """What a blank character of the text may stand for: nothing, and when the text holds one, a
    space too. A blank can be the gap before a number or a part of it (a unit, a sign), and no
    single reading closes both, so the verifier reads such a text both ways (`scan` takes this as
    `blank`) and refuses a figure that is wrong in either."""
    return ("", " ") if any(map(is_blank, _folded(text))) else ("",)


# An underscore run that does not stand between two letters or digits is Markdown emphasis (_5_,
# __5__), not part of a name (x_5, __init__2). A run is looked at from its first underscore only,
# so that a long one costs a pass and not one for each of its underscores.
_EMPHASIS = re.compile(r"(?<!\w)_+|(?<!_)_+(?!\w)")
# Emphasis between a sign, or a sign word, and its digits would hide the sign (-**11 pp**), so it is
# dropped there. That holds for a dash that starts a word, after white space or an opening mark: a
# dash right after a figure is a range (4%-**5%**) and keeps its marks, which `scan` allows around
# the dash of a range.
_EMPHASIS_MARKS = "*_`~"
_SIGN_MARKS = re.compile(
    rf"(?<![^\s(\[{{,:;])(?P<sign>{_TEXT_SIGN})[{_EMPHASIS_MARKS}]+(?={_CURRENCY}?\.?[0-9])"
    rf"|(?<!\w)(?P<word>(?i:minus|negative))"
    rf"(?P<between>[{_EMPHASIS_MARKS}]*\s[{_EMPHASIS_MARKS}\s]*)(?={_CURRENCY}?\.?[0-9])"
)
_WITHOUT_MARKS = str.maketrans("", "", _EMPHASIS_MARKS)


def _plain(text: str, blank: str | None = None) -> str:
    """The text as the scanner reads it: character references decoded, NFKC, a blank character read
    as `blank` (by default the Braille blank as a space and every other as nothing), digits written
    0 to 9, emphasis between a sign and its digits dropped, other emphasis underscores as spaces."""
    kept = []
    for char in _folded(text):
        if is_blank(char):
            read_as = " " if char == _BRAILLE_BLANK else ""
            kept.append(read_as if blank is None else blank)
        elif (digit := unicodedata.digit(char, None)) is not None:
            kept.append(str(digit))
        else:
            kept.append(char)
    signed = _SIGN_MARKS.sub(
        lambda found: found["sign"] or found["word"] + found["between"].translate(_WITHOUT_MARKS),
        "".join(kept),
    )
    return _EMPHASIS.sub(lambda run: " " * len(run[0]), signed)


def scanned_text(text: str, blank: str | None = None) -> str:
    """The text as `scan` reads it: the offsets of its figures (`Figure.start`, `.end`) are in it.
    It is the text itself unless the text holds a character reference, a blank character, digits
    that NFKC changes, emphasis between a sign and its digits or underscores of emphasis. `blank`
    is as for `scan`."""
    return _plain(text, blank)


def _decimals_of(value: float) -> int:
    """The decimals of the digits Python prints for a float (0 for infinity and nan)."""
    exponent = Decimal(repr(value)).as_tuple().exponent
    return max(-exponent, 0) if isinstance(exponent, int) else 0


def _figure(match: re.Match[str], plain: str) -> Figure:
    """The figure of one match of `_FIGURE` or `_CHAIN`, with the hedge that stands next to it.

    A hedge stands before one currency sign or one code of USD, EUR or GBP, with or without a space
    (about $1.90, about $ 1.90, about USD 1.90), or before the figure and its code (about 1.90 USD).
    It is lost when the token is written with marks round it (about **USD** 2), as two tokens
    (about US$ 2, about $ USD 2), with a colon (about USD: 2) or as another code (about CHF 2)."""
    start, end = match.span()
    before = plain[max(0, start - _NEAR) : start]
    if match["chain"] is not None:
        value, decimals = math.nan, 0
    elif match["numerator"] is not None:
        value = float(match["numerator"]) / float(match["denominator"])
        decimals = _decimals_of(value)
    else:
        written = match["digits"].replace(",", "").replace(_MINUS, "-")
        value = float(written)
        decimals = len(match["fraction"] or match["bare"] or "")
        if power := _POWER.get((match["suffix"] or match["word"] or "").lower(), 0):
            # Moved in the digits, not multiplied: 1.1 times 1000 is 1100.0000000000002.
            value = math.nan if "e" in written.lower() else float(f"{written}e{power}")
    if match["sign"] and match["sign"] != "+":
        value = -value
    if match["percent"]:
        unit: Unit | None = "percent"
    elif match["percentile"]:
        unit = "percentile"
    elif match["basis"]:
        unit = "basis_points"
    elif match["points"]:
        unit = "pp"
        if not match["sign"] and _BRACKET_OPEN.search(before) and _BRACKET_CLOSE.match(plain, end):
            value = math.nan  # unsigned points in brackets: how a spreadsheet writes a negative
    else:
        unit = "money" if match["currency"] or match["code"] else None
    hedge_before = _CURRENCY_BEFORE.sub("", before, count=1)
    near = (
        _HEDGE_BEFORE.search(hedge_before)
        or _HEDGE_BEFORE_THE.search(hedge_before)
        or _HEDGE_AFTER.match(plain, end)
    )
    words = near["hedge"].lower().replace("(", " ").replace(")", " ").split() if near else []
    return Figure(
        text=match.group(0),
        start=start,
        end=end,
        value=value,
        decimals=decimals,
        unit=unit,
        hedge=" ".join(words) or None,
    )


# What may stand between the two ends of a range: marks around the word and or around a dash.
_BETWEEN_AND = re.compile(rf"{_MARKS}*and{_MARKS}*", re.IGNORECASE)
_RANGE_DASH = re.compile(rf"{_MARKS}*[{_DASHES}]{_MARKS}*")


def scan(text: str, blank: str | None = None) -> tuple[Figure, ...]:
    """Return the claimable numbers of a text; ids, versions and constants are not returned, and
    dates are read by `scan_dates`.

    A range written with a dash (5-7%) hedges both ends and so does "between 5% and 7%", also when
    emphasis, quotes or brackets set its ends off; a range written with "to" ("from 4.2% to 4.6%")
    does not: each end must then equal an entry. `blank` is what each character that draws as
    nothing or as a blank is read as ("" or " "; see `readings`); by default the Braille blank is
    read as a space and every other as nothing.
    """
    plain = _plain(text, blank)
    found = [_figure(m, plain) for m in _TOKEN.finditer(plain) if m["exempt"] is None]
    for i in range(1, len(found)):
        before, here = found[i - 1], found[i]
        between = plain[before.end : here.start]
        if before.hedge == "between" and _BETWEEN_AND.fullmatch(between):
            found[i] = replace(here, hedge="between")
        elif _RANGE_DASH.fullmatch(between):
            found[i - 1] = replace(before, hedge="range")
            found[i] = replace(here, hedge="range")
    return tuple(found)


@dataclass(frozen=True, kw_only=True)
class Stamp:
    """An ISO date or instant as written in a text."""

    text: str  # the characters as written, e.g. "2026-05-20T02:00:00+02:00"
    day: str  # the calendar day as written; the whole text when it is no date or time that exists
    moment: datetime | None  # the instant (with its zone) when a time is written, else None

    def holds(self, stated: Stamp) -> bool:
        """True when this stamp, quoted from an entry, is what a sentence's stamp says: the same
        day for a date (an instant of that day holds it too), the same moment for an instant."""
        if stated.moment is None:
            return self.day == stated.day
        return self.moment == stated.moment


def _stamp(match: re.Match[str]) -> Stamp:
    """The stamp of one match of `_DATE`; no time zone is UTC."""
    text = match.group()
    try:
        day = date(int(match["year"]), int(match["month"]), int(match["day"]))
        if match["hour"] is None:
            return Stamp(text=text, day=day.isoformat(), moment=None)
        offset = timedelta(hours=int(match["zhour"] or 0), minutes=int(match["zminute"] or 0))
        clock = time(
            int(match["hour"]),
            int(match["minute"]),
            int(match["second"] or 0),
            int((match["subsecond"] or "")[:6].ljust(6, "0")),
        )
        zone = timezone(-offset if match["zsign"] == "-" else offset)
        moment = datetime.combine(day, clock, tzinfo=zone)  # two instants compare by their moment
        return Stamp(text=text, day=day.isoformat(), moment=moment)
    except ValueError:  # a month 13, an hour 24, a zone of 99 hours
        return Stamp(text=text, day=text, moment=None)


def scan_dates(text: str) -> tuple[Stamp, ...]:
    """Return the ISO dates and instants of a text and its dates written with dots, day first
    (30.11.2026), in the order of the text; `scan` leaves them out of its figures. V2 holds a date
    that a sentence states to the entries it cites. A day that does not exist (31.02.2026) is only
    the text it is written as."""
    plain = _plain(text)
    found = [(match.start(), _stamp(match)) for match in _STAMPS.finditer(plain)]
    for match in _DOTTED.finditer(plain):
        try:
            day = date(int(match["year"]), int(match["month"]), int(match["day"])).isoformat()
        except ValueError:
            day = match.group()
        found.append((match.start(), Stamp(text=match.group(), day=day, moment=None)))
    return tuple(stamp for _, stamp in sorted(found, key=lambda item: item[0]))


# What a cell may be, in ASCII digits only: [sign] [currency] digits [.digits] [%], or a bare .5.
_CELL = re.compile(
    rf"(?P<sign>{_SIGN})?(?P<currency>{_CURRENCY})?"
    r"(?:(?P<integer>[0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)(?:\.(?P<fraction>[0-9]+))?"
    r"|\.(?P<bare>[0-9]+))"
    r"(?:\s*(?P<percent>%))?"
)
_APOSTROPHES = r"'\N{RIGHT SINGLE QUOTATION MARK}"
# What looks like a number but is not one of those: a decimal comma, a space or apostrophe between
# digits, 1.234,56, accounting brackets, a trailing minus. A lone "1." is a list marker: text.
_NUMBERISH = re.compile(
    rf"{_SIGN}?{_CURRENCY}?[0-9][0-9,.{_APOSTROPHES}\s]*[0-9]\s*%?"
    r"|\([0-9][0-9,.]*\)"
    r"|[0-9][0-9,.]*-"
)
# What such a cell is, when it is more than one number: a date or a version number written with
# dots (30.11.2026, 2.3.1), a date with spaces (30 11 2026) or a list (1,2,3; 2025, 2026).
_DATE_OR_VERSION = re.compile(
    r"[0-9]+(?:\.[0-9]+){2,}|[0-9]+(?:\s+[0-9]+){2,}|[0-9]+(?:,\s*[0-9]+){2,}|[0-9]+(?:,\s+[0-9]+)+"
)
_HEDGED_CELL = re.compile(
    rf"(?:(?P<before>{_BEFORE})\s*{_ARTICLE})?(?P<body>.*?)(?:\s*(?P<after>{_AFTER}))?",
    re.DOTALL,
)


def read_figure(text: str) -> tuple[float | None, Unit | None]:
    """Read a cell or figure string as (value, unit); NumberFormatError if unreadable.

    The value is set only when the whole text is one number: 4.20%, 24,310, $1,234.50, -5 (also
    U+2212), .5. A unit is given only when the text carries it, never from a header. A hedge
    around the number ("about 5%") is read past: it stays in the text, where the verifier finds
    it. A number in another format (1,5 and 4,20%, 1 021, 1.234,56, 24'310, brackets, a trailing
    minus) raises, with a message of its own for a chain that is more likely a date or a version
    number (30.11.2026, 2.3.1, 1,2,3); everything else is text: 1e3, NaN, 1_000, a date, "n/a".
    """
    if len(text) <= _LONGEST_NUMBER:
        parts = _HEDGED_CELL.fullmatch(text)
        assert parts is not None  # the body takes whatever the hedges leave, so it always matches
        body = parts["body"]
        number = _CELL.fullmatch(body)
        if number is not None:
            literal = (number["integer"] or "").replace(",", "")
            fraction = number["fraction"] or number["bare"]
            value = float(literal + ("." + fraction if fraction else ""))
            if number["sign"] in ("-", _MINUS):
                value = -value
            unit: Unit | None = "percent" if number["percent"] else None
            if number["currency"]:
                unit = "money"
            return value, unit
        if _NUMBERISH.fullmatch(body):
            if _DATE_OR_VERSION.fullmatch(body):
                raise NumberFormatError(
                    f"{text[:40]!r} looks like a date or a version number: write a date as "
                    "2026-11-30 and a version with a word (v2.3.1), or put the text in a sentence; "
                    "a number is written like 1234.5 or 1,234.5"
                )
            raise NumberFormatError(
                f"{text[:40]!r} is a number in a format this tool does not read (a decimal comma, "
                "a space or an apostrophe between digits, brackets, a trailing minus); "
                "write it like 1234.5 or 1,234.5"
            )
    return None, None


def entry_figures(text: str, value: float | None, unit: Unit | None) -> tuple[Figure, ...]:
    """Return the figures a ledger entry may be quoted as (its value with unit, else its text's).

    An entry with a value is one number, the one its text writes, in the entry's unit: the digits
    written in the text give the decimals, the unit comes from the entry (0.354 as a fraction can be
    quoted as 35.4% or as 0.354). An entry without a value (a paragraph) is quoted as the figures
    of its text, each with the hedge written next to it; points written in it (0.4 pp) are kept as
    the fraction that a computed difference of rates is (0.004), so that they are quoted the same
    way.
    """
    figures = scan(text)
    if value is None:
        return tuple(_as_fraction(f) if f.unit == "pp" else f for f in figures)
    return tuple(replace(figure, unit=unit) for figure in figures)


def _as_fraction(points: Figure) -> Figure:
    """The points of a text as the fraction a computed entry holds: 0.4 pp is 0.004, at two more
    decimals."""
    if not math.isfinite(points.value):
        return points
    moved = float(Decimal(repr(points.value)).scaleb(-2))
    return replace(points, value=moved, decimals=points.decimals + 2)


# How a sentence may quote a source: (source unit, sentence unit) -> the places its digits sit left
# of the source's. A fraction is quoted as a percent (2) or as it is (0), a difference of rates in
# points (2) or as it is (0); nothing else crosses a unit, and a percent is only a percent.
_SHIFT: dict[tuple[Unit | None, Unit | None], int] = {
    (None, None): 0,
    ("percent", "percent"): 0,
    ("fraction", "percent"): 2,
    ("fraction", None): 0,
    ("pp", "pp"): 2,
    ("pp", None): 0,
    ("money", "money"): 0,
    ("money", None): 0,
    ("percentile", "percentile"): 0,  # a text that writes a percentile can be quoted as written
    ("basis_points", "basis_points"): 0,  # and so can one that writes basis points
}


def _places(figure: Figure) -> int:
    """Digits after the decimal point once the exponent and the size are applied (5 decimals,
    e-10: 15; 1 decimal, k: -2, the hundreds)."""
    exponent = _WRITTEN_EXPONENT.search(figure.text)
    size = _WRITTEN_SIZE.search(figure.text)
    shift = int(exponent[1].replace(_MINUS, "-")) if exponent else 0
    if size is not None:
        shift += _POWER[(size["suffix"] or size["word"]).lower()]
    return figure.decimals - shift


def agrees(sentence: Figure, source: Figure) -> bool:
    """True when the sentence figure equals the source at the sentence's decimals, unit and sign.

    The source is rounded half up to the decimals the sentence writes (a tie goes away from zero:
    1.25 gives 1.3, -1.25 gives -1.3) and must equal the sentence; the sentence may not write more
    decimals than the source has, scaled for a percent or points. Units are read as
    `vocab.UNITS` describes them. A hedge is not read here: V6 reads `Figure.hedge`. Never raises: a
    figure that no rounding can compare (1e999, a dotted chain) does not agree.
    """
    shift = _SHIFT.get((source.unit, sentence.unit))
    if shift is None:
        return False
    try:
        places = _places(sentence)
        if places > max(_places(source) - shift, 0):
            return False
        target = Decimal(repr(source.value)).scaleb(shift)
        wanted = target.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)
        return wanted == Decimal(repr(sentence.value))
    except (ArithmeticError, ValueError):
        return False


_NUMBER_WORDS = (
    "zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen"
    "|fifteen|sixteen|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy"
    "|eighty|ninety|hundred|thousand|million|billion|trillion"
)
# A count starts with a number word from three up (two arms and one-sided are plain prose), or
# with a big unit, alone or in the plural: hundreds of players.
_COUNT_WORDS = (
    "three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen|sixteen"
    "|seventeen|eighteen|nineteen|twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety"
    r"|(?:hundred|thousand|million|billion|trillion|dozen)s?|scores(?=\s+of\b)"
)
_SMALL_WORDS = "a|an|one|two|three|four|five|six|seven|eight|nine"
_FRACTIONS = "(?:third|quarter|fourth|fifth|sixth|seventh|eighth|ninth|tenth)s?"
# What a test is made of (arms, variants, groups, reviews, checks, rules, comparisons, sided) no
# longer makes a count a part of a test: three arms and five checks are quantities of the run, as
# the digits 3 and 5 are figures.
_PARTS = ""
_RUN = rf"(?:[\s-]+(?:{_NUMBER_WORDS}|and)){{0,5}}"
# The nouns that a count of the run names, singular or plural: one or two of them is a quantity in
# words too (two checks, one other listed event). `window` is not one: a comparison has two.
_COUNTED = (
    r"(?:check|event|segment|cohort|day|week|install|player|platform|source|change|look"
    r"|dimension|metric|cell|age|step|cut|blocker|sentence)s?|countr(?:y|ies)"
)
_SPELLED = re.compile(
    r"(?<!\w)(?i:"
    # a percent or a multiple: twelve%, ten per cent, a ten-percentage-point gain, three times; the
    # words that are plain English too (point, percentage) count behind a hyphen: twelve-point
    rf"(?:{_NUMBER_WORDS}){_RUN}"
    rf"(?:{_JOIN}+(?:{_POINT_WORDS}|{_PERCENT_WORDS}|{_BASIS_WORDS}|times|x)(?!\w)"
    rf"|[\-\N{{HYPHEN}}](?:{_PLAIN_POINTS}|{_PLAIN_PERCENT})(?!\w)|\s*{_PERCENT_SIGNS})"
    rf"|(?:{_NUMBER_WORDS})-?fold"
    r"|halv(?:e|ed|ing)|doubl(?:e|es|ed|ing)|twice|tripl(?:e|es|ed|ing)|thrice"
    r"|(?:quadr|quint|sext|sept|oct|dec)upl(?:e|es|ed|ing)|trebl(?:e|es|ed|ing)"
    # a fraction: half, a third, two thirds, one-fifth
    rf"|(?:(?:{_SMALL_WORDS})[\s-]+)?(?:half|halves)"
    rf"|(?:{_SMALL_WORDS})[\s-]+{_FRACTIONS}{_PARTS}"
    # a ratio: one in five, nine out of ten
    rf"|(?:{_NUMBER_WORDS})\s+(?:in|out\s+of)\s+(?:{_NUMBER_WORDS})"
    # a count: nine hundred and one, a dozen, hundreds of
    rf"|(?:{_COUNT_WORDS}){_RUN}{_PARTS}"
    # one or two, then at most two words, then a noun of the run: two checks, one other listed event
    rf"|(?:one|two)(?:\s+[\w-]+){{0,2}}\s+(?:{_COUNTED})"
    r")(?![\w-])"
)
_NUMBER_WORD = re.compile(rf"(?<!\w)(?i:{_NUMBER_WORDS})(?![\w-])")


def spelled_quantities(text: str, blank: str | None = None) -> tuple[str, ...]:
    """Return quantities written in words that code cannot check: a percent or a multiple
    (ten percent, doubled), a fraction (half, a third), a ratio (one in five) or a count from three
    up (nine hundred players, a dozen) or one or two within two words before a noun that the ledger
    counts (two data checks); not the size after digits (1.2 million), which is part of the figure
    that `scan` reads: only that word is left out, so a run of number words that goes on after it
    (4 hundred and fifty) is listed. `blank` is as for `scan`."""
    plain = _plain(text, blank)
    sizes = {
        match.start("word"): match.end("word") for match in _TOKEN.finditer(plain) if match["word"]
    }
    found = []
    for match in _SPELLED.finditer(plain):
        size_end = sizes.get(match.start())
        if size_end is None or _NUMBER_WORD.search(match.group(), size_end - match.start()):
            found.append(match.group(0))
    return tuple(found)
