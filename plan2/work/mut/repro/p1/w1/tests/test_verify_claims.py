"""The engine of the words check and the rules of its first nine classes.

The forms of every list are asserted by tests/test_each_form.py and the example sentences by
tests/data/rules/claims_a.json; this file holds what those do not: how a sentence is read
(look-alike letters, characters that draw as nothing, emphasis marks, whole words, `...` for up to
three words), what is removed before the classes are searched (quotations of a premise sentence,
the registered phrases, the words of a cited event), the range phrases with each of their
conditions, `unusual` and its boundary, the time words by kind, and the shape of the problems. A
problem is asserted by its code and by the words its message starts with, which are the phrase that
names the fault. The sentences are typed by hand on the case's ledger (a hand-made entry is added
where a rule needs one); the fixtures of the case and of its range variants are those of the rules'
rows.
"""

from __future__ import annotations

import time
from dataclasses import replace
from typing import Any

import pytest

from analyst_iv_diagnose import verify_claims
from analyst_iv_diagnose.draft import DraftReport, Sentence
from analyst_iv_diagnose.ledger import Fact, Ledger
from analyst_iv_diagnose.locations import make, parse
from analyst_iv_diagnose.parameters import MAX_CITES
from analyst_iv_diagnose.verify_claims import WORD_CLASSES, check_claims
from tests.rules_harness import fixture, id_of

METRIC = "Daily active players"
IOS = "platform=iOS"
OWN_IOS = make("split", metric=METRIC, win="W1", dim="platform", seg=IOS, stat="own_change_pct")
CHANGE = make("movement", metric=METRIC, win="W1", seg="all", stat="change_pct")
LOOKS_M = make("looks", stat="m")
LOOKS_K = make("looks", stat="k")
PARAGRAPH = "paragraph 2"


def series(stat: str, win: str = "W1", seg: str = "all") -> str:
    return make("range", metric=METRIC, win=win, seg=seg, stat=stat)


def put(ledger: Ledger, location: str, text: str, value: float | None = None) -> Ledger:
    """The ledger with the entry at this location holding another text (and number)."""
    return Ledger(
        replace(e, text=text, value=value) if e.location == location else e for e in ledger
    )


def said(
    text: str,
    cites: tuple[str, ...] = (OWN_IOS,),
    *,
    ledger: Ledger | None = None,
    base: str = "case",
    **fields: Any,
) -> list[str]:
    """The problems of one sentence as `code message` lines: typed on the ledger of a fixture (or
    on the one given, which holds the entries of that fixture and more)."""
    fx = fixture(base)
    held = fx.ledger if ledger is None else ledger
    typed = {
        "section": "where",
        "kind": "describes",
        "metric": METRIC,
        "windows": "W1",
        "segment": IOS,
        "event": None,
        "age": None,
        "cause_kind": None,
        "predicts": None,
        "check": None,
        "expect": None,
        "action": None,
    } | fields
    sentence = Sentence(
        id="S1", text=text, cites=tuple(id_of(held, cite) for cite in cites), **typed
    )
    report = DraftReport(sentences=(sentence,))
    return [f"{p.code} {p.message}" for p in check_claims(report, held, fx.closed, fx.gates)]


def refused(found: list[str], start: str) -> bool:
    return any(line.startswith(start) for line in found)


def names(found: list[str], word: str) -> bool:
    return any(f"'{word}'" in line for line in found)


# --- how a sentence is read ------------------------------------------------------------------

BLANKS = ("\u200b", "\u2800")  # draws as nothing, draws as a blank (the table is that of figures)
DASHES = "-\u2010\u2011\u2012\u2013\u2014\u2015\u2212"  # hyphen-minus, hyphen to bar, minus
SYMBOL_LETTERS = {  # the code point of the A of a Latin letter in a box, a circle, brackets, a flag
    "negative-squared": 0x1F170,
    "negative-circled": 0x1F150,
    "regional-indicator": 0x1F1E6,
    "parenthesized-small": 0x249C,
    "parenthesized-capital": 0x1F110,
}


def symbols(word: str, first: int) -> str:
    return "".join(chr(first + ord(letter) - ord("a")) for letter in word)


