"""The model proposes how inputs map to Referee's spec and data contract; code decides.

What the spec says decides Referee's verdict: an allocation or a minimum detectable effect read off
the data removes a finding, and a stopping rule or the count of eligible players changes the design
review. So a claim is accepted only when a document says it: it cites ledger entries and quotes a
verbatim snippet of one of them, and a number must be written in its quote. A text value must be
words of the entry its quote is taken from, an enum value is refused when its quote names another
option of the same path, and the claim that assignment was random needs a quote that says so, in a
sentence that denies nothing. What code does not check is that a quote says what its value says (an
enum quote that names no option at all passes, and so does a number taken from the wrong sentence):
a person judges those from the quote that the report prints beside the value. `inferred` is
accepted for the five descriptive paths of the whitelist and refused everywhere else, as a question
and not as a repair, because asking the model again would only invite it to cite harder. Where it
is accepted the value is the model's own text, which the report prints, so it is one short line of
description: no number, no cause, no ship and no verdict in it, and for an id only the characters of
an id. Otherwise a sentence that the verifier refuses in a draft could be printed through it.

What the model can fix goes back to it as a problem; what only the analyst can answer (a value that
is missing, ambiguous, hedged, written only in a cell too short to quote or read only from a
picture, a metric Referee cannot read, a column the data lacks) stops the run as a question, and all
the questions come at once. Nothing is guessed. The text of a question is written by code: the note
that the model gives with a missing or ambiguous claim stays in its answer, which the JSON report
keeps, and is never printed as the question. A claim that is still refused after the repairs is
asked as its place and what to write in the brief, with an example (a column of the data as whom to
ask, and a value that Referee refuses in Referee's own message), and the sentences of the model
that its problem holds are not printed: the attempts of the JSON report keep them.

This module imports no Referee name: the bridge's `spec_violations` is passed in, and its lines
come back to the model as repairable problems. The verifier's check of words, for the inferred
values, is passed in the same way.
"""

from __future__ import annotations

import bisect
import itertools
import json
import re
import unicodedata
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from decimal import Decimal
from typing import Any, Literal

from analyst_iv.draft import MAX_CITES
from analyst_iv.fence import DATA_HANDLING, fence
from analyst_iv.fields import (
    AMOUNTS,
    DATA_EXPERIMENT_ID,
    DATA_EXPORTED_AT,
    DATA_OUTCOME_WINDOW_DAYS,
    FIELDS,
    STATED_RANDOMISED,
    FieldSpec,
    assemble,
    field_for,
    is_inferable,
    limits_broken,
    required_paths,
)
from analyst_iv.figures import (
    Figure,
    agrees,
    readings,
    scan,
    scan_dates,
    scanned_text,
    spelled_quantities,
)
from analyst_iv.ledger import Entry, Ledger, is_entry_id, place, sentences, short_label
from analyst_iv.problems import Problem, Question, QuestionKind, Registered
from analyst_iv.proposers import Proposer, Request
from analyst_iv.readers.csv import Table, dataset_text
from analyst_iv.repair import (
    DEFAULT_MAX_REPAIRS,
    AnswerError,
    Attempt,
    AttemptLog,
    run_with_repairs,
)
from analyst_iv.staging import ROLES, TABLES, DataClaim, DataMap, resolve

EvidenceKind = Literal["document", "inferred", "missing", "ambiguous"]
EVIDENCE_KINDS: tuple[EvidenceKind, ...] = ("document", "inferred", "missing", "ambiguous")
# What the verifier finds in a text that is no sentence: one line for each kind of word it refuses.
WordCheck = Callable[[str, Ledger], Sequence[str]]

MIN_QUOTE_CHARS = 8  # a shorter quote would match anywhere ("5%", "random")
# An inferred value is the model's own text and is printed as such: a short description. The
# longest value that a brief of the examples gives for one of the five paths has 67 characters.
MAX_INFERRED_CHARS = 140
MAX_ID_CHARS = 64
_ID_CHARS = re.compile(r"[A-Za-z0-9._-]+")
_BREAKS = ("Cc", "Zl", "Zp")  # the Unicode categories of a line break and of any control character
# What the claim `stated.randomised` needs: in the quote, a word of random within _NEAR words of a
# word of assigning; and in the sentence that the quote is cut from (the whole entry when the quote
# crosses the end of a sentence), none of the _DENIALS, so that cutting the quote short of a denial
# does not help. A denial is a negation (not, no, never, none, nobody, nothing, neither, nor,
# cannot, without, a word ending in n't), a statement that leaves it open (false, unknown, unclear,
# tbd, n/a), what makes the assignment less than random (non, quasi, pseudo, un), something meant
# for later (planned) and a random sample, which says who was exported and not how they were put in
# the arms. Each word counts as written in any case, with no ending folded in (noted is not not).
# A word of another form (except, unless, may be, will, failed, rejected) is not read. The ordinary
# names of an error rate (false positive, false negative, false discovery) are no denial, and a lone
# t that a letter or a digit touches (an instant of ISO 8601, 2026-05-01T00:00:00Z) is no n't.
_RANDOM = frozenset(
    {"random", "randomly", "randomised", "randomized", "randomisation", "randomization"}
)
_ASSIGNING = ("assign", "allocat", "bucket")  # the start of assigned, assignment, allocated, ...
_NEAR = 8
_DENIALS = (
    *("not", "no", "never", "none", "nobody", "nothing", "neither", "nor", "cannot", "without"),
    *("non", "quasi", "pseudo", "un", "planned", "sample", "samples", "sampled", "sampling"),
    *("false", "unknown", "unclear", "tbd"),
)
_HOLDS = "the sentence that the quote is cut from holds "  # a problem of the rule names its word
_RANDOMISED_RULE = (
    "claim it only with the value true and a quote that says players were assigned at random: a "
    f"word of random within {_NEAR} words of assigned, allocated or bucketed in the quote, and, in "
    f"the whole sentence that the quote is cut from, none of {', '.join(_DENIALS)}, n/a or a word "
    "ending in n't (a shorter quote does not help); otherwise report it as missing"
)
_UNSTATED = {
    "missing": (
        "no document states it, and Referee needs it: say it in a sentence of the brief, or ask "
        "the sender, and run again"
    ),
    "ambiguous": (
        "the documents state it unclearly or in two ways: say which value is registered, in one "
        "sentence of the brief, and run again"
    ),
}
_DAYS = 7  # the window Referee reads from an assignment unless the outcomes file closes it
_NO_TABLE = Question(
    kind="missing",
    path="data",
    text=(
        "No per-player table was given. Referee needs one; if only per-arm totals exist, a small "
        "table with one row per arm (the arm, its number of units, its number of successes) gives "
        "a readout without a Referee verdict instead."
    ),
)


