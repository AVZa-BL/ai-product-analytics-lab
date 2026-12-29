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
from fractions import Fraction
from pathlib import Path
from typing import Final

from analyst_iv.proposers import Proposer

from analyst_iv_diagnose.cohorts import (
    cell_state,
    event_contrast,
    installs,
    older_cells,
    retention_cells,
    retention_range,
)
from analyst_iv_diagnose.computed_table import (
    FILE,
    Computed,
    change_texts,
    facts,
    segment_names,
    total_ranges,
    withheld_ids,
)
from analyst_iv_diagnose.decompose import (
    Movement,
    RatioSplit,
    analyse,
    movement,
    ratio_splits,
)
from analyst_iv_diagnose.draft import closed_sets
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.events import candidates, coverage, relations
from analyst_iv_diagnose.gates import Gates, blockers_printed, compute_gates, gate_facts
from analyst_iv_diagnose.header import Header, HeaderRead, leading_header, read_header
from analyst_iv_diagnose.inputs import Inputs, Role, read_inputs
from analyst_iv_diagnose.ledger import Ledger
from analyst_iv_diagnose.lifecycle import transitions
from analyst_iv_diagnose.locations import family_of
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.periods import Windows, build_windows
from analyst_iv_diagnose.premise import Premise, PremiseQuotes, read_premise, run_premise
from analyst_iv_diagnose.problems import Question, QuestionKind
from analyst_iv_diagnose.quality import Check, run_checks, window_shape_questions
from analyst_iv_diagnose.rank import (
    Direction,
    Kind,
    OnsetResult,
    SeriesRange,
    find_onset,
    rank_changes,
    series_range,
)
from analyst_iv_diagnose.readers.breakdown import TOTAL, Breakdown, Row, read_breakdown
from analyst_iv_diagnose.readers.changelog import Event, read_changelog
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.retention import RetentionTable, read_retention
from analyst_iv_diagnose.repair import Attempt, AttemptLog
from analyst_iv_diagnose.report import Diagnosis, Status, missing_blockers, render_markdown
from analyst_iv_diagnose.tables import blocker_line, free_text_notice
from analyst_iv_diagnose.verify import run_draft

LEDGER_CHARACTERS: Final[int] = 400_000  # the most that the rendered ledger may hold

_NEEDS_RETENTION: Final = Question(
    kind="missing",
    path="header.retention.metric",
    text="the header has no retention keys; give retention.metric and what a retained install is"
    " (retention.kind, return_event, anchor_event, denominator and window_model)",
)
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
    table = None
    if "retention" in inputs.tables:
        if header.retention is None:
            return replace(stopped, questions=(_NEEDS_RETENTION,))
        table = read_retention(inputs.tables["retention"], header)
        held = {cell.age for cell in table.cells}
        if absent := [f"D{age}" for age in header.retention.ages if age not in held]:
            raise InputError(
                f"retention.ages declares {', '.join(absent)}, of which the retention file holds"
                " no row; list the ages that it holds"
            )
    breakdown = None
    if header.headline == "breakdown":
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
        retention=table,
        changelog=events,
        players=None if players is None else players[0],
    )
    stopped = replace(stopped, checks=checks)
    computed: Computed | None = None
    if breakdown is not None:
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
    if table is not None:
        movements, splits, refusal = _retention_reads(table, header, windows)
        if computed is None:
            if refusal is not None:
                question = Question(kind="data", path="retention", text=refusal)
                return replace(stopped, questions=(question,))
            computed = Computed(
                header=header, windows=windows, checks=checks, movements=movements, ratio=splits
            )
        else:
            computed = replace(
                computed,
                movements=(*computed.movements, *movements),
                ratio=(*computed.ratio, *splits),
            )
        computed = _with_retention(computed, table, events or ())
    if events:
        computed = _with_log(computed, events)
    if table is not None:
        computed = _with_retention_ranges(computed, table)
    assert computed is not None  # a header either has a breakdown or reads the retention table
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
        retention = None if table is None else _what_it_holds(table, header)
        return replace(stopped, questions=(_too_large(ledger, size, retention),))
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
    timing = {
        "all" if found.dim is None else f"{found.dim}={found.seg}": found.installs_onset
        for found in computed.installs
        if found.installs_onset is not None
    }
    related = relations(events, computed.windows, computed.additive, onsets, installs=timing)
    return replace(
        computed,
        relations=related,
        candidates=candidates(events, computed.windows, onsets, related),
    )


