"""The run header: closed keys, each once; a missing needed key is a Question (exit 5)."""

from __future__ import annotations

import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import date
from typing import Any, Final, Literal

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.ledger import Fact
from analyst_iv_diagnose.periods import (
    Basis,
    DateRange,
    PeriodError,
    parse_day,
    parse_instant,
    parse_period,
)
from analyst_iv_diagnose.problems import Question
from analyst_iv_diagnose.readers.text import clean_text

Aggregation = Literal["sum", "mean", "as_given"]
HeadlineKind = Literal["additive", "ratio", "funnel", "retention"]

HEADER_KEYS: Final[tuple[str, ...]] = (
    "metric",
    "headline",
    "definition",
    "current",
    "base",
    "basis",
    "aggregation",
    "as_of",
    "data_through",
    "time_zone",
    "funnel_steps",
    "retention.metric",
    "retention.kind",
    "retention.return_event",
    "retention.anchor_event",
    "retention.denominator",
    "retention.window_model",
    "retention.lag_days",
    "retention.ages",
    "players.active",
    "players.first_seen",
)


@dataclass(frozen=True, kw_only=True)
class RetentionSpec:
    """The `retention.*` keys: what a retained player is."""

    metric: str
    kind: str  # "on" | "on_or_after" | "bracket a-b"
    return_event: str
    anchor_event: str
    denominator: Literal["all_installs", "opened", "first_event"]
    window_model: Literal["calendar", "24h"]
    lag_days: int  # 0 when the key is absent
    ages: tuple[int, ...]  # (1, 7, 30) when the key is absent; the first is the headline age


@dataclass(frozen=True, kw_only=True)
class PlayersSpec:
    """The `players.*` keys: what active and first_seen mean."""

    active: str
    first_seen: str


@dataclass(frozen=True, kw_only=True)
class Header:
    """Everything the run must know before it reads a table."""

    metric: str
    headline: Literal["breakdown", "retention"]
    definition: str
    current: DateRange
    base: DateRange
    basis: Basis
    aggregation: Aggregation | None  # needed for an additive breakdown
    as_of: date
    data_through: str | None  # ISO timestamp text in `time_zone`
    time_zone: str  # a label: nothing is converted
    funnel_steps: tuple[str, ...]
    retention: RetentionSpec | None  # None without any `retention.*` key
    players: PlayersSpec | None  # None without any `players.*` key
    source: str  # where it came from, printed in the Mapping block


@dataclass(frozen=True, kw_only=True)
class HeaderRead:
    """What reading the header text gave: a header, or the questions that stop the run."""

    header: Header | None  # None when any question remains
    questions: tuple[Question, ...]  # one per gap, kind "missing" or "ambiguous"
    facts: tuple[Fact, ...]  # one parsed fact per header line, located by the file's own line


@dataclass(frozen=True)
class _Rule:
    """What one key holds: the words that say so, how its text is read (a ValueError refuses it)
    and what to ask for when it is missing (empty for a key that is never asked for)."""

    allowed: str
    read: Callable[[str], Any]
    what: str = ""


def _text(value: str) -> str:
    return value


def _choice(*words: str, what: str = "") -> _Rule:
    def read(value: str) -> str:
        if value not in words:
            raise ValueError(value)
        return value

    return _Rule(f"{', '.join(words[:-1])} or {words[-1]}", read, what)


def _number(value: str) -> int:
    if not re.fullmatch(r"[0-9]{1,4}", value):
        raise ValueError(value)
    return int(value)


def _ages(value: str) -> tuple[int, ...]:
    ages = tuple(_number(part.strip()) for part in value.split(","))
    if len(set(ages)) != len(ages):
        raise ValueError(value)
    return ages


def _kind(value: str) -> str:
    found = re.fullmatch(r"on|on_or_after|bracket ([0-9]{1,4})-([0-9]{1,4})", value)
    if found is None or (found[1] and int(found[1]) > int(found[2])):
        raise ValueError(value)
    return value


