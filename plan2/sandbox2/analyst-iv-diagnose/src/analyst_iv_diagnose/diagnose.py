"""The pipeline: read, premise, compute, gates, draft, verify, report.

`prepare` is the part that needs no model: the files, the header, the windows, the breakdown, the
checks, the arithmetic, the ledger and the gates. `run_diagnosis` asks the model its two questions
when it has one (the quotes of the brief, then the draft, which the checks verify, repair and trim),
puts what it gets into the `Diagnosis` that the report prints and looks at the final text before
anything is written.

A run that cannot go on for want of answers stops where it is. The `Prepared` that it returns holds
what exists by then and the questions; its ledger holds the parsed entries and the lines of the
header, and nothing after the stop has been computed.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Final

from analyst_iv.proposers import Proposer

from analyst_iv_diagnose.computed_table import (
    Computed,
    change_texts,
    facts,
    segment_names,
    total_ranges,
    withheld_ids,
)
from analyst_iv_diagnose.decompose import analyse
from analyst_iv_diagnose.draft import closed_sets
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.events import candidates, coverage, relations
from analyst_iv_diagnose.gates import Gates, blockers_printed, compute_gates, gate_facts
from analyst_iv_diagnose.header import Header, HeaderRead, leading_header, read_header
from analyst_iv_diagnose.inputs import Inputs, Role, read_inputs
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.lifecycle import transitions
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.periods import Windows, build_windows
from analyst_iv_diagnose.premise import Premise, PremiseQuotes, read_premise, run_premise
from analyst_iv_diagnose.problems import Question, QuestionKind
from analyst_iv_diagnose.quality import Check, run_checks, window_shape_questions
from analyst_iv_diagnose.rank import Direction, Kind, OnsetResult, find_onset, series_range
from analyst_iv_diagnose.readers.breakdown import Breakdown, read_breakdown
from analyst_iv_diagnose.readers.changelog import Event, read_changelog
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.repair import Attempt, AttemptLog
from analyst_iv_diagnose.report import Diagnosis, Status, missing_blockers, render_markdown
from analyst_iv_diagnose.tables import blocker_line, free_text_notice
from analyst_iv_diagnose.verify import run_draft

LEDGER_CHARACTERS: Final[int] = 400_000  # the most that the rendered ledger may hold

_NEEDS_AGGREGATION: Final = Question(
    kind="missing",
    path="header.aggregation",
    text="the header has no aggregation; give how a window's value is made from the table"
    " (sum, mean or as_given)",
)
# The refusals of `analyse` that a table or a header answers with a question, not an error: how
# the text of a refusal begins, and the kind and the path of the question it becomes.
_ASKED: Final[tuple[tuple[str, QuestionKind, str], ...]] = (
    ("the denominator of ", "data", "breakdown"),
    ("the first step of ", "data", "breakdown"),
    ("a funnel has at most ", "data", "header.funnel_steps"),
    ("a funnel breakdown needs funnel_steps", "missing", "header.funnel_steps"),
)


@dataclass(frozen=True, kw_only=True)
class DiagnoseRequest:
    """What the command line asked for."""

    paths: Mapping[Role, str | Path]
    current: str | None  # --current and --base give the windows instead of the header keys
    base: str | None
    no_model: bool
    max_repairs: int


@dataclass(frozen=True, kw_only=True)
class DiagnoseResult:
    """The run's outcome; an input error, a bug or a model failure is raised, not returned."""

    status: Status
    diagnosis: Diagnosis
    questions: tuple[Question, ...]


@dataclass(frozen=True, kw_only=True)
class Prepared:
    """The first half of the pipeline: everything up to and including the gates, no model."""

    inputs: Inputs
    header: Header | None  # None when questions stop the run
    windows: Windows | None
    breakdown: Breakdown | None  # None for a retention headline
    checks: tuple[Check, ...]
    computed: Computed | None
    ledger: Ledger
    gates: Gates | None
    questions: tuple[Question, ...]


