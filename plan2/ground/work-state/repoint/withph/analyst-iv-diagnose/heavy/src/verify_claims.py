"""V5 (causal wording), V7 (a ship recommendation) and V9 (the verdict), all gated by what Referee
found.

V5 and V7 read the sentence and the gates (`causal_allowed`, `ship_allowed` and the codes that
closed them); V5 also reads the ledger, to see what a causal sentence cites. Neither reads a
number. So a per-arm summary, which has no verdict, is closed by the same lines as an invalid run
(no_verdict).

V5. While causal wording is closed, a sentence that uses a word of CAUSAL_WORDS, or says claim
causal, is refused. While it is open, a sentence that uses one must say claim causal (the flag is
how the report and a reader find the sentences that make a causal reading) and must cite a figure
of Referee's effect table: a paragraph that describes something else, or the statement that
assignment was random, is no effect of this comparison. Common verbs that describe as often as they
claim a cause (increased, improved) are not listed: a list long enough to catch them would refuse
most true sentences, and the report prints the verdict and every finding itself.

V7. While ship is closed, a recommendation whose action is ship is refused, and so is any other
sentence that uses a word of SHIP_WORDS (a hold that says "Launching the offer is justified"). The
words are a lexical backstop: they cannot see a paraphrase, and they also refuse a harmless use
("shipping" as a noun, "a release date"), which the draft prompt tells the model to avoid anyway.
V7 judges the action and the words, never the claim: a ship that the allow-list allows can still be
overstated in prose, which is why the report prints the code-written allow-list note beside the
recommendation.

V9. A sentence that names a verdict names the one that the gates hold. It names one with a verdict
word (clear, caution, invalid) within a few words of the word "verdict", or with a verb of Referee's
that says one: "Referee cleared it", "cleared by Referee", "per Referee", and "recommend" in any
form (recommends, recommended, recommending, recommendation) with a ship word up to five words
after it ("Referee recommended shipping", "Referee's recommendation is to ship"), or before
"recommended by Referee" ("Shipping is recommended by Referee"). A per-arm summary has none, so
there no verdict word is allowed. Referee's design recommendation (proceed, revise) is not a verdict
and is not read, but its words are: "proceeding with" is ship wording. The rule reads words, not
meaning: "Referee found no blocking problems" passes it, and a negated word ("Referee has not
cleared it") is read as the word. The name Referee must stand within two words before the verb, and
a verdict word that stands further from it ("According to Referee, the test was cleared") is not
read. A search ends at a full stop or a semicolon, but not at the full stop of an abbreviation
(i.e., e.g., vs., approx., etc., cf.) or at the point of a number.

"Effect of" and "effects of" are read except right after "minimum detectable": the minimum
detectable effect of a design is a number that it registers, not a cause. A detectable effect of
the page that is no minimum one is read.

Words are found as whole words in the text of a sentence and in the test of a hypothesis, which is
printed beside it and is a second place to write a claim. The text is made plain first so that it
cannot hide a word: character references are decoded, a letter that is a symbol (a Latin letter in
a box, a circle, brackets or as half of a flag) or that NFKC would cut in two (l with a middle dot,
n with a preceding apostrophe, a with a right half ring) is the letter it is drawn as, NFKC is
applied, accents and every other combining mark are removed, the marks of Markdown emphasis
(underscores, asterisks, tildes and back ticks) are spaces unless they stand between two letters or
digits (a name such as variant_b keeps its underscore), a capital that looks like a Latin one is
read as it, case is folded, and every hyphen or dash is a hyphen. A character that draws as
nothing or as a blank (`figures.is_blank`: the default-ignorable characters of Unicode, the other
format characters and the Braille blank) may stand inside a word or in place of the space between
two words, so a text that holds one is read twice (`figures.readings`), once with each such
character removed and once with each as a space, and a listed word found in either reading is
found. The words of a phrase may be separated by any whitespace or by a hyphen (roll-out, go-live).
A phrase is listed in every form of its verb (turn on, turned on, turning on), "..." stands in it
for up to three words (roll it out, take variant_b live), and the base form of lift, drive, boost,
impact and effect, which are nouns of an A/B report too, is a causal word only right after a modal
verb or "to" (will lift, to boost); impacts, impacted and impacting are causal words whatever
follows, so the plural noun is refused with the verb. Letters set apart, and words of another
language, are not read.

A look-alike is read as the letter it looks like as far as the tables go: the Cyrillic and Greek
letters that look like a Latin letter (the capitals whose lower case is no look-alike too), the
letters that are symbols or that NFKC cuts in two, and the phonetic blocks. The tables cannot be
complete: a digit for a letter (sh1p), a digit or a footnote mark glued to a word (ship2, ship²),
a capital I for an l and a word written wholly in one alphabet with a letter that no table holds
(Lisu or Cherokee letters, a Cyrillic ghe for an r) can still hide a word. What the tables miss is
caught only where the word is not wholly in one alphabet: a word whose letters are of two
alphabets, and still are once the look-alikes are read as Latin letters, is a mix. The alphabet of
a letter is the first word of its Unicode name, except that Han, kana and zhuyin, which are
written together, are one (a Japanese or Chinese word is no mix, and Latin letters glued to Han
ones are), that the letters of the phonetic blocks (small capitals and IPA letters, which can
spell a whole word) are one of their own, and that the Latin letters that are no ASCII letter and
have no plain base (o with a stroke, the dotless i) are another. A word with a letter of the
phonetic alphabet is refused whatever the ledger writes. A mix with Latin letters only is let
through when an entry of the ledger writes the word, for an arm or a unit that is really spelled
so (Københavns); an input can plant a spelling, and then the word is let through by every rule. A
word wholly of one other alphabet is not refused, whichever of its letters the table holds. V5 and
V7 refuse these words while their list is closed. V9 refuses a word with a letter of the phonetic
alphabet in every state, and a word that mixes alphabets in every state when it can be a word that
V9 reads (a verdict word, a verb of Referee's, verdict, Referee, recommend in any form or a ship
word, of three letters or more: with each letter that is no ASCII letter taken for any letter it
spells one of them); any other mix, such as the microsecond (a Greek mu and an s), is refused only
while a list is closed. A text with a blank character is looked at in both readings, because a
blank can join two words into one that hides the shape of the other. A message prints the word as
the check reads it before the case is folded: after NFKC, with accents, voiced marks and every
other combining mark removed (Łódź is printed Łodz) and a Hangul syllable as its separate letters.

A message gives the reason of the first code the gates list (`gates.REASONS`, the sentences that
the report prints beside every code too) and then every code, so the model can act on the words and
a person can look the codes up. A message names each word it found once, and at most
MAX_PROBLEM_LINES of them; a sentence is read for the entries it cites once each (`distinct_cites`).
"""

