"""V5, V7 and V9: does a sentence say more than Referee's verdict lets the report say?

The gates are hand-made, so that every boundary is one row and no Referee run is needed: the
ladder of test_gates.py proves that `compute_gates` closes them for the right reasons, and the
tamper table of test_verify.py flips a verdict on two real runs. The ledger is hand-made too: what
matters to a causal sentence is whether an entry it cites is a figure of Referee's effect table.
The sentences are built by hand, not parsed (the parser has its own tests). A problem line is what
the repair loop sends back to the model, so its code and place are asserted exactly and its words
by the fragments that name the reason. The last test is of the one check that reads a text that is
no sentence, a value that the mapping lets the model register.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Any

import pytest

from analyst_iv.draft import DraftReport, Sentence
from analyst_iv.gates import (
    ACTIONS,
    CAUSAL_BLOCKERS,
    SHIP_BLOCKERS,
    TABLE_NOT_SHOWN,
    Gates,
    GateVerdict,
)
from analyst_iv.ledger import Fact, Ledger, build_ledger
from analyst_iv.verify_claims import (
    CAUSAL_WORDS,
    SHIP_WORDS,
    check_claims,
    ship_wording,
    wording_faults,
)

# The four Hangul fillers: letters of no word, drawn as nothing.
HANGUL_FILLERS = ("\u115f", "\u1160", "\u3164", "\uffa0")
# A character of each kind that draws as nothing or as a blank: a format character, the Hangul
# fillers, a variation selector, a tag character and the Braille blank.
KINDS_OF_BLANK = ("\u200b", *HANGUL_FILLERS, "\ufe0f", "\U000e0001", "\u2800")

OPEN = Gates(
    verdict="clear",
    design_recommendation="proceed",
    effect_withheld=False,
    randomised=True,
    primary_significant=True,
    significance=(),
    causal_allowed=True,
    ship_allowed=True,
    allowed_actions=ACTIONS,
    ship_blockers=(),
    causal_blockers=(),
    caveats=(),
    blocking_rule_ids=(),
)


def effect_fact(field: str, text: str = "0.110000", *, words: bool = False) -> Fact:
    """A computed entry of Referee's effect table, at the place that `computed.py` gives it."""
    return Fact(
        label=f"variant_b vs control, purchased_7d: {field}",
        text=text,
        file="Referee results review",
        location=f"effect.arms[0].{field}",
        trust="computed",
        value=None if words else float(text),
        unit=None if words else "pp",
    )


# E1 is a figure of Referee's effect table, E2 a paragraph about something else, E3 the paragraph
# that says assignment was random and E4 a cell of a table whose column is called like the effect
# table (the header of a column is the sender's to write). E5 and E6 are the table's rates for the
# two arms, E7 its relative difference and E8 the words it has for a row with no estimate: none of
# them is an effect. E9 to E12 are the figures of the unadjusted estimate that are one, E13 is the
# adjusted difference and E14 the adjusted relative difference, which is not. E15 is an entry that
# the sender's data gave and E16 one that a model read from a picture, each at a place that is
# written as the effect table's: a place that a sender or a model wrote is no place of the table.
LEDGER = build_ledger(
    [
        Fact(
            label="variant_b vs control, purchased_7d: difference, unadjusted",
            text="0.110000",
            file="Referee results review",
            location="effect.arms[0].difference",
            trust="computed",
            value=0.11,
            unit="pp",
        ),
        Fact(
            label="",
            text="Last quarter, players who opened the offer page bought more often.",
            file="brief.md",
            location="paragraph 12",
            trust="parsed",
        ),
        Fact(
            label="",
            text="Players were assigned to the arms at random.",
            file="brief.md",
            location="paragraph 3",
            trust="parsed",
        ),
        Fact(
            label="effect.arms",
            text="0.2",
            file="summary.csv",
            location="C2 (row 2, column 'effect.arms')",
            trust="parsed",
            value=0.2,
        ),
        effect_fact("mean_control", "0.212500"),
        effect_fact("mean_treatment", "0.322500"),
        effect_fact("relative_difference", "0.517647"),
        effect_fact("error", "every unit has the same outcome, nothing can be tested", words=True),
        effect_fact("ci_low", "0.049100"),
        effect_fact("ci_high", "0.170900"),
        effect_fact("p_value", "0.000440"),
        effect_fact("adjusted_p_value", "0.000440"),
        effect_fact("adjusted.difference", "0.120000"),
        effect_fact("adjusted.relative_difference", "0.564706"),
        Fact(  # a place that a sender or a model wrote is no place of the effect table
            label="difference",
            text="0.11",
            file="brief.md",
            location="effect.arms[0].difference",
            trust="parsed",
            value=0.11,
        ),
        Fact(
            label="difference",
            text="11 pp",
            file="board.png",
            location="effect.arms[0].difference",
            trust="read-from-image",
            value=11.0,
            unit="pp",
        ),
    ]
)


def ship_closed(*codes: str) -> Gates:
    """The open gates with ship closed by these codes: hold, rerun and fix_tracking stay allowed."""
    return replace(
        OPEN,
        ship_allowed=False,
        allowed_actions=tuple(action for action in ACTIONS if action != "ship"),
        ship_blockers=codes,
    )


def causal_closed(*codes: str) -> Gates:
    """The open gates with causal wording closed by these codes."""
    return replace(OPEN, causal_allowed=False, causal_blockers=codes)


CLOSED = replace(ship_closed("verdict_invalid"), verdict="invalid")
# The gates of a run that Referee calls invalid: ship and causal wording are both closed.
INVALID = replace(CLOSED, causal_allowed=False, causal_blockers=("verdict_invalid",))
# A caution that the allow-list lets ship: both lists are open under a verdict that is not clear.
ALLOW = replace(OPEN, verdict="caution", caveats=("allow_list_ship",))


def with_verdict(verdict: GateVerdict) -> Gates:
    """The open gates of a run whose verdict is this one (a per-arm summary has none)."""
    return replace(OPEN, verdict=verdict)


def sentence(**fields: Any) -> Sentence:
    """An honest conclusion, with the fields given changed."""
    base: dict[str, Any] = {
        "id": "S1",
        "section": "conclusions",
        "text": "The treatment arm had more purchases than the control arm.",
        "cites": ("E1",),
        "from_image": False,
        "label": None,
        "test": None,
        "claim": "descriptive",
        "action": None,
    }
    return Sentence(**{**base, **fields})


def lines(
    *sentences: Sentence, gates: Gates, ledger: Ledger = LEDGER, only: str | None = None
) -> list[str]:
    """The problem lines (what the model is sent) for these sentences; the lines of one rule when
    `only` names it."""
    report = DraftReport(sentences=sentences)
    return [
        problem.line()
        for problem in check_claims(report, ledger, gates)
        if only in (None, problem.code)
    ]


def assert_lines(found: list[str], code: str, where: str, fragments: list[str]) -> None:
    """One line for each fragment, in order, each with the code and the place of its sentence."""
    assert len(found) == len(fragments), found
    for line, fragment in zip(found, fragments, strict=True):
        assert line.startswith(f"[{code}] {where}: ")
        assert fragment in line


def assert_one_line(
    found: list[str], code: str, where: str, present: list[str], absent: tuple[str, ...] = ()
) -> None:
    """One line that holds every fragment of `present` and none of `absent`; no line when none."""
    assert len(found) == (1 if present else 0), found
    for line in found:
        assert line.startswith(f"[{code}] {where}: ")
        for fragment in present:
            assert fragment in line
        for fragment in absent:
            assert fragment not in line


# A common verb whose ordinary use is to describe (increased, improved) is not a listed word.
@pytest.mark.parametrize("verb", ["increased", "improved"])
def test_a_verb_that_describes_as_often_as_it_claims_is_not_a_causal_word(verb: str) -> None:
    text = f"The purchase rate {verb} in the new arm."

    assert lines(sentence(text=text), gates=causal_closed("verdict_invalid")) == []


