"""A release review: the spec and the export read together (design section 30, sections 5 to 6).

`analyse` turns a validated release spec and a release export into a `ReleaseContext`: the
windows, and for each selected KPI the series, the baseline, the level change and the checks the
rules read. `review_release` runs the REL rules over it and derives the state of each KPI and the
verdict of the release. Nothing here says that the release caused anything: it is a comparison
of the days after it with the weeks before it, an interrupted time series without a control.
"""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta

import numpy as np

from referee.findings import Finding, _in_report_order
from referee.release_data import Kpi, Release, ReleaseExport, daily_totals
from referee.release_methods import (
    Baseline,
    BaselineError,
    LevelChange,
    MixReading,
    Trend,
    level_change,
    mix_components,
    outside_band,
    pre_trend,
    weekday_baseline,
)
from referee.release_spec import ReleaseSpec

WEEK = 7
DATA_FIT_RULES = ("REL-001", "REL-002", "REL-003", "REL-004")
STATES = ("as_expected", "watch", "breach", "too_early", "not_readable")


@dataclass(frozen=True, kw_only=True)
class Windows:
    release: Release
    day0: date  # the UTC date of the release instant, in neither window
    pre_start: date
    horizon_end: date  # the last day of the spec's horizon
    data_first: date
    data_last: date  # the last complete day the review may read (before the as-of date)
    as_of: datetime | None
    left_out_rows: int  # rows dated at or after the as-of date, which a look then could not hold


@dataclass(frozen=True, kw_only=True)
class KpiRead:
    """One selected KPI as the review reads it. `reason` is set when it cannot be read."""

    id: str
    kpi: Kpi | None
    reason: str | None = None  # why not: a code of REL-001 to REL-005
    detail: str = ""
    gaps: tuple[
        date, ...
    ] = ()  # days of a window the data does not hold or cannot give a value for
    pre_dates: tuple[date, ...] = ()
    pre_values: np.ndarray | None = None
    post_dates: tuple[date, ...] = ()  # the readable post days
    post_values: np.ndarray | None = None
    immature: tuple[date, ...] = ()  # post days in the data that are not yet readable
    immature_values: np.ndarray | None = None  # their values as the data holds them
    baseline: Baseline | None = None
    level: LevelChange | None = None
    trend: Trend | None = None
    outside: np.ndarray | None = None
    first_readable_on: date | None = None  # for a KPI with no readable post day

    @property
    def weekdays(self) -> np.ndarray:
        return np.array([d.weekday() for d in self.post_dates], dtype=int)

    @property
    def offsets(self) -> np.ndarray:
        return np.array([(d - self.post_dates[0]).days for d in self.post_dates], dtype=int)


@dataclass(frozen=True, kw_only=True)
class ReleaseContext:
    spec: ReleaseSpec
    export: ReleaseExport
    windows: Windows | None  # None when REL-001 stops the review before it starts
    as_of: datetime | None  # when the export was taken: `--as-of`, else the manifest's
    blocker: dict | None  # REL-001's evidence
    selected: tuple[str, ...]
    reads: tuple[KpiRead, ...]
    segment_problems: tuple[str, ...] = ()
    unregistered: tuple[str, ...] = ()


def selected_kpis(spec: ReleaseSpec, export: ReleaseExport) -> tuple[str, ...]:
    """The KPIs read: the catalogue's defaults when the spec says so, plus `include`, minus
    `exclude`, in the catalogue's order and then in the spec's."""
    chosen = {k.id for k in export.kpis if spec.kpis.defaults and k.default}
    chosen |= set(spec.kpis.include)
    chosen -= set(spec.kpis.exclude)
    chosen |= {g.kpi for g in spec.guardrails} | (
        {spec.expectation.kpi} if spec.expectation else set()
    )
    known = [k.id for k in export.kpis if k.id in chosen]
    return tuple(known + sorted(chosen - set(known)))


def _readable_on(day: date, kpi: Kpi) -> datetime:
    """The instant a day's value of a KPI is final: its maturity and one more day after it."""
    return datetime.combine(day + timedelta(days=kpi.maturity_days + 1), datetime.min.time(), UTC)


def _windows(spec: ReleaseSpec, export: ReleaseExport, as_of: datetime | None):
    release = export.release(spec.release.release_id)
    dates = [row.date for row in export.rows]
    if release is None:
        return None, {
            "release_id": spec.release.release_id,
            "problem": "not_in_calendar",
            "calendar": [r.release_id for r in export.calendar],
        }
    if not dates:
        return None, {"release_id": release.release_id, "problem": "no_data"}
    day0 = release.released_at.astimezone(UTC).date()
    cut = [d for d in dates if as_of is None or d < as_of.date()]
    data_first, data_last = min(dates), (max(cut) if cut else min(dates) - timedelta(days=1))
    windows = Windows(
        release=release,
        day0=day0,
        pre_start=day0 - timedelta(days=spec.pre_period_days),
        horizon_end=day0 + timedelta(days=spec.post_period_days),
        data_first=data_first,
        data_last=data_last,
        as_of=as_of,
        left_out_rows=len(dates) - len(cut) if as_of else 0,
    )
    if day0 < data_first or day0 > data_last:
        return None, {
            "release_id": release.release_id,
            "problem": "day0_outside_data",
            "day0": day0.isoformat(),
            "data_first": data_first.isoformat(),
            "data_last": data_last.isoformat(),
        }
    if day0 + timedelta(days=1) > data_last:
        return None, {
            "release_id": release.release_id,
            "problem": "no_post_day",
            "day0": day0.isoformat(),
            "data_last": data_last.isoformat(),
        }
    return windows, None


