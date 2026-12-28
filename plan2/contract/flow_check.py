"""Typed sketch of the pipeline, built only from the stubs' public names, for mypy.

Not part of the package and never run: it exists so that a type checker proves that the output of
each stage is accepted by the next one (the seams parallel writers would otherwise get wrong).
`pipeline` is the whole run; `retention_as_breakdown` is the ratio machinery applied to the cells
of a retention table at one age.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import replace
from datetime import date
from fractions import Fraction
from pathlib import Path

from analyst_iv.ledger import Ledger
from analyst_iv.proposers import Proposer, ReplayProposer
from analyst_iv.repair import Attempt, AttemptLog

from analyst_iv_diagnose.cohorts import (
    ContrastResult,
    InstallsResult,
    RetentionCell,
    event_contrast,
    installs,
    retention_cells,
    retention_range,
)
from analyst_iv_diagnose.computed_table import (
    Computed,
    facts,
    number_fact,
    total_ranges,
    withheld_ids,
)
from analyst_iv_diagnose.decompose import Analysis, Movement, RatioSplit, analyse
from analyst_iv_diagnose.diagnose import DiagnoseRequest, DiagnoseResult
from analyst_iv_diagnose.draft import ClosedSets, DraftReport, Dropped, build_request, closed_sets
from analyst_iv_diagnose.events import candidates, coverage, relations
from analyst_iv_diagnose.gates import Gates, blockers_printed, compute_gates, gate_facts
from analyst_iv_diagnose.header import Header, HeaderRead, HeadlineKind, read_header
from analyst_iv_diagnose.inputs import Inputs, read_inputs
from analyst_iv_diagnose.lifecycle import lifecycle_offered, transitions
from analyst_iv_diagnose.locations import make
from analyst_iv_diagnose.parameters import PARAMETERS
from analyst_iv_diagnose.periods import Windows, build_windows
from analyst_iv_diagnose.premise import PremiseQuotes, read_premise, run_premise
from analyst_iv_diagnose.quality import Check, run_checks, window_shape_questions
from analyst_iv_diagnose.rank import Direction, OnsetResult, SeriesRange, series_range
from analyst_iv_diagnose.readers.breakdown import Breakdown, Row, read_breakdown
from analyst_iv_diagnose.readers.changelog import Event, read_changelog
from analyst_iv_diagnose.readers.players import Players, read_players
from analyst_iv_diagnose.readers.retention import RetentionTable, read_retention
from analyst_iv_diagnose.report import (
    Diagnosis,
    missing_blockers,
    render_json,
    render_markdown,
    write_outputs,
)
from analyst_iv_diagnose.tables import blocker_line, free_text_notice
from analyst_iv_diagnose.verify import DraftOutcome, run_draft


def retention_as_breakdown(table: RetentionTable, age: int) -> Breakdown:
    """The cells at one age as a ratio table: retained over cohort size, one segment column."""
    rows = tuple(
        Row(
            period=cell.cohort_start,
            dims=(cell.seg,),
            value=None,
            numerator=None if cell.retained is None else Fraction(cell.retained),
            denominator=Fraction(cell.cohort_size),
            step=None,
            line=cell.line,
        )
        for cell in table.cells
        if cell.age == age
    )
    return Breakdown(kind="ratio", grain="day", dimensions=("segment",), rows=rows)


def retention_headline(
    header: Header, windows: Windows, table: RetentionTable
) -> tuple[tuple[Movement, ...], tuple[Analysis, ...]]:
    """The movement and the split of the retention metric at each declared age."""
    assert header.retention is not None
    ages = header.retention.ages
    sub = tuple(analyse(retention_as_breakdown(table, age), windows, header) for age in ages)
    movements = tuple(
        replace(a.movement, metric=header.retention.metric, kind="retention", age=age)
        for age, a in zip(ages, sub, strict=True)
    )
    return movements, sub


def pipeline(
    request: DiagnoseRequest,
    proposer: Proposer | None,
    out: Path,
    *,
    force: bool,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> DiagnoseResult:
    inputs: Inputs = read_inputs(request.paths)
    flags = {
        name: value
        for name, value in (("current", request.current), ("base", request.base))
        if value is not None
    }
    read: HeaderRead = read_header(inputs.texts["header"], source="header", flags=flags)
    header: Header | None = read.header
    windows: Windows | None = (
        build_windows(header.current, header.base, header.basis) if header is not None else None
    )
    questions = (*read.questions, *(window_shape_questions(header) if header is not None else ()))
    origin = proposer.origin if isinstance(proposer, ReplayProposer) else None
    if header is None or windows is None or questions:
        stopped = Diagnosis(
            header=header,
            records=inputs.records,
            ledger=inputs.ledger.extended(read.facts),
            computed=None,
            gates=None,
            closed=None,
            kept=None,
            dropped=(),
            questions=questions,
            logs=(),
            parameters=PARAMETERS,
            no_model=request.no_model,
            replay_origin=origin,
        )
        write_outputs(stopped, out, force=force)
        return DiagnoseResult(status="needs_answers", diagnosis=stopped, questions=questions)

    # The tables: every refusal of an input is raised here, before any model call.
    breakdown: Breakdown | None = None
    if header.headline == "breakdown":
        breakdown = read_breakdown(inputs.tables["breakdown"], header)
    table: RetentionTable | None = None
    if "retention" in inputs.tables:
        table = read_retention(inputs.tables["retention"], header)
    log: tuple[Event, ...] = ()
    if "changelog" in inputs.tables:
        log = read_changelog(inputs.tables["changelog"])
    players: Players | None = None
    first_seen: dict[str, date] = {}
    if "players" in inputs.tables:
        players, first_seen = read_players(inputs.tables["players"])
    # The premise: the first model call, made only after every file was read and typed, so that
    # an input refusal never costs a call; it is read against the brief paragraphs only.
    quotes: PremiseQuotes | None = None
    logs: tuple[AttemptLog, ...] = ()
    has_brief = "brief" in inputs.texts
    if has_brief and proposer is not None and not request.no_model:
        quotes, premise_log = run_premise(
            inputs.ledger,
            proposer,
            metric=header.metric,
            max_repairs=request.max_repairs,
            on_attempt=on_attempt,
        )
        logs = (premise_log,)

    # The seven checks, the arithmetic.
    checks: tuple[Check, ...] = run_checks(
        header, windows, breakdown, retention=table, changelog=log or None, players=players
    )
    analysis: Analysis | None = analyse(breakdown, windows, header) if breakdown else None
    kind: HeadlineKind = "retention" if breakdown is None else breakdown.kind
    movements: tuple[Movement, ...] = (analysis.movement,) if analysis is not None else ()
    ratio: tuple[RatioSplit, ...] = analysis.ratio if analysis is not None else ()
    ranges: list[SeriesRange] = []
    daily = analysis.daily if analysis is not None else {}
    for event in log:
        seg = event.scope.text()
        if seg in daily and seg != "all":
            ranges.append(series_range(header.metric, "W1", seg, "additive", daily[seg], windows))

    cells: tuple[RetentionCell, ...] = ()
    contrasts: list[ContrastResult] = []
    found: tuple[InstallsResult, ...] = ()
    if table is not None and header.retention is not None:
        cells = retention_cells(table, header, windows)
        retention_moves, retention_splits = retention_headline(header, windows, table)
        movements = (*movements, *retention_moves)
        ratio = (
            *ratio,
            *(
                replace(s, age=m.age)
                for m, a in zip(retention_moves, retention_splits, strict=True)
                for s in a.ratio
            ),
        )
        ranges += [retention_range(table, header, windows, age) for age in header.retention.ages]
        for event in log:
            for age in header.retention.ages:
                contrast = event_contrast(table, header, event, age)
                if contrast is not None:
                    contrasts.append(contrast)
        first = movements[0]
        direction: Direction = "fall" if first.current < first.base else "rise"
        found = installs(table, header, windows, direction)

    computed = Computed(
        header=header,
        windows=windows,
        checks=checks,
        movements=movements,
        additive=analysis.additive if analysis is not None else (),
        ratio=ratio,
        total_effects=analysis.effects if analysis is not None else None,
        funnel=analysis.funnel if analysis is not None else (),
        daily=daily,
        ranges=tuple(ranges),
        events=log,
        retention=cells,
        installs=found,
        contrasts=tuple(contrasts),
    )
    onsets: dict[str, OnsetResult] = {
        r.seg: r.onset for r in (*total_ranges(computed), *ranges) if r.onset is not None
    }
    installs_onsets = {r.seg: r.installs_onset for r in found if r.installs_onset is not None}
    if analysis is not None and log:
        linked = relations(log, windows, analysis.additive, onsets, installs=installs_onsets)
        computed = replace(
            computed,
            relations=linked,
            candidates=candidates(log, windows, onsets, linked),
            coverage=coverage(log),
        )
    if players is not None and lifecycle_offered(windows.basis, header.aggregation, kind):
        computed = replace(computed, lifecycle=transitions(players, first_seen, windows))
    if quotes is not None and analysis is not None:
        move = analysis.movement
        where = {"metric": header.metric, "win": "W1", "seg": "all"}
        pct = (
            None
            if move.change_pct is None
            else number_fact(make("movement", **where, stat="change_pct"), "pct2", move.change_pct)
        )
        change = (
            None
            if move.change is None
            else number_fact(make("movement", **where, stat="change"), "val", move.change)
        )
        premise = read_premise(
            quotes,
            metric=header.metric,
            change_pct="" if pct is None else pct.text,
            change="" if change is None else change.text,
            segments=(),
            events=tuple((e.id, e.text) for e in log),
            retention_metric=header.retention.metric if header.retention else None,
            retention_change_pp=None,
        )
        computed = replace(computed, premise=premise)

    # The ledger, the gates (the `gate` entries last) and the closed sets.
    ledger: Ledger = inputs.ledger.extended(read.facts).extended(facts(computed))
    ledger = ledger.withhold(withheld_ids(ledger, computed))
    gates: Gates = compute_gates(ledger, header=header, events=log, has_brief=has_brief)
    ledger = ledger.extended(gate_facts(gates))
    closed: ClosedSets = closed_sets(ledger, header, gates, has_brief=has_brief)
    assert build_request(ledger, gates, closed).task == "draft"

    # The draft with its six checks, then the report and its final-text check.
    kept: DraftReport | None = None
    dropped: tuple[Dropped, ...] = ()
    if proposer is not None and not request.no_model:
        drafted: DraftOutcome = run_draft(
            ledger, gates, closed, proposer, max_repairs=request.max_repairs, on_attempt=on_attempt
        )
        kept, dropped, logs = drafted.kept, drafted.dropped, (*logs, drafted.log)
    diagnosis = Diagnosis(
        header=header,
        records=inputs.records,
        ledger=ledger,
        computed=computed,
        gates=gates,
        closed=closed,
        kept=kept,
        dropped=dropped,
        questions=(),
        logs=logs,
        parameters=PARAMETERS,
        no_model=request.no_model,
        replay_origin=origin,
    )
    free_text = kept is not None and any(s.kind == "acts" for s in kept.sentences)
    must_hold = (
        *(blocker_line(b) for b in blockers_printed(gates)),
        *((free_text_notice(),) if free_text else ()),
    )
    assert not missing_blockers(render_markdown(diagnosis), must_hold)
    render_json(diagnosis)
    write_outputs(diagnosis, out, force=force)
    return DiagnoseResult(status="trimmed" if dropped else "ok", diagnosis=diagnosis, questions=())
