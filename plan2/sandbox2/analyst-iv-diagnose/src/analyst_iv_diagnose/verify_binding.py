"""Check 3: binding. The kinds, the typed fields and the cited locations agree with each other.

D5: the kind is one of the section's; each cited entry's family is one the section may cite; the
`metric`, `win`, `ev` and `age` of a cited entry equal the sentence's and its `seg` equals it or
is `all` (a key an entry lacks is exempt, a relation's metric is exempt, and a sentence that
declares no window is not read against the windows); the declared segment and event are carried by
a cited entry; the segments and events that the text writes are the declared one (event names are
taken out of the text first, a value that is an ordinary word counts only between back ticks, a
value of four letters or more or one with a lower-case letter is found in any case and a short
value in capitals, `US`, only as it is written), and the declared segment is not written as its
complement (`non-iOS`, `not iOS`, `except iOS`, `excluding iOS`, `minus iOS`, `without iOS`,
`other than iOS`, `apart from iOS` and `but iOS` after `all` or `every`, with at most one word
between); `<S> is the only <noun> that fell` cites the `own_change_pct` of every segment of the
dimension, the noun is the dimension and S alone has the sign. D9: the split words
are of kind `accounts`, which cites a share that is not withheld and has the sign the words need.
D11: a segment's range is its own entry. A hypothesis
cites an entry that its `predicts` reads, when one is written, and the entries it reads are of
the metric it reads. D13: a sentence about an event (it declares one, cites an `event` entry or
writes a name or an id of one) of kind `describes` or `coincides` begins with the event's name
(`The release` may stand before it), then at most one apposition of the event's own words, then
only frames joined by `and`, a comma or a semicolon: `is dated <date>`, `has scope <scope>`, the
lag (`precedes the onset of <series> by <N> days`, `is dated on the onset day of <series>`, `is
dated <date>, <N> days after the onset of <series>`, by the sign of `lag_start`) and the filter of
the candidates (`is one of <N> listed events, ...`). Each figure, date, scope and series of a
frame is the one the entry it names holds; `days` reads `day` after the figure 1; the lag and the
filter need the evidence level 1, `in_window` and `scope_moved` both `yes`; the filter ends with one
of the three clauses about the installs, the one that the installs of the scope in the ledger allow
(the statement where the days are read, `the daily installs of the scope were not read` where only
the weeks are, `the installs of the scope were not read` where no entry of them is). The installs
statement, in the filter, on its own or in a product action, reads its percent, its days, the length
of the window and its first day against the installs entries of the series. The contrast
frame (F5) states the event's contrast: each rate, the date, the days a side and the age are read
against the `contrast` entry of the event. D10: a sentence that quotes a rate or a mix effect, or
writes `mix effect` or `rate effect` (the words of a brief paragraph that a premise sentence quotes
are not its own), cites both effects of one split, names its dimension and holds `marginal`;
`shifted toward(s)`, `audience` and `mix shift` cite the segment's two shares, and `shifted
toward(s)` needs a rising one; the reversal form `although the rate rose in both <noun>` cites both
effects, the overall change, the `reversal` entry and the rate term of every segment, and its
direction word agrees with each of them (the rate terms of the other segments are exempt from
`seg`). D19: a sentence that declares an age and is about a retention metric, or cites a `contrast`
entry, cites the retention `definition`, writes the age it declares as `D<n>` and no other (`W<n>`
and `Wk<n>` are ages too, in any case, and an ISO week is not one), and never `N-day`. Every word
that this check looks for in the text of a sentence is looked for in the text as check 4 reads it:
character references written out, NFKC, no accents, the Latin letters for their look-alikes,
emphasis marks as spaces, lower case, each run of white space one space, and every reading of a
blank character (a zero-width character or a soft hyphen as nothing and as a space); a segment
name is looked for in the same text with its case kept. The check of reasons and actions reads the
F3 clause of an action by `lag_frame`, the way a sentence about the event is read, and the check of
the gates finds the frames that place an event before the onset by `BEFORE_ONSET`, in the same
normal text.

A problem line starts with the words that name its fault, which the rows of the rules assert; a
sentence has at most MAX_PROBLEM_LINES lines and then one that counts the rest. A line names
entries by id and never prints a withheld entry's text or value.
"""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Final

from analyst_iv_diagnose.draft import (
    MAX_PROBLEM_LINES,
    SECTION_RULES,
    ClosedSets,
    DraftReport,
    Sentence,
    more_lines,
)
from analyst_iv_diagnose.figures import readings
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.readers.changelog import event_name
from analyst_iv_diagnose.verify_claims import _normal, _plain
from analyst_iv_diagnose.verify_figures import _periods, _without_quotations

# A family that a section may cite in part: the key and the value its entries must hold, and the
# sections that cite it so.
_ONLY: Final = {
    "retention": ("stat", "definition", ("premise", "what_moved", "range", "coincides")),
    "parameters": ("name", "L", ("coincides",)),
}
# The entries each prediction reads, by family and statistic: the ones without which its fit reads
# nothing. They are of the metric the prediction reads, whatever the sentence declares.
_READS: Final[Mapping[str, Mapping[str, tuple[str, ...]]]] = {
    "segment_holds_movement": {"split": ("share_of_change",)},
    "rate_moves_with_movement": {
        "retention": ("newcombe_low", "newcombe_high"),
        "split": ("rate_change_pp",),
    },
    "new_players_move_with_movement": {
        "installs": ("change_pct",),
        "lifecycle": ("new_change_pct",),
    },
}
_ENUMERATION: Final = re.compile(
    r"\bis the only (?P<noun>[\w ]+?) that (?P<verb>fell|rose)\b", re.IGNORECASE
)
_ACCOUNTS: Final = re.compile(r"\baccounts for\b", re.IGNORECASE)
_CONCENTRATED: Final = re.compile(r"\bis concentrated in\b", re.IGNORECASE)
_OFFSETS: Final = re.compile(r"\boffsets\b", re.IGNORECASE)