from __future__ import annotations

import functools
import re
import unicodedata
from collections.abc import Callable
from dataclasses import replace

from analyst_iv_diagnose.draft import MAX_PROBLEM_LINES, DraftReport, Sentence
from analyst_iv_diagnose.figures import is_blank, readings, unescaped
from analyst_iv_diagnose.gates import REASONS, TABLE_NOT_SHOWN, Gates, shown_codes, table_not_shown
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.problems import Problem

# The words and phrases of a list are written in every form they take: a verb in its third person,
# past, participle and -ing form, a noun in the plural. "..." stands for up to three other words
# (take variant_b live). A phrase that begins another one stands before it ("driven by", "driven"),
# so that a message names the longer phrase.
CAUSAL_WORDS: tuple[str, ...] = (
    "caused",
    "causes",
    "cause",
    "causing",
    "drove",
    "drives",
    "driving",
    "driven by",
    "has driven",
    "have driven",
    "had driven",
    "driver of",
    "drivers of",
    "because",
    "due to",
    "owe to",
    "owes to",
    "owed to",
    "owing to",
    "thanks to",
    "led to",
    "leads to",
    "lead to",
    "leading to",
    "resulted in",
    "results in",
    "result in",
    "resulting in",
    "responsible for",
    "attributable to",
    "attributes to",
    "attributed to",
    "attributing to",
    "as a result of",
    "consequence of",
    "consequences of",
    "contributed to",
    "contributes to",
    "contribute to",
    "contributing to",
    "lifted",
    "lifts",
    "lifting",
    "boosted",
    "boosts",
    "boosting",
    "effect of",
    "effects of",
    "impact of",
    "impacts of",
    "impacts",
    "impacted",
    "impacting",
    "is why",
    "was why",
    "gave rise to",
    "gives rise to",
    "give rise to",
    "giving rise to",
    "given rise to",
)
SHIP_WORDS: tuple[str, ...] = (
    "roll ... out",
    "rolls ... out",
    "rolled ... out",
    "rolling ... out",
    "rollout",
    "rollouts",
    "roll outs",
    "launch",
    "launches",
    "launched",
    "launching",
    "relaunch",
    "relaunches",
    "relaunched",
    "relaunching",
    "go live",
    "goes live",
    "went live",
    "going live",
    "gone live",
    "take ... live",
    "takes ... live",
    "took ... live",
    "taken ... live",
    "taking ... live",
    "put ... live",
    "puts ... live",
    "putting ... live",
    "push ... live",
    "pushes ... live",
    "pushed ... live",
    "pushing ... live",
    "push ... out",
    "pushes ... out",
    "pushed ... out",
    "pushing ... out",
    "deploy",
    "deploys",
    "deployed",
    "deploying",
    "deployment",
    "deployments",
    "ship",
    "ships",
    "shipped",
    "shipping",
    "adopt",
    "adopts",
    "adopted",
    "adopting",
    "release",
    "releases",
    "released",
    "releasing",
    "enable",
    "enables",
    "enabled",
    "enabling",
    "promote",
    "promotes",
    "promoted",
    "promoting",
    "turn ... on",
    "turns ... on",
    "turned ... on",
    "turning ... on",
    "switch ... on",
    "switches ... on",
    "switched ... on",
    "switching ... on",
    "make it the default",
    "makes it the default",
    "made it the default",
    "making it the default",
    "go ahead",
    "goes ahead",
    "went ahead",
    "gone ahead",
    "going ahead",
    "proceed with",
    "proceeds with",
    "proceeded with",
    "proceeding with",
)
# The base form of a verb that an A/B report uses as a noun too (the lift, a boost, the drive, the
# impact, the effect) is a causal word only right after a modal verb or "to": "will lift" claims a
# cause, "the lift was 11 pp" reports one.
_NOUN_VERBS = ("lift", "drive", "boost", "impact", "effect")
_MODALS = ("will", "would", "can", "could", "may", "might", "shall", "should", "must", "to")

