"""Markdown and JSON output, prose escaping, and V8 by construction.

Every Referee finding (design and results) is rendered here from Referee's findings, whatever the
model wrote, so a blocker cannot be omitted; so are what Analyst's IV's own criterion made of the
primary metric and whether ship is open, with every reason. When the verdict is invalid, or the
sample ratio check of a counts-level readout flagged, no effect number is printed anywhere and
nothing that is read from Referee's effect table: not the primary metric's result, and not the
ship reasons that rest on the table (the line says that they are left out). A counts-level readout
has no Referee findings: the report says "no Referee verdict" and lists, by code, what a
player-level review would have checked. Model text reaches the report only as an escaped sentence
of its section; when an effect number is withheld, a dropped sentence is shown by id, section and
rule codes only (its cites that are no entry of the ledger are blanked in the JSON) and the raw
answers of the draft and of the image reads by hash (a model could have computed a number, and a
picture lists the sender's own figures). On a counts-level readout whose sample ratio check
flagged, the map answers are shown by hash too and the withheld ledger entries (the sender's own
figures) print without their text.

The report reads typed views only and never the evidence of a finding. A string that a sender or a
model wrote goes through `escape_prose` before it is printed; the texts of this module do not.
"""

from __future__ import annotations

import functools
import hashlib
import json
import math
import os
import re
import unicodedata
from collections.abc import Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Literal

from analyst_iv.computed import P_FLOOR
from analyst_iv.figures import Figure, agrees, entry_figures, is_blank, scan, scanned_text
from analyst_iv.referee_bridge import SRM_ALPHA, CountsRun, RateView, RefereeRun
from analyst_iv.staging import DataMap

from analyst_iv_diagnose.draft import SECTIONS, DraftReport, Dropped, Section, Sentence
from analyst_iv_diagnose.gates import (
    ALLOW_LIST,
    ALPHA_CEILING,
    REASONS,
    TABLE_NOT_SHOWN,
    Gates,
    p_value_name,
    shown_codes,
    table_not_shown,
)
from analyst_iv_diagnose.ledger import InputRecord, Ledger, place, sentences
from analyst_iv_diagnose.problems import Question, Registered
from analyst_iv_diagnose.repair import Attempt, AttemptLog

REPORT_VERSION = 1
MARKDOWN_NAME = "readout.md"
JSON_NAME = "readout.json"
OUTPUT_NAMES = (MARKDOWN_NAME, JSON_NAME)

# The text of a cited entry is cut to this many characters in the list under a sentence: a file
# can hold a paragraph of any length, and the whole entry is in readout.json.
ENTRY_TEXT_CHARS = 300
_CUT = " ... (cut here; readout.json has the whole entry)"

Status = Literal["ok", "trimmed", "needs_answers"]
NO_RECOMMENDATION = "No recommendation is supported."  # printed when no recommendation survives

# One sentence per gates.CAVEATS code; a test keeps the keys equal. `allow_list_ship` is printed
# under Recommendations, the others under "What this does not tell you".
CAVEAT_TEXT: dict[str, str] = {
    "criterion": (
        "Significant here is Analyst's IV's own criterion, not Referee's: the Bonferroni-adjusted "
        "p value of the primary arm (the plain p value when the spec registers no adjustment) is "
        "below the registered alpha, Referee calls the effect table readable and, when the "
        "hypothesis registers a direction (increase or decrease), the difference has that "
        "direction. A two-sided hypothesis registers none: it can be significant, and ship stays "
        "closed. Referee's table is two-sided at 95% and ignores the registered sidedness and "
        "alpha in its own numbers, the criterion covers one primary arm, and a chance win passes "
        f"at the registered alpha (an alpha above {ALPHA_CEILING} never ships)."
    ),
    "randomisation_from_brief": (
        "Randomisation is taken from the brief, not verified: a document states that assignment "
        "was random, the randomisation unit is mapped and Referee raised no sample ratio finding "
        "(RES-001, RES-011). Whether assignment really was random is not checked."
    ),
    "design_after_data": (
        "The spec was written from the brief after the data existed, so Referee's design review "
        "judges a registration made after the fact and not a plan made before the test."
    ),
    "guardrail_not_verified": (
        "A guardrail is within its tolerance, but its interval cannot rule out a breach (Referee "
        "counts it as not verified): that is a caveat, not a clearance, and ship stays closed."
    ),
    "short_plan": (
        "The registered plan is shorter than 21 days, so Referee's cohort check (RES-007) did not "
        "run: it compares the effect between weekly cohorts of players first exposed, and a plan "
        "under three weeks has fewer than three of them. If the test ran longer than the plan, "
        "state the days it ran and run the review again."
    ),
    "no_export_time": (
        "No export time was registered, so no outcome window was checked: the effect row reads "
        "every analysed player, an open window included. A ship recommendation then does not "
        "rest on a check that the outcome windows had closed."
    ),
    "allow_list_ship": (
        "Note on the allow-list: a ship recommendation would be allowed here only by Analyst's "
        "IV's own allow-list, not by Referee, whose verdict is caution. The allow-list is a "
        "judgement made on top of Referee's verdict; it allows the warning listed below, for the "
        "reason Referee gives. The plan the brief states is shorter than 21 days, so Referee's "
        "cohort check did not run, and that check is not a test for novelty or fading either, so "
        "a test this short cannot show whether an early effect fades. Outcome windows were "
        "checked only when an export time was given."
    ),
    "units_basis": (
        "The units are what the cells listed under Mapping count (their labels are printed "
        "there), taken as independent and each unit counted once. Referee's own sample ratio "
        "check counts assigned players, which may differ."
    ),
    "interval_method": (
        "Rates have 95% Wilson intervals. The difference has a 95% Wald interval and a pooled "
        "two-sided z test, which use different standard errors and can disagree near 0.05. This "
        "is one comparison with no adjustment, whatever alpha or sidedness an experiment "
        "registered."
    ),
    "small_counts": (
        "An arm has fewer successes or failures than Referee's small-count threshold (10 in "
        "Referee 0.1.0), so the Wald interval of the difference is rough: Referee says so of its "
        "own function. It can cover well under 95%: about 92% with 10 successes and 10 failures "
        "in each arm, and far less when an arm is very small beside the other."
    ),
}