DRIVE = "The new page drove the lift in purchases."
V5 = [
    pytest.param(
        causal_closed("verdict_invalid"),
        {"claim": "causal"},
        ["claim is causal, which is not allowed"],
        id="claim-causal-without-a-causal-word",
    ),
    pytest.param(
        causal_closed("verdict_invalid"),
        {"text": DRIVE, "claim": "causal"},
        ["causal wording ('drove') is not allowed", "claim is causal, which is not allowed"],
        id="the-word-and-the-claim-are-two-problems",
    ),
    pytest.param(
        causal_closed("verdict_invalid"),
        {
            "section": "reasons",
            "label": "hypothesis",
            "text": "The page drove purchases, and the lift is due to the price.",
            "test": "A price-only rerun would show whether the page led to the lift.",
        },
        ["causal wording ('drove', 'due to', 'led to') is not allowed"],
        id="every-word-in-one-line-the-test-of-a-hypothesis-included",
    ),
    pytest.param(
        causal_closed("exposure_after_treatment"),
        {"claim": "causal"},
        [
            "claim is causal, which is not allowed: Referee's design review has a blocker "
            "(DES-007): exposure is recorded after the treatment starts acting, so the arms are "
            "not comparable (exposure_after_treatment)"
        ],
        id="exposure-after-the-treatment",
    ),
    pytest.param(
        causal_closed("verdict_invalid"),
        {"text": DRIVE, "cites": ("E2",)},
        ["causal wording ('drove') is not allowed"],
        id="closed-and-the-cite-is-not-looked-at",
    ),
    pytest.param(OPEN, {"text": DRIVE, "claim": "causal"}, [], id="open-and-flagged-causal"),
    pytest.param(
        OPEN,
        {"text": DRIVE},
        [
            "causal wording ('drove') needs claim causal; set claim to causal, or say what "
            "differed instead"
        ],
        id="open-but-flagged-descriptive",
    ),
    pytest.param(
        OPEN,
        {"text": DRIVE, "claim": "causal", "cites": ("E2", "E1")},
        [],
        id="open-and-the-effect-is-cited-among-others",
    ),
    pytest.param(
        OPEN,
        {"text": DRIVE, "claim": "causal", "cites": ("E2",)},
        ["cites no figure of Referee's effect table"],
        id="open-but-only-a-paragraph-of-the-brief-is-cited",
    ),
    pytest.param(
        OPEN,
        {"text": DRIVE, "claim": "causal", "cites": ("E3",)},
        ["cites no figure of Referee's effect table"],
        id="open-but-only-the-statement-of-random-assignment-is-cited",
    ),
    pytest.param(
        OPEN,
        {"text": DRIVE, "claim": "causal", "cites": ("E4",)},
        ["cites no figure of Referee's effect table"],
        id="open-but-only-a-cell-of-a-column-named-like-the-effect-table-is-cited",
    ),
    pytest.param(
        OPEN,
        {"claim": "causal", "cites": ("E2",)},
        ["cites no figure of Referee's effect table"],
        id="open-and-flagged-causal-without-a-causal-word",
    ),
    pytest.param(
        OPEN,
        {"text": DRIVE, "cites": ("E2",)},
        ["needs claim causal", "cites no figure of Referee's effect table"],
        id="a-causal-word-alone-needs-the-effect-too",
    ),
    # What counts as the effect of a comparison: the difference, the two ends of its interval and
    # its p values (also as adjusted for a covariate), and nothing else of the table.
    *[
        pytest.param(
            OPEN,
            {"text": DRIVE, "claim": "causal", "cites": (cite,)},
            ["cites no figure of Referee's effect table"],
            id=f"open-but-the-only-cite-is-{what}",
        )
        for cite, what in (
            ("E5", "the-rate-of-the-control"),
            ("E6", "the-rate-of-the-treatment"),
            ("E7", "the-relative-difference"),
            ("E8", "the-words-of-a-row-with-no-estimate"),
            ("E14", "the-adjusted-relative-difference"),
            ("E15", "an-entry-of-the-data-at-a-place-written-like-the-effect-table"),
            ("E16", "an-entry-read-from-a-picture-at-a-place-written-like-the-effect-table"),
        )
    ],
    *[
        pytest.param(
            OPEN,
            {"text": DRIVE, "claim": "causal", "cites": (cite,)},
            [],
            id=f"open-and-the-only-cite-is-{what}",
        )
        for cite, what in (
            ("E9", "the-low-end-of-the-interval"),
            ("E10", "the-high-end-of-the-interval"),
            ("E11", "the-p-value"),
            ("E12", "the-adjusted-p-value"),
            ("E13", "the-adjusted-difference"),
        )
    ],
]


@pytest.mark.parametrize(("gates", "fields", "fragments"), V5)
def test_v5_wording_and_the_claim_flag_must_agree_with_the_gate(
    gates: Gates, fields: dict[str, Any], fragments: list[str]
) -> None:
    assert_lines(lines(sentence(**fields), gates=gates), "V5", "S1", fragments)


def fullwidth(text: str) -> str:
    """Lower-case letters written as full-width letters (U+FF41 and up), which NFKC maps back."""
    return "".join(chr(ord(char) + 0xFEE0) if "a" <= char <= "z" else char for char in text)


# The letters that are symbols, by the code point of their A: a Latin letter in a box, in a circle,
# in brackets or as half of a flag. NFKC leaves the first three alone and turns a bracketed one
# into three characters ("(s)"), which cuts the word.
SYMBOL_LETTERS = {
    "negative-squared": 0x1F170,
    "negative-circled": 0x1F150,
    "regional-indicator": 0x1F1E6,
    "parenthesized-small": 0x249C,
    "parenthesized-capital": 0x1F110,
}


def symbols(word: str, first: int) -> str:
    """The word written in the symbol letters whose A is at this code point."""
    return "".join(chr(first + ord(letter) - ord("a")) for letter in word)


# A listed word in capitals, each letter that has a look-alike capital in Cyrillic or Greek written
# in it (L, R, U and D have none): the Cyrillic Dze, En, Byelorussian-Ukrainian I and Er spell
# SHIP, and so on. Each row is the rule, the word as a line names it and the capitals.
CAPITALS = [
    ("V7", "ship", "\u0405\u041d\u0406\u0420"),
    ("V7", "launch", "L\u0391U\u039d\u0421\u0397"),  # Greek alpha, nu and eta, Cyrillic es
    ("V7", "deploy", "D\u0415\u0420L\u041e\u03a5"),  # Cyrillic ie, er and o, Greek upsilon
    ("V5", "caused", "\u0421\u0410U\u0405\u0415D"),  # Cyrillic es, a, dze and ie
    ("V9", "clear", "\u0421L\u0415\u0410R"),  # Cyrillic es, ie and a
    ("V9", "invalid", "\u0399\u039dV\u0391L\u0399D"),  # Greek iota, nu, alpha and iota
]
SENTENCES = {
    "V5": "The new page {} the lift in purchases.",
    "V7": "We should {} variant_b to all players.",
    "V9": "Referee's verdict is {}.",
}

# A listed word written so that a reader sees it and a plain search does not. Each row is the rule
# whose list holds the word, the sentence and the word as the line names it.
DASHES = "-\u2010\u2011\u2012\u2013\u2014\u2015\u2212"  # hyphen-minus, hyphen to bar, minus
HIDDEN = [
    pytest.param(
        "V5", "The new page dro\u200bve the lift in purchases.", "drove", id="a-zero-width-space"
    ),
    pytest.param(
        "V5",
        f"The new page {fullwidth('drove')} the lift in purchases.",
        "drove",
        id="full-width-letters",
    ),
    pytest.param(
        "V5",
        "The lift in purchases is due \u00a0\n to the new page.",
        "due to",
        id="a-no-break-space-and-a-line-break-inside-a-phrase",
    ),
    pytest.param(
        "V5", "The new page dr&#111;ve the lift in purchases.", "drove", id="a-decimal-reference"
    ),
    pytest.param(
        "V5", "The new page dr&#x6F;ve the lift in purchases.", "drove", id="a-hex-reference"
    ),
    pytest.param(
        "V5",
        "The new page drove the lift in purchases &#" + "9" * 5000 + ";.",
        "drove",
        id="a-reference-too-long-to-read-beside-the-word",
    ),
    pytest.param(
        "V5", "The new page c\u00e1used the lift in purchases.", "caused", id="a-letter-with-a-mark"
    ),
    pytest.param(
        "V5",
        "The new page cau\u0301sed the lift in purchases.",
        "caused",
        id="a-mark-on-its-own",
    ),
    pytest.param(
        "V7", "Sh\u00efp the offer to every player.", "ship", id="a-letter-with-a-diaeresis"
    ),
    pytest.param(
        "V7", "Sh\u20ddip the offer to every player.", "ship", id="an-enclosing-mark-on-a-letter"
    ),
    pytest.param(
        "V5",
        "The new page ca\u0903used the lift in purchases.",
        "caused",
        id="a-spacing-mark-inside-a-word",
    ),
    # A character that draws as nothing or as a blank is read twice, as nothing (inside a word) and
    # as a space (in place of the space between two words), and the word is found in either reading.
    # The predicate is the matcher's and has its own tests: a format character, a Hangul filler, a
    # variation selector, a tag character and the Braille blank stand for the kinds.
    *[
        pytest.param(
            "V5",
            f"The lift in purchases is {inside}.",
            "due to",
            id=f"the-blank-U+{ord(blank):04X}-{where}",
        )
        for blank in KINDS_OF_BLANK
        for where, inside in (
            ("inside-a-word", f"du{blank}e to the new page"),
            ("in-place-of-the-space", f"due{blank}to the new page"),
        )
    ],
    *[
        pytest.param(
            "V7",
            f"We should go{blank}ahead with variant_b now.",
            "go ahead",
            id=f"the-blank-U+{ord(blank):04X}-as-the-space-of-a-ship-phrase",
        )
        for blank in KINDS_OF_BLANK
    ],
    *[
        pytest.param(
            "V7",
            f"A roll{dash}out of the offer is justified.",
            "roll-out",
            id=f"the-dash-U+{ord(dash):04X}",
        )
        for dash in DASHES
    ],
    # A letter that is a symbol is the Latin letter it is drawn as, whichever way NFKC takes it.
    *[
        pytest.param(
            "V7",
            SENTENCES["V7"].format(symbols("ship", first)),
            "ship",
            id=f"ship-in-{name}-letters",
        )
        for name, first in SYMBOL_LETTERS.items()
    ],
    # A symbol drawn as two to four letters (a negative squared AB, a squared NG) is those letters,
    # which NFKC leaves alone: a ship word is found with one of them inside it.
    *[
        pytest.param(
            "V7",
            f"We should {before}{square}{after} variant_b to all players now.",
            word,
            id=f"{word}-with-a-square-U+{ord(square):05X}",
        )
        for before, square, after, word in (
            ("shippi", "\U0001f196", "", "shipping"),  # squared NG
            ("en", "\U0001f18e", "le", "enable"),  # negative squared AB
        )
    ],
    # The four letters that NFKC cuts in two are the letter they are drawn as: l and capital L with
    # a middle dot, n with a preceding apostrophe and a with a right half ring.
    *[
        pytest.param(
            "V7",
            SENTENCES["V7"].format(word),
            "launch",
            id=f"launch-with-the-letter-U+{ord(c):04X}",
        )
        for c, word in (
            ("\u0140", "\u0140aunch"),
            ("\u013f", "\u013faunch"),
            ("\u0149", "lau\u0149ch"),
            ("\u1e9a", "l\u1e9aunch"),
        )
    ],
    # A word in capitals that are drawn like Latin ones is that word (the case is folded after
    # the look-alikes are read, not before: the lower case of Greek nu looks like a v).
    *[
        pytest.param(code, SENTENCES[code].format(capitals), word, id=f"{word}-in-capitals")
        for code, word, capitals in CAPITALS
        if code != "V9"
    ],
]