_DATE: Final = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
_JOIN: Final = re.compile(r"\s*[,;]\s*|\s+and\s+")
_END: Final = r"(?=\s*[,;]|\s+and\s|$)"  # a frame ends before a join or at the end of the text
_WORD: Final = re.compile(r"\w+(?:[.'-]\w+)*")
_SMALL: Final = frozenset({"a", "an", "the", "with", "and", "of", "for", "in", "on", "to"})
# The two clauses of the installs that read nothing, and the clause that each ledger allows.
_NOT_READ: Final = {
    "the daily installs of the scope were not read": "daily",
    "the installs of the scope were not read": "none",
}
_CLAUSE_WRITTEN: Final = {
    "statement": "the installs statement",
    "daily": "`the daily installs of the scope were not read`",
    "none": "`the installs of the scope were not read`",
}
_CLAUSE_BECAUSE: Final = {
    "statement": "the ledger holds the days of the installs of the scope",
    "daily": "the ledger holds only the weeks of the installs of the scope",
    "none": "the ledger holds no installs of the scope",
}
_MIX_RATE_EFFECTS: Final = ("mix_effect_pp", "rate_effect_pp")
_MARGINAL: Final = re.compile(r"\bmarginal\b", re.IGNORECASE)
_EFFECT_WORDS: Final = re.compile(r"\b(?:mix|rate)\s+effects?\b", re.IGNORECASE)
_REVERSAL: Final = re.compile(r"\balthough the rate (rose|fell) in both \w+", re.IGNORECASE)
_AUDIENCE: Final = re.compile(r"\b(?:audience|mix shift)\b", re.IGNORECASE)
_SHIFTED: Final = re.compile(r"\bshifted towards?\b", re.IGNORECASE)
_AGE: Final = re.compile(r"\b(d|wk|w)([0-9]+)\b")  # read in the lower case of `_reads`
_N_DAY: Final = re.compile(r"\b[0-9]+-day\b", re.IGNORECASE)
_PERCENT: Final = r"[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?"
# The installs statement: the percent (`fell` is below the base week, `rose` above it), the days on
# that side, the length of the window and the first day on that side.
INSTALLS: Final = re.compile(
    rf"[^;]+? installs (?:fell (?P<fell>{_PERCENT})\s*% and were (?P<below>below)|rose "
    rf"(?P<rose>{_PERCENT})\s*% and were (?P<above>above)) the same weekday of the base week on "
    rf"(?P<days>[0-9]+) of the (?P<length>[0-9]+) days?, first on (?P<date>{_DATE})"
)
_PRECEDES: Final = "precedes the onset of"
# The frames, in the order they are tried: the longer `is dated` first.
_FRAMES: Final = (
    (
        "F6",
        rf"is dated (?P<date>{_DATE}), (?P<n>[0-9]+) (?P<day>days?) after the onset of "
        rf"(?P<series>.+?){_END}",
    ),
    ("F1", rf"is dated (?P<date>{_DATE})(?!\w)"),
    ("F3", rf"is dated on the onset day of (?P<series>.+?){_END}"),
    ("F2", rf"has scope (?P<scope>.+?){_END}"),
    (
        "F5",
        r"has (?P<series>.+?) installs retaining (?P<rate>[0-9]+(?:\.[0-9]+)?)% at "
        rf"D(?P<age>[0-9]+) from (?P<date>{_DATE}) against (?P<before>[0-9]+(?:\.[0-9]+)?)% in the "
        rf"(?P<n>[0-9]+) (?P<day>days?) before{_END}",
    ),
    ("F3", rf"{_PRECEDES} (?P<series>.+?) by (?P<n>[0-9]+) (?P<day>days?)(?!\w)"),
    (
        "F4",
        r"is one of (?P<n>[0-9]+) listed events, (?P<k1>[0-9]+) of them within (?P<l>[0-9]+) "
        r"(?P<ld>days?) before the onset, (?P<k2>[0-9]+) of them in a scope that moved with the "
        r"net change; the same filter names at least (?P<k1b>[0-9]+) of the listed events on "
        r"(?P<a>[0-9]+) of the (?P<b>[0-9]+) (?P<bd>days?) of the two windows; "
        r"(?:(?P<installs>.+?); )?a cause that is not logged cannot be found(?!\w)",
    ),
)
_FRAME_PATTERNS: Final = tuple((name, re.compile(text, re.IGNORECASE)) for name, text in _FRAMES)
# The frames that place an event before the onset (F3 above 0 and F4), and the two forms of F3 that
# no reason may hold: searched in the text as `squeezed` gives it, in any case.
BEFORE_ONSET: Final = re.compile(
    rf"\b{_PRECEDES}\b|\bis one of \d+ listed events?\b", re.IGNORECASE
)
LAG_WORDS: Final = re.compile(rf"\b(?:{_PRECEDES}|is dated on the onset day of)\b", re.IGNORECASE)

_Line = tuple[str, str]  # a problem line: the rule id and the message


def squeezed(text: str) -> str:
    """The text with each run of white space (a no-break space, a line break) as one space: the
    text that the frames are read in."""
    return " ".join(text.split())


def _decimal(text: str) -> str:
    """The text with each decimal digit of another script (full-width ones are NFKC's) as 0 to 9."""
    return "".join(
        str(unicodedata.digit(char)) if char.isdecimal() and not char.isascii() else char
        for char in text
    )


def _reads(text: str) -> list[str]:
    """The text as check 4 reads it, once for each reading of a blank character: its words are
    found in lower case, with no accent, no mark of emphasis and the Latin letters for their
    look-alikes, and a run of white space of any kind is one space, so that a trigger written with
    one space is found however the sentence spaces it."""
    return [squeezed(_decimal(_plain(text, blank))) for blank in readings(text)]


def _found(pattern: re.Pattern[str], text: str) -> re.Match[str] | None:
    """The first match of the pattern in a reading of the text (see `_reads`)."""
    return next((found for read in _reads(text) if (found := pattern.search(read))), None)


@dataclass(frozen=True)
class _Cited:
    """A cited entry that has a family: its keys are read from its location."""

    entry: Entry
    family: str
    keys: Mapping[str, str]

    @property
    def stat(self) -> str:
        return self.keys["stat"]


@dataclass(frozen=True)
class _Event:
    """A change-log event as its description entry writes it."""

    id: str
    scope: str | None
    name: str
    dates: str
    kind: str  # the kind's noun: `release`, `bank holiday` for bank_holiday
    words: frozenset[str]  # the words of its kind, name and description


def _events(ledger: Ledger) -> list[_Event]:
    """The events of the log: `ev5 | 2026-11-19 | release | platform=iOS | iOS 3.4: new tutorial`
    is ev5, a release dated 2026-11-19 of the scope platform=iOS, named iOS 3.4."""
    found = []
    for entry in ledger:
        if family_of(entry.location) != "event":
            continue
        keys = parse(entry.location).keys
        if keys["stat"] != "description":
            continue
        fields = entry.text.split(" | ")
        scope = fields[3] if len(fields) == 5 else None
        kind = fields[2].replace("_", " ") if len(fields) > 2 else ""
        dates = fields[1] if len(fields) > 1 else ""
        words = frozenset(_WORD.findall(f"{kind} {fields[-1]}".casefold()))
        found.append(_Event(keys["ev"], scope, event_name(fields[-1]), dates, kind, words))
    return found


def _declared(value: object) -> str:
    return "none" if value is None else str(value)


def _whole(word: str, *, ignore_case: bool = True) -> re.Pattern[str]:
    return re.compile(rf"(?<!\w){re.escape(word)}(?!\w)", re.IGNORECASE if ignore_case else 0)