# What a player-level review would have checked and a per-arm summary cannot: (rule id or name,
# what it checks), printed by code on the counts path.
PLAYER_LEVEL_CHECKS: tuple[tuple[str, str], ...] = (
    ("RES-002", "whether each arm reached the number of players the registered design needs"),
    ("RES-003", "whether the test ran for at least the registered minimum number of days"),
    ("RES-004", "whether a guardrail metric is worse than its registered tolerance allows"),
    ("RES-007", "whether the effect differs between the weeks in which players were first exposed"),
    ("RES-011", "whether the sample ratio drifts from week to week although the total passes"),
    ("RES-012", "players first exposed after their first purchase, who cannot show an effect"),
    ("RES-013", "an arm whose configuration changed during the test"),
    ("DES-003", "novelty: a plan under 14 days may report an effect that does not last"),
    ("outcome windows", "players whose outcome window had not closed at the export"),
    ("data contract", "players listed twice and times that are not UTC instants"),
    ("CUPED", "the adjustment of the effect for a covariate measured before the test"),
)

# What a verdict of Referee's does not say, printed for every run that has one (a per-arm summary
# has none): the two statements that a sentence resting on "Referee's verdict is clear" gets wrong.
REFEREE_LIMITS = (
    "Referee's verdict says what its rules found, not whether the effect is real: clear means that "
    "no rule that ran found a blocker or a warning, and it does not say that the effect is real.",
    "Referee has no time-trend check at any plan length, so nothing here shows whether an effect "
    "fades or grows over the weeks; its cohort check (RES-007) compares weekly cohorts of players "
    "first exposed and is not a test for novelty or fading.",
)

_VERIFIER_LIMITS = (
    "Code checked every kept sentence against the ledger: each cited entry exists, each number "
    "equals a cited entry at the stated rounding and what Referee's verdict forbids is not said. "
    "It does not check that a number belongs to the arm or the metric the sentence names, that a "
    "cited entry is relevant to the sentence, or that a causal or directional claim is not made "
    "in other words: the word lists are lists.",
    "A quantity written in words is refused from three up, as a big unit (hundreds of players), a "
    "fraction (a third), a ratio (one in five) or a multiple (doubled). Not checked: one and two "
    "in words, a vague amount (most, several), a comparator that is not on the list (capped at), "
    "digits glued to a letter (x10), the digits of a name (RES-001, a 90-day period) and a "
    "direction word that contradicts a sign (fell, lower).",
    "A number read from an image appears only as an observation marked (from image); the model's "
    "reading of the image is not checked.",
)

NOT_AN_ID = "(not a ledger id)"  # what a cite that is no entry becomes when an effect is withheld
_VERDICT = "Referee's verdict"
_NO_VERDICT = "No Referee verdict"
_NONE_KEPT = "No sentence in this section passed the checks."
_NONE_DRAFTED = "Nothing was drafted for this section."


@dataclass(frozen=True, kw_only=True)
class Readout:
    """Everything a run produced; report.py renders it, readout.py fills it."""

    status: Status
    inputs: tuple[InputRecord, ...]
    ledger: Ledger  # inputs first, then computed entries (when Referee ran)
    questions: tuple[Question, ...]
    registered: tuple[Registered, ...]
    data_map: DataMap | None
    assumptions: tuple[str, ...]
    run: RefereeRun | None  # None when the run stopped for answers, and on the counts path
    gates: Gates | None
    kept: DraftReport | None  # the sentences that passed; None when the run stopped for answers
    dropped: tuple[Dropped, ...]
    logs: tuple[AttemptLog, ...]  # image reads, then map, then draft
    replay_origin: str | None  # "hand-written", or None for a live run
    analyst_iv_version: str
    referee_version: str | None
    counts: CountsRun | None = None  # set on the counts path only; run is then None
    # The ids of the kept sentences that use ship wording as the verifier reads it. While ship is
    # open the verifier refuses none of them, so only the pipeline that holds both can say which.
    ship_said: frozenset[str] = frozenset()


# ----------------------------------------------------------------------------- escaping

_INVISIBLE = ("Cc", "Zl", "Zp", "Cs")  # control, line breaks, surrogates
# Marks that open a link, an image, HTML, a code span, emphasis, a table cell, a quote or a
# character reference (&#x39; is a 9 to a renderer); an underscore only when it is not inside a
# word (so variant_b stays readable).
_MARKS = re.compile(r"[\\`*~\[\]<>|&]|(?<![^\W_])_|_(?![^\W_])")
# What starts a heading, a list item or a thematic break at the start of a line (CommonMark needs
# a space or the end of the line after a marker, so -3.5% and 0.5/0.5 are left as they are).
_LEAD = re.compile(r"^(?:#{1,6}(?=\s|$)|[-+](?=[\s-]|$)|\d{1,9}[.)](?=\s|$))")


def _escape(char: str) -> str:
    """A character that is written by its number: \\uXXXX, and \\UXXXXXXXX above U+FFFF, where
    four digits after \\u would read as another character and a digit."""
    code = ord(char)
    return f"\\u{code:04x}" if code <= 0xFFFF else f"\\U{code:08x}"


def _controls(text: str) -> str:
    """Control, line-break and surrogate characters, and every character that draws as nothing or as
    a blank (`figures.is_blank`: zero-width and format characters, the Hangul fillers, variation
    selectors and the Braille blank), become \\uXXXX (\\UXXXXXXXX above U+FFFF)."""
    return "".join(
        _escape(char) if unicodedata.category(char) in _INVISIBLE or is_blank(char) else char
        for char in text
    )


def escape_prose(text: str) -> str:
    """Make model or document text safe inside a Markdown line: it cannot change the structure."""
    text = _MARKS.sub(lambda found: "\\" + found.group(), text.strip())
    text = _LEAD.sub(lambda found: _protect(found.group()), text)
    return _controls(text)


def _protect(marker: str) -> str:
    """A backslash before a marker that would start a block (before the dot of 1.)."""
    return marker[:-1] + "\\" + marker[-1] if marker[0].isdigit() else "\\" + marker


def _code(text: str) -> str:
    """An identifier that the code wrote (a claim path) in a code span nothing inside can close."""
    return "`" + _controls(text).replace("`", "'") + "`"


# ----------------------------------------------------------------------------- Markdown


def _is_counts(readout: Readout) -> bool:
    """A counts-level readout: its counts are set, or it stopped with a question about them."""
    return readout.counts is not None or any(
        question.path == "counts" or question.path.startswith("counts.")
        for question in readout.questions
    )


def _withheld(readout: Readout) -> bool:
    """No effect number may be printed (an invalid verdict or a flagged sample ratio check)."""
    return readout.gates is not None and readout.gates.effect_withheld


