"""The model proposes which cells of a per-arm summary are the units and the successes
of one control and one treatment; code decides what it can.

What code proves: the four cells are whole counts written in digits that sit in one table (arms as
rows or as columns), under headings that name no rate, share, mean or deviation; each arm's name is
written on its line; there are exactly two arms (a totals line is left out); the control is the arm
that the table's own names or one clause of a document (of two closed forms) says it is, and the
two do not disagree; the split is read by code from a quoted clause of a document, never from a
table; what a success is, and for a table of several metrics the one metric, are sentences quoted
from the brief; and a rate cell that the model cites agrees with the counts. What code cannot
prove stays with a person: which count column is the denominator (the units of an arm may be
assigned players, analysed players or sessions) and whether a success is a unit (it may be an
event). The report prints the quote of what a success is under Mapping, and the caveat that the
units are taken as independent and each unit counted once. A gap that code finds is a question,
not a guess. No Referee name is imported here: the statistics come later from
referee_bridge.run_counts. `sender_figure_ids` names what a failed sample ratio check withholds
from the ledger: the sender's own figures.
"""

from __future__ import annotations

import json
import re
import unicodedata
from collections.abc import Callable
from dataclasses import dataclass, replace
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from typing import Any, Literal, NamedTuple

from analyst_iv.fence import DATA_HANDLING, fence
from analyst_iv.figures import unescaped
from analyst_iv.inputs import Inputs
from analyst_iv.ledger import Entry, Ledger, place, sentences, short_label

# `_normalise` is imported on purpose: a second statement of the control is read as a quote is
# checked, so that a mark the quote check ignores (a Markdown star, a back tick) hides no statement.
from analyst_iv.mapping import (
    MIN_QUOTE_CHARS,
    TEXT_SCHEMA,
    _normalise,
    object_schema,
    quote_in,
    scrubbed,
    sentences_holding,
)
from analyst_iv.problems import Problem, Question, Registered
from analyst_iv.proposers import Proposer, Request
from analyst_iv.referee_bridge import CountsArm
from analyst_iv.repair import (
    DEFAULT_MAX_REPAIRS,
    AnswerError,
    Attempt,
    AttemptLog,
    run_with_repairs,
)

AnswerStatus = Literal["found", "missing", "ambiguous"]
SuccessesAre = Literal["units", "events", "unclear"]

# Whole words of an arm name; one tested row per word (a deleted word goes unnoticed otherwise).
CONTROL_WORDS: tuple[str, ...] = ("control", "baseline", "holdout", "original")
TOTAL_WORDS: tuple[str, ...] = ("total", "all", "overall", "combined", "sum", "aggregate")
# Whole words of the heading of a count column that say it holds a rate, a share, a mean or a
# deviation, with or without a final s (a percent sign says the same); one tested row per word.
RATE_WORDS: tuple[str, ...] = (
    "percent",
    "pct",
    "rate",
    "share",
    "mean",
    "avg",
    "average",
    "median",
    "sd",
    "std",
    "deviation",
    "lift",
    "p value",
    "percentage",
    "proportion",
    "ratio",
    "fraction",
    "cvr",
    "perc",
    "stdev",
    "stddev",
    "variance",
)
MAX_COUNT = 9_007_199_254_740_992  # 2**53: the largest whole number a float holds exactly
MAX_DIGITS = 16  # the digits of MAX_COUNT: a longer run of digits is read as no number at all
MIN_KEY_LETTERS = 3  # a metric key holds a word of this many letters, or a sentence cannot name it
MAX_KEY_VALUES_SHOWN = 3  # other values of the key's column named in the printed assumption line
HEADER_LINE = 1  # the first row (or, with the arms as columns, the first column) holds headers

_ROLE_WORDS = ("group", "arm", "variant", "variation", "version", "cell")
_FORMS = (
    "'[the ][group|arm|variant|variation|version|cell ]NAME is|was|=|: [the |our ]control[ group]' "
    "(Variant A is the control) or '[the ]control[ group] is|was|=|: [variant ]NAME' "
    "(The control group is variant A)"
)


_ARM = object_schema(
    {
        name: TEXT_SCHEMA
        for name in (
            "name",
            "units_cite",
            "units_value",
            "successes_cite",
            "successes_value",
            "rate_cite",
            "key_cite",
        )
    }
)
_QUOTE = object_schema({"cite": TEXT_SCHEMA, "quote": TEXT_SCHEMA})
COUNTS_SCHEMA: dict[str, Any] = object_schema(
    {
        "status": {"type": "string", "enum": ["found", "missing", "ambiguous"]},
        "note": TEXT_SCHEMA,
        "control": _ARM,
        "treatment": _ARM,
        "control_evidence": _QUOTE,
        "key_evidence": _QUOTE,
        "metric": object_schema(
            {
                "successes_are": {"type": "string", "enum": ["units", "events", "unclear"]},
                "cite": TEXT_SCHEMA,
                "quote": TEXT_SCHEMA,
            }
        ),
        "allocation": _QUOTE,
    }
)


@dataclass(frozen=True, kw_only=True)
class ArmClaim:
    name: str  # the arm's name as the table writes it
    units_cite: str  # ledger id of the cell holding the number of units
    units_value: str  # the number as the model read it ("24,310" or "24310"); must equal the cell
    successes_cite: str
    successes_value: str
    rate_cite: str  # "" or the id of the table's own rate cell of this arm (a witness, optional)
    key_cite: str  # "" or the id of the cell on this arm's own row that writes the metric (a key)


@dataclass(frozen=True, kw_only=True)
class QuoteClaim:
    cite: str  # a ledger id, "" when absent
    quote: str  # a clause of the cited entry, "" when absent (a control clause has two forms)


@dataclass(frozen=True, kw_only=True)
class MetricClaim:
    successes_are: SuccessesAre  # "units": each unit counted once; anything else is a question
    cite: str  # the entry whose text or label says what a success is
    quote: str


@dataclass(frozen=True, kw_only=True)
class CountsAnswer:
    status: AnswerStatus
    note: str  # required unless status is "found": what is missing or unclear
    control: ArmClaim
    treatment: ArmClaim
    control_evidence: QuoteClaim  # a clause of a document; used only when the table does not say
    key_evidence: QuoteClaim  # a sentence of a document that writes the metric of the key cells
    metric: MetricClaim
    allocation: QuoteClaim  # a clause of a document stating the split; empty when none does


@dataclass(frozen=True, kw_only=True)
class CountsCheck:
    """The result of checking one answer against the ledger."""

    problems: tuple[Problem, ...]  # repairable: go back to the model
    questions: tuple[Question, ...]  # not repairable: the analyst must answer; no counts run
    control: CountsArm | None  # set only when no problem and no question is open
    treatment: CountsArm | None
    allocation: tuple[float, float] | None  # (control, treatment) read from a document clause
    registered: tuple[Registered, ...]  # every cell, clause and choice used, for the report
    assumptions: tuple[
        str, ...
    ]  # e.g. "a totals line (E8, B4 (row 4, column 'units')) was left out"


@dataclass(frozen=True, kw_only=True)
class CountsOutcome:
    check: CountsCheck
    log: AttemptLog


# ----------------------------------------------------------------------------------- places
class _Cell(NamedTuple):
    """Where a plain cell is: its file and table (a CSV file is table 1), its row and column."""

    file: str
    table: str
    row: int
    col: int


_CSV_CELL = re.compile(r"([A-Z]+)[0-9]+ \(row ([0-9]+), column ")  # the START: the header follows
_WORD_CELL = re.compile(r"table ([0-9]+), row ([0-9]+), column ([0-9]+)")
_COUNT = re.compile(rf"[0-9]{{1,{MAX_DIGITS}}}|[0-9]{{1,3}}(?:,[0-9]{{3}}){{1,5}}")
# A rate cell: 0.041999 or 4.20%. No more digits than a number code reads (a longer one is no rate).
_RATE = re.compile(rf"([0-9]{{1,{MAX_DIGITS}}}(?:\.[0-9]{{1,{MAX_DIGITS}}})?)(%?)")


def _kind(entry: Entry) -> Literal["cell", "prose", "other"]:
    """The one place that tells a table cell from a paragraph: a
    parsed entry is a cell (a CSV cell, a Word cell, one inside a cell too) or prose (a paragraph,
    header, footer or comment); anything else is not parsed. The location is read by its start
    only, because a CSV location ends in the sender's header text, which may hold a line break."""
    if entry.trust != "parsed":
        return "other"
    return (
        "cell" if _CSV_CELL.match(entry.location) or _WORD_CELL.match(entry.location) else "prose"
    )


def _cell(entry: Entry) -> _Cell | None:
    """Where a plain cell is; None for a cell inside a cell, a paragraph or a picture."""
    if entry.trust != "parsed":
        return None
    if found := _WORD_CELL.fullmatch(entry.location):
        return _Cell(entry.file, found[1], int(found[2]), int(found[3]))
    if found := _CSV_CELL.match(entry.location):
        column = 0
        for letter in found[1]:
            column = column * 26 + ord(letter) - 64
        return _Cell(entry.file, "1", int(found[2]), column)
    return None