def prepare(request: DiagnoseRequest, premise: PremiseQuotes | None = None) -> Prepared:
    """Read, compute and gate without a model.

    `premise`, the accepted quotes of the brief, is read against the headline and its segments
    into the premise entries of the ledger; without it the ledger holds none.
    """
    inputs = read_inputs(request.paths)
    read = _read_header(inputs, request)
    parsed = inputs.ledger.extended(read.facts)
    stopped = Prepared(
        inputs=inputs,
        header=None,
        windows=None,
        breakdown=None,
        checks=(),
        computed=None,
        ledger=parsed,
        gates=None,
        questions=read.questions,
    )
    header = read.header
    if header is None:
        return stopped
    stopped = replace(stopped, header=header)
    windows = build_windows(header.current, header.base, header.basis)
    if windows is None:
        return replace(stopped, questions=window_shape_questions(header))
    stopped = replace(stopped, windows=windows)
    _refuse_roles(header, request)
    breakdown = read_breakdown(inputs.tables["breakdown"], header)
    stopped = replace(stopped, breakdown=breakdown)
    if breakdown.kind == "additive" and header.aggregation is None:
        return replace(stopped, questions=(_NEEDS_AGGREGATION,))
    events = read_changelog(inputs.tables["changelog"]) if "changelog" in inputs.tables else None
    players = read_players(inputs.tables["players"]) if "players" in inputs.tables else None
    checks = run_checks(
        header,
        windows,
        breakdown,
        changelog=events,
        players=None if players is None else players[0],
    )
    stopped = replace(stopped, checks=checks)
    try:
        analysis = analyse(breakdown, windows, header)
    except ValueError as error:  # the table cannot give what the header asks of it
        for start, kind, path in _ASKED:
            if str(error).startswith(start):
                return replace(
                    stopped, questions=(Question(kind=kind, path=path, text=str(error)),)
                )
        raise InputError(str(error)) from error
    computed = Computed(
        header=header,
        windows=windows,
        checks=checks,
        movements=(analysis.movement,),
        additive=analysis.additive,
        ratio=analysis.ratio,
        total_effects=analysis.effects,
        funnel=analysis.funnel,
        daily=analysis.daily,
        denominators=analysis.denominators,
        lifecycle=None if players is None else transitions(*players, windows),
    )
    if events:
        computed = _with_log(computed, events)
    if premise is not None:
        computed = replace(computed, premise=_read_premise(premise, computed))
    ledger = parsed.extended(facts(computed))
    ledger = ledger.withhold(withheld_ids(ledger, computed))
    gates = compute_gates(
        ledger, header=header, events=events or (), has_brief="brief" in request.paths
    )
    ledger = ledger.extended(gate_facts(gates))
    size = len(ledger.render())
    if size > LEDGER_CHARACTERS:
        return replace(stopped, questions=(_too_large(ledger, size),))
    return replace(stopped, computed=computed, ledger=ledger, gates=gates)


def run_diagnosis(
    request: DiagnoseRequest,
    proposer: Proposer | None = None,
    *,
    on_attempt: Callable[[str], None] | None = None,
) -> DiagnoseResult:
    """Run the whole pipeline; no proposer or no_model skips the premise and the draft.

    The premise is asked only when a brief was given, and the draft whenever the files give no
    question. `on_attempt` is given one line of progress as each model attempt ends."""
    model = None if request.no_model else proposer
    prepared = prepare(request)
    logs: tuple[AttemptLog, ...] = ()
    stopped = prepared.header is None or prepared.gates is None  # a question stops the run
    if model is not None and "brief" in request.paths and not stopped:
        quotes, log = run_premise(
            prepared.inputs.ledger,
            model,
            metric=prepared.header.metric,
            max_repairs=request.max_repairs,
            on_attempt=_progress("mapping", on_attempt),
        )
        prepared, logs = prepare(request, quotes), (log,)
    closed = kept = None
    dropped = ()
    if model is not None and prepared.header is not None and prepared.gates is not None:
        closed = closed_sets(
            prepared.ledger, prepared.header, prepared.gates, has_brief="brief" in request.paths
        )
        outcome = run_draft(
            prepared.ledger,
            prepared.gates,
            closed,
            model,
            max_repairs=request.max_repairs,
            on_attempt=_progress("draft", on_attempt),
        )
        kept, dropped, logs = outcome.kept, outcome.dropped, (*logs, outcome.log)
    diagnosis = Diagnosis(
        header=prepared.header,
        records=prepared.inputs.records,
        ledger=prepared.ledger,
        computed=prepared.computed,
        gates=prepared.gates,
        closed=closed,
        kept=kept,
        dropped=dropped,
        questions=prepared.questions,
        logs=logs,
        parameters=PARAMETERS,
        no_model=model is None,
        notes=prepared.inputs.notes,
    )
    if prepared.gates is not None:
        must_hold = tuple(blocker_line(blocker) for blocker in blockers_printed(prepared.gates))
        if kept is not None and any(s.action == "product_action" for s in kept.sentences):
            must_hold += (free_text_notice(),)  # the notice stands beside a free-text action
        lost = missing_blockers(render_markdown(diagnosis), must_hold)
        if lost:
            raise RuntimeError(
                f"the final text leaves out {len(lost)} line(s) it must print: {lost}"
            )
    status: Status = "needs_answers" if prepared.questions else "trimmed" if dropped else "ok"
    return DiagnoseResult(status=status, diagnosis=diagnosis, questions=prepared.questions)


