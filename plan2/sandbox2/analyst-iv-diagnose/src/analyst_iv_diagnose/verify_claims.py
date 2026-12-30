# Origin: slice 1's verify_claims.py as its plan tree wrote it (commit d9a6907; not on main): the
# block `analyst-iv/src/analyst_iv/verify_claims.py`, lines 21758 to 22557 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: _BETWEEN_WORDS, _GAP, _phrase, _alternatives, _pattern, _HYPHENS, _SAME,
# _CAPITAL_LOOK_ALIKES, _CAPITALS, _SYMBOL_LETTER, _DRAWN_AS, _normal, _lowered, _MARKS, _unmarked,
# _plain, _quoted.
# Adapted here: _readings (the text of a sentence, which has no test), _used (one reading; no
# design value), check_claims (the word classes of the contract: one problem line for each),
# _LOOK_ALIKES (the letters x, j, g, q, r and the dotless i are added).
# Left out here: CAUSAL_WORDS, SHIP_WORDS, _NOUN_VERBS, _MODALS, _VERDICT_WORDS, _REFEREE_VERBS,
# _RECOMMEND, _READ, _EFFECT_FIGURE, _BETWEEN_PHRASES, _verdicts, _within, _DESIGN_VALUE, _CAUSAL,
# _SHIP, _RECOMMENDS_SHIP, _REFEREE, _BY_REFEREE, _NEAR_VERDICT, _REFEREE_SAYS, _ABBREVIATION,
# _PHONETIC, _WORD, _LATINS, _WRITTEN_WITH_HAN, _Known, _alphabet, _ledger_words, _odd_words,
# _can_be_read, _why, _left_out, _hides, _cites_effect, _causal, ship_wording, _ship, _says,
# _verdict, _NO_SENTENCE, wording_faults (they read Referee's verdict and the gates of an A/B
# test, or the words that mix alphabets).
# New here: WordClass, WORD_CLASSES, _LEMMAS, _LEMMA_OF, _UNUSUAL, _AFTER, _AFTER_KINDS,
# _OWN_KINDS, _LOOSE, _FIT, _AGREE, _SIGN, _AT_A_FIGURE, _CHANGES, _PREMISE_STATS,
# _FAULTS, _SEARCH, _COMPOUNDS, _RERUN, _HOLDING, _EFFECTS, _DATE, _BEFORE_FIGURE, _FROM, _TO,
# _Line, _stat, _effect_cited, _words, _said, _registered, _series, _declared,
# _parameter, _faults, _unusual, _fit, _shares, _event_lemmas, _named_checks, _causes, _contrary,
# _directions, _premise_cite, _agreement, _read, _lines, _COINCIDENCE, _ABSENCE, _ENUMERATION,
# _FRAME_PHRASES, _about_an_event, _singling, _absence, _lifecycle, _HYPOTHESIS_ONLY, _REVERSAL,
# _DISTINGUISHABLE, _BINOMIAL, _STEM, _CONTRACTION, _NEGATORS, _INTERVAL, _UNOBSERVED,
# _EFFECT_WORDS, _unobserved, _against, _negated, _distinguishable, _hidden.
"""Check 4: the words of a sentence (D6, D8, D9, D10, D12, D13, D14, D15, D18 and D19; the word
classes of the contract).

A sentence is read as a person reads it. Character references are written out, a letter that is a
symbol (a Latin letter in a box, a circle or brackets, or half of a flag) or that NFKC would cut in
two is the letter it is drawn as, NFKC is applied, accents and every other combining mark are
removed, the marks of Markdown emphasis (underscores, asterisks, tildes and back ticks) are spaces
unless they stand between two letters or digits (a name such as variant_b keeps its underscore), a
capital that looks like a Latin one is read as it, case is folded, and every dash is a hyphen. A
character that draws as nothing or as a blank (`figures.is_blank`) may stand inside a word or in
place of the space between two words, so a text that holds one is read twice (`figures.readings`),
once with each such character removed and once with each as a space, and a listed word found in
either reading is found. One blank inside a word and another for the space between two words are
read as neither, so a sentence that holds a blank character is refused (`hidden character`), the
quotations of a premise sentence apart. The words of a phrase are separated by whitespace or a
hyphen, and `...` stands in a phrase for up to three words, none of them `to` or `out`. A word is
found whole only.

What a class is searched in is the sentence without two things: in a `premise` sentence the
quotations that are a verbatim snippet of a cited brief paragraph (the quotations that check 2
reads in the same way); and the registered phrases (the compounds `mix effect`, `rate effect`,
`volume effect`, `numerator effect` and `denominator effect`, `rerun when <ISO date> is complete`,
the words of the counterfactual form `holding <factor> at its two-period average, <metric> would
have <risen, fallen or changed> by <figure>` when the sentence cites a rate, mix, numerator or
denominator effect, which leaves `<factor>` and `<metric>` to be searched like any other words,
and the range phrases). The classes are searched in the order of the contract: causal wording,
confidence words, quantifiers, counterfactual words, equivalence words, noise words, the range
phrases, the comparatives of a sentence that cites a `range` entry, the time words and the
forecast words.

The words of the mix and rate class are refused in a sentence that cites a rate, mix, numerator or
denominator effect or that writes `mix effect` or `rate effect` (in the plural and in any case),
and are read before the compounds are removed, so that `no mix effect` is refused (D10). Of the
retention class (D19), `cohort quality` and `the release hit everyone` stand in kind `hypothesis`
only. `distinguishable from sampling noise`, `not distinguishable from sampling noise` (`not-` too)
and `binomial noise only` are registered phrases that cite the three interval entries of the
declared segment; the first two also write `binomial noise only`, cite the `k` and `m` of the
looks and are refused beside a contrast. They are read against the interval too: `distinguishable`
needs both ends of it on one side of 0 and the negation needs the interval to hold 0 (the printed
ends decide, as the gates read them), and neither stands where the cell of the interval is
provisional or not yet observable. A word of the stem `distinguish` (`indistinguishable`,
`distinguished`, `non-distinguishable`) stands only inside the first two, in a sentence that cites a
retention or a contrast entry, and a denial is written `not distinguishable from sampling noise`
alone: `n't` is read as `not`, and a negator (`not`, `never`, `hardly`, `barely`, `scarcely`,
`neither`, `without`, `cannot`, `no longer`) in the three words before the phrase is refused,
whatever the interval says. Other words for what the interval shows (`excludes zero`, `sampling
error`, `chance`) are no listed words and pass. The reversal form `although the rate rose in both
<noun>` is registered too (D10); check 3 reads what it cites.

`unusual` and `unusually` are allowed only beside `larger than all N earlier changes`, and only when
the smallest p of the declared series is at most `p_min_act`. The five after-words of the time
class are refused in the kinds `coincides`, `hypothesis` and `acts`, and elsewhere unless the
sentence holds an ISO date; the five when-words are refused in every kind.

A range phrase is allowed only when the `range` entry of the declared series (the metric, window
and segment of the sentence, and the age that a retention sentence declares) and a `looks` entry
are cited. `larger than all N earlier changes` needs the position `beyond_all` and `measured from
the median of the N and this change, M`, with M the `median` entry cited, written as the entry
prints it; `within the range of the N earlier changes` needs the position `within`; `cannot be
judged: history too short` needs an `n` below `n_min`. N is the `n` entry, and the first two write
`the smallest p this check can give` with the `p_min` entry cited. At the position `edge` neither
phrase is allowed. `K of M looks exceeded` has no position of its own, and stands
without a range entry where the sentence cites the `k` and `m` entries of the looks; K is the `k`
entry and M the `m` entry, in that order. In a sentence that cites a `looks` entry the word `look`
or `looks` stands only in that phrase.

The verdict, proof and refutation words are refused in every sentence (D14). The fit words are
refused too (D15), but `is consistent with` is allowed in kind `coincides` and `matches` and `agrees
with` in a `premise` sentence. A share word (`accounts for`, `is concentrated in`, `offsets`) is
allowed only in kind `accounts` and with a `split` entry cited (D9); so is a coincidence word
(`coincides with`, `is consistent with`, `is one of`, `precedes`), which the frames of an event
sentence also hold (D13).

A sentence is about an event when it declares one or cites an `event` entry. In such a sentence
the frames of D13 are registered phrases, as the range phrases are (`precedes the onset of`, `is
one of N listed events`, `N days after the onset of` and the last words of the filter, `a cause
that is not logged cannot be found`), and a singling-out word (`only`, `sole`, `single`, `alone`,
`no other`, `uniquely`, `unique`, `lone`) is refused. In every other sentence `the only` is
refused, but for the enumeration `S is the only <noun> that fell` of D5. An absence form (`no
listed event`, `nothing in the log` and the other six of the contract) is refused unless the
sentence cites `candidates.n_on_onset_day` and it reads 0.

A cause word of the closed world (D12) is a form of one lemma of a table of six classes, one for
each cause kind. It is allowed when the declared event, whose entry the sentence cites, writes a
form of the same lemma in its kind (an underscore read as a space) or in its description; in kind
`hypothesis` or `acts` when the lemma is of the class of the sentence's `cause_kind`; and when it
is part of the short name of a data check that the sentence cites or that a cited `gate.unread`
entry lists. These are the event's own words, and no class but this one has any: a description that
holds `caused`, `due to` or `after` allows none of them, and no other event's text allows a word.
The line says `without an event` when the sentence cites no event.

A direction word (D6) is read against the first of these that the sentence gives: the figure right
after it (its sign, as written, and for the words that check 2 does not read, the sign of the cited
entry that holds the magnitude); the order of the figures of `from A to B` after it; every cited
`rate_term_pp`; the change entry of the declared segment, which must be cited (an enumeration
`S is the only platform that fell` reads it too). `up`, `down`, `above`, `below`, `higher`,
`lower`, `fall(s)` and `rise(s)` are read only beside a figure, and are nouns elsewhere.

An agree word (`is right`, `is correct`, `agrees`, `matches`) or a disagree word (`is wrong`, `is
incorrect`, `differs`, `overstates`, `understates`, `is off`) stands only in a `premise` sentence
whose cites are the brief's paragraphs, `premise.size_*`, `premise.direction_*`,
`premise.other_metric_*`, `movement` and the retention `definition`, and needs a cited agreement
entry that says `yes` (`no` for a disagree word) (D18).

A problem line starts with the words that name its fault, which the rows of the rules assert. It
names each word found once, in lower case as the check read it, at most MAX_PROBLEM_LINES of them
and then how many more. A sentence has at most MAX_PROBLEM_LINES lines and then one that counts
the rest. A message quotes only listed words, the range phrase it refuses, the code points of the
blank characters and the n, p_min and position of the entry of the series it names.

Not read: a small capital, a word written in an alphabet whose look-alike letters are in no table,
a digit for a letter (sh1p) and a digit glued to a word (cause2) can still hide a listed word. The
lists are those of the contract; a word that is not listed is not refused.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Final

from analyst_iv_diagnose.draft import (
    MAX_PROBLEM_LINES,
    ClosedSets,
    DraftReport,
    Sentence,
    more_lines,
)
from analyst_iv_diagnose.figures import (
    Figure,
    agrees,
    entry_figures,
    is_blank,
    readings,
    scan,
    scanned_text,
    unescaped,
)
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.premise import DOWN_WORDS, UP_WORDS
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.quality import SHORT_NAMES
from analyst_iv_diagnose.verify_figures import _DIRECTION as _READ_BY_CHECK_2
from analyst_iv_diagnose.verify_figures import _without_quotations


@dataclass(frozen=True, kw_only=True)
class WordClass:
    """One class of words and the rules it serves."""

    rules: tuple[str, ...]  # the rule ids that refuse its words
    forms: tuple[str, ...]  # the word forms, as data; filled from the contract's lists


# The 17 classes, in the order of the contract. The Causal row and the closed world are tables of
# lemmas, here one line for each, every form written out; the others are written as the contract
# lists them.
# fmt: off
# The two forms of the retention class that stand in kind `hypothesis` only (D19).
_HYPOTHESIS_ONLY: Final = ("cohort quality", "the release hit everyone")
# The closed world (D12): the lemmas of each cause kind's class and their forms, in lower case.
_LEMMAS: Final[Mapping[str, Mapping[str, tuple[str, ...]]]] = {
    "release_content": {
        "release": ("release", "releases", "released", "releasing"),
        "update": ("update", "updates", "updated", "updating"),
        "patch": ("patch", "patches", "patched", "patching"),
        "rollout": ("rollout", "rollouts", "roll out", "rolls out", "rolled out", "rolling out"),
        "launch": ("launch", "launches", "launched", "launching"),
        "version": ("version", "versions"),
        "redesign": ("redesign", "redesigns", "redesigned", "redesigning"),
        "onboarding": ("onboarding",),
        "tutorial": ("tutorial", "tutorials"),
        "feature": ("feature", "features"),
        "ship": ("ship", "ships", "shipped", "shipping"),
        "deploy": ("deploy", "deploys", "deployed", "deploying"),
        "push": ("push", "pushes", "pushed", "pushing"),
        "build": ("build", "builds"),
        "go live": ("go live", "goes live", "went live", "going live"),
    },
    "acquisition": {
        "acquisition": ("acquisition",),
        "advertising": ("advertising", "advertisement", "advertisements"),
        "store featuring": ("store featuring",),
    },
    "campaign": {
        "campaign": ("campaign", "campaigns"),
        "promotion": ("promotion", "promotions"),
        "sale": ("sale", "sales"),
        "offer": ("offer", "offers", "offered", "offering"),
        "discount": ("discount", "discounts", "discounted"),
        "live event": ("live event", "live events"),
    },
    "holiday": {
        "holiday": ("holiday", "holidays"),
        "season": ("season", "seasons", "seasonal"),
        "payday": ("payday", "paydays"),
    },
    "instrumentation": {
        "sdk": ("sdk", "sdks"),
        "tracking change": ("tracking change", "tracking changes"),
        "logging": ("logging",),
        "bug": ("bug", "bugs"),
        "bots": ("bot", "bots"),
        "telemetry": ("telemetry",),
        "definition change": ("definition change", "definition changes"),
    },
    "other_external": {
        "outage": ("outage", "outages"),
        "news": ("news",),
        "competitor": ("competitor", "competitors"),
    },
}
WORD_CLASSES: Final[Mapping[str, WordClass]] = {
    "causal": WordClass(
        rules=("D14",),
        forms=(
            "cause", "causes", "caused", "causing",
            "drive", "drives", "drove", "driven", "driving", "driven by",
            "due to",
            "because", "because of",
            "owing to",
            "thanks to",
            "lead to", "leads to", "led to", "leading to",
            "result in", "results in", "resulted in", "resulting in",
            "responsible for",
            "attribute to", "attributes to", "attributed to", "attributing to", "attributable to",
            "contribute to", "contributes to", "contributed to", "contributing to",
            "as a result",
            "in response to",
            "stem from", "stems from", "stemmed from", "stemming from",
            "trigger", "triggers", "triggered", "triggering",
            "blame", "blames", "blamed", "blaming", "culprit",
            "is behind", "are behind", "was behind", "were behind", "being behind",
            "explain", "explains", "explained", "explaining", "explained by",
            "the reason", "is why",
            "lift", "lifts", "lifted", "lifting",
            "boost", "boosts", "boosted", "boosting",
            "effect of", "impact of",
            "give rise to", "gives rise to", "gave rise to", "giving rise to",
            "come from", "comes from", "came from", "coming from",
            "hurt", "hurts", "hurting",
            "reduce", "reduces", "reduced", "reducing",
            "associated with", "linked to", "tied to",
            "suggest", "suggests", "suggested", "suggesting",
            "involved in",
            "point to", "points to", "pointed to", "pointing to",
        ),
    ),
    "confidence": WordClass(
        rules=("D14",),
        forms=(
            "likely", "unlikely", "probably", "probable", "plausible", "plausibly", "clearly",
            "certainly", "surely", "obviously", "undoubtedly", "evidently", "apparently",
            "presumably", "definitely",
        ),
    ),
    "quantifier": WordClass(
        rules=("D6",),
        forms=(
            "most", "mostly", "largely", "almost", "nearly", "all of", "half", "a few", "each",
            "every", "sharp", "sharply", "slight", "slightly", "large", "small", "big", "flat",
            "majority", "minority", "nobody", "no one", "none of", "good", "bad", "poor", "healthy",
            "strong", "weak", "benchmark", "typical", "minor", "major", "dominant", "dominated",
            "dominates", "largest", "biggest", "both",
        ),
    ),
    "counterfactual": WordClass(
        rules=("D6",),
        forms=(
            "expected", "normally", "would", "without", "otherwise", "absent",
        ),
    ),
    "equivalence": WordClass(
        rules=("D6",),
        forms=(
            "unchanged", "stable", "steady", "no change", "no effect", "no difference", "clean",
            "fine", "unaffected", "no bots", "no tracking change", "the same as", "complete",
            "stayed the same", "held at", "sound", "intact", "normal", "did not change",
            "did not move", "barely", "held up", "not affected", "nothing happened", "no sign of",
        ),
    ),
    "noise": WordClass(
        rules=("D8",),
        forms=(
            "real", "significant", "significantly", "anomaly", "anomalous", "abnormal",
            "abnormally", "spike", "spiked", "plunge", "plunged", "noise", "noisy", "trend",
            "trending", "outlier", "surge", "surged", "unprecedented", "unusual", "unusually",
        ),
    ),
    "range_phrases": WordClass(
        rules=("D8",),
        forms=(
            "than", "more", "less", "least", "larger", "greater", "bigger", "deeper", "steeper",
            "further", "farther", "higher", "lower", "greatest", "deepest", "steepest", "smallest",
            "lowest", "highest", "best", "worst", "beyond", "outside", "inside", "exceed",
            "exceeds", "exceeded", "exceeding", "record", "ever", "never", "any earlier",
            "every earlier", "all earlier", "no earlier",
        ),
    ),
    "time": WordClass(
        rules=("D6",),
        forms=(
            "after", "following", "since", "afterwards", "subsequently", "when", "once", "whenever",
            "as soon as", "at the time",
        ),
    ),
    "forecast": WordClass(
        rules=("D6",),
        forms=(
            "will", "going forward", "continues", "continue to", "is falling", "is rising",
            "keeps falling", "next week", "extrapolate",
        ),
    ),
    "verdict": WordClass(
        rules=("D14", "D15"),
        forms=(
            "verdict", "referee", "cleared", "approved", "confirm", "confirms", "confirmed",
            "prove", "proves", "proved", "proven", "demonstrate", "demonstrates", "demonstrated",
            "contradict", "contradicts", "contradicted", "refute", "refutes", "refuted",
            "disprove", "disproves", "disproved", "rule out", "rules out", "ruled out",
            "argue against", "argues against", "weigh against", "weighs against", "at odds with",
            "do not support", "does not support", "undermine", "undermines", "undermined",
            "fit", "fits", "does not fit", "is consistent with", "matches", "agrees with",
        ),
    ),
    "direction": WordClass(rules=("D6",), forms=(*sorted(UP_WORDS), *sorted(DOWN_WORDS))),
    "share_coincidence": WordClass(
        rules=("D9", "D13"),
        forms=(
            "accounts for", "account for", "is concentrated in", "are concentrated in",
            "offset", "offsets", "offsetting",
            "coincides with", "coincide with", "is consistent with", "is one of", "precedes",
        ),
    ),
    "singling_out": WordClass(
        rules=("D13",),
        forms=("only", "sole", "single", "alone", "no other", "uniquely", "unique", "lone"),
    ),
    "closed_world": WordClass(
        rules=("D12",),
        forms=tuple(f for lemmas in _LEMMAS.values() for forms in lemmas.values() for f in forms),
    ),
    "mix_and_rate": WordClass(
        rules=("D10",),
        forms=(
            "no mix effect", "no rate effect", "pure rate change", "pure mix", "pure", "purely",
            "entirely", "solely", "merely", "only in the mix", "not in what players do",
        ),
    ),
    "retention_lifecycle": WordClass(
        rules=("D19",),
        forms=(
            "hazard", "survival", "churn faster", "lifetime", "left the game", "players left",
            "quit", "lost for good", "gone for good", "abandoned", "individual players",
            "individual users", "final", "settled", "locked", *_HYPOTHESIS_ONLY,
        ),
    ),
    "premise_agreement": WordClass(
        rules=("D18",),
        forms=(
            "is right", "is correct", "agrees", "matches",
            "is wrong", "is incorrect", "differs", "overstates", "understates", "is off",
        ),
    ),
}
# fmt: on

# The forms that a rule takes apart from their class: the two words of the noise class that are
# allowed beside `larger than all N earlier changes`, the five time words that an ISO date allows
# (and the kinds that never allow them), and the loose forms of a range phrase, which are no
# registered phrase and are refused in every sentence (`range phrase form`).
_UNUSUAL: Final = ("unusual", "unusually")
_AFTER: Final = ("after", "following", "since", "afterwards", "subsequently")
_AFTER_KINDS: Final = ("coincides", "hypothesis", "acts")
_OWN_KINDS: Final = ("hypothesis", "acts")  # the kinds whose cause words follow the cause kind
# The coincidence words of the share class: the frames of D13 hold them, and kind `accounts` does.
_COINCIDENCE: Final = (
    "coincides with",
    "coincide with",
    "is consistent with",
    "is one of",
    "precedes",
)
# The absence forms of D13: allowed when the count of listed events of the onset day is cited and 0.
_ABSENCE: Final = (
    "no listed event", "no listed events", "no event", "no events", "none of the listed",
    "nothing in the log", "the log has no", "no logged",
)  # fmt: skip
_LOOSE: Final = (
    "greater than all",
    "greater than any",
    "bigger than all",
    "bigger than any",
    "further than all",
    "further than any",
    "more extreme than all",
    "more extreme than any",
    "usual range",
    "normal range",
    "typical range",
    "variation",
    "band",
    "outside the range",
    "inside the range",
    "within the range",
    "largest ... in the history",
    "biggest ... in the history",
    "smallest ... in the history",
)
# The fit words among the forms of the verdict class (D15; the others are D14), the agree words
# among those of premise agreement (the others disagree), and the lemma that each form of the
# closed world belongs to.
_FIT: Final = ("fit", "fits", "does not fit", "is consistent with", "matches", "agrees with")
_AGREE: Final = ("is right", "is correct", "agrees", "matches")
_LEMMA_OF: Final = {
    form: lemma for lemmas in _LEMMAS.values() for lemma, forms in lemmas.items() for form in forms
}
# What the direction rule reads: the sign each direction word says, the words that count only beside
# a figure (they are nouns elsewhere), the statistics that hold the change of a segment, and the
# statistics of the premise that an agree or a disagree word may cite beside the brief.
_SIGN: Final = dict.fromkeys(UP_WORDS, 1) | dict.fromkeys(DOWN_WORDS, -1)
_AT_A_FIGURE: Final = frozenset(
    ("up", "down", "above", "below", "higher", "lower", "fall", "falls", "rise", "rises")
)
_CHANGES: Final = frozenset(
    ("own_change_pct", "change_pct", "change_pp", "rate_change_pp", "change")
)
_PREMISE_STATS: Final = ("size_", "direction_", "other_metric_")

_BETWEEN_WORDS = r"[\s-]+"  # between the words of a phrase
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


# Letters that a reader takes for the Latin letter of the lists, by that letter: the Cyrillic and
# Greek letters that are drawn like one in most fonts, and two Latin ones (the script g and the
# dotless i). Not read: the small capitals, the letters of other alphabets and those of these two
# that are drawn like a Latin one in some fonts only.
_LOOK_ALIKES = {
    "a": "\u0430\u03b1",  # Cyrillic a, Greek alpha
    "c": "\u0441",  # Cyrillic es
    "d": "\u0501",  # Cyrillic komi de
    "e": "\u0435",  # Cyrillic ie
    "g": "\u0261",  # Latin script g
    "h": "\u04bb",  # Cyrillic shha
    "i": "\u0456\u03b9\u0131",  # Cyrillic i, Greek iota, Latin dotless i
    "j": "\u0458",  # Cyrillic je
    "k": "\u043a\u03ba",  # Cyrillic ka, Greek kappa
    "l": "\u04cf",  # Cyrillic palochka
    "o": "\u043e\u03bf",  # Cyrillic o, Greek omicron
    "p": "\u0440\u03c1",  # Cyrillic er, Greek rho
    "q": "\u051b",  # Cyrillic qa
    "r": "\u0433",  # Cyrillic ghe
    "s": "\u0455",  # Cyrillic dze
    "u": "\u03c5",  # Greek upsilon
    "v": "\u03bd",  # Greek nu
    "w": "\u051d",  # Cyrillic we
    "x": "\u0445\u03c7",  # Cyrillic ha, Greek chi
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
# J, K, O, P, S, X and Y) fold to a letter that the table above holds. Greek zeta, the capital that
# looks like a Z, is in no table: `hazard` is the one listed word with a z, and it is read only in a
# sentence that cites a lifecycle entry.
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


def _quoted(words: list[str]) -> str:
    """The words in quotes, each once: the first MAX_PROBLEM_LINES of them, then how many more."""
    distinct = list(dict.fromkeys(words))
    shown = ", ".join(f"'{word}'" for word in distinct[:MAX_PROBLEM_LINES])
    rest = len(distinct) - MAX_PROBLEM_LINES
    return shown + (f" and {rest} more" if rest > 0 else "")


# The lead of a message and what it advises, by the word class (and the part of one) it names.
_FAULTS: Final = {
    "causal": (
        "causal wording",
        "is refused in every section and kind, a hypothesis too: write what "
        "differed, not what caused it",
    ),
    "confidence": (
        "confidence wording",
        "is refused: write the figure and the check, not how sure it is",
    ),
    "quantifier": (
        "quantifier",
        "is refused: write the figure of the cited entry, not a share or a size in words",
    ),
    "counterfactual": (
        "counterfactual wording",
        "is refused: write what the cited entries show, not what would have been",
    ),
    "equivalence": (
        "equivalence wording",
        "is refused: write the figure and the check, not that nothing differs",
    ),
    "noise": (
        "noise word",
        "is refused: write the figure and where it stands among the earlier "
        "changes, not what kind of result it is",
    ),
    "comparative": (
        "comparative",
        "is refused in a sentence that cites a range entry: use a "
        "registered range phrase, or write the figures",
    ),
    "loose": (
        "range phrase form",
        "is no registered range phrase: write `larger than all N earlier "
        "changes` or `within the range of the N earlier changes` with the entries they need",
    ),
    "look": (
        "range phrase form",
        "is read only in `K of M looks exceeded`, with K the `k` entry and M the `m` entry of "
        "the looks: write no other count of them",
    ),
    "forecast": ("forecast", "is refused: write what the data shows up to its last day"),
    "verdict": (
        "verdict word",
        "is refused: no experiment was reviewed; write what the cited entries show",
    ),
    "fit": (
        "fit word",
        "is refused in a model sentence: write what the cited entries show, not whether a "
        "hypothesis fits",
    ),
    "singling": (
        "singling-out word",
        "is refused: the log lists events and a filter finds candidates, so write the entries' "
        "figures, not that one event is the only one",
    ),
    "lifecycle": (
        "retention word",
        "is refused in a sentence about the flows of the players: the entries count players "
        "active on two days, so write the flow as they label it (churned: inactive this "
        "period, not gone for good)",
    ),
    "churn": (
        "churn without the check",
        "is refused unless the sentence cites the late-arriving data check: the last days of the "
        "export may not be complete, so write the flow as the entry labels it (churned: "
        "inactive this period)",
    ),
    "mix_and_rate": (
        "refused phrase",
        "is refused in a sentence about a rate or a mix effect: write the figure of each effect, "
        "not that one of them is absent or alone",
    ),
    "hypothesis_only": (
        "retention word",
        "stands in kind `hypothesis` only: elsewhere write what the cited entries show",
    ),
    "absence": (
        "absence form",
        "is refused unless the sentence cites `candidates.n_on_onset_day` and it reads 0: write "
        "`<N> listed events are active on <date>, the onset of <series> <metric>; the log may "
        "be incomplete`",
    ),
}
# What each part is searched with: a class whole, or the forms of a class that a rule takes apart.
_SEARCH: Final = {
    name: _pattern(WORD_CLASSES[name].forms)
    for name in ("causal", "confidence", "quantifier", "counterfactual", "equivalence", "forecast")
} | {
    "noise": _pattern(tuple(f for f in WORD_CLASSES["noise"].forms if f not in _UNUSUAL)),
    "unusual": _pattern(tuple(f for f in WORD_CLASSES["noise"].forms if f in _UNUSUAL)),
    "comparative": _pattern(WORD_CLASSES["range_phrases"].forms),
    "loose": _pattern(_LOOSE),
    "look": _pattern(("look", "looks")),
    "after": _pattern(tuple(f for f in WORD_CLASSES["time"].forms if f in _AFTER)),
    "when": _pattern(tuple(f for f in WORD_CLASSES["time"].forms if f not in _AFTER)),
    "verdict": _pattern(tuple(f for f in WORD_CLASSES["verdict"].forms if f not in _FIT)),
    "fit": _pattern(tuple(f for f in WORD_CLASSES["verdict"].forms if f in _FIT)),
    "direction": _pattern(WORD_CLASSES["direction"].forms),
    "share": _pattern(
        tuple(f for f in WORD_CLASSES["share_coincidence"].forms if f not in _COINCIDENCE)
    ),
    "coincidence": _pattern(_COINCIDENCE),
    "singling": _pattern(WORD_CLASSES["singling_out"].forms),
    "lifecycle": _pattern(
        tuple(f for f in WORD_CLASSES["retention_lifecycle"].forms if f not in _HYPOTHESIS_ONLY)
    ),
    "hypothesis_only": _pattern(_HYPOTHESIS_ONLY),
    "mix_and_rate": _pattern(WORD_CLASSES["mix_and_rate"].forms),
    "churn": _pattern(("churn", "churned")),
    "the only": _pattern(("the only",)),
    "absence": _pattern(_ABSENCE),
    "cause": _pattern(WORD_CLASSES["closed_world"].forms),
    "agree": _pattern(tuple(f for f in WORD_CLASSES["premise_agreement"].forms if f in _AGREE)),
    "disagree": _pattern(
        tuple(f for f in WORD_CLASSES["premise_agreement"].forms if f not in _AGREE)
    ),
}
_COMPOUNDS: Final = _pattern(
    ("mix effect", "rate effect", "volume effect", "numerator effect", "denominator effect")
)
# A sentence that writes one of these is about a rate or a mix effect, whatever it cites (D10).
_EFFECT_WORDS: Final = _pattern(("mix effect", "mix effects", "rate effect", "rate effects"))
# The reversal form of D10, and the words of D19 that state what the interval says (registered, so
# that `both` and `noise` stand in them; `_distinguishable` reads what they need).
_REVERSAL: Final = re.compile(
    r"(?<!\w)although\s+the\s+rate\s+(?:rose|fell)\s+in\s+both\s+\w+(?!\w)"
)
_DISTINGUISHABLE: Final = re.compile(
    r"(?<!\w)(?:not[\s-]+)?distinguishable\s+from\s+sampling\s+noise(?!\w)"
)
_BINOMIAL: Final = re.compile(r"(?<!\w)binomial\s+noise\s+only(?!\w)")
# A word of the stem `distinguish` (a hyphen may join it to the words before it), which stands only
# inside the two phrases above; `n't` is read as ` not`, and a phrase with one of these in the three
# words before it is no denial that is read.
_STEM: Final = re.compile(r"(?<![\w-])[\w-]*distinguish\w*")
_CONTRACTION: Final = re.compile(r"(?<=\w)n['\u2019]t(?!\w)")
_NEGATORS: Final = _pattern(
    ("not", "never", "hardly", "barely", "scarcely", "neither", "without", "cannot", "no longer")
)
_INTERVAL: Final = frozenset(("newcombe_low", "newcombe_high", "interval_level"))
# The states of a cell whose interval is printed as it is and that no `distinguishable` stands for.
_UNOBSERVED: Final = ("provisional", "not_yet_observable")
_DATE: Final = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
_RERUN: Final = re.compile(rf"(?<!\w)rerun\s+when\s+{_DATE}\s+is\s+complete(?!\w)")
_HOLDING: Final = re.compile(
    r"(?<!\w)holding\s(?P<factor>[^,;:.]+?)\sat\s+its\s+two[\s-]+period\s+average,"
    r"\s+(?P<metric>[^,;:]+?)\s+would\s+have\s+(?:risen|fallen|changed)\s+by\s+-?[0-9][0-9.,]*"
    r"(?:\s*(?:pp|%))?"
)
# The phrases of the frames of D13 that hold a listed word, registered in a sentence about an event.
_FRAME_PHRASES: Final = re.compile(
    r"(?<!\w)(?:precedes\s+the\s+onset\s+of|is\s+one\s+of\s+[0-9]+\s+listed\s+events"
    r"|[0-9]+\s+days?\s+after\s+the\s+onset\s+of"
    r"|a\s+cause\s+that\s+is\s+not\s+logged\s+cannot\s+be\s+found)(?!\w)"
)
# `S is the only <noun> that fell`, the enumeration of D5: the one use of `the only` elsewhere.
_ENUMERATION: Final = re.compile(r"(?<!\w)is\s+the\s+only\s+[\w -]+?\s+that\s+(?:fell|rose)(?!\w)")
# The statistics of the entries that make the counterfactual form a registered one.
_EFFECTS: Final = (
    "rate_effect_pp",
    "mix_effect_pp",
    "numerator_effect_pp",
    "denominator_effect_pp",
)
# What may stand between a direction word and its figure (`rose by about 5%`), and the words that
# join the figures of `from A to B`.
_BEFORE_FIGURE: Final = re.compile(
    r"(?:\s+(?:by|about|approximately|approx\.?|roughly|around|circa)|\s*[~\N{ALMOST EQUAL TO}])*"
    r"\s*"
)
_FROM: Final = re.compile(r"\s+from\s+")
_TO: Final = re.compile(r"\s+to\s+")
_Line = tuple[str, str]  # a problem line: the rule id and the message


def _readings(text: str) -> list[str]:
    """The plain texts that a word is looked for in: the text, in every reading of its blank
    characters."""
    return [_plain(text, blank) for blank in readings(text)]


def _used(pattern: re.Pattern[str], plain: str) -> list[str]:
    """The listed words a plain text uses, with one space inside a phrase."""
    return [" ".join(re.split(r"[\s-]+", match.group())) for match in pattern.finditer(plain)]


def _stat(entry: Entry) -> str | None:
    """The statistic that the location of an entry names; None for a parsed entry."""
    return parse(entry.location).keys.get("stat") if family_of(entry.location) else None


def _effect_cited(entries: list[Entry]) -> bool:
    """Whether the entries hold a rate, mix, numerator or denominator effect."""
    return any(_stat(entry) in _EFFECTS for entry in entries)


def _words(name: str, plain: str) -> list[str]:
    """The words of a part that a plain text uses."""
    return _used(_SEARCH[name], plain)


def _about_an_event(sentence: Sentence, entries: list[Entry]) -> bool:
    """Whether the sentence declares an event or cites an `event` entry."""
    return sentence.event is not None or any(family_of(e.location) == "event" for e in entries)


def _registered(
    plain: str, sentence: Sentence, entries: list[Entry]
) -> tuple[str, list[tuple[str, re.Match[str]]], list[re.Match[str]]]:
    """The plain text without its registered phrases (the slots of the counterfactual form stay),
    the range phrases that it held (the kind of each and its match) and the `smallest p` phrases."""
    plain = _RERUN.sub(" ", _COMPOUNDS.sub(" ", plain))
    for pattern in (_REVERSAL, _DISTINGUISHABLE, _BINOMIAL):
        plain = pattern.sub(" ", plain)
    if _about_an_event(sentence, entries):
        plain = _FRAME_PHRASES.sub(" ", plain)
    if _effect_cited(entries):  # the words of the form go; its two slots are the sentence's
        plain = _HOLDING.sub(lambda form: f" {form['factor']} , {form['metric']} ", plain)
    value = (sentence.segment or "all").partition("=")[2].casefold()
    seg = rf"(?:{re.escape(value)}\s+)?" if value else ""
    changes = rf"earlier\s+{seg}changes"
    phrases = {
        "larger": rf"(?P<phrase>larger\s+than\s+all\s+(?P<n>[0-9]+)\s+{changes})"
        r"(?:,\s+measured\s+from\s+the\s+median\s+of\s+the\s+(?P<mn>[0-9]+)\s+and\s+this\s+change,"
        r"\s+(?P<m>-?[0-9]+(?:\.[0-9]+)?)%?)?",
        "within": rf"(?P<phrase>within\s+the\s+range\s+of\s+the\s+(?P<n>[0-9]+)\s+{changes})",
        "short": r"(?P<phrase>cannot\s+be\s+judged:\s+history\s+too\s+short)",
        "looks": r"(?P<phrase>(?P<k>[0-9]+)\s+of\s+(?P<m>[0-9]+)\s+looks\s+exceeded)",
    }
    found = []
    for kind, pattern in phrases.items():
        compiled = re.compile(rf"(?<!\w){pattern}(?!\w)")
        found += [(kind, match) for match in compiled.finditer(plain)]
        plain = compiled.sub(" ", plain)
    smallest = re.compile(
        rf"(?<!\w)(?P<phrase>the\s+smallest\s+p\s+this\s+check\s+can\s+give)"
        rf"(?:\s+with\s+(?P<n>[0-9]+)\s+{changes})?"
    )
    held = list(smallest.finditer(plain))
    return smallest.sub(" ", plain), found, held


def _series(sentence: Sentence, at: dict[str, Entry]) -> dict[str, Entry]:
    """The `range` entries of the declared series and window, by statistic (those of the age that
    the sentence declares, for a retention series)."""
    if sentence.metric is None or sentence.windows is None or sentence.segment is None:
        return {}
    keys = {"metric": sentence.metric, "win": sentence.windows, "seg": sentence.segment}
    if sentence.age is not None:
        keys["age"] = str(sentence.age)
    stats = ("n", "p_min", "median", "position")
    found = {stat: at.get(make("range", **keys, stat=stat)) for stat in stats}
    return {stat: entry for stat, entry in found.items() if entry is not None}


def _parameter(at: dict[str, Entry], name: str) -> Entry:
    """The entry of a registered parameter, which every run's ledger holds."""
    return at[make("parameters", name=name, stat="value")]


