"""V1 (cites exist, every sentence cites, each entry once and no more than a few, no withheld entry,
an estimate is cited with its adjusted twin), V3 (image entries), V4 (reasons).

Every rule runs on every sentence, so a sentence with three faults gets three problems and the
model can fix them in one round. Problems come in sentence order and, within a sentence, in the
order V1, V3, V4. A rule says at most MAX_PROBLEM_LINES lines of one sentence and then counts the
rest. V1 reads the cites as written, to refuse a repeat and a list of more than MAX_CITES entries;
V3 and V4 read each cited entry once (`Sentence.distinct_cites`). No message prints the sentence's
text or a withheld entry's text or value: when the effect is withheld a message may be shown, and a
figure in it would defeat the withholding.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter

from analyst_iv_diagnose.draft import MAX_PROBLEM_LINES, DraftReport, Sentence, first_lines
from analyst_iv_diagnose.ledger import ENTRY_ID, Ledger, is_entry_id
from analyst_iv_diagnose.parameters import MAX_CITES
from analyst_iv_diagnose.problems import Problem

# An id written in a sentence's text: the same form as a ledger id, as a whole word.
_ID_IN_TEXT = re.compile(rf"\b{ENTRY_ID.pattern}\b")
# The same once the text is made plain (below): a reader reads an id in full-width letters, with a
# Greek or Cyrillic capital for the E or with subscript digits as the id. It is one only when the
# ledger holds it, so that `e2e` is prose.
_PLAIN_ID = re.compile(r"(?<!\w)e([1-9][0-9]*)(?!\w)")
# What a reader takes for the E of an id once the case is folded: the Greek epsilon and the
# Cyrillic ie, which the capital Greek Epsilon and the capital Cyrillic Ie fold to.
_AS_E = {"\u03b5": "e", "\u0435": "e"}
_WITHHELD_FIGURE = (
    "{cite} is withheld: the sample ratio check failed, so the table's own figures and figures "
    "read from an image are not cited; cite a count cell, a computed entry or a paragraph"
)
_WITHHELD_ESTIMATE = (
    "{cite} is withheld: Referee says not to read this adjusted estimate, because the covariate "
    "differs between the arms; cite the unadjusted figure of the arm"
)
# A figure of an arm's unadjusted estimate in Referee's effect table; the same figure adjusted for
# the covariate sits at the same place with `.adjusted` before its name.
_UNADJUSTED = re.compile(
    r"(effect\.arms\[\d+\])\.(difference|ci_low|ci_high|relative_difference|p_value|adjusted_p_value)"
)
_ESTIMATE_SECTIONS = ("observations", "conclusions", "recommendations")
_TEST_WORDS = 3  # the fewest words in which a test of a hypothesis can say what to check


def _trust(ledger: Ledger, cite: str) -> str | None:
    entry = ledger.get(cite)
    return None if entry is None else entry.trust


def _ids(ids: list[str]) -> str:
    """The first MAX_PROBLEM_LINES ids of a list, then how many more: a sentence may write
    thousands, and a message of that length is a report of that length."""
    rest = len(ids) - MAX_PROBLEM_LINES
    return ", ".join(ids[:MAX_PROBLEM_LINES]) + (f" and {rest} more" if rest > 0 else "")


def _plain(text: str) -> str:
    """The text as an id is looked for in it: NFKC (full-width and mathematical letters, subscript
    and superscript digits), lower case, the look-alikes of the E and digits of any script as 0 to
    9."""
    return "".join(
        str(unicodedata.decimal(char)) if char.isdecimal() else _AS_E.get(char, char)
        for char in unicodedata.normalize("NFKC", text).casefold()
    )


def _written(text: str, ledger: Ledger) -> list[str]:
    """The ids that a text writes, each once: every id in the form of the ledger's (E12), whether
    or not the ledger holds it, and every other spelling that is an id of the ledger."""
    spelled = (f"E{number}" for number in _PLAIN_ID.findall(_plain(text)))
    return list(dict.fromkeys([*_ID_IN_TEXT.findall(text), *(i for i in spelled if i in ledger)]))


def _cites(sentence: Sentence, ledger: Ledger) -> list[str]:
    """V1: every sentence cites, each entry once and at most MAX_CITES of them, every cite is a
    ledger id that exists and is not withheld, and every id the text, or the test of a hypothesis,
    writes is in the cites."""
    found = []
    if not sentence.cites:
        found.append("the sentence cites no entry; every sentence cites at least one")
    times = Counter(sentence.cites)
    if repeated := [cite for cite, count in times.items() if count > 1]:
        found.append(f"cites repeats {_ids(repeated)}; list each entry once")
    if len(times) > MAX_CITES:  # nothing else is said of a list that has to be written again
        return [
            *found,
            f"the sentence cites {len(times)} entries; at most {MAX_CITES} are allowed: cite the "
            "entries that the claim rests on, or split it into sentences",
        ]
    for cite in times:
        entry = ledger.get(cite)
        if not is_entry_id(cite):
            found.append(f"{cite!r} is not a ledger id; write ids as the ledger does (E12)")
        elif entry is None:
            found.append(f"{cite} is not in the ledger")
        elif entry.withheld:
            reason = _WITHHELD_ESTIMATE if entry.trust == "computed" else _WITHHELD_FIGURE
            found.append(reason.format(cite=cite))
    for field, text in (("text", sentence.text), ("test", sentence.test or "")):
        found += [
            f"{written} is written in the {field} but is not in cites; cite it or remove it"
            for written in _written(text, ledger)
            if written not in times
        ]
    return first_lines(found + _adjusted(sentence, ledger))


def _adjusted(sentence: Sentence, ledger: Ledger) -> list[str]:
    """When a covariate adjusted an arm's estimate, the adjusted one is the registered estimate: a
    sentence that cites an unadjusted figure of that arm cites the adjusted one beside it, unless
    Referee says not to read it (the entry is withheld). Only an entry that code computed is a
    figure of the effect table: the place of any other is what a sender or a model wrote."""
    if sentence.section not in _ESTIMATE_SECTIONS:
        return []
    where = {entry.location: entry for entry in ledger if entry.trust == "computed"}
    found = []
    for cite in dict.fromkeys(sentence.cites):
        entry = ledger.get(cite)
        figure = None
        if entry is not None and entry.trust == "computed":
            figure = _UNADJUSTED.fullmatch(entry.location)
        twin = where.get(f"{figure[1]}.adjusted.{figure[2]}") if figure else None
        if twin is not None and not twin.withheld and twin.id not in sentence.cites:
            found.append(
                f"{cite} is Referee's unadjusted figure and a covariate was applied, so the "
                f"registered estimate is the adjusted one: cite {twin.id} as well"
            )
    return found


def _images(sentence: Sentence, ledger: Ledger) -> list[str]:
    """V3: an entry read from an image is cited only by an observation, which says so."""
    images = [cite for cite in sentence.distinct_cites if _trust(ledger, cite) == "read-from-image"]
    found = []
    if sentence.section != "observations":
        found += [
            f"{cite} was read from an image, so it can be cited only in an observation, not in "
            f"{sentence.section}"
            for cite in images
        ]
    elif images and not sentence.from_image:
        found.append(
            f"the observation cites {', '.join(images)}, read from an image, so it must set "
            "from_image to true"
        )
    if sentence.from_image and not images:
        found.append("from_image is true but no cited entry was read from an image")
    return found


def _reasons(sentence: Sentence, ledger: Ledger) -> list[str]:
    """V4: a reason is labelled, a supported one cites a computed entry, a hypothesis has a test of
    at least three words (`x` or `n/a` says nothing)."""
    if sentence.section != "reasons":
        return []
    if sentence.label is None:
        return ["a reason must be labelled supported or hypothesis"]
    if sentence.label == "supported" and not any(
        _trust(ledger, cite) == "computed" for cite in sentence.distinct_cites
    ):
        return [
            "a supported reason must cite at least one computed entry; cite one, or label the "
            "reason a hypothesis and say what would test it"
        ]
    if sentence.label == "hypothesis" and len((sentence.test or "").split()) < _TEST_WORDS:
        return [f"a hypothesis must say what would test it, in at least {_TEST_WORDS} words"]
    return []


def check_evidence(report: DraftReport, ledger: Ledger) -> tuple[Problem, ...]:
    """Return one Problem per violation of V1, V3 or V4, each with where = the sentence id."""
    return tuple(
        Problem(code=code, where=sentence.id, message=message)
        for sentence in report.sentences
        for code, rule in (("V1", _cites), ("V3", _images), ("V4", _reasons))
        for message in rule(sentence, ledger)
    )