def _name(value: str) -> re.Pattern[str]:
    """How a segment's value is looked for in a text that keeps its case. A value that is an
    ordinary word (`free`, `2`) is a name only between back ticks. Any other is found in any case
    when it has four letters or more or a lower-case letter (`Android`, `iOS`, `EMEA`) and only as
    it is written when it is short and in capitals (`US`, `ROW`: `us` and `row` are words)."""
    if value == value.lower():
        return _whole(f"`{value}`")
    letters = sum(char.isalpha() for char in value)
    return _whole(value, ignore_case=letters >= 4 or any(char.islower() for char in value))


# What turns a segment into everything else: `non-iOS`, `not iOS`, `except for iOS`, `excluding`,
# `minus`, `without`, `other than`, `apart from`, and `but` after `all` or `every` (`all platforms
# but iOS`, `everything but iOS`), where it is no conjunction (`fell 3% but iOS fell 12%`).
_NEGATOR: Final = (
    r"(?<!\w)(?:non[\s-]*|(?:not|except|excluding|minus|without|other[\s-]+than|apart[\s-]+from)"
    r"[\s-]+|(?:all|any\w*|every\w*)(?:\s+\w+)?\s+but\s+)(?:for\s+)?"
)


def _complement(value: str) -> re.Pattern[str]:
    """The value of the declared segment after a word that negates it."""
    name = _name(value)
    return re.compile(f"(?i:{_NEGATOR}){name.pattern}", name.flags)


def _names(
    sentence: Sentence, brief: list[Entry], events: list[_Event], closed: ClosedSets
) -> tuple[list[_Line], set[str]]:
    """The segments and events that the text writes and the sentence does not declare, and the
    events it writes. The quotations of the brief are the brief's words, and the names of the events
    are taken out of the text first, so that the `iOS` of `iOS 3.4` is no segment. The longest
    name is taken first, so that `iOS 3.4.1` is not read as `iOS 3.4`, and of events that carry one
    name the declared one is, so that a name that two events share is the declared event's. What
    is left is read with its case kept, in every reading of its blank characters: a segment that
    is not the declared one is named by `_name`, and the declared one is not written as everything
    else (`_complement`)."""
    lines: list[_Line] = []
    text = _without_quotations(sentence.text, brief)
    written: set[str] = set()
    for event in sorted(events, key=lambda e: (-len(e.name), e.id != sentence.event)):
        if _whole(event.name).search(text):
            written.add(event.id)
            text = _whole(event.name).sub(" ", text)
    written |= {e.id for e in events if _whole(e.id).search(text)}
    lines += [
        (
            "D5",
            f"text names an event that is not the declared one: {name}; the sentence "
            f"declares {_declared(sentence.event)}",
        )
        for name in sorted(written - {sentence.event})
    ]
    own = {part.partition("=")[2] for part in (sentence.segment or "").split(";")}
    values = (
        {part.partition("=")[2] for segment in closed.segments for part in segment.split(";")}
        - own
        - {""}
    )
    reads = [squeezed(_normal(text, blank)) for blank in readings(text)]
    for value in sorted(values):
        pattern = _name(value)
        if any(pattern.search(read) for read in reads):
            lines.append(
                (
                    "D5",
                    f"text names a segment that is not the declared one: {value}; the sentence "
                    f"declares {_declared(sentence.segment)}",
                )
            )
    for value in sorted(own - {""}):
        pattern = _complement(value)
        if found := next((m for read in reads if (m := pattern.search(read))), None):
            lines.append(
                (
                    "D5",
                    f"text negates the declared segment: `{found.group()}` is the complement of "
                    f"{value}; the sentence declares {_declared(sentence.segment)} and writes "
                    "what that segment's own entries hold",
                )
            )
    return lines, written


def _cited(sentence: Sentence, ledger: Ledger) -> list[_Cited]:
    """The cited entries that are a family's; an id the ledger lacks is for check 1, an entry of
    the sender's file for check 2."""
    found = []
    for cite in sentence.distinct_cites:
        entry = ledger.get(cite)
        if entry is not None and (family := family_of(entry.location)) is not None:
            found.append(_Cited(entry, family, parse(entry.location).keys))
    return found


def _section(sentence: Sentence, cited: list[_Cited]) -> list[_Line]:
    """The kind is one of the section's, and each cited entry is of a family it may cite."""
    rule = SECTION_RULES[sentence.section]
    lines: list[_Line] = []
    if sentence.kind not in rule.kinds:
        lines.append(
            (
                "D5",
                f"kind not allowed: {sentence.kind} is not a kind of {sentence.section}; it takes "
                f"{', '.join(rule.kinds)}",
            )
        )
    for c in cited:
        only = _ONLY.get(c.family)
        if rule.may_cite is not None and c.family not in rule.may_cite:
            lines.append(
                (
                    "D5",
                    f"family not allowed: {c.entry.id} is a {c.family} entry, which "
                    f"{sentence.section} does not cite; it cites {', '.join(rule.may_cite)}",
                )
            )
        elif only and sentence.section in only[2] and c.keys[only[0]] != only[1]:
            lines.append(
                (
                    "D5",
                    f"family not allowed: {c.entry.id} is a {c.family} entry other than its "
                    f"{only[1]}, the only one that {sentence.section} cites",
                )
            )
    return lines


def _fields(sentence: Sentence, cited: list[_Cited], exempt: set[str]) -> list[_Line]:
    """`metric`, `win`, `ev` and `age` equal, `seg` equal or `all`; a key an entry lacks is exempt.
    The entries a hypothesis's prediction reads are of the metric it reads; the windows are not
    read when the sentence declares none."""
    read = _READS.get(sentence.predicts or "", {}) if sentence.kind == "hypothesis" else {}
    age = None if sentence.age is None else str(sentence.age)
    lines: list[_Line] = []
    for c in cited:
        keys, entry = c.keys, c.entry.id
        if (
            "metric" in keys
            and keys["metric"] != sentence.metric
            and c.family != "relation"
            and c.stat not in read.get(c.family, ())
        ):
            lines.append(
                (
                    "D5",
                    f"metric differs: {entry} is of {keys['metric']}; the sentence declares "
                    f"{_declared(sentence.metric)}",
                )
            )
        if sentence.windows is not None and keys.get("win", sentence.windows) != sentence.windows:
            lines.append(
                (
                    "D5",
                    f"window differs: {entry} is of {keys['win']}; the sentence declares "
                    f"{sentence.windows}",
                )
            )
        if "ev" in keys and keys["ev"] != sentence.event:
            lines.append(
                (
                    "D5",
                    f"event differs: {entry} is of {keys['ev']}; the sentence declares "
                    f"{_declared(sentence.event)}",
                )
            )
        if "age" in keys and keys["age"] != age:
            lines.append(
                (
                    "D5",
                    f"age differs: {entry} is of age {keys['age']}; the sentence declares "
                    f"{_declared(sentence.age)}",
                )
            )
        if keys.get("seg", "all") not in ("all", sentence.segment) and entry not in exempt:
            lines.append(
                (
                    "D5",
                    f"seg of a cited entry is not the declared one: {entry} is of {keys['seg']}; "
                    f"the sentence declares {_declared(sentence.segment)}",
                )
            )
    return lines