def _declared(sentence: Sentence, entries: list[Entry]) -> bool:
    """Whether the sentence cites an entry of the `range` family of its declared series."""
    declared = {"metric": sentence.metric, "win": sentence.windows, "seg": sentence.segment}
    return any(
        family_of(entry.location) == "range"
        and all(parse(entry.location).keys[key] == value for key, value in declared.items())
        for entry in entries
    )


def _faults(
    entries: list[Entry],
    at: dict[str, Entry],
    series: dict[str, Entry],
    found: list[tuple[str, re.Match[str]]],
    smallest: list[re.Match[str]],
    declared: bool,
) -> list[_Line]:
    """The faults of the range phrases of a sentence, each a line that opens with `range phrase
    form` or `phrase against the position`."""
    cited = {entry.location for entry in entries}
    looks = {_stat(e): e for e in entries if family_of(e.location) == "looks"}
    # `K of M looks exceeded` needs no range entry of a series where it quotes both looks entries.
    counted = {"k", "m"} <= set(looks)
    history, position = series.get("n"), series.get("position")
    lines: list[_Line] = []

    def wrong(phrase: str, why: str) -> None:
        lines.append(("D8", f"range phrase form: '{phrase}' {why}"))

    def entry_of(stat: str) -> Entry | None:
        entry = series.get(stat)
        return entry if entry is not None and entry.location in cited else None

    for kind, match in found:
        phrase = " ".join(match["phrase"].split())
        if kind == "looks":
            for slot, stat in (("K", "k"), ("M", "m")):  # the first number is k, the second m
                entry = looks.get(stat)
                if entry is not None and entry.value not in (None, float(match[stat])):
                    wrong(
                        phrase,
                        f"writes {slot} {match[stat]}, but the `{stat}` entry reads {entry.text}",
                    )
            if counted:
                continue
        if not declared or history is None or position is None or history.value is None:
            wrong(phrase, "needs an entry of the `range` family of the declared series cited")
            continue
        if not looks:
            wrong(phrase, "needs the `looks` entry cited")
        if kind == "larger" and position.text != "beyond_all":
            needs = "the position beyond_all"
        elif kind == "within" and position.text != "within":
            needs = "the position within"
        elif kind == "short" and history.value >= _parameter(at, "n_min").value:
            needs = "an n below n_min"
        else:
            needs = None
        if needs:
            lines.append(
                (
                    "D8",
                    f"phrase against the position: '{phrase}' needs {needs}, and the range "
                    f"entry says position {position.text} at n {history.text}",
                )
            )
        if kind not in ("larger", "within"):
            continue
        if int(match["n"]) != int(history.value):
            wrong(phrase, f"writes N {match['n']}, which is not the `n` entry ({history.text})")
        if not smallest:
            wrong(phrase, "needs `the smallest p this check can give` in the same sentence")
        elif entry_of("p_min") is None:
            wrong(phrase, "needs the `p_min` entry cited, for the smallest p")
        if kind != "larger":
            continue
        median = series.get("median")
        if match["mn"] is None:
            wrong(phrase, "needs `measured from the median of the N and this change, M`")
        elif int(match["mn"]) != int(history.value) or (
            median is not None and match["m"] != median.text
        ):
            wrong(phrase, "writes a median clause whose N is not `n` or whose M is not the median")
        if match["mn"] is not None and entry_of("median") is None:
            wrong(phrase, "needs the `median` entry cited, for M")
    for held in smallest:
        if held["n"] is not None and history is not None and int(held["n"]) != history.value:
            wrong(held["phrase"], f"writes N {held['n']}, which is not the `n` entry")
    return lines