def _day_values(
    export: ReleaseExport,
    kpi: Kpi,
    windows: Windows,
    combinations: set[tuple[str, ...]],
) -> tuple[dict[date, float], set[date]]:
    """The KPI's value for each day it has one, and the days it lacks one: a segment
    combination missing, or a rate whose pooled denominator is not positive."""
    totals = daily_totals(export, kpi.id)
    present: dict[date, set[tuple[str, ...]]] = defaultdict(set)
    for row in export.rows:
        if row.kpi_id == kpi.id:
            present[row.date].add(row.segments)
    values: dict[date, float] = {}
    missing: set[date] = set()
    day = windows.pre_start
    while day <= min(windows.horizon_end, windows.data_last):
        if day != windows.day0:
            numerator, denominator = totals.get((day,), (0.0, None))
            if present.get(day, set()) < combinations or (
                kpi.kind == "rate" and not (denominator and denominator > 0)
            ):
                missing.add(day)
            else:
                values[day] = numerator if kpi.kind == "count" else numerator / denominator
        day += timedelta(days=1)
    return values, missing


def _read_kpi(
    kpi_id: str,
    spec: ReleaseSpec,
    export: ReleaseExport,
    windows: Windows,
    combinations: set[tuple[str, ...]],
) -> KpiRead:
    kpi = export.kpi(kpi_id)
    if kpi is None:
        return KpiRead(
            id=kpi_id, kpi=None, reason="REL-003", detail="the KPI is not in the catalogue"
        )
    if not any(r.kpi_id == kpi_id for r in export.rows):
        return KpiRead(id=kpi_id, kpi=kpi, reason="REL-003", detail="the data holds no row for it")
    if kpi_id in export.defects:
        return KpiRead(id=kpi_id, kpi=kpi, reason="REL-003", detail=export.defects[kpi_id][0])
    values, missing = _day_values(export, kpi, windows, combinations)
    pre_days = [windows.pre_start + timedelta(days=i) for i in range(spec.pre_period_days)]
    as_of = windows.as_of
    post_days = []
    immature = []
    day = windows.day0 + timedelta(days=1)
    while day <= min(windows.horizon_end, windows.data_last):
        if as_of is None and kpi.maturity_days > 0:
            break
        (post_days if as_of is None or _readable_on(day, kpi) <= as_of else immature).append(day)
        day += timedelta(days=1)
    if as_of is None and kpi.maturity_days > 0:
        return KpiRead(
            id=kpi_id,
            kpi=kpi,
            reason="REL-005",
            detail="the export's time is not known, so maturity cannot be judged",
        )
    gaps = tuple(sorted(d for d in missing if d in set(pre_days) | set(post_days)))
    if gaps:
        return KpiRead(
            id=kpi_id, kpi=kpi, reason="REL-002", gaps=gaps, detail="a day of a window has no value"
        )
    pre_values = np.array([values[d] for d in pre_days])
    try:
        baseline = weekday_baseline(pre_values, pre_days[0].weekday())
    except BaselineError as error:
        return KpiRead(
            id=kpi_id,
            kpi=kpi,
            reason="REL-005",
            detail=str(error),
            pre_dates=tuple(pre_days),
            pre_values=pre_values,
        )
    read = dict(
        id=kpi_id,
        kpi=kpi,
        pre_dates=tuple(pre_days),
        pre_values=pre_values,
        baseline=baseline,
        immature=tuple(immature),
        immature_values=np.array([values.get(d, np.nan) for d in immature]),
    )
    if not post_days:
        first = windows.day0 + timedelta(days=1 + kpi.maturity_days + 1)
        return KpiRead(**read, first_readable_on=first)
    post_values = np.array([values[d] for d in post_days])
    partial = KpiRead(**read, post_dates=tuple(post_days), post_values=post_values)
    level = level_change(baseline, post_values, partial.weekdays)
    return KpiRead(
        **read,
        post_dates=tuple(post_days),
        post_values=post_values,
        level=level,
        trend=pre_trend(baseline, post_values, partial.weekdays, partial.offsets),
        outside=outside_band(baseline, post_values, partial.weekdays, kpi.direction_of_good),
    )


