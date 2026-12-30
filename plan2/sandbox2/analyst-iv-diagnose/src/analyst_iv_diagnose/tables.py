# Origin: slice 1's report.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/report.py`, lines 29939 to 31131 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: _INVISIBLE, _LEAD, _escape, escape_prose, _protect.
# Adapted here: _MARKS, _controls, _withheld, code_span (was _code), not_supported (was
# _not_supported).
# Left out here: 65 other definitions (the rest of slice 1's report.py: those that `report.py` here
# keeps or adapts, and the readout of an A/B test: Referee's verdict, its effect notes, the ship
# wording and the counts, which no module here holds).
# New here: every other definition.
"""What code prints: the tables, lines and fixed texts of the report. Pure.

Every table is built from ledger entries read by location, so a table never shows a figure the
ledger does not hold. The one exception is `split_tables`, which prints the rows beyond the top
segments from the typed splits. A table returns its lines, with no heading: the report orders them.
A cell that holds a text from a file or a model is escaped, so that it cannot change the structure
of the table or of the page.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Iterator, Mapping, Sequence
from typing import Final

from analyst_iv_diagnose import hypotheses
from analyst_iv_diagnose.computed_table import Computed, number_fact, ratio_cells
from analyst_iv_diagnose.decompose import AdditiveRow, AdditiveSplit
from analyst_iv_diagnose.draft import ClosedSets, Dropped, Sentence
from analyst_iv_diagnose.figures import is_blank
from analyst_iv_diagnose.gates import (
    REVERSAL_READING,
    STATE_OPEN_TAIL,
    Blocker,
    EventGate,
    Gates,
    blockers_printed,
    rival_name,
)
from analyst_iv_diagnose.header import HEADER_KEYS, Header
from analyst_iv_diagnose.ledger import Entry, Ledger
from analyst_iv_diagnose.lifecycle import METRIC
from analyst_iv_diagnose.locations import FAMILIES, family_of, make, parse, stat_class
from analyst_iv_diagnose.parameters import (
    DURATION_WEEKS,
    K_WEEKS,
    PARAMETERS,
    SHARE_PERCENT,
    WITHIN_DAYS,
)
from analyst_iv_diagnose.periods import DateRange, PeriodError
from analyst_iv_diagnose.premise import NO_EVENT, NOT_STATED
from analyst_iv_diagnose.quality import CHECK_NAMES, SHORT_NAMES, WITHHOLDS, reaches
from analyst_iv_diagnose.quotes import quote_in

MARGINAL: Final[str] = "marginal: the other dimensions are free to shift"
_CROSSED: Final[str] = "(crossed)"
_TOTAL: Final[str] = "(total)"
_WINDOW_WORDS: Final[Mapping[str, str]] = {
    "W1": "current against base",
    "W0": "base against the window before it",
}
_DAY_PAIR: Final[str] = " (a day against the same weekday a week earlier)"
# The columns of the movement table: an additive headline's, and a ratio's or a funnel's.
_MOVEMENT_HEADS: Final[Mapping[str, str]] = {
    "base": "base",
    "current": "current",
    "change": "change",
    "change_pct": "change %",
}
_RATE_HEADS: Final[Mapping[str, str]] = {
    "base": "base %",
    "current": "current %",
    "change_pp": "change (x100 = pp)",
}
# The statistics of a segment of a split, in the order of the entries, and of a crossed cell.
_SPLIT_STATS: Final[Mapping[str, str]] = {
    "base": "base",
    "current": "current",
    "change": "change",
    "own_change_pct": "own change %",
    "contribution_pp": "contribution (x100 = pp)",
    "share_of_change": "share of change %",
    "share_base": "share of base %",
    "share_current": "share of current %",
    "rank": "rank",
}
_CROSSED_STATS: Final[tuple[str, ...]] = ("change", "own_change_pct", "share_of_change")
_WHOLE_STATS: Final[tuple[str, ...]] = ("residual", "cuts", "shares_withheld")
# The same for a ratio's segment, then what a ratio split or its crossed cells say as a whole.
_RATIO_STATS: Final[Mapping[str, str]] = {
    "numerator_base": "numerator base",
    "numerator_current": "numerator current",
    "denominator_base": "denominator base",
    "denominator_current": "denominator current",
    "denominator_change": "denominator change",
    "denominator_change_pct": "denominator change %",
    "rate_base": "rate base %",
    "rate_current": "rate current %",
    "rate_change_pp": "rate change (x100 = pp)",
    "rate_term_pp": "rate term (x100 = pp)",
    "share_base": "share of base %",
    "share_current": "share of current %",
    "rank": "rank",
}
_EFFECTS: Final[Mapping[str, str]] = {
    "rate_effect_pp": "rate effect (x100 = pp)",
    "mix_effect_pp": "mix effect (x100 = pp)",
    "reversal": "reversal",
    "entry_exit": "entry and exit",
}
_BEYOND: Final[Mapping[str, str]] = {"cuts": "values beyond the top"}
_OVERALL: Final[Mapping[str, str]] = {
    "numerator_effect_pp": "numerator effect (x100 = pp)",
    "denominator_effect_pp": "denominator effect (x100 = pp)",
}
_FUNNEL_HEADS: Final[Mapping[str, str]] = {
    "rate_base": "rate base %",
    "rate_current": "rate current %",
    "contribution_pp": "contribution (x100 = pp)",
}
# The columns of the range table: an additive headline's, and a rate's.
_RANGE_HEADS: Final[Mapping[str, str]] = {
    "current": "change %",
    "n": "earlier changes",
    "p_min": "smallest p",
    "median": "median %",
    "min": "min %",
    "max": "max %",
    "position": "position",
}
_RANGE_RATE_HEADS: Final[Mapping[str, str]] = {
    "current": "change (x100 = pp)",
    "n": "earlier changes",
    "p_min": "smallest p",
    "median": "median (x100 = pp)",
    "min": "min (x100 = pp)",
    "max": "max (x100 = pp)",
    "position": "position",
}
RANGE_NOTE: Final[str] = (
    "The median is that of all the changes, the current one included; min and max are those of"
    " the earlier changes. The smallest p is 1 / (earlier changes + 1), the least that the check"
    " can give for exchangeable changes: it is not a false-alarm rate."
)
# What is printed beside an onset: the shares of series with no change that have one, for a fall
# fixed in advance, for a series of a change-log scope and for a change beyond all earlier
# changes, each for independent daily values and for a level that walks; then what an onset is.
_ONSET_RATES: Final[tuple[str, ...]] = (
    "In series with no change at all (98 days of independent daily values with 3% noise, or of a"
    " level that walks 1% a day under the same noise; 1,000,000 series each) an onset exists in"
    " the shares below, the first of each pair for independent values and the second for the"
    " walking level:",
    "- a fall fixed in advance: 20.0% and 23.8%",
    "- a series of a change-log scope, in the direction of its change: 26.3% and 37.7%",
)
_HEADLINE_RATE: Final[str] = (
    "- a change beyond all 12 earlier changes: 38.7% and 62.1% (not located 0.00% and 0.16%,"
    " onset_days above 7 in 0.01% and 6.69%), more with more earlier changes"
    " (34% and 45% with 4, 41% and 72% with 25, 44% and 78% with 51); this run has {n}"
)
ONSET_SENTENCE: Final[str] = "An onset is a timing aid, never a test."

# ----------------------------------------------------------------------------- escaping

_INVISIBLE = ("Cc", "Zl", "Zp", "Cs")  # control, line breaks, surrogates
# Marks that open a link, an image, HTML, a code span, emphasis, a table cell, a quote or a
# character reference (&#x39; is a 9 to a renderer); an underscore only when it is not inside a
# word (so variant_b stays readable). Then what a GitHub-flavoured renderer makes a link or math of
# with no mark at all: the colon of `://`, the dot of `www.`, an `@` and a `$`.
_MARKS = re.compile(r"[\\`*~\[\]<>|&@$]|(?<![^\W_])_|_(?![^\W_])|:(?=//)|(?<=www)\.")
# What starts a heading, a list item or a thematic break at the start of a line (CommonMark needs
# a space or the end of the line after a marker, so -3.5% and 0.5/0.5 are left as they are).
_LEAD = re.compile(r"^(?:#{1,6}(?=\s|$)|[-+](?=[\s-]|$)|\d{1,9}[.)](?=\s|$))")


def _escape(char: str) -> str:
    """A character that is written by its number: \\uXXXX, and \\UXXXXXXXX above U+FFFF, where
    four digits after \\u would read as another character and a digit."""
    code = ord(char)
    return f"\\u{code:04x}" if code <= 0xFFFF else f"\\U{code:08x}"


def _controls(text: str) -> str:
    """Control, line-break and surrogate characters, and every character that draws as nothing or as
    a blank (`is_blank`: zero-width and format characters, the Hangul fillers, variation selectors
    and the Braille blank), become \\uXXXX (\\UXXXXXXXX above U+FFFF)."""
    return "".join(
        _escape(char) if unicodedata.category(char) in _INVISIBLE or is_blank(char) else char
        for char in text
    )


def escape_prose(text: str) -> str:
    """Make model or document text safe inside a Markdown line: it cannot change the structure."""
    text = _MARKS.sub(lambda found: "\\" + found.group(), text.strip())
    text = _LEAD.sub(lambda found: _protect(found.group()), text)
    return _controls(text)


def _protect(marker: str) -> str:
    """A backslash before a marker that would start a block (before the dot of 1.)."""
    return marker[:-1] + "\\" + marker[-1] if marker[0].isdigit() else "\\" + marker


def code_span(text: str) -> str:
    """A code span that holds the text whatever it contains: nothing inside can close it."""
    return "`" + _controls(text).replace("`", "'") + "`"


# ----------------------------------------------------------------------------- pieces of a table


def _table(heads: Sequence[str], rows: Sequence[Sequence[str]]) -> list[str]:
    """A pipe table: the heads, the rule under them and one line per row."""

    def line(cells: Sequence[str]) -> str:
        return "| " + " | ".join(cells) + " |"

    return [line(heads), line(["---"] * len(heads)), *(line(cells) for cells in rows)]


def _index(ledger: Ledger) -> dict[str, Entry]:
    return {entry.location: entry for entry in ledger}


def _entries_of(ledger: Ledger, family: str) -> Iterator[tuple[Entry, dict[str, str]]]:
    """The entries of one family with the keys of their locations, in ledger order."""
    for entry in ledger:
        if family_of(entry.location) == family:
            yield entry, parse(entry.location).keys


def _held_by(found: Mapping[str, Entry], family: str, win: str | None) -> str:
    """The short names of the failed checks that withhold the entries of this family and window,
    joined by commas; empty when no failed check does."""
    names = []
    for name in CHECK_NAMES:
        entry = found.get(make("check", name=name, stat="state"))
        rule = WITHHOLDS[name]
        if entry is None or not entry.text.startswith("failed:") or family not in rule.families:
            continue
        if reaches(rule.windows, win):
            names.append(SHORT_NAMES[name])
    return ", ".join(names)


def _withheld(held: str, floor: str = "") -> str:
    """The word `withheld` and why: the failed checks, else the floor, else nothing."""
    why = f"check failed: {held}" if held else floor
    return f"withheld ({why})" if why else "withheld"


def _show(entry: Entry | None, held: str, floor: str = "") -> str:
    """The text of an entry as the ledger holds it (a figure, which no file can write); `n/a` when
    the ledger holds none; and when the entry has no text, `withheld` and why."""
    if entry is None:
        return "n/a"
    return _withheld(held, floor) if entry.withheld else entry.text


# ----------------------------------------------------------------------------- the Mapping block


def window_before(base: DateRange) -> DateRange | None:
    """The window before the base window, or None where it would leave the calendar (a base in the
    first week of year 1 has none, and `periods.build_windows` says so with None as well)."""
    try:
        return base.shifted(-7)
    except PeriodError:
        return None


def _range_words(window: DateRange | None) -> str:
    if window is None:
        return "not available"
    label = window.week_label()
    return window.iso() if label is None else f"{window.iso()} ({label})"


def header_values(header: Header) -> dict[str, str]:
    """The keys of the header that hold a value, in the order of HEADER_KEYS. The Mapping block
    escapes the values for the page; `diagnosis.json` holds them as they are."""
    values: dict[str, str | None] = {
        "metric": header.metric,
        "headline": header.headline,
        "definition": header.definition,
        "current": header.current.iso(),
        "base": header.base.iso(),
        "basis": header.basis,
        "aggregation": header.aggregation,
        "as_of": header.as_of.isoformat(),
        "data_through": header.data_through,
        "time_zone": header.time_zone,
        "funnel_steps": " > ".join(header.funnel_steps),
    }
    if (retention := header.retention) is not None:
        values |= {
            "retention.metric": retention.metric,
            "retention.kind": retention.kind,
            "retention.return_event": retention.return_event,
            "retention.anchor_event": retention.anchor_event,
            "retention.denominator": retention.denominator,
            "retention.window_model": retention.window_model,
            "retention.lag_days": str(retention.lag_days),
            "retention.ages": ", ".join(str(age) for age in retention.ages),
        }
    if (players := header.players) is not None:
        values |= {"players.active": players.active, "players.first_seen": players.first_seen}
    return {key: value for key in HEADER_KEYS if (value := values.get(key))}


def mapping_block(header: Header, closed: ClosedSets | None, *, header_source: str) -> list[str]:
    """The header as parsed, the windows, the basis and, for a run that drafts, the closed sets
    that its draft may use. A run that asked no model has none to print."""
    lines = [f"- header (source: {code_span(header_source)})"]
    for key, value in header_values(header).items():
        note = " (a label: nothing is converted)" if key == "time_zone" else ""
        lines.append(f"  - {key}: {escape_prose(value)}{note}")
    windows = (
        ("current", header.current),
        ("base", header.base),
        ("the window before it", window_before(header.base)),
    )
    lines.append("- windows: " + "; ".join(f"{name} {_range_words(w)}" for name, w in windows))
    lines.append(
        f"- basis: {header.basis}{_DAY_PAIR if header.basis == 'day_vs_week_earlier' else ''}"
    )
    return lines + ([] if closed is None else _closed_sets(closed))


def _words(values: Sequence[object]) -> str:
    """The values of a closed set, written as they are in the schema; `none` for a set with none."""
    return ", ".join(escape_prose(str(value)) for value in values) or "none"


def _closed_sets(closed: ClosedSets) -> list[str]:
    """One line for each set that a draft takes its words from. An event that a product action may
    name is marked; a word that a file wrote (a metric, a segment, a dimension) is escaped."""
    events = [f"{ev} (offered)" if ev in closed.offered_events else ev for ev in closed.events]
    expect = (
        f"relation inside_range, outside_range; within_days {_words(WITHIN_DAYS)}; "
        f"share_percent {_words(SHARE_PERCENT)}; duration_weeks {_words(DURATION_WEEKS)}"
    )
    sets = (
        ("sections", closed.sections),
        ("metrics", closed.metrics),
        ("segments", closed.segments),
        ("events", events),
        ("ages", closed.ages),
        ("split_by", closed.dimensions),
        ("read_source", closed.read_sources),
        ("instrumentation_audit", closed.audit_sources),
        ("actions", closed.actions),
    )
    return [
        "- closed sets",
        *(f"  - {name}: {_words(values)}" for name, values in sets),
        f"  - expect: {expect}",
    ]


# ----------------------------------------------------------------------------- checks, parameters


def _check_text(text: str) -> tuple[str, str, str]:
    """The state, the reason and the input of a `check` entry: `passed`, or `<state>: <reason>;
    checkable with: <input>`."""
    if text == "passed":
        return text, "", ""
    state, _, rest = text.partition(": ")
    reason, _, needs = rest.rpartition("; checkable with: ")
    return state, reason, needs


def checks_table(ledger: Ledger) -> list[str]:
    """The `check` entries; each state names the input that would make it checkable."""
    found = _index(ledger)
    rows = []
    for name in CHECK_NAMES:
        state, reason, needs = _check_text(found[make("check", name=name, stat="state")].text)
        rows.append([SHORT_NAMES[name], state, escape_prose(reason), needs])
    passed, failed, unread = (
        found[make("check", name="(all)", stat=stat)].text
        for stat in ("n_passed", "n_failed", "n_not_checkable")
    )
    return [
        *_table(["check", "state", "reason", "checkable with"], rows),
        "",
        f"{passed} passed, {failed} failed, {unread} not checkable",
    ]


def parameters_table(ledger: Ledger) -> list[str]:
    """The `parameters` entries."""
    found = _index(ledger)
    rows = []
    for parameter in PARAMETERS:
        entry = found[make("parameters", name=parameter.name, stat=parameter.stat)]
        value = entry.text + ("%" if entry.unit == "percent" else "")
        rows.append([code_span(parameter.name), value, parameter.used_by, parameter.note])
    return _table(["name", "value", "used by", "note"], rows)


# ----------------------------------------------------------------------------- movement, splits


def _label(metric: str, age: str | None) -> str:
    """A metric as a table names it: a retention's with its age."""
    return escape_prose(metric if age is None else f"{metric}, D{age}")