def _unusual(
    words: list[str],
    found: list[tuple[str, re.Match[str]]],
    series: dict[str, Entry],
    at: dict[str, Entry],
) -> list[_Line]:
    """`unusual` and `unusually`: allowed beside `larger than all N earlier changes` when the
    smallest p of the declared series is at most `p_min_act`."""
    if not words:
        return []
    smallest, history = series.get("p_min"), series.get("n")
    if smallest is None or history is None or "larger" not in (kind for kind, _ in found):
        lead = _FAULTS["noise"][0]
        said = (
            f"{lead} ({_quoted(words)}) is allowed only beside `larger than all N earlier changes`"
        )
        return [("D8", said)]
    act = _parameter(at, "p_min_act")
    if smallest.value is not None and act.value is not None and smallest.value > act.value:
        return [
            (
                "D8",
                f"unusual at n={history.text}: the smallest p this check can give is "
                f"{smallest.text}, above the {act.text} that `unusual` needs; write the figures "
                "without the word",
            )
        ]
    return []


def _said(part: str, code: str, words: list[str]) -> list[_Line]:
    """The problem line of a part for the words found, if any."""
    lead, advice = _FAULTS[part]
    return [(code, f"{lead} ({_quoted(words)}) {advice}")] if words else []


def _fit(plain: str, sentence: Sentence) -> list[str]:
    """The fit words that this sentence may not write: `is consistent with` is allowed in kind
    `coincides`, `matches` and `agrees with` in a premise sentence (where D18 reads them)."""
    allowed = {
        "is consistent with": sentence.kind == "coincides",
        "matches": sentence.section == "premise",
        "agrees with": sentence.section == "premise",
    }
    return [word for word in _words("fit", plain) if not allowed.get(word)]