# What a sentence says the verdict is, by the verdict that each word says. Next to the word
# "verdict" any of these says it; next to the name Referee only the verbs do, because "Referee's
# sample ratio check is clear" says nothing about the verdict.
_VERDICT_WORDS: dict[str, tuple[str, ...]] = {
    "clear": ("clear", "clears", "cleared"),
    "caution": ("caution", "cautions", "cautioned"),
    "invalid": ("invalid", "invalidates", "invalidated"),
}
_REFEREE_VERBS: dict[str, tuple[str, ...]] = {
    "clear": ("clears", "cleared", "approves", "approved"),
    "invalid": ("invalidates", "invalidated"),
}

# To recommend, in every form it is written in: with ship wording up to five words after it, and
# after the name Referee, it says "recommends ship".
_RECOMMEND = (
    "recommend",
    "recommends",
    "recommended",
    "recommending",
    "recommendation",
    "recommendations",
)
# The words that V9 reads, of three letters or more: the words that say a verdict, the verbs of
# Referee's, verdict, the name Referee, the forms of recommend and the words of the ship phrases.
# (A word of two letters, such as "go" or "it", would be the shape of any unit, such as the delta
# of a time.)
_READ = frozenset(
    word
    for phrases in (
        *_VERDICT_WORDS.values(),
        *_REFEREE_VERBS.values(),
        _RECOMMEND,
        SHIP_WORDS,
        ("verdict", "verdicts", "referee"),
    )
    for phrase in phrases
    for word in phrase.split()
    if word.isalpha() and len(word) >= 3
)

# The figures of Referee's effect table that make a causal reading: the difference of a comparison,
# the two ends of its interval and its p values, as the unadjusted estimate and as the one adjusted
# for a covariate. The rates of the arms, the relative difference and the words of a row with no
# estimate are of the table too and show no effect. Where `computed.py` puts them in the ledger:
_EFFECT_FIGURE = re.compile(
    r"effect\.arms\[[0-9]+\]\.(?:adjusted\.)?(?:difference|ci_low|ci_high|p_value|adjusted_p_value)"
)

_BETWEEN_WORDS = r"[\s-]+"  # between the words of a phrase
_BETWEEN_PHRASES = r"[^\w.;]+"  # between two words of one clause
# What "..." stands for in a phrase: up to three words, none of them to or out, so that "turned out
# to depend on" is no phrase of turn ... on.
_GAP = rf"(?:{_BETWEEN_WORDS}(?!(?:to|out)(?!\w))\w+){{0,3}}?"


def _phrase(phrase: str) -> str:
    """A phrase as a regular expression: its words joined by whitespace or a hyphen, and "..." for
    up to three words."""
    pattern = ""
    for word in phrase.split():
        if word == "...":
            pattern += _GAP
        else:
            pattern += (_BETWEEN_WORDS if pattern else "") + re.escape(word)
    return pattern