def _by_kind(blocks: Sequence[list[str]]) -> list[str]:
    """The tables that have rows, a blank line between them."""
    lines: list[str] = []
    for block in blocks:
        if block:
            lines += ["", *block] if lines else block
    return lines


def movement_table(ledger: Ledger) -> list[str]:
    """The `movement` entries: one row for each metric and window, in the columns of a rate (the
    change in percentage points) for a metric that holds a change in points, else of an additive
    headline; a run with both kinds has a table of each."""
    found = _index(ledger)
    rates = {
        (keys["metric"], keys.get("age")) for _, keys in _entries_of(ledger, "movement")
        if keys["stat"] == "change_pp"
    }  # fmt: skip
    groups = dict.fromkeys(
        (keys["metric"], keys["win"], keys.get("age"))
        for _, keys in _entries_of(ledger, "movement")
    )
    blocks = []
    for rate, heads in ((False, _MOVEMENT_HEADS), (True, _RATE_HEADS)):
        rows = []
        for metric, win, age in groups:
            if ((metric, age) in rates) != rate:
                continue
            held = _held_by(found, "movement", win)
            where = {"age": age} if age is not None else {}
            cells = [
                _show(
                    found.get(
                        make("movement", metric=metric, win=win, seg="all", stat=stat, **where)
                    ),
                    held,
                )
                for stat in heads
            ]
            rows.append([_label(metric, age), _WINDOW_WORDS[win], *cells])
        blocks.append(_table(["metric", "window", *heads.values()], rows) if rows else [])
    return _by_kind(blocks)