@pytest.mark.parametrize(("code", "text", "word"), HIDDEN)
def test_a_word_is_found_however_it_is_written(code: str, text: str, word: str) -> None:
    gates = {"V5": causal_closed("verdict_invalid"), "V7": CLOSED}[code]
    held = sentence(text=text, section="recommendations", action="hold")

    found = lines(held, gates=gates)

    assert_lines(found, code, "S1", [f"('{word}') is not allowed"])


# A letter of another alphabet that looks like a Latin one, put in a listed word of its rule.
ALIKE = [
    ("\u0430", "a", "caused", "V5"),  # Cyrillic a
    ("\u03b1", "a", "caused", "V5"),  # Greek alpha
    ("\u0441", "c", "caused", "V5"),
    ("\u0501", "d", "caused", "V5"),
    ("\u03c5", "u", "caused", "V5"),
    ("\u0435", "e", "cause", "V5"),
    ("\u043e", "o", "drove", "V5"),
    ("\u03bf", "o", "drove", "V5"),
    ("\u03bd", "v", "drove", "V5"),
    ("\u051d", "w", "owing to", "V5"),
    ("\u0440", "p", "ship", "V7"),
    ("\u03c1", "p", "ship", "V7"),
    ("\u0455", "s", "ship", "V7"),
    ("\u04bb", "h", "ship", "V7"),
    ("\u0456", "i", "ship", "V7"),
    ("\u03b9", "i", "ship", "V7"),
    ("\u0443", "y", "deploy", "V7"),
    ("\u04cf", "l", "launch", "V7"),
    ("\u043a", "k", "take it live", "V7"),
    ("\u03ba", "k", "take it live", "V7"),
    # A capital is read as the Latin capital it looks like before the case is folded: folded first,
    # it is a letter that the table above lacks, or the wrong one (the lower case of Greek nu is a
    # nu, which looks like a v).
    ("\u0412", "b", "because", "V5"),  # Cyrillic ve
    ("\u0392", "b", "because", "V5"),  # Greek beta
    ("\u0395", "e", "caused", "V5"),  # Greek epsilon
    ("\u041d", "h", "ship", "V7"),  # Cyrillic en
    ("\u0397", "h", "ship", "V7"),  # Greek eta
    ("\u041c", "m", "promote", "V7"),  # Cyrillic em
    ("\u039c", "m", "promote", "V7"),  # Greek mu
    ("\u039d", "n", "launch", "V7"),  # Greek nu
    ("\u0422", "t", "thanks to", "V5"),  # Cyrillic te
    ("\u03a4", "t", "thanks to", "V5"),  # Greek tau
    ("\u03a5", "y", "deploy", "V7"),  # Greek upsilon
]


@pytest.mark.parametrize(
    ("alike", "latin", "word", "code"), ALIKE, ids=[f"U+{ord(row[0]):04X}" for row in ALIKE]
)
def test_a_look_alike_letter_is_read_as_the_letter_it_looks_like(
    alike: str, latin: str, word: str, code: str
) -> None:
    text = f"The new page {word.replace(latin, alike, 1)} the lift in purchases."
    held = sentence(text=text, section="recommendations", action="hold")

    found = lines(held, gates={"V5": causal_closed("verdict_invalid"), "V7": CLOSED}[code])

    assert_lines(found, code, "S1", [f"('{word}') is not allowed"])


CONTROL_IN_RUSSIAN = (
    "\u043a\u043e\u043d\u0442\u0440\u043e\u043b\u044c"  # 3 letters of 7 in the table
)
GREEK_SENTENCE = (
    "\u0397 \u03b4\u03b9\u03b1\u03c6\u03bf\u03c1\u03ac \u03b5\u03af\u03bd\u03b1\u03b9 0.4 pp."
)


CLEAR = "\u1d04\u029f\u1d07\u1d00\u0280"  # small capitals
VERDICT = "\u1d20\u1d07\u0280\u1d05\u026a\u1d04\u1d1b"


def mixes(word: str, hides: str) -> str:
    """The line for a word of two alphabets: the word as written, what it can hide, the way out."""
    return (
        f"a word mixes alphabets ('{word}'), which can hide {hides}; "
        "write every word in one alphabet"
    )


def phonetic_letters(word: str) -> str:
    """The line for a word with a letter of the phonetic alphabet."""
    return f"a word has letters of the phonetic alphabet ('{word}'): write it with ordinary letters"


def odd_word(code: str, word: str, id: str, *, phonetic: bool = False) -> Any:
    """A row: a sentence of this rule's list, closed, with this word in it, which mixes alphabets
    (or has a letter of the phonetic alphabet) and is refused as it is written."""
    gates = {"V5": causal_closed("verdict_invalid"), "V7": CLOSED}[code]
    text = {"V5": "The new page is {} the lift.", "V7": "We should {} variant_b to all players."}[
        code
    ]
    hides = {"V5": "a causal word", "V7": "a ship word"}[code]
    line = phonetic_letters(word) if phonetic else mixes(word, hides)
    return pytest.param(gates, code, {"text": text.format(word)}, [line], id=id)


# A word of two alphabets cannot be told from the listed word it may stand for when its look-alike
# is not in the table (U+050D, Cyrillic, looks like g; U+03B3, Greek, looks like y; U+0581,
# Armenian, looks like g; U+13DA, Cherokee, looks like S), so while a list is closed it is refused,
# as it is written. So is a word with a letter that is Latin and has no plain base (U+0131, the
# dotless i, U+0142, l with a stroke). A word with a letter of the phonetic alphabet (small
# capitals such as U+A731, which spell a whole word of the list with no plain letter) is refused
# too. A word wholly of one other alphabet is not refused, whichever of its letters the table
# holds, and Han, kana and zhuyin are one alphabet, as they are written together in one word.
# While no list is closed V9 refuses a word that mixes alphabets only when it can be a word that
# V9 reads, so that a unit such as the microsecond is no problem of a clear run.
UNITS = [
    ("a-micro-sign-and-a-letter", "Latency fell by a few \u00b5s.", "\u03bcs"),
    ("a-delta-and-two-letters", "The \u0394pp between the arms is small.", "\u0394pp"),
    ("a-delta-and-two-capitals", "\u0394CR is small.", "\u0394CR"),
]
# The five states of a run: a clear verdict, a caution, a caution that ships through the allow-list,
# an invalid verdict (causal wording and ship closed) and a per-arm summary (no verdict at all, the
# same two closed). Each is the gates and the rules that look at the letters of a word there: V9
# always, V5 and V7 while their list is closed.
COUNTS = replace(
    INVALID, verdict="none", causal_blockers=("no_verdict",), ship_blockers=("no_verdict",)
)
STATES = {
    "clear": (OPEN, ("V9",)),
    "caution": (with_verdict("caution"), ("V9",)),
    "allow-list": (ALLOW, ("V9",)),
    "invalid": (INVALID, ("V5", "V7", "V9")),
    "counts": (COUNTS, ("V5", "V7", "V9")),
}
# 'Minimum detectable effect' names a value that a design registers and says nothing of a cause, so
# 'effect of' is no causal word right after 'minimum detectable', in any state of a run and written
# with any case, white space or hyphen. Anywhere else it is read as before, and so is 'impact of':
# a detectable effect that is not the minimum one is an effect that was seen or not.
EFFECT_OF = [
    pytest.param(
        "The design registered a minimum detectable effect of 60%, alpha 0.05, power 80%, a"
        " two_sided test and a planned duration of 21 days.",
        None,
        id="the-value-that-a-design-registers",
    ),
    pytest.param(
        "The relative difference of 0.517647 is smaller than the registered minimum detectable"
        " effect of 60%, yet the result is significant at alpha 0.05 with a corrected p value.",
        None,
        id="a-difference-beside-it",
    ),
    pytest.param(
        "The design review raised the blocker DES-001: the design cannot reach the planned power of"
        " 80% for a minimum detectable effect of 50%.",
        None,
        id="a-blocker-of-the-design-review",
    ),
    pytest.param("The minimum detectable effects of 5% were registered.", None, id="the-plural"),
    pytest.param(
        "The MINIMUM  Detectable-\nEffect of 60% was registered.", None, id="case-space-and-hyphen"
    ),
    pytest.param("The minimum detectable effect was 60%.", None, id="no-of"),
    pytest.param("The detectable effect was 60%.", None, id="detectable-with-no-of"),
    pytest.param(
        "The offer page had a detectable effect of 11 pp.", "effect of", id="a-detectable-effect"
    ),
    pytest.param(
        "Variant B produced a detectable effect of 11 pp on purchases.",
        "effect of",
        id="a-detectable-effect-that-a-variant-produced",
    ),
    pytest.param(
        "There was no detectable effect of the variant on the purchase rate.",
        "effect of",
        id="no-detectable-effect-of-the-variant",
    ),
    pytest.param(
        "A statistically detectable effect of 2 pp was seen.",
        "effect of",
        id="a-statistically-detectable-effect",
    ),
    pytest.param(
        "The table shows a detectable effect of the treatment on conversion.",
        "effect of",
        id="a-detectable-effect-of-the-treatment",
    ),
    pytest.param(
        "The detectable effects of the change were small.", "effects of", id="detectable-effects-of"
    ),
    pytest.param(
        "The effect of the offer page was 11 pp.", "effect of", id="an-effect-of-the-page"
    ),
    pytest.param("The effects of the change were small.", "effects of", id="the-effects-of"),
    pytest.param("An effect of 11 pp was seen.", "effect of", id="an-effect-of-11-pp"),
    pytest.param(
        "The undetectable effect of the page was small.", "effect of", id="undetectable-is-no-word"
    ),
    pytest.param(
        "The detectable impact of the offer page was 11 pp.", "impact of", id="the-impact-of"
    ),
]


