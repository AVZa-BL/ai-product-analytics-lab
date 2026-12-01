"""A static HTML page for a release report (design section 30, section 7, step R7).

One file: no script, no external resource, a Content-Security-Policy that allows inline styles
only. A header with the release, day 0, the verdict and the fixed sentence; for each KPI its state
(a word beside a colour) and one inline SVG with the daily values before and after the release,
the baseline and its band by weekday, the release marker and the days not yet readable greyed;
then the findings as the text report prints them. It is a page made from the report dict and
nothing else: not a dashboard framework, no server, no state, no interaction beyond the browser's
own. Every string that came from a spec or an export goes through `html.escape` with quotes, and
the same report gives the same bytes. It says what moved, never what caused it.
"""

from __future__ import annotations

from datetime import date
from html import escape
from typing import Any

from referee.release_report import findings_text
from referee.report import _inert

_WIDTH, _HEIGHT, _LEFT, _RIGHT, _TOP, _BOTTOM = 640, 170, 52, 12, 12, 24

# Fixed state colours; a word always stands beside them (colour is never the only signal).
_STATE_STYLE = {
    "as_expected": ("As expected", "#1b6b3a"),
    "watch": ("Watch", "#8a5a00"),
    "breach": ("Breach", "#a3201f"),
    "too_early": ("Too early", "#4a5568"),
    "not_readable": ("Not readable", "#4a5568"),
}
_CSS = """
:root{--bg:#fff;--ink:#1a202c;--muted:#4a5568;--line:#cbd5e0;--band:#e2e8f0;--pre:#2d3748;
--post:#2b6cb0;--grey:#a0aec0}
@media (prefers-color-scheme:dark){:root{--bg:#171923;--ink:#edf2f7;--muted:#a0aec0;
--line:#4a5568;--band:#2d3748;--pre:#cbd5e0;--post:#63b3ed;--grey:#718096}}
body{background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif;margin:0 auto;
max-width:46rem;padding:0 16px 3rem}
h1{font-size:1.5rem}h2{font-size:1.1rem;margin-top:2rem}
.caveat{border-left:4px solid var(--line);padding-left:12px;color:var(--muted)}
.state{font-weight:700}svg{width:100%;height:auto;display:block}
pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:.85rem}
table{border-collapse:collapse;width:100%}td,th{border-bottom:1px solid var(--line);
padding:4px 6px;text-align:left}
"""


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{value * 100:+.2f}%"


def _chart(entry: dict[str, Any], day0: str) -> str:
    series = entry["series"]
    pre, post, out = series["pre"], series["post"], series["left_out"]
    days = [*pre["dates"], *post["dates"], *out["dates"]]
    first, last = date.fromisoformat(min(days)), date.fromisoformat(max([*days, day0]))
    span = max((last - first).days, 1)
    weekday = series["weekday"]
    band = [
        (
            d,
            weekday["low"][date.fromisoformat(d).weekday()],
            weekday["high"][date.fromisoformat(d).weekday()],
            weekday["baseline"][date.fromisoformat(d).weekday()],
        )
        for d in sorted(days)
    ]
    values = [*pre["values"], *post["values"], *out["values"]]
    low = min([*values, *(b[1] for b in band)])
    high = max([*values, *(b[2] for b in band)])
    scale = (high - low) or 1.0

    def x(day: str) -> float:
        return _LEFT + (date.fromisoformat(day) - first).days / span * (_WIDTH - _LEFT - _RIGHT)

    def y(value: float) -> float:
        return _TOP + (1 - (value - low) / scale) * (_HEIGHT - _TOP - _BOTTOM)

    def line(dates: list[str], vals: list[float]) -> str:
        return " ".join(f"{x(d):.1f},{y(v):.1f}" for d, v in zip(dates, vals, strict=True))

    edge = [f"{x(d):.1f},{y(hi):.1f}" for d, _, hi, _ in band]
    edge += [f"{x(d):.1f},{y(lo):.1f}" for d, lo, _, _ in reversed(band)]
    marker = x(day0)
    parts = [
        f'<svg viewBox="0 0 {_WIDTH} {_HEIGHT}" role="img" aria-label="Daily values of '
        f'{escape(entry["kpi"], quote=True)}">',
        f'<polygon points="{" ".join(edge)}" fill="var(--band)"/>',
        f'<polyline points="{" ".join(f"{x(d):.1f},{y(b):.1f}" for d, _, _, b in band)}" '
        'fill="none" stroke="var(--grey)" stroke-dasharray="3 3"/>',
        f'<polyline points="{line(pre["dates"], pre["values"])}" fill="none" '
        'stroke="var(--pre)" stroke-width="1.5"/>',
        f'<polyline points="{line(post["dates"], post["values"])}" fill="none" '
        'stroke="var(--post)" stroke-width="1.5"/>',
    ]
    parts += [
        f'<circle cx="{x(d):.1f}" cy="{y(v):.1f}" r="2.5" fill="var(--grey)"/>'
        for d, v in zip(out["dates"], out["values"], strict=True)
    ]
    parts += [
        f'<line x1="{marker:.1f}" x2="{marker:.1f}" y1="{_TOP}" y2="{_HEIGHT - _BOTTOM}" '
        'stroke="var(--ink)" stroke-dasharray="4 2"/>',
        f'<text x="{marker + 4:.1f}" y="{_TOP + 10}" font-size="11" fill="var(--muted)">'
        "release</text>",
        f'<text x="{_LEFT}" y="{_HEIGHT - 6}" font-size="11" fill="var(--muted)">'
        f"{escape(min(days))}</text>",
        f'<text x="{_WIDTH - _RIGHT}" y="{_HEIGHT - 6}" font-size="11" text-anchor="end" '
        f'fill="var(--muted)">{escape(max(days))}</text>',
        f'<text x="{_LEFT - 4}" y="{_TOP + 8}" font-size="11" text-anchor="end" '
        f'fill="var(--muted)">{high:.3g}</text>',
        f'<text x="{_LEFT - 4}" y="{_HEIGHT - _BOTTOM}" font-size="11" text-anchor="end" '
        f'fill="var(--muted)">{low:.3g}</text>',
        "</svg>",
    ]
    return "\n".join(parts)