def _shares(plain: str, sentence: Sentence, entries: list[Entry]) -> list[_Line]:
    """A share word (D9) or a coincidence word (D13), allowed in kind `accounts` with a `split`
    entry cited; the coincidence words of the frames of an event sentence are registered phrases."""
    lines: list[_Line] = []
    for name, code, what in (("share", "D9", "share word"), ("coincidence", "D13", "frame word")):
        words = _words(name, plain)
        if not words:
            continue
        if sentence.kind != "accounts":
            lead = f"{what} in kind {sentence.kind}"
        elif not any(family_of(entry.location) == "split" for entry in entries):
            lead = f"{what} without a split"
        else:
            continue
        advice = "is refused: it stands in kind `accounts` with a split entry cited"
        if name == "coincidence":
            advice = (
                "is refused outside the frames of D13: it stands in kind `accounts` with a split"
            )
        lines.append((code, f"{lead} ({_quoted(words)}) {advice}"))
    return lines


def _singling(plain: str, sentence: Sentence, entries: list[Entry]) -> list[_Line]:
    """D13. A singling-out word is refused in a sentence about an event; elsewhere `the only` is,
    but for the enumeration of D5."""
    if _about_an_event(sentence, entries):
        return _said("singling", "D13", _words("singling", plain))
    return _said("singling", "D13", _words("the only", _ENUMERATION.sub(" ", plain)))