def _is_count(entry: Entry) -> bool:
    """A plain cell that is a whole count written in digits: not 4.2%, 1.000 or 'about 5'. What
    else makes a count cell (no unit, a value) follows from its digits: a reader types a cell by
    code."""
    return _cell(entry) is not None and _COUNT.fullmatch(entry.text) is not None


def _count(entry: Entry) -> int:
    return int(entry.text.replace(",", ""))


def _whole(text: str) -> int | None:
    return int(text.replace(",", "")) if _COUNT.fullmatch(text) else None


def uses_counts_path(inputs: Inputs) -> bool:
    """True when no input is a per-player dataset and at least one parsed table cell exists."""
    return not inputs.tables and any(_cell(entry) is not None for entry in inputs.ledger)


_COUNT_PATHS = (
    "counts.control.units",
    "counts.control.successes",
    "counts.treatment.units",
    "counts.treatment.successes",
)


def sender_figure_ids(ledger: Ledger, check: CountsCheck) -> frozenset[str]:
    """Ids that a failed sample ratio check withholds: every parsed table
    cell (a nested Word table's too) and every entry read from an image, except the four count
    cells the check registered. Paragraphs, headers, footers, comments and computed entries are not
    in it: what a document states in its text stays citable. A table cell is recognised by the
    start of its location, never by matching the header text that a CSV location carries."""
    counted = {
        cite for item in check.registered if item.path in _COUNT_PATHS for cite in item.cites
    }
    return frozenset(
        entry.id
        for entry in ledger
        if entry.id not in counted and (entry.trust == "read-from-image" or _kind(entry) == "cell")
    )


# ------------------------------------------------------------------------------------ answer
def _faults(label: str, item: Any, schema: dict[str, Any]) -> list[str]:
    """Every fault of an item against its part of COUNTS_SCHEMA: so the parser can never ask for
    a key that the schema does not send, or the reverse."""
    if schema["type"] == "string":
        if not isinstance(item, str):
            return [f"{label}: must be a string"]
        if "enum" in schema and item not in schema["enum"]:
            return [f"{label}: must be one of {', '.join(schema['enum'])}"]
        return []
    if not isinstance(item, dict):
        keys = ", ".join(schema["properties"])
        return [f"{label}: must be an object with exactly these keys: {keys}"]
    found = [f"{label}: unknown key {key!r}" for key in item if key not in schema["properties"]]
    for key, part in schema["properties"].items():
        if key not in item:
            found.append(f"{label}: missing key {key!r}")
        else:
            found += _faults(f"{label}.{key}", item[key], part)
    return found


def parse_counts_answer(text: str) -> CountsAnswer:
    """Parse the model's JSON strictly; raises repair.AnswerError listing every violation."""
    try:
        data = json.loads(text)
    except (ValueError, RecursionError) as error:
        # JSONDecodeError is a ValueError, and so is the refusal of a number of over 4,300 digits;
        # brackets nested too deep raise a RecursionError. All three are a bad answer, not a bug.
        raise AnswerError([f"the answer is not valid JSON ({error})"]) from error
    if violations := _faults("answer", data, COUNTS_SCHEMA):
        raise AnswerError(violations)
    return CountsAnswer(
        status=data["status"],
        note=data["note"],
        control=ArmClaim(**data["control"]),
        treatment=ArmClaim(**data["treatment"]),
        control_evidence=QuoteClaim(**data["control_evidence"]),
        key_evidence=QuoteClaim(**data["key_evidence"]),
        metric=MetricClaim(**data["metric"]),
        allocation=QuoteClaim(**data["allocation"]),
    )


# ------------------------------------------------------------------------------------ prompt
_SYSTEM = (
    "You are Analyst's IV. You read one A/B test that is given as a small table of counts, a row "
    "(or a column) for each arm, and you say which cells hold the number of units and the number "
    "of successes of the control and of the treatment. Code checks every claim against the cells "
    "and the documents: a claim that fails is sent back to you with the reason, and one that "
    "still fails becomes a question for the analyst.\n\n"
    "How to answer\n"
    "Return one JSON object with the keys status, note, control, treatment, control_evidence, "
    "key_evidence, metric and allocation. Every key is required; an empty string means absent. "
    "You cite ledger ids and write only numbers that you read in the cells you cite; you never "
    "compute a rate, a share or a difference.\n"
    "- status: found, missing or ambiguous. A rate, a percentage, a mean or a standard deviation "
    "is not a count. When the table has no whole counts of units and of successes for two arms, "
    "say missing; when it is unclear which cells they are, say ambiguous. Both need a note that "
    "says what is missing or unclear and what to ask. A value is never guessed, and never taken "
    "from an entry marked [read-from-image]: a model read that from a picture.\n"
    "- control and treatment: name is the arm as the table writes it; units_cite and "
    "successes_cite are the ids of the cells that hold the arm's units (visitors or players) and "
    "the number of those units that succeeded, units_value and successes_value the numbers as "
    "those cells write them. The two cells of an arm are on one line of the table, the two arms' "
    "units are in one column (or one row) and their successes in another. A totals line is not "
    "an arm. rate_cite is the id of the table's own rate cell for the arm, only when it has one "
    "(code checks it against your counts), else empty.\n"
    "- control_evidence: when a document says which arm is the control, quote that clause, also "
    "when the table's arm names (control, baseline, holdout, original) say it too: code compares "
    "the two. Leave it empty when no document says it. cite is a paragraph, header, footer or "
    "comment of a document, never a table cell; quote is ONE clause copied exactly, of one of "
    f"two forms: {_FORMS}. Nothing else may stand in the clause.\n"
    "- metric: successes_are is units when each unit is counted once (a visitor who purchased); "
    "events when a unit may be counted several times (orders); unclear when you cannot tell. cite "
    "is the entry whose text or label says what a success is, and quote at least 8 characters "
    "copied from it.\n"
    "- allocation: cite and quote of a clause of a document that states the split, such as "
    "'Assignment is random, 50/50'; empty when none does. You never write the shares.\n"
    "- A table that holds several metrics (a column writes the goal, metric or event on every "
    "row, and each metric has two arms): for each arm put in key_cite the cell of that column on "
    "the arm's own row, and in key_evidence one sentence of the brief (a paragraph, header, "
    "footer or comment, never a table cell) that writes that metric exactly as the cell does "
    "and no other value of that column; quote the whole sentence, because code reads the "
    "sentence that your quote is cut from. A day, a segment or a number is not a metric: say "
    "ambiguous. When the table has one row for each arm, key_cite and key_evidence stay empty.\n"
)


def build_request(ledger: Ledger) -> Request:
    """Build the counts request (task "map"): the fenced ledger with trust shown and the rules."""
    return Request(
        task="map",
        system=f"{_SYSTEM}\n{DATA_HANDLING}",
        content=(
            {"type": "text", "text": fence("evidence ledger", ledger.render())},
            {
                "type": "text",
                "text": "Say which cells of the table above hold the counts of each arm. "
                "Return only the JSON object.",
            },
        ),
        schema=COUNTS_SCHEMA,
    )


# ----------------------------------------------------------------------------- the grammars
def _norm(text: str) -> str:
    """NFKC, casefold, '_' and '-' read as spaces, white space collapsed and trimmed."""
    folded = unicodedata.normalize("NFKC", text).casefold().replace("_", " ").replace("-", " ")
    return " ".join(folded.split())


def _has_word(text: str, word: str) -> bool:
    """`word` stands in `text` as a whole word: no letter or digit right before or after."""
    wanted = _norm(word)
    pattern = rf"(?<![^\W_]){re.escape(wanted)}(?![^\W_])"
    return re.search(pattern, _norm(text)) is not None


_NUMBER = rf"(?<![0-9])([0-9]{{1,{MAX_DIGITS}}}(?:\.[0-9]{{1,{MAX_DIGITS}}})?)(?![0-9])"
_SPLIT = re.compile(rf"{_NUMBER}\s*[/:\-\u2013]\s*{_NUMBER}")
_PERCENT = re.compile(rf"{_NUMBER}\s*%")
_HALF = re.compile(r"(?<![0-9])1\s*/\s*2(?![0-9])")
_CW = "(?:" + "|".join(re.escape(word) for word in CONTROL_WORDS) + ")"
_ROLE = "(?:" + "|".join(_ROLE_WORDS) + ")"
_COPULA = r"(?:\s+(?:is|was)\s+|\s*[=:]\s*)"


def _clause(sentence: str) -> str:
    """A sentence as a quote of it is written: without its final punctuation."""
    return sentence.rstrip(".;,!? ")


def _arm_pattern(name: str) -> str:
    """How an arm is named in a control clause: its name, as a whole word. A name of at most two
    characters needs its role word (variant A, group B): a bare A is the English article."""
    arm = re.escape(_norm(name))
    return rf"{_ROLE}\s+{arm}" if len(_norm(name)) <= 2 else rf"(?:{_ROLE}\s+)?{arm}"


