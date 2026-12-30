# Origin: slice 1's verify_evidence.py as its plan tree wrote it (commit d9a6907; not on main): the
# block `analyst-iv/src/analyst_iv/verify_evidence.py`, lines 17163 to 17343 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: _ID_IN_TEXT, _PLAIN_ID, _AS_E, _ids, _plain, _written.
# Adapted here: _WITHHELD (was _WITHHELD_FIGURE), _cites, check_evidence.
# Left out here: _WITHHELD_ESTIMATE, _UNADJUSTED, _ESTIMATE_SECTIONS, _TEST_WORDS, _trust,
# _adjusted, _images, _reasons (they read Referee's effect table, images, labels and tests).
# New here: _BODY, _PRODUCT_ACTIONS, _cap, _conclusions.
"""D1: every sentence cites at least one entry, each once and at most MAX_CITES of them, no cited
entry is missing or withheld, every id the text writes is cited, the text is within its cap, and a
conclusion cites only what the body of the draft cites.

Every part runs on every sentence, so a sentence with three faults gets three problems and the
model can fix them in one round. Problems come in sentence order and, within a sentence, in the
order cites, cap, conclusions. A message starts with the phrase that names its fault (the rows of
the rules assert the phrase), and a rule says at most MAX_PROBLEM_LINES lines of one sentence and
then counts the rest. The cites are read as written, to refuse a repeat and a list of more than
MAX_CITES entries. No message prints the sentence's text or a withheld entry's text or value: the
entry is withheld because its figure may not be shown, and a figure in a message would defeat it.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter

from analyst_iv_diagnose.draft import MAX_PROBLEM_LINES, DraftReport, Sentence, first_lines
from analyst_iv_diagnose.ledger import ENTRY_ID, Ledger, is_entry_id
from analyst_iv_diagnose.parameters import MAX_CITES, TEXT_CHARS, TEXT_CHARS_ACTION, TEXT_CHARS_F4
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
_WITHHELD = (
    "cite withheld: {cite} is withheld: a failed data check or a share under the floor blanked its "
    "figure; cite the check that failed, or an entry that is not withheld"
)
# The sections whose sentences a conclusion restates, and the actions that are a product action.
_BODY = ("what_moved", "range", "where", "coincides")
_PRODUCT_ACTIONS = ("run_check", "product_action")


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
    """Every sentence cites, each entry once and at most MAX_CITES of them, every cite is a ledger
    id that exists and is not withheld, and every id the text writes is in the cites."""
    found = []
    if not sentence.cites:
        found.append("cites nothing: every sentence cites at least one entry")
    times = Counter(sentence.cites)
    if repeated := [cite for cite, count in times.items() if count > 1]:
        found.append(f"cites repeats {_ids(repeated)}; list each entry once")
    if len(times) > MAX_CITES:  # nothing else is said of a list that has to be written again
        return [
            *found,
            f"too many cites: the sentence cites {len(times)} entries; at most {MAX_CITES} are "
            "allowed; cite the entries that the claim rests on, or split it into sentences",
        ]
    for cite in times:
        entry = ledger.get(cite)
        if not is_entry_id(cite):
            found.append(
                f"cite not in the ledger: {cite!r} is not a ledger id; write ids as the ledger "
                "does (E12)"
            )
        elif entry is None:
            found.append(f"cite not in the ledger: {cite} is not in the ledger")
        elif entry.withheld:
            found.append(_WITHHELD.format(cite=cite))
    found += [
        f"id not in cites: {written} is written in the text but is not in cites; cite it or "
        "remove it"
        for written in _written(sentence.text, ledger)
        if written not in times
    ]
    return first_lines(found)


def _cap(sentence: Sentence) -> list[str]:
    """The text is at most 650 characters for a product action, 500 for any coincides sentence
    (whatever its frame) and 400 for any other."""
    if sentence.action in _PRODUCT_ACTIONS:
        cap = TEXT_CHARS_ACTION
    elif sentence.kind == "coincides":
        cap = TEXT_CHARS_F4
    else:
        cap = TEXT_CHARS
    if len(sentence.text) <= cap:
        return []
    return [
        f"text over the cap: the text is {len(sentence.text)} characters; at most {cap} are "
        "allowed here, so write one shorter claim"
    ]


def _conclusions(sentence: Sentence, stated: set[str], ledger: Ledger) -> list[str]:
    """A conclusion cites only entries that a sentence of the body of the draft cites. A cite that
    is not in the ledger is said by `_cites`, and not again here."""
    if sentence.section != "conclusions":
        return []
    body = f"{', '.join(_BODY[:-1])} or {_BODY[-1]}"
    return first_lines(
        [
            f"conclusions cite: {cite} is cited by no sentence of {body}; a conclusion restates "
            "what they cite"
            for cite in sentence.distinct_cites
            if cite in ledger and cite not in stated
        ]
    )


def check_evidence(report: DraftReport, ledger: Ledger) -> tuple[Problem, ...]:
    """Return one Problem per violation of D1, each with where = the sentence id."""
    stated = {c for s in report.sentences if s.section in _BODY for c in s.cites}
    return tuple(
        Problem(code="D1", where=sentence.id, message=message)
        for sentence in report.sentences
        for message in (
            *_cites(sentence, ledger),
            *_cap(sentence),
            *_conclusions(sentence, stated, ledger),
        )
    )