def _absence(plain: str, entries: list[Entry]) -> list[_Line]:
    """D13. An absence form is refused unless the sentence cites the `n_on_onset_day` of its series
    and every one it cites reads 0."""
    counts = [
        e for e in entries if family_of(e.location) == "candidates" and _stat(e) == "n_on_onset_day"
    ]
    if counts and all(e.value == 0 for e in counts):
        return []
    return _said("absence", "D13", _words("absence", plain))


def _lifecycle(plain: str, entries: list[Entry]) -> list[_Line]:
    """D19. A sentence that cites a `lifecycle` entry is refused the words of a retention table,
    and `churn` and `churned` unless it also cites the late-arriving data check: a flow is a
    statement about two sets of days, not about what became of the players."""
    if not any(family_of(entry.location) == "lifecycle" for entry in entries):
        return []
    lines = _said("lifecycle", "D19", _words("lifecycle", plain))
    if SHORT_NAMES["late_arriving_data"] not in _named_checks(entries):
        lines += _said("churn", "D19", _words("churn", plain))
    return lines


def _unobserved(interval: dict[str, Entry], at: dict[str, Entry]) -> list[str]:
    """What the word `distinguishable` needs of the cell of the interval: to be observable."""
    low = interval["newcombe_low"]
    state = at.get(make("retention", **{**parse(low.location).keys, "stat": "cell_state"}))
    if state is None or state.text not in _UNOBSERVED:
        return []
    return [
        f"an observable cell ({state.id} reads {state.text}): write the interval without "
        "`distinguishable`"
    ]