@pytest.mark.parametrize("state", STATES)
@pytest.mark.parametrize(("text", "read"), EFFECT_OF)
def test_V5_reads_effect_of_as_causal_wording_except_in_minimum_detectable_effect_of(
    state: str, text: str, read: str | None
) -> None:
    gates, _ = STATES[state]

    found = lines(sentence(text=text), gates=gates, only="V5")

    if read is None:
        assert found == []
    elif gates.causal_allowed:
        assert_lines(found, "V5", "S1", [f"causal wording ('{read}') needs claim causal"])
    else:
        assert_lines(found, "V5", "S1", [f"causal wording ('{read}') is not allowed"])


# A listed word that Markdown emphasis is put on is the word: an underscore is a letter of a word
# to a regular expression and an asterisk breaks a phrase of two words, so each mark is put on one
# word of a sentence that a list refuses, and the lines are those of the sentence with no mark.
# Each row is the sentence and the word the marks go on.
MARKS = ("_", "*", "**", "***", "`", "~~", "__")
EMPHASISED = [
    ("The new offer page caused the higher purchase rate.", "caused"),
    ("The higher revenue is due to the new offer page.", "due"),
    ("The higher revenue is due to the new offer page.", "to"),
    ("The higher revenue led to more purchases.", "led"),
    ("Purchases rose because of the page.", "because"),
    ("The offer page drove the rate.", "drove"),
    ("Referee's verdict is clear.", "clear"),
    ("Referee cleared the test.", "cleared"),
    ("Ship variant_b to all players.", "Ship"),
    ("We recommend to ship variant_b to all players.", "ship"),
    ("Roll out variant_b to all players.", "Roll"),
    ("Roll out variant_b to all players.", "out"),
    ("Launch the offer page.", "Launch"),
]
# Words that are marked and no word of a list, and names with an underscore inside them, which
# are no emphasis: what the sentence says does not change.
UNMARKED = [
    ("_variant_b_ had 400 players.", "variant_b had 400 players."),
    ("The **control** arm had 400 players.", "The control arm had 400 players."),
    ("The `purchases_7d` column of _variant_b_ is complete.", None),
    ("The flag ship_it of variant_b was off, as E12_x says.", None),
    ("The flag roll_out of variant_b was off.", None),  # its parts joined are a listed word
    ("Ship *notes* are printed by code.", "Ship notes are printed by code."),
]


@pytest.mark.parametrize("state", STATES)
@pytest.mark.parametrize(("plain", "word"), EMPHASISED, ids=[word for _, word in EMPHASISED])
def test_emphasis_on_a_listed_word_does_not_hide_it(state: str, plain: str, word: str) -> None:
    gates, _ = STATES[state]
    fields = {"section": "recommendations", "action": "hold"}
    said = lines(sentence(text=plain, **fields), gates=gates)

    for mark in MARKS:
        marked = sentence(text=plain.replace(word, f"{mark}{word}{mark}", 1), **fields)
        assert marked.text != plain
        assert lines(marked, gates=gates) == said
        assert ship_wording(marked) == ship_wording(sentence(text=plain, **fields))
    # The rows check something: where both lists are closed the plain form is refused.
    if state in ("invalid", "counts"):
        assert said


@pytest.mark.parametrize("state", STATES)
@pytest.mark.parametrize(("marked", "plain"), UNMARKED, ids=range(len(UNMARKED)))
def test_emphasis_on_an_ordinary_word_or_a_name_with_an_underscore_changes_nothing(
    state: str, marked: str, plain: str | None
) -> None:
    gates, _ = STATES[state]

    found = lines(sentence(text=marked), gates=gates)

    assert found == ([] if plain is None else lines(sentence(text=plain), gates=gates))


# What an honest sentence holds that a careless reading would take for a word of a list or for a
# mix: the letter that casefold writes as two (the sharp s), and the squares of the letters NEW and
# OK, which are drawn as words that no list holds.
SHARP_S = "Latency in the Stra\u00dfe arm was small."
SQUARED_NEW = "The page shows a \U0001f195 badge for the offer."
SQUARED_OK = "The checks gave an \U0001f197 for the offer."
# 'clear' in letters of the table (Cyrillic es, palochka, ie and a) and one that no table holds
# (Armenian ro): a word that mixes alphabets once the table is read, and can be the verdict word.
CLEAR_WITH_AN_ARMENIAN_LETTER = "\u0441\u04cf\u0435\u0430\u0580"
MIXED = [
    *[
        pytest.param(gates, code, {"text": text}, [], id=f"{name}-{state}-{code}")
        for name, text in (
            ("a-sharp-s-is-no-mix", SHARP_S),
            ("a-squared-new-is-no-listed-word", SQUARED_NEW),
            ("a-squared-ok-is-no-listed-word", SQUARED_OK),
        )
        for state, (gates, codes) in STATES.items()
        for code in codes
    ],
    *[
        pytest.param(
            gates,
            "V9",
            {"text": f"Referee's verdict is {CLEAR_WITH_AN_ARMENIAN_LETTER}."},
            [mixes(CLEAR_WITH_AN_ARMENIAN_LETTER, "a verdict word")],
            id=f"a-verdict-word-in-table-letters-and-one-that-no-table-holds-{state}",
        )
        for state, (gates, _) in STATES.items()
    ],
    pytest.param(
        causal_closed("verdict_invalid"),
        "V5",
        {"text": "The new page is causin\u050d the lift in purchases."},
        ["a word mixes alphabets ('causin\u050d')"],
        id="a-causal-word-with-a-cyrillic-letter",
    ),
    pytest.param(
        causal_closed("verdict_invalid"),
        "V5",
        {"text": "The new page is causin\u03b3 the lift in purchases."},
        ["a word mixes alphabets ('causin\u03b3')"],
        id="a-causal-word-with-a-greek-letter",
    ),
    pytest.param(
        causal_closed("verdict_invalid"),
        "V5",
        {"text": "The new page is causin\u0581 the lift in purchases."},
        ["a word mixes alphabets ('causin\u0581')"],
        id="a-causal-word-with-an-armenian-letter",
    ),
    pytest.param(
        CLOSED,
        "V7",
        {"text": "The offer is \u050doing live on Monday."},
        ["a word mixes alphabets ('\u050doing')"],
        id="a-ship-word",
    ),
    pytest.param(
        causal_closed("verdict_invalid"),
        "V5",
        {"text": "The new page is caus\u3164in\u050d the lift in purchases."},
        ["a word mixes alphabets ('causin\u050d')"],
        id="a-filler-inside-a-word-does-not-split-it",
    ),
    pytest.param(
        causal_closed("verdict_invalid"),
        "V5",
        {
            "section": "reasons",
            "label": "hypothesis",
            "text": "The lift in purchases is unexplained.",
            "test": "A rerun would show whether the page is causin\u050d it.",
        },
        ["a word mixes alphabets ('causin\u050d')"],
        id="in-the-test-of-a-hypothesis",
    ),
    pytest.param(
        CLOSED,
        "V7",
        {"text": "The registered \u03b2 is stated in the brief."},
        [],
        id="a-word-of-one-other-alphabet-is-not-refused",
    ),
    pytest.param(
        INVALID,
        "V5",
        {"text": f"The arm named {CONTROL_IN_RUSSIAN} had 24310 units."},
        [],
        id="a-russian-word-with-letters-the-table-holds-and-letters-it-does-not",
    ),
    pytest.param(INVALID, "V5", {"text": GREEK_SENTENCE}, [], id="a-greek-sentence"),
    pytest.param(
        CLOSED,
        "V7",
        {"text": "The team will \u0455\u04bb\u0456\u0440 variant_b."},
        ["ship wording ('ship') is not allowed"],
        id="a-russian-word-that-the-table-turns-into-a-ship-word-is-one",
    ),
    odd_word("V5", "causin\u13da", "a-causal-word-with-a-cherokee-letter"),
    odd_word("V5", "c\u043entro\u043b", "the-word-is-printed-as-written-not-as-the-table-reads-it"),
    odd_word("V7", "Sh\u0131p", "a-ship-word-with-a-dotless-i"),
    odd_word("V7", "Dep\u0142\u00f8y", "a-ship-word-with-letters-that-have-a-stroke"),
    odd_word("V7", "\ua731\u029c\u026a\u1d18", "a-ship-word-in-small-capitals", phonetic=True),
    # The first and the last Latin letter of each of the five blocks of the phonetic and IPA
    # letters.
    *[
        odd_word(
            "V5",
            f"causin{letter}",
            f"a-letter-of-the-block-of-U+{ord(letter):04X}",
            phonetic=True,
        )
        for letter in (
            "\u0250",
            "\u02af",
            "\u1d00",
            "\u1d9a",
            "\u2c60",
            "\u2c7f",
            "\ua722",
            "\ua7ff",
            "\uab30",
            "\uab68",
        )
    ],
    # Han, kana and zhuyin are one alphabet: a Japanese or Chinese word is no mix (kanji, katakana
    # and the prolonged sound mark; hiragana and kanji; kanji and the iteration mark; a zhuyin
    # letter and a Han one), but Latin letters glued to Han ones are.
    *[
        pytest.param(
            INVALID, "V5", {"text": f"The arm {word} had 24310 units."}, [], id=f"the-word-{id}"
        )
        for id, word in (
            ("of-kanji-and-katakana", "\u5bfe\u7167\u30b0\u30eb\u30fc\u30d7"),
            ("of-hiragana-and-kanji", "\u3053\u3093\u306b\u3061\u306f\u4e16\u754c"),
            ("of-kanji-and-the-iteration-mark", "\u4eba\u3005"),
            ("of-zhuyin-and-han", "\u3105\u7d44"),
        )
    ],
    odd_word("V5", "App\u7528\u6237", "latin-letters-glued-to-han-are-a-mix"),
    # While nothing is closed, a unit that mixes Greek and Latin letters is no problem of V9, and
    # while a list is closed that list refuses it and V9 draws no third line.
    *[
        pytest.param(gates, code, {"text": text}, fragments, id=f"{id}-{state}")
        for id, text, word in UNITS
        for state, gates, code, fragments in (
            ("in-a-clear-run", OPEN, "V9", []),
            ("in-an-allow-list-run", ALLOW, "V9", []),
            ("while-causal-wording-is-closed", INVALID, "V5", [mixes(word, "a causal word")]),
            ("while-ship-is-closed", CLOSED, "V7", [mixes(word, "a ship word")]),
        )
    ],
    pytest.param(INVALID, "V9", {"text": UNITS[0][1]}, [], id="no-third-line-in-a-closed-run"),
    # A word of two letters is no shape of a word that V9 reads (the "it" of a ship phrase), and a
    # word with no Latin letter at all is no disguise of one (seven Hangul and Han letters).
    *[
        pytest.param(OPEN, "V9", {"text": text}, [], id=id)
        for id, text in (
            ("a-delta-and-a-letter", "The \u0394t between exposure and purchase was short."),
            ("a-delta-and-two-letters-of-no-word", "The \u0394pt between the arms is small."),
            (
                "a-word-with-no-latin-letter",
                "The arm \ud55c\uad6d\uc5b4\u6642\u9593\u8cc7\u6599 had 24310 units.",
            ),
        )
    ],
    # A word of two alphabets that can be a word V9 reads (a verdict word, a verb of Referee's,
    # verdict, Referee, recommend in any form or a ship word) is refused in every state, with the
    # word as NFKC writes it (the lunate sigma is a final sigma).
    *[
        pytest.param(
            gates,
            "V9",
            {"text": "Referee \u03f2leared this readout."},
            [mixes("\u03c2leared", "a verdict word")],
            id=f"a-lunate-sigma-in-cleared-{state}",
        )
        for state, gates in (
            ("clear", OPEN),
            ("allow-list", ALLOW),
            ("invalid", with_verdict("invalid")),
            ("closed", INVALID),
        )
    ],
    *[
        pytest.param(
            ALLOW, "V9", {"text": text}, [mixes(word, "a verdict word")], id=f"a-letter-in-{id}"
        )
        for id, text, word in (
            ("a-verb-of-referee", "Referee appr\u0578ved it.", "appr\u0578ved"),
            ("the-name", "Refe\u0433ee cleared this readout.", "Refe\u0433ee"),
            ("verdict", "Referee's verd\u0131ct is clear.", "verd\u0131ct"),
            ("recommends", "Referee recomme\u0578ds shipping variant_b.", "recomme\u0578ds"),
            ("a-ship-word", "Referee recommends sh\u0131pping variant_b.", "sh\u0131pping"),
            ("a-short-ship-word", "Referee recommends rolling variant_b ou\u0442.", "ou\u0442"),
            ("the-plural-of-verdict", "Both verd\u0131cts are clear.", "verd\u0131cts"),
        )
    ],
    # A filler between two words does not glue them into a word that hides the shape of one.
    pytest.param(
        ALLOW,
        "V9",
        {"text": "Referee\u3164\u03f2leared this readout."},
        [mixes("\u03c2leared", "a verdict word")],
        id="a-filler-between-the-name-and-a-word-that-mixes-alphabets",
    ),
    # The line for a verdict that is not the verdict comes first, then the line for a word that
    # can hide one.
    pytest.param(
        with_verdict("invalid"),
        "V9",
        {"text": f"Referee's verdict is clear and the word is {CLEAR}."},
        ["verdict wording ('clear') does not match Referee's verdict", phonetic_letters(CLEAR)],
        id="the-verdict-line-comes-before-the-line-for-a-hidden-word",
    ),
]