def _carried(sentence: Sentence, cited: list[_Cited], events: list[_Event]) -> list[_Line]:
    """The declared segment is the `seg` of a cited entry or the scope of a cited event; the
    declared event is the `ev` of a cited entry."""
    lines: list[_Line] = []
    scopes = {c.keys["seg"] for c in cited if "seg" in c.keys}
    scopes |= {e.scope for e in events if any(c.keys.get("ev") == e.id for c in cited)} - {None}
    if sentence.segment not in (None, "all") and sentence.segment not in scopes:
        lines.append(
            (
                "D5",
                f"declared segment not carried: no cited entry is of {sentence.segment}; cite "
                "an entry of that segment",
            )
        )
    if sentence.event is not None and all(c.keys.get("ev") != sentence.event for c in cited):
        lines.append(
            (
                "D5",
                f"declared event not carried: no cited entry is of {sentence.event}; cite its "
                "description",
            )
        )
    return lines


def _enumeration(
    sentence: Sentence, cited: list[_Cited], ledger: Ledger
) -> tuple[list[_Line], set[str]]:
    """`S is the only <noun> that fell` cites the own change of every segment of one dimension, and
    S alone has the sign. The entries of the other segments are exempt from `seg`."""
    said = _found(_ENUMERATION, sentence.text)
    if said is None:
        return [], set()
    fell = said["verb"] == "fell"
    own = [c for c in cited if c.family == "split" and c.stat == "own_change_pct"]
    mine = next((c for c in own if c.keys["seg"] == sentence.segment), None)
    if mine is None:
        return [
            ("D5", "enumeration incomplete: no own_change_pct of the declared segment is cited")
        ], set()
    dim = mine.keys["dim"]
    lines: list[_Line] = []
    noun = squeezed(_plain(dim))
    if said["noun"] != noun:
        lines.append(
            (
                "D5",
                f"enumeration noun: `{said['noun']}` is not the dimension of the cited segments; "
                f"write `{dim}`",
            )
        )
    cites = {c.entry.id for c in own}
    group = [
        (entry, keys)
        for entry in ledger
        if family_of(entry.location) == "split"
        and (keys := parse(entry.location).keys).get("dim") == dim
        and keys["metric"] == mine.keys["metric"]
        and keys["win"] == mine.keys["win"]
        and "age" not in keys
    ]
    missing = [
        entry.id
        for entry, keys in group
        if keys["stat"] == "own_change_pct"
        and not keys["seg"].endswith("=(other)")
        and entry.id not in cites
    ]
    if missing:
        lines.append(
            (
                "D5",
                f"enumeration incomplete: the own_change_pct of {', '.join(missing)} is not cited",
            )
        )
    if any(keys["seg"].endswith("=(other)") for _, keys in group):
        lines.append(
            ("D5", f"enumeration incomplete: {dim} has an (other) group, which no sentence lists")
        )

    def moved(entry: Entry) -> bool:
        return entry.value is not None and (entry.value < 0 if fell else entry.value > 0)

    verb = "fell" if fell else "rose"
    wrong = [f"{mine.entry.id} did not {verb}"] if not moved(mine.entry) else []
    wrong += [f"{c.entry.id} also {verb}" for c in own if c is not mine and moved(c.entry)]
    if wrong:
        lines.append(
            (
                "D5",
                f"enumeration sign: {sentence.segment} is not the only one that {verb}: "
                f"{'; '.join(wrong)}",
            )
        )
    return lines, cites


def _split_words(sentence: Sentence, cited: list[_Cited], written: set[str]) -> list[_Line]:
    """D9. The words are of kind `accounts`, whose share is not withheld, is of one dimension and
    of the declared segment, and has the sign the words need."""
    text = sentence.text
    words = [
        word
        for word, pattern in (
            ("accounts for", _ACCOUNTS),
            ("is concentrated in", _CONCENTRATED),
            ("offsets", _OFFSETS),
        )
        if _found(pattern, text)
    ]
    if sentence.kind != "accounts":
        return [
            (
                "D9",
                f"split words belong to kind accounts: `{w}` is in a sentence of kind "
                f"{sentence.kind}",
            )
            for w in words
        ]
    lines: list[_Line] = []
    if sentence.event is not None or written:
        lines.append(("D9", "event in a sentence that accounts: it declares and names no event"))
    shares = [c for c in cited if c.family == "split" and c.stat == "share_of_change"]
    if not shares:
        return [*lines, ("D9", "no share cited: it cites the share_of_change of its segment")]
    if held := [c.entry.id for c in shares if c.entry.withheld]:
        lines.append(
            (
                "D9",
                f"withheld share: {', '.join(held)} is withheld, a segment under the floor "
                "gets no share words",
            )
        )
    if len({c.keys["dim"] for c in shares}) > 1:
        lines.append(("D9", "shares of two dimensions: it cites the shares of one dimension"))
    mine = [c for c in shares if c.keys["seg"] == sentence.segment]
    if not mine:
        lines.append(("D9", f"share of another segment: none is of {_declared(sentence.segment)}"))
    share = next((c.entry for c in mine if not c.entry.withheld), None)
    if share is None or share.value is None:
        return lines
    if "accounts for" in words and share.value <= 0:
        lines.append(
            (
                "D9",
                f"share sign: `accounts for` needs a share of the net change's sign, above "
                f"0; {share.id} reads {share.text}",
            )
        )
    if "offsets" in words and share.value >= 0:
        lines.append(
            (
                "D9",
                f"share sign: `offsets` needs a share of the other sign, below 0; "
                f"{share.id} reads {share.text}",
            )
        )
    if "is concentrated in" in words:
        base = next(
            (
                c.entry
                for c in cited
                if c.family == "split"
                and c.stat == "share_base"
                and c.keys["seg"] == sentence.segment
            ),
            None,
        )
        if base is None or base.value is None:
            lines.append(("D9", "base share not cited: `is concentrated in` cites the share_base"))
        elif share.value <= base.value:
            lines.append(
                (
                    "D9",
                    f"share not above its base: {share.id} reads {share.text}, {base.id} "
                    f"reads {base.text}",
                )
            )
        if share.text not in text:
            lines.append(("D9", f"share not stated: the sentence writes no {share.text}"))
    return lines


def _range(sentence: Sentence, cited: list[_Cited]) -> list[_Line]:
    """D11. A sentence about a segment's range cites that segment's own range entry."""
    ranges = [c for c in cited if c.family == "range"]
    if (
        sentence.segment in (None, "all")
        or not ranges
        or any(c.keys["seg"] == sentence.segment for c in ranges)
    ):
        return []
    return [
        (
            "D11",
            f"no range entry for the segment: no cited range entry is of {sentence.segment}; a "
            "segment has one only where a change-log scope names it",
        )
    ]