# An a that no letter, digit, underscore or hyphen touches: variant_a, variant-a, a-priori and a_b
# hold an a that is part of a word, although `_norm` reads the underscore and the hyphen as spaces.
_ARTICLE = re.compile(r"(?<![\w-])a(?![\w-])")


def _without_articles(text: str, *names: str) -> str:
    """The text with each lower-case letter a that stands alone put to a space, when the last
    word of a name is that letter (`A`, `Variant A`, `Page A`, but not `Beta`). Such a name is read
    in prose only with a capital A: a lower-case a is the English article ('in each variant a
    90/10 split'), whatever stands before it, and is no end of a name. A capital A stays."""
    if not any(_norm(name).split()[-1:] == ["a"] for name in names):
        return text
    return _ARTICLE.sub(" ", unicodedata.normalize("NFKC", text))


def _name_without_articles(name: str, *names: str) -> str:
    """A name as it is looked for in a text that has no article (`_without_articles`): an arm
    named `Variant B (with a coupon)` stands there as `Variant B (with   coupon)`, beside an arm
    named A. The last word of the name stays, so that an a that ends it is not blanked."""
    head, space, last = name.rpartition(" ")
    return _without_articles(head, *names) + space + last


def _places(text: str, control: str, treatment: str) -> tuple[list[int], list[int]]:
    """Where each arm is written in `text`, as a whole word with or without its role word. Both
    names are looked for in one pass, the longer one first, so that a name that stands inside the
    other ('Coupon' in 'No coupon') is no second place for it. The article a is blanked first (see
    `_without_articles`); an arm named A has its role word in front (variant A)."""
    names = {
        role: _norm(_name_without_articles(name, control, treatment))
        for role, name in (("control", control), ("treatment", treatment))
    }
    text = _without_articles(text, control, treatment)
    alternatives = [
        f"(?P<{role}>{_ROLE}\\s+{re.escape(name)})"
        if name == "a"
        else f"(?P<{role}>(?:{_ROLE}\\s+)?{re.escape(name)})"
        for role, name in sorted(names.items(), key=lambda item: -len(item[1]))
    ]
    found: dict[str, list[int]] = {"control": [], "treatment": []}
    for match in re.finditer(rf"(?<![^\W_])(?:{'|'.join(alternatives)})(?![^\W_])", _norm(text)):
        found[str(match.lastgroup)].append(match.start())
    return found["control"], found["treatment"]


def allocation_shares(
    quote: str, control_name: str, treatment_name: str
) -> tuple[float, float] | None:
    """Read the split a clause states, with a closed grammar: a split a/b whose parts sum to 100,
    two percentages that sum to 100, or 1/2; None when it states none. An unequal split is read
    in the order the two arm names are written, and only when each name stands exactly once in
    the clause as a whole word: a name that is also an ordinary word, and stands twice, does not
    say which arm comes first. A name whose last word is A (A, Variant A) is read only with a
    capital A, never as a lower-case a, which is the article."""
    text = quote.casefold()
    split = next((m for m in _SPLIT.finditer(text) if Fraction(m[1]) + Fraction(m[2]) == 100), None)
    percents = [Fraction(found) / 100 for found in _PERCENT.findall(text)]
    if split is not None:
        parts = (Fraction(split[1]) / 100, Fraction(split[2]) / 100)
    elif len(percents) == 2 and sum(percents) == 1:
        parts = (percents[0], percents[1])
    elif _HALF.search(text):
        parts = (Fraction(1, 2), Fraction(1, 2))
    else:
        return None
    if parts[0] == parts[1]:
        return float(parts[0]), float(parts[1])
    control, treatment = _places(quote, control_name, treatment_name)
    if len(control) != 1 or len(treatment) != 1:
        return None
    first, second = parts if control[0] < treatment[0] else parts[::-1]
    return float(first), float(second)


# A word that starts with one of these says that players are assigned or split.
_ASSIGNING = re.compile(
    r"(?<![^\W_])(?:assign|allocat|bucket|split|divid|ratio|traffic|randomis|randomiz)"
)


def _states_the_split(sentence: str, control: str, treatment: str) -> bool:
    """True when a sentence that holds a split is a statement of how players were split: it has
    a word of assigning, or each arm stands within three words of a percentage ('control got 90%
    and treatment got 10%'). Two numbers that add up to 100 may as well be the mix of platforms
    or an age range ('mobile and desktop 50/50', 'aged 20-80')."""
    text = _norm(_without_articles(sentence, control, treatment))
    if _ASSIGNING.search(text):
        return True
    beside = r"\W+(?:\w+\W+){0,2}"  # at most two words in between

    def next_to_a_percentage(name: str) -> bool:
        read = _norm(_name_without_articles(name, control, treatment))
        arm = rf"(?<![^\W_]){re.escape(read)}(?![^\W_])"
        found = re.search(rf"{arm}{beside}{_PERCENT.pattern}|{_PERCENT.pattern}{beside}{arm}", text)
        return found is not None

    return all(next_to_a_percentage(name) for name in (control, treatment))


def control_clause_names(quote: str, name: str) -> bool:
    """True when the whole quote is one clause of the two closed forms that say the arm called
    `name` is the control (`Variant A is the control`, `The control group is variant A`). A
    negation, a second arm or any other word makes it False; a name of at most two characters
    needs its role word (variant, group, arm, version, variation, cell)."""
    clause, arm = _norm(quote).rstrip(".;,").strip(), _arm_pattern(name)
    first = rf"(?:the\s+)?{arm}{_COPULA}(?:(?:the|our)\s+)?{_CW}(?:\s+{_ROLE})?"
    second = rf"(?:the\s+)?{_CW}(?:\s+{_ROLE})?{_COPULA}{arm}"
    return re.fullmatch(first, clause) is not None or re.fullmatch(second, clause) is not None


# --------------------------------------------------------------------------------- the check
class _Stop(Exception):
    """A rule found violations: the check ends here."""

    def __init__(self, found: list[Problem | Question]) -> None:
        self.found = found


def _problem(where: str, message: str) -> Problem:
    return Problem(code="COUNTS", where=where, message=message)


_ASK = {
    "missing": (
        "Ask the data owner for one small table with a row per arm: the arm name, the number of "
        "units in the arm (for example visitors or players) and how many of those units "
        "succeeded at least once (for example purchasers), as whole numbers. A player-level "
        "export that Referee can review also works."
    ),
    "ambiguous": (
        "Send a table with only the two arms and the one metric to compare, or name the metric "
        "in a sentence of the brief, written as the table writes it."
    ),
}
_IMAGE_ONLY = (
    "The counts exist only in an image. A number read from an image never enters a calculation. "
    "Ask the data owner for the table as a CSV file or a Word table."
)
_SEVERAL_ARMS = (
    "The table holds {n} numbers on the units line ({values}): more than two arms, or several "
    "rows per arm (metrics, goals, segments or days). A readout compares one control with one "
    "treatment on one metric. Send a table with only those two arms and that metric. Or, if one "
    "column writes the metric on every row (not merged) and each metric has exactly two arms, "
    "say which metric in a sentence of the brief, written as that column writes it."
)
_SEVERAL_ARMS_KEYED = (
    "The table holds {n} numbers on the units line for the rows of {key} ({values}): more than "
    "two arms, or several rows per arm (segments or days) for that metric. The metric key picks "
    "the two arms of one metric; it cannot choose among three arms. Send a table with only "
    "those two arms and that metric."
)
_NO_COUNT = "{what} {name!r} ({place}) has no count in the units {along}: is it a third arm?"
_ONE_AND_ONE = (
    "A readout compares one control with one treatment on one metric. Send a table with only "
    "those two arms and that metric."
)
_NO_KEY_CELL = (
    "The brief names the metric, but the table writes none on the row of {arm}: a merged or "
    "empty cell has none. Send the table with the metric written on every row of that column, "
    "or cut it to the two arms of that metric."
)
_WHICH_CONTROL = (
    "Which arm is the control, the one the difference is measured from? The table calls the arms "
    "{a} and {b} and no sentence of the brief says which is the control. Say it in the brief as "
    "`Variant A is the control` or `The control group is variant A` (with your arm names), or "
    "name the arm control in the table."
)
_CONTROL_CLASH = (
    "The table's arm name {t} says it is the control, but the brief says {x} is: '{quote}'. "
    "Which arm is the control? Make the table's arm names and the brief agree, then run again."
)
_CONTROL_STATED_TWICE = (
    "The brief says both '{a}' ({a_at}) and '{b}' ({b_at}). Which arm is the control, the one "
    "the difference is measured from? Keep one statement in the brief, then run again."
)
_SPLIT_STATED_TWICE = (
    "The brief states two different splits: '{a}' ({a_at}) and '{b}' ({b_at}). Which one was "
    "used? Keep one statement in the brief, then run again."
)
_UNITS_OR_EVENTS = (
    "Does the {line} {header} count units that succeeded (each unit once, for example visitors "
    "who purchased) or events (for example orders, where one unit can count several times)? The "
    "test needs units. Say which in the brief, or ask the data owner."
)
_IMAGE_ONLY_METRIC = (
    "What a success is appears only in an image ({place}). Nothing read from a picture is "
    "evidence here: say it in a sentence of the brief, or ask the data owner."
)
# What an unresolved question asks for, by the place of the problem it still holds.
_ASK_COLUMNS = (
    "Ask the data owner to confirm which columns hold the units and the successes of each arm."
)
_ASK_KEY = (
    "Write the metric in one sentence of the brief exactly as the table writes it, or cut the "
    "table to the two arms of that metric."
)
_ASK_CONTROL = (
    "Say which arm is the control in one sentence of the brief, as `Variant A is the control` "
    "(with your arm names), or name the arm control in the table."
)
_ASK_METRIC = "Say in the brief what a success is: a unit that succeeded, each unit counted once."
_ASK_SPLIT = (
    "Write the split in one sentence of the brief, as 50/50 or as 90/10 between variant A and "
    "variant B (with your arm names)."
)
_ASK_HEADING = (
    "Rename the column (or, with the arms as columns, the row label) so that its name holds none "
    f"of these words or a % sign: {', '.join(RATE_WORDS)} (for example Sharers instead of Users "
    "who clicked Share), and send the table again."
)
_ASK_NOTE = "Check this against the table and the brief, then run again."
_ASK_BY_PLACE = {  # the other places (the cells, the names, a rate) ask for the columns
    **dict.fromkeys(("key", "key_evidence"), _ASK_KEY),
    **dict.fromkeys(("control", "control_evidence"), _ASK_CONTROL),
    "metric": _ASK_METRIC,
    "allocation": _ASK_SPLIT,
    "heading": _ASK_HEADING,
    "note": _ASK_NOTE,
}
_NOT_A_PARAGRAPH = "cite a paragraph of the brief (not a table cell or an image) that {what}."
_NOT_VERBATIM = "the quote is not a verbatim snippet of the cited entry, or is under 8 characters."

