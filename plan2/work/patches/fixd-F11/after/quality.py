"""The seven data checks and their three states; all seven entries exist from the first run."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction
from itertools import pairwise
from typing import Final, Literal

from analyst_iv_diagnose.cohorts import cell_state, older_cells, retention_cells
from analyst_iv_diagnose.header import Header
from analyst_iv_diagnose.periods import (
    DateRange,
    PeriodError,
    Windows,
    parse_instant,
    parse_period,
)
from analyst_iv_diagnose.problems import Question
from analyst_iv_diagnose.readers.breakdown import TOTAL, Breakdown, Row
from analyst_iv_diagnose.readers.changelog import Event
from analyst_iv_diagnose.readers.players import Players
from analyst_iv_diagnose.readers.retention import Cell, RetentionTable

CheckName = Literal[
    "window_shape",
    "partial_window",
    "rows_complete",
    "parts_sum_to_total",
    "late_arriving_data",
    "definition_or_tracking_change",
    "players_tie_out",
]
CHECK_NAMES: Final[tuple[CheckName, ...]] = (
    "window_shape",
    "partial_window",
    "rows_complete",
    "parts_sum_to_total",
    "late_arriving_data",
    "definition_or_tracking_change",
    "players_tie_out",
)
# The words a product action must name when a check is not_checkable.
SHORT_NAMES: Final[Mapping[CheckName, str]] = {
    "window_shape": "window shape",
    "partial_window": "partial window",
    "rows_complete": "missing or duplicate rows",
    "parts_sum_to_total": "parts sum to total",
    "late_arriving_data": "late-arriving data",
    "definition_or_tracking_change": "definition or tracking change",
    "players_tie_out": "players tie-out",
}
NO_PLAYERS_FILE: Final = "no players file was given"  # why `players_tie_out` cannot run
CheckState = Literal["passed", "failed", "not_checkable"]
CheckAction = Literal["rerun_when_complete", "fix_tracking", "provide_data", "investigate"]


@dataclass(frozen=True, kw_only=True)
class Check:
    """One check and what it found."""

    name: CheckName
    state: CheckState
    reason: str  # "" when passed
    needs: str  # the input that would make it checkable ("" when passed)
    withholds: tuple[str, ...]  # families whose entries a failure withholds; () for none
    action: CheckAction | None


@dataclass(frozen=True, kw_only=True)
class Withhold:
    """What a failed check withholds from the ledger and the action it allows."""

    windows: Literal["none", "W1", "every"]  # the W1 entries only, or every window pair
    families: tuple[str, ...]
    action: CheckAction | None


_ENTRY_FAMILIES: Final[tuple[str, ...]] = (
    "movement",
    "split",
    "funnel",
    "range",
    "relation",
    "candidates",
    "installs",
    "retention",
    "contrast",
)

# The one table: a failed check to the families it withholds and the action it allows.
WITHHOLDS: Final[Mapping[CheckName, Withhold]] = {
    "window_shape": Withhold(windows="none", families=(), action=None),
    # a partial last day also holds back the transition of the players, which ends on that day
    "partial_window": Withhold(
        windows="W1", families=(*_ENTRY_FAMILIES, "lifecycle"), action="rerun_when_complete"
    ),
    "rows_complete": Withhold(windows="every", families=_ENTRY_FAMILIES, action="fix_tracking"),
    "parts_sum_to_total": Withhold(
        windows="every", families=_ENTRY_FAMILIES, action="fix_tracking"
    ),
    "late_arriving_data": Withhold(windows="none", families=(), action="provide_data"),
    "definition_or_tracking_change": Withhold(windows="none", families=(), action="fix_tracking"),
    "players_tie_out": Withhold(windows="every", families=("lifecycle",), action="fix_tracking"),
}


def reaches(windows: Literal["none", "W1", "every"], win: str | None) -> bool:
    """Whether a check that withholds these windows withholds an entry of this window: an entry
    with no window (the contrast) is withheld as the entries of W1 are."""
    return windows == "every" or (windows == "W1" and win in ("W1", None))


# The input that would make a check checkable, printed beside a check that failed or could not run.
# window_shape is not here: it never fails, a mismatch of the windows is a question.
_NEEDS: Final[Mapping[str, str]] = {
    "partial_window": "data_through in the header",
    "rows_complete": "the tables",
    "parts_sum_to_total": "a (total) row in the breakdown",
    "late_arriving_data": "ingestion times or an earlier export",
    "definition_or_tracking_change": "a definition_change or tracking_change row in the change log",
    "players_tie_out": "a players file and a matching breakdown",
}
# the same for the sums of a retention table: with no segment column, and with rows that do not add
_RETENTION_COLUMN: Final = "a segment column in the retention table"
_RETENTION_SUMS: Final = "a retention table whose segment rows add to its all row"
# the kinds of the log that break a series
_CHANGES: Final = ("definition_change", "tracking_change")
_WINDOW_LENGTHS: Final = (1, 7)  # days
_BASIS_DAYS: Final = {"week_over_week": 7, "day_vs_week_earlier": 1}
_WEEK = 7
_CASE_ONLY: Final = "differ only in letter case"


def run_checks(
    header: Header,
    windows: Windows,
    breakdown: Breakdown | None,
    *,
    retention: RetentionTable | None = None,
    changelog: tuple[Event, ...] | None = None,
    players: Players | None = None,
) -> tuple[Check, ...]:
    """Run the seven checks in CHECK_NAMES order; an absent input gives not_checkable.

    The windows are built before the checks run, so `window_shape` has passed by then. The
    retention table is read by `partial_window` (for a retention headline), `rows_complete` and
    `parts_sum_to_total`. `changelog` is the rows of the change log, `None` when no log was given,
    and `players` the players file as read, `None` when none was.
    """
    return (
        _check("window_shape", "passed"),
        _partial_window(header, windows, retention),
        _rows_complete(breakdown, header.funnel_steps, retention, header, windows),
        _parts_sum_to_total(breakdown, retention, header, windows),
        _check(
            "late_arriving_data",
            "not_checkable",
            "no input of version 1 carries ingestion times",
        ),
        _definition_or_tracking_change(changelog, windows),
        _players_tie_out(players, breakdown, windows),
    )


def window_shape_questions(header: Header) -> tuple[Question, ...]:
    """The window mismatches, one Question each (exit 5); a mismatch is never a check state."""
    current, base = header.current, header.base
    long = [
        _question(
            key, f"{key} {window.iso()} is a {window.days}-day window; a window is 7 days or 1 day"
        )
        for key, window in (("current", current), ("base", base))
        if window.days not in _WINDOW_LENGTHS
    ]
    if long:
        return tuple(long)
    questions = []
    if base != _a_week_before(current):
        questions.append(
            _question(
                "base",
                f"base {base.iso()} is not the current window {current.iso()} shifted back 7 days",
            )
        )
    days = _BASIS_DAYS[header.basis]
    if current.days != days:
        questions.append(
            _question(
                "basis",
                f"basis {header.basis} is for {days}-day windows"
                f" but current is a {current.days}-day window ({current.iso()})",
            )
        )
    return tuple(questions)


def _question(key: str, text: str) -> Question:
    return Question(kind="data", path=f"header.{key}", text=text)


def _a_week_before(window: DateRange) -> DateRange | None:
    try:
        return window.shifted(-_WEEK)
    except PeriodError:
        return None


def _check(name: CheckName, state: CheckState, reason: str = "", needs: str | None = None) -> Check:
    """One check; what a failure withholds and allows is read from WITHHOLDS and nowhere else.
    `needs` is the input that would make it checkable when it is not the one of the table."""
    failed = state == "failed"
    return Check(
        name=name,
        state=state,
        reason=reason,
        needs="" if state == "passed" else needs or _NEEDS[name],
        withholds=WITHHOLDS[name].families if failed else (),
        action=WITHHOLDS[name].action if failed else None,
    )


def _partial_window(header: Header, windows: Windows, retention: RetentionTable | None) -> Check:
    """Complete only when the export says that it holds the whole last day of the window. For a
    retention headline: when every cell of the total, at the headline age, of both windows is
    observable (failed: a cell is not yet observable, and a cohort with no row is such a cell;
    not_checkable: one is provisional)."""
    if header.headline == "retention":
        return _cells_complete(header, windows, retention)
    last = windows.current.last
    if header.as_of <= last:
        reason = f"as_of {header.as_of} is not after the last day {last}"
        return _check("partial_window", "failed", reason)
    if header.data_through is None:
        reason = (
            "data_through is not given:"
            " date arithmetic alone cannot show that the last day is complete"
        )
        return _check("partial_window", "not_checkable", reason)
    if parse_instant(header.data_through) < (last + timedelta(days=1), 0):
        reason = f"data_through {header.data_through} is before the end of the last day {last}"
        return _check("partial_window", "failed", reason)
    return _check("partial_window", "passed")


def _cells_complete(header: Header, windows: Windows, table: RetentionTable) -> Check:
    age = header.retention.ages[0] if header.retention else 1
    due = {
        cohort for window in (windows.base, windows.current) for cohort in _cohorts(table, window)
    }
    held = [
        cell
        for cell in table.cells
        if cell.dim is None and cell.age == age and (cell.cohort_start, cell.cohort_end) in due
    ]
    # a cohort with no row at the age is a cell that is not there: it is read as blank, so that a
    # window with a cohort that is not yet observable is not valued over the cohorts that are
    units = {cell.age: cell.age_unit for cell in table.cells}
    lacking = due - {(cell.cohort_start, cell.cohort_end) for cell in held}
    cells = sorted(
        [*held, *(_blank(table, units, start, end, age, None, "all") for start, end in lacking)],
        key=lambda cell: cell.cohort_start,
    )
    states = {"not_yet_observable": [], "provisional": []}
    for cell in cells:
        state = cell_state(cell, header, header.as_of)
        if state in states:
            states[state].append(
                f"the D{age} cell of cohort {cell.cohort_start} is {_WORDS[state]}"
            )
    for state, check in (("not_yet_observable", "failed"), ("provisional", "not_checkable")):
        if found := states[state]:
            reason = found[0] if len(found) == 1 else f"{len(found)} cells; first: {found[0]}"
            return _check("partial_window", check, reason)  # type: ignore[arg-type]
    return _check("partial_window", "passed")


_WORDS: Final = {"not_yet_observable": "not yet observable", "provisional": "provisional"}


def _cohorts(table: RetentionTable, window: DateRange) -> list[tuple[date, date]]:
    """The cohorts a window holds: each of its days, or for 7-day cohorts the window itself."""
    if table.cohort_grain == "week":
        return [(window.first, window.last)]
    return [(day, day) for day in window.dates()]


def _rows_complete(
    data: Breakdown | None,
    steps: tuple[str, ...],
    retention: RetentionTable | None,
    header: Header,
    windows: Windows,
) -> Check:
    if data is None and retention is None:
        return _check("rows_complete", "not_checkable", "no breakdown was given")
    wanted = (("base window", windows.base), ("current window", windows.current))
    holes, first = (
        (0, "") if data is None else _holes(data, steps if data.kind == "funnel" else (), wanted)
    )
    faults = [] if retention is None else _retention_faults(retention, header, windows)
    if data is not None and retention is not None:
        faults = [*_other_letters(data, retention), *faults]
    holes += len(faults)
    if not holes:
        return _check("rows_complete", "passed")
    first = first or faults[0]
    reason = first if holes == 1 else f"{holes} missing or duplicate rows; first: {first}"
    return _check("rows_complete", "failed", reason)


def _other_letters(data: Breakdown, table: RetentionTable) -> list[str]:
    """The columns and segment values of the retention table that the breakdown writes in other
    letters (`ios` and `iOS`, `Platform` and `platform`), each named with both spellings: the two
    tables are joined by the exact spelling, so such a segment would meet no row of the breakdown.
    A value that the breakdown does not hold in any letters is no fault."""
    faults = []
    for column in table.segment_columns:
        held = {cell.seg for cell in table.cells if cell.dim == column}
        for index, dim in enumerate(data.dimensions):
            if column.casefold() != dim.casefold():
                continue
            if column != dim:
                faults.append(f"retention column {column} and breakdown column {dim} {_CASE_ONLY}")
            values = sorted({row.dims[index] for row in data.rows} - {TOTAL})
            for seg in sorted(held - set(values)):
                other = next(
                    (value for value in values if value.casefold() == seg.casefold()), None
                )
                if other is not None:
                    faults.append(
                        f"retention {column}={seg} and breakdown {dim}={other} {_CASE_ONLY}"
                    )
    return faults


def _retention_faults(table: RetentionTable, header: Header, windows: Windows) -> list[str]:
    """What is wrong with the cells, in words: a row that repeats an earlier one, a cell of a
    declared age that is blank or has no row although it is due, and a cohort whose size is not
    the same in every age row. A cell that is not yet observable may be blank; an age that the
    header does not declare is not read but for the size of its cohorts."""
    ages = header.retention.ages if header.retention else (1, 7, 30)
    faults: list[str] = []
    rows: dict[tuple[date, date, int, str | None, str], Cell] = {}
    for cell in table.cells:
        key = (cell.cohort_start, cell.cohort_end, cell.age, cell.dim, cell.seg)
        if key not in rows:
            rows[key] = cell
            continue
        where = f"row {cell.line} (first at row {rows[key].line})"
        name = f"{cell.cohort_start} D{cell.age} {_row_name(cell.dim, cell.seg)}"
        faults.append(f"{name} is repeated at {where}")
    units = {cell.age: cell.age_unit for cell in table.cells}
    for dim, seg in dict.fromkeys([(None, "all"), *((cell.dim, cell.seg) for cell in table.cells)]):
        for window in (windows.base, windows.current):
            for start, end in _cohorts(table, window):
                for age in ages:
                    found = rows.get((start, end, age, dim, seg))
                    blank = _blank(table, units, start, end, age, dim, seg)
                    if cell_state(found or blank, header, header.as_of) != "missing":
                        continue
                    name = f"{start} D{age} {_row_name(dim, seg)}"
                    faults.append(f"{name} is blank" if found else f"{name} has no row")
    sizes: dict[tuple[date, str | None, str], dict[int, int]] = {}
    for cell in rows.values():
        sizes.setdefault((cell.cohort_start, cell.dim, cell.seg), {})[cell.age] = cell.cohort_size
    for (start, dim, seg), by_age in sizes.items():
        (age, size), *later = sorted(by_age.items())
        if other := next(((a, n) for a, n in later if n != size), None):
            name = f"{start} {_row_name(dim, seg)}"
            faults.append(f"{name} has cohort_size {size} at D{age} and {other[1]} at D{other[0]}")
    return faults


def _blank(
    table: RetentionTable,
    units: dict[int, Literal["day", "week"]],
    start: date,
    end: date,
    age: int,
    dim: str | None,
    seg: str,
) -> Cell:
    """The cell that a row the table lacks would be: blank, of nobody."""
    unit = units.get(age, "week" if table.cohort_grain == "week" else "day")
    return Cell(
        cohort_start=start, cohort_end=end, age=age, age_unit=unit,
        cohort_size=0, retained=None, dim=dim, seg=seg, line=0,
    )  # fmt: skip


def _row_name(dim: str | None, seg: str) -> str:
    return "all" if dim is None else f"{dim}={seg}"


def _holes(
    data: Breakdown, steps: tuple[str, ...], wanted: tuple[tuple[str, DateRange], ...]
) -> tuple[int, str]:
    """How many rows are missing, repeated or untrue, and the first of them in words: a period
    with no row between the first and the last, a period of a window that the table does not reach
    (`wanted`: a name and a window each; a window is valued only when the table holds all its
    days), a row that repeats an earlier one, a cell (a funnel step too) that a period lacks
    although another has it, a numerator over no denominator, a funnel step with more users than
    the step before. The reader kept every row as found; nothing is repaired."""
    periods = data.periods()
    stride = timedelta(days=1 if data.grain == "day" else _WEEK)
    days = {_first_day(period) for period in periods}
    first, last = min(days), max(days)
    gaps = (last - first) // stride + 1 - len(days)
    gap = ""
    if gaps:
        day = first
        while day in days:
            day += stride
        between = f"between the first period {periods[0]} and the last {periods[-1]}"
        gap = f"no rows for {_label(day, data.grain)}, {between}"
    # a day of a window outside [first, last] is no gap of the table, and it is no one's zero either
    short = [
        (day, name, window)
        for name, window in wanted
        for day in _window_periods(window, data.grain)
        if not first <= day <= last
    ]
    reach = ""
    if short:
        day, name, window = min(short, key=lambda found: found[0])
        side = (
            f"after the last period {periods[-1]}"
            if day > last
            else f"before the first period {periods[0]}"
        )
        reach = (
            f"no rows for {_label(day, data.grain)}, which the {name} {window.iso()} holds, {side}"
        )

    seen: dict[tuple[date | str, tuple[str, ...], str | None], Row] = {}
    repeats, repeat = 0, ""
    for row in data.rows:
        key = (row.period, row.dims, row.step)
        if key not in seen:
            seen[key] = row
            continue
        repeats += 1
        named = f"{row.period} {_cell(data, row.dims, row.step)}"
        repeat = repeat or f"{named} is repeated at row {row.line} (first at row {seen[key].line})"

    present: dict[tuple[tuple[str, ...], str | None], set[date | str]] = {}
    for period, dims, step in seen:
        present.setdefault((dims, step), set()).add(period)
    for dims in {dims for dims, _ in present}:  # a step that no period has is a cell too
        for step in steps:
            present.setdefault((dims, step), set())
    absent = sum(len(periods) - len(where) for where in present.values())
    lacking = next(
        (
            f"{period} has no row for {_cell(data, dims, step)}"
            for period in periods
            for (dims, step), where in present.items()
            if period not in where
        ),
        "",
    )

    untrue = [
        f"{period} {_cell(data, dims)} has a numerator and no denominator at row {row.line}"
        for (period, dims, _), row in seen.items()
        if row.numerator and not row.denominator
    ]
    for period, dims in dict.fromkeys((period, dims) for period, dims, _ in seen):
        for earlier, later in pairwise(steps):
            before, after = seen.get((period, dims, earlier)), seen.get((period, dims, later))
            if before and after and after.value > before.value:
                named = f"{period} {_cell(data, dims)}"
                untrue.append(f"{named}: {later} has more users than {earlier}")
    count = gaps + len(short) + repeats + absent + len(untrue)
    return count, gap or reach or repeat or lacking or next(iter(untrue), "")


def _window_periods(window: DateRange, grain: str) -> tuple[date, ...]:
    """The first days of the periods that make a window: its days, or its week (a window that is
    not one ISO week of a week-grain table has none: the arithmetic refuses it in words)."""
    if grain == "day":
        return window.dates()
    return (window.first,) if window.week_label() else ()


def _first_day(period: date | str) -> date:
    return period if isinstance(period, date) else parse_period(period).first


def _label(day: date, grain: str) -> str:
    """A period as the file writes it, from its first day."""
    if grain == "day":
        return day.isoformat()
    year, week, _ = day.isocalendar()
    return f"{year:04d}-W{week:02d}"


def _cell(data: Breakdown, dims: tuple[str, ...], step: str | None = None) -> str:
    """A cell as the change log writes a scope: `platform=iOS;country=US`, or `(total)`; a funnel
    cell adds its step."""
    if all(value == TOTAL for value in dims):
        name = TOTAL
    else:
        name = ";".join(
            f"{dimension}={value}" for dimension, value in zip(data.dimensions, dims, strict=True)
        )
    return name if step is None else f"{name}, step {step}"


def _counts(row: Row) -> dict[str, Fraction]:
    """What a row counts, by name: a ratio row its numerator and its denominator, a funnel row the
    users at its step, an additive row its value."""
    if row.numerator is not None and row.denominator is not None:
        return {"numerator": row.numerator, "denominator": row.denominator}
    assert row.value is not None  # an additive or a funnel row has its cell
    return {row.step or "value": row.value}


def _parts_sum_to_total(
    data: Breakdown | None,
    retention: RetentionTable | None,
    header: Header,
    windows: Windows,
) -> Check:
    """The parts add up to the total: each period that has a (total) row, exactly (a ratio adds up
    its numerators and its denominators, a funnel each step); and in the retention table the rows
    of each segment column add up to the `all` row. A table with no breakdown is read alone."""
    broken = [] if retention is None else _segment_sums(retention, header, windows)
    if data is None and retention is not None:
        if not retention.segment_columns:
            reason = "the retention table has no segment column"
            return _check("parts_sum_to_total", "not_checkable", reason, _RETENTION_COLUMN)
        return (
            _check("parts_sum_to_total", "failed", broken[0], _RETENTION_SUMS)
            if broken
            else _check("parts_sum_to_total", "passed")
        )
    found = _breakdown_parts(data)
    if found.state != "failed" and broken:
        return _check("parts_sum_to_total", "failed", broken[0], _RETENTION_SUMS)
    return found


def _segment_sums(table: RetentionTable, header: Header, windows: Windows) -> list[str]:
    """The segment columns whose rows do not add to the `all` row, at an age and in a window pair
    (the older pair only when the table holds cohorts of the window before the base); a row that a
    cohort lacks is named as that, not as a sum that differs."""
    return [
        f"no row for {cell.absent_row}"
        if cell.absent_row
        else f"the rows of {cell.dim} do not add to the all row at D{cell.age}"
        for cell in (*retention_cells(table, header, windows), *older_cells(table, header, windows))
        if cell.segment_sum is False
    ]


def _breakdown_parts(data: Breakdown | None) -> Check:
    """Each period that has a (total) row: the cells of the period add up to it, exactly."""
    if data is None:
        return _check("parts_sum_to_total", "not_checkable", "no breakdown was given")
    if not data.has_total_row():
        return _check("parts_sum_to_total", "not_checkable", "the breakdown has no (total) row")
    total_dims = (TOTAL,) * len(data.dimensions)
    parts: dict[tuple[date | str, str], Fraction] = {}
    totals: dict[tuple[date | str, str], Fraction] = {}
    for row in data.rows:
        for name, held in _counts(row).items():
            key = (row.period, name)
            if row.dims == total_dims:
                totals.setdefault(key, held)  # a repeated total row is rows_complete's
            else:
                parts[key] = parts.get(key, Fraction(0)) + held
    differing = sorted({key[0] for key, held in totals.items() if held != parts.get(key, 0)})
    if not differing:
        return _check("parts_sum_to_total", "passed")
    first = differing[0]
    if len(differing) == 1:
        reason = f"the parts of {first} do not sum to the (total) row"
    else:
        reason = (
            f"the parts of {len(differing)} periods do not sum to the (total) row; first: {first}"
        )
    return _check("parts_sum_to_total", "failed", reason)


def _definition_or_tracking_change(changelog: tuple[Event, ...] | None, windows: Windows) -> Check:
    """Failed for the first definition or tracking change whose days meet the two windows (the
    base window's first day to the current window's last); a log with no such row cannot show that
    there was none, so that is not_checkable too. The reason names ids, kinds and dates only."""
    if changelog is None:
        return _check("definition_or_tracking_change", "not_checkable", "no change log was given")
    first, last = windows.base.first, windows.current.last
    for event in changelog:
        if event.kind in _CHANGES and event.start <= last and event.end >= first:
            days = f"{event.start}..{event.end}" if event.end_given else f"{event.start}"
            reason = (
                f"{event.id} is a {event.kind.replace('_', ' ')} dated {days},"
                f" which meets the windows {first}..{last}"
            )
            return _check("definition_or_tracking_change", "failed", reason)
    reason = "the change log holds no such row that meets the windows; the log may be incomplete"
    return _check("definition_or_tracking_change", "not_checkable", reason)


def _players_tie_out(players: Players | None, data: Breakdown | None, windows: Windows) -> Check:
    """Each period of the (total) row that the players file covers whole: the players active in
    it, each counted once, are the cell. A week is the union of its seven days, not their sum. A
    period that holds a day of the three windows that the file has no row for fails when the
    breakdown counts players in it, since the flows read that day as no one; another period with
    a day that the file does not hold is not compared, and one that only the file holds has no
    row to compare."""
    if players is None:
        return _check("players_tie_out", "not_checkable", NO_PLAYERS_FILE)
    if data is None:
        return _check("players_tie_out", "not_checkable", "no breakdown was given")
    if data.kind != "additive":
        return _check("players_tie_out", "not_checkable", "the breakdown is not a count of players")
    if not data.has_total_row():
        return _check("players_tie_out", "not_checkable", "the breakdown has no (total) row")
    total_dims = (TOTAL,) * len(data.dimensions)
    cells: dict[date | str, Fraction] = {}
    for row in data.rows:
        if row.dims == total_dims and row.value is not None:
            cells.setdefault(row.period, row.value)  # a repeated total row is rows_complete's
    read = {
        day for window in (windows.before, windows.base, windows.current) for day in window.dates()
    }
    differing: list[str] = []
    compared = 0
    for period, cell in sorted(cells.items()):
        days = (period,) if isinstance(period, date) else parse_period(period).dates()
        shown = f"{cell}" if cell.denominator == 1 else f"{float(cell)}"
        absent = next((day for day in days if day in read and day not in players), None)
        if absent is not None and cell:
            where = "this day" if period == absent else absent.isoformat()
            differing.append(
                f"{_label_of(period)}: the players file has no row of {where}"
                f" and the breakdown counts {shown}"
            )
            continue
        if not all(day in players for day in days):
            continue
        compared += 1
        counted = len(frozenset().union(*(players[day] for day in days)))
        if cell != counted:
            differing.append(
                f"{_label_of(period)}: the players file counts {counted} and the breakdown {shown}"
            )
    if len(differing) == 1:
        return _check("players_tie_out", "failed", differing[0])
    if differing:
        reason = f"{len(differing)} periods differ; first: {differing[0]}"
        return _check("players_tie_out", "failed", reason)
    if not compared:
        reason = "the players file holds no period of the breakdown"
        return _check("players_tie_out", "not_checkable", reason)
    return _check("players_tie_out", "passed")


def _label_of(period: date | str) -> str:
    return period.isoformat() if isinstance(period, date) else period