def range_table(ledger: Ledger) -> list[str]:
    """The `range` entries: a row for each series and window, in the columns of a rate (the change
    in percentage points) for a metric that holds a change in points, else of an additive
    headline, and how to read them. Empty when the run has no range."""
    found = _index(ledger)
    rates = {
        keys["metric"] for _, keys in _entries_of(ledger, "movement") if keys["stat"] == "change_pp"
    }
    groups = dict.fromkeys(
        (keys["metric"], keys["seg"], keys["win"], keys.get("age"))
        for _, keys in _entries_of(ledger, "range")
    )
    blocks = []
    for rate, heads in ((False, _RANGE_HEADS), (True, _RANGE_RATE_HEADS)):
        rows = []
        for metric, seg, win, age in groups:
            if (metric in rates) != rate:
                continue
            held = _held_by(found, "range", win)
            where = {"age": age} if age is not None else {}
            cells = [
                _show(
                    found.get(make("range", metric=metric, win=win, seg=seg, stat=stat, **where)),
                    held,
                )
                for stat in heads
            ]
            rows.append([_label(metric, age), escape_prose(seg), _WINDOW_WORDS[win], *cells])
        blocks.append(_table(["metric", "series", "window", *heads.values()], rows) if rows else [])
    lines = _by_kind(blocks)
    return [*lines, "", RANGE_NOTE] if lines else []