def _against(denied: bool, interval: dict[str, Entry], at: dict[str, Entry]) -> list[str]:
    """What `distinguishable from sampling noise` (`not distinguishable ...`, for `denied`) needs of
    the interval it is said of: its cell observable, and the interval leaving out 0 (holding 0, for
    `denied`), read from the printed text of its two ends as the gates read it."""
    low, high = interval["newcombe_low"], interval["newcombe_high"]
    needs = _unobserved(interval, at)
    if low.value is not None and high.value is not None:  # a withheld end says nothing
        if (Fraction(low.text) > 0 or Fraction(high.text) < 0) == denied:
            what = "holds 0" if denied else "leaves out 0"
            needs.append(
                f"an interval that {what} ({low.id} reads {low.text}, {high.id} {high.text})"
            )
    return needs


def _negated(plain: str, said: re.Match[str]) -> bool:
    """Whether a negator stands in the three words before the phrase."""
    return _NEGATORS.search(" ".join(re.findall(r"\w+", plain[: said.start()])[-3:])) is not None


def _distinguishable(
    plain: str, sentence: Sentence, entries: list[Entry], at: dict[str, Entry]
) -> list[_Line]:
    """D19. `distinguishable from sampling noise`, `not distinguishable from sampling noise` and
    `binomial noise only` cite the interval entries of the declared segment; the first two also
    write `binomial noise only`, cite the `k` and `m` of the looks and say what the interval and its
    cell say (`_against`), and a sentence that cites a contrast is refused them (the interval of a
    contrast is its own). A word of the stem `distinguish` stands only inside the first two, in a
    sentence that cites a retention or a contrast entry, and a denial is written `not` alone (`n't`
    is read as ` not`): any other word of the stem, or a negator beside the phrase, is refused,
    and then the cell of the interval is read as the phrase reads it."""
    plain = _CONTRACTION.sub(" not", plain)
    held, binomial = list(_DISTINGUISHABLE.finditer(plain)), _BINOMIAL.search(plain)
    about = any(family_of(e.location) in ("retention", "contrast") for e in entries)
    stray = [
        word
        for word in _STEM.finditer(plain)
        if about and not any(p.start() <= word.start() and word.end() <= p.end() for p in held)
    ]
    if not (held or stray or binomial):
        return []
    said = bool(held or stray)
    cited = {(family_of(e.location), _stat(e)) for e in entries}
    segment = sentence.segment or "all"
    interval = {
        _stat(e): e
        for e in entries
        if family_of(e.location) == "retention"
        and _stat(e) in _INTERVAL
        and parse(e.location).keys["seg"] == segment
    }
    lead = "distinguishable from sampling noise" if said else "binomial noise only"
    needs = []
    if stray:
        needs.append(
            "the word `distinguish...` only inside `distinguishable from sampling noise` or "
            "`not distinguishable from sampling noise`"
        )
    if loose := [phrase for phrase in held if _negated(plain, phrase)]:
        needs.append(
            "a denial written `not distinguishable from sampling noise`, with no other negator "
            "within three words before it"
        )
    if missing := sorted(s for s in _INTERVAL if s not in interval):
        needs.append(
            f"the interval entries of the declared segment cited ({', '.join(missing)} not cited)"
        )
    if said and binomial is None:
        needs.append("`binomial noise only` in the sentence")
    if said and not {("looks", "k"), ("looks", "m")} <= cited:
        needs.append("the looks entries k and m cited")
    if said and any(family == "contrast" for family, _ in cited):
        needs.append("no contrast cited: the interval of a contrast is its own")
    if not missing:
        if stray:  # the cell is read as the phrase reads it; its sign is for the phrase to say
            needs += _unobserved(interval, at)
        for denied in dict.fromkeys(
            phrase in loose or phrase.group().startswith("not") for phrase in held
        ):
            needs += _against(denied, interval, at)
    return [("D19", f"{lead}: it needs {'; '.join(dict.fromkeys(needs))}")] if needs else []