_ROLES = ("control", "treatment")


@dataclass(frozen=True)
class _Ctx:
    """What the rules share once the four cells are known."""

    answer: CountsAnswer
    ledger: Ledger
    units: dict[str, Entry]  # role -> the cell that holds the arm's units
    successes: dict[str, Entry]
    pos: dict[str, _Cell]  # entry id -> where it is, for every plain cell
    rows: bool  # True when the arms are rows, False when they are columns

    def arm(self, role: str) -> ArmClaim:
        return self.answer.control if role == "control" else self.answer.treatment

    def line(self, role: str) -> list[Entry]:
        """The plain cells on an arm's line: its row when the arms are rows, else its column."""
        here = self.pos[self.units[role].id]
        return [
            entry
            for entry in self.ledger
            if (at := self.pos.get(entry.id)) is not None
            and (at.file, at.table) == (here.file, here.table)
            and (at.row == here.row if self.rows else at.col == here.col)
        ]

    def parts(self, entry: Entry) -> tuple[str, str]:
        """The header of a cell's column and the first cell of its row, as the readers put them
        in its label (`header (first cell)`); the first cell is left out when it is no words."""
        here = self.pos[entry.id]
        row = [
            (e, at)
            for e in self.ledger
            if (at := self.pos.get(e.id)) is not None
            and (at.file, at.table, at.row) == (here.file, here.table, here.row)
        ]
        first = min(row, key=lambda item: item[1].col)[0]
        suffix = f" ({short_label(first.text)})"  # a long first cell is cut in the labels
        if first is not entry and entry.label.endswith(suffix):
            return entry.label.removesuffix(suffix), first.text
        return entry.label, ""

    def heading(self, entry: Entry) -> str:
        """What the table calls the numbers of a cell: the header of its column when the arms are
        rows, the first cell of its row when they are columns."""
        header, lead = self.parts(entry)
        return (header if self.rows else lead) or entry.label


def _found_in(quote: str, *texts: str) -> bool:
    """A quote of at least MIN_QUOTE_CHARS characters that is a verbatim snippet of a text."""
    return len(quote.strip()) >= MIN_QUOTE_CHARS and any(quote_in(text, quote) for text in texts)


def _status(answer: CountsAnswer) -> None:
    if answer.status == "found":
        return
    if not answer.note.strip():
        message = f"status {answer.status!r} needs a note that says what is missing or unclear "
        raise _Stop([_problem("note", message + "and what to ask")])
    # The question is written by code. The note stays in the model's answer, which the JSON report
    # keeps, because a model's own words would reach the analyst unchecked.
    raise _Stop([Question(kind=answer.status, path="counts", text=_ASK[answer.status])])


def _cells(answer: CountsAnswer, ledger: Ledger) -> tuple[dict[str, Entry], dict[str, Entry]]:
    """The four cells exist, are parsed whole counts and say what the model wrote."""
    found: list[Problem | Question] = []
    cells: dict[tuple[str, str], Entry] = {}
    from_image = False
    for role, arm in (("control", answer.control), ("treatment", answer.treatment)):
        for what, cite, claimed in (
            ("units", arm.units_cite, arm.units_value),
            ("successes", arm.successes_cite, arm.successes_value),
        ):
            where, entry = f"{role}.{what}", ledger.get(cite)
            if entry is None:
                found.append(_problem(where, f"{cite!r} is not in the ledger"))
            elif entry.trust == "read-from-image":
                from_image = True
            elif not _is_count(entry):
                shape = "a rate, a percentage, a mean, a decimal, a hedged cell or a paragraph"
                found.append(
                    _problem(
                        where,
                        f"{entry.id} {entry.text!r} is not a whole count written in digits "
                        f"({shape} is not a count)",
                    )
                )
            elif _whole(claimed) != _count(entry):
                found.append(
                    _problem(
                        where,
                        f"you wrote {claimed!r} but {entry.id} says {entry.text!r}; "
                        "write the number the cell holds",
                    )
                )
            else:
                cells[(role, what)] = entry
    for role in _ROLES:
        if (role, "units") in cells and (role, "successes") in cells:
            units, successes = cells[(role, "units")], cells[(role, "successes")]
            if _count(units) < 1:
                message = f"units is {units.text}; a count of units is at least 1"
                found.append(_problem(f"{role}.units", message))
            elif _count(successes) > _count(units):
                message = f"{successes.text} successes out of {units.text} units is not possible"
                found.append(_problem(f"{role}.successes", message))
            if max(_count(units), _count(successes)) > MAX_COUNT:
                message = f"a count above {MAX_COUNT:,} cannot be held exactly by the statistics"
                found.append(_problem(f"{role}.units", message))
    if from_image:
        found.append(Question(kind="image_only", path="counts", text=_IMAGE_ONLY))
    if found:
        raise _Stop(found)
    return (
        {role: cells[(role, "units")] for role in _ROLES},
        {role: cells[(role, "successes")] for role in _ROLES},
    )


def _line_up(uc: _Cell, ut: _Cell, sc: _Cell, st: _Cell) -> bool:
    """Arms as rows: the two arms' units share a column, their successes share another one, and
    each arm's units and successes share a row (the two rows differ)."""
    return (
        uc.col == ut.col
        and sc.col == st.col
        and uc.col != sc.col
        and uc.row == sc.row
        and ut.row == st.row
        and uc.row != ut.row
    )


def _layout(units: dict[str, Entry], successes: dict[str, Entry], pos: dict[str, _Cell]) -> bool:
    """True when the arms are rows, False when they are columns; anything else stops."""
    uc, ut = pos[units["control"].id], pos[units["treatment"].id]
    sc, st = pos[successes["control"].id], pos[successes["treatment"].id]
    if len({(c.file, c.table) for c in (uc, ut, sc, st)}) != 1:
        raise _Stop([_problem("cells", "the four count cells are not in one table")])
    as_rows = _line_up(uc, ut, sc, st)
    as_columns = _line_up(*(c._replace(row=c.col, col=c.row) for c in (uc, ut, sc, st)))
    if not (as_rows or as_columns):
        raise _Stop(
            [
                _problem(
                    "cells",
                    "the four count cells do not line up: each arm's units and successes must "
                    "share a row (or a column), the two arms' units must share a column (or a "
                    "row) and their successes another one; units from two columns (assigned and "
                    "analysed, say) are refused",
                )
            ]
        )
    return as_rows