def _alternatives(words: tuple[str, ...]) -> str:
    """The words and phrases as regular-expression alternatives."""
    return "|".join(map(_phrase, words))


def _pattern(words: tuple[str, ...], *more: str) -> re.Pattern[str]:
    """Whole words only; `more` are further alternatives."""
    return re.compile(rf"(?<!\w)(?:{'|'.join((_alternatives(words), *more))})(?!\w)")


def _verdicts(table: dict[str, tuple[str, ...]], **more: str) -> str:
    """The words of a table, a named group for each verdict, so that a match says which it says;
    `more` adds a pattern to the group of a verdict."""
    return "|".join(
        f"(?P<{verdict}>{'|'.join(filter(None, (_alternatives(words), more.get(verdict))))})"
        for verdict, words in table.items()
    )


def _within(words: int) -> str:
    """At most this many words, and no end of a sentence or clause, between two things."""
    return rf"(?:{_BETWEEN_PHRASES}\w+){{0,{words}}}?{_BETWEEN_PHRASES}"


# "The minimum detectable effect of 60%" names a number that a design registers and says nothing of
# a cause, so "effect of" and "effects of" right after "minimum detectable" are matched under this
# name, first, and then not reported (`_used`): the words after them are read as ever. A
# "detectable effect of" that is not the minimum one is an effect that was seen or not: it is read.
_DESIGN_VALUE = "design_value"
_CAUSAL = _pattern(
    CAUSAL_WORDS,
    rf"(?P<{_DESIGN_VALUE}>minimum{_BETWEEN_WORDS}detectable{_BETWEEN_WORDS}effects?"
    rf"{_BETWEEN_WORDS}of)",
    rf"(?:{'|'.join(_MODALS)}){_BETWEEN_WORDS}(?:{'|'.join(_NOUN_VERBS)})",
)
_SHIP = _pattern(SHIP_WORDS)

_RECOMMENDS_SHIP = rf"(?:{'|'.join(_RECOMMEND)})(?!\w){_within(5)}(?:{_alternatives(SHIP_WORDS)})"
_REFEREE = r"(?<!\w)referee(?!\w)"
_BY_REFEREE = rf"(?:by|per)(?!\w){_BETWEEN_PHRASES}(?:the(?!\w){_BETWEEN_PHRASES})?referee(?!\w)"
_NEAR_VERDICT = (
    re.compile(rf"(?<!\w)verdicts?(?!\w){_within(4)}(?:{_verdicts(_VERDICT_WORDS)})(?!\w)"),
    re.compile(rf"(?<!\w)(?:{_verdicts(_VERDICT_WORDS)})(?!\w){_within(2)}verdicts?(?!\w)"),
)
_REFEREE_SAYS = (
    # Referee cleared it; Referee has recommended shipping.
    re.compile(
        rf"{_REFEREE}{_within(2)}(?:{_verdicts(_REFEREE_VERBS, clear=_RECOMMENDS_SHIP)})(?!\w)"
    ),
    # It was cleared by Referee; cleared by the Referee; both reviews cleared it, per Referee.
    re.compile(rf"(?<!\w)(?:{_verdicts(_REFEREE_VERBS)})(?!\w){_within(4)}{_BY_REFEREE}"),
    # Shipping is recommended by Referee.
    re.compile(
        rf"(?<!\w)(?P<clear>(?:{_alternatives(SHIP_WORDS)}){_within(5)}recommended)(?!\w)"
        rf"{_BETWEEN_PHRASES}{_BY_REFEREE}"
    ),
)
# The full stop of an abbreviation and the point of a number do not end a search.
_ABBREVIATION = re.compile(r"(?<!\w)(?:i\.e|e\.g|vs|approx|etc|cf)\.|(?<=\d)\.(?=\d)")