def object_schema(properties: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """A schema for an object with exactly these properties, all of them required."""
    return {
        "type": "object",
        "properties": properties,
        "required": list(properties),
        "additionalProperties": False,
    }


TEXT_SCHEMA: dict[str, Any] = {"type": "string"}
MAP_SCHEMA: dict[str, Any] = object_schema(
    {
        "claims": {
            "type": "array",
            "items": object_schema(
                {
                    "path": TEXT_SCHEMA,
                    "kind": {"type": "string", "enum": list(EVIDENCE_KINDS)},
                    "value": TEXT_SCHEMA,
                    "cites": {"type": "array", "items": TEXT_SCHEMA},
                    "quote": TEXT_SCHEMA,
                    "note": TEXT_SCHEMA,
                }
            ),
        },
        "data": {
            "type": "array",
            "items": object_schema(
                {
                    "table": TEXT_SCHEMA,
                    "role": TEXT_SCHEMA,
                    "file": TEXT_SCHEMA,
                    "column": TEXT_SCHEMA,
                }
            ),
        },
    }
)


@dataclass(frozen=True, kw_only=True)
class Claim:
    path: str  # a path of fields.field_for, or a fields.NON_SPEC_PATHS entry
    kind: EvidenceKind
    value: str  # the value as the model read it, always a string; "" for missing and ambiguous
    cites: tuple[str, ...]  # ledger ids; at least one for "document"
    quote: str  # a snippet of a cited entry that writes the value; "" for the other kinds
    note: str  # required for missing and ambiguous: what is unclear, what to ask


@dataclass(frozen=True, kw_only=True)
class MapAnswer:
    claims: tuple[Claim, ...]
    data: tuple[DataClaim, ...]


@dataclass(frozen=True, kw_only=True)
class MapCheck:
    """The result of checking one answer against the ledger and the data tables."""

    problems: tuple[Problem, ...]  # repairable: go back to the model
    questions: tuple[Question, ...]  # not repairable: the analyst must answer; no spec is built
    spec: dict[str, Any] | None  # the assembled spec; None while a problem or question is open
    data_map: DataMap | None
    # Every accepted claim, the four that are not spec leaves too (randomisation, export time,
    # experiment id, outcome window), in the order the model made them.
    registered: tuple[Registered, ...]
    exported_at: str | None  # a UTC instant taken from a document, else None
    experiment_id: str | None  # taken from a document or from the data, else None
    randomisation_stated: bool  # a document claim of random assignment passed the checks


@dataclass(frozen=True, kw_only=True)
class MappingOutcome:
    check: MapCheck
    log: AttemptLog


# ---------------------------------------------------------------------------------------- quotes

_STRAIGHT = str.maketrans(
    {
        "\N{LEFT SINGLE QUOTATION MARK}": "'",
        "\N{RIGHT SINGLE QUOTATION MARK}": "'",
        "\N{LEFT DOUBLE QUOTATION MARK}": '"',
        "\N{RIGHT DOUBLE QUOTATION MARK}": '"',
        **dict.fromkeys(
            "\N{HYPHEN}\N{NON-BREAKING HYPHEN}\N{FIGURE DASH}\N{EN DASH}\N{EM DASH}"
            "\N{HORIZONTAL BAR}\N{MINUS SIGN}",
            "-",
        ),
    }
)
# Markdown emphasis and code marks. An underscore inside a name (revenue_usd_7d) is not emphasis.
_EMPHASIS = re.compile(r"[*`]+|(?<![0-9A-Za-z])_+|_+(?![0-9A-Za-z])")


def _normalise(text: str) -> str:
    plain = unicodedata.normalize("NFKC", text).translate(_STRAIGHT)
    plain = "".join(char for char in plain if unicodedata.category(char) != "Cf")
    return " ".join(_EMPHASIS.sub("", plain).casefold().split())


# The words of a normalised text: letters and digits, with an apostrophe inside a word kept
# (weren't); an underscore or a hyphen ends a word (two_sided, two-sided and non-random are two).
_WORDS = re.compile(r"[^\W_]+(?:'[^\W_]+)*")


def quote_in(haystack: str, quote: str) -> bool:
    """True when quote is a verbatim snippet of haystack after normalisation (NFKC, casefold,
    whitespace collapsed, Markdown emphasis and zero-width characters removed, curly quotes and
    dashes straightened) that begins and ends at word or number boundaries ("50" is not in "500"
    or in "50.5"). The minimum length of a quote is the caller's rule. Shared with the counts path
    (counts.py), so that the two paths cannot read a quote differently."""
    needle = _normalise(quote)
    if not needle:
        return False
    # No word character before or after it, and no digit and decimal point (50 is not in 50.5).
    pattern = r"(?<!\w)(?<![0-9][.,])" + re.escape(needle) + r"(?!\w)(?![.,][0-9])"
    return re.search(pattern, _normalise(haystack)) is not None


def sentences_holding(text: str, quote: str) -> list[str]:
    """The sentences of `text` that a quote is cut from; the whole text when the quote crosses the
    end of a sentence, so that no sentence holds it. A sentence shorter than the quote cannot hold
    it and is not searched: a long quote is normalised once and a long paragraph is not searched
    sentence by sentence for a quote of its own length. Shared with the counts path."""
    longest = len(_normalise(quote))
    held = [s for s in sentences(text) if len(_normalise(s)) >= longest and quote_in(s, quote)]
    return held or [text]


# ---------------------------------------------------------------------------------------- answer


def _is_text(value: Any) -> bool:
    return isinstance(value, str)


_CLAIM_KEYS: dict[str, Callable[[Any], bool]] = {
    "path": _is_text,
    "kind": lambda value: isinstance(value, str) and value in EVIDENCE_KINDS,
    "value": _is_text,
    "cites": lambda value: isinstance(value, list) and all(_is_text(cite) for cite in value),
    "quote": _is_text,
    "note": _is_text,
}
_DATA_KEYS: dict[str, Callable[[Any], bool]] = dict.fromkeys(
    ("table", "role", "file", "column"), _is_text
)
_MUST_BE = {
    "kind": f"one of {', '.join(EVIDENCE_KINDS)}",
    "cites": "a list of strings, each a ledger id such as E12",
}


def _faults(label: str, item: Any, keys: Mapping[str, Callable[[Any], bool]]) -> list[str]:
    """Every fault of one object of the answer: not an object, unknown keys, missing keys, values
    of the wrong type. A missing key is not also judged by the rule of its value."""
    if not isinstance(item, dict):
        return [f"{label}: must be an object with exactly these keys: {', '.join(keys)}"]
    found = [f"{label}: unknown key {key!r}" for key in item if key not in keys]
    found += [f"{label}: missing key {key!r}" for key in keys if key not in item]
    found += [
        f"{label}: {key} must be {_MUST_BE.get(key, 'a string')}"
        for key, valid in keys.items()
        if key in item and not valid(item[key])
    ]
    return found


def parse_map_answer(text: str) -> MapAnswer:
    """Parse the model's JSON strictly; raises repair.AnswerError listing every violation."""
    try:
        data = json.loads(text)
    except (ValueError, RecursionError) as error:
        # JSONDecodeError is a ValueError, and so is the refusal of a number of over 4,300 digits;
        # brackets nested too deep raise a RecursionError. All three are a bad answer, not a bug.
        raise AnswerError([f"the answer is not valid JSON ({error})"]) from error
    if not isinstance(data, dict):
        raise AnswerError(["the answer must be a JSON object with the keys 'claims' and 'data'"])
    violations = [f"unknown key {key!r}" for key in data if key not in ("claims", "data")]
    violations += [f"missing key {key!r}" for key in ("claims", "data") if key not in data]
    claims: list[Claim] = []
    links: list[DataClaim] = []
    for name, keys, label in (("claims", _CLAIM_KEYS, "claim"), ("data", _DATA_KEYS, "data claim")):
        items = data.get(name, [])
        if not isinstance(items, list):
            violations.append(f"{name}: must be a list")
            continue
        for number, item in enumerate(items, start=1):
            found = _faults(f"{label} {number}", item, keys)
            violations += found
            if found:
                continue
            if name == "claims":
                claims.append(Claim(**{**item, "cites": tuple(item["cites"])}))
            else:
                links.append(DataClaim(**item))
    if violations:
        raise AnswerError(violations)
    return MapAnswer(claims=tuple(claims), data=tuple(links))


# ---------------------------------------------------------------------------------------- prompt

_SYSTEM = (
    "You are Analyst's IV. You read the documents and the data of one A/B test and say how they "
    "map onto Referee's experiment spec and onto its data contract. Referee is the experiment "
    "review tool: what you register decides what it concludes. Code checks every claim: a claim "
    "that fails is sent back to you with the reason, and one that still fails becomes a question "
    "for the analyst.\n\n"
    "How to answer\n"
    'Return one JSON object, {"claims": [...], "data": [...]}.\n'
    "A claim has a path (one path of the table below), a kind, a value, cites, a quote and a "
    "note. The value is always a string.\n"
    "- document: a document states the value. cites lists the ledger ids of the entries that "
    "state it. quote is a snippet copied exactly from one of them, at least "
    f"{MIN_QUOTE_CHARS} characters, that begins and ends at a word or a number and writes the "
    "value. A number is written in digits in the quote, and the value is that number as a decimal "
    "or a fraction (0.05, 1/3), never a percent sign, a thousands separator or words, and never "
    "rounded: a document that says 5% is quoted as 5% and claimed as 0.05, and 20.0% is claimed "
    "as 0.2. A number of days that the document writes as a name (a 7-day window) is quoted so "
    "and claimed as 7. A number that the document hedges (about, at least, under, a range) is "
    "ambiguous, not document. A text value is copied from a cited entry, in "
    "its words (case, spaces, underscores and hyphens do not matter, so variant_b may stand "
    "under Variant B). The quote of an enum value names no other option of the path (underscores "
    "read as spaces, hyphens or nothing, and a word with one ending dropped, s, es, d, ed, ing "
    "or ly, as that word): quote only the words that state the value. A table cell of at most "
    f"{MIN_QUOTE_CHARS - 1} characters is too short to quote, so a value that only such a cell "
    "states is a question for the analyst; if a sentence of the same document states it, cite "
    "the sentence.\n"
    "- inferred: only for a path marked 'may be inferred', which is descriptive text. An inferred "
    f"value is one short line (at most {MAX_INFERRED_CHARS} characters) with no figure, no "
    "quantity in words and no causal, ship or verdict word; an id has only letters, digits and "
    f". _ - (at most {MAX_ID_CHARS} characters). Every other path is document-only, because it "
    "can change what Referee finds: say missing.\n"
    "- missing: no entry states it. ambiguous: an entry states it unclearly or in two ways. Both "
    "need a note that says what is unclear and what to ask the analyst. A value is never guessed "
    "or filled in with a typical one, and never taken from an entry marked [read-from-image]: a "
    "model read that from a picture, so report it as missing. The note is kept in the JSON file "
    "of the report and is not printed as the question: the analyst is asked in the report's own "
    "words.\n"
    "- stated.randomised: document, value true, only when an entry says that players were "
    f"assigned at random: the quote has a word of random within {_NEAR} words of assigned, "
    f"allocated or bucketed, and the whole sentence that the quote is cut from has none of these "
    f"words: {', '.join(_DENIALS)}, n/a, or a word ending in n't. Cutting the quote short of a "
    "denial does not help: a sentence that denies it, leaves it open, makes it less than random, "
    "plans it or is about a random sample is a problem.\n"
    "- data.exported_at_utc: document, the instant that the quote writes with its zone (Z, UTC or "
    "an offset such as +02:00) in any ISO 8601 form (2026-06-30 09:30 UTC, "
    "2026-06-30T09:30:00+00:00), claimed as the same instant in UTC, ending in Z "
    "(2026-06-30T09:30:00Z); a date alone, or a time with no zone, is ambiguous.\n"
    "- data.outcome_window_days: only when no column of the outcomes file closes the window "
    "(window_end_utc); Referee reads 7 days from the assignment otherwise.\n"
    "A data claim says that one column of one file plays one role of Referee's data contract "
    "(table: assignments, exposures or outcomes). Map every column of a dataset that plays a "
    "role, optional roles included: the exposures' arm_config_version and the outcomes' "
    "window_end_utc change what Referee reads. A role is claimed once and a table is read from "
    "one file. A metric of the spec is a role of the outcomes table, named by the metric's column "
    "or, without one, by its name. A role that no column plays is not claimed: the analyst is "
    "asked for it."
)


def _path_lines() -> list[str]:
    lines = []
    for row in FIELDS:
        what = f"one of {', '.join(row.options)}" if row.kind == "enum" else row.kind
        flags = [
            w for w, on in (("required", row.required), ("may be inferred", row.inferable)) if on
        ]
        shown = row.pattern.replace("[]", "[N]")
        lines.append(f"{shown}: {what}" + (f" ({', '.join(flags)})" if flags else ""))
    return lines


def _role_lines() -> list[str]:
    lines = []
    for table in dict.fromkeys(role.table for role in ROLES):
        lines.append(f"{table}:")
        for role in (r for r in ROLES if r.table == table):
            need = "required" if role.required else "optional"
            lines.append(
                f"  {role.column} ({need}): {role.ask.removeprefix('Ask the data owner for ')}"
            )
    return lines


def build_request(ledger: Ledger, tables: Mapping[str, Table]) -> Request:
    """Build the map request: fenced ledger (trust shown), dataset headers, the path table."""
    system = "\n\n".join(
        [
            _SYSTEM,
            "Claim paths (the closed table; N is the index of an item of a list, from 0). The "
            "lists guardrails and secondary_metrics may be empty: (required) on a row of a list "
            "means required of an item that exists, an item is claimed only when a document names "
            "it, and nothing is claimed for a list that no document names (the test then has "
            "none: do not report such an item as missing):\n" + "\n".join(_path_lines()),
            "Roles of the data contract, by table:\n" + "\n".join(_role_lines()),
            DATA_HANDLING,
        ]
    )
    closing = "Say how the documents and the data above map onto the paths and roles. "
    return Request(
        task="map",
        system=system,
        content=(
            {"type": "text", "text": fence("evidence ledger", ledger.render())},
            {
                "type": "text",
                "text": fence(
                    "datasets", dataset_text(tables) or "No per-player dataset was given."
                ),
            },
            {"type": "text", "text": closing + "Return only the JSON object."},
        ),
        schema=MAP_SCHEMA,
    )


# ---------------------------------------------------------------------------------------- checks

_DECIMAL = re.compile(r"-?[0-9]+(?:\.[0-9]+)?|[0-9]+/[0-9]*[1-9][0-9]*")  # 0.05, -2, 1/3
# A whole number has at most this many digits, so that int() of any registered one is safe: Python
# refuses a string of more than 4,300 digits, and no number of days or of players has ten.
MAX_WHOLE_DIGITS = 9
_WHOLE = re.compile(rf"-?[0-9]{{1,{MAX_WHOLE_DIGITS}}}")
_INSTANT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]+)?Z")
_DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_METRIC_KIND = re.compile(r"(?:primary_metric|guardrails\[[0-9]+\])\.kind")
_GUARDRAIL = re.compile(r"guardrails\[([0-9]+)\]")
# The item of a list that may be empty (the arms may not) that a path of the table belongs to.
_OPTIONAL_ITEM = re.compile(r"(?:guardrails|secondary_metrics)\[[0-9]+\](?=\.)")