HIDDEN = [
    pytest.param("The new page dro\u200bve the iOS fall.", "drove", id="a-zero-width-space"),
    pytest.param(
        "The new page \uff44\uff52\uff4f\uff56\uff45 the iOS fall.", "drove", id="full-width"
    ),
    pytest.param("The iOS fall is due \u00a0\n to the page.", "due to", id="no-break-space-and-lf"),
    pytest.param("The new page dr&#111;ve the iOS fall.", "drove", id="a-decimal-reference"),
    pytest.param("The new page dr&#x6F;ve the iOS fall.", "drove", id="a-hex-reference"),
    pytest.param(
        "The new page drove the iOS fall &#" + "9" * 5000 + ";.", "drove", id="a-long-reference"
    ),
    pytest.param("The new page c\u00e1used the iOS fall.", "caused", id="a-letter-with-a-mark"),
    pytest.param("The new page cau\u0301sed the iOS fall.", "caused", id="a-mark-on-its-own"),
    pytest.param("The new page dr\u20ddove the iOS fall.", "drove", id="an-enclosing-mark"),
    pytest.param("The new page ca\u0903used the iOS fall.", "caused", id="a-spacing-mark"),
    *[
        pytest.param(f"The iOS fall is {inside}.", "due to", id=f"blank-U+{ord(blank):04X}-{where}")
        for blank in BLANKS
        for where, inside in (
            ("inside-a-word", f"du{blank}e to the page"),
            ("for-the-space", f"due{blank}to the page"),
        )
    ],
    *[
        pytest.param(
            f"The iOS fall is due{dash}to the page.", "due to", id=f"dash-U+{ord(dash):04X}"
        )
        for dash in DASHES
    ],
    *[
        pytest.param(
            f"The new page {symbols('caused', first)} the iOS fall.",
            "caused",
            id=f"caused-in-{name}-letters",
        )
        for name, first in SYMBOL_LETTERS.items()
    ],
    pytest.param(
        "It was contributi\U0001f196 to the iOS fall.", "contributing to", id="squared-ng"
    ),
    pytest.param(
        "It was attribut\U0001f18ele to the iOS fall.", "attributable to", id="squared-ab"
    ),
    pytest.param("The iOS fall \u0140ead to it.", "lead to", id="l-with-a-middle-dot"),
    pytest.param("The iOS fall \u013fead to it.", "lead to", id="capital-l-with-a-middle-dot"),
    pytest.param("The iOS fall is owi\u0149g to it.", "owing to", id="n-with-an-apostrophe"),
    pytest.param("The new page c\u1e9aused the iOS fall.", "caused", id="a-with-a-half-ring"),
    pytest.param(
        "The new page \u0421\u0410U\u0405\u0415D the iOS fall.", "caused", id="caused-in-capitals"
    ),
    pytest.param(
        "The iOS fall is \u0412\u0415\u0421\u0410U\u0405\u0415 of it.",
        "because",
        id="because-in-capitals",
    ),
]


@pytest.mark.parametrize(("text", "word"), HIDDEN)
def test_a_word_is_found_however_it_is_written(text: str, word: str) -> None:
    assert names(said(text), word)


# Two blank characters in one phrase (one inside a word, one for the space) are read as neither
# `dueto` nor `d ue to`, so no reading finds the phrase: a blank character is refused as it is.
@pytest.mark.parametrize(
    "text",
    [
        pytest.param("The iOS fall is d\u200bue\u200bto the page.", id="due-to-inside-and-gap"),
        pytest.param("The new page l\u200bed\u200bto the iOS fall.", id="led-to-inside-and-gap"),
        pytest.param("The iOS fall is due\u3164to the page.", id="a-hangul-filler-for-the-space"),
        pytest.param("The iOS fall is due\u2800to the page.", id="a-braille-blank-for-the-space"),
        pytest.param("The iOS fall is due\U000e0020to the page.", id="a-tag-character"),
        pytest.param("The iOS fall is 12.07\u00ad%.", id="a-soft-hyphen-in-a-figure"),
        pytest.param("The iOS fall is 12.07%.\ufe0f", id="a-variation-selector-after-a-figure"),
    ],
)
def test_a_sentence_that_holds_a_blank_character_is_refused(text: str) -> None:
    assert refused(said(text), "D14 hidden character")


@pytest.mark.parametrize(
    "text",
    [
        "The iOS fall\u00a0is 12.07%.\nIt is listed\tin the table.",  # no-break space, LF, tab
        "The iOS fall\u2003is 12.07%.",  # an em space is a space
    ],
)
def test_a_space_that_is_drawn_as_one_is_no_blank_character(text: str) -> None:
    assert not refused(said(text), "D14 hidden character")


def test_a_blank_character_in_a_verbatim_quotation_of_a_premise_sentence_is_the_briefs_own() -> (
    None
):
    text = 'The brief asks "is it re\u200bal".'

    assert not refused(said(text, (PARAGRAPH,), section="premise"), "D14 hidden character")
    assert refused(said(text, (OWN_IOS, PARAGRAPH)), "D14 hidden character")