# A name written in capitals is cut into its words: between a small letter and a capital
# (convRate), before the last capital of a run that a small letter follows (SDKInstalls), and
# between a letter and a digit (Rate7d). A second cut is made only between a small letter or a
# digit and a capital, so that a run of capitals keeps its final s (RevenueSDs: Revenue SDs).
_BETWEEN_WORDS = re.compile(
    r"(?<=[a-z])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])|(?<=[A-Za-z])(?=[0-9])|(?<=[0-9])(?=[A-Za-z])"
)
_AFTER_A_SMALL_LETTER = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_RATE_WORD = re.compile(
    r"(?<![^\W_])(?:" + "|".join(re.escape(_norm(word)) for word in RATE_WORDS) + r")s?(?![^\W_])"
)
_PERCENT_SIGN = re.compile("[%\u2030\u066a]")  # NFKC turns the full-width and small signs into %


def _cut(heading: str) -> str:
    """A heading cut into its words at capitals and digits: `convRate` and `variationId`."""
    return _BETWEEN_WORDS.sub(" ", heading)


def _names_a_rate(heading: str) -> bool:
    """True when a heading says that a column holds a rate, a share, a mean or a deviation: a
    percent sign (in any width or script), or one of RATE_WORDS (with or without a final s) as a
    whole word of the heading, as it is written (`SDs`, which a cut at capitals would make two
    words), once it is cut into words, and once it is cut only after a small letter or a digit
    (`RevenueSDs`). A list of words is a list: `CR`, `uplift` and `orders per user` are not on
    it, and `Users who clicked Share` is."""
    folded = unicodedata.normalize("NFKC", heading)
    cuts = (folded, _cut(folded), _AFTER_A_SMALL_LETTER.sub(" ", folded))
    return _PERCENT_SIGN.search(folded) is not None or any(
        _RATE_WORD.search(_norm(text)) is not None for text in cuts
    )


def _labels(ctx: _Ctx) -> None:
    """A count sits under a heading that does not say it is a rate, a share, a mean or a
    deviation: whole numbers of those pass as counts by their digits."""
    found: list[Problem | Question] = []
    for role in _ROLES:
        for what, entry in (("units", ctx.units[role]), ("successes", ctx.successes[role])):
            heading = ctx.heading(entry)
            if _names_a_rate(heading):
                message = (
                    f"{entry.id} {entry.text!r} sits under {heading!r}, a heading that names a "
                    "rate, a share, a mean or a deviation, not a count"
                )
                found.append(_problem(f"{role}.{what}.heading", message))
    if found:
        raise _Stop(found)


def _could_name(text: str) -> bool:
    """False for a cell that is no word: nothing, a dash, a count or a rate."""
    return bool(_norm(text)) and _COUNT.fullmatch(text) is None and _RATE.fullmatch(text) is None


def _may_name(ctx: _Ctx, entry: Entry, cited: set[str]) -> bool:
    """True for a cell that may be the name of an arm: a word, or a whole number that the model
    does not cite and that stands in the column of the arm names (the first column, or one headed
    by a word such as arm or variant; the first row, with the arms as columns). A raw export
    labels its arms 0 and 1. A rate or a dash names no arm."""
    if _could_name(entry.text):
        return True
    if entry.id in cited or _COUNT.fullmatch(entry.text) is None:
        return False
    at, (header, lead) = ctx.pos[entry.id], ctx.parts(entry)
    place, heading = (at.col, header) if ctx.rows else (at.row, lead)
    return place == 1 or any(_has_word(_cut(heading), word) for word in _ROLE_WORDS)


def _names(ctx: _Ctx) -> None:
    """Two names, neither a totals line, each on its own line of the table, in one column
    (arms as rows) or one row (arms as columns). A name is a word, or a whole number that no
    claim cites; a rate or a dash is none. A name that only a CSV header writes is a label of
    cells, not a cell, so with the arms as columns it must be a word."""
    names = {role: ctx.arm(role).name for role in _ROLES}
    found: list[Problem | Question] = []
    if _norm(names["control"]) == _norm(names["treatment"]):
        found.append(_problem("name", f"the two arms have the same name ({names['control']!r})"))
    cited = {entry.id for entry in (*ctx.units.values(), *ctx.successes.values())}
    cited |= {c for role in _ROLES for c in (ctx.arm(role).rate_cite, ctx.arm(role).key_cite) if c}
    spot: dict[str, set[int]] = {role: set() for role in _ROLES}  # where each name is written
    for role in _ROLES:
        for entry in ctx.line(role):
            if _norm(entry.text) == _norm(names[role]) and _may_name(ctx, entry, cited):
                at = ctx.pos[entry.id]
                spot[role].add(at.col if ctx.rows else at.row)
    on_one_line = bool(spot["control"] & spot["treatment"])
    for role in _ROLES:
        word = next((w for w in TOTAL_WORDS if _has_word(names[role], w)), None)
        units, successes = ctx.units[role], ctx.successes[role]
        on_labels = _has_word(units.label, names[role]) and _has_word(successes.label, names[role])
        if word:
            message = f"{names[role]!r} is a totals line (it holds the word {word!r}), not an arm"
            found.append(_problem(f"{role}.name", message))
        elif not (on_one_line or (_could_name(names[role]) and on_labels)):
            found.append(
                _problem(
                    f"{role}.name",
                    f"nothing in the table puts the name {names[role]!r} on the line of "
                    f"{units.id} and {successes.id} (labels {units.label!r} and "
                    f"{successes.label!r}); a merged or missing arm cell cannot be attributed; "
                    "if the arms are numbered, write them with a word, for example variant 0",
                )
            )
    if found:
        raise _Stop(found)


@dataclass(frozen=True)
class _Key:
    rows: frozenset[int]  # the rows of the key: the arms are counted on these
    cells: tuple[Entry, Entry]  # the two key cells
    evidence: Entry  # the paragraph of the brief that writes the metric
    sentence: str  # the sentences of it that the key was judged on, which the report quotes
    others: tuple[str, ...]  # the other values of the key's column, as the table writes them
    named: tuple[str, ...]  # those of them that a document of the brief also writes


def _phrases(text: str, values: set[str]) -> set[str]:
    """The values that a text writes as whole phrases, the longest first at each place."""
    pattern = "|".join(re.escape(v) for v in sorted(values, key=len, reverse=True))
    found = re.finditer(rf"(?<![^\W_])(?:{pattern})(?![^\W_])", _norm(text))
    return {match.group(0) for match in found}


def _key(ctx: _Ctx) -> _Key | None:
    """The metric key, step by step: a table of several metrics is reduced to the rows of one."""
    answer, ledger, pos = ctx.answer, ctx.ledger, ctx.pos
    evidence = answer.key_evidence
    if not (
        answer.control.key_cite or answer.treatment.key_cite or evidence.cite or evidence.quote
    ):
        return None
    cells: dict[str, Entry] = {}
    for role in _ROLES:  # step 1: a plain cell on the row of the arm's own units and successes
        entry = ledger.get(ctx.arm(role).key_cite)
        here = None if entry is None else pos.get(entry.id)
        rows = {
            (c.file, c.table, c.row) for c in (pos[ctx.units[role].id], pos[ctx.successes[role].id])
        }
        if entry is not None and here is not None and {(here.file, here.table, here.row)} == rows:
            cells[role] = entry
    lacking = [role for role in _ROLES if role not in cells]
    if len(lacking) == 1:  # one arm has none: is the column empty on its row, as a merged cell is?
        gap, given = lacking[0], pos[next(iter(cells.values())).id]
        gap_row = pos[ctx.units[gap].id].row
        blank = not any(
            (c := pos.get(e.id)) is not None
            and (c.file, c.table, c.row, c.col) == (given.file, given.table, gap_row, given.col)
            and _norm(e.text)
            for e in ledger
        )
        if blank:
            text = _NO_KEY_CELL.format(arm=short_label(ctx.arm(gap).name))
            raise _Stop([Question(kind="ambiguous", path="counts.key", text=text)])
    if lacking:
        raise _Stop(
            [
                _problem(
                    f"{role}.key",
                    f"{ctx.arm(role).key_cite!r} is not a plain cell on the row of "
                    f"{ctx.units[role].id} and {ctx.successes[role].id}. Cite the cell that "
                    "writes the metric on this arm's own row; if the row has none (a merged or "
                    "blank cell), the table must write the metric on every row.",
                )
                for role in lacking
            ]
        )
    control, treatment = cells["control"], cells["treatment"]  # step 2: both cells are valid
    first, second, key = pos[control.id], pos[treatment.id], _norm(control.text)
    found: list[Problem | Question] = []
    if not re.search(rf"[^\W\d_]{{{MIN_KEY_LETTERS},}}", key):
        found.append(
            _problem(
                "key",
                f"{control.text!r} holds no word of {MIN_KEY_LETTERS} letters, so a sentence "
                "cannot name it (a number, a date or one letter).",
            )
        )
    if first.col != second.col:
        message = f"{control.id} and {treatment.id} are in different columns; "
        found.append(_problem("key", message + "both arms must be read under one column."))
    if key != _norm(treatment.text):
        message = (
            f"the arms are read under different keys ({control.text!r} and {treatment.text!r}); "
        )
        found.append(_problem("key", message + "both must be the same metric."))
    sheet, units_column = (first.file, first.table), pos[ctx.units["control"].id].col
    in_sheet = [(e, c) for e in ledger if (c := pos.get(e.id)) and (c.file, c.table) == sheet]
    data = {c.row for e, c in in_sheet if c.col == units_column and _is_count(e)}
    column = {c.row: e for e, c in in_sheet if c.col == first.col and _norm(e.text)}
    values: dict[str, str] = {}  # the other values, from the first data row down, in table order
    for number in sorted(column):
        if number >= min(data) and _norm(column[number].text) != key:
            values.setdefault(_norm(column[number].text), column[number].text)
    quote, cited = evidence.quote, ledger.get(evidence.cite)
    judged: list[str] = []  # the sentences the key is judged on
    if cited is None or _kind(cited) != "prose":
        found.append(
            _problem(
                "key_evidence",
                _NOT_A_PARAGRAPH.format(what=f"writes the metric as {control.text!r}"),
            )
        )
    elif not _found_in(quote, cited.text):
        found.append(_problem("key_evidence", _NOT_VERBATIM))
    else:
        # The sentence the quote is cut from is judged, not the cut: a quote that stops before a
        # longer metric or before a second one would pass. A quote that crosses a sentence end
        # takes the whole paragraph.
        judged = sentences_holding(cited.text, quote)
        written = set().union(*(_phrases(sentence, {*values, key}) for sentence in judged))
        extra = ", ".join(repr(name) for name in sorted(written - {key}))
        if key not in written:
            shown = extra or "none of the values of that column"
            message = (
                f"the sentence of the brief does not write {control.text!r} as a whole phrase "
                f"(it writes {shown}); "
            )
            found.append(
                _problem("key_evidence", message + "write the metric exactly as the table does.")
            )
        elif extra:
            message = f"the sentence of the brief also writes {extra}; name only {control.text!r}"
            found.append(_problem("key_evidence", message + " in a sentence."))
    if found:
        raise _Stop(found)
    assert cited is not None
    below = {c.row for _, c in in_sheet}  # every row that holds anything
    rows_of_key = frozenset(r for r in below if r not in column or _norm(column[r].text) == key)
    said = set().union(*(_phrases(e.text, {*values, key}) for e in ledger if _kind(e) == "prose"))
    named = tuple(text for name, text in values.items() if name in said)
    return _Key(
        rows=rows_of_key,
        cells=(control, treatment),
        evidence=cited,
        sentence=" ".join(judged),
        others=tuple(values.values()),
        named=named,
    )