def _steps(value: str) -> tuple[str, ...]:
    steps = tuple(step.strip() for step in value.split(">"))
    if not all(steps):
        raise ValueError(value)
    return steps


def _data_through(value: str) -> str:
    parse_instant(value)
    return value.replace("T", " ")


_PERIOD_WORDS = (
    "an ISO range such as 2026-11-23..2026-11-29, one ISO date, or an ISO week such as 2026-W48"
)
_LINE_TEXT = "one line of text"

_RULES: Final[dict[str, _Rule]] = {
    "metric": _Rule(_LINE_TEXT, _text, "the name of the headline metric"),
    "headline": _choice("breakdown", "retention"),
    "definition": _Rule(_LINE_TEXT, _text, "what is counted, per what, and which events"),
    "current": _Rule(_PERIOD_WORDS, parse_period, "the current window"),
    "base": _Rule(_PERIOD_WORDS, parse_period, "the window to compare it with"),
    "basis": _choice("week_over_week", "day_vs_week_earlier", what="how the windows compare"),
    "aggregation": _choice("sum", "mean", "as_given"),
    "as_of": _Rule("an ISO date such as 2026-12-01", parse_day, "the date of the export"),
    "data_through": _Rule("an ISO timestamp such as 2026-11-29 14:00", _data_through),
    "time_zone": _Rule(
        "UTC or an IANA name such as Europe/Berlin", _text, "the time zone of every date"
    ),
    "funnel_steps": _Rule("step names separated by >", _steps),
    "retention.metric": _Rule(_LINE_TEXT, _text, "the name of the retention metric"),
    "retention.kind": _Rule(
        "on, on_or_after or bracket a-b with a and b whole numbers, a not above b",
        _kind,
        "which ages count as retained",
    ),
    "retention.return_event": _Rule(_LINE_TEXT, _text, "the event that makes an install retained"),
    "retention.anchor_event": _Rule(_LINE_TEXT, _text, "the event that starts a cohort"),
    "retention.denominator": _choice(
        "all_installs", "opened", "first_event", what="who is in a cohort"
    ),
    "retention.window_model": _choice("calendar", "24h", what="how an age is counted in days"),
    "retention.lag_days": _Rule("a whole number of days, up to four digits", _number),
    "retention.ages": _Rule("whole numbers separated by commas, each once, such as 1,7,30", _ages),
    "players.active": _Rule(_LINE_TEXT, _text, "what active means"),
    "players.first_seen": _Rule(_LINE_TEXT, _text, "what first_seen means"),
}
_DEFAULT_AGES: Final = (1, 7, 30)
_WINDOW_KEYS: Final = ("current", "base")

# A line is its text and the line end that follows it: CR LF, a lone CR or LF, or the end of the
# text. The text is cut at these three and at no other character, such as a form feed.
_LINES = re.compile(r"([^\r\n]*)(?:\r\n|\r|\n|\Z)")
_KEY_LINE = re.compile(r"([A-Za-z][A-Za-z0-9_.]*):\s*(.*)")


