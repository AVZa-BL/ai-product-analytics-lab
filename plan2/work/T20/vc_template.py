# Origin: slice 1's verify_claims.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: _BETWEEN_WORDS, _GAP, _phrase, _alternatives, _pattern, _LOOK_ALIKES,
# _HYPHENS, _SAME, _CAPITAL_LOOK_ALIKES, _CAPITALS, _SYMBOL_LETTER, _DRAWN_AS, _normal, _lowered,
# _MARKS, _unmarked, _plain, _quoted.
# Adapted here: _readings (the text of a sentence, which has no test), _used (one reading; no
# design value), check_claims (the word classes of the contract: one problem line for each).
# Left out here: CAUSAL_WORDS, SHIP_WORDS, _NOUN_VERBS, _MODALS, _VERDICT_WORDS, _REFEREE_VERBS,
# _RECOMMEND, _READ, _EFFECT_FIGURE, _BETWEEN_PHRASES, _verdicts, _within, _DESIGN_VALUE, _CAUSAL,
# _SHIP, _RECOMMENDS_SHIP, _REFEREE, _BY_REFEREE, _NEAR_VERDICT, _REFEREE_SAYS, _ABBREVIATION,
# _PHONETIC, _WORD, _LATINS, _WRITTEN_WITH_HAN, _Known, _alphabet, _ledger_words, _odd_words,
# _can_be_read, _why, _left_out, _hides, _cites_effect, _causal, ship_wording, _ship, _says,
# _verdict, _NO_SENTENCE, wording_faults (they read Referee's verdict and the gates of an A/B
# test, or the words that mix alphabets).
# New here: WordClass, WORD_CLASSES, _empty, _UNUSUAL, _AFTER, _AFTER_KINDS, _LOOSE, _FAULTS,
# _SEARCH, _COMPOUNDS, _RERUN, _HOLDING, _EFFECTS, _DATE, _ISO_DATE, _Line, _stat, _effect_cited,
# _own_text, _words, _registered, _series, _parameter, _faults, _unusual, _read, _lines.
"""Check 4: the words of a sentence (D6, D8 and D14; the first nine word classes of the contract).

A sentence is read as a person reads it. Character references are written out, a letter that is a
symbol (a Latin letter in a box, a circle or brackets, or half of a flag) or that NFKC would cut in
two is the letter it is drawn as, NFKC is applied, accents and every other combining mark are
removed, the marks of Markdown emphasis (underscores, asterisks, tildes and back ticks) are spaces
unless they stand between two letters or digits (a name such as variant_b keeps its underscore), a
capital that looks like a Latin one is read as it, case is folded, and every dash is a hyphen. A
character that draws as nothing or as a blank (`figures.is_blank`) may stand inside a word or in
place of the space between two words, so a text that holds one is read twice (`figures.readings`),
once with each such character removed and once with each as a space, and a listed word found in
either reading is found. The words of a phrase are separated by whitespace or a hyphen, and `...`
stands in a phrase for up to three words, none of them `to` or `out`. A word is found whole only.

What a class is searched in is the sentence without three things: in a `premise` sentence the
quotations that are a verbatim snippet of a cited brief paragraph (the quotations that check 2
reads in the same way); the registered phrases (the compounds `mix effect`, `rate effect`, `volume
effect`, `numerator effect` and `denominator effect`, `rerun when <ISO date> is complete`, the
counterfactual form `holding <factor> at its two-period average, <metric> would have <risen,
fallen or changed> by <figure>` when the sentence cites a rate, mix, numerator or denominator
effect, and the range phrases); and the words that the description of a cited event writes itself.
The classes are searched in the order of the contract: causal wording, confidence words,
quantifiers, counterfactual words, equivalence words, noise words, the range phrases, the
comparatives of a sentence that cites a `range` entry, the time words and the forecast words.

`unusual` and `unusually` are allowed only beside `larger than all N earlier changes`, and only when
the smallest p of the declared series is at most `p_min_act`. The five after-words of the time
class are refused in the kinds `coincides`, `hypothesis` and `acts`, and elsewhere unless the
sentence holds an ISO date; the five when-words are refused in every kind.

A range phrase is allowed only when the `range` entry of the declared series (the metric, window
and segment of the sentence) and a `looks` entry are cited. `larger than all N earlier changes`
needs the position `beyond_all` and `measured from the median of the N and this change, M`, with M
the `median` entry cited; `within the range of the N earlier changes` needs the position `within`;
`cannot be judged: history too short` needs an `n` below `n_min`. N is the `n` entry, and the
first two write `the smallest p this check can give` with the `p_min` entry cited. At the position
`edge` neither phrase is allowed. `K of M looks exceeded` has no position of its own.

A problem line starts with the words that name its fault, which the rows of the rules assert. It
names each word found once, in lower case as the check read it, at most MAX_PROBLEM_LINES of them
and then how many more. A sentence has at most MAX_PROBLEM_LINES lines and then one that counts
the rest. No message prints the text of an entry.

Not read: a word written in an alphabet whose look-alike letters are in no table, a digit for a
letter (sh1p) and a digit glued to a word (cause2) can still hide a listed word. The lists are those
of the contract; a word that is not listed is not refused.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final

from analyst_iv_diagnose.draft import (
    MAX_PROBLEM_LINES,
    ClosedSets,
    DraftReport,
    Sentence,
    more_lines,
)
from analyst_iv_diagnose.figures import is_blank, readings, unescaped
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.locations import family_of, make, parse
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.verify_figures import _without_quotations


@dataclass(frozen=True, kw_only=True)
class WordClass:
    """One class of words and the rules it serves."""

    rules: tuple[str, ...]  # the rule ids that refuse its words
    forms: tuple[str, ...]  # the word forms, as data; filled from the contract's lists


def _empty(*rules: str) -> WordClass:
    return WordClass(rules=rules, forms=())


# The 17 classes, in the order of the contract. A class with no forms yet is filled where its
# rule is written. The Causal row is a table of lemmas, here one line for each, every form written
# out; the others are written as the contract lists them.
# fmt: off
WORD_CLASSES: Final[Mapping[str, WordClass]] = {
    "causal": WordClass(
        rules=("D14",),
        forms=(
@@CAUSAL@@
        ),
    ),
    "confidence": WordClass(
        rules=("D14",),
        forms=(
@@CONFIDENCE@@
        ),
    ),
    "quantifier": WordClass(
        rules=("D6",),
        forms=(
@@QUANTIFIER@@
        ),
    ),
    "counterfactual": WordClass(
        rules=("D6",),
        forms=(
@@COUNTERFACTUAL@@
        ),
    ),
    "equivalence": WordClass(
        rules=("D6",),
        forms=(
@@EQUIVALENCE@@
        ),
    ),
    "noise": WordClass(
        rules=("D8",),
        forms=(
@@NOISE@@
        ),
    ),
    "range_phrases": WordClass(
        rules=("D8",),
        forms=(
@@COMPARATIVE@@
        ),
    ),
    "time": WordClass(
        rules=("D6",),
        forms=(
@@TIME@@
        ),
    ),
    "forecast": WordClass(
        rules=("D6",),
        forms=(
@@FORECAST@@
        ),
    ),
    "verdict": _empty("D14", "D15"),
    "direction": _empty("D6"),
    "share_coincidence": _empty("D9", "D13"),
    "singling_out": _empty("D13"),
    "closed_world": _empty("D12"),
    "mix_and_rate": _empty("D10"),
    "retention_lifecycle": _empty("D19"),
    "premise_agreement": _empty("D18"),
}
# fmt: on

# The two words of the noise class that are allowed beside `larger than all N earlier changes`, the
# five time words that an ISO date allows (and the kinds that never allow them), and the forms of a
# range phrase that are no registered phrase: each is refused wherever it stands (`range phrase
# form`), whether or not the sentence cites a range entry.
_UNUSUAL: Final = ("unusual", "unusually")
_AFTER: Final = ("after", "following", "since", "afterwards", "subsequently")
_AFTER_KINDS: Final = ("coincides", "hypothesis", "acts")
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

@@KEPT@@

# The lead of a message and what it advises, by the word class (and the part of one) it names.
_FAULTS: Final = {
    "causal": ("causal wording", "is refused in every section and kind, a hypothesis too: write what "
               "differed, not what caused it"),
    "confidence": ("confidence wording", "is refused: write the figure and the check, not how sure "
                   "it is"),
    "quantifier": ("quantifier", "is refused: write the figure of the cited entry, not a share or "
                   "a size in words"),
    "counterfactual": ("counterfactual wording", "is refused: write what the cited entries show, "
                       "not what would have been"),
    "equivalence": ("equivalence wording", "is refused: write the figure and the check, not that "
                    "nothing differs"),
    "noise": ("noise word", "is refused: write the figure and where it stands among the earlier "
              "changes, not what kind of result it is"),
    "comparative": ("comparative", "is refused in a sentence that cites a range entry: use a "
                    "registered range phrase, or write the figures"),
    "loose": ("range phrase form", "is no registered range phrase: write `larger than all N earlier "
              "changes` or `within the range of the N earlier changes` with the entries they need"),
    "forecast": ("forecast", "is refused: write what the data shows up to its last day"),
}
# What each part is searched with: a class whole, or the forms of a class that a rule takes apart.
_SEARCH: Final = {
    name: _pattern(WORD_CLASSES[name].forms)
    for name in ("causal", "confidence", "quantifier", "counterfactual", "equivalence", "forecast")
} | {
    "noise": _pattern(tuple(f for f in WORD_CLASSES["noise"].forms if f not in _UNUSUAL)),
    "unusual": _pattern(_UNUSUAL),
    "comparative": _pattern(WORD_CLASSES["range_phrases"].forms),
    "loose": _pattern(_LOOSE),
    "after": _pattern(_AFTER),
    "when": _pattern(tuple(f for f in WORD_CLASSES["time"].forms if f not in _AFTER)),
}
_COMPOUNDS: Final = _pattern(
    ("mix effect", "rate effect", "volume effect", "numerator effect", "denominator effect")
)
_DATE: Final = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
_RERUN: Final = re.compile(rf"(?<!\w)rerun\s+when\s+{_DATE}\s+is\s+complete(?!\w)")
_HOLDING: Final = re.compile(
    r"(?<!\w)holding\s[^,;:.]+?\sat\s+its\s+two[\s-]+period\s+average,\s+[^,;:]+?\s+would\s+have"
    r"\s+(?:risen|fallen|changed)\s+by\s+-?[0-9][0-9.,]*(?:\s*(?:pp|%))?"
)
# The statistics of the entries that make the counterfactual form a registered one.
_EFFECTS: Final = (
    "rate_effect_pp",
    "mix_effect_pp",
    "numerator_effect_pp",
    "denominator_effect_pp",
)
_ISO_DATE: Final = re.compile(rf"(?<![\w-]){_DATE}(?![\w-])")
_Line = tuple[str, str]  # a problem line: the rule id and the message


def _readings(text: str) -> list[str]:
    """The plain texts that a word is looked for in: the text, in every reading of its blank
    characters."""
    return [_plain(text, blank) for blank in readings(text)]


def _used(pattern: re.Pattern[str], plain: str) -> list[str]:
    """The listed words a plain text uses, with one space inside a phrase."""
    return [" ".join(match.group().split()) for match in pattern.finditer(plain)]


def _stat(entry: Entry) -> str | None:
    """The statistic that the location of an entry names; None for a parsed entry."""
    return parse(entry.location).keys.get("stat") if family_of(entry.location) else None


def _effect_cited(entries: list[Entry]) -> bool:
    """Whether the entries hold a rate, mix, numerator or denominator effect."""
    return any(_stat(entry) in _EFFECTS for entry in entries)


def _own_text(entries: list[Entry]) -> str:
    """The words that the text of the cited events writes, plain, between spaces: the name and the
    description of an event are its own and may hold a listed word (a `Boost weekend`)."""
    texts = [
        entry.text.split(" | ")[-1]
        for entry in entries
        if family_of(entry.location) == "event" and _stat(entry) == "description"
    ]
    return " " + " ".join(re.sub(r"[^\w-]+", " ", _plain(text)).strip() for text in texts) + " "


def _words(name: str, plain: str, own: str) -> list[str]:
    """The words of a part that a plain text uses, but those that a cited event writes itself."""
    return [word for word in _used(_SEARCH[name], plain) if f" {word} " not in own]


def _registered(
    plain: str, sentence: Sentence, entries: list[Entry]
) -> tuple[str, list[tuple[str, re.Match[str]]], list[re.Match[str]]]:
    """The plain text without its registered phrases, the range phrases that it held (the kind of
    each and its match) and the `smallest p` phrases."""
    plain = _RERUN.sub(" ", _COMPOUNDS.sub(" ", plain))
    if _effect_cited(entries):
        plain = _HOLDING.sub(" ", plain)
    value = (sentence.segment or "all").partition("=")[2].casefold()
    seg = rf"(?:{re.escape(value)}\s+)?" if value else ""
    changes = rf"earlier\s+{seg}changes"
    phrases = {
        "larger": rf"(?P<phrase>larger\s+than\s+all\s+(?P<n>[0-9]+)\s+{changes})"
        r"(?:,\s+measured\s+from\s+the\s+median\s+of\s+the\s+(?P<mn>[0-9]+)\s+and\s+this\s+change,"
        r"\s+(?P<m>-?[0-9]+(?:\.[0-9]+)?)%?)?",
        "within": rf"(?P<phrase>within\s+the\s+range\s+of\s+the\s+(?P<n>[0-9]+)\s+{changes})",
        "short": r"(?P<phrase>cannot\s+be\s+judged:\s+history\s+too\s+short)",
        "looks": r"(?P<phrase>[0-9]+\s+of\s+[0-9]+\s+looks\s+exceeded)",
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
    """The `range` entries of the declared series and window, by statistic."""
    if sentence.metric is None or sentence.windows is None or sentence.segment is None:
        return {}
    keys = {"metric": sentence.metric, "win": sentence.windows, "seg": sentence.segment}
    stats = ("n", "p_min", "median", "position")
    found = {stat: at.get(make("range", **keys, stat=stat)) for stat in stats}
    return {stat: entry for stat, entry in found.items() if entry is not None}


def _parameter(at: dict[str, Entry], name: str) -> Entry:
    """The entry of a registered parameter, which every run's ledger holds."""
    return at[make("parameters", name=name, stat="value")]


