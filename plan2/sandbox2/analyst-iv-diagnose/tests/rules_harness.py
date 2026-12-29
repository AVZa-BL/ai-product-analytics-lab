"""The harness of the rules' rows: one example sentence, typed as a model would type it, run
through every check that exists, and judged against the row.

A row is a JSON record in tests/data/rules (the keys are in ROW_KEYS). Its sentence is written
the way the model answers (the JSON that `draft.parse_report` reads), with two differences that
keep the rows readable: a cite is the location of an entry, never its id, and `expect` is null
when the sentence has none. The harness turns each location into the id that the ledger of the
row's fixture gives it, so a row whose entry does not exist yet fails loudly, and it refuses a
value outside the closed sets of the run (an error, not a Fail), as the parser would.

The harness imports nothing from slice 1. The checks it runs are found by name: a module
`verify_<name>` that exists is run, and one that does not exist yet is not.
"""

from __future__ import annotations

import dataclasses
import functools
import importlib
import importlib.util
import inspect
import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

from analyst_iv_diagnose import draft, repair
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.gates import ACTIONS, Gates, compute_gates, gate_facts
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.periods import Windows
from analyst_iv_diagnose.premise import PremiseQuotes
from analyst_iv_diagnose.problems import Problem
from analyst_iv_diagnose.readers.changelog import Event
from tests import recipes
from tests.case_data import file_set

DATA: Final = Path(__file__).parent / "data" / "rules"
ROW_KEYS: Final = (
    "id",
    "ok",
    "why",
    "section",
    "kind",
    "text",
    "cites",
    "metric",
    "windows",
    "segment",
    "event",
    "age",
    "cause_kind",
    "predicts",
    "check",
    "action",
    "expect",
    "fixture",
    "others",
    "prior",
)
# The checks, in the order a report meets them.
CHECKS: Final = ("evidence", "figures", "binding", "claims", "gates", "reasons")
# The typed fields that a row carries as the model writes them, and that no row leaves out.
_TYPED: Final = (
    "section",
    "kind",
    "metric",
    "windows",
    "segment",
    "event",
    "age",
    "cause_kind",
    "predicts",
    "check",
    "action",
)
_NO_EXPECT: Final = dict.fromkeys(
    ("metric", "segment", "relation", "within_days", "share_percent", "duration_weeks"), "none"
)
# The brief of the case, as the premise step quotes it: all five in its second paragraph.
_QUOTES: Final = PremiseQuotes(
    size="fell 8% week over week",
    direction="fell 8% week over week",
    segment="iOS looks worst",
    cause="the new tutorial that shipped in iOS 3.4 caused it",
    other_metric="D1 retention also looks down",
    paragraph_of=dict.fromkeys(("size", "direction", "segment", "cause", "other_metric"), 2),
)


def load_rows() -> dict[str, dict[str, Any]]:
    """Every row of every file, under the name `file:number:label` that its test carries."""
    rows: dict[str, dict[str, Any]] = {}
    for path in sorted(DATA.glob("*.json")):
        for number, row in enumerate(json.loads(path.read_text()), start=1):
            label = f"{row['id']}-{'pass' if row['ok'] else 'fail'}"
            rows[f"{path.stem}:{number}:{label}"] = row
    return rows


@dataclass(frozen=True, kw_only=True)
class Fixture:
    """A fixture as the checks see it: the ledger, the closed sets, the header, gates, windows and
    the events of the log (the gates are read from the ledger again after a recipe edits it)."""

    ledger: Ledger
    closed: draft.ClosedSets
    header: Header
    gates: Gates
    windows: Windows
    events: tuple[Event, ...]


def _run(data: recipes.Data) -> Fixture:
    request = DiagnoseRequest(
        paths=data.files,
        current=data.current,
        base=data.base,
        no_model=True,
        max_repairs=repair.DEFAULT_MAX_REPAIRS,
    )
    run = prepare(request, _QUOTES)
    if run.header is None or run.gates is None or run.windows is None:
        raise recipes.RecipeError("the files of the fixture give questions, not a run")
    closed = draft.closed_sets(run.ledger, run.header, run.gates, has_brief=True)
    return Fixture(
        ledger=run.ledger,
        closed=closed,
        header=run.header,
        gates=run.gates,
        windows=run.windows,
        events=run.computed.events,
    )


