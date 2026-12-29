"""The premise task: what the model is asked, which of its quotations are kept, and what each kept
quotation is read against.

The only model call before the draft, and none without a brief. The model returns five quotations
and never a judgement. Code keeps a quotation only when it is a verbatim snippet of one paragraph
of the brief (one that is not found is dropped and nothing is sent back for it, since asking again
would reward a model that invents a quote), and reads each kept quotation against the computed
figures: the size against the change, the direction word against its sign, a segment and an event
by the names the run holds, and another metric's direction against the change of the retention
metric.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Final

from analyst_iv.proposers import Proposer, Request

from analyst_iv_diagnose.fence import DATA_HANDLING, fence
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.quotes import MIN_QUOTE_CHARS, TEXT_SCHEMA, object_schema, quote_in
from analyst_iv_diagnose.repair import AnswerError, Attempt, AttemptLog, run_with_repairs

# What each field asks the model to quote; the fields and their order are the schema's.
_ASKS: Final[Mapping[str, str]] = {
    "size_quote": "the passage that gives the size of the change, with its figure and unit",
    "direction_quote": "the passage that says which way the metric moved",
    "segment_quote": (
        "the passage that names a segment (a platform, a country, a version) as where the change is"
    ),
    "cause_quote": (
        "the passage that names what caused the change, or a product change it points to"
    ),
    "other_metric_quote": "the passage that says how another metric moved",
}
PREMISE_FIELDS: Final[tuple[str, ...]] = tuple(_ASKS)
PREMISE_SCHEMA: Final[dict[str, Any]] = object_schema(dict.fromkeys(PREMISE_FIELDS, TEXT_SCHEMA))

_SYSTEM: Final[str] = "\n\n".join(
    [
        "You read one brief that a person wrote about a metric that moved. You return quotations "
        "from it and never judgements: you do not say whether the brief is right, how large the "
        "change was or why it happened.",
        "The brief is given in one data block, one line for each paragraph: its id, the word "
        "parsed, the text of the paragraph and, in brackets, its file and its place. A quotation "
        "is copied from the text of one paragraph without a change: no paraphrase, no joining of "
        "two paragraphs, no added word, and nothing of the id or the brackets. A quotation "
        f"shorter than {MIN_QUOTE_CHARS} characters is not used. A field that the brief does not "
        "speak to is the empty string.",
        "The five fields, each a string:\n"
        + "\n".join(f"- {name}: {ask}" for name, ask in _ASKS.items()),
        "Return one JSON object with exactly these five fields.",
        DATA_HANDLING,
    ]
)

NOT_STATED: Final[str] = "not_stated"
NOT_COMPUTABLE: Final[str] = "not_computable"
NO_EVENT: Final[str] = "none"

# The Direction row of the words list: what a brief says of the way a metric moved.
UP_WORDS: Final[frozenset[str]] = frozenset(
    "rose rise rises risen grew gained increased higher up above".split()
)
DOWN_WORDS: Final[frozenset[str]] = frozenset(
    "fell fall falls fallen dropped decreased declined lost lower down below".split()
)
_DIRECTION_WORDS: Final[frozenset[str]] = UP_WORDS | DOWN_WORDS
_WORDS: Final[re.Pattern[str]] = re.compile(r"[^\W_]+")
# A figure: digits with their thousands commas and decimals, that no letter or digit touches, and
# the unit that follows it (`%`, `percent`, `per cent`) when it has one.
_FIGURE: Final[re.Pattern[str]] = re.compile(
    r"(?<![\w.,])(?P<whole>\d{1,3}(?:,\d{3})+|\d+)(?:\.(?P<decimals>\d+))?"
    r"(?:\s*(?P<unit>%|per ?cent\b))?(?!\w)",
    re.IGNORECASE,
)


@dataclass(frozen=True, kw_only=True)
class PremiseQuotes:
    """The accepted quotations; a quote that is not found in one brief paragraph is ''."""

    size: str
    direction: str
    segment: str
    cause: str
    other_metric: str
    paragraph_of: dict[str, int]  # field -> the number of the brief paragraph that holds it


@dataclass(frozen=True, kw_only=True)
class Premise:
    """The quotations read against the run: the seven statements that become entries, and the
    segment that the brief names (a segment is not an entry: its figures are the split's)."""

    size_brief: str  # the figure of the size quote as written, or `not_stated`
    size_agrees: str  # "yes: ...", "no: ...", `not_stated` or `not_computable`
    direction_agrees: str  # "yes: ...", "no: ..." or `not_stated`
    cause_text: str  # the cause quote, or `not_stated`
    cause_event: str  # an event id or `none`
    other_metric_text: str  # the other metric's quote, or `not_stated`
    other_metric_agrees: str  # "yes: ...", "no: ..." or `not_computable`
    segment: str | None  # the one segment that the quote names, as the split writes it


def premise_request(brief: Ledger, *, metric: str) -> Request:
    """The request for the model's stage `mapping`: the headline metric and the brief's paragraphs,
    each in its own data block, and the schema."""
    text = (
        f"The headline metric:\n{fence('metric', metric)}\n\n"
        f"The brief:\n{fence('brief', brief.render())}\n\n"
        "Return only the JSON object."
    )
    return Request(
        stage="mapping",
        system=_SYSTEM,
        content=({"type": "text", "text": text},),
        schema=PREMISE_SCHEMA,
    )


def accept_quotes(answer: str, brief: tuple[Entry, ...]) -> PremiseQuotes:
    """Keep each quote found verbatim in one brief paragraph; raises repair.AnswerError.

    A quote is kept, stripped, when it holds at least MIN_QUOTE_CHARS characters and `quote_in`
    finds it in one entry; the first entry that holds it gives its paragraph number, counted from
    1 over the entries given. Any other quote is `''`, and that is no violation."""
    quoted = _parse(answer)
    kept: dict[str, str] = {}
    paragraph_of: dict[str, int] = {}
    for name in PREMISE_FIELDS:
        field, quote = name.removesuffix("_quote"), quoted[name].strip()
        number = _paragraph(quote, brief)
        kept[field] = quote if number else ""
        if number:
            paragraph_of[field] = number
    return PremiseQuotes(**kept, paragraph_of=paragraph_of)


def _parse(text: str) -> dict[str, str]:
    """The answer as an object of five strings; raises AnswerError listing every violation."""
    try:
        data = json.loads(text)
    except (ValueError, RecursionError) as error:
        # A number of over 4,300 digits is a ValueError and brackets nested too deep a
        # RecursionError: both are a bad answer, not a bug.
        raise AnswerError([f"the answer is not valid JSON ({error})"]) from error
    if not isinstance(data, dict):
        raise AnswerError(
            [f"the answer must be a JSON object with the keys {', '.join(PREMISE_FIELDS)}"]
        )
    violations = [f"unknown key {key!r}" for key in data if key not in PREMISE_FIELDS]
    violations += [f"missing key {key!r}" for key in PREMISE_FIELDS if key not in data]
    violations += [
        f"{key} must be a string"
        for key in PREMISE_FIELDS
        if key in data and not isinstance(data[key], str)
    ]
    if violations:
        raise AnswerError(violations)
    return data


def _paragraph(quote: str, brief: tuple[Entry, ...]) -> int:
    """The number of the first entry that holds the quote, or 0 when none does or it is short."""
    if len(quote) < MIN_QUOTE_CHARS:
        return 0
    return next((n for n, entry in enumerate(brief, start=1) if quote_in(entry.text, quote)), 0)


def run_premise(
    brief: Ledger,
    proposer: Proposer,
    *,
    metric: str,
    max_repairs: int,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> tuple[PremiseQuotes, AttemptLog]:
    """Call the model once (with repairs) and return the accepted quotes and the attempts."""
    entries = tuple(brief)
    result = run_with_repairs(
        premise_request(brief, metric=metric),
        proposer,
        parse=lambda text: accept_quotes(text, entries),
        check=lambda quotes: (),  # a quote that is not found is dropped, never sent back
        max_repairs=max_repairs,
        on_attempt=on_attempt,
    )
    return result.parsed, result.log


def read_premise(
    quotes: PremiseQuotes,
    *,
    metric: str,
    change_pct: str,
    change: str,
    segments: tuple[str, ...],
    events: tuple[tuple[str, str], ...],
    retention_metric: str | None,
    retention_change_pp: float | None,
) -> Premise:
    """Read the quotations against the computed headline, segments, events and retention.

    `change_pct` and `change` are the texts of the headline's entries, the signed percent change
    ('' when there is none: a rate has only its change in points) and the signed change; `metric`
    names the headline and is not read. `segments` are the segments of the splits (`platform=iOS`),
    `events` the (id, name) pairs of the log, and the retention metric is read only when both of
    its fields are given."""
    size_brief, size_agrees = _size(quotes.size, change_pct, change)
    way = _direction(quotes.direction)
    direction_agrees = (
        NOT_STATED if way is None else _verdict(way, _sign(Decimal(change)), "the computed change")
    )
    named = [event for event, name in events if quote_in(quotes.cause, name)]
    return Premise(
        size_brief=size_brief,
        size_agrees=size_agrees,
        direction_agrees=direction_agrees,
        cause_text=quotes.cause or NOT_STATED,
        cause_event=named[0] if len(named) == 1 else NO_EVENT,
        other_metric_text=quotes.other_metric or NOT_STATED,
        other_metric_agrees=_other_metric(
            quotes.other_metric, retention_metric, retention_change_pp
        ),
        segment=_segment(quotes.segment, segments),
    )


def _size(quote: str, change_pct: str, change: str) -> tuple[str, str]:
    """The first figure of the quote as written, and whether the computed change agrees with it.

    A figure with a unit of percent is read against `abs(change_pct)` and any other against
    `abs(change)`, both rounded half up to the decimals of the figure. A headline with no percent
    change has nothing to read a size against, and neither has a figure with more decimals than
    the entry holds (the entry is itself rounded)."""
    found = _FIGURE.search(quote)
    if found is None:
        return NOT_STATED, NOT_STATED
    decimals = found["decimals"] or ""
    unit = "%" if found["unit"] else ""
    figure = found["whole"] + (f".{decimals}" if decimals else "")
    computed = change_pct if unit else change
    if not change_pct or len(decimals) > len(computed.partition(".")[2]):
        return figure + unit, NOT_COMPUTABLE
    places = Decimal(1).scaleb(-len(decimals))
    shown = abs(Decimal(computed)).quantize(places, rounding=ROUND_HALF_UP)
    agrees = shown == Decimal(figure.replace(",", ""))
    verdict, verb = ("yes", "agree") if agrees else ("no", "differ")
    return (
        figure + unit,
        f"{verdict}: the brief's {figure}{unit} and the computed {computed}{unit} {verb} "
        "at the brief's rounding",
    )


def _direction(quote: str) -> str | None:
    """The first direction word of the quote, when every direction word of it points one way."""
    words = [word for word in _WORDS.findall(quote.casefold()) if word in _DIRECTION_WORDS]
    return words[0] if len({word in UP_WORDS for word in words}) == 1 else None


def _sign(value: Decimal | float) -> str:
    return "positive" if value > 0 else "negative" if value < 0 else "zero"


def _verdict(word: str, sign: str, what: str) -> str:
    """`yes` when the word points the way of the sign; both are written out."""
    words = {"positive": UP_WORDS, "negative": DOWN_WORDS}.get(sign, frozenset())
    return f"{'yes' if word in words else 'no'}: the brief says {word}; {what} is {sign}"


def _other_metric(quote: str, metric: str | None, change_pp: float | None) -> str:
    """The direction word of the quote against the retention change, when the quote names the
    retention metric and the change is given. The metric is named by its words before `of`
    (`D1 retention` for `D1 retention of installs`), which a quote with the whole name holds too."""
    if metric is None or change_pp is None:
        return NOT_COMPUTABLE
    way = _direction(quote)
    if way is None or not quote_in(quote, metric.partition(" of ")[0]):
        return NOT_COMPUTABLE
    return _verdict(way, _sign(change_pp), f"the computed change in {metric}")


def _segment(quote: str, segments: tuple[str, ...]) -> str | None:
    """The one segment whose value the quote holds as a whole word; None when none or several."""
    named = [seg for seg in segments if quote_in(quote, seg.partition("=")[2] or seg)]
    return named[0] if len(named) == 1 else None