def read_header(text: str, *, source: str, flags: Mapping[str, str]) -> HeaderRead:
    """Read `key: value` lines; flags holds `current` and `base`; InputError for a refusal.

    A line that is not a `key: value` line is skipped; one whose key is not a header key, a key
    that is given twice and a value outside its set are refused at their line, the first of them
    in the file. A key with no value is a key that is not given. What the header leaves out and
    a run needs is a question each, in the order of `HEADER_KEYS`; so is a window that a flag and
    the header give differently.
    """
    got: dict[str, Any] = {}
    seen: set[str] = set()
    facts: list[Fact] = []
    for number, line in enumerate(_LINES.finditer(text), start=1):
        found = _KEY_LINE.fullmatch(line[1])
        if found is None:
            continue
        key, value = found[1], clean_text(found[2])
        where = f"{source}: line {number}"
        if key not in HEADER_KEYS:
            keys = ", ".join(HEADER_KEYS)
            raise InputError(f"{where}: {key} is not a header key; the keys are {keys}")
        if key in seen:
            raise InputError(f"{where}: {key} is given twice")
        seen.add(key)
        if not value:
            continue
        try:
            got[key] = _RULES[key].read(value)
        except ValueError as error:
            raise InputError(f"{where}: {key}: {value} is not {_RULES[key].allowed}") from error
        facts.append(
            Fact(label=key, text=value, file=source, location=f"line {number}", trust="parsed")
        )

    questions = []
    for key in HEADER_KEYS:
        if key in _WINDOW_KEYS and key in flags:
            flagged = _read_flag(key, flags[key])
            if key not in got:
                got[key] = flagged
            elif got[key] != flagged:
                said = f"--{key} gives {flagged.iso()} and the header gives {got[key].iso()}"
                questions.append(
                    Question(
                        kind="ambiguous",
                        path=f"--{key}",
                        text=f"{said}; keep one of them, or make them the same window",
                    )
                )
        elif key not in got and _is_asked(key, got):
            questions.append(Question(kind="missing", path=f"header.{key}", text=_ask(key)))
    if (
        got.get("headline") == "retention"
        and "metric" in got
        and "retention.metric" in got
        and got["metric"] != got["retention.metric"]
    ):
        questions.append(
            Question(
                kind="ambiguous",
                path="header.metric",
                text=(
                    f"the headline is retention, so metric ({got['metric']}) and retention.metric"
                    f" ({got['retention.metric']}) must name the same metric"
                ),
            )
        )
    if questions:
        return HeaderRead(header=None, questions=tuple(questions), facts=tuple(facts))

    retention = None
    if _begun(got, "retention."):
        retention = RetentionSpec(
            metric=got["retention.metric"],
            kind=got["retention.kind"],
            return_event=got["retention.return_event"],
            anchor_event=got["retention.anchor_event"],
            denominator=got["retention.denominator"],
            window_model=got["retention.window_model"],
            lag_days=got.get("retention.lag_days", 0),
            ages=got.get("retention.ages", _DEFAULT_AGES),
        )
    players = None
    if _begun(got, "players."):
        players = PlayersSpec(active=got["players.active"], first_seen=got["players.first_seen"])
    header = Header(
        metric=got["metric"],
        headline=got.get("headline", "breakdown"),
        definition=got["definition"],
        current=got["current"],
        base=got["base"],
        basis=got["basis"],
        aggregation=got.get("aggregation"),
        as_of=got["as_of"],
        data_through=got.get("data_through"),
        time_zone=got["time_zone"],
        funnel_steps=got.get("funnel_steps", ()),
        retention=retention,
        players=players,
        source=source,
    )
    return HeaderRead(header=header, questions=(), facts=tuple(facts))


def leading_header(brief_text: str) -> tuple[str, str]:
    """Split a Markdown or text brief into its leading `key: value` lines and the rest."""
    end = 0
    for line in _LINES.finditer(brief_text):
        if _KEY_LINE.fullmatch(line[1]) is None:
            break
        end = line.end()
    return brief_text[:end], brief_text[end:]


def _read_flag(key: str, text: str) -> DateRange:
    try:
        return parse_period(text)
    except PeriodError as error:
        raise InputError(f"--{key}: {text} is not {_RULES[key].allowed}") from error


def _begun(got: dict[str, Any], prefix: str) -> bool:
    return any(key.startswith(prefix) for key in got)


def _is_asked(key: str, got: dict[str, Any]) -> bool:
    """A run cannot start without this key: it is always needed, or its set has begun."""
    if not _RULES[key].what:
        return False
    if key.startswith("retention."):
        return got.get("headline") == "retention" or _begun(got, "retention.")
    if key.startswith("players."):
        return _begun(got, "players.")
    return True


def _ask(key: str) -> str:
    rule = _RULES[key]
    text = f"the header has no {key}; give {rule.what} ({rule.allowed})"
    return text + (f", or pass --{key}" if key in _WINDOW_KEYS else "")