def _progress(stage: str, say: Callable[[str], None] | None) -> Callable[[Attempt], None] | None:
    """The callback of one model task: the line that Provenance prints for the attempt too."""
    if say is None:
        return None

    def line(attempt: Attempt) -> None:
        found = len(attempt.problems)
        outcome = f"{found} problem(s) to repair" if found else "no problems"
        say(f"{stage} attempt {attempt.number}: {outcome}")

    return line


def _read_header(inputs: Inputs, request: DiagnoseRequest) -> HeaderRead:
    """The header file's lines, else the leading lines of the brief, else no lines at all."""
    flags = {
        key: value
        for key, value in (("current", request.current), ("base", request.base))
        if value is not None
    }
    if "header" in request.paths:
        text, source = inputs.texts["header"], Path(request.paths["header"]).name
    elif "brief" in request.paths:
        text, _ = leading_header(inputs.texts["brief"])
        source = f"{Path(request.paths['brief']).name} (leading lines)"
    else:
        text, source = "", "header"
    return read_header(text, source=source, flags=flags)


def _with_log(computed: Computed, events: tuple[Event, ...]) -> Computed:
    """The run with its change log: the events, the range of each series that an event's scope
    names, and, for an additive headline on 7-day windows that is beyond all earlier changes, the
    relations and the candidates. An onset is searched in the direction of the headline's change."""
    movement = computed.movements[0]
    kind: Kind = "additive" if movement.kind == "additive" else "rate"
    day_grain = computed.windows.basis == "week_over_week"
    ranges = []
    for seg in dict.fromkeys(event.scope.text() for event in events):
        # the total has its range already, and a scope of two dimensions names no series
        if seg == "all" or seg not in computed.daily:
            continue
        rates = computed.denominators.get(seg) if kind == "rate" else None
        try:
            ranges.append(
                series_range(
                    movement.metric,
                    "W1",
                    seg,
                    kind,
                    computed.daily[seg],
                    computed.windows,
                    denominators=rates,
                    with_onset=day_grain,
                )
            )
        except ValueError:  # a day missing, an older window of 0
            continue
    computed = replace(
        computed, events=events, coverage=coverage(events), ranges=(*computed.ranges, *ranges)
    )
    head = next((r for r in total_ranges(computed) if r.win == "W1"), None)
    if kind != "additive" or not day_grain or head is None or head.rank.position != "beyond_all":
        return computed
    way: Direction = "fall" if head.rank.current < 0 else "rise"
    onsets: dict[str, OnsetResult] = {"all": head.onset} if head.onset is not None else {}
    for found in ranges:
        onsets[found.seg] = find_onset(computed.daily[found.seg], computed.windows, direction=way)
    related = relations(events, computed.windows, computed.additive, onsets)
    return replace(
        computed,
        relations=related,
        candidates=candidates(events, computed.windows, onsets, related),
    )


def _read_premise(quotes: PremiseQuotes, computed: Computed) -> Premise:
    """The quotes read against the headline's change, the segments that the ledger holds and the
    events of the log. The retention change is passed when the run computes it."""
    change_pct, change = change_texts(computed.movements[0])
    return read_premise(
        quotes,
        metric=computed.header.metric,
        change_pct=change_pct,
        change=change,
        segments=segment_names(computed),
        events=tuple((event.id, event.name) for event in computed.events),
        retention_metric=None,
        retention_change_pp=None,
    )


def _refuse_roles(header: Header, request: DiagnoseRequest) -> None:
    """The files that were given against the files that the header's headline reads."""
    if header.headline == "retention":
        if "breakdown" in request.paths:
            raise InputError(
                "a breakdown is not read when the headline is retention; leave out --breakdown"
            )
        if "retention" not in request.paths:
            raise InputError("headline: retention needs --retention FILE")
    elif "breakdown" not in request.paths:
        raise InputError(
            "a breakdown is needed: pass --breakdown FILE"
            " (or set headline: retention in the header and pass --retention FILE)"
        )


def _too_large(ledger: Ledger, size: int) -> Question:
    """The Question of a ledger over its limit: the files that hold it, the largest first."""
    sizes: dict[str, int] = {}
    for entry, line in zip(ledger, ledger.render().split("\n"), strict=True):
        sizes[entry.file] = sizes.get(entry.file, 0) + len(line)
    parts = ", ".join(
        f"{file} ({characters:,} characters)"
        for file, characters in sorted(sizes.items(), key=lambda part: -part[1])
    )
    return Question(
        kind="data",
        path="ledger",
        text=f"the ledger renders to {size:,} characters and the limit is {LEDGER_CHARACTERS:,};"
        f" collapse the largest parts: {parts}",
    )