# A letter of another alphabet that looks like a Latin one, put in a listed word. A capital is
# read as the Latin capital it looks like before the case is folded: folded first, it is a letter
# the small table lacks, or the wrong one (the lower case of Greek nu looks like a v).
ALIKE = [
    ("\u0430", "a", "caused"),  # Cyrillic a
    ("\u03b1", "a", "caused"),  # Greek alpha
    ("\u0441", "c", "caused"),
    ("\u0501", "d", "caused"),
    ("\u03c5", "u", "caused"),
    ("\u0435", "e", "cause"),
    ("\u043e", "o", "drove"),
    ("\u03bf", "o", "drove"),
    ("\u03bd", "v", "drove"),
    ("\u051d", "w", "owing to"),
    ("\u0440", "p", "spiked"),
    ("\u03c1", "p", "spiked"),
    ("\u0455", "s", "spike"),
    ("\u04bb", "h", "thanks to"),
    ("\u0456", "i", "spike"),
    ("\u03b9", "i", "spike"),
    ("\u0443", "y", "surely"),
    ("\u04cf", "l", "likely"),
    ("\u043a", "k", "thanks to"),
    ("\u03ba", "k", "thanks to"),
    ("\u0412", "b", "because"),  # Cyrillic ve
    ("\u0392", "b", "because"),  # Greek beta
    ("\u0395", "e", "caused"),  # Greek epsilon
    ("\u041d", "h", "thanks to"),  # Cyrillic en
    ("\u0397", "h", "thanks to"),  # Greek eta
    ("\u041c", "m", "most"),  # Cyrillic em
    ("\u039c", "m", "most"),  # Greek mu
    ("\u039d", "n", "nobody"),  # Greek nu
    ("\u0422", "t", "thanks to"),  # Cyrillic te
    ("\u03a4", "t", "thanks to"),  # Greek tau
    ("\u03a5", "y", "surely"),  # Greek upsilon
    ("\u0445", "x", "explain"),  # Cyrillic ha
    ("\u03c7", "x", "explain"),  # Greek chi
    ("\u0445", "x", "expected"),
    ("\u03c7", "x", "expected"),
    ("\u0458", "j", "major"),  # Cyrillic je
    ("\u0261", "g", "good"),  # Latin script g
    ("\u051b", "q", "subsequently"),  # Cyrillic qa
    ("\u0131", "i", "spike"),  # Latin dotless i
    ("\u0433", "r", "drove"),  # Cyrillic ghe
    ("\u0425", "x", "explain"),  # Cyrillic capital ha, read as the letter its lower case is
    ("\u0408", "j", "major"),  # Cyrillic capital je
]


@pytest.mark.parametrize(
    ("alike", "latin", "word"), ALIKE, ids=[f"U+{ord(row[0]):04X}" for row in ALIKE]
)
def test_a_look_alike_letter_is_read_as_the_letter_it_looks_like(
    alike: str, latin: str, word: str
) -> None:
    text = f"The new page {word.replace(latin, alike, 1)} the iOS fall."

    assert names(said(text), word)


@pytest.mark.parametrize(
    ("text", "is_refused"),
    [
        ("The causeway of the iOS fall.", False),
        ("The recaused iOS fall.", False),
        ("The variant_caused_flag fell.", False),
        ("The caused2 iOS fall.", False),
        ("The pre-caused iOS fall.", True),
        ("The iOS fall (caused).", True),
        ("The iOS fall: CAUSED.", True),
    ],
)
def test_a_word_is_a_whole_word_and_its_case_and_neighbours_do_not_hide_it(
    text: str, is_refused: bool
) -> None:
    assert refused(said(text), "D14 causal") is is_refused


@pytest.mark.parametrize(
    "text",
    [
        "The new page **caused** the iOS fall.",
        "The new page _caused_ the iOS fall.",
        "The new page ~~caused~~ the iOS fall.",
        "The new page `caused` the iOS fall.",
        "The iOS fall is **due** to the page.",
        "The iOS fall is due _to_ the page.",
        "The iOS fall is __due__ __to__ the page.",
    ],
)
def test_emphasis_on_a_listed_word_does_not_hide_it(text: str) -> None:
    assert refused(said(text), "D14 causal")


@pytest.mark.parametrize(
    "text",
    [
        "The _new_ page matched the **iOS** fall.",
        "The page_one view matched the iOS fall.",
        "The flag ca_used of variant_b was off.",  # its parts joined are a listed word
    ],
)
def test_emphasis_on_an_ordinary_word_or_a_name_with_an_underscore_changes_nothing(
    text: str,
) -> None:
    assert said(text) == []


@pytest.mark.parametrize(
    ("text", "is_refused"),
    [
        ("The largest in the history.", True),
        ("The largest drop in the history.", True),
        ("The largest a_b test rise in the history.", True),  # a name is one word
        ("The biggest fall on record in the history.", True),
        ("The smallest drop seen this year in the history.", False),  # four words stand between
        ("The largest rise to come in the history.", False),  # a gap holds no `to`
        ("The largest rise worked out in the history.", False),  # and no `out`
    ],
)
def test_three_dots_stand_for_up_to_three_words_none_of_them_to_or_out(
    text: str, is_refused: bool
) -> None:
    assert refused(said(text), "D8 range phrase form") is is_refused