# Letters that a reader takes for the Latin letter of the lists, by that letter (Cyrillic, Greek).
_LOOK_ALIKES = {
    "a": "\u0430\u03b1",  # Cyrillic a, Greek alpha
    "c": "\u0441",  # Cyrillic es
    "d": "\u0501",  # Cyrillic komi de
    "e": "\u0435",  # Cyrillic ie
    "h": "\u04bb",  # Cyrillic shha
    "i": "\u0456\u03b9",  # Cyrillic i, Greek iota
    "k": "\u043a\u03ba",  # Cyrillic ka, Greek kappa
    "l": "\u04cf",  # Cyrillic palochka
    "o": "\u043e\u03bf",  # Cyrillic o, Greek omicron
    "p": "\u0440\u03c1",  # Cyrillic er, Greek rho
    "s": "\u0455",  # Cyrillic dze
    "u": "\u03c5",  # Greek upsilon
    "v": "\u03bd",  # Greek nu
    "w": "\u051d",  # Cyrillic we
    "y": "\u0443",  # Cyrillic u
}
# Hyphen, figure dash, en and em dash, horizontal bar and the minus sign. The non-breaking hyphen
# (U+2011) is the hyphen after NFKC, so it needs no entry.
_HYPHENS = "\u2010\u2012\u2013\u2014\u2015\u2212"
_SAME = str.maketrans(
    {alike: latin for latin, alikes in _LOOK_ALIKES.items() for alike in alikes}
    | dict.fromkeys(_HYPHENS, "-")
)
# Capitals that are drawn like a Latin capital, whose lower case is no look-alike or another one
# (the lower case of Greek nu is a nu, which looks like a v), by that capital. They are read before
# the case is folded. The other Cyrillic and Greek capitals that look like a Latin one (A, C, E, I,
# K, O, P, S and Y) fold to a letter that the table above holds, and no listed word has a j, an x
# or a z.
_CAPITAL_LOOK_ALIKES = {
    "B": "\u0412\u0392",  # Cyrillic ve, Greek beta
    "E": "\u0395",  # Greek epsilon
    "H": "\u041d\u0397",  # Cyrillic en, Greek eta
    "M": "\u041c\u039c",  # Cyrillic em, Greek mu
    "N": "\u039d",  # Greek nu
    "T": "\u0422\u03a4",  # Cyrillic te, Greek tau
    "Y": "\u03a5",  # Greek upsilon
}
_CAPITALS = str.maketrans(
    {alike: latin for latin, alikes in _CAPITAL_LOOK_ALIKES.items() for alike in alikes}
)
# Letters that NFKC would cut or leave alone, read first as the Latin letters they are drawn as. The
# Latin letters that are symbols (a letter in brackets, in a circle or a square, crossed, or half
# of a flag) and the squares of two to four letters (a negative squared AB, a squared NG) are found
# by their names in the two blocks of enclosed letters and digits: NFKC leaves most of them alone
# and turns one in brackets into three characters ("(s)"). NFKC cuts four letters in two, a letter
# and a mark that is no combining mark: l with a middle dot (also capital), n with a preceding
# apostrophe and a with a right half ring. A square of more than four letters or of several words
# (a squared LOSSLESS, UP WITH EXCLAMATION MARK, HI-RES) is not read.
_SYMBOL_LETTER = re.compile(
    r"(?:LATIN (?:CAPITAL|SMALL) LETTER|SYMBOL LETTER) ([A-Z])$|SQUARED ([A-Z]{2,4})$"
)
_DRAWN_AS = str.maketrans(
    {
        symbol: found[1] or found[2]
        for symbol in map(chr, (*range(0x2460, 0x2500), *range(0x1F100, 0x1F200)))
        if (found := _SYMBOL_LETTER.search(unicodedata.name(symbol, "")))
    }
    | {"\u013f": "L", "\u0140": "l", "\u0149": "n", "\u1e9a": "a"}
)
# The blocks of the phonetic and IPA letters: Latin letters (small capitals, turned and barred
# letters) that can spell a whole word with no plain letter in it.
_PHONETIC = ((0x250, 0x2AF), (0x1D00, 0x1DBF), (0x2C60, 0x2C7F), (0xA720, 0xA7FF), (0xAB30, 0xAB6F))
_WORD = re.compile(r"[^\W\d_]+")  # a run of letters
_LATINS = {"LATIN", "LATIN-WITHOUT-BASE"}
# The names of Han letters start with CJK; kana, zhuyin and the marks that go with Han letters (the
# iteration mark) are written in one word with them, so their names, which start so, are CJK too.
_WRITTEN_WITH_HAN = ("HIRAGANA", "KATAKANA", "IDEOGRAPHIC", "BOPOMOFO")

_Known = Callable[[], set[str]]  # the words that the entries of the ledger write, once asked for


def _normal(text: str, blank: str = "") -> str:
    """The text as a reader sees its letters: character references decoded, a letter that NFKC would
    cut or leave alone the letter it is drawn as, NFKC, a blank character read as `blank` (nothing,
    or a space) and no combining mark (an accent does not make another letter)."""
    folded = unicodedata.normalize("NFKC", unescaped(text).translate(_DRAWN_AS))
    kept = []
    for char in unicodedata.normalize("NFD", folded):
        if is_blank(char):
            kept.append(blank)
        elif unicodedata.category(char) not in ("Mn", "Mc", "Me"):
            kept.append(char)
    return "".join(kept)


