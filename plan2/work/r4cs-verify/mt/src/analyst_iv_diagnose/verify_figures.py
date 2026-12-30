# Origin: slice 1's verify_figures.py as its plan tree wrote it (commit d9a6907; not on main): the
# block `analyst-iv/src/analyst_iv/verify_figures.py`, lines 19427 to 19773 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: _NAMED, MAX_FIGURES, _LEVEL, Source, Held, Refusal, Keyed, _ABOUT,
# _UNIT_ADVICE, _same_hedge, _written, _listed, _way.
# Adapted here: _near_miss (the advice for a sign), check_figures (codes D2, D3 and D4, the
# phrase that opens each message, no arms, no test of a hypothesis).
# Left out here: _ARM_PLACE, _arms_with_digits (a diagnosis has no arms).
# New here: _DIRECTION, _WORDS, _BEFORE, _AFTER, _BY, _TO, _DAY, _PERIODS, _QUOTED,
# _CHECKED_SECTIONS, _NO_FIGURE_EXEMPT, _NO_FIGURE, _signed, _word_for, _event,
# _without_event_name, _names, _without_quotations, _periods, _FRAME_FIGURES, _in_the_frames,
# _FALLS, _AROUND, _markup.
"""D2 (every figure, date and period token of a sentence is a cited entry's), D3 (parsed entries
stand only in the premise) and D4 (a figure carries the hedge of the figure it quotes).

D2 takes every figure that `figures.scan` finds in a sentence and looks for it among the figures
of the entries the sentence cites, each as `figures.entry_figures` gives it. `figures.agrees`
decides: sign, unit, the decimals the sentence writes, never more than the entry has. Before the
scan a sentence is made plain in three steps. In a premise sentence the text between quotation
marks that is a verbatim snippet of a cited brief paragraph (`quotes.quote_in`) is taken out. The
names that a cited entry holds are taken out ignoring case: its metric, the values of its segment
and the name of an event whose description it is (a name of digits only, `2` or `18-24`, only
between backticks, so a bare 7% stays a figure); the name and the id of an event are taken out of
its description too, before its figures are read, so the 3 of `iOS 3.4` holds no figure 3. The
period tokens, ISO weeks (2026-W48) and ranges (2026-11-16..2026-11-22), are taken out and must be
written in the text of a cited entry; a date (ISO, or written with dots, 30.11.2026) or an instant
that no cited entry holds is refused in the same way (`figures.scan_dates`).

An unsigned figure right after a direction word (fell, dropped, lost, rose, gained, up, down, below,
above; after `by` and a hedge too) is compared by magnitude, and the word must agree with the sign
of the entry that holds it; `below`, `above`, `up` and `down` read the figure before them as well
(`7.99% down`), but a `down` or an `up` that `to` or `by` follows belongs to the figure after it
(`from 5,688.7 down to 5,234.4`). A signed figure is compared as written. Two phrases of the frames
of an event sentence are read as the entry holds the figure: `names at least 2` as `names 2` and
`1 day after the onset of` as `-1 day after the onset of`. `A to B pp`: the unit written once after
the second figure is the unit of both, and two different units are refused. A percent that stands
before a word of a level (95% level, a 5% significance level) may be the registered alpha or the
confidence level, which a sentence cites like any other value. A quantity written in words (ten
percent, doubled, two checks) is refused: code cannot compare it. A sentence that holds a character
that draws as nothing or as a blank is read twice (`figures.readings`), once with each such
character removed and once with each as a space: a figure that is wrong in either reading is
refused, and said once for the same text.

A `describes` or `accounts` sentence of `what_moved`, `range` and `where` must write at least one
figure or date that a cited entry holds (the enumeration `S is the only <noun> that fell` and the
phrase `cannot be judged: history too short` need none). A parsed entry, a brief paragraph or a
header line, may be cited by a premise sentence only.

D4 judges the figures that D2 accepted, by their hedge: a figure carries the hedge of the figure
it quotes, no more and no less. So `over 5%` for 4.60% and `5%` for `about 5%` are refused and
`about 5%` for `about 5%` is not; the words that say "about" (approximately, roughly, around,
circa, ~) are one hedge, and any other word is another claim (nearly 5% is not about 5%). The hedge
of an entry is read from its text by the same scan, so a paragraph is judged figure by figure. A
figure that equals several cited figures passes when one of them has its hedge. A figure that D2
refused gets no D4 line: it is a wrong number first.

The figures of a sentence are judged up to MAX_FIGURES of them: each is set against every figure
of the cited entries, so a sentence of thousands of numbers over an entry of thousands would take
minutes. The rest are not classified; one line, first, says that the sentence states more than
MAX_FIGURES and must be split. A sentence's problems come in the order of its text, so the model
sees them in one round: the first MAX_PROBLEM_LINES of them, and then one line that counts the
rest (the message of a figure is written only for the lines that are said). A sentence cites each
entry once and `MAX_CITES` at most as far as this rule goes (`Sentence.distinct_cites`; D1
refuses a repeat and a longer list). A cite that is not in the ledger is skipped (D1 says so) and
a withheld entry has no text, so no figure. Not caught here: a right number on the wrong metric
or segment (check 3 reads the typed fields), a quantity in words beyond
`figures.spelled_quantities`. A message starts with the phrase that names its fault
(`direction`, `period token`, `figure`, `no figure`, `spelled quantity`, `parsed entry outside
the premise`, `hedge`); the rules of the rows assert it. A figure that fits a cited entry only with
the other sign is told which of three it is: the sign, a word that D2 does not read (`declined`),
or Markdown round the figure (emphasis, a code span), which stands between the figure and its
word. The `closed` sets are part of the signature of every check; the names come from the cited
entries' locations.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Iterator
from dataclasses import replace
from functools import partial

from analyst_iv_diagnose.draft import (
    MAX_PROBLEM_LINES,
    ClosedSets,
    DraftReport,
    more_lines,
)
from analyst_iv_diagnose.figures import (
    Figure,
    Stamp,
    agrees,
    entry_figures,
    readings,
    scan,
    scan_dates,
    scanned_text,
    spelled_quantities,
)
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.quotes import MIN_QUOTE_CHARS, quote_in
from analyst_iv_diagnose.readers.changelog import event_name
from analyst_iv_diagnose.vocab import Unit

_NAMED = 4  # figures that a message names before it only counts the rest
# The figures of one sentence that D2 reads: each is set against every figure of the entries it
# cites, so a sentence of thousands of numbers over an entry of thousands would take minutes. An
# honest sentence states fewer than ten.
MAX_FIGURES = 50
# A figure in percent that a word of a level follows (95% level, a 5% significance level, a 95%
# two-sided confidence interval) may be the registered alpha or the confidence level.
_LEVEL = re.compile(r"\s*(?:[\w-]+\s+){0,2}?(?:level|confidence|significance)\b", re.IGNORECASE)

Source = tuple[str, Figure]  # a figure that a cited entry can be quoted as, and the entry's id
Held = tuple[str, Stamp]  # a date or an instant that a cited entry writes, and the entry's id
Refusal = tuple[str, Callable[[], str]]  # the code of a problem and how to write its message
Keyed = tuple[tuple[str, str | None], Refusal]  # a refusal and what it is about: a text, its hedge

# The words and marks that all say "about": one hedge, so that a sentence may use another of them.
_ABOUT = frozenset(
    {
        "about",
        "approximately",
        "approx",
        "approx.",
        "roughly",
        "around",
        "circa",
        "~",
        "\N{ALMOST EQUAL TO}",
    }
)
# How a figure is written when its digits fit an entry in another unit, by that unit.
_UNIT_ADVICE: dict[Unit | None, str] = {
    "percent": "as a percent: write %",
    "pp": "in points: write pp",
    "money": "as money: write the currency sign",
    None: "as a plain number: write no unit",
}
# The words that make an unsigned figure a fall (-1) or a rise (1).
_DIRECTION = {
    "fell": -1,
    "dropped": -1,
    "lost": -1,
    "down": -1,
    "below": -1,
    "rose": 1,
    "gained": 1,
    "up": 1,
    "above": 1,
}
_WORDS = "|".join(_DIRECTION)
_FALLS = ", ".join(word for word, sign in _DIRECTION.items() if sign < 0)  # for the advice
_BEFORE = re.compile(rf"(?<!\w)({_WORDS})$", re.IGNORECASE)  # ends the text before a figure
# `5 pp below`, `7.99% down`: after a figure. A down or an up that `to` or `by` follows belongs to
# the figure after it (`from 5,688.7 down to 5,234.4`, `5,234.4 down by 7.99%`).
_AFTER = re.compile(r"\s*(below|above|(?:up|down)(?!\s+(?:to|by)\b))(?!\w)", re.IGNORECASE)
# The Markdown that stands between a figure and the word before it: the same mark right before and
# right after it (the underscores of emphasis are spaces by the time a figure is read).
_AROUND = {"*": "Markdown emphasis", "`": "a code span"}
_BY = re.compile(r"(?<!\w)by$", re.IGNORECASE)
_TO = re.compile(r"\s+to\s+", re.IGNORECASE)  # the whole gap of `A to B pp`
_DAY = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
# A period token: a range of two ISO dates or an ISO week, taken out of a sentence as a whole.
_PERIODS = re.compile(
    rf"(?<![\w-])(?:{_DAY}\.\.{_DAY}|[0-9]{{4}}-W[0-9]{{2}})(?!\w)", re.IGNORECASE
)
_QUOTED = re.compile(
    r'"([^"]*)"|\N{LEFT DOUBLE QUOTATION MARK}([^\N{RIGHT DOUBLE QUOTATION MARK}]*)'
    r"\N{RIGHT DOUBLE QUOTATION MARK}"
)
# The sentences that must write a figure or a date that a cited entry holds, and what they need not.
_CHECKED_SECTIONS = ("what_moved", "range", "where")
_NO_FIGURE_EXEMPT = re.compile(
    r"(?<!\w)is the only [\w-]+ that (?:fell|rose)(?!\w)|cannot be judged: history too short",
    re.IGNORECASE,
)
_NO_FIGURE = (
    "no figure: the sentence writes no figure or date that a cited entry holds; quote at least "
    "one of the cited entries as it writes it"
)


# Two registered frames of an event sentence write a figure that no entry writes as the frame does:
# F4 says `names at least 2` where the entry holds a plain 2, and F6 says `1 day after the onset of`
# where the entry holds -1. The frame's words are read as the entry holds the figure.
_FRAME_FIGURES = (
    (re.compile(r"(?<=\bfilter names )at least\s+", re.IGNORECASE), ""),
    (re.compile(r"(?<![\w.-])([0-9]+)(?= days? after the onset of\b)", re.IGNORECASE), r"-\1"),
)


def _in_the_frames(text: str) -> str:
    for pattern, reading in _FRAME_FIGURES:
        text = pattern.sub(reading, text)
    return text


def _same_hedge(one: str | None, other: str | None) -> bool:
    return one == other or (one in _ABOUT and other in _ABOUT)


def _written(figure: Figure) -> str:
    """The figure as its entry writes it, hedge included, which is how a sentence must quote it."""
    return f"{figure.hedge} {figure.text}" if figure.hedge else figure.text


def _listed(written: list[tuple[str, str]]) -> str:
    """What a wrong figure is set against: the first few of the cited ones, then how many more."""
    rest = written[_NAMED:]
    shown = ", ".join(f"{text} ({entry_id})" for entry_id, text in written[:_NAMED])
    return shown + (f" and {len(rest)} more" if rest else "")


def _way(hedge: str | None) -> str:
    return f"with '{hedge}'" if hedge else "without a hedge"


def _signed(figure: Figure) -> bool:
    """True when the sentence writes the sign: a figure with a sign is compared as written."""
    return figure.value < 0 or figure.text.startswith("+")


def _word_for(plain: str, figure: Figure) -> str | None:
    """The direction word that reads a figure: the one right before it, after `by` and a hedge, or,
    for below, above, up and down, the one right after it (`5 pp below`, `7.99% down`)."""
    if figure.hedge in ("below", "above"):  # `below 5 pp`: the scan reads it as a hedge
        return figure.hedge
    before = plain[: figure.start].rstrip()
    if figure.hedge and before.lower().endswith(figure.hedge.lower()):
        before = before[: -len(figure.hedge)].rstrip()
    before = _BY.sub("", before).rstrip()
    if found := _BEFORE.search(before) or _AFTER.match(plain, figure.end):
        return found.group(1).lower()
    return None


def _markup(plain: str, figure: Figure) -> str | None:
    """The Markdown that a figure stands in, or None: the same mark right before and right after it
    (`**7.99%**`, `7.99%` in back ticks)."""
    before, after = plain[: figure.start], plain[figure.end : figure.end + 1]
    return _AROUND.get(after) if before[-1:] == after else None


def _near_miss(figure: Figure, sources: list[Source], markup: str | None) -> str | None:
    """What to change when the digits fit a cited entry with another unit or the other sign. An
    entry that writes the figure with the word points (5-point, 3 points) is read as points
    whatever the word counts, so it is not told to write pp: the word may be a count. A fall written
    without its sign is told its cause: Markdown comes between the figure and its word, or the
    figure needs its minus sign or one of the words that are read."""
    for entry_id, other in sources:
        for unit, how in _UNIT_ADVICE.items():
            if agrees(replace(figure, unit=unit), other):
                if unit == "pp" and any(written.unit == "pp" for written in scan(other.text)):
                    return (
                        f"{entry_id} writes it with the word points ({other.text}): "
                        "write it as the entry does"
                    )
                return f"it fits {entry_id} {how}"
        if agrees(replace(figure, value=-figure.value), other):
            if other.value < 0:
                if markup is not None:
                    return (
                        f"{entry_id} is negative, and the figure stands in {markup}, which comes "
                        "between it and the word that says a fall: write the figure as plain text "
                        f"next to one of {_FALLS}"
                    )
                return (
                    f"{entry_id} is negative: quote it with its minus sign, or next to one of the "
                    f"words that say a fall ({_FALLS}; no other word is read)"
                )
            return f"{entry_id} is positive: write it without a minus sign"
    return None


def _event(entry: Entry) -> tuple[str, str] | None:
    """The id and the name of an event's description (`ev5 | 2026-11-19 | release | platform=iOS |
    iOS 3.4: new tutorial and SDK update`: ev5 and iOS 3.4), or None for any other entry."""
    if family_of(entry.location) != "event":
        return None
    if parse(entry.location).keys.get("stat") != "description":
        return None
    fields = entry.text.split(" | ")
    return (fields[0], event_name(fields[-1])) if len(fields) > 1 else None


def _without_event_name(entry: Entry) -> str:
    """The text of an entry as its figures are read: an event's description without its id and
    its name, so that the digits of `ev5` and `iOS 3.4` are no figures."""
    if (event := _event(entry)) is None:
        return entry.text
    fields = entry.text.split(" | ")
    fields[0] = " "
    fields[-1] = fields[-1].replace(event[1], " ", 1)
    return " | ".join(fields)


def _names(entries: list[Entry]) -> re.Pattern[str] | None:
    """The names that the cited entries hold, as one pattern: the metric of an entry's location,
    each value of its segment and an event's name; a name with no letter (`2`, `18-24`) only
    between backticks. Whole words, without regard to case, the longest first."""
    held: set[str] = set()
    for entry in entries:
        if family_of(entry.location) is None:
            continue
        keys = parse(entry.location).keys
        if metric := keys.get("metric"):
            held.add(metric)
        for part in keys.get("seg", "all").split(";"):
            _, equals, value = part.partition("=")
            if equals and value:
                held.add(value)
        if (event := _event(entry)) is not None and event[1]:
            held.add(event[1])
    plain = (name for name in held if any(char.isalpha() for char in name))
    digits = (name for name in held if not any(char.isalpha() for char in name))
    found = [rf"(?<!\w){re.escape(name)}(?!\w)" for name in sorted(plain, key=len, reverse=True)]
    found += [f"`{re.escape(name)}`" for name in sorted(digits, key=len, reverse=True)]
    return re.compile("|".join(found), re.IGNORECASE) if found else None


def _without_quotations(text: str, brief: list[Entry]) -> str:
    """The text without the quotations that are a verbatim snippet of a cited brief paragraph (at
    least MIN_QUOTE_CHARS characters): they are the brief's words, not the sentence's."""

    def verbatim(found: re.Match[str]) -> str:
        quoted = (found.group(1) if found.group(1) is not None else found.group(2)).strip()
        if len(quoted) >= MIN_QUOTE_CHARS and any(quote_in(e.text, quoted) for e in brief):
            return " "
        return found.group(0)

    return _QUOTED.sub(verbatim, text)


def _periods(text: str) -> tuple[str, list[str]]:
    """The text without its period tokens, and the tokens in order."""
    return _PERIODS.sub(" ", text), [found.group(0) for found in _PERIODS.finditer(text)]


def check_figures(report: DraftReport, ledger: Ledger, closed: ClosedSets) -> tuple[Problem, ...]:
    """Return one Problem per violation of D2, D3 or D4, naming the offending literal; at most
    MAX_PROBLEM_LINES for a sentence, and then one that counts the rest."""

    # What an entry holds is read once for the whole check: the advice for a wrong figure or date
    # looks through every entry of the ledger, so a sentence of many wrong ones would read each
    # entry again for each of them. The two caches live as long as this call and no longer.
    figures_read: dict[str, tuple[Figure, ...]] = {}
    dates_read: dict[str, tuple[Stamp, ...]] = {}

    def figures_of(entry: Entry) -> tuple[Figure, ...]:
        if entry.id not in figures_read:
            figures_read[entry.id] = entry_figures(
                _without_event_name(entry), entry.value, entry.unit
            )
        return figures_read[entry.id]

    def dates_of(entry: Entry) -> tuple[Stamp, ...]:
        if entry.id not in dates_read:
            dates_read[entry.id] = scan_dates(entry.text)
        return dates_read[entry.id]

    def hedged(figure: Figure, match: Source) -> str:
        entry_id, other = match
        how = "write the number as the entry does"
        if figure.hedge in ("range", "between") and other.hedge is None:  # both ends are hedged
            how = "write an interval as 'from A to B' or 'A and B', each end with its unit"
        return (
            f"hedge: {figure.text} is written {_way(figure.hedge)}, but {entry_id} writes it "
            f"{_way(other.hedge)} ({other.text}); {how}"
        )

    def refused(figure: Figure, sources: list[Source], level: bool, markup: str | None) -> str:
        """Why no cited entry has this number. Its advice may look through the whole ledger, so
        it is written only for the lines that are said."""
        if math.isnan(figure.value):
            return (
                f"figure: {figure.text} cannot be compared with a cited number: points in "
                "brackets read as a negative figure, and a number with several dots or with "
                "underscores that are no groups of three as none; write it as the evidence "
                "writes it, with a minus sign for a negative figure"
            )
        named = "a figure of any cited entry"
        if sources:
            shown = _listed([(entry_id, _written(other)) for entry_id, other in sources])
            named = f"{shown} at the stated rounding"
        advice = "quote the figure as the evidence writes it"
        if (fit := _near_miss(figure, sources, markup)) is not None:
            advice = fit
        elif bracketed := next(  # the entry writes it in a form that no sentence can match
            (e for e, other in sources if math.isnan(other.value) and other.text == figure.text),
            None,
        ):
            advice = (
                f"{bracketed} has it in brackets, which read as a negative figure and cannot be "
                "compared; use an entry that writes it with its sign, or leave it out"
            )
        elif elsewhere := next(  # a cited entry that had the figure would be a match: it is uncited
            (e.id for e in ledger if any(agrees(figure, other) for other in figures_of(e))), None
        ):
            advice = (
                f"it is a figure of {elsewhere}, which the sentence does not cite; "
                "cite that entry, or change the number"
            )
        elif level:
            advice = (
                "it may be the registered alpha or the confidence level: cite the entry that has "
                "it or leave it out"
            )
        return f"figure: {figure.text} is not {named}; {advice}"

    def turned(figure: Figure, word: str, match: Source) -> str:
        entry_id, other = match
        fall, rise = ("a fall", "a rise") if _DIRECTION[word] < 0 else ("a rise", "a fall")
        return (
            f"direction: '{word}' reads {figure.text} as {fall}, but {entry_id} holds "
            f"{other.text}, which is {rise}; write the word that agrees with the sign "
            "(fell for a negative figure, rose for a positive one)"
        )

    def mixed(first: Figure, second: Figure) -> str:
        return (
            f"figure: {first.text} to {second.text} writes a different unit at each end; write "
            "the unit once, after the second figure, and it is the unit of both"
        )

    def judge(
        figure: Figure, word: str | None, sources: list[Source], level: bool, markup: str | None
    ) -> tuple[Refusal | None, bool]:
        """The refusal that a figure earns (None when it is quoted faithfully) and whether a cited
        entry holds its digits at all. An unsigned figure right after a direction word is a
        magnitude: it is held by an entry of the sign that the word says."""
        wanted, reverse = figure, None
        if word is not None and not _signed(figure):
            flipped = replace(figure, value=-figure.value)
            wanted, reverse = (flipped, figure) if _DIRECTION[word] < 0 else (figure, flipped)
        matches = [(entry_id, other) for entry_id, other in sources if agrees(wanted, other)]
        if not matches and reverse is not None:
            turns = [(entry_id, other) for entry_id, other in sources if agrees(reverse, other)]
            if turns and word is not None:
                return ("D2", partial(turned, figure, word, turns[0])), True
        if not matches:
            return ("D2", partial(refused, figure, sources, level, markup)), False
        if any(_same_hedge(other.hedge, figure.hedge) for _, other in matches):
            return None, True
        return ("D4", partial(hedged, figure, matches[0])), True

    def undated(stamp: Stamp, held: list[Held]) -> str:
        """Why no cited entry holds this date or instant, with the same advice as for a figure."""
        named = "a date or time of any cited entry"
        if held:
            named = _listed([(entry_id, other.text) for entry_id, other in held])
        advice = "quote it as the evidence writes it"
        if elsewhere := next(
            (e.id for e in ledger if any(other.holds(stamp) for other in dates_of(e))), None
        ):
            advice = (
                f"it is a figure of {elsewhere}, which the sentence does not cite; "
                "cite that entry, or change the date"
            )
        return f"period token: {stamp.text} is not {named}; {advice}"

    def untold(token: str) -> str:
        """Why no cited entry writes this ISO week or range."""
        advice = "write it as a cited entry does"
        if elsewhere := next((e.id for e in ledger if token.casefold() in e.text.casefold()), None):
            advice = (
                f"it is written in {elsewhere}, which the sentence does not cite; "
                "cite that entry (the window entry for a window), or change the period"
            )
        return f"period token: {token} is not written in the text of any cited entry; {advice}"

    def outside(parsed: list[Entry]) -> str:
        ids = [f"{entry.id} ({entry.location})" for entry in parsed]
        rest = f" and {len(ids) - _NAMED} more" if len(ids) > _NAMED else ""
        shown = ", ".join(ids[:_NAMED]) + rest
        return (
            f"parsed entry outside the premise: {shown} is a brief paragraph or a header line, "
            "which only a premise sentence may cite; cite the computed entry that holds the figure"
        )

    def spelled(words: str) -> str:
        return (
            f"spelled quantity: '{words}' is a quantity written in words, which code cannot "
            "check; write it in digits, as a cited entry writes it"
        )

    def wrong_figures(
        text: str, blank: str, sources: list[Source], room: int, quoted: list[str]
    ) -> Iterator[Keyed]:
        plain = scanned_text(text, blank)
        found = scan(text, blank)[:room]
        skipped: set[int] = set()
        for number, figure in enumerate(found):
            if number in skipped:
                continue
            after = found[number + 1] if number + 1 < len(found) else None
            if after is not None and _TO.fullmatch(plain[figure.end : after.start]):
                if figure.unit is None and after.unit is not None:
                    figure = replace(figure, unit=after.unit)  # `A to B pp`: the unit of both
                elif after.unit is not None and figure.unit not in (None, after.unit):
                    skipped.add(number + 1)
                    key = (f"{figure.text} to {after.text}", None)
                    yield key, ("D2", partial(mixed, figure, after))
                    continue
            level = figure.unit == "percent" and _LEVEL.match(plain, figure.end) is not None
            word = _word_for(plain, figure)
            refusal, holds = judge(figure, word, sources, level, _markup(plain, figure))
            if holds:
                quoted.append(figure.text)
            if refusal is not None:
                yield (figure.text, figure.hedge), refusal

    def wrong_words(text: str, blank: str) -> Iterator[Keyed]:
        for words in spelled_quantities(text, blank):
            yield (words, None), ("D2", partial(spelled, words))

    def in_each_reading(text: str, wrong: Callable[[str], Iterator[Keyed]]) -> Iterator[Refusal]:
        """What is wrong in a text in any of its readings; what an earlier reading already found is
        not said again."""
        said: set[tuple[str, str | None]] = set()
        for blank in readings(text):
            found = list(wrong(blank))
            yield from (refusal for key, refusal in found if key not in said)
            said.update(key for key, _ in found)

    def refusals(
        text: str, sources: list[Source], held: list[Held], room: int, quoted: list[str]
    ) -> Iterator[Refusal]:
        yield from in_each_reading(
            text, lambda blank: wrong_figures(text, blank, sources, room, quoted)
        )
        for stamp in scan_dates(text):
            if any(other.holds(stamp) for _, other in held):
                quoted.append(stamp.text)
            else:
                yield "D2", partial(undated, stamp, held)
        yield from in_each_reading(text, lambda blank: wrong_words(text, blank))

    problems: list[Problem] = []
    for sentence in report.sentences:
        entries = [
            entry for cite in sentence.distinct_cites if (entry := ledger.get(cite)) is not None
        ]
        sources = [(entry.id, figure) for entry in entries for figure in figures_of(entry)]
        held = [(entry.id, stamp) for entry in entries for stamp in dates_of(entry)]
        text = sentence.text
        parsed = [entry for entry in entries if entry.trust == "parsed"]
        if sentence.section == "premise":
            text = _without_quotations(text, [e for e in parsed if e.location.startswith("para")])
        if (names := _names(entries)) is not None:
            text = names.sub(" ", text)
        text, tokens = _periods(_in_the_frames(text))
        found: list[Refusal] = []
        if parsed and sentence.section != "premise":
            found.append(("D3", partial(outside, parsed)))
        quoted: list[str] = []  # what the sentence quotes right: its figures, dates and tokens
        for token in tokens:
            if any(token.casefold() in entry.text.casefold() for entry in entries):
                quoted.append(token)
            else:
                found.append(("D2", partial(untold, token)))
        found += refusals(text, sources, held, MAX_FIGURES, quoted)
        if len(scan(text)) > MAX_FIGURES:  # said first: the figures beyond the last read are not
            too_many = f"figure: a sentence states at most {MAX_FIGURES} figures; split it"
            found.insert(0, ("D2", partial(str, too_many)))
        if (
            sentence.section in _CHECKED_SECTIONS
            and sentence.kind in ("describes", "accounts")
            and not quoted
            and _NO_FIGURE_EXEMPT.search(sentence.text) is None
        ):
            found.append(("D2", partial(str, _NO_FIGURE)))
        problems += [
            Problem(code=code, where=sentence.id, message=say())
            for code, say in found[:MAX_PROBLEM_LINES]
        ]
        if len(found) > MAX_PROBLEM_LINES:
            code = found[MAX_PROBLEM_LINES][0]
            rest = more_lines(len(found) - MAX_PROBLEM_LINES)
            problems.append(Problem(code=code, where=sentence.id, message=rest))
    return tuple(problems)