def _section(title: str, body: list[str]) -> list[str]:
    return [f"## {title}", "", *body, ""]


def render_markdown(readout: Readout) -> str:
    """Render readout.md: inputs, mapping, questions (a stopped run), Referee's verdict or, for a
    per-arm summary, the section without a verdict, the four sections of sentences, what was not
    supported, what this does not tell you, and provenance; a section is left out only where the
    run has nothing to put in it (nothing was dropped, nothing was drafted)."""
    lines = ["# Analyst's IV readout", "", *_headline(readout), ""]
    lines += _section("Inputs", _inputs(readout))
    lines += _section("Mapping", _mapping(readout))
    if readout.questions:
        lines += _section("Questions", _questions(readout))
    if readout.run is not None:
        lines += _section(_VERDICT, _verdict(readout, readout.run))
    elif readout.counts is not None:
        lines += _section(_NO_VERDICT, _no_verdict(readout, readout.counts))
    if readout.kept is not None:
        for name in SECTIONS:
            lines += _section(name.capitalize(), _sentences(readout, readout.kept, name))
    if readout.dropped:
        lines += _section("Not supported", _not_supported(readout))
    if readout.kept is not None:
        lines += _section("What this does not tell you", _limits(readout))
    lines += _section("Provenance", _provenance(readout))
    return "\n".join(lines).rstrip("\n") + "\n"


def _headline(readout: Readout) -> list[str]:
    """What kind of run this is. A per-player run says what Referee found in the same breath as
    that its sentences passed, and a per-arm summary whose sample ratio check flagged says that,
    so that a reader who stops here is not left with a bare OK."""
    if readout.status == "needs_answers":
        first = (
            "NEEDS ANSWERS: the inputs do not give everything a review needs. Nothing was "
            "guessed, no Referee review or function ran and nothing was drafted."
        )
    else:
        trimmed = readout.status == "trimmed"
        dropped = (
            f"{len(readout.dropped)} sentence(s) failed the checks after the repairs and are "
            "listed under Not supported"
        )
        said = dropped if trimmed else "Every sentence below passed the checks"
        if readout.run is not None:
            first = f"{_review_words(readout.run)} {said}; that is not a verdict on the experiment."
        elif _withheld(readout):  # a per-arm summary whose sample ratio check flagged
            first = (
                f"Sample ratio check: FLAGGED. No effect is shown. {said}; that is not a verdict "
                "on the experiment."
            )
        elif trimmed:
            first = f"TRIMMED: {dropped}. That is not a verdict on the experiment."
        else:
            first = (
                "OK: every sentence below passed the checks. That is not a verdict on the "
                "experiment."
            )
    return [first, *(["Counts-level readout: no Referee verdict."] if _is_counts(readout) else [])]


def _review_words(run: RefereeRun) -> str:
    return f"Results review: {run.verdict}. Design review: {run.design_recommendation}."


def _inputs(readout: Readout) -> list[str]:
    return [
        f"- {escape_prose(item.file)}: {item.kind}, {item.bytes:,} bytes, sha256 {item.sha256}"
        for item in readout.inputs
    ]


def _source(ledger: Ledger, cite: str) -> str:
    """Where a registered value came from: the entry's file, location and label. A figure read from
    a picture has its file only: its location and its label are what the model that read the
    picture wrote, and no text of a model stands in the report outside a sentence that was
    checked. They stay in the ledger and in the JSON report."""
    entry = ledger.get(cite)
    if entry is None:
        return f"{escape_prose(cite)} (not in the ledger)"
    if entry.trust == "read-from-image":
        return f"{entry.id} " + escape_prose(f"({place(entry)})")
    label = f"; label: {entry.label}" if entry.label else ""
    return f"{entry.id} " + escape_prose(f"({entry.file}, {entry.location}{label})")


def _registered(item: Registered, ledger: Ledger) -> str:
    kind = (
        "inferred by the model, not from a document: confirm it"
        if item.kind == "inferred"
        else item.kind
    )
    sources = "; ".join(_source(ledger, cite) for cite in dict.fromkeys(item.cites))
    source = f" Source: {sources}." if sources else ""
    quote = f' Quote: "{escape_prose(item.quote)}".' if item.quote else ""
    return f"- {_code(item.path)} = {escape_prose(item.value)} ({kind}).{source}{quote}"


def _mapping(readout: Readout) -> list[str]:
    lines: list[str] = []
    if readout.registered:
        lines += ["Values registered, each with the words it came from:", ""]
        lines += [_registered(item, readout.ledger) for item in readout.registered]
        lines.append("")
    if readout.counts is not None and readout.counts.allocation is None:
        lines += [
            f"- {_code('counts.allocation')}: not stated (no allocation was cited, so the sample "
            "ratio check did not run)",
            "",
        ]
    if readout.data_map is not None:
        lines += [
            f"Data map (which column plays which role) for experiment "
            f"{escape_prose(readout.data_map.experiment_id)}:",
            "",
        ]
        for name in ("assignments", "exposures", "outcomes"):
            source = getattr(readout.data_map, name)
            roles = ", ".join(f"{role} from {column}" for role, column in source.columns.items())
            lines.append(
                "- " + escape_prose(f"{name} (file {source.file}): {roles or 'no column'}")
            )
        lines.append("")
    if readout.assumptions:
        lines += [
            "Assumptions:",
            "",
            *[f"- {escape_prose(item)}" for item in readout.assumptions],
            "",
        ]
    return lines[:-1] or ["Nothing was registered."]


def _questions(readout: Readout) -> list[str]:
    return [
        f"- {question.kind}, {_code(question.path)}: {escape_prose(question.text)}"
        for question in readout.questions
    ]


def _verdict(readout: Readout, run: RefereeRun) -> list[str]:
    lines = [_review_words(run), ""]
    gates = readout.gates
    if _withheld(readout):
        lines += [
            "No effect size is shown: the verdict is invalid, so Referee's effect table is not "
            "reported here and none of its numbers is used.",
            "",
            # A brief or a picture may state an effect of its own: nothing is withheld of that
            # here, so the report says whose it is.
            "Figures in the sentences below that Referee did not compute are the sender's own, "
            "from a document or a picture; Referee did not check them.",
            "",
        ]
    else:
        lines += _effect_notes(run)
        lines += _primary_metric(run, gates) if gates is not None else []
    lines += _population_notes(readout, run)
    lines += _stopping_rule_notes(readout)
    lines += [_ship_line(gates), ""] if gates is not None else []
    lines += [
        "Every finding of both reviews, with the severity Referee reports after escalation:",
        "",
    ]
    for found in run.findings:
        lines.append(
            f"- {found.rule_id} ({found.review} review, {found.severity}): "
            f"{escape_prose(found.title)}"
        )
        lines.append(f"  What to do: {escape_prose(found.remediation)}")
    return lines