def _lowered(text: str) -> str:
    """A text in lower case, its look-alikes the Latin letters and its dashes the hyphen they look
    like. A capital that looks like a Latin one is read first: folded, it is another letter."""
    return text.translate(_CAPITALS).casefold().translate(_SAME)


# The marks of Markdown emphasis: underscores, asterisks, tildes and back ticks, in a run.
_MARKS = re.compile(r"[*_~`]+")


def _unmarked(text: str) -> str:
    """The text with each run of emphasis marks a run of spaces, unless it stands between two
    letters or digits, where it is part of a name (variant_b, ship_it). A word is looked for as
    whole, and an underscore is a letter of a word to a regular expression while an asterisk breaks
    the words of a phrase, so `_ship_`, `**due** to` and `roll _out_` would hide what they say.
    The figures read the underscores of emphasis in the same way."""

    def space(run: re.Match[str]) -> str:
        before, after = text[run.start() - 1 : run.start()], text[run.end() : run.end() + 1]
        return run[0] if before.isalnum() and after.isalnum() else " " * len(run[0])

    return _MARKS.sub(space, text)


def _plain(text: str, blank: str = "") -> str:
    """The text as a word is looked for in it: normal, its emphasis marks as spaces, then in lower
    case with its look-alikes."""
    return _lowered(_unmarked(_normal(text, blank)))


def _readings(sentence: Sentence) -> list[str]:
    """The plain texts that a word is looked for in: the text of a sentence and its test, each in
    every reading of its blank characters."""
    return [
        _plain(field, blank)
        for field in (sentence.text, sentence.test or "")
        for blank in readings(field)
    ]


def _alphabet(letter: str) -> str:
    """The alphabet of a letter: the first word of its Unicode name (LATIN, CYRILLIC, GREEK,
    ARMENIAN, ...), except that Han, kana and zhuyin, which are written together in one word, are
    CJK, a Latin letter of the phonetic blocks is PHONETIC and any other Latin letter that is no
    ASCII letter (o with a stroke, the dotless i) is LATIN-WITHOUT-BASE: the accents are off by now,
    so no ASCII letter is its base."""
    name = unicodedata.name(letter, "?").split()[0]
    if name.startswith(_WRITTEN_WITH_HAN):
        return "CJK"
    if name != "LATIN" or letter.isascii():
        return name
    if any(low <= ord(letter) <= high for low, high in _PHONETIC):
        return "PHONETIC"
    return "LATIN-WITHOUT-BASE"


def _ledger_words(ledger: Ledger) -> set[str]:
    """The words, in lower case, that the labels and texts of the entries write."""
    return {
        word.casefold()
        for entry in ledger
        for text in (entry.label, entry.text)
        for word in _WORD.findall(_normal(text))
    }


def _odd_words(
    sentence: Sentence, known: _Known, *, every_reading: bool = False
) -> tuple[list[str], list[str]]:
    """The words of a sentence (and of its test), as the sender wrote them, that can hide a listed
    word: those with a letter of the phonetic alphabet, and those that mix alphabets: the letters of
    the word are of two alphabets and still are once the look-alikes of the table are the Latin
    letters they look like. That does not count when the letters differ in Latin letters only and
    an entry of the ledger writes the word. The words are those of the text with its blank
    characters removed, which holds every word that a blank cuts in two; with `every_reading`
    also those of the text with each as a space."""
    phonetic, mixed = [], []
    for field in (sentence.text, sentence.test or ""):
        for blank in readings(field) if every_reading else ("",):
            for word in _WORD.findall(_normal(field, blank)):
                alphabets = {_alphabet(letter) for letter in word}
                alike = {_alphabet(letter) for letter in _lowered(word)}
                if "PHONETIC" in alphabets:
                    phonetic.append(word)
                elif len(alphabets) > 1 and len(alike) > 1:
                    if alike != _LATINS or word.casefold() not in known():
                        mixed.append(word)
    return phonetic, mixed


def _can_be_read(word: str) -> bool:
    """Whether a word that mixes alphabets can be one of the words that V9 reads: it has a letter
    of one, and is that word but for letters that are no ASCII letters, each of which can stand for
    any letter (a look-alike that no table holds, such as the Greek lunate sigma for a c)."""
    plain = _plain(word)
    return any(
        len(read) == len(plain)
        and any(a == b for a, b in zip(plain, read, strict=True))
        and all(a == b or not a.isascii() for a, b in zip(plain, read, strict=True))
        for read in _READ
    )