def _header_only(entry: Entry) -> bool:
    """A CSV header with no cell below it: the reader hands it over as an entry with no label, at
    the row of the header, wherever that row stands (blank rows above it count as rows)."""
    return not entry.label and _CSV_CELL.match(entry.location) is not None


def _arms(ctx: _Ctx, key: _Key | None) -> Entry | None:
    """The count of arms: every line of the table below its headers that holds anything is an arm
    (with a key, every such line of the key). A totals line is returned and left out. More than two
    numbers on the units line, or a line with no count where the units are (a blank cell, a text, a
    decimal, a table inside the cell), is a question: it may be a third arm. With the arms as
    rows, a header with no cell below it is a column and no row, so it is no arm; with the arms
    as columns it is one."""
    here = ctx.pos[ctx.units["control"].id]
    sheet = [
        (entry, cell)
        for entry in ctx.ledger
        if (cell := ctx.pos.get(entry.id)) is not None
        and (cell.file, cell.table) == (here.file, here.table)
        and not (ctx.rows and _header_only(entry))
    ]

    def line_of(cell: _Cell) -> int:  # the arm: its row, or its column
        return cell.row if ctx.rows else cell.col

    def place_of(cell: _Cell) -> int:  # where along the arm's line
        return cell.col if ctx.rows else cell.row

    chosen = {line_of(ctx.pos[ctx.units[role].id]) for role in _ROLES}
    lines = sorted(
        chosen
        | {
            line_of(cell)
            for _, cell in sheet
            if line_of(cell) > HEADER_LINE and (key is None or line_of(cell) in key.rows)
        }
    )
    counted = {
        line_of(cell): entry
        for entry, cell in sheet
        if line_of(cell) in lines and place_of(cell) == place_of(here) and _is_count(entry)
    }
    extra = [counted[n] for n in lines if n in counted and n not in chosen]
    none = [n for n in lines if n not in counted]
    total = _count(ctx.units["control"]) + _count(ctx.units["treatment"])
    totals = extra.pop() if len(extra) == 1 and _count(extra[0]) == total else None
    found: list[Problem | Question] = []
    if extra:
        values = ", ".join(counted[n].text for n in lines if n in counted)
        if key is None:
            text = _SEVERAL_ARMS.format(n=len(counted), values=values)
        else:
            text = _SEVERAL_ARMS_KEYED.format(
                n=len(counted), key=short_label(key.cells[0].text), values=values
            )
        found.append(Question(kind="ambiguous", path="counts.arms", text=text))
    if none:
        said = []
        for n in none:
            cells = sorted(
                ((place_of(cell), entry) for entry, cell in sheet if line_of(cell) == n),
                key=lambda item: item[0],
            )
            first = cells[0][1]
            if ctx.rows:  # the words of the row, or its first cell when it holds nothing else
                words = [entry.text for _, entry in cells if not _is_count(entry)]
                name = ", ".join(words) or first.text
            else:  # the header of the column
                name = ctx.parts(first)[0] or first.text
            said.append(
                _NO_COUNT.format(
                    what="Row" if ctx.rows else "Column",
                    name=short_label(name),
                    place=place(first),
                    along="column" if ctx.rows else "row",
                )
            )
        found.append(
            Question(kind="ambiguous", path="counts.arms", text=" ".join([*said, _ONE_AND_ONE]))
        )
    if found:
        raise _Stop(found)
    return totals


_END_OF_PLACE = re.compile(r", row [0-9]+, column [0-9]+$")


def _table_of(entry: Entry) -> tuple[str, str]:
    """The table that a table cell is in, a table inside a cell included: its file and the place
    of the table ('table 1', or 'table 1, row 2, column 4 > table 1' for one inside a cell)."""
    if _CSV_CELL.match(entry.location):
        return entry.file, "1"
    return entry.file, _END_OF_PLACE.sub("", entry.location)


def _other_tables(ctx: _Ctx) -> list[str]:
    """An assumption for each other table of the inputs, a table inside a cell included, that
    holds a whole count: it was left out, and it may hold one more arm."""
    chosen = _table_of(ctx.units["control"])
    counts: dict[tuple[str, str], list[Entry]] = {}
    for entry in ctx.ledger:
        if _kind(entry) == "cell" and _COUNT.fullmatch(entry.text) and _table_of(entry) != chosen:
            counts.setdefault(_table_of(entry), []).append(entry)
    return [
        f"another table with whole counts was left out ({found[0].id}, {found[0].file}, "
        f"{found[0].location})"
        for found in counts.values()
    ]


# What marks a sentence up, to be read as a person reads it. Every pattern is made so that a long
# run of its own characters (`<a<a<a`, `[[[[`, dashes) costs a pass over the run, not one for each
# of its characters.
_HTML_TAG = re.compile(r"</?[A-Za-z][^<>]*>")
# [text](address) is read as text; the address may hold one level of brackets of its own (a_(b)).
_LINK = re.compile(r"\[([^\[\]]*)\]\((?:[^()]|\([^()]*\))*\)")
# [1], [iv], [x]: a number, a letter or a box; [^note]: a footnote, whatever its label is.
_SQUARE_MARK = re.compile(r"\[(?:\^[^\[\]\s]+|[0-9a-z ]{1,4})\]")
_QUOTE_MARK = re.compile(r"""(?<![^\W_])["']|["'](?![^\W_])""")  # not the apostrophe inside a word
# One mark in front of the sentence, after the characters that start a line (`- `, `> `, `## `): a
# list number or letter (1) (1) a) (a) iv), a number of two levels or more (1.1, 1.2.3) or a number
# after a hash (#1); or a label of up to three words, letters, digits and hyphens, and a colon
# (Note:, Update:, Step 1:). (`1.` is no mark: the sentence is cut after it.) A name is read
# without its marks but keeps its label: `Plan: B` is the arm's name, not a label of `B`.
_LEADING_MARK = re.compile(r"[\W_]*?(?:[0-9]+(?:\.[0-9]+)+|[0-9a-z]{1,4}\)|#[0-9]+)")
_LEADING_LABEL = re.compile(r"[\W_]*?[0-9a-z][0-9a-z-]*(?:\s+[0-9a-z][0-9a-z-]*){0,2}:")
_MARK_ROUNDS = 4  # marks one behind the other (`## 1.1 Note:`) are cut one in each round


def _trimmed(text: str) -> str:
    """The text without the characters that are no letter or digit at either end, found by a scan
    from each end: a pattern anchored at the end costs the square of a long run of them."""
    start, end = 0, len(text)
    while start < end and not text[start].isalnum():
        start += 1
    while end > start and not text[end - 1].isalnum():
        end -= 1
    return text[start:end]