def _problem(path: str, message: str) -> Problem:
    return Problem(code="MAP", where=path, message=message)


def _hedged(figures: Sequence[Figure]) -> bool:
    """True when there are figures and every one of them is hedged (about, at least, a range)."""
    return bool(figures) and all(figure.hedge for figure in figures)


# The claims that are a count of days. A sentence leaves a name of a time out of its figures (a
# 7-day window is no claim of 7), but a document that writes its window, its plan or its minimum so
# has stated the number of days, and one that writes it in another unit (3 weeks, a 7-week plan) has
# not: the word after the figure says which. The units are a closed list, each in the singular, the
# plural and the usual abbreviations; d, day and days are days.
_DAY_COUNTS = frozenset(
    {DATA_OUTCOME_WINDOW_DAYS, "design.planned_duration_days", "design.min_duration_days"}
)
_NAMED_TIME = re.compile(r"(?<![0-9])([0-9]+)-(?=(?:day|week|hour|month|year)\b)", re.IGNORECASE)
_OTHER_UNITS = {
    "seconds": "sec(?:ond)?s?",
    "minutes": "min(?:ute)?s?",
    "hours": "h|hrs?|hours?",
    "weeks": "wks?|weeks?",
    "fortnights": "fortnights?",
    "months": "mos?|months?",
    "quarters": "quarters?",
    "years": "yrs?|years?",
}
_UNIT_AFTER = re.compile(
    r"[\s\-]*(?:" + "|".join(f"(?P<{n}>{words})" for n, words in _OTHER_UNITS.items()) + r")(?!\w)",
    re.IGNORECASE,
)