def _effect_notes(run: RefereeRun) -> list[str]:
    """Who the effect row reads and who was left out, and the adjusted estimate that Referee says
    is not to be read; nothing when the row reads everyone and no covariate is flagged."""
    notes = []
    if any(players > 0 for players in run.effect.left_out.values()):
        left = ", ".join(
            f"{escape_prose(arm.name)} {run.effect.left_out.get(arm.name, 0)}"
            for arm in run.spec.arms
        )
        notes += [
            f"- Effect row: read among {escape_prose(run.effect.population)}.",
            "- Left out, because their outcome window had not closed at the export time "
            f"({run.population.as_of_time}): {left}.",
            "- Ship waits for an export taken after the last window closes.",
        ]
    if run.effect.covariate_balance_flagged_arms:
        flagged = ", ".join(escape_prose(arm) for arm in run.effect.covariate_balance_flagged_arms)
        notes.append(
            f"- NOT TO BE READ (Referee): the covariate's mean differs between control and "
            f"{flagged} by more than chance allows, so it may have been affected by the "
            "treatment. Do not read the adjusted estimate."
        )
    return [*notes, ""] if notes else []


def _amount(value: float, *, binary: bool) -> str:
    """A difference or an end of its interval, with its sign: percentage points for a rate, the
    metric's own unit for anything else. That is six significant digits, never an exponent and no
    digit of the integer part left out: +123,457 and +1,234,568, +0.0123457 and +0.0000123457."""
    if binary:
        return f"{value * 100:+.2f} pp"
    if value == 0 or not math.isfinite(value):
        return f"{value:+,.6g}"
    decimals = max(0, 5 - math.floor(math.log10(abs(value))))
    text = f"{value:+,.{decimals}f}"
    return text.rstrip("0").rstrip(".") if decimals else text


def _primary_metric(run: RefereeRun, gates: Gates) -> list[str]:
    """What Analyst's IV's own criterion read of Referee's effect table, arm by arm: the row it
    used, the difference with its interval, the p value, what was registered, the result and the
    reason the gates give. Written by code from the typed views, so that a conclusion or a
    recommendation is read beside the figures it rests on and not only through the model. An
    estimate that Referee gives none of, or says not to read, has no figures here."""
    effect, binary = run.effect, run.effect.kind == "binary"
    control = next(arm.name for arm in run.spec.arms if arm.is_control)
    comparisons = f"{effect.comparisons} comparison{'' if effect.comparisons == 1 else 's'}"
    direction = (
        "none (the hypothesis is two-sided)"
        if run.spec.direction == "two_sided"
        else run.spec.direction
    )
    lines: list[str] = []
    for row, item in zip(effect.rows, gates.significance, strict=True):
        estimate = row.adjusted if effect.covariate_applied else row
        lines += [
            f"Primary metric {escape_prose(effect.metric)}, {escape_prose(row.arm)} against "
            f"{escape_prose(control)} (Analyst's IV's own criterion):",
            "",
        ]
        if (
            estimate is not None
            and estimate.difference is not None
            and estimate.ci_low is not None
            and estimate.ci_high is not None
            and estimate.adjusted_p_value is not None
            and not item.not_to_be_read
        ):
            used = "CUPED-adjusted" if effect.covariate_applied else "unadjusted"
            low, high = (_amount(end, binary=binary) for end in (estimate.ci_low, estimate.ci_high))
            p = _p_value(estimate.adjusted_p_value, run.spec.alpha)
            p_line = (  # with no correction registered the adjusted p value is the plain one
                f"P value: {p} (the spec registers no correction for its {comparisons})."
                if effect.adjustment == "none"
                else f"Adjusted p value, corrected for {comparisons} ({effect.adjustment}): {p}."
            )
            lines += [
                f"- Row used: {used}. Difference, treatment minus control: "
                f"{_amount(estimate.difference, binary=binary)}, 95% interval {low} to {high}.",
                f"- {p_line} Registered alpha: {run.spec.alpha:g}; registered direction: "
                f"{direction}.",
            ]
        result = "significant" if item.significant else "not significant"
        lines += [f"- Result: {result}. {escape_prose(item.reason)}.", ""]
    return lines


def _ship_line(gates: Gates) -> str:
    """Whether a ship recommendation is possible and, when it is not, every reason, in the words
    that the verifier gives the model for each code. A ship that rests on the allow-list says so in
    the line itself. While the effect is withheld (an invalid verdict) the reasons that read
    Referee's effect table are left out, and the line says that they are, whatever they would have
    been: what it says of ship is then the same for every table."""
    if gates.ship_allowed:
        by = (
            ", by Analyst's IV's own allow-list and not by Referee, whose verdict is caution"
            if "allow_list_ship" in gates.caveats
            else ""
        )
        return (
            f"Ship: open{by}. Nothing the gates read closes a ship recommendation; that is not a "
            "recommendation to ship."
        )
    codes = shown_codes(gates, gates.ship_blockers)
    reasons = "; ".join(f"{REASONS[code]} ({code})" for code in codes)
    left_out = f" {TABLE_NOT_SHOWN}" if table_not_shown(gates) else ""
    return f"Ship: closed because {reasons}.{left_out}"


def _population_notes(readout: Readout, run: RefereeRun) -> list[str]:
    """What the run read of the players that no finding says: whom no count holds and whether the
    test ran as long as it planned. No effect number, so they are printed whatever the verdict."""
    population, notes = run.population, []
    if (left_out := population.ignored_before_start) > 0:
        notes.append(
            f"- {left_out:,} player{'s' if left_out != 1 else ''} assigned before the start date "
            f"{'are' if left_out != 1 else 'is'} in no count."
        )
    if readout.gates is not None and "ran_short_of_plan" in readout.gates.ship_blockers:
        short = []
        if population.observed_days < run.spec.planned_duration_days:
            short.append(
                f"the assignments span {population.observed_days} of the "
                f"{run.spec.planned_duration_days} planned days"
            )
        if population.as_of_interim:
            short.append(
                "the export was taken before the planned end of the experiment "
                f"({population.as_of_planned_end})"
            )
        notes.append(
            f"- The test ran short of its plan: {', and '.join(short)}. "
            "Ship waits for a test that ran to its planned length."
        )
    return [*notes, ""] if notes else []