def onset_lines(ledger: Ledger) -> list[str]:
    """A line for each series of the current window that has an onset, the shares of series with
    no change that have one beside the run's number of earlier changes, and the sentence that an
    onset is no test. Empty when no figure of an onset is there to print; a withheld one is not."""
    series: dict[str, dict[str, Entry]] = {}
    for entry, keys in _entries_of(ledger, "range"):
        if keys["win"] == "W1" and not entry.withheld and "age" not in keys:
            series.setdefault(keys["seg"], {})[keys["stat"]] = entry
    lines = []
    for seg, cells in series.items():
        if "onset" in cells:
            who = "the total" if seg == "all" else escape_prose(seg.partition("=")[2])
            days = f"; onset days: {cells['onset_days'].text}" if "onset_days" in cells else ""
            lines.append(f"- onset of {who}: {cells['onset'].text}{days}")
    if not lines:
        return []
    headline = _HEADLINE_RATE.format(n=series["all"]["n"].text)
    return [*lines, "", *_ONSET_RATES, headline, "", ONSET_SENTENCE]


def split_tables(ledger: Ledger, computed: Computed | None) -> list[str]:
    """Every row of each split, labelled marginal, the crossed cells last; for a ratio, the effects
    beneath each split (a dimension's end with the number of values beyond the top) and the effects
    of the numerator and the denominator at the end.
    A split with more values than the top is printed with each row beyond the top from `computed`
    in place of the row the ledger folds them into."""
    found = _index(ledger)
    splits: dict[tuple[str, str | None, str], dict[str, dict[str, Entry]]] = {}
    for entry, keys in _entries_of(ledger, "split"):
        where = (keys["metric"], keys.get("age"), keys["dim"])
        splits.setdefault(where, {}).setdefault(keys["seg"], {})[keys["stat"]] = entry
    held = _held_by(found, "split", "W1")
    typed = {split.dim: split for split in computed.additive} if computed else {}
    metric = computed.header.metric if computed else ""
    lines: list[str] = []
    for (name, age, dim), segs in splits.items():
        if lines:
            lines.append("")
        if age is not None:  # a retention's split is told by its metric and its age
            lines.append(_label(name, age))
        if dim == _TOTAL:
            lines.append(f"no segments: {_effects(segs['all'], _OVERALL, held)}")
        elif "rate_effect_pp" in segs.get("all", {}):  # a ratio's split: its whole is its effects
            lines += _ratio_block(dim, segs, computed, held, None if age is None else int(age))
        else:
            lines += _split_block(dim, segs, typed.get(dim), held, metric)
    return lines


def _effects(whole: Mapping[str, Entry], stats: Mapping[str, str], held: str) -> str:
    """`<words>: <the text of the entry>; ...` for each statistic of a whole, `withheld` and why
    in place of the text of an entry that has none. The names of segments, which a file gives,
    are escaped."""
    return "; ".join(
        f"{words}: {escape_prose(_show(whole.get(stat), held))}" for stat, words in stats.items()
    )