def _faults(
    entries: list[Entry],
    at: dict[str, Entry],
    series: dict[str, Entry],
    found: list[tuple[str, re.Match[str]]],
    smallest: list[re.Match[str]],
) -> list[_Line]:
    """The faults of the range phrases of a sentence, each a line that opens with `range phrase
    form` or `phrase against the position`."""
    cited = {entry.location for entry in entries}
    looks = any(family_of(entry.location) == "looks" for entry in entries)
    lines: list[_Line] = []

    def wrong(phrase: str, why: str) -> None:
        lines.append(("D8", f"range phrase form: '{phrase}' {why}"))

    def entry_of(stat: str) -> Entry | None:
        entry = series.get(stat)
        return entry if entry is not None and entry.location in cited else None

    for kind, match in found:
        phrase = " ".join(match["phrase"].split())
        history, position = series.get("n"), series.get("position")
        if history is None or position is None or history.value is None:
            wrong(phrase, "needs the `range` entry of the declared series and window")
            continue
        if entry_of("n") is None:
            wrong(phrase, "needs the `range` entry of the declared series and window cited: `n`")
        if not looks:
            wrong(phrase, "needs the `looks` entry cited")
        allowed = {
            "larger": (position.text == "beyond_all", "the position beyond_all"),
            "within": (position.text == "within", "the position within"),
            "short": (history.value < _parameter(at, "n_min").value, "an n below n_min"),
        }
        if kind in allowed and not allowed[kind][0]:
            lines.append(
                (
                    "D8",
                    f"phrase against the position: '{phrase}' needs {allowed[kind][1]}, and the "
                    f"range entry says position {position.text} at n {history.text}",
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
            median is not None and float(match["m"]) != median.value
        ):
            wrong(phrase, "writes a median clause whose N is not `n` or whose M is not the median")
        if match["mn"] is not None and entry_of("median") is None:
            wrong(phrase, "needs the `median` entry cited, for M")
    for held in smallest:
        history = series.get("n")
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
        said = f"{lead} ({_quoted(words)}) is allowed only beside `larger than all N earlier changes`"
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


def _read(
    plain: str,
    sentence: Sentence,
    entries: list[Entry],
    at: dict[str, Entry],
    own: str,
) -> list[_Line]:
    """The problem lines of one reading of a sentence, in the order of the contract's classes."""

    def refuse(part: str, code: str) -> list[_Line]:
        words = _words(part, plain, own)
        lead, advice = _FAULTS[part]
        return [(code, f"{lead} ({_quoted(words)}) {advice}")] if words else []

    plain, found, smallest = _registered(plain, sentence, entries)
    series = _series(sentence, at)
    lines: list[_Line] = []
    for part in ("causal", "confidence"):
        lines += refuse(part, "D14")
    for part in ("quantifier", "counterfactual", "equivalence"):
        lines += refuse(part, "D6")
    lines += refuse("noise", "D8")
    lines += _unusual(_words("unusual", plain, own), found, series, at)
    lines += _faults(entries, at, series, found, smallest)
    lines += refuse("loose", "D8")
    if any(family_of(entry.location) == "range" for entry in entries):
        lines += refuse("comparative", "D8")
    after = _words("after", plain, own)
    if after and sentence.kind in _AFTER_KINDS:
        lines.append(
            (
                "D6",
                f"time word ({_quoted(after)}) is refused in a sentence of kind {sentence.kind}: "
                "write the dates the cited entries hold",
            )
        )
    elif after and _ISO_DATE.search(plain) is None:
        lines.append(
            (
                "D6",
                f"time word ({_quoted(after)}) needs an ISO date in the sentence: write the date "
                "the cited entry holds",
            )
        )
    if when := _words("when", plain, own):
        lines.append(
            (
                "D6",
                f"time word ({_quoted(when)}) is refused in every kind: write the dates the "
                "cited entries hold",
            )
        )
    return lines + refuse("forecast", "D6")


def _lines(sentence: Sentence, entries: list[Entry], at: dict[str, Entry]) -> list[_Line]:
    """The problem lines of a sentence, each once, in every reading of its blank characters."""
    text = sentence.text
    if sentence.section == "premise":
        brief = [e for e in entries if e.trust == "parsed" and e.location.startswith("para")]
        text = _without_quotations(text, brief)
    own = _own_text(entries)
    found = [line for plain in _readings(text) for line in _read(plain, sentence, entries, at, own)]
    return list(dict.fromkeys(found))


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
            problems.append(Problem(code=found[MAX_PROBLEM_LINES][0], where=sentence.id, message=rest))
    return tuple(problems)