@functools.cache
def fixture(name: str) -> Fixture:
    """The fixture of this name, built once per process: the case, a data recipe's files run
    through the pipeline, or a ledger recipe applied to the fixture it starts from."""
    if name == "case":
        return _run(recipes.Data(files=file_set("B")))
    if name in recipes.DATA:
        return _run(recipes.DATA[name]())
    recipe = recipes.LEDGER[name]
    base = fixture(recipe.base)
    header = base.header
    if recipe.headline == "retention":  # a header of a retention headline names its metric
        assert header.retention is not None
        header = dataclasses.replace(header, headline="retention", metric=header.retention.metric)
    ledger = recipes.apply(base.ledger, recipe, windows=base.windows)
    # The gates read the ledger and the header, so a recipe that moves what they read moves them,
    # and the `gate` entries say what the new gates say.
    gates = compute_gates(ledger, header=header, events=base.events, has_brief=True)
    say = tuple(recipes.Put(location=fact.location, text=fact.text) for fact in gate_facts(gates))
    ledger = recipes.apply(ledger, recipes.LedgerRecipe(put=say), windows=base.windows)
    closed = draft.closed_sets(ledger, header, gates, has_brief=True)
    return dataclasses.replace(base, ledger=ledger, closed=closed, gates=gates, header=header)


def id_of(ledger: Ledger, location: str) -> str:
    found = [entry.id for entry in ledger if entry.location == location]
    if len(found) != 1:
        raise LookupError(f"{len(found)} entries at {location!r}: a cite names exactly one")
    return found[0]


def _written(**fields: Any) -> dict[str, Any]:
    """One sentence as the model answers: every typed field unused, then what `fields` gives."""
    unused = dict.fromkeys(_TYPED, "none")
    return {**unused, "text": "x", "cites": [], "expect": dict(_NO_EXPECT), **fields}


def typed(row: Mapping[str, Any]) -> draft.DraftReport:
    """The draft of a row: the other sentence, the earlier ones, then the row's own, last.

    `others` are the cites of one more describing sentence, and `prior` the earlier `investigate`
    sentences as `[action, cause_kind, check, segment]` (a fifth word, `dropped`, leaves one out,
    and any other fifth word is its text, which is `Read the <source> for <segment>: x` else);
    both are context for a rule and are written with no other field in use."""
    fx = fixture(row["fixture"])

    def ids(locations: Sequence[str]) -> list[str]:
        return [id_of(fx.ledger, location) for location in locations]

    cites = ids(row["cites"])
    context = []
    if row["others"]:
        context.append(_written(section="what_moved", kind="describes", cites=ids(row["others"])))
    for action, cause_kind, check, segment, *more in row["prior"]:
        if more != ["dropped"]:
            source = check.partition(" ")[2].replace("_", " ")
            values = [pair.partition("=")[2] for pair in segment.split(";") if "=" in pair]
            label = " ".join(values) or "the total"
            context.append(
                _written(
                    section="recommendations",
                    kind="hypothesis",
                    text=more[0] if more else f"Read the {source} for {label}: x",
                    cites=cites,
                    action=action,
                    cause_kind=cause_kind,
                    check=check,
                    segment=segment,
                )
            )
    own = {key: row[key] for key in (*_TYPED, "text")}
    own |= {"cites": cites, "expect": row["expect"] or dict(_NO_EXPECT)}
    # An action that the gates of this run do not allow is for a rule to refuse, not the schema.
    closed = dataclasses.replace(fx.closed, actions=ACTIONS)
    return draft.parse_report(json.dumps({"sentences": [*context, own]}), closed)


def checks(names: Sequence[str] = CHECKS) -> list[tuple[str, Callable[..., tuple[Problem, ...]]]]:
    """The checks among `names` whose module exists, as `(name, check_<name>)`."""
    found = []
    for name in names:
        module = f"analyst_iv_diagnose.verify_{name}"
        if importlib.util.find_spec(module) is not None:
            found.append((name, getattr(importlib.import_module(module), f"check_{name}")))
    return found


def run(row: Mapping[str, Any]) -> tuple[Problem, ...]:
    """The problems that the existing checks give the row's sentence (the last of its draft)."""
    fx = fixture(row["fixture"])
    report = typed(row)
    available = {"report": report, "ledger": fx.ledger, "closed": fx.closed, "gates": fx.gates}
    problems: list[Problem] = []
    for _, check in checks():
        wanted = inspect.signature(check).parameters
        problems += check(**{name: available[name] for name in wanted})
    return tuple(p for p in problems if p.where == report.sentences[-1].id)


def refusal(row: Mapping[str, Any], problems: Sequence[Problem]) -> str | None:
    """Why the row is not met, or None when it is: a Pass row has no problem, and a Fail row has
    one whose code and message begin with the row's `why` (the whole code, not its first letters).
    """
    said = [f"{problem.code} {problem.message}" for problem in problems]
    if row["ok"]:
        return "a Pass row gave problems: " + "; ".join(said) if said else None
    if any(line.startswith(row["why"]) for line in said):
        return None
    return f"no problem begins with {row['why']!r}; the problems are: {said}"