def _ratio_block(
    dim: str,
    segs: Mapping[str, Mapping[str, Entry]],
    computed: Computed | None,
    held: str,
    age: int | None = None,
) -> list[str]:
    """A ratio split: a row for each segment in rank order, the rows beyond the top in place of the
    row the ledger folds them into, then the effects of the whole and the number of values beyond
    the top. The crossed cells have the effects only. The reading rule follows a reversal."""
    whole = segs["all"]
    crossed = dim == _CROSSED
    lines = [MARGINAL, ""]
    if crossed:
        lines.append(f"crossed cells (effects only): {_effects(whole, _EFFECTS, held)}")
    else:
        beyond = ratio_cells(computed, dim, segs, age) if computed else {}
        shown = {
            seg: [_show(cells.get(stat), held) for stat in _RATIO_STATS]
            for seg, cells in segs.items()
            if seg != "all"
        }
        if beyond:
            shown.pop(f"{dim}=(other)", None)
        for seg, cells in beyond.items():
            shown[seg] = [
                _withheld(held) if held else cells.get(stat, "n/a") for stat in _RATIO_STATS
            ]
        rows = [[escape_prose(seg.removeprefix(f"{dim}=")), *cells] for seg, cells in shown.items()]
        heads = [escape_prose(dim), *_RATIO_STATS.values()]
        lines += [*_table(heads, rows), "", _effects(whole, {**_EFFECTS, **_BEYOND}, held)]
    if whole["reversal"].text == "yes":
        lines += ["", REVERSAL_READING]
    return lines


def _split_block(
    dim: str,
    segs: Mapping[str, Mapping[str, Entry]],
    typed: AdditiveSplit | None,
    held: str,
    metric: str,
) -> list[str]:
    crossed = dim == _CROSSED
    stats = _CROSSED_STATS if crossed else tuple(_SPLIT_STATS)
    whole = segs.get("all", {})
    flag = whole.get("shares_withheld")
    # a dimension says in its own entries whether the gross floor holds back its shares; the
    # crossed cells say it in the typed split only, and without it the reason is not known
    gross = flag.text == "yes" if flag is not None else getattr(typed, "shares_withheld", None)
    floor = {None: "", True: "gross floor", False: "share floor"}[gross]
    shown = {
        seg: {
            stat: _show(entry, held, floor if stat == "share_of_change" else "")
            for stat, entry in cells.items()
        }
        for seg, cells in segs.items()
        if seg != "all"
    }
    if typed is not None:
        beyond = [row for row in typed.rows if row.seg not in segs]
        if beyond:
            shown.pop("(other)" if crossed else f"{dim}=(other)", None)
        for row in beyond:
            shown[row.seg] = _typed_cells(metric, typed, row, held, floor)
    rows = [
        [
            escape_prose(seg if crossed else seg.removeprefix(f"{dim}=")),
            *(cells.get(stat, "n/a") for stat in stats),
        ]
        for seg, cells in shown.items()
    ]
    heads = [escape_prose("cell" if crossed else dim), *(_SPLIT_STATS[stat] for stat in stats)]
    lines = [MARGINAL, "", *_table(heads, rows)]
    if not crossed:
        residual, cuts, shares = (_show(whole.get(stat), held) for stat in _WHOLE_STATS)
        lines += [
            "",
            f"residual: {residual}; values beyond the top: {cuts}; shares withheld: {shares}",
        ]
    return lines


def _typed_cells(
    metric: str, split: AdditiveSplit, row: AdditiveRow, held: str, floor: str
) -> dict[str, str]:
    """The cells of a row that has no entry: its figures written as the entries write them, a
    share under its floor withheld, and every cell withheld when a failed check holds the split."""
    cells = {}
    for stat in _SPLIT_STATS:
        value = getattr(row, stat)
        if held:
            cells[stat] = _withheld(held)
        elif value is None:
            cells[stat] = _withheld("", floor) if stat == "share_of_change" else "n/a"
        else:
            location = make("split", metric=metric, win="W1", dim=split.dim, seg=row.seg, stat=stat)
            cells[stat] = number_fact(location, stat_class("split", stat), value).text
    return cells


def funnel_table(ledger: Ledger) -> list[str]:
    """The `funnel` entries: a row for each step but the first. Empty when the run has no funnel."""
    found = _index(ledger)
    steps: dict[str, dict[str, Entry]] = {}
    for entry, keys in _entries_of(ledger, "funnel"):
        steps.setdefault(keys["step"], {})[keys["stat"]] = entry
    held = _held_by(found, "funnel", "W1")
    rows = [
        [escape_prose(step), *(_show(cells.get(stat), held) for stat in _FUNNEL_HEADS)]
        for step, cells in steps.items()
    ]
    return _table(["step", *_FUNNEL_HEADS.values()], rows) if rows else []


def lifecycle_table(ledger: Ledger) -> list[str]:
    """The `lifecycle` entries: a row for each statistic the run holds, the current window's
    transition beside the base window's. Empty when the run has none."""
    found = _index(ledger)
    present = {keys["stat"] for _, keys in _entries_of(ledger, "lifecycle")}
    rows = [
        [
            stat.replace("_", " "),
            *(
                _show(
                    found.get(make("lifecycle", metric=METRIC, win=win, seg="all", stat=stat)),
                    _held_by(found, "lifecycle", win),
                )
                for win in _WINDOW_WORDS
            ),
        ]
        for stat in FAMILIES["lifecycle"].stats
        if stat in present
    ]
    return _table(["statistic", *_WINDOW_WORDS.values()], rows) if rows else []