# --- what is removed before the classes are searched -----------------------------------------


HEADER = Fact(
    label="",
    text="the real effect of it",
    file="brief.md",
    location="line 21",
    trust="parsed",
)


@pytest.mark.parametrize(
    ("section", "text", "cites", "is_refused"),
    [
        ("premise", 'The brief asks "is it real".', (PARAGRAPH,), False),
        ("premise", 'The brief asks "is it really real".', (PARAGRAPH,), True),  # not verbatim
        ("premise", 'The brief says "real".', (PARAGRAPH,), True),  # under 8 characters
        ("premise", 'The brief asks "is it real".', (CHANGE,), True),  # paragraph not cited
        ("where", 'The brief asks "is it real" of iOS.', (OWN_IOS, PARAGRAPH), True),  # elsewhere
        (
            "premise",
            'The brief says "the real effect of it".',
            (HEADER.location,),
            True,
        ),  # a header
    ],
)
def test_a_quotation_is_exempt_only_when_it_is_verbatim_long_and_cited_in_a_premise_sentence(
    section: str, text: str, cites: tuple[str, ...], is_refused: bool
) -> None:
    held = fixture("case").ledger.extended([HEADER])

    assert refused(said(text, cites, section=section, ledger=held), "D8 noise word") is is_refused


EVENT = Fact(
    label="",
    text=(
        "ev9 | 2026-11-20 | campaign | all | Boost weekend: a sale with a discount and an update "
        "that fixes a crash caused by a bug, due to the boost, after the weekend"
    ),
    file="changelog.csv",
    location=make("event", ev="ev9", stat="description"),
    trust="computed",
)


def test_a_cause_word_that_the_declared_event_writes_is_allowed_and_no_other() -> None:
    held = fixture("case").ledger.extended([EVENT])
    cites = (OWN_IOS, EVENT.location)
    text = "The campaign of the sale, the discount and the update started on 2026-11-20."
    past_the_cap = tuple(entry.location for entry in list(held)[:MAX_CITES]) + (EVENT.location,)

    assert said(text, cites, ledger=held, event="ev9") == []
    assert refused(said(text, cites, ledger=held), "D12 cause word")  # no event is declared
    assert refused(said(text, cites, ledger=held, event="ev5"), "D12 cause word")  # another is
    assert refused(said(text, (OWN_IOS,), ledger=held, event="ev9"), "D12 cause word")  # not cited
    assert refused(said(text, past_the_cap, ledger=held, event="ev9"), "D12 cause word")  # nor read
    assert refused(  # the event writes no `release`
        said("The release started on 2026-11-20.", cites, ledger=held, event="ev9"),
        "D12 cause word",
    )
    assert refused(  # the words of a brief paragraph, which is cited, are no one's own
        said("The tutorial caused it.", (PARAGRAPH,), section="premise"), "D14 causal"
    )


# What an event's own text writes is allowed to the closed world only: the words of the other
# classes are the model's to write, not the log's, and a sentence that says what caused a change
# does not become one that the log says by a description that holds `caused`, `due to` or `after`.
@pytest.mark.parametrize(
    ("text", "kind", "phrase"),
    [
        ("The update caused the iOS fall.", "describes", "D14 causal"),
        ("The iOS fall is due to the sale.", "describes", "D14 causal"),
        ("The iOS fall began after the sale.", "describes", "D6 time word"),
        ("Boost weekend started on 2026-11-20.", "describes", "D14 causal"),  # its own name
        ("Hold back the sale, as the update caused the iOS fall.", "acts", "D14 causal"),
        ("The sale that caused sessions to fail is one hypothesis.", "hypothesis", "D14 causal"),
    ],
)
def test_a_word_of_another_class_is_refused_though_the_declared_event_writes_it(
    text: str, kind: str, phrase: str
) -> None:
    held = fixture("case").ledger.extended([EVENT])
    fields = {"kind": kind, "event": "ev9", "cause_kind": "campaign"}

    assert refused(said(text, (OWN_IOS, EVENT.location), ledger=held, **fields), phrase)


@pytest.mark.parametrize("compound", ["mix", "rate", "volume", "numerator", "denominator"])
def test_a_compound_of_effect_is_registered_and_effect_of_alone_is_not(compound: str) -> None:
    assert said(f"The {compound} effect of platform is 0.91 pp.") == []
    assert refused(said("The effect of platform is 0.91 pp."), "D14 causal")


EFFECTS = ("rate_effect_pp", "mix_effect_pp", "numerator_effect_pp", "denominator_effect_pp")