def _is_the_number(figure: Figure, claimed: Figure, fraction: bool) -> bool:
    """True when the figure is the number that the claim names, as the document writes it: a percent
    is the percent over 100 (5% is 0.05) and any other figure is itself, whatever zeros either is
    written with (20.0% is 0.2 is 0.200). A rounded number is another number, except that a value
    written as a fraction (1/3) is also the figure that it rounds to at the digits the figure
    writes (33.3%, 33%, 0.333): a document writes a third at some rounding, and no decimal says it,
    since three arms of 0.333 add up to 0.999. A figure with a unit that is neither (points, basis
    points, money) is no such number."""
    places = {None: 0, "percent": 2}.get(figure.unit)
    if places is None:
        return False
    if Decimal(repr(figure.value)).scaleb(-places) == Decimal(repr(claimed.value)):
        return True
    return fraction and agrees(figure, replace(claimed, unit="fraction"))


def _counted_in(text: str, figures: Sequence[Figure]) -> str | None:
    """The unit of time other than days that every one of the figures is counted in (the word after
    the figure, which a hyphen may join to it), else None: a figure that is followed by days, or by
    no unit, leaves the count to be a count of days. `text` is what the figures were scanned from.
    """
    plain = scanned_text(text)
    found = [_UNIT_AFTER.match(plain, figure.end) for figure in figures]
    return found[0].lastgroup if found and all(found) else None


def _number(claim: Claim, row: FieldSpec, text: str) -> Problem | Question | None:
    """The value of a number claim is the number that its quote writes; a hedged figure is a
    question."""
    whole = row.kind == "int"
    shown = short_label(claim.value)  # a value of thousands of digits is not repeated
    if (_WHOLE if whole else _DECIMAL).fullmatch(claim.value) is None:
        how = (
            f"a whole number of at most {MAX_WHOLE_DIGITS} digits"
            if whole
            else "a decimal (0.05) or a fraction (1/3)"
        )
        return _problem(claim.path, f"the value {shown!r} must be {how}, with no percent sign")
    claimed = scan(claim.value)[0]
    days = row.pattern in _DAY_COUNTS

    def prepared(entry: str) -> str:
        """The text that is scanned: for a count of days, a name of a time (a 7-day window) is read
        as its figure and its word."""
        return _NAMED_TIME.sub(r"\1 ", scanned_text(entry)) if days else entry

    def read(entry: str) -> list[Figure]:
        """The figures of a text. An amount may be written with a currency sign or code ($1.90,
        1.90 USD): its digits are compared as the plain number."""
        return [
            replace(figure, unit=None)
            if figure.unit == "money" and row.pattern in AMOUNTS
            else figure
            for figure in scan(prepared(entry))
        ]

    def writing(entry: str) -> list[Figure]:
        return [
            figure for figure in read(entry) if _is_the_number(figure, claimed, "/" in claim.value)
        ]

    written = writing(claim.quote)
    if not written:
        if said := [figure.text for figure in read(claim.quote)]:
            what = (
                f"the quote says {_few(said)} and the value {shown} is not the same number: write "
                "the number the document writes (5% is 0.05, $1.90 is 1.9)"
            )
        else:
            what = f"the quote writes no number, so the value {shown} is not written in it"
        return _problem(claim.path, what)
    # A quote cut short may leave out what makes the entry's figure another number (a minus sign,
    # a currency sign that is no amount's, a unit), or the hedge: the whole entry is read as well.
    held = writing(text)
    if not held:
        return _problem(
            claim.path,
            "the entry writes the number differently from the quote (a sign or a unit that the "
            "quote leaves out): quote the figure whole",
        )
    if days:  # the quote may be cut before the unit, so the entry is read as well
        for entry, figures in ((claim.quote, written), (text, held)):
            if unit := _counted_in(prepared(entry), figures):
                example = _ask_for(claim.path).removeprefix(_SAY)
                return _problem(
                    claim.path,
                    f"the quote counts {unit}, not days: write the number of days in a sentence "
                    f"of the brief, for example{example}",
                )
    if _hedged(written) or _hedged(held):
        quoted = short_label(claim.quote)  # a long quote is cut: the full one is in the report
        what = f"the document hedges the number ({quoted!r}); ask for the exact value"
        return Question(kind="ambiguous", path=claim.path, text=what)
    return None


# A line that begins a heading ("## Design") or a table row ("| a | b |"), and a line that begins a
# list item, a quotation, a heading or a table row: a line break on either side of one ends a
# sentence, because the line is not a line of a sentence that wraps.
_BLOCK_LINE = re.compile(r"[ \t]*(?:#{1,6}[ \t]|\|)")
_BLOCK_START = re.compile(r"[ \t]*(?:[-*+>#|]|\d+[.)](?:\s|$))")
# n't whatever apostrophe stands between the n and the t (' ' ʼ ′ ´ and any other look-alike): a
# run of letters that ends in n, any characters that are no letters, a t that no letter or digit
# touches (an ISO instant, 2026-05-01T00:00:00Z, is no n't).
_N_T = re.compile(r"n([^a-z]+)(?<![a-z0-9])t(?![a-z0-9])")
_N_A = re.compile(r"(?<![a-z0-9])n/a(?![a-z0-9])")
# 'false' is a denial, except in the names of an error rate: a false positive, a false negative, a
# false discovery.
_ERROR_RATE = re.compile(r"(?<![^\W_])false[ -]+(?:(?:positive|negative)s?|discovery)(?![^\W_])")


def _unwrapped(text: str) -> str:
    """The text with every line break that only wraps a sentence made a space. A file that is
    wrapped at 80 columns breaks a sentence in two lines, and a denial can stand on the line above
    the quote. A line break ends a sentence after a line that ends in a colon or begins a heading
    or a table row, and before a line that begins a list item, a heading, a quotation or a table
    row; after a . ! ? or ; it ends one in any case. Linear in the length of the text."""
    lines = text.split("\n")
    parts = [lines[0]]
    for above, below in itertools.pairwise(lines):
        ends = above.endswith(":") or _BLOCK_LINE.match(above) or _BLOCK_START.match(below)
        parts += ["\n" if ends else " ", below]
    return "".join(parts)


def _denial(sentence: str) -> str | None:
    """The first of the _DENIALS that the sentence holds ("n't" for any word that ends in n't and
    "n/a" for that text), or None. The words are read as the quote check reads them, which takes a
    back tick for Markdown and removes it (no`t` is not); n't is read with each back tick made an
    apostrophe, which is how it is written (weren`t is weren't). A full-width or a Greek back tick
    is a back tick: the text is folded first."""
    folded = unicodedata.normalize("NFKC", sentence)
    plain = _normalise(folded)
    words = _WORDS.findall(_ERROR_RATE.sub(" ", plain))
    if (word := next((found for found in words if found in _DENIALS), None)) is not None:
        return word
    ticked = _normalise(folded.replace("`", "'"))
    if any(found[1].strip() for found in _N_T.finditer(ticked)):
        return "n't"
    return "n/a" if _N_A.search(plain) else None