def _readings(text: str, labels: bool = True) -> list[str]:
    """A text, whose character references are written out, as a person reads it, without what
    marks it up: read as a quote is checked (emphasis and back ticks, zero-width characters, curly
    quotes and dashes), then without HTML tags, the address of a link, a strike-through, a number
    or a footnote in square brackets and the quote marks that stand around a word. Then come the
    readings of what stands in front: the text without the characters that are no letter or digit
    at either end (`## `, `> `, `* `, a full stop written U+3002, a check mark or another symbol),
    and again after each of at most four marks in front (a list mark, a number, a label). A label
    of up to three words may be the start of the clause itself (`Variant B: control`), so every
    one of these texts is a reading and none is the only one. A name written in square brackets
    (`Variant [A]`) is found only where they stay, so the text is also read with them. Labels are
    marks of a sentence only (`labels`)."""
    text = _normalise(text)
    text = _LINK.sub(r"\1", _HTML_TAG.sub(" ", text)).replace("~~", "")
    found = []
    for kept in dict.fromkeys((_SQUARE_MARK.sub(" ", text), text)):
        text = " ".join(_QUOTE_MARK.sub("", kept).split())
        found.append(_trimmed(text))
        for _ in range(_MARK_ROUNDS):
            mark = _LEADING_MARK.match(text) or (_LEADING_LABEL.match(text) if labels else None)
            shorter = _trimmed(text[mark.end() :] if mark else text)
            if shorter == text:
                break
            text = shorter
            found.append(text)
    return list(dict.fromkeys(found))


def _without_marks(text: str) -> str:
    """What a name comes to when every mark is taken off: its shortest reading, without a label."""
    return min(_readings(unescaped(text), labels=False), key=len)


# A statement of the control holds a control word. This look for one is cheap, so that the marks
# are taken off only the sentences that may hold it: a brief of 13 MB has 170,000 of them. A mark
# that is taken off (a star or a back tick: `con**trol**`) may stand inside the word; a word cut by
# the address of a link is not found.
_CONTROL_HINT = re.compile("|".join(r"[\W_]*".join(word) for word in CONTROL_WORDS))


def _may_hold_a_control_word(sentence: str) -> bool:
    return _CONTROL_HINT.search(_norm(sentence)) is not None


def _control_statements(ctx: _Ctx, names: dict[str, str]) -> list[tuple[Entry, str, str]]:
    """Every clause of the documents that says an arm is the control, in the order they stand:
    (the entry, the clause as it is written, the role of the arm it names). Each sentence of
    every prose entry, cut after its character references are written out, is read with the same
    closed forms as a quote is, after the marks that make it a heading, a quote, a list item,
    bold, a link or a tagged line are taken off."""
    found = []
    # A name is looked for as it is written, and as a sentence is read when that is something and
    # is not what the other arm's name reads as too: `Variant [A]` and `Variant [B]` both read as
    # `variant`, and `#1` as nothing, which any sentence of the form `Group = control` would match.
    read = {role: _without_marks(names[role]) for role in _ROLES}
    spelled = {
        role: {names[role], *({read[role]} - {"", read[_ROLES[1 - _ROLES.index(role)]]})}
        for role in _ROLES
    }
    for entry in ctx.ledger:
        if _kind(entry) != "prose":
            continue
        for sentence in sentences(unescaped(entry.text)):
            if not _may_hold_a_control_word(sentence):
                continue
            readings = _readings(sentence)
            found += [
                (entry, _clause(sentence), role)
                for role in _ROLES
                if any(control_clause_names(r, name) for r in readings for name in spelled[role])
            ]
    return found


def _control(ctx: _Ctx) -> tuple[str, Registered]:
    """Which arm is the control, from the table's own words or one clause of a document;
    never defaulted. A table and a clause that disagree, or clauses that name both arms, are a
    question. A clause of a document that the model did not quote still counts."""
    names = {role: ctx.arm(role).name for role in _ROLES}
    table = [role for role in _ROLES if any(_has_word(names[role], w) for w in CONTROL_WORDS)]
    evidence, cited = ctx.answer.control_evidence, ctx.ledger.get(ctx.answer.control_evidence.cite)
    clause: tuple[Entry, str, str] | None = None  # the entry, the clause, the arm it names
    if evidence.cite or evidence.quote:
        if cited is None or _kind(cited) != "prose":
            message = _NOT_A_PARAGRAPH.format(what="says which arm is the control")
            raise _Stop([_problem("control_evidence", message)])
        if not _found_in(evidence.quote, cited.text):
            raise _Stop([_problem("control_evidence", _NOT_VERBATIM)])
        named = [role for role in _ROLES if control_clause_names(evidence.quote, names[role])]
        if len(named) != 1:
            raise _Stop(
                [
                    _problem(
                        "control_evidence",
                        f"the quote is not one clause of the two forms {_FORMS} that names "
                        f"{names['control']!r} or {names['treatment']!r}; nothing else may stand "
                        "in it (a negation, a second arm, other words)",
                    )
                ]
            )
        clause = (cited, evidence.quote, named[0])
    said = [*([clause] if clause else []), *_control_statements(ctx, names)]
    for entry, quote, role in said:
        if role != said[0][2]:
            text = _CONTROL_STATED_TWICE.format(
                a=short_label(_clause(said[0][1])),
                a_at=place(said[0][0]),
                b=short_label(_clause(quote)),
                b_at=place(entry),
            )
            raise _Stop([Question(kind="ambiguous", path="counts.control", text=text)])
    clause = clause or (said[0] if said else None)
    if clause is not None:
        other = _ROLES[1 - _ROLES.index(clause[2])]
        if table == [other]:
            text = _CONTROL_CLASH.format(
                t=short_label(names[other]),
                x=short_label(names[clause[2]]),
                quote=short_label(clause[1]),
            )
            raise _Stop([Question(kind="ambiguous", path="counts.control", text=text)])
        decided = clause[2]
    elif len(table) == 1:
        decided = table[0]
    else:
        text = _WHICH_CONTROL.format(
            a=short_label(names["control"]), b=short_label(names["treatment"])
        )
        raise _Stop([Question(kind="ambiguous", path="counts.control", text=text)])
    by_brief = clause is not None and table != [clause[2]]
    if decided != "control":
        says = "the brief" if by_brief else "the table"
        raise _Stop(
            [
                _problem(
                    "control",
                    f"you chose {names['control']!r} as the control, but {says} says "
                    f"{names[decided]!r} is; the sign of every difference depends on it",
                )
            ]
        )
    if by_brief and clause is not None:
        entry, quote, _ = clause
        line = f"control: the brief says {quote!r} ({entry.id})"
        return line, Registered(
            path="counts.control",
            value=names["control"],
            kind="document",
            cites=(entry.id,),
            quote=quote,
        )
    line = f"control: the table calls it {names['control']!r}"
    return line, Registered(
        path="counts.control", value=names["control"], kind="document", cites=(), quote=""
    )


def _rates(ctx: _Ctx) -> list[str]:
    """A rate cell that the model cites must be what the counts give, at its decimals."""
    found: list[Problem | Question] = []
    lines: list[str] = []
    for role in _ROLES:
        cite = ctx.arm(role).rate_cite
        if not cite:
            continue
        rate, units, successes = ctx.ledger.get(cite), ctx.units[role], ctx.successes[role]
        shape = None if rate is None else _RATE.fullmatch(rate.text)
        if rate is None or shape is None or rate not in ctx.line(role):
            found.append(
                _problem(
                    f"{role}.rate",
                    f"{cite!r} is not a cell on this arm's line that holds a plain number or "
                    "percentage (0.042 or 4.2%); cite the table's own rate cell of this arm, or "
                    "leave it empty",
                )
            )
            continue
        shown, scale = Decimal(shape[1]), Decimal(100 if shape[2] else 1)
        places = Decimal(1).scaleb(-len(shape[1].partition(".")[2]))  # the cell's own decimals
        share = Decimal(_count(successes)) / Decimal(_count(units)) * scale
        if share.quantize(places, ROUND_HALF_UP) != shown:
            found.append(
                _problem(
                    f"{role}.rate",
                    f"the table's own rate {rate.text!r} ({rate.id}) is not what {successes.id} "
                    f"({successes.text!r}) out of {units.id} ({units.text!r}) gives; the cells "
                    "chosen may be the wrong columns (assigned against analysed, for instance), "
                    "or the cited cell is not the rate of these counts",
                )
            )
        else:
            where = f"{rate.id}, {rate.location}"
            lines.append(f"{role}: the table's own rate cell ({where}) agrees with the counts")
    if found:
        raise _Stop(found)
    return lines or ["no rate cell was cited to corroborate the counts"]