def _prediction(sentence: Sentence, cited: list[_Cited], ledger: Ledger) -> list[_Line]:
    """A hypothesis that declares no event cites an entry its `predicts` reads, when the ledger
    holds one for its segment, age and window that is not withheld (a withheld share is a
    prediction that reads nothing). An event is read through its relation, which a later check
    binds."""
    reads = _READS.get(sentence.predicts or "", {}) if sentence.kind == "hypothesis" else {}
    if sentence.event is not None or any(c.stat in reads.get(c.family, ()) for c in cited):
        return []
    scope = {"seg": sentence.segment, "age": None if sentence.age is None else str(sentence.age)}
    readable = []
    for entry in ledger:
        family = family_of(entry.location)
        if family not in reads or entry.withheld:
            continue
        keys = parse(entry.location).keys
        if (
            keys["stat"] in reads[family]
            and all(keys[key] == value for key, value in scope.items() if key in keys)
            and (sentence.windows is None or keys.get("win", sentence.windows) == sentence.windows)
        ):
            readable.append(entry.id)
    if not readable:
        return []
    return [
        (
            "D5",
            f"prediction not read: {sentence.predicts} reads {', '.join(readable)}; the sentence "
            "cites none of them",
        )
    ]


def _split_of(c: _Cited) -> tuple[str, str, str, str, str]:
    """The split that a cited entry belongs to: the metric, window, dimension, segment and age."""
    keys = c.keys
    return keys["metric"], keys["win"], keys["dim"], keys["seg"], keys.get("age", "")


def _mix_rate(
    sentence: Sentence, cited: list[_Cited], ledger: Ledger, brief: list[Entry]
) -> tuple[list[_Line], set[str]]:
    """D10. A sentence that quotes a rate or a mix effect, or writes `mix effect` or `rate effect`
    (the words of the brief that it quotes are not its own), cites both effects of one split, names
    the dimension and holds `marginal`. `shifted toward`, `audience` and `mix shift` cite the
    share_base and share_current of the declared segment, and `shifted toward` needs a share that
    rose. The reversal form cites the overall change, both effects, the `reversal` entry (reading
    yes) and the rate term of every segment of the split, and its direction word is the sign of
    each of them; the rate terms of the segments are exempt from `seg`."""
    text = sentence.text
    lines: list[_Line] = []
    exempt: set[str] = set()
    effects = [c for c in cited if c.family == "split" and c.stat in _MIX_RATE_EFFECTS]
    said = _found(_REVERSAL, text)
    if effects or _found(_EFFECT_WORDS, _without_quotations(text, brief)):
        stats: dict[tuple[str, ...], set[str]] = defaultdict(set)
        for c in effects:
            stats[_split_of(c)].add(c.stat)
        if not any(set(_MIX_RATE_EFFECTS) <= held for held in stats.values()):
            lines.append(
                (
                    "D10",
                    "both effects: a sentence that quotes a rate or a mix effect cites both "
                    f"effects of one split (mix_effect_pp and rate_effect_pp); it cites "
                    f"{', '.join(c.entry.id for c in effects) or 'none'}",
                )
            )
        for dim in sorted({c.keys["dim"] for c in effects}):
            if not _found(re.compile(rf"\b{re.escape(dim)}s?\b", re.IGNORECASE), text):
                lines.append(("D10", f"dimension: the sentence names no dimension; write {dim}"))
        if not _found(_MARGINAL, text):
            lines.append(
                ("D10", "marginal: the effects of a split are marginal, so the sentence says so")
            )
    if _found(_AUDIENCE, text) or _found(_SHIFTED, text):
        lines += _shares(sentence, cited)
    if said is not None:
        reversal, found = _reversal(sentence, cited, ledger, said[1], effects)
        lines += reversal
        exempt = found
    return lines, exempt


def _shares(sentence: Sentence, cited: list[_Cited]) -> list[_Line]:
    """`shifted toward`, `audience` and `mix shift` cite the two shares of the declared segment;
    `shifted toward` needs the share to have risen."""
    mine = {
        c.stat: c
        for c in cited
        if c.family == "split"
        and c.stat in ("share_base", "share_current")
        and c.keys["seg"] == sentence.segment
    }
    if len(mine) < 2:
        return [
            (
                "D10",
                f"shares: `audience`, `mix shift` and `shifted toward` cite the share_base and "
                f"share_current of {_declared(sentence.segment)}",
            )
        ]
    base, current = mine["share_base"].entry, mine["share_current"].entry
    if (
        _found(_SHIFTED, sentence.text)
        and base.value is not None
        and current.value is not None
        and current.value <= base.value
    ):
        return [
            (
                "D10",
                f"shifted toward a falling share: {current.id} reads {current.text} against "
                f"{base.id} at {base.text}, and `shifted toward` needs a share that rose",
            )
        ]
    return []


def _reversal(
    sentence: Sentence, cited: list[_Cited], ledger: Ledger, verb: str, effects: list[_Cited]
) -> tuple[list[_Line], set[str]]:
    """The reversal form `although the rate rose|fell in both <noun>`."""
    held = [c for c in cited if c.family == "split" and c.stat == "reversal"]
    split = _split_of(held[0]) if held else (_split_of(effects[0]) if effects else None)
    missing: list[str] = []
    if not any(c.family == "movement" and c.stat == "change_pp" for c in cited):
        missing.append("the overall change (movement change_pp)")
    if not held:
        missing.append("the reversal entry")
    if not set(_MIX_RATE_EFFECTS) <= {e.stat for e in effects if _split_of(e) == split}:
        missing.append("both effects of the split")
    terms = [
        entry
        for entry in ledger
        if family_of(entry.location) == "split"
        and split is not None
        and (keys := parse(entry.location).keys).get("stat") == "rate_term_pp"
        and (keys["metric"], keys["win"], keys["dim"], keys.get("age", "")) == split[:3] + split[4:]
    ]
    cited_terms = {c.entry.id: c for c in cited if c.family == "split" and c.stat == "rate_term_pp"}
    if not_cited := [e.id for e in terms if e.id not in cited_terms]:
        missing.append(f"the rate term of every segment ({', '.join(not_cited)} not cited)")
    lines: list[_Line] = []
    if missing:
        lines.append(("D10", f"reversal form: the form cites {'; '.join(missing)}"))
    if held and held[0].entry.text != "yes":
        lines.append(
            (
                "D10",
                f"reversal form: {held[0].entry.id} reads {held[0].entry.text}, and the form "
                "stands only where the reversal entry reads yes",
            )
        )
    wrong = [
        f"{c.entry.id} reads {c.entry.text}"
        for c in cited_terms.values()
        if c.entry.value is not None
        and (c.entry.value < 0 if verb == "rose" else c.entry.value > 0)
    ]
    if wrong:
        lines.append(
            (
                "D10",
                f"reversal form: the rate {verb} in both, but {'; '.join(wrong)}",
            )
        )
    return lines, set(cited_terms)


