"""V2 (every number equals a cited entry at the stated rounding) and V6 (hedges).

V2 takes every figure that `figures.scan` finds in a sentence, and in the test of a hypothesis,
which is a second place to write a number, and looks for it among the figures of the entries the
sentence cites, each as `figures.entry_figures` gives it. `figures.agrees` decides: sign, unit,
the decimals the sentence writes, never more than the entry has. A figure that equals none of them
is refused, and the message says what to change: the unit or the sign when the digits fit a cited
entry that way, the entry that has the number when the sentence does not cite it, and, for a
percent that stands before a word of a level (95% level, a 5% significance level), that it may be
the registered alpha or the confidence level, which a sentence cites like any other value. A
quantity written in words (ten percent, doubled) is refused as well: code cannot compare it. So is
a date or an instant that no cited entry holds (`figures.scan_dates`): the export time and the
dates of a test are claims about the data, and the gates read them. A sentence that holds a
character that draws as nothing or as a blank is read twice (`figures.readings`), once with each
such character removed and once with each as a space, since it may be the gap before a number or a
part of the number, its unit or its sign: a figure that is wrong in either reading is refused, and
said once for the same text (two readings that print the figure differently, `0.3225%` and
`0.3225 %`, say it twice).

V6 judges the figures that V2 accepted, by their hedge: a figure carries the hedge of the figure it
quotes, no more and no less. So `over 5%` for 4.60% and `5%` for `about 5%` are refused and `about
5%` for `about 5%` is not; the words that say "about" (approximately, roughly, around, circa, ~)
are one hedge, and any other word is another claim (nearly 5% is not about 5%). The hedge of an
entry is read from its text by the same scan, so a paragraph is judged figure by figure. A figure
that equals several cited figures passes when one of them has its hedge. A figure that V2 refused
gets no V6 line: it is a wrong number first.

The names of the registered arms that hold a digit and a letter (Variant 2) are taken out of a
sentence first, as whole words and without regard to case, so their digits are no figure; a count of
the parts of a test (2 arms, a 3-arm test) is no figure either (`figures.scan`). A name that is not
registered is read as the figures it holds, and so is a name made of digits alone (1, 2, 0, 10):
taking it out would hide every wrong figure that equals it. The arms are those that the entries of
a run per player name (the place of the players assigned to each) and, for a per-arm summary, which
has no such entry, the two names that the mapping holds, which the draft step gives with the
ledger.

The figures of a sentence, its text and then its test, are judged up to MAX_FIGURES of them: each
is set against every figure of the cited entries, so a sentence of thousands of numbers over an
entry of thousands would take minutes. The rest are not classified; one line, first, says that the
sentence states more than MAX_FIGURES and must be split. A sentence's problems come in the order of
its text and then its test, so the model sees them in one round: the first MAX_PROBLEM_LINES of
them, and then one line that counts the rest, since a sentence of thousands of figures would
otherwise make a report of megabytes (the message of a figure is written only for the lines that
are said). A sentence cites each entry once and twelve at most as far as this rule goes
(`Sentence.distinct_cites`; V1 refuses a repeat and a longer list). A cite that is not in the
ledger is skipped (V1 says so) and a withheld entry has no text, so no figure. Not caught, and said
in the README: a right number on the wrong arm or metric, a direction word (fell, rose) that
contradicts a sign, a quantity in words beyond `figures.spelled_quantities`.
"""

from __future__ import annotations

import math
import re
from collections.abc import Callable, Iterable, Iterator
from dataclasses import replace
from functools import partial

from analyst_iv_diagnose.draft import MAX_PROBLEM_LINES, DraftReport, more_lines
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
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.vocab import Unit

_NAMED = 4  # figures that a message names before it only counts the rest
# The figures of one sentence that V2 reads, its text and then its test: each is set against every
# figure of the entries it cites, so a sentence of thousands of numbers over an entry of thousands
# would take minutes. An honest sentence states fewer than ten.
MAX_FIGURES = 50
# Where the ledger of a run holds the players assigned to an arm: the name of the arm ends it.
_ARM_PLACE = "population.assigned."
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


def _arms_with_digits(ledger: Ledger, given: Iterable[str]) -> re.Pattern[str] | None:
    """The names of the arms of the test that hold a digit and a letter (in any alphabet), as whole
    words and without regard to case, the longest first (Variant 2 before Variant 20 is read as it
    is). The arms are the ones that the players assigned in the ledger name, in the entries that
    code computed, and the ones that are given (a per-arm summary has no such entry). None when no
    arm has such a name."""
    names = {
        entry.location.removeprefix(_ARM_PLACE)
        for entry in ledger
        if entry.trust == "computed" and entry.location.startswith(_ARM_PLACE)
    } | set(given)
    named = sorted(
        (
            name
            for name in names
            if any(c.isdigit() for c in name) and any(c.isalpha() for c in name)
        ),
        key=len,
    )[::-1]
    if not named:
        return None
    return re.compile(rf"(?<!\w)(?:{'|'.join(map(re.escape, named))})(?!\w)", re.IGNORECASE)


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


def _near_miss(figure: Figure, sources: list[Source]) -> str | None:
    """What to change when the digits fit a cited entry with another unit or the other sign. An
    entry that writes the figure with the word points (5-point, 3 points) is read as points
    whatever the word counts, so it is not told to write pp: the word may be a count."""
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
                return (
                    f"{entry_id} is negative: quote it with its minus sign, which a loss or a "
                    "fall in words does not carry"
                )
            return f"{entry_id} is positive: write it without a minus sign"
    return None