_RETENTION_STATS: Final[tuple[str, ...]] = (
    "cell_state",
    "cohort_size_base",
    "cohort_size_current",
    "retained_base",
    "retained_current",
)
_RETENTION_HEADS: Final[tuple[str, ...]] = (
    "segment",
    "cells",
    "installs base",
    "installs current",
    "retained base",
    "retained current",
    "base % (Wilson)",
    "current % (Wilson)",
    "change (x100 = pp)",
    "level %",
    "segments add to all",
)


def _interval(low: Entry | None, high: Entry | None, held: str) -> str:
    """`<low> to <high>` from two entries; `n/a` when the ledger holds either no entry, and
    `withheld` and why when an entry has no text."""
    if low is None or high is None:
        return "n/a"
    return _withheld(held) if low.withheld or high.withheld else f"{low.text} to {high.text}"


def retention_tables(ledger: Ledger, computed: Computed | None) -> list[str]:
    """The `retention` entries: a table for each age and window, a row for the `all` row and each
    segment value, with the intervals of each window and of the change; then what a retained
    install is, and the ages that the file holds and the header does not declare."""
    found = _index(ledger)
    cells: dict[tuple[str, str, str], dict[str, dict[str, Entry]]] = {}
    for entry, keys in _entries_of(ledger, "retention"):
        where = (keys["metric"], keys["age"], keys["win"])
        cells.setdefault(where, {}).setdefault(keys["seg"], {})[keys["stat"]] = entry
    if not cells:
        return []
    lines: list[str] = []
    definition = ""
    for (metric, age, win), segs in cells.items():
        held = _held_by(found, "retention", win)
        rows = []
        for seg, stats in segs.items():
            definition = definition or _show(stats.get("definition"), held)
            counts = [_show(stats.get(stat), held) for stat in _RETENTION_STATS]
            wilson = [
                _interval(stats.get(f"wilson_low_{side}"), stats.get(f"wilson_high_{side}"), held)
                for side in ("base", "current")
            ]
            change = _interval(stats.get("newcombe_low"), stats.get("newcombe_high"), held)
            rest = [_show(stats.get(stat), held) for stat in ("interval_level", "segment_sum")]
            rows.append([escape_prose(seg), *counts, *wilson, change, *rest])
        lines += [f"{_label(metric, age)}, {_WINDOW_WORDS[win]}", ""]
        lines += [*_table(list(_RETENTION_HEADS), rows), ""]
    lines.append(f"definition: {escape_prose(definition)}")
    declared = {int(age) for _, age, _ in cells}
    extra = sorted(set(computed.retention_ages) - declared) if computed else []
    if extra:
        names = ", ".join(f"D{age}" for age in extra)
        verb = "is" if len(extra) == 1 else "are"
        lines.append(
            f"{names} {verb} in the file and not declared in the header: listed, not compared"
        )
    return lines


_INSTALLS_NULL_RATES: Final[tuple[str, ...]] = (
    "In series of daily installs with no change at all (about 520 a day; 20,000 draws of an"
    " install process, seed 7):",
    "- a first day below the base week (above for a rise) exists in 94% and is the first day of"
    " the window in 48%",
    "- all 7 days are below in 4.4% and 6 or more in 14%",
    "- an installs onset exists in 19%",
    "A date alone is no finding: a sentence about it states the change and the days with it.",
)


def installs_table(ledger: Ledger) -> list[str]:
    """The `installs` entries: a row for the `all` row and each segment value, with the days of the
    current window below the base week (above it for a rise) and the onset when the daily sizes
    were read, and the shares of series with no change that have such days. Without the daily
    sizes (7-day cohorts) the sizes only; without any entry, that they were not read."""
    found = _index(ledger)
    segs: dict[str, dict[str, Entry]] = {}
    for entry, keys in _entries_of(ledger, "installs"):
        segs.setdefault(keys["seg"], {})[keys["stat"]] = entry
    if not segs:
        return ["the installs of the scope were not read"]
    held = _held_by(found, "installs", "W1")
    side = "above" if any("first_day_above_base" in stats for stats in segs.values()) else "below"
    daily = any(f"first_day_{side}_base" in stats for stats in segs.values())
    stats = ["base", "current", "change_pct"]
    heads = ["segment", "installs base", "installs current", "change %"]
    if daily:
        stats += [f"first_day_{side}_base", f"days_{side}_base", "installs_onset"]
        heads += [f"first day {side} base", f"days {side} base", "installs onset"]
    rows = [
        [escape_prose(seg), *(_show(cells.get(stat), held) for stat in stats)]
        for seg, cells in segs.items()
    ]
    table = _table(heads, rows)
    if not daily:
        return [*table, "", "the daily installs of the scope were not read"]
    return [*table, "", *_INSTALLS_NULL_RATES]


_CONTRAST_STATS: Final[Mapping[str, str]] = {
    "rate_before": "before %",
    "rate_from": "from %",
    "change_pp": "change (x100 = pp)",
}


def contrast_table(ledger: Ledger) -> list[str]:
    """The `contrast` entries: a row for each event, the retention before and from its start over
    whole weeks each side, with the interval of the change. Empty when the run has none."""
    found = _index(ledger)
    events: dict[tuple[str, str, str], dict[str, Entry]] = {}
    for entry, keys in _entries_of(ledger, "contrast"):
        events.setdefault((keys["ev"], keys["seg"], keys["age"]), {})[keys["stat"]] = entry
    if not events:
        return []
    held = _held_by(found, "contrast", None)
    rows = [
        [
            escape_prose(ev),
            escape_prose(seg),
            f"D{age}",
            *(_show(cells.get(stat), held) for stat in _CONTRAST_STATS),
            _interval(cells.get("low"), cells.get("high"), held),
            _show(cells.get("interval_level"), held),
            _show(cells.get("days_each_side"), held),
        ]
        for (ev, seg, age), cells in events.items()
    ]
    heads = ["event", "scope", "age", *_CONTRAST_STATS.values()]
    heads += ["interval (x100 = pp)", "level %", "days each side"]
    return _table(heads, rows)