def _used(pattern: re.Pattern[str], sentence: Sentence) -> list[str]:
    """The listed words a sentence uses, with one space inside a phrase: its text, then its test."""
    return [
        " ".join(match.group().split())
        for plain in _readings(sentence)
        for match in pattern.finditer(plain)
        if match.lastgroup != _DESIGN_VALUE
    ]


def _quoted(words: list[str]) -> str:
    """The words in quotes, each once: the first MAX_PROBLEM_LINES of them, then how many more."""
    distinct = list(dict.fromkeys(words))
    shown = ", ".join(f"'{word}'" for word in distinct[:MAX_PROBLEM_LINES])
    rest = len(distinct) - MAX_PROBLEM_LINES
    return shown + (f" and {rest} more" if rest > 0 else "")


def _why(gates: Gates, blockers: tuple[str, ...]) -> str:
    """The reason of the first code in words, then every code that may be said: while the effect
    table is not shown, not those that read it (`gates.shown_codes`; a verdict that withholds the
    effect is invalid, and `verdict_invalid` is always listed)."""
    codes = shown_codes(gates, blockers)
    return f"{REASONS[codes[0]]} ({', '.join(codes)})"


def _left_out(gates: Gates) -> str:
    """What a message adds while codes are left out of `_why`: the sentence that the report's Ship
    line says in their place."""
    return f". {TABLE_NOT_SHOWN}" if table_not_shown(gates) else ""


def _hides(
    sentence: Sentence,
    known: _Known,
    what: str,
    can_hide: Callable[[str], bool] | None = None,
) -> list[str]:
    """A line for the words that can hide a word that a rule reads (`what` says which). With
    `can_hide`, of the words that mix alphabets only those that it holds are named, and a text with
    a blank character is read both ways: a blank can join two words into one that hides the shape
    of the other."""
    phonetic, mixed = _odd_words(sentence, known, every_reading=can_hide is not None)
    if can_hide is not None:
        mixed = list(filter(can_hide, mixed))
    found = []
    if phonetic:
        found.append(
            f"a word has letters of the phonetic alphabet ({_quoted(phonetic)}): "
            "write it with ordinary letters"
        )
    if mixed:
        found.append(
            f"a word mixes alphabets ({_quoted(mixed)}), which can hide {what}; "
            "write every word in one alphabet"
        )
    return found


def _cites_effect(sentence: Sentence, ledger: Ledger) -> bool:
    """Whether a sentence cites an effect: a figure that code computed at one of the places of
    `_EFFECT_FIGURE`. The place of any other entry is what a sender or a model wrote (a header, the
    region of a picture), so it says nothing of the table."""
    entries = (ledger.get(cite) for cite in sentence.distinct_cites)
    return any(
        entry is not None
        and entry.trust == "computed"
        and _EFFECT_FIGURE.fullmatch(entry.location) is not None
        for entry in entries
    )


def _causal(sentence: Sentence, ledger: Ledger, gates: Gates, known: _Known) -> list[str]:
    """V5: no causal wording or claim while closed; while open, flagged and resting on an effect."""
    words = _used(_CAUSAL, sentence)
    if gates.causal_allowed:
        found = []
        if words and sentence.claim != "causal":
            found.append(
                f"causal wording ({_quoted(words)}) needs claim causal; set claim to causal, or "
                "say what differed instead"
            )
        if (words or sentence.claim == "causal") and not _cites_effect(sentence, ledger):
            found.append(
                "a causal reading cites no figure of Referee's effect table: cite the difference, "
                "an end of its interval or its p value, since a paragraph or the statement that "
                "assignment was random shows no effect"
            )
        return found
    why = _why(gates, gates.causal_blockers)
    found = []
    if words:
        found.append(
            f"causal wording ({_quoted(words)}) is not allowed: {why}; "
            "say what differed, not what caused it"
        )
    if sentence.claim == "causal":
        found.append(f"claim is causal, which is not allowed: {why}; set claim to descriptive")
    return found + _hides(sentence, known, "a causal word")


def ship_wording(sentence: Sentence) -> list[str]:
    """The words of `SHIP_WORDS` that a sentence uses, in its text and in its test, as V7 reads
    them (each in the form it was written, with one space inside a phrase). V7 refuses them while
    ship is closed; the report prints what a ship rests on whenever a kept sentence has one."""
    return _used(_SHIP, sentence)