def _event_lemmas(sentence: Sentence, entries: list[Entry]) -> set[str]:
    """The lemmas of the closed world that the declared event writes, in its kind (an underscore
    is a space) or in its text, when its entry is cited; its id, date and scope are not words of
    its own. The words of the other classes are no event's own: a description that holds `caused`
    or `after` does not allow them."""
    texts = []
    for entry in entries:
        if (
            family_of(entry.location) == "event"
            and parse(entry.location).keys["ev"] == sentence.event
        ):
            fields = entry.text.split(" | ")  # id, date, kind, scope, text
            texts += [*fields[2:3], *fields[4:]]
    held = " " + re.sub(r"\W+", " ", _plain(" ".join(texts).replace("_", " "))).strip() + " "
    return {lemma for form, lemma in _LEMMA_OF.items() if f" {form} " in held}


def _named_checks(entries: list[Entry]) -> list[str]:
    """The short names of the checks that the cited entries name: a check's own entry, or a
    `gate.unread` entry that lists it."""
    named = []
    for entry in entries:
        if family_of(entry.location) == "check":
            named.append(SHORT_NAMES.get(parse(entry.location).keys["name"], ""))
        elif family_of(entry.location) == "gate" and _stat(entry) == "unread":
            named += [short for short in SHORT_NAMES.values() if short in entry.text]
    return [name for name in named if name]


def _causes(plain: str, sentence: Sentence, entries: list[Entry]) -> list[_Line]:
    """The cause words of the closed world that nothing allows: the declared event, which the
    sentence cites, writes no form of their lemma, the sentence is no hypothesis or act of the
    class that holds it, and they are no short name of a check that the sentence cites."""
    for name in _named_checks(entries):
        plain = _pattern((name,)).sub(" ", plain)
    classes = _LEMMAS.get(sentence.cause_kind or "", {}) if sentence.kind in _OWN_KINDS else {}
    held = _event_lemmas(sentence, entries)
    words = [
        word
        for word in _used(_SEARCH["cause"], plain)
        if _LEMMA_OF[word] not in held and _LEMMA_OF[word] not in classes
    ]
    if not words:
        return []
    lead = "cause word"
    if not any(family_of(entry.location) == "event" for entry in entries):
        lead += " without an event"
    advice = "is refused: write the event that a cited entry holds, not what happened"
    return [("D12", f"{lead} ({_quoted(words)}) {advice}")]


def _contrary(
    hit: re.Match[str],
    text: str,
    figures: tuple[Figure, ...],
    entries: list[Entry],
    segment: str,
) -> str | None:
    """Why a direction word disagrees with what it is read against, or None. A word of the nouns is
    read only beside a figure."""
    word, sign = hit[0], _SIGN[hit[0]]
    after = next((f for f in figures if f.start >= hit.end()), None)
    before = next((f for f in reversed(figures) if f.end <= hit.start()), None)
    beside = None
    if after is not None and _BEFORE_FIGURE.fullmatch(text, hit.end(), after.start):
        beside = after
    elif word in _AT_A_FIGURE and before is not None and not text[before.end : hit.start()].strip():
        beside = before
    if beside is None and word in _AT_A_FIGURE:
        return None
    way = {1: "a rise", -1: "a fall"}
    if beside is not None:
        if beside.value < 0 or beside.text.startswith("+"):
            if (beside.value < 0) == (sign < 0):
                return None
            return f"direction: '{word}' disagrees with the sign of {beside.text}"
        if word in _READ_BY_CHECK_2:
            return None
        held = [
            figure
            for entry in entries
            for figure in entry_figures(entry.text, entry.value, entry.unit)
        ]
        if any(agrees(replace(beside, value=sign * beside.value), other) for other in held):
            return None
        if any(agrees(replace(beside, value=-sign * beside.value), other) for other in held):
            return (
                f"direction: '{word}' reads {beside.text} as {way[sign]}, but a cited entry "
                f"holds it as {way[-sign]}"
            )
        return None  # no cited entry holds the digits: check 2 refuses the figure
    if after is not None and _FROM.fullmatch(text, hit.end(), after.start):
        then = next((f for f in figures if f.start >= after.end), None)
        if then is not None and _TO.fullmatch(text, after.end, then.start):
            if (then.value > after.value) - (then.value < after.value) == sign:
                return None
            return (
                f"direction: '{word}' disagrees with the order of from {after.text} to {then.text}"
            )
    terms = [entry for entry in entries if _stat(entry) == "rate_term_pp"]
    if terms:
        if all(entry.value is not None and entry.value * sign > 0 for entry in terms):
            return None
        return f"direction: '{word}' disagrees with a cited rate term"
    changes = [
        entry
        for entry in entries
        if family_of(entry.location)
        and parse(entry.location).keys.get("seg") == segment
        and _stat(entry) in _CHANGES
        and entry.value is not None
    ]
    if not changes:
        return (
            f"direction: '{word}' needs the change entry of {segment} cited, or a figure right "
            "after it, or from A to B"
        )
    wrong = [entry for entry in changes if entry.value * sign <= 0]
    if wrong:
        return (
            f"direction: '{word}' says {way[sign]}, but {wrong[0].id} holds the change of "
            f"{segment} as {way[-sign]}"
        )
    return None