def looks_line(ledger: Ledger) -> list[str]:
    """`<k> of <m> looks exceeded` from the `looks` entries; empty when the run has none."""
    counts = {keys["stat"]: entry.text for entry, keys in _entries_of(ledger, "looks")}
    return [f"{counts['k']} of {counts['m']} looks exceeded"] if counts else []


# ----------------------------------------------------------------------------- the change log

_EVENT_HEADS: Final[tuple[str, ...]] = (
    "event",
    "date",
    "kind",
    "scope",
    "name",
    "onset",
    "lag from start (days)",
    "lag from end (days)",
    "in window",
    "scope moved",
    "scope share %",
    "overlaps",
    "evidence level",
    "chance count",
)
_RELATION_CELLS: Final[tuple[str, ...]] = (
    "onset",
    "lag_start",
    "lag_end",
    "in_window",
    "scope_moved",
    "scope_share",
    "overlaps",
)


def events_table(ledger: Ledger) -> list[str]:
    """The log, a row for each event in the log's order, with what its relation says of it, the
    evidence level (1 when the onset is in the window and the scope moved, else 0) and the chance
    count beside it; then the caveat of the log. An event the ledger holds no relation of reads
    `scope not checkable`. Empty when the run has no log."""
    found = _index(ledger)
    relations: dict[str, dict[str, Entry]] = {}
    series: dict[str, str] = {}
    for entry, keys in _entries_of(ledger, "relation"):
        relations.setdefault(keys["ev"], {})[keys["stat"]] = entry
        series[keys["ev"]] = keys["seg"]
    chances: dict[str, dict[str, Entry]] = {}
    for entry, keys in _entries_of(ledger, "candidates"):
        chances.setdefault(keys["seg"], {})[keys["stat"]] = entry
    held = _held_by(found, "relation", "W1")
    rows = []
    for entry, keys in _entries_of(ledger, "event"):
        if keys["stat"] != "description":
            continue
        # the id, the days, the kind and the scope hold no ` | `, and the name takes the rest
        ev, days, kind, scope, name = [*entry.text.split(" | ", 4), "", "", "", "", ""][:5]
        read = relations.get(ev, {})
        cells = [_show(read.get(stat), held) for stat in _RELATION_CELLS]
        rows.append(
            [
                *(escape_prose(text) for text in (ev, days, kind, scope, name)),
                *cells,
                _evidence_level(read, held),
                _chance_count(found, chances.get(series[ev]), held) if read else "n/a",
            ]
        )
    caveat = found.get(make("coverage", stat="caveat"))
    if caveat is None:
        return []
    return [*_table(_EVENT_HEADS, rows), "", escape_prose(caveat.text)]


def _evidence_level(read: Mapping[str, Entry], held: str) -> str:
    if not read:
        return "scope not checkable"
    in_window, moved = read["in_window"], read["scope_moved"]
    if in_window.withheld or moved.withheld:
        return _withheld(held)
    return "1" if (in_window.text, moved.text) == ("yes", "yes") else "0"


def _chance_count(found: Mapping[str, Entry], counts: Mapping[str, Entry] | None, held: str) -> str:
    """How often a window of L days up to a day holds as many events as the onset's has."""
    if not counts:
        return "no onset date"
    if any(entry.withheld for entry in counts.values()):
        return _withheld(held)
    wanted, checked, at_least = (
        counts[stat].text for stat in ("n_in_L", "n_days_checked", "n_days_at_least")
    )
    days = found[make("parameters", name="L", stat="value")].text
    return (
        f"{at_least} of {checked} days had {wanted} or more listed events"
        f" in the {days} days up to them"
    )


# ----------------------------------------------------------------------------- Not shown


def blocker_line(blocker: Blocker) -> str:
    """The line `- <code>: <text> Clears with: <input>.` that the final text must hold. The text
    ends in a full stop; the clearing input is the code's own words and keeps its code spans."""
    text = escape_prose(blocker.text)
    stop = "" if text.endswith(".") else "."
    return f"- {blocker.code}: {text}{stop} Clears with: {blocker.clears}."


def not_shown(gates: Gates) -> list[str]:
    """Every blocker with its clearing input."""
    return [blocker_line(blocker) for blocker in blockers_printed(gates)]


# ----------------------------------------------------------------------------- model sentences

# What `none` would be tested by: it predicts nothing, so no entry can fit it.
_NO_PREDICTION: Final[str] = "a test needs client and server counts; break location by install day"


def fit_line(ledger: Ledger, gates: Gates, sentence: Sentence) -> str:
    """The fit of a hypothesis, as a list item like the entries under it (a line that is no item
    would join the last of them when the page is drawn): its cause kind and prediction, the fit as
    code reads it, the entries that the fit read and the check. The fit of a sentence that names
    an event is the one that the gate of that event holds, which reads the event's relation; any
    other is read here from the entries of the segment the sentence declares (`all` when it
    declares none). A prediction that is `none` is always `cannot_say`, and the line names what
    would test it. A hypothesis that was kept has a cause kind and a check; an event that the
    gates do not hold, or one that holds no fit of the prediction, is a bug of the run and
    raises KeyError."""
    predicts = sentence.predicts or "none"
    if sentence.event is not None and predicts != "none":
        held = {(gate.ev, f.predicts): f for gate in gates.events for f in gate.fits}
        fit = held[(sentence.event, predicts)]
    else:  # the headline kind is read only for an event
        fit = hypotheses.fit(
            ledger,
            predicts,
            scope=sentence.segment or "all",
            event=sentence.event,
            headline_kind="additive",
        )
    detail = _NO_PREDICTION if predicts == "none" else fit.detail
    state = f"{fit.state} ({escape_prose(detail)})" if detail else fit.state
    return (
        f"  - fit: {sentence.cause_kind}, {predicts}: {state}; "
        f"entries read: {', '.join(fit.reads) or 'none'}; "
        f"check: {escape_prose(sentence.check)}"
    )