def _within_reach(quote: str) -> bool:
    """True when a word of random stands within _NEAR words of a word of assigning in the quote."""
    words = _WORDS.findall(_normalise(quote))
    random = [at for at, word in enumerate(words) if word in _RANDOM]
    assigning = [at for at, word in enumerate(words) if word.startswith(_ASSIGNING)]
    for at in random:  # both lists are sorted, so the nearest word of assigning is found by bisect
        nearest = bisect.bisect_left(assigning, at - _NEAR)
        if nearest < len(assigning) and assigning[nearest] <= at + _NEAR:
            return True
    return False


def _randomisation(claim: Claim, text: str) -> Problem | None:
    """The claim that players were assigned at random: the quote has a word of random within reach
    of a word of assigning, and the sentence that the quote is cut from has no denial. It reads
    words, not meaning: the report prints the quote for a person."""
    if claim.value != "true":
        return _problem(claim.path, _RANDOMISED_RULE)
    unwrapped = _unwrapped(text)
    found = (_denial(sentence) for sentence in sentences_holding(unwrapped, claim.quote))
    if (denial := next((one for one in found if one is not None), None)) is not None:
        return _problem(claim.path, f"{_HOLDS}{denial!r}; {_RANDOMISED_RULE}")
    return None if _within_reach(claim.quote) else _problem(claim.path, _RANDOMISED_RULE)


# An instant of ISO 8601 that is written with its zone ends in Z or in an offset: a time with no
# zone is no instant of the export. A space may stand before UTC (made to end in Z) and before an
# offset of the form +02:00 or +0200, which is closed up; an offset after the word UTC (UTC+2) is
# neither UTC nor an offset of the form, so it makes no instant.
_ZONE = re.compile(r"(?:Z|[+-][0-9]{2}(?::?[0-9]{2})?)\Z")
_UTC_WORD = re.compile(r"(?<=[0-9])\s?UTC(?![0-9A-Za-z]|[+-][0-9])", re.IGNORECASE)
_SPACED_OFFSET = re.compile(r"(?<=[0-9])\s(?=[+-][0-9]{2}:?[0-9]{2}(?![0-9]))")
_EXPORT_INSTANT = (
    "Referee needs a UTC instant such as 2026-06-30T00:00:00Z: write the date and the time next to "
    "each other, with its zone (Z, UTC or an offset), in one sentence of the brief, and run again"
)
_EXPORT_UNSTATED = (
    f"the documents give no one instant (a date alone, a time with no zone or two times); "
    f"{_EXPORT_INSTANT}"
)
_EXPORT_RULE = (
    "the value must be an ISO 8601 UTC instant ending in Z (2026-06-30T00:00:00Z) and the same "
    "instant as the one that the quote writes with a zone (Z, UTC or an offset such as +02:00, "
    "which is converted to UTC); if the document gives a date alone or a time with no zone, "
    "report it as ambiguous"
)


def _written_instants(quote: str) -> set[datetime]:
    """The moments that a text writes as an ISO 8601 date and time with a zone: a space or a T, the
    seconds or not, then Z, UTC or an offset. Two instants are one when they are the same moment."""
    plain = _SPACED_OFFSET.sub("", _UTC_WORD.sub("Z", scanned_text(quote).upper()))
    return {
        stamp.moment
        for stamp in scan_dates(plain)
        if stamp.moment is not None and _ZONE.search(stamp.text)
    }


def _special(claim: Claim, text: str) -> Problem | Question | None:
    """The two claims that are not spec leaves and that code reads: that assignment was random (in
    the entry `text` that the quote is taken from), and when the export was taken, which is the
    instant that the quote writes in any ISO form that has a zone, claimed in UTC."""
    if claim.path == STATED_RANDOMISED:
        return _randomisation(claim, text)
    if claim.path != DATA_EXPORTED_AT:
        return None
    if _DATE.fullmatch(claim.value):
        return Question(
            kind="ambiguous",
            path=claim.path,
            text=f"the document gives a date without a time of day or a zone; {_EXPORT_INSTANT}",
        )
    wanted = next((s.moment for s in scan_dates(claim.value) if s.moment is not None), None)
    if _INSTANT.fullmatch(claim.value) is None or wanted not in _written_instants(claim.quote):
        return _problem(claim.path, _EXPORT_RULE)
    return None


# What a word of a quote may carry besides the word of an option that it names.
_ENDINGS = ("s", "es", "d", "ed", "ing", "ly", "'s")


def _forms(word: str) -> set[str]:
    """The words that a word of a quote may be a form of: itself, itself without one ending, and
    that with its final e put back (increasing: increase; sequentially: sequential; players:
    player). Only the quote's word is reduced, never an option's: both reduced would make weeks
    name weekly."""
    found = {word}
    for ending in _ENDINGS:
        if word.endswith(ending) and len(word) > len(ending):
            stem = word[: -len(ending)]
            found |= {stem, stem + "e"}
    return found


def _other_option(claim: Claim, row: FieldSpec) -> Problem | None:
    """A quote that names another option of the path than the value claimed contradicts the value,
    or leaves it open, so the model is told to quote only the words that state the value. An option
    is named when a run of words of the quote, from one to one more than the option has, joined
    without separators, is the option written without them (post_treatment, post treatment and
    posttreatment are one), the last word of the run read as a form of the option's word: with one
    ending dropped (s, es, d, ed, ing or ly) and, if the word needs it, its final e put back
    (players, increased, increasing, sequentially). A quote that names no option at all passes:
    telling that a document writes an option in other words needs a table of the words a document
    may use for each option, which is not built."""
    quoted = _WORDS.findall(_normalise(claim.quote))
    for option in row.options:
        if option == claim.value:
            continue
        words = _WORDS.findall(option)
        for size in range(1, len(words) + 2):
            for at in range(len(quoted) - size + 1):
                run = quoted[at : at + size]
                if any("".join(run[:-1]) + last == "".join(words) for last in _forms(run[-1])):
                    return _problem(
                        claim.path,
                        f"the quote names {option!r}, another option of this path than the value "
                        f"{claim.value!r}; quote only the words that state the value, or claim "
                        f"{option!r} if that is what the document says",
                    )
    return None


def _in_documents(claim: Claim, found: Entry) -> Problem | None:
    """A text value is a run of whole words of the entry that its quote is taken from, in any case
    and spacing, with underscores and hyphens read as spaces and spaces left out: the model copies
    a title, a name or a sentence and does not write one, so that no text of its own reaches the
    report as a registered value, and the data's `variant_b` can be written under the brief's
    `Variant B`. The words are compared whole: `ship` is not in `relationship`. The words of the
    entry are joined once and the value is compared with that text where a word starts and ends
    where the value ends, so the work is linear in the length of the entry and of the value, except
    that a value that repeats a long prefix of the entry costs more (under half a second at the
    limit of 400,000 characters); a value that has no word is in no entry."""
    wanted = "".join(_WORDS.findall(_normalise(claim.value)))
    words = _WORDS.findall(_normalise(found.text))
    joined = "".join(words)
    starts, ends, at = [], set(), 0
    for word in words:
        starts.append(at)
        at += len(word)
        ends.add(at)
    if wanted and wanted in joined:
        for start in starts:
            if start + len(wanted) in ends and joined.startswith(wanted, start):
                return None
    return _problem(
        claim.path,
        "the value must be words of the document that the quote is taken from, written there in "
        "any case and spacing, with an underscore or a hyphen as a space: copy it from the cited "
        "entry",
    )