def render_release_page(report: dict[str, Any]) -> str:
    """The release report as one self-contained HTML page."""
    report = _inert(report)  # control characters become escapes before anything else
    e = lambda value: escape(str(value), quote=True)  # noqa: E731
    spec, release, as_of = report["spec"], report["release"], report["as_of"]
    verdict = report["verdict"]
    out = [
        "<!doctype html>",
        '<html lang="en">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<meta http-equiv="Content-Security-Policy" '
        "content=\"default-src 'none'; style-src 'unsafe-inline'\">",
        f"<title>Release review: {e(spec['title'])}</title>",
        f"<style>{_CSS}</style>",
        "</head>",
        "<body>",
        f"<h1>{e(spec['title'])}</h1>",
        f"<p>Release <code>{e(spec['release_id'])}</code>"
        + (
            f" ({e(release['title'])}), {e(release['released_at'])}; day 0 is {e(release['day0'])}."
            if release
            else " could not be placed in the data."
        )
        + f" Export taken: {e(as_of['time'] or 'not known')}. Spec fingerprint "
        f"<code>{e(spec['sha256'])}</code>.</p>",
        f'<p class="state">Verdict: {e(verdict)}'
        + (
            f" (blocking: {e(', '.join(report['blocking_rule_ids']))})"
            if report["blocking_rule_ids"]
            else ""
        )
        + "</p>",
        f'<p class="caveat">{e(report["caveat"])}</p>',
        "<table><tr><th>KPI</th><th>State</th><th>Change</th><th>95% interval</th></tr>",
    ]
    for entry in report["kpis"]:
        word, colour = _STATE_STYLE[entry["state"]]
        level = entry.get("level")
        out.append(
            f'<tr><td>{e(entry["kpi"])}</td><td class="state" style="color:{colour}">'
            f"{word}</td><td>{_pct(level and level['estimate'])}</td><td>"
            + (f"{_pct(level['low'])} to {_pct(level['high'])}" if level else "n/a")
            + "</td></tr>"
        )
    out.append("</table>")
    for entry in report["kpis"]:
        word, colour = _STATE_STYLE[entry["state"]]
        out.append(
            f"<h2>{e(entry['title'] or entry['kpi'])} "
            f'<span class="state" style="color:{colour}">{word}</span></h2>'
        )
        if "series" in entry:
            out.append(_chart(entry, release["day0"]))
            out.append(
                "<p>Daily value: dark line before the release, blue after it; the shaded "
                "band is the weekday baseline plus or minus its daily noise (dashed: the "
                "baseline); grey dots are days not yet readable.</p>"
            )
        else:
            out.append(f"<p>{e(entry['detail'] or entry['reason'] or 'no readable day yet')}</p>")
    out += ["<h2>Findings</h2>", f"<pre>{e(findings_text(report))}</pre>"]
    out += [
        '<p class="caveat">Referee is advisory: it reports what moved, and does not approve '
        "or stop a release.</p>",
        "</body>",
        "</html>",
    ]
    return "\n".join(out) + "\n"
