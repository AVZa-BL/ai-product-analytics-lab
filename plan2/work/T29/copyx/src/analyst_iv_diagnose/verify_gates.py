"""Check 5: gates. What the failed checks, the range of the headline and the brief allow to say.

D7: after any check failed there is no hypothesis and no product action (an instrumentation
hypothesis stays open when only `definition_or_tracking_change` failed), and the action that mends
the data cites the check that failed. D8: a hypothesis, a `coincides` sentence, an event sentence of
the frames that place an event before the onset (F3, F4) and a product action need the headline
beyond all its earlier changes with at least `n_min` of them, a product action also a smallest p of
at most `p_min_act`, and `provide_data` a short history, a smallest p above `p_reference` or a
cited check that could not run. D18: a premise sentence is written only when
the brief was read, only a premise sentence cites a premise entry, and it cites the entries of its
own metric (the size and the direction are the headline's, the other metric's are the other's).

Everything is read from the gates and from the entries a sentence cites. A problem line starts
with the words that name its fault, which the rows of the rules assert.
"""

from __future__ import annotations

import re
from fractions import Fraction
from typing import Final

from analyst_iv_diagnose.draft import DraftReport, Sentence
from analyst_iv_diagnose.gates import Gates
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.locations import Location, family_of, parse
from analyst_iv_diagnose.parameters import N_MIN, P_MIN_ACT, P_REFERENCE
from analyst_iv_diagnose.problems import Problem

_PRODUCT_ACTIONS: Final = ("run_check", "product_action")
# The frames of an event sentence that say where the event stands against the onset: F3 and F4.
_ONSET_FRAMES: Final = re.compile(r"\bprecedes the onset of\b|\bis one of \d+ listed events?\b")
_MENDING_ACTIONS: Final = ("rerun_when_complete", "fix_tracking")
# The premise statistics of the headline (the brief's size and direction) and of the other metric.
_HEADLINE_STATS: Final = ("size_", "direction_")
_OTHER_STATS: Final = ("other_metric_",)
_Line = tuple[str, str]
_Cited = list[tuple[str, Location]]


def _shown(p: Fraction | None) -> str:
    return "not read" if p is None else f"{float(p):.4f}"


def _headline(ledger: Ledger) -> str | None:
    """The metric of the headline: the one that the first range entry of the ledger is of."""
    for entry in ledger:
        if family_of(entry.location) == "range":
            return parse(entry.location).keys["metric"]
    return None


def _cited(sentence: Sentence, ledger: Ledger) -> _Cited:
    """The id and the location of each entry that the sentence cites and that is a computed one."""
    found = []
    for cite in sentence.distinct_cites:
        entry = ledger.get(cite)
        if entry is not None and family_of(entry.location) is not None:
            found.append((cite, parse(entry.location)))
    return found


def _data_gate(sentence: Sentence, gates: Gates, checks: set[str]) -> list[_Line]:
    """D7: no hypothesis and no product action after a failed check; the mending action cites it."""
    failed = [check for check in gates.checks if check.state == "failed"]
    if not failed:
        return []
    names = ", ".join(check.name for check in failed)
    if sentence.action in _PRODUCT_ACTIONS:
        return [("D7", f"product action after a failed check ({names}): the data come first")]
    if sentence.kind == "hypothesis":
        only_the_definition = all(c.name == "definition_or_tracking_change" for c in failed)
        if sentence.cause_kind != "instrumentation" or not only_the_definition:
            return [("D7", f"hypothesis after a failed check ({names}): the data come first")]
    if sentence.action in _MENDING_ACTIONS:
        mends = [check.name for check in failed if check.action == sentence.action]
        if mends and not checks.intersection(mends):
            return [("D7", f"the action must cite the failed check ({', '.join(mends)})")]
    return []


def _range_gate(sentence: Sentence, gates: Gates, checks: set[str]) -> list[_Line]:
    """D8: the headline beyond all its earlier changes, at least n_min of them, for a hypothesis, a
    coincidence and a product action; the smallest p for a product action; the reasons to ask for
    data."""
    view = gates.range
    lines: list[_Line] = []
    label = None
    if sentence.kind == "coincides":
        label = "coincides sentence"
    if sentence.kind == "hypothesis":
        label = "hypothesis"
    if label is None and sentence.event and _ONSET_FRAMES.search(sentence.text):
        label = "event frame"
    if sentence.action in _PRODUCT_ACTIONS:
        label = "product action"
    if label and (view.position != "beyond_all" or view.n < N_MIN):
        lines.append(
            (
                "D8",
                f"{label} needs beyond_all and n >= n_min ({N_MIN}): "
                f"the headline is {view.position} with n = {view.n}",
            )
        )
    if label == "product action" and (view.p_min is None or view.p_min > P_MIN_ACT):
        lines.append(
            (
                "D8",
                f"product action needs p_min <= p_min_act ({float(P_MIN_ACT):g}): "
                f"p_min is {_shown(view.p_min)}",
            )
        )
    if sentence.action == "provide_data":
        unread = {c.name for c in gates.checks if c.state == "not_checkable"}
        unread |= {c.name for c in gates.checks if c.action == "provide_data"}
        far = view.p_min is not None and view.p_min > P_REFERENCE
        if not (view.n < N_MIN or far or checks & unread):
            lines.append(
                (
                    "D8",
                    f"provide_data needs n below n_min ({N_MIN}), p_min above p_reference "
                    f"({float(P_REFERENCE):g}) or a cited check that could not run: "
                    f"n = {view.n}, p_min is {_shown(view.p_min)}",
                )
            )
    return lines


def _premise_gate(
    sentence: Sentence, gates: Gates, cited: _Cited, headline: str | None
) -> list[_Line]:
    """D18: a premise sentence needs the brief read; the premise entries are cited in the premise
    section and are those of the sentence's own metric."""
    premise = [
        (cite, location.keys["stat"]) for cite, location in cited if location.kind == "premise"
    ]
    lines: list[_Line] = []
    if sentence.section == "premise" and gates.premise_state != "read":
        state = gates.premise_state
        lines.append(
            ("D18", f"premise sentence needs the brief read: the premise state is {state}")
        )
    if premise and sentence.section != "premise":
        ids = ", ".join(cite for cite, _ in premise)
        lines.append(("D18", f"premise entries are cited only in the premise section: {ids}"))
    if sentence.section == "premise" and headline is not None:
        is_headline = sentence.metric == headline
        other = [
            cite
            for cite, stat in premise
            if (stat.startswith(_HEADLINE_STATS) and not is_headline)
            or (stat.startswith(_OTHER_STATS) and is_headline)
        ]
        if other:
            declared = sentence.metric or "none"
            lines.append(
                (
                    "D18",
                    f"premise entry of another metric: {', '.join(other)} (the sentence declares "
                    f"{declared}; the headline is {headline})",
                )
            )
    return lines


def check_gates(report: DraftReport, ledger: Ledger, gates: Gates) -> tuple[Problem, ...]:
    """Return one Problem per violation of D7, D8 and D18, each with where = the sentence id."""
    headline = _headline(ledger)
    problems: list[Problem] = []
    for sentence in report.sentences:
        cited = _cited(sentence, ledger)
        checks = {location.keys["name"] for _, location in cited if location.kind == "check"}
        lines = [
            *_data_gate(sentence, gates, checks),
            *_range_gate(sentence, gates, checks),
            *_premise_gate(sentence, gates, cited, headline),
        ]
        problems += [
            Problem(code=code, where=sentence.id, message=message) for code, message in lines
        ]
    return tuple(problems)