def support_line(sentence: Sentence, *, fall: bool) -> str:
    """What a `run_check` expects to see, written from its typed `expect` and from the check, never
    from the words of the sentence, as a list item like the fit line. A rollback or a pause is
    expected to bring the metric back inside its usual range; any other check compares a holdout
    with the exposed group, in which a fall is expected to be higher in the holdout and a rise
    lower. `fall` says whether the headline fell."""
    expect = sentence.expect
    scope = f"{escape_prose(expect.metric)} for {escape_prose(expect.segment)}"
    if sentence.check in ("rollback", "pause"):
        return (
            f"  - support: {scope} is back inside its usual range within {expect.within_days} days"
        )
    return (
        f"  - support: {scope} is {'higher' if fall else 'lower'} in the holdout than in the "
        f"exposed group after {expect.duration_weeks} weeks, with {expect.share_percent}% of the "
        "scope held out"
    )


def data_needs_line(check: str, *, k_weeks: int = K_WEEKS) -> str:
    """What a typed `run_check` needs to be read, written from its check alone, as a list item
    like the support line: a rollback or a pause needs the scope's series for `7 * k_weeks` days
    before the action and the days after it; any other check needs the exposed and the held-out
    counts of the scope and the metric, per day."""
    if check in ("rollback", "pause"):
        return (
            f"  - data needs: a series of the scope for {7 * k_weeks} days before the action "
            "and the days after it"
        )
    return (
        "  - data needs: the exposed and the held-out counts of the scope, and the metric, per day"
    )


def not_supported(dropped: tuple[Dropped, ...]) -> list[str]:
    """The sentences that failed a check after the repairs, each by its number, its section and the
    rules it broke, then one line for the place of each problem. Never the text of a sentence or the
    words of a problem: a model wrote both."""
    lines: list[str] = []
    for item in dropped:
        sentence = item.sentence
        codes = ", ".join(dict.fromkeys(problem.code for problem in item.problems))
        lines.append(f"- {sentence.id} ({sentence.section}): rules {codes}")
        lines += [
            f"  - [{problem.code}] {escape_prose(problem.where)}" for problem in item.problems
        ]
    return lines


# ----------------------------------------------------------------------------- gates and premise

_GATE_INDENT: Final[str] = "  "
_GATE_CONTINUED: Final[str] = " " * 10  # under the first word after `  6 pass; `
# The reading of condition 7 in the final text, where a recommendation has discharged the rival.
_DISCHARGED: Final[str] = "discharged by a recommendation (`gate.rival`), not by a reading: "
_NOTICE: Final[str] = (
    "This recommendation is in the model's own words and is checked only by the gate, the cites, "
    "the event frames and the word lists; a paraphrase of a causal recommendation can pass. "
    "Read it before it is used."
)


def free_text_notice() -> str:
    """The line that stands beside a free-text recommendation and that the final text must hold."""
    return _NOTICE


def gate_line(gates: Gates, ev: str, *, final: bool) -> list[str]:
    """The gate of one event as the report prints it: the event, its state, then its seven
    conditions, each with its reading; the continued lines of a reading are indented. The log's
    words (the name, the scope and the words that quote them) are escaped one line at a time. In the
    final text condition 7 is not an order that a sentence of the report must meet but what a
    recommendation has been given to discharge: the rivals that are left and what is read of them.
    A condition that reads nothing for want of entries says `not read` and the state's words."""
    gate = next(held for held in gates.events if held.ev == ev)
    head = (
        f"{ev} {escape_prose(gate.name)} ({gate.kind}, scope {escape_prose(gate.scope)}): "
        f"gate.state {gate.state}"
    )
    lines = [head + (STATE_OPEN_TAIL if gate.open else "")]
    for condition in gate.conditions:
        if final and condition.number == 7:
            lines.append(f"{_GATE_INDENT}7 {_final_reading(gate)}")
            continue
        first, *rest = (escape_prose(piece) for piece in condition.text.split("\n"))
        lines.append(
            f"{_GATE_INDENT}{condition.number} {condition.state}" + (f"; {first}" if first else "")
        )
        lines += [_GATE_CONTINUED + piece for piece in rest]
    return lines


def _final_reading(gate: EventGate) -> str:
    """Condition 7 of the final text: the rivals as `gate.rival` names them, with what is read."""
    said = [
        f"rival {rival_name(rival)} {'still ' * (rival.fit.state == 'fits')}"
        + escape_prose(hypotheses.fit_reading(rival.fit))
        for rival in gate.rivals
    ]
    return _DISCHARGED + ("; ".join(said) or f"rival {gate.rival}")


def named_cause_row(ledger: Ledger, gates: Gates) -> list[str]:
    """The cause the brief names, with the event it was resolved to and that event's fits; empty
    when the brief names none. When the quote names more than one event none is resolved and the
    row says which matched."""
    found = _index(ledger)
    quote, resolved = (
        found.get(make("premise", stat=stat)) for stat in ("cause_text", "cause_event")
    )
    if quote is None or resolved is None or quote.text == NOT_STATED:
        return []
    names = {gate.ev: gate.name for gate in gates.events}  # as the reader named them
    row = f'- named cause: "{escape_prose(quote.text)}"; resolved event: '
    if resolved.text == NO_EVENT:
        matches = [ev for ev, name in names.items() if quote_in(quote.text, name)]
        return [row + NO_EVENT + (f" (matches: {', '.join(matches)})" if matches else "")]
    gate = next(held for held in gates.events if held.ev == resolved.text)
    fits = "; ".join(hypotheses.fit_words(read) for read in gate.fits)
    name = escape_prose(names[resolved.text])
    return [row + f"{resolved.text} ({name}); fits: {escape_prose(fits)}"]