def _retention_breakdown(
    table: RetentionTable, header: Header, windows: Windows, age: int, column: str | None
) -> Breakdown:
    """The cells of one age that can be counted as a ratio table: the retained over the cohort
    size of each cohort day, for the total and, given a segment column, for its values. A cell
    that is blank or not yet observable is left out, as is the second of two equal rows; for
    7-day cohorts only those that are one of the three windows count."""
    spans = {(w.first, w.last) for w in (windows.before, windows.base, windows.current)}
    rows: list[Row] = []
    seen: set[tuple[object, ...]] = set()
    for cell in table.cells:
        if cell.age != age or cell.retained is None:
            continue
        if cell.dim is not None and cell.dim != column:
            continue
        if table.cohort_grain == "week" and (cell.cohort_start, cell.cohort_end) not in spans:
            continue
        if cell_state(cell, header, header.as_of) not in ("observable", "provisional"):
            continue
        if (key := (cell.cohort_start, cell.dim, cell.seg)) in seen:
            continue
        seen.add(key)
        rows.append(
            Row(
                period=cell.cohort_start,
                dims=() if column is None else (TOTAL if cell.dim is None else cell.seg,),
                value=Fraction(cell.retained, cell.cohort_size) if cell.cohort_size else None,
                numerator=Fraction(cell.retained),
                denominator=Fraction(cell.cohort_size),
                step=None,
                line=cell.line,
            )
        )
    dimensions = () if column is None else (column,)
    return Breakdown(kind="ratio", grain="day", dimensions=dimensions, rows=tuple(rows))


def _retention_reads(
    table: RetentionTable, header: Header, windows: Windows
) -> tuple[tuple[Movement, ...], tuple[RatioSplit, ...], str | None]:
    """The movement of the retention at each declared age and its splits by each segment column.

    An age whose cells are not yet observable is listed in the cells and not compared, whatever
    cohorts of it are there, unless it is the age of a retention headline, whose check withholds
    what it moves. An age whose rate cannot be taken (no cohort of a window can be counted) is
    left out; the third part is why the first age, the headline's, was left out, else None."""
    spec = header.retention
    assert spec is not None  # a retention table is read only with the header's retention keys
    early = {
        cell.age
        for cell in retention_cells(table, header, windows)
        if cell.dim is None and cell.state == "not_yet_observable"
    }
    movements: list[Movement] = []
    splits: list[RatioSplit] = []
    refusal = None
    for age in spec.ages:
        if age in early and not (header.headline == "retention" and age == spec.ages[0]):
            continue
        try:
            total = _retention_breakdown(table, header, windows, age, None)
            moved = movement(total, windows, metric=spec.metric, aggregation=None)
        except ValueError as error:
            if age == spec.ages[0]:
                cause = _unreached(table, header, windows, age) or str(error)
                refusal = f"the retention at D{age} cannot be taken: {cause}"
            continue
        movements.append(replace(moved, kind="retention", age=age))
        for column in table.segment_columns:
            part = _retention_breakdown(table, header, windows, age, column)
            splits += [replace(split, age=age) for split in ratio_splits(part, windows)]
    return tuple(movements), tuple(splits), refusal


def _unreached(table: RetentionTable, header: Header, windows: Windows, age: int) -> str | None:
    """Why the total of a window at one age has no rate to take, when no cohort of the base or the
    current window has reached the age by as_of (all of the window's cells that the table holds are
    not yet observable); else None."""
    for window in (windows.base, windows.current):
        states = {
            cell_state(cell, header, header.as_of)
            for cell in table.cells
            if cell.dim is None
            and cell.age == age
            and window.first <= cell.cohort_start
            and cell.cohort_end <= window.last
        }
        if states == {"not_yet_observable"}:
            return (
                f"no cohort of {window.iso()} has reached D{age} by as_of {header.as_of};"
                " use an earlier age or a later as_of"
            )
    return None