def _stopping_rule_notes(readout: Readout) -> list[str]:
    """What no finding says about a sequential stopping rule: Referee has no test for repeated
    looks, so the p value of its effect table is for one look at the planned end. No effect
    number, so it is printed whatever the verdict."""
    if readout.gates is None or "sequential_not_checked" not in readout.gates.ship_blockers:
        return []
    return [
        "- The spec registers a sequential stopping rule, which Referee cannot check: the p value "
        "of its effect table is for one look at the planned end. Ship waits for a test that was "
        "analysed once, at its planned end.",
        "",
    ]


_FINDING_LINE = re.compile(r"^- (\S+) \((?:design|results) review, ", re.MULTILINE)
_VERDICT_SECTION = re.compile(
    rf"^## {re.escape(_VERDICT)}\n(.*?)(?=^## |\Z)", re.MULTILINE | re.DOTALL
)


def _p_value(value: float, alpha: float | None = None) -> str:
    """Four significant digits. A p value that would read as the threshold of the word beside it
    (0.049999999 against an alpha of 0.05) gets the digits it takes to differ, so that it is not
    read beside the word significant, or flagged, as if it were equal to the threshold. A p value
    that is exactly 0.0 underflowed: it is below `P_FLOOR`, as the ledger entry for it says."""
    if value == 0.0:
        return f"below {P_FLOOR}"
    text, digits = f"{value:.4g}", 4
    while alpha is not None and value != alpha and text == f"{alpha:g}" and digits < 17:
        digits += 1
        text = f"{value:.{digits}g}"
    return text


def _no_verdict(readout: Readout, counts: CountsRun) -> list[str]:
    srm, withheld = counts.srm, _withheld(readout)
    key = next((item.value for item in readout.registered if item.path == "counts.key"), None)
    lines = [
        "A per-arm summary holds no per-player data, which is what Referee's two reviews read, so "
        "no Referee review ran: there is no verdict, no finding and no design recommendation. "
        "What follows is Referee's own counts-level functions on the four counts.",
        "",
    ]
    if srm is None:
        lines.append(
            "Sample ratio check: not run, because no allocation was cited. A clause such as "
            "50/50 must be quoted from a document for it to run."
        )
    else:
        share = " to ".join(f"{part:.4g}" for part in counts.allocation or ())
        observed = ", ".join(f"{escape_prose(name)} {n:,}" for name, n in srm.observed.items())
        expected = ", ".join(f"{escape_prose(name)} {e:,.1f}" for name, e in srm.expected.items())
        # With a metric key the units are those of the selected metric: a step of a funnel, which
        # the treatment changes, would differ from the split although the arms were as planned.
        units = (
            "the units of the table"
            if key is None
            else f"the units of the selected metric '{escape_prose(key)}', which may be a funnel "
            "step that the treatment changes,"
        )
        flagged = (
            "the arms are not the size the stated split promises"
            if key is None
            else "the units differ from the stated split"
        )
        outcome = f"FLAGGED: {flagged}" if srm.flagged else "Not flagged"
        lines.append(
            f"Sample ratio check ({units} against the split a document states, "
            f"{share}): observed {observed}; expected {expected}; chi-square "
            f"{srm.chi_square:.4f} with {srm.degrees_of_freedom} degree(s) of freedom, p "
            f"{_p_value(srm.p_value, SRM_ALPHA)}{' (exact test)' if srm.method == 'exact' else ''}"
            f". {outcome}."
        )
    lines.append("")
    arms = (counts.control, counts.treatment)
    if withheld:
        lines += ["| Arm | Units | Successes |", "| --- | ---: | ---: |"]
        lines += [f"| {escape_prose(a.name)} | {a.units:,} | {a.successes:,} |" for a in arms]
    else:
        lines += [
            "| Arm | Units | Successes | Rate | 95% Wilson interval |",
            "| --- | ---: | ---: | ---: | --- |",
        ]
        for arm, rate in zip(arms, (counts.control_rate, counts.treatment_rate), strict=True):
            lines.append(
                f"| {escape_prose(arm.name)} | {arm.units:,} | {arm.successes:,} | "
                f"{rate.rate:.2%} | {rate.ci_low:.2%} to {rate.ci_high:.2%} |"
            )
    lines += ["", "The first row is the control arm and the second the treatment arm.", ""]
    if withheld:
        lines.append(
            "The sample ratio check flagged, so no rate, interval, difference or p value is shown "
            "and none is used. The table's own figures and figures read from an image are not "
            "cited either; numbers a document states in its text are not withheld."
        )
    else:
        diff = counts.difference
        lines.append(
            f"Difference, treatment minus control: {diff.difference * 100:+.2f} pp (95% Wald "
            f"interval {diff.ci_low * 100:+.2f} pp to {diff.ci_high * 100:+.2f} pp); pooled z test "
            f"z {diff.z_statistic:.3f}, two-sided p {_p_value(diff.p_value)}."
        )
        if readout.gates is not None and "small_counts" in readout.gates.caveats:
            lines += [
                "",
                f"Small counts: an arm has fewer than {counts.small_count_threshold} successes or "
                "failures, so this interval can cover well under 95%.",
            ]
    lines += ["", _ship_line(readout.gates)] if readout.gates is not None else []
    lines += [
        "",
        "A player-level review would also have checked the following, and this input cannot:",
        "",
        *[f"- {name}: {what}" for name, what in PLAYER_LEVEL_CHECKS],
    ]
    return lines