def effect(stat: str) -> Fact:
    return Fact(
        label="",
        text="0.91",
        file="computed",
        location=make(
            "split",
            metric="D1 retention of installs",
            win="W1",
            dim="platform",
            seg="all",
            age="1",
            stat=stat,
        ),
        trust="computed",
        value=0.91,
        unit="pp",
    )


HOLDING = (
    "Holding the marginal platform mix at its two-period average, D1 retention of installs "
    "would have {} by 0.91 pp."
)


@pytest.mark.parametrize(
    ("text", "stat", "is_refused"),
    [
        *[(HOLDING.format("risen"), stat, False) for stat in EFFECTS],
        (HOLDING.format("fallen"), "rate_effect_pp", False),
        (HOLDING.format("changed"), "rate_effect_pp", False),
        (HOLDING.format("risen"), None, True),  # cites no rate, mix or other effect
        (HOLDING.format("grown"), "rate_effect_pp", True),
        ("D1 retention of installs would have risen by 0.91 pp.", "rate_effect_pp", True),
    ],
)
def test_the_counterfactual_form_is_registered_only_with_an_effect_cited(
    text: str, stat: str | None, is_refused: bool
) -> None:
    fact = effect(stat or "rate_effect_pp")
    held = fixture("case").ledger
    if all(entry.location != fact.location for entry in held):  # the case holds two of the four
        held = held.extended([fact])
    cites = (OWN_IOS, fact.location) if stat else (OWN_IOS,)

    assert refused(said(text, cites, ledger=held), "D6 counterfactual") is is_refused


FACTOR, RETAINED = "the marginal platform mix", "D1 retention of installs"


# Only the words of the form are registered (`holding`, `at its two-period average`, `would have
# risen by <figure>`); the two slots are read as any other words of the sentence are.
@pytest.mark.parametrize(
    ("factor", "metric", "phrase"),
    [
        (FACTOR, RETAINED, None),
        ("the marginal country mix", "D7 retention of installs", None),
        (f"{FACTOR} because of the release", RETAINED, "D14 causal"),
        (f"{FACTOR} due to fewer new players", RETAINED, "D14 causal"),
        (f"{FACTOR} that is behind the fall", RETAINED, "D14 causal"),
        (f"{FACTOR} the reason for the fall", RETAINED, "D14 causal"),
        (f"{FACTOR} of most players", RETAINED, "D6 quantifier"),
        (f"{FACTOR} that will persist", RETAINED, "D6 forecast"),
        (FACTOR, f"{RETAINED} because of fewer new players", "D14 causal"),
        (FACTOR, f"{RETAINED} after the release", "D6 time word"),
        (FACTOR, f"{RETAINED} when the release came", "D6 time word"),
        (FACTOR, f"{RETAINED} without the release", "D6 counterfactual"),
    ],
)
def test_the_slots_of_the_counterfactual_form_are_read_by_every_class(
    factor: str, metric: str, phrase: str | None
) -> None:
    fact = effect("rate_effect_pp")
    held = fixture("case").ledger
    held = held if any(entry.location == fact.location for entry in held) else held.extended([fact])
    text = f"Holding {factor} at its two-period average, {metric} would have risen by 0.91 pp."

    found = said(text, (OWN_IOS, fact.location), ledger=held)

    assert (found == []) if phrase is None else refused(found, phrase)


@pytest.mark.parametrize(
    ("text", "is_refused"),
    [
        ("Rerun when 2026-12-07 is complete.", False),
        ("Rerun when the data is complete.", True),
        ("Rerun when 2026-12-07 is done.", True),
        ("Rerun when tomorrow is complete.", True),
        ("The data is complete.", True),
    ],
)
def test_rerun_when_a_date_is_complete_is_registered_and_complete_alone_is_not(
    text: str, is_refused: bool
) -> None:
    assert bool(said(text)) is is_refused


# --- the range phrases --------------------------------------------------------------------------

WITHIN = "within the range of the 12 earlier changes"
LARGER = "larger than all 12 earlier changes, measured from the median of the 12 and this change, "
SMALLEST = "the smallest p this check can give is 0.0769"
FIVE = tuple(series(stat) for stat in ("current", "n", "median", "p_min")) + (LOOKS_M,)
FORM = "D8 range phrase form"
POSITION = "D8 phrase against the position"
RANGE = {"section": "range", "segment": "all"}