def _brackets(label: str) -> str | None:
    """The text in the last balanced round brackets that end a label: the label of a table cell is
    `header (name of its row)`, and a row's name may hold brackets of its own."""
    if not label.endswith(")"):
        return None
    depth = 0
    for at in range(len(label) - 1, -1, -1):
        depth += (label[at] == ")") - (label[at] == "(")
        if depth == 0:
            return label[at + 1 : -1]
    return None


def _too_short(path: str, entries: Sequence[Entry]) -> Question:
    """Every cited entry is too short to hold a quote (a table cell, a heading) and no other entry
    holds it, so no quote can be right and the model is not sent back: the analyst is told which
    cells hold the value and asked to write it in a sentence. The example is the row's name, from
    the label of the first cited cell that has one, and that cell's text without the full stops
    that end it (`Alpha is 0.05.`); a cited cell with no row name gives none. The row's name is
    the text in the last brackets that end the label, so a header that itself ends in brackets
    over a row with no name gives its brackets as the row's name."""
    seen = "; ".join(
        (f"{entry.label!r}: " if entry.label else "") + f"{entry.text!r} ({entry.id})"
        for entry in entries
    )
    named = next(((row, entry) for entry in entries if (row := _brackets(entry.label))), None)
    example = f", for example '{named[0]} is {named[1].text.rstrip('.')}.'" if named else ""
    return Question(
        kind="missing",
        path=path,
        text=f"only a cell or a line too short to quote holds it ({seen}), and a value needs a "
        f"sentence of a document: write it in a sentence of the brief{example}, and run again",
    )


def _held_elsewhere(claim: Claim, ledger: Ledger) -> list[str]:
    """The ids of the entries long enough to quote, and no figure read from a picture, that hold
    the quote: a model that cited a cell for a value that a sentence states."""
    return [
        entry.id
        for entry in ledger
        if entry.trust != "read-from-image"
        and len(_normalise(entry.text)) >= MIN_QUOTE_CHARS
        and quote_in(entry.text, claim.quote)
    ]


def _document(claim: Claim, row: FieldSpec, ledger: Ledger) -> Problem | Question | Registered:
    cites = tuple(dict.fromkeys(claim.cites))  # an entry is cited once, however often it is listed
    if not cites:
        return _problem(
            claim.path, "a document claim needs at least one cite, a ledger id such as E3"
        )
    if len(cites) > MAX_CITES:  # the report prints what every cite points to
        return _problem(
            claim.path,
            f"this claim cites {len(cites)} entries; the limit is {MAX_CITES}: cite the ones that "
            "state the value",
        )
    if unknown := [cite for cite in cites if cite not in ledger]:
        return _problem(claim.path, f"{', '.join(map(repr, unknown))} is not in the ledger")
    entries = [entry for cite in cites if (entry := ledger.get(cite)) is not None]
    texts = [entry for entry in entries if entry.trust != "read-from-image"]
    if not texts:
        return Question(
            kind="image_only",
            path=claim.path,
            text=f"only a figure read from an image states it ({', '.join(cites)}), and a "
            "number that a model read from a picture is never used here: ask for a document",
        )
    if all(len(_normalise(entry.text)) < MIN_QUOTE_CHARS for entry in texts):
        if held := _held_elsewhere(claim, ledger):
            return _problem(
                claim.path,
                f"{', '.join(cites)} is too short to hold a quote, and the quote is a "
                f"snippet of {', '.join(held)}: cite the entry that writes the value",
            )
        return _too_short(claim.path, texts)
    if len(_normalise(claim.quote)) < MIN_QUOTE_CHARS:
        return _problem(claim.path, f"the quote must hold at least {MIN_QUOTE_CHARS} characters")
    found = next((entry for entry in texts if quote_in(entry.text, claim.quote)), None)
    if found is None:
        return _problem(
            claim.path,
            f"the quote is not a verbatim snippet of {', '.join(cites)}; copy it exactly, "
            "from a word or a number to a word or a number",
        )
    if row.kind == "enum" and claim.value not in row.options:
        return _problem(
            claim.path, f"{claim.value!r} is not an option; use {', '.join(row.options)}"
        )
    if row.kind == "bool" and claim.value.strip().casefold() not in ("true", "false"):
        return _problem(claim.path, "the value must be true or false")
    verdict = _special(claim, found.text)
    if verdict is None and row.kind in ("number", "int"):
        verdict = _number(claim, row, found.text)
    if verdict is None and row.kind == "enum":
        verdict = _other_option(claim, row)
    if verdict is None and row.kind == "text" and claim.path != DATA_EXPORTED_AT:
        verdict = _in_documents(claim, found)  # the instant of the export is read by `_special`
    if verdict is not None:
        return verdict
    return Registered(
        path=claim.path, value=claim.value, kind="document", cites=cites, quote=claim.quote
    )


def _few(words: Iterable[str]) -> str:
    """The first three of the words in quotes, each once and cut where a label is (a figure of
    thousands of digits is not repeated), and how many more there are."""
    distinct = list(dict.fromkeys(words))
    shown = ", ".join(f"'{short_label(word)}'" for word in distinct[:3])
    return shown + (f" and {len(distinct) - 3} more" if len(distinct) > 3 else "")


def _inferred(claim: Claim, ledger: Ledger, check_wording: WordCheck) -> Problem | Registered:
    """A value that the model took from the data and not from a document is printed under Mapping
    as its own text, so it is a short description that no sentence can hide in: one line of at most
    MAX_INFERRED_CHARS characters; for an id only ASCII letters, digits and . _ - (not empty, at
    most MAX_ID_CHARS of them); for every other path no figure as the check of a sentence reads one
    and no quantity in words, which only a document may state, with a quote; and none of the words
    that the verifier refuses in a text that has no cause, no ship and no verdict to say. The code
    that holds a verdict, a ship recommendation and an effect back from a draft would otherwise not
    read what the model puts here. What counts as a figure follows the notation: Team 4, Windows
    11, Q2 2026 and 20 May 2026 are refused, while a date or an instant written as 2026-05-20 or
    2026-05-20T00:00:00Z, a 95% interval and a number in words that is no quantity (one, two)
    pass."""
    value = claim.value
    is_id = claim.path == "id"
    limit = MAX_ID_CHARS if is_id else MAX_INFERRED_CHARS
    faults = []
    if len(value) > limit:
        faults.append(f"is {len(value)} characters long and the limit is {limit}")
    if any(unicodedata.category(char) in _BREAKS for char in value):
        faults.append("holds a line break or another control character")
    if is_id:
        if _ID_CHARS.fullmatch(value) is None:
            faults.append("holds a character other than a letter, a digit, . _ or -")
    else:
        figures = [f.text for blank in readings(value) for f in scan(value, blank)]
        quantities = [q for blank in readings(value) for q in spelled_quantities(value, blank)]
        if figures:
            faults.append(f"holds a number ({_few(figures)})")
        if quantities:
            faults.append(f"holds a quantity in words ({_few(quantities)})")
    faults += [f"holds {line}" for line in check_wording(value, ledger)]
    if faults:
        # An id has digits, so what is said of it is what an id may hold, and not "no number".
        what = (
            f"an inferred id has only letters, digits and . _ - (at most {MAX_ID_CHARS} "
            "characters) and no causal, ship or verdict word"
            if is_id
            else "an inferred value is one line of descriptive text with no number and no "
            f"causal, ship or verdict wording, and at most {MAX_INFERRED_CHARS} characters"
        )
        return _problem(
            claim.path,
            f"{what}; this one {'; '.join(faults)}. If a document states it, claim it as a "
            "document claim with a quote",
        )
    return Registered(path=claim.path, value=value, kind="inferred", cites=(), quote="")