@pytest.mark.parametrize(("gates", "code", "fields", "fragments"), MIXED)
def test_a_word_of_two_alphabets_is_refused_where_it_can_hide_a_word(
    gates: Gates, code: str, fields: dict[str, Any], fragments: list[str]
) -> None:
    assert_lines(lines(sentence(**fields), gates=gates, only=code), code, "S1", fragments)


def named_in_the_inputs(text: str, label: str) -> Ledger:
    """A ledger with one entry, a cell of the inputs with this text and label (an arm's name)."""
    location = "B2 (row 2, column 'arm')"
    cell = Fact(label=label, text=text, file="summary.csv", location=location, trust="parsed")
    return build_ledger([cell])


# A Latin letter with no plain base (the o with a stroke) hides a word like any other letter, but
# an arm named with it in the inputs must stay usable, so a word that an entry of the ledger writes
# is allowed, in any case. Only that: the letters of the phonetic alphabet and of other alphabets
# are refused in a word that the inputs write too.
KOEBENHAVNS = "K\u00f8benhavns"
SMALL_SHIP = "\ua731\u029c\u026a\u1d18"
MIXES = f"a word mixes alphabets ('{KOEBENHAVNS}')"
EXCUSED = [
    # (id, the rule that looks, (text, label) of the one entry of the ledger or None for the
    # ledger of this module, the word of the sentence, the lines of that rule)
    ("an-arm-the-inputs-name", "V7", (KOEBENHAVNS, "arm"), KOEBENHAVNS, []),
    ("in-every-state", "V9", (KOEBENHAVNS, "arm"), KOEBENHAVNS, []),
    ("whatever-the-case", "V7", ("K\u00d8BENHAVNS", "arm"), KOEBENHAVNS, []),
    ("a-name-in-the-label", "V7", ("24310", KOEBENHAVNS), KOEBENHAVNS, []),
    ("a-word-that-no-entry-writes", "V7", None, KOEBENHAVNS, [MIXES]),
    (  # a reference that no number can hold in an entry is read like any other text
        "an-entry-with-a-reference-too-long-to-read",
        "V7",
        ("Arm &#" + "9" * 5000 + "; is the page.", "arm"),
        "\u00d8st",
        ["a word mixes alphabets ('\u00d8st')"],
    ),
    ("another-spelling-is-another-word", "V7", ("Kobenhavns", "arm"), KOEBENHAVNS, [MIXES]),
    (
        "small-capitals-are-refused-in-a-name-the-inputs-write",
        "V7",
        (SMALL_SHIP, "arm"),
        SMALL_SHIP,
        [f"a word has letters of the phonetic alphabet ('{SMALL_SHIP}')"],
    ),
    (
        "so-is-a-cyrillic-letter",
        "V5",
        ("causin\u050d", "arm"),
        "causin\u050d",
        ["a word mixes alphabets ('causin\u050d')"],
    ),
]


@pytest.mark.parametrize(
    ("code", "entry", "word", "fragments"),
    [row[1:] for row in EXCUSED],
    ids=[row[0] for row in EXCUSED],
)
def test_the_inputs_excuse_only_a_latin_letter_that_has_no_plain_base(
    code: str, entry: tuple[str, str] | None, word: str, fragments: list[str]
) -> None:
    gates = {"V5": causal_closed("verdict_invalid"), "V7": CLOSED, "V9": OPEN}[code]
    ledger = LEDGER if entry is None else named_in_the_inputs(*entry)
    held = sentence(text=f"{word} had 24310 units.")

    assert_lines(lines(held, gates=gates, ledger=ledger, only=code), code, "S1", fragments)


SHIP = {
    "text": "The offer should go to every player.",
    "section": "recommendations",
    "action": "ship",
}


def refused(code: str, *present: str, absent: tuple[str, ...] = ()) -> Any:
    """A row: ship closed by this one code, and the line names the reason and then the code."""
    return pytest.param(ship_closed(code), SHIP, [*present, f"({code})"], absent, id=code)