@pytest.mark.parametrize(
    ("text", "cites", "start"),
    [
        (f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}.", FIVE, None),
        (
            f"The change of -7.99% is {LARGER.replace('all 12', 'all 11')}0.49%; {SMALLEST}.",
            FIVE,
            FORM,
        ),
        (
            f"The change of -7.99% is {LARGER.replace('of the 12', 'of the 11')}0.49%; {SMALLEST}.",
            FIVE,
            FORM,
        ),
        (f"The change of -7.99% is {LARGER}0.49%.", FIVE, FORM),  # no smallest p
        (f"The change of -7.99% is larger than all 12 earlier changes; {SMALLEST}.", FIVE, FORM),
        (f"The change of -7.99% is {LARGER}0.50%; {SMALLEST}.", FIVE, FORM),  # M is not the median
        (f"The change of -7.99% is {LARGER}0.490%; {SMALLEST}.", FIVE, FORM),  # nor as it prints
        (f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}.", FIVE[:2] + FIVE[3:], FORM),
        (f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}.", FIVE[:3] + FIVE[4:], FORM),
        (f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}.", FIVE[:4], FORM),  # no looks
        (f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}.", (CHANGE, LOOKS_M), FORM),
    ],
    ids=[
        "the-phrase-whole",
        "n-of-the-phrase-is-not-the-n-entry",
        "n-of-the-median-clause-is-not-the-n-entry",
        "no-smallest-p",
        "no-median-clause",
        "median-is-not-the-entry",
        "median-is-not-written-as-the-entry-prints-it",
        "median-not-cited",
        "p-min-not-cited",
        "looks-not-cited",
        "no-range-entry-cited",
    ],
)
def test_larger_than_all_earlier_changes_is_allowed_only_with_what_the_contract_lists(
    text: str, cites: tuple[str, ...], start: str | None
) -> None:
    found = said(text, cites, **RANGE)

    assert (not found) if start is None else refused(found, start)


def test_a_range_phrase_needs_the_position_of_the_entry_of_the_declared_series() -> None:
    larger = f"The change of -7.99% is {LARGER}0.49%; {SMALLEST}."
    within = "The change of -7.99% is within the range of the 12 earlier changes; " + SMALLEST + "."
    edge = put(fixture("case").ledger, series("position"), "edge")
    short = "The change cannot be judged: history too short."
    looks = (series("n"), LOOKS_M)

    assert refused(said(larger, FIVE, base="within", **RANGE), POSITION)
    assert refused(said(larger, FIVE, ledger=edge, **RANGE), POSITION)
    assert refused(said(within, FIVE, ledger=edge, **RANGE), POSITION)
    assert refused(said(short, looks, **RANGE), POSITION)  # n is 12
    assert refused(said(short, looks, base="short", **RANGE), POSITION)  # n is n_min, 4
    assert said(short, looks, base="tiny", **RANGE) == []  # n is 2
    assert (
        said(short, looks, ledger=put(fixture("case").ledger, series("n"), "3", 3.0), **RANGE) == []
    )
    assert said("3 of 7 looks exceeded.", (series("n"), LOOKS_K, LOOKS_M), **RANGE) == []
    assert refused(said("3 of 7 looks exceeded.", (series("n"),), **RANGE), FORM)  # no looks
    assert said("3 of 7 looks exceeded.", (LOOKS_K, LOOKS_M), **RANGE) == []  # no range needed
    assert refused(said("3 of 7 looks exceeded.", (LOOKS_M,), **RANGE), FORM)  # no k
    assert refused(said("7 of 3 looks exceeded.", (LOOKS_K, LOOKS_M), **RANGE), FORM)  # k, then m
    assert refused(said("3 of 4 looks exceeded.", (series("n"), LOOKS_M), **RANGE), FORM)  # m
    moved = Ledger(  # the n and the position of the series are entries of another segment
        replace(e, location=make("range", **{**parse(e.location).keys, "seg": IOS}))
        if e.location in (series("n"), series("position"))
        else e
        for e in fixture("case").ledger
    )
    assert refused(said(larger, FIVE[:1] + FIVE[2:], ledger=moved, **RANGE), FORM)


@pytest.mark.parametrize(
    ("text", "cites", "start"),
    [
        (f"It is {WITHIN}; {SMALLEST}.", FIVE, None),
        (f"It is {WITHIN.replace('12', '11')}; {SMALLEST}.", FIVE, FORM),
        (f"It is {WITHIN}.", FIVE, FORM),  # no smallest p
        (f"It is {WITHIN}; {SMALLEST}.", FIVE[:3] + FIVE[4:], FORM),  # p_min not cited
        (
            f"It is {WITHIN}; {SMALLEST.replace('give', 'give with 11 earlier changes')}.",
            FIVE,
            FORM,
        ),
    ],
    ids=[
        "the-phrase-whole",
        "n-is-not-the-n-entry",
        "no-smallest-p",
        "p-min-not-cited",
        "smallest-n",
    ],
)
def test_within_the_range_needs_the_n_of_the_entry_and_the_smallest_p(
    text: str, cites: tuple[str, ...], start: str | None
) -> None:
    found = said(text, cites, base="within", **RANGE)

    assert (not found) if start is None else refused(found, start)