def _judge(
    claim: Claim, ledger: Ledger, *, repeated: bool, check_wording: WordCheck
) -> Problem | Question | Registered | None:
    """What one claim comes to: a problem to repair, a question, a value to register, or nothing
    (the documents do not say something that Referee has a default for)."""
    row = field_for(claim.path)
    if row is None:
        return _problem(claim.path, f"{claim.path!r} is not in the table of claim paths")
    if repeated:
        return _problem(claim.path, "this path is claimed more than once; claim each path once")
    if claim.kind in ("missing", "ambiguous"):
        if not claim.note.strip():
            what = f"a {claim.kind} claim needs a note: say what is unclear and what to ask"
            return _problem(claim.path, what)
        if claim.kind == "missing" and not row.required:
            return None
        kind: QuestionKind = "missing" if claim.kind == "missing" else "ambiguous"
        at_export = kind == "ambiguous" and claim.path == DATA_EXPORTED_AT
        text = _EXPORT_UNSTATED if at_export else _UNSTATED[kind]
        return Question(kind=kind, path=claim.path, text=text)
    if claim.kind == "inferred":
        if is_inferable(claim.path):
            return _inferred(claim, ledger, check_wording)
        return Question(
            kind="inferred",
            path=claim.path,
            text=f"{claim.path} was inferred from the data, and only a document may give it, "
            "because it can change what Referee finds: ask what a document states",
        )
    return _document(claim, row, ledger)


def _metrics(values: Mapping[str, str]) -> list[str]:
    """The outcomes columns the spec reads: each metric's column (else its name), the covariate."""
    guardrails = sorted({int(m[1]) for path in values if (m := _GUARDRAIL.match(path))})
    owners = ["primary_metric", *(f"guardrails[{item}]" for item in guardrails)]
    found = [values.get(f"{owner}.column") or values.get(f"{owner}.name") for owner in owners]
    found.append(values.get("design.pre_period_covariate"))
    return [name for name in found if name]


def _stops(values: Mapping[str, str], answer: MapAnswer, touched: set[str]) -> list[Question]:
    """What Referee cannot read, however well the documents state it: a ratio metric and
    an outcome window that the outcomes file does not close and that is not the 7 days Referee
    reads. `touched` holds the paths that already have a problem or a question."""
    found = [
        Question(
            kind="missing",
            path=path,
            text="the metric is a ratio, which Referee does not review (the delta method is not "
            "built): ask the data owner for a per-player metric",
        )
        for path, value in values.items()
        if _METRIC_KIND.fullmatch(path) and value == "ratio"
    ]
    if any(c.table == "outcomes" and c.role == "window_end_utc" for c in answer.data):
        return found
    days = values.get(DATA_OUTCOME_WINDOW_DAYS)
    if days is None and DATA_OUTCOME_WINDOW_DAYS not in touched:
        found.append(
            Question(
                kind="omitted",
                path=DATA_OUTCOME_WINDOW_DAYS,
                text="what outcome window does the metric use? Referee reads 7 days from the "
                "assignment unless the outcomes file has a window_end_utc column: ask the data "
                "owner for that column, or a document for the window",
            )
        )
    elif days is not None and int(days) != _DAYS:
        found.append(
            Question(
                kind="missing",
                path=DATA_OUTCOME_WINDOW_DAYS,
                text=f"the document gives a window of {days} days, which Referee cannot represent: "
                "it reads 7 days from the assignment unless the outcomes file has a window_end_utc "
                "column; ask the data owner for that column",
            )
        )
    return found


def _item_of(path: str) -> str | None:
    """`guardrails[0]` for a path of that item, and None for any other path, a path of an item of
    the arms included."""
    found = _OPTIONAL_ITEM.match(path)
    return found[0] if found is not None and field_for(path) is not None else None


def _absent_items(claims: Sequence[Claim]) -> set[str]:
    """The items of the lists that may be empty (guardrails, secondary metrics) that the answer says
    no document names: every claim about the item is `missing`. A test whose brief names no
    guardrail has none, so there is no item and nothing to ask; an item that a claim of any other
    kind speaks for exists, and keeps its questions."""
    kinds: dict[str, set[str]] = {}
    for claim in claims:
        if (item := _item_of(claim.path)) is not None:
            kinds.setdefault(item, set()).add(claim.kind)
    return {item for item, found in kinds.items() if found == {"missing"}}


def _spec_problem(line: str) -> Problem:
    """Referee writes a violation as 'path: what is wrong'."""
    where, colon, rest = line.partition(": ")
    return Problem(code="SPEC", where=where if colon else "spec", message=rest if colon else line)


def check_map(
    answer: MapAnswer,
    ledger: Ledger,
    tables: Mapping[str, Table],
    *,
    validate_spec: Callable[[Mapping[str, Any]], Sequence[str]],
    check_wording: WordCheck,
) -> MapCheck:
    """Apply the evidence rules and, if none is open, assemble the spec."""
    problems: list[Problem] = []
    questions: list[Question] = []
    registered: list[Registered] = []
    values: dict[str, str] = {}  # path -> value, for the claims that were accepted
    claimed: set[str] = set()  # every path with a claim, accepted or not
    absent = _absent_items(answer.claims)
    for claim in answer.claims:
        if _item_of(claim.path) in absent:
            continue
        outcome = _judge(claim, ledger, repeated=claim.path in claimed, check_wording=check_wording)
        if field_for(claim.path) is not None:
            claimed.add(claim.path)
        if isinstance(outcome, Registered):
            registered.append(outcome)
            values[claim.path] = claim.value
        elif isinstance(outcome, Problem):
            problems.append(outcome)
        elif isinstance(outcome, Question):
            questions.append(outcome)
    for path in required_paths(values):
        if path not in claimed:
            text = (
                f"no claim was made for {path}, which Referee needs: say what the documents "
                "state for it, or that they do not"
            )
            questions.append(Question(kind="omitted", path=path, text=text))
    # What the claims say that Referee's design review cannot work with is the model's to re-read.
    problems += [
        _problem(
            path,
            f"the value {short_label(values[path])} must be {limit}: Referee's design review "
            "cannot work with a value beyond it; use the number that the document states",
        )
        for path, limit in limits_broken(values).items()
    ]
    touched = {p.where for p in problems} | {q.path for q in questions}
    questions += _stops(values, answer, touched)
    # Only a complete spec is Referee's to judge; what it refuses goes back to the model.
    spec = None if problems or questions else assemble(values)
    if spec is not None:
        problems += [_spec_problem(line) for line in validate_spec(spec)]
    named = values.get(DATA_EXPERIMENT_ID)
    stated = next((r.value for r in registered if r.path == "id" and r.kind == "document"), None)
    found = resolve(
        answer.data,
        tables,
        metrics=_metrics(values),
        spec_id=values.get("id", ""),
        experiment_id=named,
        stated_id=stated,
    )
    problems += found.problems
    questions += found.questions
    if not tables:
        questions.append(_NO_TABLE)
    data_map = found.data_map
    return MapCheck(
        problems=tuple(problems),
        questions=tuple(questions),
        spec=None if problems or questions else spec,
        data_map=data_map,
        registered=tuple(registered),
        exported_at=values.get(DATA_EXPORTED_AT),
        experiment_id=named or (data_map.experiment_id if data_map else None),
        randomisation_stated=STATED_RANDOMISED in values,
    )


# ------------------------------------------------------------- what the analyst reads of a problem