def _ship(sentence: Sentence, gates: Gates, known: _Known) -> list[str]:
    """V7: while ship is closed, no ship action and no ship wording in any other sentence."""
    if gates.ship_allowed:
        return []
    why, left_out = _why(gates, gates.ship_blockers), _left_out(gates)
    if sentence.action == "ship":
        return [f"ship is not allowed: {why}{left_out}"]
    if words := ship_wording(sentence):
        return [
            f"ship wording ({_quoted(words)}) is not allowed while ship is closed: {why}; "
            f"write the sentence without that wording{left_out}"
        ]
    return _hides(sentence, known, "a ship word")


def _says(text: str) -> list[tuple[str, str]]:
    """Each verdict word of a plain text that stands near "verdict" or goes with Referee's name,
    with the verdict it says."""
    text = _ABBREVIATION.sub(lambda match: match[0].replace(".", ""), text)
    return [
        (" ".join(match[verdict].split()), verdict)
        for pattern in (*_NEAR_VERDICT, *_REFEREE_SAYS)
        for match in pattern.finditer(text)
        if (verdict := match.lastgroup)
    ]


def _verdict(sentence: Sentence, gates: Gates, known: _Known) -> list[str]:
    """V9: a sentence that names a verdict names the one that there is. The verdict is always
    known, so this rule also looks for the words that hide a listed word in any state."""
    wrong = [
        word
        for plain in _readings(sentence)
        for word, verdict in _says(plain)
        if verdict != gates.verdict
    ]
    found = []
    if wrong and gates.verdict == "none":
        found.append(
            f"verdict wording ({_quoted(wrong)}) is not allowed: no Referee review ran, so there "
            "is no verdict; say what the table shows"
        )
    elif wrong:
        found.append(
            f"verdict wording ({_quoted(wrong)}) does not match Referee's verdict, which is "
            f"{gates.verdict}; name that verdict, or leave the verdict out"
        )
    return found + _hides(sentence, known, "a verdict word", _can_be_read)


# A sentence with nothing in it, for the words of a text that is no sentence to be looked for as
# those of a sentence are.
_NO_SENTENCE = Sentence(
    id="value",
    section="observations",
    text="",
    cites=(),
    from_image=False,
    label=None,
    test=None,
    claim="descriptive",
    action=None,
)


def wording_faults(text: str, ledger: Ledger) -> list[str]:
    """What a text that no sentence carries may not hold, the one check that reads such a text: a
    descriptive value that the model registers as its own, which the mapping is given this check
    for as it is given Referee's check of a spec. No state of the gates lets such a text say a
    cause, a ship or a verdict, so the words that V5, V7 and V9 refuse while their lists are closed
    are refused in it always (a verdict word whichever verdict there is), and so is every word that
    mixes alphabets once the look-alikes are read as Latin letters, or has a letter of the phonetic
    alphabet, which can hide one: a place name with a letter that has no plain base (Łódź,
    Kırklareli, Københavns) is refused unless the ledger writes it, as in a sentence, while a word
    with a Cyrillic а or М in a Latin word (Plаyers, Мobile) is read as the Latin word and passes.
    One line for each kind of word, naming its words as the check prints them (see the module
    docstring); none when the text holds none."""
    held = replace(_NO_SENTENCE, text=text)
    known = functools.cache(lambda: _ledger_words(ledger))
    phonetic, mixed = _odd_words(held, known)
    verdicts = [word for plain in _readings(held) for word, _ in _says(plain)]
    return [
        f"{kind} ({_quoted(words)})"
        for kind, words in (
            ("causal wording", _used(_CAUSAL, held)),
            ("ship wording", _used(_SHIP, held)),
            ("verdict wording", verdicts),
            ("a word with letters of the phonetic alphabet", phonetic),
            ("a word that mixes alphabets", mixed),
        )
        if words
    ]


def check_claims(report: DraftReport, ledger: Ledger, gates: Gates) -> tuple[Problem, ...]:
    """Return one Problem per violation of V5, V7 or V9, each with where = the sentence id."""
    known = functools.cache(lambda: _ledger_words(ledger))
    return tuple(
        Problem(code=code, where=sentence.id, message=message)
        for sentence in report.sentences
        for code, messages in (
            ("V5", _causal(sentence, ledger, gates, known)),
            ("V7", _ship(sentence, gates, known)),
            ("V9", _verdict(sentence, gates, known)),
        )
        for message in messages
    )
