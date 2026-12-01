"""The report of a release review: JSON, text and a decision memo from one dict (design
section 30).

`release_report` turns a `ReleaseReview` into plain data, and the renderers read that dict and
nothing else, so the text and the memo cannot say what the JSON does not. No timestamp, host or
path is in it, and every float is rounded to 12 significant digits: the same spec and export
reviewed by the same Referee give the same bytes on every platform CI runs. Every value that came
from a spec or an export is written as an escape in the text (it cannot make a line), and as a
code span or an escaped cell in the memo (it cannot make a heading, a list, a link or a tag).
Every output carries the sentence that says what a before/after comparison cannot do; none says
the release caused anything.
"""

from __future__ import annotations

import shlex
from datetime import timedelta
from typing import Any

import numpy as np

from referee import __version__, markdown
from referee.display import DISPLAY_ROW_LIMIT, cap_listing
from referee.release_methods import (
    BLOCK_DAYS,
    COVERAGE,
    DRAWS,
    MIX_RELATIVE,
    PERSISTENCE,
    SEED,
    TREND_FLOOR,
    TREND_P,
    describe,
    nearest_cell,
)
from referee.release_review import DATA_FIT_RULES, ReleaseReview, mix_reading
from referee.report import (
    MEMO_HEADINGS,
    REPORT_VERSION,
    _counts,
    _evidence_lines,
    _finding_dicts,
    _inert,
    _instant,
    _plain,
    _prose_lines,
    _wrapped,
)

# The one sentence on every page (design section 3).
CAVEAT = (
    "This is a before/after comparison without a control group: it cannot separate the release "
    "from time, seasonality, the mix of players, other releases or changes in how a KPI is "
    "measured, so it says what moved and not what caused it. Keeping, shipping or rolling back "
    "the release is not decided here."
)
_HARM_RULES = frozenset({"REL-011"})
_STATE_WORDS = {
    "as_expected": "as expected (within the band and the registered tolerance)",
    "watch": "watch",
    "breach": "breach",
    "too_early": "too early (no readable day after the release)",
    "not_readable": "not readable",
}


# Floats are written to 12 significant digits: more than any input carries (counts, and ratios of
# counts, to about 1e-12 relative) and far less than the 1e-15 relative by which a platform's
# summation order moves a statistic, so the same inputs give the same bytes on Linux and macOS.
SIGNIFICANT_DIGITS = 12