def analyse(
    spec: ReleaseSpec, export: ReleaseExport, as_of: datetime | None = None
) -> ReleaseContext:
    """Read the spec against the export. `as_of` replaces the manifest's `exported_at_utc`."""
    when = as_of if as_of is not None else export.exported_at
    selected = selected_kpis(spec, export)
    problems = tuple(
        f"{name!r}"
        for name in (spec.segments or ())
        if name not in export.segments or name not in export.data_segments
    )
    windows, blocker = _windows(spec, export, when)
    if windows is None:
        reads = tuple(KpiRead(id=k, kpi=export.kpi(k), reason="REL-001") for k in selected)
        return ReleaseContext(
            spec=spec,
            export=export,
            windows=None,
            as_of=when,
            blocker=blocker,
            selected=selected,
            reads=reads,
            segment_problems=problems,
        )
    combinations = {row.segments for row in export.rows}
    reads = tuple(_read_kpi(k, spec, export, windows, combinations) for k in selected)
    registered = {g.kpi for g in spec.guardrails}
    return ReleaseContext(
        spec=spec,
        export=export,
        windows=windows,
        as_of=when,
        blocker=None,
        selected=selected,
        reads=reads,
        segment_problems=problems,
        unregistered=tuple(k for k in selected if k not in registered),
    )


def cells_by(export: ReleaseExport, kpi_id: str, day_range: tuple[date, date], segments: tuple):
    """Numerators and denominators of a KPI by segment cell over a window, for the mix."""
    low, high = day_range
    columns = [export.data_segments.index(s) for s in segments]
    cells: dict[tuple, list[float]] = defaultdict(lambda: [0.0, 0.0])
    for row in export.rows:
        if row.kpi_id == kpi_id and low <= row.date <= high and row.numerator is not None:
            cell = cells[tuple(row.segments[c] for c in columns)]
            cell[0] += row.numerator
            cell[1] += row.denominator or 0.0
    return cells


@dataclass(frozen=True, kw_only=True)
class KpiState:
    id: str
    state: str
    rules: tuple[str, ...]


@dataclass(frozen=True, kw_only=True)
class ReleaseReview:
    spec_id: str
    release_id: str
    rules_run: tuple[str, ...]
    findings: tuple[Finding, ...]
    states: tuple[KpiState, ...]
    context: ReleaseContext

    def __post_init__(self) -> None:
        object.__setattr__(self, "findings", _in_report_order(self.findings))

    @property
    def blocking_rule_ids(self) -> tuple[str, ...]:
        return tuple(f.rule_id for f in self.findings if f.severity == "blocker")

    @property
    def verdict(self) -> str:
        ids = {f.rule_id for f in self.findings if f.severity == "blocker"}
        if ids & set(DATA_FIT_RULES):
            return "invalid"
        states = {s.state for s in self.states}
        for state in ("breach", "watch"):
            if state in states:
                return state
        return "clear" if states & {"as_expected"} else "too_early"


def review_release(
    spec: ReleaseSpec, export: ReleaseExport, as_of: datetime | None = None
) -> ReleaseReview:
    from referee.rules.release import RELEASE_RULES  # the rules read this module's context

    context = analyse(spec, export, as_of)
    findings = tuple(f for rule in RELEASE_RULES if (f := rule.evaluate(context)) is not None)
    named: dict[str, set[str]] = defaultdict(set)
    for finding in findings:
        for entry in finding.evidence.get("kpis", []):
            named[entry["kpi"]].add(finding.rule_id)
    states = []
    for read in context.reads:
        rules = named.get(read.id, set())
        if read.reason is not None:
            state = "not_readable"
        elif read.level is None:
            state = "too_early"
        elif any(
            f.rule_id == "REL-011"
            and f.severity == "blocker"
            and read.id in {e["kpi"] for e in f.evidence["kpis"] if e["state"] == "shown"}
            for f in findings
        ):
            state = "breach"
        elif rules & {"REL-011", "REL-012", "REL-014"}:
            state = "watch"
        else:
            state = "as_expected"
        states.append(KpiState(id=read.id, state=state, rules=tuple(sorted(rules))))
    return ReleaseReview(
        spec_id=spec.id,
        release_id=spec.release.release_id,
        rules_run=tuple(sorted(rule.id for rule in RELEASE_RULES)),
        findings=findings,
        states=tuple(states),
        context=context,
    )


def mix_reading(context: ReleaseContext, read: KpiRead) -> MixReading | None:
    """The mix of a rate KPI over the spec's segments, the post days against the baseline."""
    segments = context.spec.segments
    if not segments or context.segment_problems or read.kpi.kind != "rate" or read.level is None:
        return None
    pre = cells_by(context.export, read.id, (read.pre_dates[0], read.pre_dates[-1]), segments)
    post = cells_by(context.export, read.id, (read.post_dates[0], read.post_dates[-1]), segments)
    cells = sorted(set(pre) | set(post))
    return mix_components(
        *(
            np.array([table.get(cell, [0.0, 0.0])[i] for cell in cells])
            for table in (pre, post)
            for i in (0, 1)
        )
    )