def _ages(text: str) -> list[str]:
    """The ages a text writes, each once, as `D<n>`, `W<n>` or `Wk<n>` whatever the case and the
    digits (full-width, Arabic-Indic), in the order of their numbers. An ISO week (`2026-W47`) is a
    period, not an age."""
    found = {
        (int(number), f"{kind.capitalize()}{number}")
        for read in _reads(text)
        for kind, number in _AGE.findall(_periods(read)[0])
    }
    return [age for _, age in sorted(found)]


def _retention(sentence: Sentence, cited: list[_Cited], defined: set[str]) -> list[_Line]:
    """D19. A sentence that declares an age and is about a retention metric (one the ledger defines)
    or cites a `contrast` entry, which carries no metric to tie it to one, cites the `definition`
    entry of the retention, writes the age it declares as `D<n>` and no other, and never `N-day`."""
    contrast = any(c.family == "contrast" for c in cited)
    if sentence.age is None or not (contrast or sentence.metric in defined):
        return []
    lines: list[_Line] = []
    if not any(c.family == "retention" and c.stat == "definition" for c in cited):
        lines.append(
            (
                "D19",
                f"the definition entry is not cited: a sentence about D{sentence.age} retention "
                "cites the definition entry of that age",
            )
        )
    ages = _ages(sentence.text)
    if len(ages) > 1:
        lines.append(
            (
                "D19",
                f"two ages: the sentence writes {', '.join(ages)}; it writes one age, the one it "
                "declares",
            )
        )
    elif not ages:
        lines.append(
            (
                "D19",
                f"writes no age: the sentence declares D{sentence.age} and writes it as "
                f"`D{sentence.age}`; a sentence that is not about the retention declares no age",
            )
        )
    elif ages != [f"D{sentence.age}"]:
        lines.append(
            (
                "D19",
                f"the age written is {ages[0]}; the sentence declares D{sentence.age}",
            )
        )
    if found := _found(_N_DAY, sentence.text):
        lines.append(
            (
                "D19",
                f"the age is written N-day: `{found.group()}` is written D<n>, as `D"
                f"{sentence.age}`",
            )
        )
    return lines


@dataclass(frozen=True)
class _Reading:
    """What the frames of one sentence are read against: its event, the series of the event's
    relation (the declared segment, else `all`, else the first) and the entries a frame names."""

    sentence: Sentence
    event: _Event
    held: list[_Cited]
    seg: str | None

    def entry(self, family: str, **keys: str) -> Entry | None:
        if self.sentence.windows is not None and family in ("relation", "candidates"):
            keys["win"] = self.sentence.windows
        found = [
            c
            for c in self.held
            if c.family == family and all(c.keys.get(key) == value for key, value in keys.items())
        ]
        found.sort(key=lambda c: c.keys.get("metric") != self.sentence.metric)
        return found[0].entry if found else None

    def relation(self, stat: str) -> Entry | None:
        if self.seg is None:
            return None
        return self.entry("relation", ev=self.event.id, seg=self.seg, stat=stat)

    def count(self, stat: str) -> Entry | None:
        return None if self.seg is None else self.entry("candidates", seg=self.seg, stat=stat)


def _held(ledger: Ledger) -> list[_Cited]:
    """The entries that the frames read: relations, candidates, coverage, parameters, the installs
    of the scope, the length of the window and the contrast of an event."""
    found = []
    for entry in ledger:
        family = family_of(entry.location)
        if family in (
            "relation",
            "candidates",
            "coverage",
            "parameters",
            "installs",
            "window",
            "contrast",
        ):
            found.append(_Cited(entry, family, parse(entry.location).keys))
    return found


def _series(seg: str) -> str:
    """How a frame names a series: `the total` for `all`, else the values of its segment."""
    return "the total" if seg == "all" else " ".join(p.partition("=")[2] for p in seg.split(";"))


def _slot(what: str, written: str, entry: Entry | None, sign: int = 1) -> list[_Line]:
    """A figure of a frame is the figure of the entry it names (its magnitude, for `sign` -1)."""
    if entry is None or entry.withheld or entry.value is None:
        return [("D13", f"frame slot: {what} has no entry in the ledger to be read against")]
    if float(written) == sign * entry.value:
        return []
    return [("D13", f"frame slot: {what} writes {written}, but {entry.id} reads {entry.text}")]


def _day(what: str, figure: str, word: str) -> list[_Line]:
    """`day` stands after the figure 1 and `days` after every other."""
    right = "day" if int(figure) == 1 else "days"
    if word.lower() == right:
        return []
    return [
        (
            "D13",
            f"frame day: {what} writes {figure} {word}; `day` stands after the figure 1 and "
            f"`days` after every other, so write {figure} {right}",
        )
    ]


def _lag(reading: _Reading, given: Mapping[str, str | None]) -> list[_Line]:
    """F3 at a lag above 0 or on the onset day (at 0) and F6 (below 0): the form that the sign of
    `lag_start` takes, its figure, its date and its series."""
    entry = reading.relation("lag_start")
    lag = None if entry is None or entry.withheld else entry.value
    if given["date"] is not None:
        form, need, sign = "F6", "a lag below 0", -1
        right = lag is not None and lag < 0
    elif given["n"] is not None:
        form, need, sign = "F3", "a lag of at least 1 day", 1
        right = lag is not None and lag >= 1
    else:
        form, need, sign = "F3", "a lag of 0", 1
        right = lag == 0
    lines: list[_Line] = []
    if lag is None:
        lines += _slot("the lag", given["n"] or "0", entry)
    elif not right:
        lines.append(
            (
                "D13",
                f"frame {form}: this form needs {need}, and the lag_start of the relation reads "
                f"{lag:g}: write `precedes the onset of <series> by <N> days` above 0, `is dated "
                "on the onset day of <series>` at 0 and `is dated <date>, <N> days after the "
                "onset of <series>` below 0",
            )
        )
    elif given["n"] is not None:
        lines += _slot("the number of days", given["n"], entry, sign)
        lines += _day("the lag", given["n"], str(given["day"]))
    if given["date"] is not None:
        lines += _date(reading, given["date"])
    wanted = _series(reading.seg or reading.sentence.segment or "all")
    if given["series"] != wanted:
        lines.append(
            (
                "D13",
                f"frame slot: the series is {given['series']}, but the relation of "
                f"{reading.event.id} is of {wanted}",
            )
        )
    return lines


def _date(reading: _Reading, written: str) -> list[_Line]:
    if written in reading.event.dates:
        return []
    return [
        (
            "D13",
            f"frame slot: the date is {written}, but {reading.event.id} is dated "
            f"{reading.event.dates}",
        )
    ]