def _directions(plain: str, sentence: Sentence, entries: list[Entry]) -> list[_Line]:
    """The direction words of a sentence that disagree with what they are read against."""
    text = scanned_text(plain)
    hits = list(_SEARCH["direction"].finditer(text))
    if not hits:
        return []
    figures = scan(plain)
    segment = sentence.segment or "all"
    found = (_contrary(hit, text, figures, entries, segment) for hit in hits)
    return [("D6", why) for why in dict.fromkeys(found) if why is not None]


def _premise_cite(entry: Entry) -> bool:
    """Whether a premise sentence with an agree or a disagree word may cite this entry."""
    family, stat = family_of(entry.location), _stat(entry) or ""
    if family is None:
        return entry.location.startswith("para")
    return (
        family == "movement"
        or (family == "retention" and stat == "definition")
        or (family == "premise" and stat.startswith(_PREMISE_STATS))
    )


def _agreement(plain: str, sentence: Sentence, entries: list[Entry]) -> list[_Line]:
    """The agree and disagree words (D18): in a premise sentence that cites only what it may, and
    with a cited agreement entry that says yes (no, for a disagree word)."""
    agree, disagree = _words("agree", plain), _words("disagree", plain)
    if not agree and not disagree:
        return []
    if sentence.section != "premise" or not all(map(_premise_cite, entries)):
        said = (
            f"agree or disagree words ({_quoted(agree + disagree)}) stand only in a premise "
            "sentence whose cites are the brief, premise.size_*, premise.direction_*, "
            "premise.other_metric_*, movement and the retention definition"
        )
        return [("D18", said)]
    states = {
        entry.text.partition(":")[0]
        for entry in entries
        if family_of(entry.location) == "premise" and (_stat(entry) or "").endswith("_agrees")
    }
    lines = []
    for words, wanted, against in ((agree, "yes", "no"), (disagree, "no", "yes")):
        if words and wanted not in states:
            lead = f"{'agree' if wanted == 'yes' else 'disagree'} word against {against}"
            lead = lead if against in states else "agree or disagree words"
            said = f"{lead} ({_quoted(words)}) need a cited agreement entry that says {wanted}"
            lines.append(("D18", said))
    return lines


def _read(
    plain: str,
    sentence: Sentence,
    entries: list[Entry],
    at: dict[str, Entry],
) -> list[_Line]:
    """The problem lines of one reading of a sentence, in the order of the contract's classes."""

    def refuse(part: str, code: str) -> list[_Line]:
        return _said(part, code, _words(part, plain))

    # D10 reads the text as it stands, before the compounds are registered, so that `no mix
    # effect` is refused; D19 reads the words of the interval before they are.
    about = _effect_cited(entries) or _EFFECT_WORDS.search(plain) is not None
    mixed = refuse("mix_and_rate", "D10") if about else []
    interval = _distinguishable(plain, sentence, entries, at)
    plain, found, smallest = _registered(plain, sentence, entries)
    series = _series(sentence, at)
    lines: list[_Line] = []
    for part in ("causal", "confidence"):
        lines += refuse(part, "D14")
    for part in ("quantifier", "counterfactual", "equivalence"):
        lines += refuse(part, "D6")
    lines += mixed
    lines += refuse("noise", "D8")
    lines += _unusual(_words("unusual", plain), found, series, at)
    lines += _faults(entries, at, series, found, smallest, _declared(sentence, entries))
    if any(family_of(entry.location) == "looks" for entry in entries):
        lines += refuse("look", "D8")
    lines += refuse("loose", "D8")
    if any(family_of(entry.location) == "range" for entry in entries):
        lines += refuse("comparative", "D8")
    after = _words("after", plain)
    if after and sentence.kind in _AFTER_KINDS:
        lines.append(
            (
                "D6",
                f"time word ({_quoted(after)}) is refused in a sentence of kind {sentence.kind}: "
                "write the dates the cited entries hold",
            )
        )
    elif after and re.search(_DATE, plain) is None:
        lines.append(
            (
                "D6",
                f"time word ({_quoted(after)}) needs an ISO date in the sentence: write the date "
                "the cited entry holds",
            )
        )
    if when := _words("when", plain):
        lines.append(
            (
                "D6",
                f"time word ({_quoted(when)}) is refused in every kind: write the dates the "
                "cited entries hold",
            )
        )
    lines += refuse("forecast", "D6")
    lines += refuse("verdict", "D14")
    lines += _said("fit", "D15", _fit(plain, sentence))
    lines += _directions(plain, sentence, entries)
    lines += _shares(plain, sentence, entries)
    lines += _singling(plain, sentence, entries)
    lines += _absence(plain, entries)
    lines += _causes(plain, sentence, entries)
    lines += _lifecycle(plain, entries)
    if sentence.kind != "hypothesis":
        lines += refuse("hypothesis_only", "D19")
    lines += interval
    return lines + _agreement(plain, sentence, entries)


def _hidden(text: str) -> list[_Line]:
    """D14. A blank character (`figures.is_blank`) is refused wherever it stands: one inside a word
    and one for the space between two words are read as neither of the two readings of a blank,
    so a phrase that they cut is found in none. The line names the code points, which the report
    prints as \\uXXXX in any case."""
    blanks = sorted(
        {f"U+{ord(c):04X}" for c in unicodedata.normalize("NFKC", unescaped(text)) if is_blank(c)}
    )
    advice = "is refused: it draws as nothing or as a blank, so write the sentence without it"
    return [("D14", f"hidden character ({_quoted(blanks)}) {advice}")] if blanks else []


def _lines(sentence: Sentence, entries: list[Entry], at: dict[str, Entry]) -> list[_Line]:
    """The problem lines of a sentence, each once, in every reading of its blank characters."""
    text = sentence.text
    if sentence.section == "premise":
        brief = [e for e in entries if e.location.startswith("para")]
        text = _without_quotations(text, brief)
    found = [line for plain in _readings(text) for line in _read(plain, sentence, entries, at)]
    return list(dict.fromkeys([*_hidden(text), *found]))


def check_claims(
    report: DraftReport, ledger: Ledger, closed: ClosedSets, gates: Gates
) -> tuple[Problem, ...]:
    """Search each sentence for the word classes that apply to its kind, section and cites.

    One line for each class a sentence uses, at most MAX_PROBLEM_LINES for a sentence and then one
    that counts the rest. `closed` and `gates` are what every check of a run is given; this part of
    the check reads neither, since the position and the parameters it needs are entries."""
    at = {entry.location: entry for entry in ledger}
    problems: list[Problem] = []
    for sentence in report.sentences:
        entries = [e for cite in sentence.distinct_cites if (e := ledger.get(cite)) is not None]
        found = _lines(sentence, entries, at)
        problems += [
            Problem(code=code, where=sentence.id, message=message)
            for code, message in found[:MAX_PROBLEM_LINES]
        ]
        if len(found) > MAX_PROBLEM_LINES:
            rest = more_lines(len(found) - MAX_PROBLEM_LINES)
            problems.append(
                Problem(code=found[MAX_PROBLEM_LINES][0], where=sentence.id, message=rest)
            )
    return tuple(problems)