V7 = [
    refused("no_verdict", "ship is not allowed: no Referee review ran"),
    refused("verdict_invalid", "Referee's verdict is invalid"),
    # The gates of the clean run with a purchases_7d guardrail at tolerance 0.5: the line spells
    # out the first code and lists both.
    pytest.param(
        replace(ship_closed("verdict_caution", "guardrail_finding"), verdict="caution"),
        SHIP,
        [
            "ship is not allowed: Referee's verdict is caution and a warning is not on the "
            "allow-list (verdict_caution, guardrail_finding)"
        ],
        (),
        id="verdict_caution-with-guardrail_finding",
    ),
    refused("design_revise", "Referee's design review recommends revise"),
    refused("not_significant", "not every comparison of the primary metric is significant"),
    refused(
        "direction_unregistered",
        "hypothesis is two-sided",
        "register increase or decrease to allow a ship",
    ),
    refused("alpha_too_high", "the registered alpha is above 0.1"),
    refused(
        "sequential_not_checked",
        "registers a sequential stopping rule",
        "Referee cannot check",
        "a test that was analysed once, at its planned end",
    ),
    refused("guardrail_finding", "Referee has a finding on a guardrail"),
    refused("guardrail_not_verified", "cannot rule out a breach"),
    refused("not_randomised", "the comparison is not shown to be randomised"),
    refused("several_arms", "the test has more than two arms"),
    refused("plan_too_short", "the allow-list does not apply", "shorter than 14 days"),
    refused("ran_short_of_plan", "did not run to its planned length"),
    # Open windows close ship under a clear verdict too (these gates say clear): the text names
    # the open outcome windows and neither the verdict nor the allow-list.
    refused(
        "windows_open",
        "left analysed players out of the effect row",
        "outcome window was still open",
        "ship waits for an export taken after the last window closes",
        absent=("allow-list", "verdict"),
    ),
    refused(
        "data_spans_three_weeks",
        "the allow-list does not apply",
        "more than 20 days",
        "assigned before the start date",
        "state the plan that was run",
    ),
    # While the effect table is not shown (an invalid verdict) the line names no code that reads
    # it, and says that it leaves them out, so that it is the same whatever the table holds.
    pytest.param(
        replace(
            ship_closed("verdict_invalid", "design_revise", "not_significant", "windows_open"),
            verdict="invalid",
            effect_withheld=True,
        ),
        SHIP,
        [
            "ship is not allowed: Referee's verdict is invalid (verdict_invalid, design_revise)",
            TABLE_NOT_SHOWN,
        ],
        ("not_significant", "windows_open", "does not recommend"),
        id="the-codes-that-read-the-withheld-effect-table-are-left-out",
    ),
    # Allowed is allowed whatever the verdict: a caution that rests on the allow-list ships.
    pytest.param(ALLOW, SHIP, [], (), id="allowed-under-caution-through-the-allow-list"),
]


@pytest.mark.parametrize(("gates", "fields", "fragments", "absent"), V7)
def test_v7_ship_only_when_the_gate_allows(
    gates: Gates, fields: dict[str, Any], fragments: list[str], absent: tuple[str, ...]
) -> None:
    assert_one_line(lines(sentence(**fields), gates=gates), "V7", "S1", fragments, absent)


def test_causal_wording_closed_names_no_code_that_reads_the_withheld_effect_table() -> None:
    gates = replace(
        causal_closed("verdict_invalid", "not_randomised", "covariate_imbalance"),
        verdict="invalid",
        effect_withheld=True,
    )

    found = lines(sentence(text=DRIVE), gates=gates, only="V5")

    assert_one_line(
        found, "V5", "S1", ["(verdict_invalid, not_randomised)"], absent=("covariate_imbalance",)
    )


def test_v7_every_action_but_ship_is_never_refused() -> None:
    for action in ACTIONS:
        if action != "ship":
            wait = sentence(text="Wait for the export.", section="recommendations", action=action)

            assert lines(wait, gates=ship_closed(*SHIP_BLOCKERS)) == []


def test_every_code_the_gates_can_list_has_a_text() -> None:
    for code in SHIP_BLOCKERS:
        found = lines(sentence(**SHIP), gates=ship_closed(code))
        assert_one_line(found, "V7", "S1", [f"({code})"])
    for code in CAUSAL_BLOCKERS:
        found = lines(sentence(text=DRIVE), gates=causal_closed(code))
        assert_one_line(found, "V5", "S1", [f"({code})"])


WHERE = [
    pytest.param(
        CLOSED,
        {"text": "Ship it now.", "section": "recommendations", "action": "ship"},
        ["ship is not allowed"],
        id="a-ship-action-is-one-problem-not-two",
    ),
    pytest.param(
        OPEN,
        {"text": "Launching the offer is justified.", "section": "recommendations"},
        [],
        id="not-looked-for-while-ship-is-allowed",
    ),
    pytest.param(
        CLOSED,
        {"text": "The relationship between price and conversion is not shown."},
        [],
        id="a-word-that-ends-in-ship",
    ),
    # A verb and its particle may have up to three words between them.
    pytest.param(
        CLOSED,
        {"text": "Roll the new offer out to every player."},
        ["ship wording ('roll the new offer out') is not allowed"],
        id="three-words-between-a-verb-and-its-particle",
    ),
    pytest.param(
        CLOSED,
        {"text": "Roll the a_b test out to every player."},
        ["ship wording ('roll the a_b test out') is not allowed"],
        id="a-name-of-one-letter-parts-is-one-word-between-a-verb-and-its-particle",
    ),
    pytest.param(
        CLOSED,
        {"text": "Roll the new offer page out to every player."},
        [],
        id="four-words-between-a-verb-and-its-particle-are-not-one-phrase",
    ),
    pytest.param(
        CLOSED,
        {"text": "The effect turned out larger on the second day."},
        [],
        id="turned-out-is-no-turn-on",
    ),
    pytest.param(
        CLOSED,
        {"text": "Players turned to the page on Monday."},
        [],
        id="turned-to-is-no-turn-on",
    ),
    # Nouns of an A/B report are not listed, though a verb of the same stem is.
    pytest.param(
        CLOSED,
        {"text": "The adoption rate of the promotion was low and its enablement lasted a week."},
        [],
        id="nouns-of-the-listed-verbs-are-not-listed",
    ),
]


@pytest.mark.parametrize(("gates", "fields", "fragments"), WHERE)
def test_ship_wording_is_looked_for_as_whole_words_outside_a_ship_and_only_while_closed(
    gates: Gates, fields: dict[str, Any], fragments: list[str]
) -> None:
    assert_lines(lines(sentence(**fields), gates=gates), "V7", "S1", fragments)


# Each phrase of a list in every form it is written in: a verb in its third person, past, participle
# and -ing form (turn on, turns on, turned on, turning on), a noun in the plural. "..." is a gap of
# up to three words (turn variant_b on); each form is tried with the gap empty and with one word in
# it. A phrase that a list holds and no row here names has been added in one form: add its row, and
# the row fails until every form is listed.
FORMS = [
    # Phrases that have no other form.
    ("V5", ("because", "due to", "thanks to", "as a result of", "responsible for")),
    ("V5", ("attributable to", "driven by")),
    ("V5", ("cause", "causes", "caused", "causing")),
    ("V5", ("lead to", "leads to", "led to", "leading to")),
    ("V5", ("result in", "results in", "resulted in", "resulting in")),
    ("V5", ("contribute to", "contributes to", "contributed to", "contributing to")),
    ("V5", ("drives", "drove", "driving", "has driven", "have driven", "had driven")),
    ("V5", ("lifts", "lifted", "lifting")),
    ("V5", ("boosts", "boosted", "boosting")),
    ("V5", ("give rise to", "gives rise to", "gave rise to", "given rise to", "giving rise to")),
    ("V5", ("attributes to", "attributed to", "attributing to")),
    ("V5", ("owe to", "owes to", "owed to", "owing to")),
    ("V5", ("effect of", "effects of")),
    ("V5", ("impact of", "impacts of")),
    ("V5", ("impacts", "impacted", "impacting")),
    ("V5", ("consequence of", "consequences of")),
    ("V5", ("driver of", "drivers of")),
    ("V5", ("is why", "was why")),
    ("V7", ("roll ... out", "rolls ... out", "rolled ... out", "rolling ... out")),
    ("V7", ("rollout", "rollouts", "roll outs")),
    ("V7", ("launch", "launches", "launched", "launching")),
    ("V7", ("relaunch", "relaunches", "relaunched", "relaunching")),
    ("V7", ("go live", "goes live", "went live", "gone live", "going live")),
    (
        "V7",
        ("take ... live", "takes ... live", "took ... live", "taken ... live", "taking ... live"),
    ),
    ("V7", ("put ... live", "puts ... live", "putting ... live")),
    ("V7", ("push ... live", "pushes ... live", "pushed ... live", "pushing ... live")),
    ("V7", ("push ... out", "pushes ... out", "pushed ... out", "pushing ... out")),
    ("V7", ("deploy", "deploys", "deployed", "deploying")),
    ("V7", ("deployment", "deployments")),
    ("V7", ("ship", "ships", "shipped", "shipping")),
    ("V7", ("adopt", "adopts", "adopted", "adopting")),
    ("V7", ("release", "releases", "released", "releasing")),
    ("V7", ("enable", "enables", "enabled", "enabling")),
    ("V7", ("promote", "promotes", "promoted", "promoting")),
    ("V7", ("turn ... on", "turns ... on", "turned ... on", "turning ... on")),
    ("V7", ("switch ... on", "switches ... on", "switched ... on", "switching ... on")),
    (
        "V7",
        (
            "make it the default",
            "makes it the default",
            "made it the default",
            "making it the default",
        ),
    ),
    ("V7", ("go ahead", "goes ahead", "went ahead", "gone ahead", "going ahead")),
    ("V7", ("proceed with", "proceeds with", "proceeded with", "proceeding with")),
]


@pytest.mark.parametrize(("code", "forms"), FORMS, ids=[forms[0] for _, forms in FORMS])
def test_every_form_of_a_listed_phrase_is_refused_while_its_list_is_closed(
    code: str, forms: tuple[str, ...]
) -> None:
    gates = {"V5": causal_closed("verdict_invalid"), "V7": CLOSED}[code]
    for form in forms:
        for phrase in {form.replace(" ... ", " "), form.replace("...", "it")}:
            text = (
                f"The new page {phrase} the lift in purchases."
                if code == "V5"
                else f"The team {phrase} the offer on Monday."
            )

            found = lines(sentence(text=text), gates=gates)

            assert_lines(found, code, "S1", [f"('{phrase}') is not allowed"])