def check_figures(
    report: DraftReport, ledger: Ledger, arms: Iterable[str] = ()
) -> tuple[Problem, ...]:
    """Return one Problem per violation of V2 or V6, naming the offending literal; at most
    MAX_PROBLEM_LINES for a sentence, and then one that counts the rest. `arms` are the names of the
    arms that the ledger does not hold in a place of its own (those of a per-arm summary)."""

    # What an entry holds is read once for the whole check: the advice for a wrong figure or date
    # looks through every entry of the ledger, so a sentence of many wrong ones would read each
    # entry again for each of them. The two caches live as long as this call and no longer.
    figures_read: dict[str, tuple[Figure, ...]] = {}
    dates_read: dict[str, tuple[Stamp, ...]] = {}

    def figures_of(entry: Entry) -> tuple[Figure, ...]:
        if entry.id not in figures_read:
            figures_read[entry.id] = entry_figures(entry.text, entry.value, entry.unit)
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
            f"{figure.text} is written {_way(figure.hedge)}, but {entry_id} writes it "
            f"{_way(other.hedge)} ({other.text}); {how}"
        )

    def refused(figure: Figure, sources: list[Source], level: bool = False) -> str:
        """Why no cited entry has this number. Its advice may look through the whole ledger, so
        it is written only for the lines that are said."""
        if math.isnan(figure.value):
            return (
                f"{figure.text} cannot be compared with a cited number: points in brackets read "
                "as a negative figure, and a number with several dots or with underscores that "
                "are no groups of three as none; write it as the evidence writes it, with a "
                "minus sign for a negative figure"
            )
        named = "a figure of any cited entry"
        if sources:
            shown = _listed([(entry_id, _written(other)) for entry_id, other in sources])
            named = f"{shown} at the stated rounding"
        advice = "quote the figure as the evidence writes it"
        if (fit := _near_miss(figure, sources)) is not None:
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
        return f"{figure.text} is not {named}; {advice}"

    def judge(figure: Figure, sources: list[Source], level: bool) -> Refusal | None:
        """The code that a figure earns and how to write its message, or None when it is quoted
        faithfully."""
        matches = [(entry_id, other) for entry_id, other in sources if agrees(figure, other)]
        if not matches:
            return "V2", partial(refused, figure, sources, level)
        if any(_same_hedge(other.hedge, figure.hedge) for _, other in matches):
            return None
        return "V6", partial(hedged, figure, matches[0])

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
        return f"{stamp.text} is not {named}; {advice}"

    def spelled(words: str) -> str:
        return (
            f"'{words}' is a quantity written in words, which code cannot check; "
            "write it in digits, as a cited entry writes it"
        )

    def wrong_figures(text: str, blank: str, sources: list[Source], room: int) -> Iterator[Keyed]:
        plain = scanned_text(text, blank)
        for figure in scan(text, blank)[:room]:
            level = figure.unit == "percent" and _LEVEL.match(plain, figure.end) is not None
            if (refusal := judge(figure, sources, level)) is not None:
                yield (figure.text, figure.hedge), refusal

    def wrong_words(text: str, blank: str) -> Iterator[Keyed]:
        for words in spelled_quantities(text, blank):
            yield (words, None), ("V2", partial(spelled, words))

    def in_each_reading(text: str, wrong: Callable[[str], Iterator[Keyed]]) -> Iterator[Refusal]:
        """What is wrong in a text in any of its readings; what an earlier reading already found is
        not said again."""
        said: set[tuple[str, str | None]] = set()
        for blank in readings(text):
            found = list(wrong(blank))
            yield from (refusal for key, refusal in found if key not in said)
            said.update(key for key, _ in found)

    def refusals(
        text: str, sources: list[Source], held: list[Held], room: int
    ) -> Iterator[Refusal]:
        yield from in_each_reading(text, lambda blank: wrong_figures(text, blank, sources, room))
        for stamp in scan_dates(text):
            if not any(other.holds(stamp) for _, other in held):
                yield "V2", partial(undated, stamp, held)
        yield from in_each_reading(text, lambda blank: wrong_words(text, blank))

    problems: list[Problem] = []
    named = _arms_with_digits(ledger, arms)
    for sentence in report.sentences:
        entries = [
            entry for cite in sentence.distinct_cites if (entry := ledger.get(cite)) is not None
        ]
        sources = [(entry.id, figure) for entry in entries for figure in figures_of(entry)]
        held = [(entry.id, stamp) for entry in entries for stamp in dates_of(entry)]
        found: list[tuple[str, str, Callable[[], str]]] = []
        room, stated = MAX_FIGURES, 0
        for text, place in ((sentence.text, ""), (sentence.test, "in the test, ")):
            if text is None:
                continue
            text = named.sub(" ", text) if named else text
            found += [(code, place, say) for code, say in refusals(text, sources, held, room)]
            stated += (here := len(scan(text)))
            room = max(room - here, 0)
        if stated > MAX_FIGURES:  # said first: the figures beyond the last that is read are not
            found.insert(
                0,
                (
                    "V2",
                    "",
                    partial(str, f"a sentence states at most {MAX_FIGURES} figures; split it"),
                ),
            )
        problems += [
            Problem(code=code, where=sentence.id, message=place + say())
            for code, place, say in found[:MAX_PROBLEM_LINES]
        ]
        if len(found) > MAX_PROBLEM_LINES:
            code = found[MAX_PROBLEM_LINES][0]
            rest = more_lines(len(found) - MAX_PROBLEM_LINES)
            problems.append(Problem(code=code, where=sentence.id, message=rest))
    return tuple(problems)
