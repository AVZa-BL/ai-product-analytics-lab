"""The release rules, REL (design handoff, section 6): what a before/after review of a release
shipped to everyone can and cannot say.

Each rule reads a `ReleaseContext` (`referee.release_review`) and returns the evidence that
triggered it, or None. Evidence lists the KPIs concerned under `kpis`, each entry holding the
KPI's id and the numbers. A rule that names a KPI sets its state (design 5.7). Nothing here says
that a release caused a change: the baseline is the weeks before it, and what else changed in
the window moves the numbers the same way.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

import numpy as np

from referee.release_methods import (
    MIX_RELATIVE,
    PERSISTENCE,
    mix_components,
    mix_flags,
    persistent,
    tolerance_reading,
    trend_flags,
    trend_threshold,
)
from referee.release_review import KpiRead, ReleaseContext, cells_by
from referee.rules.base import Escalation, Rule
from referee.rules.references import (
    BERNAL_CUMMINS_GASPARRINI_2017,
    JOHARI_ET_AL_2017,
    KOHAVI_TANG_XU_2020,
    KUNSCH_1989,
)

_LIST_LIMIT = 10  # dates and rows of one entry shown; the count is always given


def _iso(value: Any) -> str:
    return value.isoformat().replace("+00:00", "Z")


def _reads(context: ReleaseContext, reason: str) -> list[KpiRead]:
    return [read for read in context.reads if read.reason == reason]


def _readable(context: ReleaseContext) -> list[KpiRead]:
    return [read for read in context.reads if read.reason is None and read.level is not None]


def _guardrails(context: ReleaseContext) -> dict[str, float]:
    return {g.kpi: g.tolerance_relative for g in context.spec.guardrails}


# --- Data fit: a blocker names the KPIs it stops --------------------------------------------


def _rel_001(context: ReleaseContext) -> dict[str, Any] | None:
    return context.blocker


def _rel_002(context: ReleaseContext) -> dict[str, Any] | None:
    reads = _reads(context, "REL-002")
    if not reads:
        return None
    return {
        "kpis": [
            {
                "kpi": read.id,
                "days_missing": len(read.gaps),
                "first_missing": [_iso(d) for d in read.gaps[:_LIST_LIMIT]],
            }
            for read in reads
        ],
        "pre_period_days": context.spec.pre_period_days,
    }


def _rel_003(context: ReleaseContext) -> dict[str, Any] | None:
    reads = _reads(context, "REL-003")
    return None if not reads else {"kpis": [{"kpi": r.id, "problem": r.detail} for r in reads]}


def _rel_004(context: ReleaseContext) -> dict[str, Any] | None:
    if not context.segment_problems:
        return None
    return {
        "segments_named": list(context.segment_problems),
        "catalogue_segments": list(context.export.segments),
        "data_segments": list(context.export.data_segments),
    }


def _rel_005(context: ReleaseContext) -> dict[str, Any] | None:
    reads = _reads(context, "REL-005")
    return None if not reads else {"kpis": [{"kpi": r.id, "problem": r.detail} for r in reads]}


# --- The calendar ---------------------------------------------------------------------------


def _rel_010(context: ReleaseContext) -> dict[str, Any] | None:
    windows = context.windows
    if windows is None:
        return None
    start = datetime.combine(windows.pre_start, datetime.min.time(), UTC)
    end = datetime.combine(windows.horizon_end + timedelta(days=1), datetime.min.time(), UTC)
    day0 = datetime.combine(windows.day0, datetime.min.time(), UTC)
    found = []
    for row in context.export.calendar:
        if row.release_id == windows.release.release_id:
            continue
        if row.released_at == windows.release.released_at:
            continue  # the same instant is the same change, not a second one
        last = row.ends_at or row.released_at
        if row.released_at >= end or last < start:
            continue
        if windows.day0 <= row.released_at.date() <= windows.day0 and row.ends_at is None:
            where = "day0"
        elif row.released_at < day0:
            where = "pre" if row.ends_at is None else "pre, reaching the release"
        else:
            where = "post"
        found.append(
            {
                "release_id": row.release_id,
                "kind": row.kind,
                "released_at": _iso(row.released_at),
                "ends_at": None if row.ends_at is None else _iso(row.ends_at),
                "where": where,
            }
        )
    if not found:
        return None
    return {"others": found[:_LIST_LIMIT], "count": len(found)}


# --- What moved -----------------------------------------------------------------------------


def _rel_011(context: ReleaseContext) -> dict[str, Any] | None:
    tolerances = _guardrails(context)
    entries, undecided = [], []
    for read in _readable(context):
        if read.id not in tolerances:
            continue
        state, reaches = tolerance_reading(
            read.level, tolerances[read.id], read.kpi.direction_of_good
        )
        entry = {
            "kpi": read.id,
            "tolerance": tolerances[read.id],
            "direction_of_good": read.kpi.direction_of_good,
            "estimate": read.level.estimate,
            "low": read.level.low,
            "high": read.level.high,
            "days": read.level.days,
        }
        if state is not None:
            entries.append({**entry, "state": state})
        elif reaches:
            undecided.append(read.id)
    if not entries:
        return None
    return {"kpis": entries, "within_tolerance_but_not_ruled_out": undecided}


def _rel_012(context: ReleaseContext) -> dict[str, Any] | None:
    m, n = PERSISTENCE
    entries = []
    for read in _readable(context):
        if read.outside is not None and persistent(read.outside, m, n):
            days = [
                d for d, flag in zip(read.post_dates[-n:], read.outside[-n:], strict=True) if flag
            ]
            entries.append(
                {
                    "kpi": read.id,
                    "outside_days": len(days),
                    "of_last": n,
                    "dates": [_iso(d) for d in days],
                }
            )
    return None if not entries else {"kpis": entries, "m": m, "n": n}


def _rel_013(context: ReleaseContext) -> dict[str, Any] | None:
    windows, segments = context.windows, context.spec.segments
    if windows is None or not segments or context.segment_problems:
        return None
    entries = []
    for read in _readable(context):
        if read.kpi.kind != "rate":
            continue
        pre = cells_by(context.export, read.id, (read.pre_dates[0], read.pre_dates[-1]), segments)
        post = cells_by(
            context.export, read.id, (read.post_dates[0], read.post_dates[-1]), segments
        )
        cells = sorted(set(pre) | set(post))
        reading = mix_components(
            *(
                np.array([table.get(c, [0.0, 0.0])[i] for c in cells])
                for table in (pre, post)
                for i in (0, 1)
            )
        )
        if reading is not None and mix_flags(reading):
            entries.append(
                {
                    "kpi": read.id,
                    "pre_rate": reading.pre_rate,
                    "post_rate": reading.post_rate,
                    "mix": reading.mix,
                    "within": reading.within,
                    "covered": reading.covered,
                }
            )
    return None if not entries else {"kpis": entries, "segments": list(segments)}


def _expectation(context: ReleaseContext):
    expectation = context.spec.expectation
    if expectation is None:
        return None, None
    read = next((r for r in _readable(context) if r.id == expectation.kpi), None)
    return expectation, read


def _rel_014(context: ReleaseContext) -> dict[str, Any] | None:
    expectation, read = _expectation(context)
    if read is None:
        return None
    against = (read.level.high < 0) if expectation.direction == "increase" else (read.level.low > 0)
    if not against:
        return None
    return {
        "kpis": [
            {
                "kpi": read.id,
                "expected": expectation.direction,
                "estimate": read.level.estimate,
                "low": read.level.low,
                "high": read.level.high,
                "days": read.level.days,
            }
        ]
    }


def _rel_015(context: ReleaseContext) -> dict[str, Any] | None:
    expectation, read = _expectation(context)
    if read is None or _rel_014(context) is not None:
        return None
    level, sign = read.level, 1.0 if expectation.direction == "increase" else -1.0
    includes_zero = level.low <= 0 <= level.high
    short = (
        expectation.size_relative is not None and sign * level.estimate < expectation.size_relative
    )
    if not (includes_zero or short):
        return None
    return {
        "kpis": [
            {
                "kpi": read.id,
                "expected": expectation.direction,
                "size_relative": expectation.size_relative,
                "estimate": level.estimate,
                "low": level.low,
                "high": level.high,
                "days": level.days,
                "interval_includes_zero": includes_zero,
            }
        ]
    }


# --- Reading the days -----------------------------------------------------------------------


def _rel_016(context: ReleaseContext) -> dict[str, Any] | None:
    entries = []
    for read in context.reads:
        if read.reason is None and read.immature:
            lag = timedelta(days=read.kpi.maturity_days + 1)
            entries.append(
                {
                    "kpi": read.id,
                    "days_left_out": len(read.immature),
                    "first_left_out": _iso(read.immature[0]),
                    "last_left_out": _iso(read.immature[-1]),
                    "readable_from": _iso(read.immature[0] + lag),
                    "all_readable_by": _iso(read.immature[-1] + lag),
                }
            )
    return None if not entries else {"kpis": entries}


def _rel_017(context: ReleaseContext) -> dict[str, Any] | None:
    horizon = context.spec.post_period_days
    entries = [
        {
            "kpi": r.id,
            "readable_days": r.level.days,
            "horizon_days": horizon,
            "readable_through": _iso(r.post_dates[-1]),
        }
        for r in _readable(context)
        if r.level.days < horizon
    ]
    return None if not entries else {"kpis": entries}


def _rel_018(context: ReleaseContext) -> dict[str, Any] | None:
    threshold = trend_threshold(list(_guardrails(context).values()))
    entries = [
        {
            "kpi": r.id,
            "per_week": r.trend.per_week,
            "p_value": r.trend.p_value,
            "extrapolated": r.trend.extrapolated,
            "flat_estimate": r.level.estimate,
            "trend_adjusted_estimate": r.trend.adjusted_estimate,
            "threshold": threshold,
        }
        for r in _readable(context)
        if trend_flags(r.trend, threshold)
    ]
    return None if not entries else {"kpis": entries}


_NOT_CAUSE = (
    "A before/after comparison cannot separate the release from time, seasonality, the mix of "
    "players, other releases and changes in how a KPI is measured."
)

RELEASE_RULES: tuple[Rule[ReleaseContext], ...] = (
    Rule(
        id="REL-001",
        severity="blocker",
        title="The release cannot be placed in the data",
        fires_when="The release is not a row of the calendar, its day is outside the data, or no "
        "day after it is in the data.",
        why_it_matters="The review compares the days after a release with the weeks before it; "
        "without the release's day and a day after it there is nothing to compare.",
        remediation="Check the release id and the export's dates. If the calendar row says "
        "`holdout: true` the release was an experiment: review it with `review-results`.",
        references=(BERNAL_CUMMINS_GASPARRINI_2017,),
        check=_rel_001,
    ),
    Rule(
        id="REL-002",
        severity="blocker",
        title="A window has missing days",
        fires_when="A KPI lacks a day of the baseline or of the readable days after the release: "
        "the day is not in the data, a segment combination is missing from it, or a rate has no "
        "players eligible that day.",
        why_it_matters="A baseline built from fewer than four whole weeks, or from weeks with "
        "holes, does not describe the weekday profile it is compared with.",
        remediation="Complete the export, or register a longer-running KPI or a window the data "
        "covers. Referee does not fill a missing day.",
        references=(BERNAL_CUMMINS_GASPARRINI_2017,),
        check=_rel_002,
    ),
    Rule(
        id="REL-003",
        severity="blocker",
        title="A KPI cannot be read from the export",
        fires_when="A selected KPI is not in the catalogue or has no rows, or one of its values "
        "is not finite, is negative where its catalogue entry does not allow it, or has a "
        "denominator it should not have or lacks one it needs.",
        why_it_matters="A value the catalogue does not allow means the export is not what its "
        "catalogue says; a level change computed from it could be anything.",
        remediation="Correct the export or the catalogue. Referee does not repair a value.",
        references=(),
        check=_rel_003,
    ),
    Rule(
        id="REL-004",
        severity="blocker",
        title="A segment named by the spec is not in the export",
        fires_when="A segment the spec names is not a column of the data or a segment of the "
        "catalogue.",
        why_it_matters="The mix check reads the segments the spec names; a segment that is not "
        "there cannot be checked, and saying nothing would read as no mix shift.",
        remediation="Name segments the catalogue lists, or export them.",
        references=(),
        check=_rel_004,
    ),
    Rule(
        id="REL-005",
        severity="warning",
        title="A KPI's baseline cannot be read as a relative change",
        fires_when="The mean of a weekday over the baseline is not positive, so a relative change "
        "from it is not defined, or a cohort KPI is selected and the time of the export is not "
        "known, so its maturity cannot be judged.",
        why_it_matters="The level change is a ratio to the baseline; from zero or from a negative "
        "level it means nothing. The KPI is left out of the review rather than read wrongly.",
        remediation="Read such a KPI by another means, or give the export's time with `--as-of`.",
        references=(),
        check=_rel_005,
    ),
    Rule(
        id="REL-010",
        severity="warning",
        title="Something else was released in the window",
        fires_when="Another row of the calendar starts, or is running, inside the baseline, on the "
        "release's day or inside the days after it.",
        why_it_matters="Whatever else changed moves the same KPIs, and the comparison cannot tell "
        "which change did. " + _NOT_CAUSE,
        remediation="Read the other rows before reading a level change, and where one cannot be "
        "separated say so in the decision. Do not read the change as this release's.",
        references=(KOHAVI_TANG_XU_2020, BERNAL_CUMMINS_GASPARRINI_2017),
        check=_rel_010,
    ),
    Rule(
        id="REL-011",
        severity="warning",
        title="A guardrail moved beyond its registered tolerance",
        fires_when="A guardrail's level change is beyond its registered tolerance on the harmful "
        "side: on its point estimate (possible), or on the whole 95% interval (shown). Within "
        "the tolerance on the point estimate is no finding, even where the interval reaches "
        "beyond it.",
        why_it_matters="The tolerance was registered before the data was read as the most a "
        "KPI may fall. A change beyond it on the whole interval is not explained by the "
        "day-to-day noise of the weeks before. " + _NOT_CAUSE + " The interval is for one KPI and "
        "one look: it is not adjusted for the number of KPIs read or for reading the data again "
        "tomorrow. Measured on synthetic series with no change at all (5,000 in each of 162 "
        "cells, `docs/simulations/release_null.json`): a breach was shown on more than 5% of "
        "them in 38 cells at a 3% tolerance, 23 at 5% and 6 at 10%, nearly all with a daily noise "
        "of 40% of the level (31 of the 38) and most with a four-week baseline (25 of 38); the "
        "worst, four weeks, 28 days, noise 40% and autocorrelation 0.6, showed one on 13.8%. "
        "Where the daily noise is that large, read a shown breach as a possible one.",
        remediation="Have the owner decide in writing whether the change is accepted. Check "
        "what else changed (REL-010), the mix of players (REL-013) and the trend (REL-018) first. "
        "Do not move the tolerance now. Where a holdout is possible, run one.",
        references=(KUNSCH_1989, BERNAL_CUMMINS_GASPARRINI_2017, JOHARI_ET_AL_2017),
        check=_rel_011,
        escalation=Escalation(
            to="blocker",
            when="the whole interval is beyond the tolerance (shown)",
            applies=lambda evidence: any(e["state"] == "shown" for e in evidence.get("kpis", [])),
        ),
    ),
    Rule(
        id="REL-012",
        severity="warning",
        title="A KPI has stayed outside its daily band",
        fires_when="Among the last readable days after the release, enough lie outside the "
        "KPI's daily band on the harmful side (the constants are in the report).",
        why_it_matters="Early in the horizon the interval of the level change is wide; several "
        "days outside the band in the last week are a signal that does not wait for it. It is a "
        "warning and never more: a few days outside a band that is right 95% of the time are "
        "expected by chance. The band held 93.5% to 95.4% of the days of 162 synthetic cells with "
        "no change; 5 of the last 7 days outside it fired on at most 1.5% of such series at any "
        "day of 28 read daily, and found a fall of 20% (noise 15%) within 28 days in 15% of "
        "series, so its silence says little.",
        remediation="Read it as an early signal and look again at the next readable days.",
        references=(BERNAL_CUMMINS_GASPARRINI_2017,),
        check=_rel_012,
    ),
    Rule(
        id="REL-013",
        severity="warning",
        title="The mix of players changed with the release",
        fires_when="For a rate KPI, the part of the change that comes from the segments' weights "
        f"is at least {MIX_RELATIVE:.0%} of the baseline rate, in size.",
        why_it_matters="If the players who arrive after a release differ from those before it, "
        "the rate moves without anyone playing differently. The report shows both parts; the raw "
        "change is not replaced by the standardised one. In the studies the rule fired on 3.6% "
        "of 1,000 series in which no segment's weight moved, and on all 1,000 in which one "
        "segment's weight went from 25% to 45% with every segment's rate fixed.",
        remediation="Read the within-segment change as the one the mix does not explain, and "
        "say that the segments are the ones the spec named: others may hide more.",
        references=(KOHAVI_TANG_XU_2020,),
        check=_rel_013,
    ),
    Rule(
        id="REL-014",
        severity="warning",
        title="The expected KPI moved against the registered direction",
        fires_when="The KPI the spec expected to move moved the other way on the whole 95% "
        "interval.",
        why_it_matters="The release was registered to move this KPI in a direction; the days "
        "after it say the opposite, beyond the day-to-day noise. " + _NOT_CAUSE,
        remediation="Have the owner decide in writing what the registered expectation now "
        "means, after reading REL-010 and REL-018.",
        references=(BERNAL_CUMMINS_GASPARRINI_2017,),
        check=_rel_014,
    ),
    Rule(
        id="REL-015",
        severity="info",
        title="No effect is visible on the expected KPI at this precision",
        fires_when="The interval of the expected KPI includes zero, or its point estimate has "
        "not reached the registered size.",
        why_it_matters="A level change inside its interval is not evidence of no effect: the "
        "interval says how large a change the weeks before could not have shown.",
        remediation="Say what size the interval could have seen; do not report it as no effect.",
        references=(),
        check=_rel_015,
    ),
    Rule(
        id="REL-016",
        severity="info",
        title="Days were left out because they are not yet final",
        fires_when="Days after the release are in the data but a KPI's cohorts have not matured "
        "at the as-of time.",
        why_it_matters="A D7 retention for a player installed three days ago is not yet known; "
        "reading it would pull the level down. The days are listed with when each becomes "
        "readable.",
        remediation="Look again after the dates given.",
        references=(),
        check=_rel_016,
    ),
    Rule(
        id="REL-017",
        severity="info",
        title="The review is interim",
        fires_when="A KPI has fewer readable days after the release than the spec's horizon.",
        why_it_matters="The interval is for the days read; a longer horizon would be narrower, "
        "and a novelty effect or a fading one is not visible yet.",
        remediation="Read it as an interim review, and again when the horizon is complete.",
        references=(),
        check=_rel_017,
    ),
    Rule(
        id="REL-018",
        severity="warning",
        title="The weeks before the release were trending",
        fires_when="The baseline's weekly means trend at the 5% level, and the trend carried to "
        "the days after the release is at least half the smallest registered tolerance (2% when "
        "there is none).",
        why_it_matters="The baseline is flat by construction. A KPI that was already rising or "
        "falling looks changed after any date. The report shows the level change against a "
        "baseline that follows the trend beside the flat one. On series with no trend it fired on "
        "1.8% to 9.3% of them (the most with strongly autocorrelated noise), and it found a trend "
        "of 1% a week, eight noisy weeks long, on 11%: a trend that small is not visible.",
        remediation="Read the trend-adjusted figure beside the flat one, and do not read either "
        "as the release's effect.",
        references=(BERNAL_CUMMINS_GASPARRINI_2017,),
        check=_rel_018,
    ),
)