def _level(reading: _Reading) -> list[_Line]:
    """F3 and F4 need the evidence level 1: the event in the window, and a scope that moved."""
    lines: list[_Line] = []
    for stat in ("in_window", "scope_moved"):
        entry = reading.relation(stat)
        if entry is not None and entry.text != "yes":
            lines.append(
                (
                    "D13",
                    f"not in window: the lag and the filter need the evidence level 1, and "
                    f"{entry.id} ({stat}) does not read yes",
                )
            )
    return lines


def _filter(reading: _Reading, given: Mapping[str, str | None]) -> list[_Line]:
    """F4: each figure is the entry it names, `days` after the figure 1 reads `day`, and the clause
    of the installs is one of three, the statement being read against the entries of the series."""
    sources = (
        ("the number of listed events", "n", reading.entry("coverage", stat="events_listed")),
        ("the events within L days before the onset", "k1", reading.count("n_in_L")),
        ("L", "l", reading.entry("parameters", name="L", stat="value")),
        ("the events in a scope that moved", "k2", reading.count("n_window_scope")),
        ("the events that `at least` repeats", "k1b", reading.count("n_in_L")),
        ("the days with at least that many", "a", reading.count("n_days_at_least")),
        ("the days checked", "b", reading.count("n_days_checked")),
    )
    lines: list[_Line] = []
    for what, key, entry in sources:
        lines += _slot(what, str(given[key]), entry)
    lines += _day("the window of L days", str(given["l"]), str(given["ld"]))
    lines += _day("the days checked", str(given["b"]), str(given["bd"]))
    clause = given["installs"]
    statement = None if clause is None else INSTALLS.fullmatch(clause)
    written = "statement" if statement else _NOT_READ.get(clause or "")
    if written is None:
        lines.append(
            (
                "D13",
                "installs clause: the filter's third clause is the installs statement (`<series> "
                "installs fell <x>% and were below the same weekday of the base week on <d> of "
                "the <w> days, first on <date>`, or rose and above), `the daily installs of the "
                "scope were not read` or `the installs of the scope were not read`",
            )
        )
    elif written != (allowed := _installs_allowed(reading)):
        lines.append(
            (
                "D13",
                f"installs clause: the filter's third clause is {_CLAUSE_WRITTEN[allowed]}, "
                f"because {_CLAUSE_BECAUSE[allowed]}",
            )
        )
    elif statement:
        seg = reading.seg or reading.sentence.segment or "all"
        lines += _statement(statement, reading.held, seg, reading.sentence.windows or "W1")
    return lines


def _installs_allowed(reading: _Reading) -> str:
    """The clause of the installs that the ledger allows for the series of the frames: the
    statement where the days of the series are read, `daily` where only its weeks are, `none`
    where the ledger holds no entry of its installs."""
    stats = {
        c.keys["stat"]
        for c in reading.held
        if c.family == "installs" and (reading.seg is None or c.keys["seg"] == reading.seg)
    }
    if stats & {"first_day_below_base", "first_day_above_base"}:
        return "statement"
    return "daily" if stats else "none"


def _statement(found: re.Match[str], held: list[_Cited], seg: str, win: str) -> list[_Line]:
    """D13, installs. The figures of the installs statement are those of the installs entries of
    its series: the percent (`fell` is a negative change), the days on the side it says, the length
    of the window and the first day on that side."""
    side = "below" if found["below"] else "above"
    stats = {
        c.keys["stat"]: c.entry
        for c in held
        if c.family == "installs" and c.keys["seg"] == seg and c.keys["win"] == win
    }
    length = next(
        (
            c.entry
            for c in held
            if c.family == "window" and c.keys["win"] == win and c.keys["stat"] == "length_days"
        ),
        None,
    )
    percent = (found["fell"] or found["rose"]).replace(",", "")
    lines = _slot("the percent", percent, stats.get("change_pct"), -1 if found["fell"] else 1)
    lines += _slot(f"the days {side} the base week", found["days"], stats.get(f"days_{side}_base"))
    lines += _slot("the days of the window", found["length"], length)
    first = stats.get(f"first_day_{side}_base")
    if first is None or first.withheld:
        lines.append(
            ("D13", "frame slot: the first day has no entry in the ledger to be read against")
        )
    elif first.text != found["date"]:
        lines.append(
            (
                "D13",
                f"frame slot: the first day writes {found['date']}, but {first.id} reads "
                f"{first.text}",
            )
        )
    return lines


def _contrast(reading: _Reading, given: Mapping[str, str | None]) -> list[_Line]:
    """F5: each rate, the days of a side, the date and the series are those of the `contrast` entry
    of the event at the age that the frame writes."""
    event, age = reading.event, str(given["age"])
    segs = sorted(
        {
            c.keys["seg"]
            for c in reading.held
            if c.family == "contrast" and c.keys["ev"] == event.id and c.keys["age"] == age
        }
    )
    seg = next((s for s in (reading.sentence.segment, "all") if s in segs), min(segs, default=None))

    def entry(stat: str) -> Entry | None:
        return (
            None
            if seg is None
            else reading.entry("contrast", ev=event.id, seg=seg, age=age, stat=stat)
        )

    lines = _slot("the retention from the event", str(given["rate"]), entry("rate_from"))
    lines += _slot("the retention before it", str(given["before"]), entry("rate_before"))
    lines += _slot("the days a side", str(given["n"]), entry("days_each_side"))
    lines += _day("the days before the event", str(given["n"]), str(given["day"]))
    lines += _date(reading, str(given["date"]))
    if seg is not None and given["series"] != _series(seg):
        lines.append(
            (
                "D13",
                f"frame slot: the series is {given['series']}, but the contrast of {event.id} at "
                f"D{age} is of {_series(seg)}",
            )
        )
    return lines


def _frame(reading: _Reading, name: str, given: Mapping[str, str | None]) -> list[_Line]:
    event = reading.event
    if name == "F1":
        return _date(reading, str(given["date"]))
    if name == "F2":
        if given["scope"] == event.scope:
            return []
        return [
            (
                "D13",
                f"frame slot: the scope is {given['scope']}, but {event.id} has scope "
                f"{event.scope}",
            )
        ]
    if name == "F5":
        return _contrast(reading, given)
    return _lag(reading, given) if name in ("F3", "F6") else _filter(reading, given)


def _reading(sentence: Sentence, event: _Event, held: list[_Cited]) -> _Reading:
    """The frames of the sentence are read against the series of the event's relation: the
    sentence's own segment, else `all`, else the first."""
    segs = {c.keys["seg"] for c in held if c.family == "relation" and c.keys["ev"] == event.id}
    seg = next((s for s in (sentence.segment, "all") if s in segs), min(segs, default=None))
    return _Reading(sentence, event, held, seg)