@pytest.mark.parametrize(
    ("changes", "cites_segment", "is_refused"),
    [
        ("earlier iOS changes", IOS, False),
        ("earlier changes", IOS, False),
        ("earlier Android changes", IOS, True),
        ("earlier iOS changes", "all", True),  # the entries cited are those of all players
    ],
)
def test_the_segment_of_the_sentence_names_the_series_and_may_stand_before_changes(
    changes: str, cites_segment: str, is_refused: bool
) -> None:
    held = fixture("case").ledger
    text = (
        f"The change of -12.07% is larger than all 12 {changes}, measured from the median of the "
        f"12 and this change, 0.58%; {SMALLEST}."
    )
    cites = tuple(series(stat, seg=cites_segment) for stat in ("current", "n", "median", "p_min"))

    found = said(text, (*cites, LOOKS_M), ledger=held, section="range", segment=IOS)

    assert bool(found) is is_refused


def test_a_looks_phrase_needs_an_entry_of_the_series_of_its_own_segment() -> None:
    held = fixture("case").ledger
    looks = "2 of 7 looks exceeded."

    assert (
        said(looks, (series("n", seg=IOS), LOOKS_M), ledger=held, **RANGE | {"segment": IOS}) == []
    )
    assert refused(
        said(looks, (series("n"), LOOKS_M), ledger=held, **RANGE | {"segment": IOS}), FORM
    )


def test_a_phrase_of_the_base_window_reads_the_entries_of_that_window() -> None:
    text = (
        "The change of the base window, 0.14%, is within the range of the 11 earlier changes; "
        "the smallest p this check can give with 11 earlier changes is 0.0833."
    )
    cites = (series("current", "W0"), series("n", "W0"), series("p_min", "W0"), LOOKS_M)

    assert said(text, cites, windows="W0", **RANGE) == []
    assert refused(said(text.replace("11", "12"), cites, windows="W0", **RANGE), FORM)
    assert refused(said(text.replace("with 11", "with 12"), cites, windows="W0", **RANGE), FORM)


def unusual(n: int, p_min: str) -> list[str]:
    text = (
        f"The change of -7.99% is larger than all {n} earlier changes, measured from the median "
        f"of the {n} and this change, 0.49%, and is unusual: the smallest p this check can give "
        f"is {p_min}."
    )
    held = put(fixture("case").ledger, series("n"), str(n), float(n))
    held = put(held, series("p_min"), p_min, float(p_min))
    return said(text, FIVE, ledger=held, **RANGE)


@pytest.mark.parametrize(
    ("n", "p_min", "start"),
    [(12, "0.0769", None), (9, "0.1000", None), (8, "0.1111", "D8 unusual at n=8")],
)
def test_unusual_needs_a_smallest_p_that_is_at_most_the_one_to_act_on(
    n: int, p_min: str, start: str | None
) -> None:
    found = unusual(n, p_min)

    assert (not found) if start is None else refused(found, start)


def test_unusually_is_allowed_where_unusual_is_and_neither_without_the_larger_than_phrase() -> None:
    text = f"The change of -7.99% is {LARGER}0.49%, and is unusually: {SMALLEST}."
    plain = "The change of -7.99% is unusual."

    assert said(text, FIVE, **RANGE) == []
    assert refused(said(plain, FIVE, **RANGE), "D8 noise word")
    assert refused(said(plain.replace("unusual", "unusually"), FIVE, **RANGE), "D8 noise word")


@pytest.mark.parametrize(
    "form",
    [
        "greater than any earlier change",
        "bigger than all earlier changes",
        "further than all earlier changes",
        "more extreme than any earlier changes",
        "usual range",
        "normal range",
        "typical range",
        "the variation",
        "the band",
        "outside the range",
        "inside the range",
        "within the range of the metric",
        "the biggest drop in the history",
        "the smallest drop in the history",
        "greater than all earlier changes",
        "bigger than any earlier change",
        "further than any earlier change",
        "more extreme than all earlier changes",
    ],
)
def test_a_loose_range_form_is_refused_in_any_sentence(form: str) -> None:
    assert refused(said(f"The change of -7.99% is the {form}.", (CHANGE,)), FORM)


def test_a_comparative_is_refused_only_in_a_sentence_that_cites_a_range_entry() -> None:
    text = "The change of -7.99% is steeper than all 12 earlier changes."

    assert said(text, (CHANGE,), section="what_moved") == []
    assert refused(said(text, (series("current"),), **RANGE), "D8 comparative")


# --- time words ---------------------------------------------------------------------------------


@pytest.mark.parametrize("word", ["after", "following", "since", "afterwards", "subsequently"])
def test_the_first_five_time_words_are_allowed_with_an_iso_date_in_a_describing_sentence(
    word: str,
) -> None:
    assert said(f"iOS fell 12.07% {word} 2026-11-19.") == []