def _rounded(value: Any) -> Any:
    """`value` with every float rounded for output; it runs after every decision is made."""
    if isinstance(value, float):
        return float(f"{value:.{SIGNIFICANT_DIGITS}g}")
    if isinstance(value, dict):
        return {key: _rounded(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_rounded(item) for item in value]
    return value


def _percent(value: float | None) -> str:
    return "n/a" if value is None else f"{value * 100:+.2f}%"


def release_report(
    review: ReleaseReview, *, file_hashes: dict[str, str], as_of_source: str | None
) -> dict[str, Any]:
    """The report for `review`; `as_of_source` is `command line`, `manifest` or None."""
    context, spec = review.context, review.context.spec
    windows, export = context.windows, context.export
    tolerances = {g.kpi: g.tolerance_relative for g in spec.guardrails}
    states = {s.id: s for s in review.states}
    kpis = []
    for read in context.reads:
        entry: dict[str, Any] = {
            "kpi": read.id,
            "title": None if read.kpi is None else read.kpi.title,
            "kind": None if read.kpi is None else read.kpi.kind,
            "direction_of_good": None if read.kpi is None else read.kpi.direction_of_good,
            "state": states[read.id].state,
            "rules": list(states[read.id].rules),
            "tolerance": tolerances.get(read.id),
            "reason": read.reason,
            "detail": read.detail or None,
        }
        if read.baseline is not None:
            amplitude, ar, noise = describe(read.baseline)
            entry["pre"] = {"mean": float(read.pre_values.mean()), "weeks": read.baseline.weeks}
            entry["baseline"] = {
                "spread": read.baseline.spread,
                "nominal_coverage": COVERAGE,
                "weekday_amplitude": amplitude,
                "autocorrelation": ar,
                "studied": nearest_cell(
                    read.baseline.weeks, spec.post_period_days, amplitude, ar, noise
                ),
            }
        if read.level is not None:
            entry["post"] = {"mean": float(read.post_values.mean())}
            entry["level"] = {
                "estimate": read.level.estimate,
                "low": read.level.low,
                "high": read.level.high,
                "days": read.level.days,
            }
            entry["readable_through"] = read.post_dates[-1].isoformat()
            entry["outside_band"] = {
                "days": int(read.outside.sum()),
                "of": int(len(read.outside)),
            }
            kept = [
                (d, float(v))
                for d, v in zip(read.immature, read.immature_values, strict=True)
                if np.isfinite(v)
            ]
            entry["series"] = {
                "pre": {
                    "dates": [d.isoformat() for d in read.pre_dates],
                    "values": [float(v) for v in read.pre_values],
                },
                "post": {
                    "dates": [d.isoformat() for d in read.post_dates],
                    "values": [float(v) for v in read.post_values],
                },
                "left_out": {
                    "dates": [d.isoformat() for d, _ in kept],
                    "values": [v for _, v in kept],
                },
                "weekday": {  # Monday first
                    "baseline": [float(v) for v in read.baseline.profile],
                    "low": [float(v) for v in read.baseline.lower],
                    "high": [float(v) for v in read.baseline.upper],
                },
            }
            entry["trend"] = {
                "per_week": read.trend.per_week,
                "p_value": read.trend.p_value,
                "adjusted_estimate": read.trend.adjusted_estimate,
            }
            mix = mix_reading(context, read)
            if mix is not None:
                entry["mix"] = {
                    "pre_rate": mix.pre_rate,
                    "post_rate": mix.post_rate,
                    "mix": mix.mix,
                    "within": mix.within,
                    "covered": mix.covered,
                }
        if read.immature:
            entry["left_out_days"] = len(read.immature)
        if read.first_readable_on is not None:
            entry["first_readable_on"] = read.first_readable_on.isoformat()
        kpis.append(entry)

    blocking = list(review.blocking_rule_ids)
    release = None
    if windows is not None:
        row = windows.release
        release = {
            "release_id": row.release_id,
            "title": row.title,
            "released_at": _instant(row.released_at),
            "kind": row.kind,
            "ends_at": _instant(row.ends_at),
            "holdout": row.holdout,
            "scope": row.scope,
            "day0": windows.day0.isoformat(),
        }
    report = {
        "report_version": REPORT_VERSION,
        "kind": "release",
        "referee_version": __version__,
        "caveat": CAVEAT,
        "spec": {
            "id": spec.id,
            "title": spec.title,
            "owner": spec.owner,
            "sha256": spec.sha256(),
            "release_id": spec.release.release_id,
            "pre_period_days": spec.pre_period_days,
            "post_period_days": spec.post_period_days,
        },
        "export": {
            "files": dict(file_hashes),
            "calendar_ids": [r.release_id for r in export.calendar],
        },
        "as_of": {
            "time": _instant(context.as_of),
            "source": as_of_source,
        },
        "release": release,
        "windows": None
        if windows is None
        else {
            "pre_start": windows.pre_start.isoformat(),
            "pre_end": (windows.day0 - timedelta(days=1)).isoformat(),
            "post_start": (windows.day0 + timedelta(days=1)).isoformat(),
            "horizon_end": windows.horizon_end.isoformat(),
            "data_first": windows.data_first.isoformat(),
            "data_last": windows.data_last.isoformat(),
            "rows_after_as_of_left_out": windows.left_out_rows,
        },
        "constants": {
            "coverage": COVERAGE,
            "block_days": BLOCK_DAYS,
            "draws": DRAWS,
            "seed": SEED,
            "persistence": {"m": PERSISTENCE[0], "n": PERSISTENCE[1]},
            "mix_relative": MIX_RELATIVE,
            "trend_p": TREND_P,
            "trend_floor": TREND_FLOOR,
        },
        "verdict": review.verdict,
        "blocking_rule_ids": blocking,
        "blocking_groups": {
            "data": [r for r in blocking if r in DATA_FIT_RULES],
            "harm": [r for r in blocking if r in _HARM_RULES],
        },
        "counts": _counts(review.findings),
        "rules_run": list(review.rules_run),
        "kpis": kpis,
        "kpis_without_tolerance": [k["kpi"] for k in kpis if k["tolerance"] is None],
        "findings": _finding_dicts(review.findings),
    }
    return _rounded(report)


# --- Text -------------------------------------------------------------------------------------


def _row_text(entry: dict[str, Any]) -> str:
    state = entry["state"]
    if "level" not in entry:
        why = entry["reason"] or ("first readable on " + str(entry.get("first_readable_on")))
        return f"  {entry['kpi']}: {state} ({why})"
    level = entry["level"]
    return (
        f"  {entry['kpi']}: {state}; before {_plain(entry['pre']['mean'])}, after "
        f"{_plain(entry['post']['mean'])}, change {_percent(level['estimate'])} "
        f"({_percent(level['low'])} to {_percent(level['high'])}, {level['days']} days)"
    )


def findings_lines(report: dict[str, Any], limit: int = DISPLAY_ROW_LIMIT) -> list[str]:
    """The findings as the text report prints them (the report's text already made inert)."""
    lines: list[str] = []
    for finding in report["findings"]:
        lines += ["", f"[{finding['severity'].upper()}] {finding['rule_id']}: {finding['title']}"]
        if finding["evidence"]:
            lines.append("    Evidence:")
            lines += _evidence_lines(finding["evidence"], limit, 6)
        lines += _prose_lines(finding)
    return lines


def findings_text(report: dict[str, Any], limit: int = DISPLAY_ROW_LIMIT) -> str:
    return "\n".join(findings_lines(_inert(report), limit)).strip("\n") + "\n"


def render_release_text(report: dict[str, Any], *, limit: int = DISPLAY_ROW_LIMIT) -> str:
    """The release report as plain text for a person to read."""
    report = _inert(report)
    spec, release, windows = report["spec"], report["release"], report["windows"]
    counts, as_of = report["counts"], report["as_of"]
    lines = [
        "Referee release review",
        f"Spec:      {spec['id']} - {spec['title']}",
        f"Spec hash: sha256:{spec['sha256']}",
        f"Referee:   {report['referee_version']}",
    ]
    if release is not None:
        lines += [
            f"Release:   {release['release_id']} - {release['title']} ({release['kind']}, "
            f"{release['released_at']}; day 0 is {release['day0']})",
            f"Windows:   {spec['pre_period_days']} days before ({windows['pre_start']} to "
            f"{windows['pre_end']}), the horizon {spec['post_period_days']} days after "
            f"({windows['post_start']} to {windows['horizon_end']}); data {windows['data_first']} "
            f"to {windows['data_last']}",
        ]
    else:
        lines.append(f"Release:   {spec['release_id']} (not placed in the data: see REL-001)")
    taken = "not known" if as_of["time"] is None else as_of["time"]
    lines.append(f"Export taken: {taken}" + (f" ({as_of['source']})" if as_of["source"] else ""))
    lines += ["", f"Verdict: {report['verdict'].upper()}"]
    if report["blocking_rule_ids"]:
        lines.append("Blocking rules: " + ", ".join(report["blocking_rule_ids"]))
    lines.append(
        f"Findings: blockers {counts['blocker']}, warnings {counts['warning']}, "
        f"info {counts['info']}"
    )
    lines += ["", *_wrapped(report["caveat"], "")]
    lines += ["", "KPIs:"]
    listing = cap_listing(report["kpis"], limit=limit)
    lines += [_row_text(entry) for entry in listing.shown]
    if listing.notice:
        lines.append(f"  ({listing.notice})")
    if report["kpis_without_tolerance"]:
        lines += _wrapped(
            "No tolerance is registered for "
            + ", ".join(report["kpis_without_tolerance"])
            + ": they are monitored but can never be a breach.",
            "  ",
        )
    lines += findings_lines(report, limit)
    lines += [
        "",
        "Referee is advisory: it reports what moved, and does not approve or stop a release.",
    ]
    return "\n".join(lines) + "\n"


# --- Memo -------------------------------------------------------------------------------------


def _by_rule(report: dict[str, Any], rule_id: str) -> dict[str, Any] | None:
    return next((f for f in report["findings"] if f["rule_id"] == rule_id), None)


def _decision(report: dict[str, Any]) -> list[str]:
    verdict = report["verdict"]
    spoken = {
        "invalid": "the data does not let the review be read (a data-fit rule blocks)",
        "breach": "a guardrail moved beyond its registered tolerance on the whole interval",
        "watch": "something needs a look: a guardrail may have moved beyond its tolerance, or "
        "a KPI has stayed outside its band, or the expected KPI moved the other way",
        "too_early": "no KPI has a readable day after the release yet",
        "clear": "the rules that ran found nothing that blocks or warns; it does not say the "
        "release had no impact",
    }[verdict]
    out = [f"Verdict: **{verdict}**: {spoken}."]
    for finding in report["findings"]:
        if finding["severity"] != "info":
            out.append(
                f"{finding['rule_id']} ({finding['severity']}): {finding['title']}. What to do: "
                f"{finding['remediation']}"
            )
    out.append(CAVEAT)
    return out


def _observed(report: dict[str, Any], limit: int) -> list[str]:
    rows = []
    for entry in report["kpis"]:
        if "level" in entry:
            level = entry["level"]
            rows.append(
                [
                    entry["kpi"],
                    _plain(entry["pre"]["mean"]),
                    _plain(entry["post"]["mean"]),
                    _percent(level["estimate"]),
                    f"{_percent(level['low'])} to {_percent(level['high'])}",
                    entry["state"],
                ]
            )
        else:
            rows.append([entry["kpi"], "n/a", "n/a", "n/a", "n/a", entry["state"]])
    listing = cap_listing(rows, limit=limit)
    lines = markdown.table(
        ["KPI", "Before (mean per day)", "After (mean per day)", "Change", "95% interval", "State"],
        listing.shown,
    )
    if listing.notice:
        lines += ["", listing.notice]
    return lines


def _assumptions(report: dict[str, Any]) -> list[str]:
    c, spec = report["constants"], report["spec"]
    read = [k for k in report["kpis"] if "level" in k]
    out = [
        f"Each KPI's baseline is its weekday profile over the {spec['pre_period_days']} days "
        "before the release (whole weeks); the band is the profile times one plus or minus "
        f"{_plain(c['coverage'])} coverage of the day-to-day noise of those weeks, and the "
        "interval of a change comes from a seeded moving-block bootstrap of the same noise "
        f"({c['draws']:,} draws of {c['block_days']}-day blocks, seed {c['seed']}). A weekday "
        "profile with constant relative noise is wrong when the weeks before trended or the "
        "noise has heavy tails.",
    ]
    nearest = next((k["baseline"]["studied"] for k in read), None)
    if nearest:
        out.append(
            "On synthetic series with no change at all, in the nearest cell of the studies "
            f"({nearest['weeks']} weeks, {nearest['horizon']} days, noise "
            f"{nearest['noise_pct']}%), the band held {nearest['band_coverage'] * 100:.1f}% of "
            f"the days (nominal {c['coverage'] * 100:.0f}%) and a breach was shown on "
            f"{nearest['shown_3'] * 100:.1f}% of series at a 3% tolerance. These are rates of "
            "synthetic series, not of this data."
        )
    out.append(
        f"{len(report['kpis'])} KPIs were read, each with its own 95% interval and none adjusted "
        "for the number of them: some intervals will miss. An interval is for one look; reading "
        "the same data again tomorrow is another look, and REL-012 is the rule meant for daily "
        "reading."
    )
    for rule_id, text in (
        ("REL-010", "other releases fall in the window"),
        ("REL-013", "the mix of players changed"),
        ("REL-018", "the weeks before the release were trending"),
    ):
        found = _by_rule(report, rule_id)
        if found:
            out.append(f"{rule_id}: {text}; the change cannot be read as the release's alone.")
    registered = [k for k in report["kpis"] if k["tolerance"] is not None]
    if registered:
        out.append(
            "A tolerance is a registered share of the baseline level; the half-width of a KPI's "
            "interval is the size of change the weeks before could not have shown."
        )
    return out


def _quality(report: dict[str, Any], limit: int) -> list[str]:
    lines = []
    for rule_id in ("REL-001", "REL-002", "REL-003", "REL-004", "REL-005", "REL-016", "REL-017"):
        finding = _by_rule(report, rule_id)
        if finding is None:
            continue
        kpis = finding["evidence"].get("kpis")
        names = "" if kpis is None else ": " + ", ".join(markdown.code(e["kpi"]) for e in kpis)
        lines.append(f"- {rule_id}: {finding['title']}{names}")
    if not lines:
        lines.append("- No data-quality rule fired.")
    return lines


def _reproducibility(report: dict[str, Any], release_id: str) -> list[str]:
    spec, as_of = report["spec"], report["as_of"]
    lines = [
        f"- Spec: {markdown.code(spec['id'])} - {markdown.code(spec['title'])}",
        f"- Spec fingerprint: sha256:{spec['sha256']}",
        f"- Release: {markdown.code(spec['release_id'])}",
        "- Export files (SHA-256 of the bytes):",
        *[f"  - {name}: {digest}" for name, digest in report["export"]["files"].items()],
    ]
    taken = "not known" if as_of["time"] is None else f"{as_of['time']} ({as_of['source']})"
    lines += [
        f"- Export taken: {taken}",
        f"- Referee: {report['referee_version']}, report version {report['report_version']}",
    ]
    flag = f" --as-of {as_of['time']}" if as_of["source"] == "command line" else ""
    command = (
        f"python -m referee review-release SPEC EXPORT_DIR --release-id={shlex.quote(release_id)}"
        f"{flag} --format memo"
    )
    lines += [
        "",
        f"Reproduce it with {markdown.code(command)}, SPEC being the spec with the fingerprint "
        "above and EXPORT_DIR the folder whose files carry these hashes. The memo holds no "
        "timestamp, host or path: the same inputs reviewed by the same Referee on one machine "
        "give the same bytes.",
    ]
    return lines


def render_release_memo(report: dict[str, Any], *, limit: int = DISPLAY_ROW_LIMIT) -> str:
    """The release report as a decision memo in the analytics lab's template, from the report
    and nothing else. Markdown that nothing a spec or an export holds can break."""
    release_id = report["spec"]["release_id"]
    report = _inert(report)
    spec = report["spec"]
    lines = [
        f"# Decision memo: {markdown.code(spec['title'])}",
        "",
        f"A Referee release review of {markdown.code(spec['release_id'])} against spec "
        f"{markdown.code(spec['id'])}. Referee is advisory: it reports what moved, and does not "
        "approve or stop a release.",
    ]
    sections = (
        markdown.paragraphs(*_decision(report)),
        _observed(report, limit),
        markdown.paragraphs(*_assumptions(report)),
        _quality(report, limit),
        _reproducibility(report, release_id),
    )
    for heading, body in zip(MEMO_HEADINGS, sections, strict=True):
        lines += ["", f"## {heading}", "", *body]
    return "\n".join(lines) + "\n"