_SAY = "Say it in one sentence of the brief, for example"
_ASK_GENERIC = f"{_SAY} Alpha is 0.05."
# The paths that a sender mends by wording: what to write, with a sentence like those of the clean
# example brief. Every other path gets the generic ask: an example for each of the 52 paths would
# be prose in code for a fault that the sender cannot mend.
_ASK_BY_FIELD = {
    STATED_RANDOMISED: f"{_SAY} Players were randomly assigned to the arms. The sentence must hold "
    f"none of {', '.join(_DENIALS)}, n/a or a word ending in n't.",
    "arms[].name": "Write each arm name in the brief as the data writes it, for example control "
    "and variant_b.",
    # A split written 50/50 is read on the counts path only: here a share is written with a percent
    # sign, which is what the sender is asked to write.
    "arms[].allocation": "Give each arm's share with a percent sign in one sentence of the brief, "
    "for example Control gets 50% and variant_b gets 50%.",
    "primary_metric.baseline": f"{_SAY} Baseline conversion is 5%.",
    "hypothesis.direction": f"{_SAY} Direction: increase.",
    "design.sided": f"{_SAY} A two_sided test.",
    "design.planned_duration_days": f"{_SAY} Planned duration 21 days.",
    "design.min_duration_days": f"{_SAY} Minimum duration 14 days.",
    "design.mde_relative": f"{_SAY} Minimum detectable effect 20% relative.",
    "design.power": f"{_SAY} Power 80%.",
    DATA_OUTCOME_WINDOW_DAYS: f"{_SAY} A purchase counts when it happens in the 7 days after "
    "assignment.",
    "population.daily_eligible_units": f"{_SAY} 40,000 eligible players arrive each day.",
    DATA_EXPORTED_AT: "Write the date and the time next to each other, with the zone (Z, UTC or an "
    "offset), in one sentence of the brief, for example The export was taken at "
    "2026-06-30T00:00:00Z.",
    "population.randomization_unit": f"{_SAY} Players are randomised as players.",
    "population.analysis_unit": f"{_SAY} Players are analysed as players.",
    "procedure.stopping_rule": f"{_SAY} Procedure: fixed_horizon stopping rule.",
    "population.exposure_timing": f"{_SAY} Exposure is shown before the treatment (pre_treatment).",
}
_ASK_DATA = "Ask the data owner which column of which file plays this role of the data contract."
_SHOWN_CHARS = 60  # the longest span in quotes that a message shows
_HIDDEN = "(text of {n} characters, not shown; it is in readout.json)"
# A span in quotes, as repr writes it: it opens at a quote that no letter or digit stands before
# (the apostrophe of arm's opens none), runs to the next quote of the same kind that no backslash
# escapes and, in a message that was cut short, to its end.
_SPAN = re.compile(r"(?<!\w)([\'\"])((?:\\.|(?!\1).)*)(\1|$)", re.DOTALL)
_ENTRY_ID = re.compile(r"(?<!\w)E[1-9][0-9]*(?!\w)")
# An identifier of the claim paths, the data and Referee's own words (variant_b, purchases_7d,
# design.alpha, 24310, 50%, a1.b2): ASCII letters and digits with at most two of these marks, so
# that at most three words are glued into one token.
_IDENTIFIER = re.compile(r"[A-Za-z0-9]*(?:[_.\-/%+,:\[\]][A-Za-z0-9]*){0,2}")


def scrubbed(message: str, ledger: Ledger) -> str:
    """A message of a problem as the analyst reads it, for a message that mixes the words of code
    with a model's. A span in quotes is printed as it is when it is an identifier (letters and
    digits with at most two of _ . - / % + , : [ ] in it), or a text, a label or a heading of at
    most 60 characters that an entry of the ledger holds, in the sender's own characters (a
    heading to rename, an arm name, a cell); any other is replaced by its length, so that a
    sentence that a model wrote cannot reach a report through a message that quotes it, however
    its words are glued into one token. The text is in the JSON report. A ledger id, quoted or
    not, is printed as the file and place of its entry; that comes after the spans are read,
    because a place quotes the sender's header."""
    held: str | None = None

    def span(found: re.Match[str]) -> str:
        nonlocal held
        content = found[2]
        if is_entry_id(content) and (entry := ledger.get(content)) is not None:
            return place(entry)
        if len(content) <= _SHOWN_CHARS:
            if _IDENTIFIER.fullmatch(content):
                return found[0]
            if held is None:  # everything the sender wrote, one text, label and place at a time
                held = "\n".join(
                    _normalise(part) for e in ledger for part in (e.text, e.label, e.location)
                )
            if _normalise(content) in held:
                return found[0]
        return _HIDDEN.format(n=len(content))

    def ids(text: str) -> str:
        return _ENTRY_ID.sub(
            lambda found: place(entry) if (entry := ledger.get(found[0])) else found[0], text
        )

    parts, last = [], 0
    for found in _SPAN.finditer(message):
        parts += [ids(message[last : found.start()]), span(found)]
        last = found.end()
    return "".join([*parts, ids(message[last:])])


def _shown_place(where: str) -> str:
    """The place of a problem as the analyst reads it: a path of the table of claim paths, or a
    table of the data contract with, or without, one of its roles. Any other place is a claim's
    own text, and prints as `a claim`."""
    if field_for(where) is not None:
        return where
    if where.startswith("data."):
        table, _, role = where.removeprefix("data.").partition(".")
        if table in TABLES and (
            not role or any((r.table, r.column) == (table, role) for r in ROLES)
        ):
            return where
    return "a claim"


def _ask_for(where: str) -> str:
    """What the sender is asked to write, or to get from the data owner, for a place."""
    if (row := field_for(where)) is not None:
        return _ASK_BY_FIELD.get(row.pattern, _ASK_GENERIC)
    if not where.startswith("data."):
        return _ASK_GENERIC
    table, _, role = where.removeprefix("data.").partition(".")
    return next((r.ask for r in ROLES if (r.table, r.column) == (table, role)), _ASK_DATA)


def _unresolved(problem: Problem, ledger: Ledger) -> Question:
    """The question that a problem left after the repairs becomes, written for the analyst. A
    problem of the evidence rules or of the data mapping says what is wrong in words for the model
    and for the sender mixed, with the model's own strings in them, so it is not printed: its place
    and what to write or whom to ask are, and the full problem is in the attempts of the JSON
    report. What Referee says of a spec is its own text, and is printed with its spans scrubbed."""
    if problem.code == "SPEC":
        text = scrubbed(problem.message, ledger)
    else:
        text = _ask_for(problem.where)
        if problem.message.startswith(_HOLDS):  # the denial of the rule is one of ours: name it
            denial = problem.message.removeprefix(_HOLDS).partition(";")[0].strip("'\"")
            if denial in (*_DENIALS, "n't", "n/a"):
                text = f"The sentence holds {denial!r}. {text}"
    return Question(kind="unresolved", path=_shown_place(problem.where), text=text)


def run_mapping(
    ledger: Ledger,
    tables: Mapping[str, Table],
    proposer: Proposer,
    *,
    validate_spec: Callable[[Mapping[str, Any]], Sequence[str]],
    check_wording: WordCheck,
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> MappingOutcome:
    """Run the map task through the repair loop; problems left at the end become questions."""
    checks: list[MapCheck] = []

    def check(answer: MapAnswer) -> tuple[Problem, ...]:
        checks.append(
            check_map(
                answer, ledger, tables, validate_spec=validate_spec, check_wording=check_wording
            )
        )
        return checks[-1].problems

    result = run_with_repairs(
        build_request(ledger, tables),
        proposer,
        parse=parse_map_answer,
        check=check,
        max_repairs=max_repairs,
        on_attempt=on_attempt,
    )
    left = tuple(_unresolved(problem, ledger) for problem in result.problems)
    final = replace(checks[-1], problems=(), questions=(*checks[-1].questions, *left))
    return MappingOutcome(check=final, log=result.log)