@pytest.mark.parametrize(
    ("kind", "text", "is_refused"),
    [
        ("coincides", "iOS fell 12.07% after 2026-11-19.", True),
        ("hypothesis", "iOS fell 12.07% after 2026-11-19.", True),
        ("acts", "iOS fell 12.07% after 2026-11-19.", True),
        ("accounts", "iOS fell 12.07% after 2026-11-19.", False),
        ("describes", "iOS fell 12.07% when 2026-11-19 came.", True),  # a date does not lift it
        ("coincides", "iOS fell 12.07% when 2026-11-19 came.", True),
        ("describes", "iOS fell 12.07% before 2026-11-19.", False),  # `before` is free
    ],
)
def test_time_words_are_refused_by_kind_and_the_second_five_in_every_kind(
    kind: str, text: str, is_refused: bool
) -> None:
    assert refused(said(text, kind=kind), "D6 time word") is is_refused


# --- the shape of the problems -----------------------------------------------------------------


def test_the_nine_classes_of_this_part_hold_the_forms_of_their_lists_and_no_other() -> None:
    held = {
        name: (WORD_CLASSES[name].rules, len(WORD_CLASSES[name].forms))
        for name in (
            "causal",
            "confidence",
            "quantifier",
            "counterfactual",
            "equivalence",
            "noise",
            "range_phrases",
            "time",
            "forecast",
        )
    }

    assert held == {
        "causal": (("D14",), 97),
        "confidence": (("D14",), 15),
        "quantifier": (("D6",), 39),
        "counterfactual": (("D6",), 6),
        "equivalence": (("D6",), 25),
        "noise": (("D8",), 21),
        "range_phrases": (("D8",), 35),
        "time": (("D6",), 10),
        "forecast": (("D6",), 9),
    }


def test_a_message_names_each_word_once_as_it_is_read() -> None:
    found = said("The page c\u0430used it, and Caused\u200b it, and caused it too.")

    assert [line.split(" (")[0] for line in found] == ["D14 hidden character", "D14 causal wording"]
    assert found[1].count("'caused'") == 1  # one line for the two readings and the three spellings


def test_a_rule_names_at_most_max_problem_lines_words_and_lines_and_counts_the_rest(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(verify_claims, "MAX_PROBLEM_LINES", 2)

    words = said("The page cause, causes, caused and causing it.")
    classes = said("The page will cause a likely, steady, real rise, most of it, after the page.")
    one_over = said("The page will cause a real rise.")

    assert len(words) == 1
    assert "'cause', 'causes' and 2 more" in words[0]
    assert len(classes) == 3
    assert "and 5 more (not listed" in classes[2]
    assert len(one_over) == 3
    assert "and 1 more (not listed" in one_over[2]


@pytest.mark.parametrize(
    ("text", "listed"),
    [
        # a word written twice is one word: as many words as are listed leave nothing to count
        pytest.param(
            "The page cause, cause and causes it.",
            "('cause', 'causes')",
            id="as-many-words-as-are-listed-have-no-rest-counted",
        ),
        pytest.param(
            "The page cause, causes and caused it.",
            "('cause', 'causes' and 1 more)",
            id="the-word-after-the-listed-ones-is-counted-too",
        ),
    ],
)
def test_a_rule_counts_the_words_it_left_out_only_when_it_did_leave_some_out(
    monkeypatch: pytest.MonkeyPatch, text: str, listed: str
) -> None:
    monkeypatch.setattr(verify_claims, "MAX_PROBLEM_LINES", 2)

    (found,) = said(text)

    assert found.startswith(f"D14 causal wording {listed} is refused")


def test_problems_come_in_sentence_order_and_each_names_its_sentence() -> None:
    fx = fixture("case")
    first, second = (
        Sentence(
            id=f"S{number}",
            section="where",
            text=text,
            cites=(id_of(fx.ledger, OWN_IOS),),
            kind="describes",
            metric=METRIC,
            windows="W1",
            segment=IOS,
            event=None,
            age=None,
            cause_kind=None,
            predicts=None,
            check=None,
            expect=None,
            action=None,
        )
        for number, text in (
            (1, "Most of it will fall, real and caused by iOS."),
            (2, "Most of it is iOS."),
        )
    )

    found = check_claims(DraftReport(sentences=(first, second)), fx.ledger, fx.closed, fx.gates)

    assert [(p.code, p.where) for p in found] == [
        ("D14", "S1"),
        ("D6", "S1"),
        ("D8", "S1"),
        ("D6", "S1"),
        ("D6", "S2"),
    ]


def test_the_gap_of_three_dots_is_bounded_so_that_a_long_sentence_is_read_in_a_moment() -> None:
    fixture("case")  # built once, and not part of the time
    start = time.process_time()

    said("largest a " * 20000, FIVE, **RANGE)

    assert time.process_time() - start < 5