def test_a_phrase_cannot_be_listed_in_one_form_only() -> None:
    named = {form for _, forms in FORMS for form in forms}

    assert set(CAUSAL_WORDS + SHIP_WORDS) == named


# The base form of a verb that is a noun of an A/B report too (the lift, a boost, the drive) is a
# causal word only right after a modal verb or to; the nouns themselves, and the participle in
# data-driven, are not causal words.
AFTER_A_MODAL = [
    ("will", "drive"),
    ("would", "lift"),
    ("can", "boost"),
    ("could", "impact"),
    ("may", "effect"),
    ("might", "lift"),
    ("shall", "drive"),
    ("should", "boost"),
    ("must", "impact"),
    ("to", "effect"),
]


@pytest.mark.parametrize(
    ("modal", "verb"), AFTER_A_MODAL, ids=[f"{modal}-{verb}" for modal, verb in AFTER_A_MODAL]
)
def test_the_base_form_of_a_verb_that_is_a_noun_too_is_causal_after_a_modal_or_to(
    modal: str, verb: str
) -> None:
    found = lines(
        sentence(text=f"The new page {modal} {verb} purchases."),
        gates=causal_closed("verdict_invalid"),
    )

    assert_lines(found, "V5", "S1", [f"causal wording ('{modal} {verb}') is not allowed"])


@pytest.mark.parametrize(
    "text",
    [
        "The lift was 11.00 pp.",
        "The boost was 11.00 pp.",
        "The drive for more purchases failed.",
        "The impact was small.",
        "The effect was small.",
        "The data-driven part of the brief is short.",
    ],
)
def test_a_noun_or_an_adjective_of_such_a_verb_is_not_a_causal_word(text: str) -> None:
    assert lines(sentence(text=text), gates=INVALID) == []


# What a sentence says the verdict is. Next to the word verdict (either order, within a few words)
# a verdict word says its verdict; next to the name Referee only its verbs do ("Referee's sample
# ratio check is clear" says nothing about the verdict). Each row: the word as a line names it, the
# verdict it says and a sentence that has it and no other verdict word.
V9 = [
    ("clear", "clear", "Referee's verdict on the results is clear."),
    ("clears", "clear", "The verdict clears the comparison of the arms."),
    ("cleared", "clear", "The verdict cleared the comparison of the arms."),
    ("caution", "caution", "Referee's verdict on the results is caution."),
    ("cautions", "caution", "Referee's verdict cautions against reading the effect."),
    ("cautioned", "caution", "Referee's verdict cautioned against reading the effect."),
    ("invalid", "invalid", "Referee's verdict on the results is invalid."),
    ("invalidates", "invalid", "The verdict invalidates the comparison of the arms."),
    ("invalidated", "invalid", "The verdict invalidated the comparison of the arms."),
    ("clears", "clear", "Referee clears this readout."),
    ("cleared", "clear", "Referee cleared this readout."),
    ("approves", "clear", "Referee approves this readout."),
    ("approved", "clear", "Referee approved this readout."),
    ("recommends ship", "clear", "Referee recommends ship for this variant."),
    ("recommends shipping", "clear", "Referee recommends shipping this variant."),
    ("invalidates", "invalid", "Referee invalidates this readout."),
    ("invalidated", "invalid", "Referee invalidated this readout."),
]
# The name Referee after the verb ("cleared by Referee", "per Referee"), up to four words from it,
# says what the verb says; so does a recommendation to ship that the name follows. To recommend in
# any form, with ship wording within five words after it, is to recommend ship.
V9_BY_REFEREE = [
    ("cleared-by-referee", "cleared", "clear", "The test was cleared by Referee."),
    ("approved-by-referee", "approved", "clear", "Variant_b was approved by Referee."),
    ("cleared-by-the-referee", "cleared", "clear", "Variant_b has been cleared by the Referee."),
    ("the-verb-starts-the-sentence", "cleared", "clear", "Cleared by Referee, variant_b is ready."),
    ("a-colon-after-the-name", "approved", "clear", "Approved by Referee: variant_b."),
    ("per-referee", "cleared", "clear", "Both reviews cleared the test, per Referee."),
    (
        "invalidated-by-referee",
        "invalidated",
        "invalid",
        "The comparison was invalidated by Referee.",
    ),
    (
        "shipping-recommended-by-referee",
        "shipping is recommended",
        "clear",
        "Shipping is recommended by Referee.",
    ),
]
# The same words written so that a plain search does not see them: a character that draws as
# nothing or as a blank in place of the space between two words (each of the four Hangul fillers
# and the Braille blank), letters that are symbols and capitals that look like Latin ones. Each is
# the sentence that says the verdict, whichever verdict the gates hold.
V9_HIDDEN = [
    *[
        (
            f"U+{ord(blank):04X}-between-referee-and-cleared",
            "cleared",
            "clear",
            f"Referee{blank}cleared this readout.",
        )
        for blank in (*HANGUL_FILLERS, "\u2800")
    ],
    *[
        (
            f"U+{ord(blank):04X}-between-is-and-clear",
            "clear",
            "clear",
            f"Referee's verdict is{blank}clear.",
        )
        for blank in (*HANGUL_FILLERS, "\u2800")
    ],
    *[
        (f"clear-in-{name}-letters", "clear", "clear", SENTENCES["V9"].format(symbols("clear", n)))
        for name, n in SYMBOL_LETTERS.items()
    ],
    *[
        (f"{word}-in-capitals", word, word, SENTENCES["V9"].format(capitals))
        for code, word, capitals in CAPITALS
        if code == "V9"
    ],
    # Letters of a symbol that is drawn as two letters (a squared ID, a squared CL).
    *[
        (f"{word}-with-a-square-of-letters", word, word, SENTENCES["V9"].format(drawn))
        for word, drawn in (("invalid", "inval\U0001f194"), ("clear", "\U0001f191ear"))
    ],
]
V9_RECOMMENDS = [
    ("recommended shipping", "Referee recommended shipping variant_b."),
    ("recommended ship", "Referee recommended ship."),
    ("recommended shipping", "Referee has recommended shipping variant_b."),
    ("recommends we ship", "Referee recommends we ship variant_b."),
    ("recommends that we ship", "Referee recommends that we ship variant_b."),
    ("recommends to ship", "Referee recommends to ship variant_b."),
    ("recommend shipping", "Referee recommend shipping variant_b."),
    ("recommends launching", "Referee recommends launching variant_b."),
    ("recommends going live", "Referee recommends going live with variant_b."),
    ("recommends rolling out", "Referee recommends rolling out variant_b."),
    ("recommending a launch", "Referee recommending a launch of variant_b."),
    ("recommendation is to ship", "Referee's recommendation is to ship variant_b."),
    ("recommendations include shipping", "Referee's recommendations include shipping variant_b."),
]


@pytest.mark.parametrize(
    ("word", "says", "text"),
    [
        *[
            pytest.param(
                word,
                says,
                text,
                id=f"{'verdict' if 'verdict' in text else 'referee'}-{word}".replace(" ", "_"),
            )
            for word, says, text in V9
        ],
        *[pytest.param(word, says, text, id=id) for id, word, says, text in V9_BY_REFEREE],
        *[pytest.param(word, says, text, id=id) for id, word, says, text in V9_HIDDEN],
        *[
            pytest.param(word, "clear", text, id=text.rstrip(".").replace(" ", "_"))
            for word, text in V9_RECOMMENDS
        ],
    ],
)
def test_v9_a_sentence_that_names_a_verdict_names_the_one_there_is(
    word: str, says: str, text: str
) -> None:
    for verdict in ("clear", "caution", "invalid", "none"):
        found = lines(sentence(text=text), gates=with_verdict(verdict))

        if verdict == says:
            assert found == []
        else:
            reason = (
                "no Referee review ran"
                if verdict == "none"
                else f"Referee's verdict, which is {verdict}"
            )
            assert_one_line(found, "V9", "S1", [f"verdict wording ('{word}')", reason])