def _begin(event: _Event, text: str) -> re.Match[str] | None:
    """The name of the event at the start of a text, which `The <kind>` may precede."""
    noun = f"(?i:the {re.escape(event.kind)}) " if event.kind else ""
    return re.compile(rf"(?:{noun})?{re.escape(event.name)}(?!\w)", re.IGNORECASE).match(text)


def lag_frame(sentence: Sentence, ledger: Ledger, ev: str, clause: str) -> list[_Line] | None:
    """The D13 lines of a clause that is the F3 frame of the event `ev` (its name, then
    `precedes the onset of <series> by <N> days` or `is dated on the onset day of <series>`, and
    nothing else), read as a sentence about the event reads it: the figure against the lag, `day`
    or `days`, the series (the evidence level is the gate's, which an action needs open). None when
    the clause is no F3 frame, however much of it is."""
    event = next((e for e in _events(ledger) if e.id == ev), None)
    text = squeezed(clause).removesuffix(".")
    begin = None if event is None else _begin(event, text)
    if event is None or begin is None:
        return None
    rest = text[begin.end() :].lstrip()
    for name, pattern in _FRAME_PATTERNS:
        if name == "F3" and (match := pattern.fullmatch(rest)):
            reading = _reading(sentence, event, _held(ledger))
            given = defaultdict(lambda: None, match.groupdict())
            return _lag(reading, given)
    return None


def _event_of(
    sentence: Sentence, cited: list[_Cited], events: list[_Event], written: set[str]
) -> _Event | None:
    """The event that a sentence is about: the declared one, else the first that its text writes,
    else the first whose description it cites."""
    ids = [sentence.event] if sentence.event is not None else sorted(written)
    ids = ids or [c.keys["ev"] for c in cited if c.family == "event"]
    return next((e for e in events if ids and e.id == ids[0]), None)


def _installs(
    sentence: Sentence,
    cited: list[_Cited],
    events: list[_Event],
    written: set[str],
    held: list[_Cited],
) -> list[_Line]:
    """D13, installs. A clause of a sentence (clauses are joined by `;`) that is the installs
    statement is read against the installs entries of the sentence's own series, whatever the
    sentence is: one of its own in `where`, or a statement of a product action. The filter of an
    event sentence reads its own clause, against the series of its frames."""
    if sentence.kind in ("describes", "coincides") and _event_of(sentence, cited, events, written):
        return []
    lines: list[_Line] = []
    for clause in squeezed(sentence.text).split(";"):
        if found := INSTALLS.fullmatch(clause.strip().removesuffix(".")):
            lines += _statement(found, held, sentence.segment or "all", sentence.windows or "W1")
    return lines


def _frames(
    sentence: Sentence,
    cited: list[_Cited],
    events: list[_Event],
    written: set[str],
    held: list[_Cited],
) -> list[_Line]:
    """D13. A sentence about an event, of kind `describes` or `coincides`, begins with the event's
    name and holds at most one apposition of its own words and then frames joined by `and`, a
    comma or a semicolon; each frame is read against the entries it names."""
    if sentence.kind not in ("describes", "coincides"):
        return []
    event = _event_of(sentence, cited, events, written)
    if event is None:
        return []
    reading = _reading(sentence, event, held)
    text = squeezed(sentence.text).removesuffix(".")
    begin = _begin(event, text)
    if begin is None:
        return [
            (
                "D13",
                f"frame: the sentence begins with `{text[:30]}`; a sentence about {event.id} "
                f"begins with its name, {event.name}, which `The {event.kind}` may precede",
            )
        ]
    lines: list[_Line] = []
    pos = begin.end()
    if text[pos : pos + 1] == ",":
        close = text.find(",", pos + 1)
        close = len(text) if close < 0 else close
        words = _WORD.findall(text[pos + 1 : close].casefold())
        if foreign := [w for w in words if w not in event.words | _SMALL]:
            lines.append(
                (
                    "D13",
                    f"frame apposition: {', '.join(foreign)} are no words of the {event.kind}'s "
                    f"kind, name or description ({event.id})",
                )
            )
        pos = close + 1
    used: set[str] = set()
    while True:
        pos += len(text[pos:]) - len(text[pos:].lstrip())
        found = [(n, m) for n, pattern in _FRAME_PATTERNS if (m := pattern.match(text, pos))]
        if not found:
            what = "no frame" if pos < len(text) else "no frame at all"
            lines.append(
                (
                    "D13",
                    f"frame: {what} of D13 stands at `{text[pos : pos + 30]}`; after the name "
                    "come frames (is dated, has scope, precedes the onset of, is one of) joined "
                    "by and, a comma or a semicolon",
                )
            )
            break
        name, match = found[0]
        used.add(name)
        lines += _frame(reading, name, defaultdict(lambda: None, match.groupdict()))
        pos = match.end()
        if pos >= len(text):
            break
        join = _JOIN.match(text, pos)
        if join is None or join.end() >= len(text):
            lines.append(
                (
                    "D13",
                    f"frame: `{text[pos : pos + 30]}` follows a frame, and only `and`, a comma or "
                    "a semicolon joins one to the next",
                )
            )
            break
        pos = join.end()
    if used & {"F3", "F4"}:
        lines += _level(reading)
    return lines


def check_binding(report: DraftReport, ledger: Ledger, closed: ClosedSets) -> tuple[Problem, ...]:
    """Return one Problem per violation of D5, D9, D11 and D13, each with where = the sentence
    id."""
    events = _events(ledger)
    held = _held(ledger)
    defined = {
        parse(e.location).keys["metric"]
        for e in ledger
        if family_of(e.location) == "retention" and parse(e.location).keys["stat"] == "definition"
    }
    problems: list[Problem] = []
    for sentence in report.sentences:
        cited = _cited(sentence, ledger)
        shape, exempt = _enumeration(sentence, cited, ledger)
        paragraphs = [
            entry
            for cite in sentence.distinct_cites
            if (entry := ledger.get(cite)) is not None and entry.location.startswith("para")
        ]
        mixed, terms = _mix_rate(sentence, cited, ledger, paragraphs)
        exempt |= terms
        names, written = _names(sentence, paragraphs, events, closed)
        lines = [
            *_section(sentence, cited),
            *_fields(sentence, cited, exempt),
            *_carried(sentence, cited, events),
            *names,
            *shape,
            *_split_words(sentence, cited, written),
            *mixed,
            *_retention(sentence, cited, defined),
            *_range(sentence, cited),
            *_prediction(sentence, cited, ledger),
            *_frames(sentence, cited, events, written, held),
            *_installs(sentence, cited, events, written, held),
        ]
        if len(lines) > MAX_PROBLEM_LINES:
            rest = len(lines) - MAX_PROBLEM_LINES
            lines = [*lines[:MAX_PROBLEM_LINES], (lines[MAX_PROBLEM_LINES][0], more_lines(rest))]
        problems += [
            Problem(code=code, where=sentence.id, message=message) for code, message in lines
        ]
    return tuple(problems)