def _with_retention(
    computed: Computed, table: RetentionTable, events: tuple[Event, ...]
) -> Computed:
    """The run with the cells of the retention table: the cells of the current window against the
    base, those of the base against the window before it when the table reaches that far, the
    installs of each row (looked at in the direction of the headline's change) and, for an
    additive headline, the retention of each event over whole weeks each side of it."""
    header, windows = computed.header, computed.windows
    spec = header.retention
    assert spec is not None
    cells = retention_cells(table, header, windows) + older_cells(table, header, windows)
    head = computed.movements[0]
    change = head.change if head.change is not None else head.change_pp
    way: Direction = "fall" if change is not None and change < 0 else "rise"
    contrasts = ()
    if head.kind == "additive":
        found = (event_contrast(table, header, event, spec.ages[0]) for event in events)
        contrasts = tuple(contrast for contrast in found if contrast is not None)
    return replace(
        computed,
        retention=cells,
        retention_ages=tuple(sorted({cell.age for cell in table.cells})),
        installs=installs(table, header, windows, way),
        contrasts=contrasts,
    )


def _with_retention_ranges(computed: Computed, table: RetentionTable) -> Computed:
    """The range of the retention total at each age that has a movement. An age with too few
    whole weeks of cohorts has the range of its change alone, which cannot be judged."""
    found = []
    for moved in computed.movements:
        if moved.age is None:
            continue
        try:
            found.append(retention_range(table, computed.header, computed.windows, moved.age))
        except ValueError:
            assert moved.change_pp is not None
            rank = rank_changes(moved.change_pp, ())
            found.append(
                SeriesRange(
                    metric=moved.metric, win="W1", seg="all", age=moved.age, rank=rank, onset=None
                )
            )
    return replace(computed, ranges=(*computed.ranges, *found))


def _read_premise(quotes: PremiseQuotes, computed: Computed) -> Premise:
    """The quotes read against the headline's change, the segments that the ledger holds and the
    events of the log. The retention change is passed when the run computes it."""
    change_pct, change = change_texts(computed.movements[0])
    spec = computed.header.retention
    moved = next(
        (
            m
            for m in computed.movements
            if spec is not None and m.age == spec.ages[0] and m.change_pp is not None
        ),
        None,
    )
    return read_premise(
        quotes,
        metric=computed.header.metric,
        change_pct=change_pct,
        change=change,
        segments=segment_names(computed),
        events=tuple((event.id, event.name) for event in computed.events),
        retention_metric=None if spec is None else spec.metric,
        retention_change_pp=None if moved is None else float(moved.change_pp),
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


def _what_it_holds(table: RetentionTable, header: Header) -> str:
    """The segment values and the ages that the ledger writes a row for, from a retention table."""
    assert header.retention is not None  # a retention table is read only with the header's keys
    values = len({(cell.dim, cell.seg) for cell in table.cells if cell.dim is not None})
    ages = len(header.retention.ages)
    return f"{values} segment values and {ages} age{'' if ages == 1 else 's'}"


def _too_large(ledger: Ledger, size: int, retention: str | None) -> Question:
    """The Question of a ledger over its limit: the files that hold it, the largest first, and,
    when its largest family is the retention cells, which write every segment value and age of the
    retention table, that table (`retention` says what it holds)."""
    files: dict[str, int] = {}
    families: dict[str | None, int] = {}
    for entry, line in zip(ledger, ledger.render().split("\n"), strict=True):
        files[entry.file] = files.get(entry.file, 0) + len(line)
        family = family_of(entry.location)
        families[family] = families.get(family, 0) + len(line)
    parts = ", ".join(
        f"{file} ({characters:,} characters)"
        for file, characters in sorted(files.items(), key=lambda part: -part[1])
    )
    text = (
        f"the ledger renders to {size:,} characters and the limit is {LEDGER_CHARACTERS:,};"
        f" collapse the largest parts: {parts}"
    )
    if retention is not None and max(families, key=lambda name: families[name]) == "retention":
        text += f"; the retention table writes the most of {FILE}: it holds {retention}; list fewer"
    return Question(kind="data", path="ledger", text=text)