def _metric(ctx: _Ctx, key: _Key | None) -> Registered:
    """A success is a unit counted once, said in a quote of the cited entry."""
    claim = ctx.answer.metric
    if claim.successes_are != "units":
        text = _UNITS_OR_EVENTS.format(
            line="column" if ctx.rows else "row",
            header=short_label(ctx.heading(ctx.successes["control"])),
        )
        raise _Stop([Question(kind="ambiguous", path="counts.metric", text=text)])
    entry = ctx.ledger.get(claim.cite)
    if entry is not None and entry.trust == "read-from-image":
        text = _IMAGE_ONLY_METRIC.format(place=place(entry))
        raise _Stop([Question(kind="image_only", path="counts.metric", text=text)])
    found: list[Problem | Question] = []
    if entry is None:
        found.append(_problem("metric", f"{claim.cite!r} is not in the ledger"))
    elif not _found_in(claim.quote, entry.text, entry.label):
        found.append(
            _problem(
                "metric",
                "successes_are 'units' needs a quote that says what a success is and is a "
                "verbatim snippet, of at least 8 characters, of the text or label of the cited "
                "entry",
            )
        )
    arm_rows = {(c.file, c.table, c.row) for c in (ctx.pos[e.id] for e in ctx.units.values())}
    here = None if entry is None else ctx.pos.get(entry.id)
    if key is not None and entry is not None and here is not None:
        if (here.file, here.table, here.row) not in arm_rows:
            found.append(
                _problem(
                    "metric",
                    f"{entry.id} is a cell of another row; with a key, a cell that says what a "
                    "success is must be on the row of an arm.",
                )
            )
    if found:
        raise _Stop(found)
    assert entry is not None
    return Registered(
        path="counts.metric", value="units", kind="document", cites=(entry.id,), quote=claim.quote
    )


def _allocation(ctx: _Ctx) -> tuple[tuple[float, float] | None, Registered | None]:
    """The split is read by code from a clause of a document, never from a table. A split
    that a document states and the model leaves out is a problem; two documents (or two sentences)
    that state different splits are a question. Of the sentences the model did not quote, only
    those that say how players were split count as a statement (`_states_the_split`): a split
    that is not seen is read only when the model quotes it."""
    claim = ctx.answer.allocation
    names = (ctx.answer.control.name, ctx.answer.treatment.name)
    stated = [
        (entry, _clause(sentence), shares)
        for entry in ctx.ledger
        if _kind(entry) == "prose"
        for sentence in sentences(entry.text)
        if (shares := allocation_shares(sentence, *names)) is not None
        and _states_the_split(sentence, *names)
    ]
    if not (claim.cite or claim.quote):
        if stated:
            first, sentence, _ = stated[0]
            message = (
                f"{first.id} states a split ({sentence!r}); cite it as the allocation (an empty "
                "claim means that no document states one)"
            )
            raise _Stop([_problem("allocation", message)])
        return None, None
    entry = ctx.ledger.get(claim.cite)
    if entry is None or _kind(entry) != "prose":
        message = _NOT_A_PARAGRAPH.format(what="states the split")
        raise _Stop([_problem("allocation", message)])
    if not _found_in(claim.quote, entry.text):
        raise _Stop([_problem("allocation", _NOT_VERBATIM)])
    shares = allocation_shares(claim.quote, *names)
    if shares is None:
        raise _Stop(
            [
                _problem(
                    "allocation",
                    "the clause states no split that this tool reads: a split such as 50/50 or "
                    "90/10 (an unequal one needs both arm names, each written once and in the "
                    "order of the numbers; an arm whose last word is A (A, Variant A) is read only "
                    "when the clause writes a capital A, as in Variant A, never a "
                    "lower-case a, which is the article: write both arm names as the table "
                    "writes them, the last letter A capital (Variant A and Variant B), or rename "
                    "the arm, for example alpha), two percentages that sum to 100%, or 1/2; leave "
                    "the claim empty when no clause of a document states one",
                )
            ]
        )
    for other, sentence, other_shares in stated:
        if other_shares != shares:
            text = _SPLIT_STATED_TWICE.format(
                a=short_label(_clause(claim.quote)),
                a_at=place(entry),
                b=short_label(sentence),
                b_at=place(other),
            )
            raise _Stop([Question(kind="ambiguous", path="counts.allocation", text=text)])
    value = f"{shares[0]:g}/{shares[1]:g}"
    registered = Registered(
        path="counts.allocation", value=value, kind="document", cites=(entry.id,), quote=claim.quote
    )
    return shares, registered


def _check(answer: CountsAnswer, ledger: Ledger) -> CountsCheck:
    _status(answer)
    units, successes = _cells(answer, ledger)
    pos = {entry.id: cell for entry in ledger if (cell := _cell(entry)) is not None}
    rows = _layout(units, successes, pos)
    ctx = _Ctx(answer=answer, ledger=ledger, units=units, successes=successes, pos=pos, rows=rows)
    _labels(ctx)
    _names(ctx)
    key = _key(ctx)
    totals = _arms(ctx, key)
    control_line, control = _control(ctx)
    rate_lines = _rates(ctx)
    metric = _metric(ctx, key)
    shares, allocation = _allocation(ctx)
    assumptions = [
        *([f"a totals line ({totals.id}, {totals.location}) was left out"] if totals else []),
        *_other_tables(ctx),
        *_other_values(key),
        control_line,
        *rate_lines,
    ]
    registered = [
        Registered(
            path=f"counts.{role}.{what}",
            value=cell.text,
            kind="document",
            cites=(cell.id,),
            quote="",
        )
        for role in _ROLES
        for what, cell in (("units", units[role]), ("successes", successes[role]))
    ]
    if key is not None:
        registered.append(
            Registered(
                path="counts.key",
                value=key.cells[0].text,
                kind="document",
                cites=(key.cells[0].id, key.cells[1].id, key.evidence.id),
                quote=key.sentence,
            )
        )
    registered += [control, metric] + ([allocation] if allocation else [])
    return CountsCheck(
        problems=(),
        questions=(),
        control=CountsArm(
            name=answer.control.name,
            units=_count(units["control"]),
            successes=_count(successes["control"]),
        ),
        treatment=CountsArm(
            name=answer.treatment.name,
            units=_count(units["treatment"]),
            successes=_count(successes["treatment"]),
        ),
        allocation=shares,
        registered=tuple(registered),
        assumptions=tuple(assumptions),
    )


def _other_values(key: _Key | None) -> list[str]:
    if key is None:
        return []

    def shown(values: tuple[str, ...]) -> str:
        text = ", ".join(repr(value) for value in values[:MAX_KEY_VALUES_SHOWN])
        more = len(values) - MAX_KEY_VALUES_SHOWN
        return f"{text} and {more} more" if more > 0 else text

    return [
        *(
            [
                f"the table also holds rows under other values of the key's column "
                f"({shown(key.others)}); they were left out"
            ]
            if key.others
            else []
        ),
        *(
            [f"the brief also names other values of the key's column ({shown(key.named)})"]
            if key.named
            else []
        ),
    ]


def check_counts(answer: CountsAnswer, ledger: Ledger) -> CountsCheck:
    """Apply the counts rules and return what they prove: four whole counts in one table, two
    named arms, the control, the split and what a success is as the brief writes them, and a
    stated rate that agrees with the counts. Which count column is the denominator, and whether a
    success is a unit, are left to the person who reads the report. No Referee name, no
    statistics."""
    try:
        return _check(answer, ledger)
    except _Stop as stop:
        return CountsCheck(
            problems=tuple(item for item in stop.found if isinstance(item, Problem)),
            questions=tuple(item for item in stop.found if isinstance(item, Question)),
            control=None,
            treatment=None,
            allocation=None,
            registered=(),
            assumptions=(),
        )


def _unresolved(problem: Problem, ledger: Ledger) -> str:
    """What the analyst reads when the model did not settle a problem: its place and message,
    ending in a full stop, and what to write or ask for, chosen by the place of the problem. The
    message is scrubbed: a sentence that a model wrote does not reach the report, and each id
    is the file and place of its cell."""
    message = scrubbed(problem.message, ledger).rstrip(" .;:,")
    ask = _ASK_BY_PLACE.get(problem.where.rpartition(".")[2], _ASK_COLUMNS)
    return f"{problem.where}: {message}. {ask}"


def run_counts_mapping(
    ledger: Ledger,
    proposer: Proposer,
    *,
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> CountsOutcome:
    """Run the counts task through the repair loop; problems left at the end become questions."""
    checks: list[CountsCheck] = []

    def check(answer: CountsAnswer) -> tuple[Problem, ...]:
        checks.append(check_counts(answer, ledger))
        return checks[-1].problems

    result = run_with_repairs(
        build_request(ledger),
        proposer,
        parse=parse_counts_answer,
        check=check,
        max_repairs=max_repairs,
        on_attempt=on_attempt,
    )
    left = tuple(
        Question(kind="unresolved", path="counts", text=_unresolved(problem, ledger))
        for problem in result.problems
    )
    final = replace(checks[-1], problems=(), questions=(*checks[-1].questions, *left))
    return CountsOutcome(check=final, log=result.log)