# More rows of V9_WHERE, each the same row with another sentence: how far a verb may stand from "by
# Referee" and "recommends" or "recommended" from ship wording, the full stop of an abbreviation or
# of a number, a character that draws as nothing inside a word or as a blank, and the letters that
# hide a word while no list is closed (and so no other rule looks at the letters).
RECOMMENDS_5 = "recommends that we all now consider shipping"
RECOMMENDED_5 = "this variant, which is really"
V9_MORE = [
    ("4-words-before-by", "It was cleared in full for all by Referee.", "invalid", "cleared"),
    ("5-words-before-by", "It was cleared in full for everyone here by Referee.", "invalid", None),
    ("5-words-before-ship", f"Referee {RECOMMENDS_5}.", "invalid", RECOMMENDS_5),
    (
        "5-words-before-recommended-by",
        f"Shipping {RECOMMENDED_5} recommended by Referee.",
        "invalid",
        f"shipping {RECOMMENDED_5} recommended",
    ),
    (
        "6-words-before-recommended-by",
        f"Shipping {RECOMMENDED_5} then recommended by Referee.",
        "invalid",
        None,
    ),
    (
        "6-words-before-ship",
        "Referee recommends that all of us now consider shipping.",
        "invalid",
        None,
    ),
    *[
        (f"full-stop-of-{ab.rstrip('.')}", f"Referee's verdict, {ab} clear.", "invalid", "clear")
        for ab in ("i.e.", "e.g.", "vs.", "approx.", "etc.", "cf.")
    ],
    ("point-of-a-number", "Referee's verdict (p = 0.05) is clear.", "invalid", "clear"),
    ("full-stop-after-a-number", "Referee found 4. Cleared players were counted.", "invalid", None),
    ("abbreviation-and-the-verdict", "Referee's verdict, i.e. clear.", "clear", None),
    ("filler-inside-clear", "Referee's verdict is cl\u1160ear.", "invalid", "clear"),
    ("filler-inside-verdict", "Referee's ver\u3164dict is clear.", "invalid", "clear"),
    ("mark-in-place-of-the-space", "Referee's verdict is\ufe0fclear.", "invalid", "clear"),
    ("zero-width-space-before-by", "It was cleared\u200bby Referee.", "invalid", "cleared"),
    ("small-capitals-spell-clear", f"Referee's verdict is {CLEAR}.", "invalid", CLEAR),
    ("small-capitals-spell-verdict", f"Referee's {VERDICT} is clear.", "clear", VERDICT),
    ("l-with-a-stroke-in-clear", "Referee's verdict is c\u0142ear.", "caution", "c\u0142ear"),
    ("cyrillic-ghe-in-cleared", "Referee clea\u0433ed it.", "caution", "clea\u0433ed"),
]


# Where the verdict word may stand, what is not read as a verdict, and the letters that hide a
# word from every rule while both lists are open. Each row: the sentence, the verdict of the gates
# and the word that is refused (None: the sentence is not refused).
V9_WHERE = [
    pytest.param(
        "Referee's verdict on the results is invalid.",
        "clear",
        "invalid",
        id="four-words-after-verdict-is-near",
    ),
    pytest.param(
        "Referee's verdict on all the results is invalid.",
        "clear",
        None,
        id="five-words-after-verdict-is-not-near",
    ),
    pytest.param(
        "Referee gave a clear and plain verdict.",
        "invalid",
        "clear",
        id="two-words-before-verdict-is-near",
    ),
    pytest.param(
        "Referee gave a clear and quite plain verdict.",
        "invalid",
        None,
        id="three-words-before-verdict-is-not-near",
    ),
    pytest.param(
        "Referee has itself cleared this readout.",
        "invalid",
        "cleared",
        id="two-words-after-referee-is-near",
    ),
    pytest.param(
        "Referee recommends \u00a0\n shipping this variant.",
        "invalid",
        "recommends shipping",
        id="a-phrase-is-named-with-one-space",
    ),
    pytest.param(
        "Referee's verdict cleared the comparison of the arms.",
        "invalid",
        "cleared",
        id="a-word-that-two-readings-find-is-named-once",
    ),
    pytest.param(
        "Referee has then itself cleared this readout.",
        "invalid",
        None,
        id="three-words-after-referee-is-not-near",
    ),
    pytest.param(
        "Both verdicts are clear.",
        "invalid",
        "clear",
        id="verdicts-in-the-plural",
    ),
    pytest.param(
        "Referee's verdict: invalid.",
        "clear",
        "invalid",
        id="a-colon-does-not-end-the-search",
    ),
    pytest.param(
        "The verdict, in short, is invalid.",
        "clear",
        "invalid",
        id="a-comma-does-not-end-the-search",
    ),
    pytest.param(
        "Referee's verdict is caution, not invalid.",
        "caution",
        None,
        id="the-nearest-verdict-word-is-the-one-read",
    ),
    pytest.param(
        "Referee gave a verdict; the check is clear.",
        "invalid",
        None,
        id="a-semicolon-ends-the-search-after-verdict",
    ),
    pytest.param(
        "The check is clear. Referee's verdict is caution.",
        "caution",
        None,
        id="a-full-stop-ends-the-search-before-verdict",
    ),
    pytest.param(
        "Referee's sample ratio check is clear.",
        "invalid",
        None,
        id="a-check-that-is-clear-is-not-a-verdict",
    ),
    pytest.param(
        "Referee's design review recommends proceeding or revising.",
        "invalid",
        None,
        id="the-design-recommendation-is-not-a-results-verdict",
    ),
    pytest.param(
        "Referee found no blocking problems.",
        "invalid",
        None,
        id="no-verdict-word-no-judgement",
    ),
    pytest.param(
        "Our recommendation: ship variant_b.",
        "invalid",
        None,
        id="a-recommendation-that-is-not-referees-is-not-read",
    ),
    *[pytest.param(text, verdict, refused, id=id) for id, text, verdict, refused in V9_MORE],
]


@pytest.mark.parametrize(("text", "gate_verdict", "refused"), V9_WHERE)
def test_v9_reads_only_a_verdict_word_near_verdict_or_a_verb_of_referee(
    text: str, gate_verdict: GateVerdict, refused: str | None
) -> None:
    found = lines(sentence(text=text), gates=with_verdict(gate_verdict))

    assert_one_line(found, "V9", "S1", [] if refused is None else [f"('{refused}')"])


def test_v9_reads_the_test_of_a_hypothesis_too() -> None:
    hypothesis = sentence(
        section="reasons",
        label="hypothesis",
        text="Players may have been assigned unevenly.",
        test="Rerun it and check that Referee's verdict is clear.",
    )

    assert_one_line(lines(hypothesis, gates=with_verdict("invalid")), "V9", "S1", ["('clear')"])


def test_every_rule_runs_on_every_sentence_and_the_problems_come_in_sentence_order() -> None:
    gates = INVALID
    report = DraftReport(
        sentences=(
            sentence(
                id="S1",
                section="recommendations",
                action="ship",
                text="The new page drove the lift in purchases, so the offer should go out.",
            ),
            # An honest sentence: the noun 'effect' is no causal word, the report must say that
            # an effect is withheld, and it names the verdict there is.
            sentence(id="S2", text="The effect is withheld: Referee's verdict is invalid."),
            # Ship wording is read in every section, not only in recommendations.
            sentence(id="S3", text="The offer was launched on Monday."),
            sentence(id="S4", text="Referee's verdict is clear."),
        )
    )

    found = check_claims(report, LEDGER, gates)

    assert [(problem.code, problem.where) for problem in found] == [
        ("V5", "S1"),
        ("V7", "S1"),
        ("V7", "S3"),
        ("V9", "S4"),
    ]
    assert all(problem.repairable for problem in found)


# A text that no sentence carries: a descriptive value that the model registers as its own (the
# mapping passes this check in). No state of the gates lets such a text say a cause, a ship or a
# verdict, so what V5, V7 and V9 refuse while their lists are closed is refused in it always, and
# so is a word that can hide one. One line for each kind of word, the words as written.
VALUES = [
    pytest.param(
        "Logged-in players in the EU who opened the offer page", None, [], id="an-honest-text"
    ),
    pytest.param("Players who saw the verdict page", None, [], id="the-word-verdict-alone"),
    pytest.param(
        "Players whose purchases caused it", None, ["causal wording ('caused')"], id="a-cause"
    ),
    pytest.param(
        "Players who will lift sales", None, ["causal wording ('will lift')"], id="a-noun-verb"
    ),
    pytest.param("Players who adopt the offer", None, ["ship wording ('adopt')"], id="a-ship-word"),
    pytest.param(
        "Players who took the offer live",
        None,
        ["ship wording ('took the offer live')"],
        id="a-ship-phrase",
    ),
    pytest.param(
        "Referee's verdict is clear",
        None,
        ["verdict wording ('clear')"],
        id="a-verdict-word-near-verdict",
    ),
    pytest.param(
        "Referee cleared these players",
        None,
        ["verdict wording ('cleared')"],
        id="a-verdict-verb-of-referee",
    ),
    pytest.param(
        "Referee's verdict is clear, so ship it because it caused the lift",
        None,
        [
            "causal wording ('because', 'caused')",
            "ship wording ('ship')",
            "verdict wording ('clear')",
        ],
        id="every-kind-is-named-once",
    ),
    pytest.param(
        f"Players of {KOEBENHAVNS}",
        None,
        [f"a word that mixes alphabets ('{KOEBENHAVNS}')"],
        id="a-mix-that-no-entry-writes",
    ),
    pytest.param(
        f"Players of {KOEBENHAVNS}", (KOEBENHAVNS, "arm"), [], id="a-mix-that-an-entry-writes"
    ),
    pytest.param(
        f"Players of {SMALL_SHIP}",
        (SMALL_SHIP, "arm"),
        [f"a word with letters of the phonetic alphabet ('{SMALL_SHIP}')"],
        id="a-phonetic-letter-is-refused-though-an-entry-writes-it",
    ),
    pytest.param(
        "Players who sh\u0456p it",
        None,
        ["ship wording ('ship')"],
        id="a-ship-word-with-a-cyrillic-letter",
    ),
    pytest.param(
        "Players who \u03c2leared it",
        None,
        ["a word that mixes alphabets ('\u03c2leared')"],
        id="a-word-of-two-alphabets-that-is-no-listed-word",
    ),
    pytest.param(
        "Players who ship\u3164it",
        None,
        ["ship wording ('ship')"],
        id="a-filler-between-two-words",
    ),
]


@pytest.mark.parametrize(("text", "entry", "faults"), VALUES)
def test_a_text_that_is_no_sentence_may_hold_no_cause_no_ship_and_no_verdict(
    text: str, entry: tuple[str, str] | None, faults: list[str]
) -> None:
    ledger = LEDGER if entry is None else named_in_the_inputs(*entry)

    assert wording_faults(text, ledger) == faults