def _around(sentence: str, figure: Figure, room: int) -> str:
    """Room characters of a sentence that is longer than that, around the figure that the matcher
    found in it: its offset is in the text as `scan` reads it, which is the sentence itself unless
    the sentence holds a character reference, a blank character or digits that NFKC changes, and
    is then shown in that form, in which the offset is true."""
    text = scanned_text(sentence)
    start = max(min(figure.start - room // 2, len(text) - room), 0)
    return ("... " if start else "") + text[start : start + room]


@functools.lru_cache(maxsize=16)
def _held(text: str) -> tuple[tuple[str, ...], tuple[tuple[Figure, ...], ...]]:
    """The sentences of an entry's text and the figures of each, worked out once however many
    sentences cite the entry (a long entry is read through for each of them otherwise)."""
    pieces = tuple(sentences(text))
    return pieces, tuple(entry_figures(piece, None, None) for piece in pieces)


def _passages(text: str, stated: Sequence[Figure]) -> str | None:
    """The sentences of a long text that hold a figure which the citing sentence states, as the
    verifier's number matcher reads it at the rounding the sentence writes, within the room that a
    cut entry has, and '...' where text is left out. None when no sentence of it holds one of them
    (a cell of text, an entry that has none of these figures): the first characters are printed
    then."""
    pieces, held = _held(text)
    chosen: list[int] = []
    for figure in stated:
        hit = next(
            (
                (n, other)
                for n, group in enumerate(held)
                for other in group
                if agrees(figure, other)
            ),
            None,
        )
        if hit is None or hit[0] in chosen:
            continue
        n, other = hit
        if len(pieces[n]) > ENTRY_TEXT_CHARS:  # a sentence of its own that is longer than the room
            if chosen:
                continue
            return _around(pieces[n], other, ENTRY_TEXT_CHARS) + _CUT
        if sum(len(pieces[i]) + 1 for i in chosen) + len(pieces[n]) <= ENTRY_TEXT_CHARS:
            chosen.append(n)
    if not chosen:
        return None
    chosen.sort()
    shown = pieces[chosen[0]]
    for before, n in zip(chosen, chosen[1:], strict=False):
        shown += (" " if n == before + 1 else " ... ") + pieces[n]
    return ("... " if chosen[0] > 0 else "") + shown + _CUT


def _entry(ledger: Ledger, cite: str, stated: Sequence[Figure]) -> str:
    """A cited entry as the reader sees it: id, trust, label and text. A text longer than
    ENTRY_TEXT_CHARS is cut to the sentences that hold the figures of the citing sentence or, when
    it holds none, to its first characters. A figure read from a picture has its file and the
    figures that code reads in its text: its label and its text are what the model that read the
    picture wrote, and no text of a model stands in the report outside a sentence that was
    checked. They stay in the ledger and in the JSON report."""
    entry = ledger.get(cite)
    if entry is None:
        return f"{escape_prose(cite)} (not in the ledger)"
    if entry.trust == "read-from-image":
        read = ", ".join(figure.text for figure in scan(entry.text))
        text = f"({place(entry)})" + (f": {read}" if read else "")
        if len(text) > ENTRY_TEXT_CHARS:
            text = text[:ENTRY_TEXT_CHARS] + _CUT
        return f"{entry.id} [{entry.trust}] " + escape_prose(text)
    text = f"{entry.label}: {entry.text}" if entry.label else entry.text
    if len(text) > ENTRY_TEXT_CHARS:
        text = _passages(text, stated) or text[:ENTRY_TEXT_CHARS] + _CUT
    return f"{entry.id} [{entry.trust}] " + escape_prose(text)


def _sentence(readout: Readout, sentence: Sentence) -> list[str]:
    tag = {"reasons": sentence.label, "recommendations": sentence.action}.get(sentence.section)
    flag = " (from image)" if sentence.from_image else ""
    flag += " (causal)" if sentence.claim == "causal" else ""
    lines = [f"- {sentence.id}{f' ({tag})' if tag else ''}: {escape_prose(sentence.text)}{flag}"]
    if sentence.test:
        lines.append(f"  What would test it: {escape_prose(sentence.test)}")
    stated = (*scan(sentence.text), *scan(sentence.test or ""))
    return lines + [
        f"  - {_entry(readout.ledger, cite, stated)}" for cite in sentence.distinct_cites
    ]


def _caution_list(run: RefereeRun) -> list[str]:
    """Every warning of the results review: what a verdict of caution rests on."""
    warnings = [
        found
        for found in run.findings
        if found.review == "results" and found.severity not in ("blocker", "info")
    ]
    return [
        "",
        "Referee's verdict is caution because of these warnings of the results review; read the "
        "conclusions with each of them in mind:",
        "",
        *[f"- {found.rule_id}: {escape_prose(found.title)}" for found in warnings],
    ]


def _allow_list_note(run: RefereeRun) -> list[str]:
    """The note beside a recommendation that rests on the allow-list, with the `why` of each row
    whose rule has a warning in this run."""
    rows = [
        row
        for row in ALLOW_LIST
        if any(
            found.rule_id == row.rule_id
            and found.review == "results"
            and found.severity == "warning"
            for found in run.findings
        )
    ]
    weekdays = "- DES-002: the plan is not a whole number of weeks, so some weekdays weigh more."
    return [
        "",
        CAVEAT_TEXT["allow_list_ship"],
        "",
        *[f"- {row.rule_id} ({row.reason}): {row.why}" for row in rows],
        *([weekdays] if any(found.rule_id == "DES-002" for found in run.findings) else []),
    ]


# What a ship rests on that a model read from the documents: the registered direction, the arms
# (their names, their shares and which one is the control), alpha, the planned duration (a run
# that stopped short of its plan does not ship), the stopping rule (a sequential one closes ship),
# the statement that assignment was random (without it ship and causal wording stay closed) and the
# time the export was taken (it decides which players are left out for an open outcome window and
# whether the test ran to its plan, and a date read from another sentence passes both).
_SHIP_VALUES = re.compile(
    r"hypothesis\.direction|design\.alpha|design\.planned_duration_days|procedure\.stopping_rule"
    r"|stated\.randomised|data\.exported_at_utc|arms\[[0-9]+\]\.(?:name|allocation|is_control)"
)
_SHIP_VALUES_NOTE = (
    "A ship also rests on these values, which a model read from the documents. Code checked that "
    "each quote is in a document and, for a number, that the quote writes it; it did not check "
    "that the quote says what the value says, and one wrong value here (the control arm taken the "
    "wrong way round, a direction read from a sentence about something else, a planned duration "
    "that is not the plan, an export time that is another date of the brief) would open a ship "
    "that should stay closed. Read each quote."
)


def _ship_basis(readout: Readout, run: RefereeRun, gates: Gates) -> list[str]:
    """What a kept ship recommendation rests on that its sentence does not say: the alpha it was
    judged at, the values that a model read and nothing checked against their quotes and, when no
    export time was registered, that no outcome window was checked."""
    values = [item for item in readout.registered if _SHIP_VALUES.fullmatch(item.path)]
    return [
        "",
        f"Registered alpha: {run.spec.alpha:g}. A ship recommendation needs "
        f"{p_value_name(run.effect)} of the primary arm below it.",
        *(
            ["", _SHIP_VALUES_NOTE, "", *[_registered(item, readout.ledger) for item in values]]
            if values
            else []
        ),
        *(["", CAVEAT_TEXT["no_export_time"]] if "no_export_time" in gates.caveats else []),
    ]


def _sentences(readout: Readout, kept: DraftReport, name: Section) -> list[str]:
    lines = [line for sentence in kept.in_section(name) for line in _sentence(readout, sentence)]
    tried = any(item.sentence.section == name for item in readout.dropped)
    lines = lines or [
        NO_RECOMMENDATION if name == "recommendations" else _NONE_KEPT if tried else _NONE_DRAFTED
    ]
    run, gates = readout.run, readout.gates
    if run is None or gates is None:
        return lines
    if name == "conclusions" and gates.verdict == "caution":
        lines += _caution_list(run)
    # Whatever its label, a kept sentence that recommends a ship or says one has the notes after it:
    # while ship is open V7 reads no ship wording, so the action of a sentence cannot decide.
    if name == "recommendations" and any(
        sentence.action == "ship" or sentence.id in readout.ship_said for sentence in kept.sentences
    ):
        lines += _ship_basis(readout, run, gates)
    if name == "recommendations" and "allow_list_ship" in gates.caveats:
        lines += _allow_list_note(run)
    return lines


def _not_supported(readout: Readout) -> list[str]:
    withheld = _withheld(readout)
    lines = [
        "These sentences still failed a check after the repairs and are not part of the readout."
        + (
            " Their text is not shown, because an effect number is withheld and a model can work "
            "one out itself."
            if withheld
            else ""
        ),
        "",
    ]
    for item in readout.dropped:
        sentence = item.sentence
        if withheld:
            codes = ", ".join(dict.fromkeys(problem.code for problem in item.problems))
            lines.append(f"- {sentence.id} ({sentence.section}): rules {codes}")
            continue
        lines.append(f"- {sentence.id} ({sentence.section}): {escape_prose(sentence.text)}")
        if sentence.test:
            lines.append(f"  What would test it: {escape_prose(sentence.test)}")
        lines += [
            f"  - [{problem.code}] {escape_prose(problem.where)}: {escape_prose(problem.message)}"
            for problem in item.problems
        ]
    return lines


def _limits(readout: Readout) -> list[str]:
    caveats = [
        code
        for code in (readout.gates.caveats if readout.gates else ())
        if code != "allow_list_ship"
    ]
    has_verdict = readout.gates is not None and readout.gates.verdict != "none"
    return (
        [f"- {CAVEAT_TEXT[code]}" for code in caveats]
        + [f"- {text}" for text in REFEREE_LIMITS if has_verdict]
        + [f"- {text}" for text in _VERIFIER_LIMITS]
    )


def _attempt_line(log: AttemptLog, attempt: Attempt) -> str:
    label = (
        f"image {escape_prose(log.subject)}" if log.task == "image" and log.subject else log.task
    )
    found = len(attempt.problems)
    usage = attempt.response.usage
    sent = f" ({usage['input_tokens']} in, {usage['output_tokens']} out)" if usage else ""
    outcome = f"{found} problem(s) to repair" if found else "no problems"
    return f"{label} attempt {attempt.number}: {outcome}{sent}"


def _provenance(readout: Readout) -> list[str]:
    lines = [f"- Analyst's IV {readout.analyst_iv_version}"]
    if readout.referee_version:
        lines.append(f"- Referee {readout.referee_version}")
    if readout.run is not None:
        lines.append(
            f"- Experiment {escape_prose(readout.run.experiment_id)}, spec fingerprint "
            f"sha256:{readout.run.spec.sha256}"
        )
    if readout.replay_origin is None:
        lines.append("- Answers: from a live model call; nothing was replayed.")
    else:
        lines.append(
            f"- Answers: replayed from {escape_prose(readout.replay_origin)} replay files; no "
            "model was called."
        )
    attempts = [_attempt_line(log, a) for log in readout.logs for a in log.attempts]
    return lines + (
        [""] + ["Model calls:", ""] + [f"- {line}" for line in attempts] if attempts else []
    )


# ----------------------------------------------------------------------------- JSON


def _hidden(readout: Readout, task: str) -> bool:
    """The raw answers of this task are shown by hash: an effect number is withheld and the answer
    could carry one (the draft's always, and an image read, which lists the sender's own figures;
    a mapping answer on the counts path too)."""
    return _withheld(readout) and (task in ("draft", "image") or readout.counts is not None)


def _prefix(line: str) -> str:
    """The `[CODE] where` start of a problem line, which holds no number."""
    found = re.match(r"\[[A-Z0-9]+\] [^:]*", line)
    return found.group() if found else "(a line of feedback)"


def _digest(text: str) -> str:
    raw = text.encode("utf-8", "surrogatepass")
    return f"withheld: sha256 {hashlib.sha256(raw).hexdigest()}, {len(text)} characters"


def _attempts_json(readout: Readout) -> list[dict[str, Any]]:
    result = []
    for log in readout.logs:
        hide = _hidden(readout, log.task)
        shown = [
            {
                "number": a.number,
                "model": a.response.model,
                "usage": a.response.usage,
                "answer": _digest(a.response.text) if hide else a.response.text,
                "problems": [(_prefix if hide else str)(p.line()) for p in a.problems],
                "feedback_sent": [(_prefix if hide else str)(line) for line in a.feedback_sent],
            }
            for a in log.attempts
        ]
        result.append({"task": log.task, "subject": log.subject, "attempts": shown})
    return result


def _dropped_json(readout: Readout) -> list[dict[str, Any]]:
    withheld = _withheld(readout)
    result = []
    for item in readout.dropped:
        sentence = asdict(item.sentence)
        if withheld:  # a model can compute a number in its own words, in a cite too
            sentence["text"] = sentence["test"] = ""
            sentence["cites"] = [
                cite if cite in readout.ledger else NOT_AN_ID for cite in item.sentence.cites
            ]
        problems = [
            {"code": p.code, "where": p.where, "message": "" if withheld else p.message}
            for p in item.problems
        ]
        result.append({"sentence": sentence, "problems": problems})
    return result


def _referee_json(run: RefereeRun) -> dict[str, Any]:
    return {
        "experiment_id": run.experiment_id,
        "spec_sha256": run.spec.sha256,
        "verdict": run.verdict,
        "design_recommendation": run.design_recommendation,
        "blocking_rule_ids": list(run.blocking_rule_ids),
        "design_blocking_rule_ids": list(run.design_blocking_rule_ids),
        "findings": [
            {
                "review": found.review,
                "rule_id": found.rule_id,
                "severity": found.severity,
                "title": found.title,
                "why_it_matters": found.why_it_matters,
                "remediation": found.remediation,
            }
            for found in run.findings
        ],
        "summary_lines": list(run.summary_lines),
        "as_of_time": run.population.as_of_time,
    }


def _rate_json(rate: RateView) -> dict[str, Any]:
    return {"rate": rate.rate, "ci_low": rate.ci_low, "ci_high": rate.ci_high}


def _counts_json(counts: CountsRun, *, withheld: bool) -> dict[str, Any]:
    srm, diff = counts.srm, counts.difference
    return {
        "control": asdict(counts.control),
        "treatment": asdict(counts.treatment),
        "allocation": None if counts.allocation is None else list(counts.allocation),
        "sample_ratio": None
        if srm is None
        else {
            "observed": dict(srm.observed),
            "expected": dict(srm.expected),
            "chi_square": srm.chi_square,
            "degrees_of_freedom": srm.degrees_of_freedom,
            "p_value": srm.p_value,
            "method": srm.method,
            "flagged": srm.flagged,
        },
        "rates": None
        if withheld
        else {
            "control": _rate_json(counts.control_rate),
            "treatment": _rate_json(counts.treatment_rate),
        },
        "difference": None
        if withheld
        else {
            "difference": diff.difference,
            "ci_low": diff.ci_low,
            "ci_high": diff.ci_high,
            "z_statistic": diff.z_statistic,
            "p_value": diff.p_value,
            "confidence": diff.confidence,
        },
        "small_count_threshold": counts.small_count_threshold,
    }


def _gates_json(gates: Gates) -> dict[str, Any]:
    nothing_assessed = gates.verdict == "none"
    return {
        "verdict": gates.verdict,
        "design_recommendation": gates.design_recommendation,
        "effect_withheld": gates.effect_withheld,
        "randomised": None if nothing_assessed else gates.randomised,
        "primary_significant": None if nothing_assessed else gates.primary_significant,
        "causal_allowed": gates.causal_allowed,
        "ship_allowed": gates.ship_allowed,
        "allowed_actions": list(gates.allowed_actions),
        "ship_blockers": list(gates.ship_blockers),
        "causal_blockers": list(gates.causal_blockers),
        "caveats": list(gates.caveats),
        "significance": [
            {"arm": s.arm, "significant": s.significant, "row": s.row, "reason": s.reason}
            for s in gates.significance
        ],
    }


def render_json(readout: Readout) -> str:
    """Render readout.json: ASCII, no NaN, indent 2, a final newline. The keys, in this order, are
    report_version, analyst_iv_version, referee_version, status, replay_origin, inputs, mapping,
    referee, counts, gates, ledger, sentences, dropped, verification and attempts; `referee` is
    null for a per-arm summary and `counts` for a per-player run."""
    run, counts, gates = readout.run, readout.counts, readout.gates
    kept = readout.kept
    # V8 is the check that Referee's findings are printed, which a per-arm summary has none of.
    rules = [f"V{n}" for n in range(1, 10) if n != 8 or run is not None] if kept is not None else []
    report = {
        "report_version": REPORT_VERSION,
        "analyst_iv_version": readout.analyst_iv_version,
        "referee_version": readout.referee_version,
        "status": readout.status,
        "replay_origin": readout.replay_origin,
        "inputs": [
            {"file": i.file, "kind": i.kind, "bytes": i.bytes, "sha256": i.sha256}
            for i in readout.inputs
        ],
        "mapping": {
            "registered": [asdict(r) for r in readout.registered],
            "data_map": None if readout.data_map is None else asdict(readout.data_map),
            "assumptions": list(readout.assumptions),
            "questions": [asdict(q) for q in readout.questions],
        },
        "referee": None if run is None else _referee_json(run),
        "counts": None if counts is None else _counts_json(counts, withheld=_withheld(readout)),
        "gates": None if gates is None else _gates_json(gates),
        "ledger": readout.ledger.to_json(),
        "sentences": [asdict(s) for s in (kept.sentences if kept is not None else ())],
        "dropped": _dropped_json(readout),
        "verification": {
            "rules": rules,
            "problems_left": [],
            "blockers_missing": []
            if run is None
            else list(missing_blockers(render_markdown(readout), run)),
        },
        "attempts": _attempts_json(readout),
    }
    return json.dumps(report, indent=2, ensure_ascii=True, allow_nan=False) + "\n"


# ----------------------------------------------------------------------------- V8 and files


def missing_blockers(markdown: str, run: RefereeRun) -> tuple[str, ...]:
    """V8: return the ids of design or results blockers whose finding is not in the markdown.

    A finding is the line that `_verdict` writes for it, inside the verdict section. A sentence, a
    quote, the advice of another finding or a file named like a finding does not count: naming is
    not printing.
    """
    section = _VERDICT_SECTION.search(markdown)
    printed = {found.group(1) for found in _FINDING_LINE.finditer(section[1] if section else "")}
    blockers = (*run.blocking_rule_ids, *run.design_blocking_rule_ids)
    return tuple(rule_id for rule_id in blockers if rule_id not in printed)


def write_outputs(readout: Readout, out: str | Path, *, force: bool = False) -> tuple[str, ...]:
    """Write readout.md and readout.json into out; refuse to replace results without force.

    Both texts are made, and the folder is looked at, before anything is written, so a report
    that cannot be made leaves nothing, not even the folder. The two files are then written under
    temporary names, which needs permission to create new files in the folder, and renamed one
    after the other. A write that fails before the renames leaves no half-written file and the
    old results as they were. If the second rename fails (a full disk, a directory or an
    immutable file where readout.json goes) the first file is in place already: a new readout.md
    without a readout.json or, with force, beside the old readout.json. Nothing is rolled back (a
    rollback could fail too); the error names the file, and a run with force after the cause is
    mended replaces both. The folder may stay, empty, when it was made.

    Raises FileExistsError("{out} already holds results; use --force to replace them").
    Returns the names written.
    """
    folder = Path(out)
    if not force and any((folder / name).exists() for name in OUTPUT_NAMES):
        raise FileExistsError(f"{out} already holds results; use --force to replace them")
    texts = (render_markdown(readout), render_json(readout))
    folder.mkdir(parents=True, exist_ok=True)
    parts = [folder / f".{name}.part" for name in OUTPUT_NAMES]
    try:
        for part, text in zip(parts, texts, strict=True):
            part.write_text(text, encoding="utf-8")
        for part, name in zip(parts, OUTPUT_NAMES, strict=True):
            os.replace(part, folder / name)
    finally:
        for part in parts:
            part.unlink(missing_ok=True)
    return OUTPUT_NAMES
