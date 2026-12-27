"""Hand-made wrong changes to the breakdown reader and the data checks of T05, each tried on a copy.

The copy holds the project's src and tests, with the case files already written (the generator
takes about fifteen seconds, so the copy's tests/case_data.py is told where they are). Each change
is made to the copy, the two test files of the task are run against it, and the file is put back.
Nothing in the sandbox is edited.

usage: mutate.py [--setup] [--only TEXT] [--out FILE]
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

PLAN = Path(
    "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/"
    "scratchpad/plan2"
)
PROJECT = PLAN / "sandbox" / "analyst-iv-diagnose"
WORK = PLAN / "work" / "T05"
COPY = WORK / "copy"
CASE = WORK / "casefiles"
PYTHON = PROJECT / ".venv" / "bin" / "python"
TESTS = ["tests/test_breakdown.py", "tests/test_quality.py"]
FILES = {
    "B": "src/analyst_iv_diagnose/readers/breakdown.py",
    "Q": "src/analyst_iv_diagnose/quality.py",
}
B, Q = "B", "Q"
STOPGAP = (
    "a line that only the task that reads ratio and funnel tables reaches: that task replaces it, "
    "and no test of this task sends such a table"
)
REASONS = {
    "columns: a ratio or a funnel table is told apart the other way round": STOPGAP,
    "columns: a ratio or a funnel table is refused in other words": STOPGAP,
    "columns: a ratio or a funnel table is read as an additive one": STOPGAP,
    "check: the families are the nine, not the row of the table": (
        "a line that only a later task reaches: every check that this task can fail has the nine "
        "families in its row, and the one whose row differs (players_tie_out) cannot fail yet"
    ),
    "parts_sum_to_total: the first of two total rows counts, not the last": (
        "not observable: a repeated total row fails rows_complete, which withholds the same "
        "families and allows the same action, so which of the two rows the sum is compared with "
        "is left open"
    ),
}

# (module, what is changed, text that is there, text that replaces it)
CHANGES: list[tuple[str, str, str, str]] = [
    # ---- reader: the number grammar
    (B, "number: the digits of other scripts are digits",
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")', r'_NUMBER = re.compile(r"-?\d+(\.\d+)?")'),
    (B, "number: an exponent is allowed",
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")',
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?([eE][0-9]+)?")'),
    (B, "number: a plus sign is allowed",
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")', r'_NUMBER = re.compile(r"[-+]?[0-9]+(\.[0-9]+)?")'),
    (B, "number: a point with no decimals is allowed",
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")', r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]*)?")'),
    (B, "number: a point with no whole part is allowed",
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")', r'_NUMBER = re.compile(r"-?[0-9]*(\.[0-9]+)?")'),
    (B, "number: a fraction is allowed",
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")',
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+|/[0-9]+)?")'),
    (B, "number: underscores are allowed",
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")', r'_NUMBER = re.compile(r"-?[0-9][0-9_]*(\.[0-9]+)?")'),
    (B, "number: a minus sign is not allowed",
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")', r'_NUMBER = re.compile(r"[0-9]+(\.[0-9]+)?")'),
    (B, "number: several minus signs are allowed",
     r'_NUMBER = re.compile(r"-?[0-9]+(\.[0-9]+)?")', r'_NUMBER = re.compile(r"-*[0-9]+(\.[0-9]+)?")'),
    (B, "number: only the start of the cell is matched",
     "if _NUMBER.fullmatch(text):", "if _NUMBER.match(text):"),
    (B, "number: any part of the cell is matched",
     "if _NUMBER.fullmatch(text):", "if _NUMBER.search(text):"),
    (B, "number: a comma is a decimal comma only with one or two digits after it",
     'if "," in text else', 'if re.fullmatch(r"[0-9]+,[0-9]{1,2}", text) else'),
    (B, "number: a comma is never a decimal comma", 'if "," in text else', "if False else"),
    (B, "number: the two refusals exchange their words",
     '"uses a decimal comma; write it with a point" if "," in text else "is not a number"',
     '"is not a number" if "," in text else "uses a decimal comma; write it with a point"'),
    (B, "number: the value is a float", 'value = _number(record["value"])',
     'value = float(_number(record["value"]))'),
    (B, "refusal: an empty cell is shown as nothing", 'shown = record[column] or "(empty)"',
     "shown = record[column]"),
    (B, "number: a number in parentheses is negative", "    if _NUMBER.fullmatch(text):",
     '    if text.startswith("(") and text.endswith(")"):\n        text = "-" + text[1:-1]\n'
     "    if _NUMBER.fullmatch(text):"),
    (B, "number: a trailing minus sign is a minus sign", "    if _NUMBER.fullmatch(text):",
     '    if text.endswith("-"):\n        text = "-" + text[:-1]\n    if _NUMBER.fullmatch(text):'),
    (B, "number: a comma with one or two digits after it is a decimal comma and is read",
     "    if _NUMBER.fullmatch(text):",
     '    if re.fullmatch(r"-?[0-9]+,[0-9]{1,2}", text):\n        text = text.replace(",", ".")\n'
     "    if _NUMBER.fullmatch(text):"),
    (B, "number: a comma with three digits after it is a thousands separator and is dropped",
     "    if _NUMBER.fullmatch(text):",
     '    if re.fullmatch(r"-?[0-9]+,[0-9]{3}", text):\n        text = text.replace(",", "")\n'
     "    if _NUMBER.fullmatch(text):"),
    (B, "number: a text with no digit is read as zero", "    if _NUMBER.fullmatch(text):",
     "    if not any(c.isdigit() for c in text):\n        return Fraction(0)\n"
     "    if _NUMBER.fullmatch(text):"),
    # ---- reader: the period
    (B, "period: a date is read by Python's own reader (it takes 20261123)",
     'return "day", parse_day(text)', 'return "day", date.fromisoformat(text)'),
    (B, "period: any range is a week", "if parse_period(text).week_label() == text:",
     "if parse_period(text):"),
    (B, "period: a range of seven days from a Monday is a week, as its label says",
     "if parse_period(text).week_label() == text:", "if parse_period(text).week_label():"),
    (B, "period: a week is kept as its first day", 'return "week", text',
     'return "week", parse_period(text).first'),
    (B, "period: the grain is the grain of the latest row", "grain = grain or kind_of_period",
     "grain = kind_of_period"),
    (B, "period: a second grain is let through", "if kind_of_period == grain:", "if True:"),
    (B, "period: the two grains are named the wrong way round",
     'reason = f"is a {kind_of_period} but the first period is a {grain}; one grain only"',
     'reason = f"is a {grain} but the first period is a {kind_of_period}; one grain only"'),
    (B, "period: a date written with slashes is read, day first", '    raise ValueError(f"is not {_PERIODS}")',
     '    if text.count("/") == 2:\n        day, month, year = text.split("/")\n'
     '        return "day", date(int(year), int(month), int(day))\n'
     '    raise ValueError(f"is not {_PERIODS}")'),
    (B, "period: the words of the refusal name only dates",
     '_PERIODS = "an ISO date (2026-11-23) or an ISO week (2026-W48)"',
     '_PERIODS = "an ISO date (2026-11-23)"'),
    # ---- reader: the columns that make no table
    (B, "columns: a table with no period column is read", 'if "period" not in columns:', "if False:"),
    (B, "columns: a numerator with no denominator is let through", "if numerator != denominator:",
     "if False:"),
    (B, "columns: the lone numerator asks for a numerator",
     "{'denominator' if numerator else 'numerator'}", "{'numerator' if numerator else 'denominator'}"),
    (B, "columns: a value column beside a numerator and a denominator is let through",
     "if value and numerator:", "if False:"),
    (B, "columns: a table with neither a value nor a pair is let through",
     "if not (value or numerator):", "if False:"),
    (B, "columns: a value column beside a lone numerator is told as a value column beside a pair",
     "    if numerator != denominator:",
     "    if value and numerator and not denominator:\n"
     '        raise InputError(f"{file}: cannot use a value column with numerator and denominator columns")\n'
     "    if numerator != denominator:"),
    (B, "columns: a dimension called like a reserved name is let through",
     "if column not in RESERVED and column.casefold() in RESERVED:", "if False:"),
    (B, "columns: the reserved names are listed in another order",
     'RESERVED: Final[tuple[str, ...]] = ("period", "value", "numerator", "denominator", "step")',
     'RESERVED: Final[tuple[str, ...]] = ("period", "value", "denominator", "numerator", "step")'),
    (B, "columns: step is not a reserved name",
     'RESERVED: Final[tuple[str, ...]] = ("period", "value", "numerator", "denominator", "step")',
     'RESERVED: Final[tuple[str, ...]] = ("period", "value", "numerator", "denominator")'),
    (B, "columns: the reserved names are not named in the refusal",
     "a dimension cannot be called {names}", "a dimension cannot be called anything reserved"),
    (B, "columns: a ratio or a funnel table is told apart the other way round",
     'return "funnel" if "step" in columns else "ratio" if numerator else "additive"',
     'return "ratio" if numerator else "funnel" if "step" in columns else "additive"'),
    (B, "columns: a ratio or a funnel table is refused in other words",
     'f"{file}: a {kind} breakdown is not read in this version"',
     'f"{file}: a {kind} breakdown is not read here"'),
    (B, "columns: a ratio or a funnel table is read as an additive one",
     'if kind != "additive":', "if False:"),
    # ---- reader: the rows
    (B, "rows: the first row of data is row 1", "enumerate(table.rows, start=2)",
     "enumerate(table.rows, start=1)"),
    (B, "rows: the reserved columns are dimensions too",
     "dimensions = tuple(column for column in columns if column not in RESERVED)",
     "dimensions = tuple(columns)"),
    (B, "rows: the dimensions are put in alphabetical order",
     "dimensions = tuple(column for column in columns if column not in RESERVED)",
     "dimensions = tuple(sorted(column for column in columns if column not in RESERVED))"),
    (B, "rows: the rows are put in the order of their periods",
     "rows=tuple(rows))", "rows=tuple(sorted(rows, key=lambda row: str(row.period))))"),
    (B, "rows: a repeated row is dropped",
     "        if period is not None and value is not None:\n            rows.append(",
     "        if period is not None and value is not None and all(\n"
     "            (r.period, r.dims) != (period, tuple(record[n] for n in dimensions)) for r in rows\n"
     "        ):\n            rows.append("),
    (B, "rows: the line of a row is the line of the table, not of the file", "line=line,", "line=line - 1,"),
    (B, "rows: only the first 300 rows are read (a whole number of days)", "enumerate(table.rows, start=2)",
     "enumerate(table.rows[:300], start=2)"),
    (B, "rows: an absent cell is filled with zero",
     "    assert grain is not None  # the table has a row, and none of its rows had a problem\n",
     "    assert grain is not None  # the table has a row, and none of its rows had a problem\n"
     '    if grain == "day":\n'
     "        have = {(row.period, row.dims) for row in rows}\n"
     "        cells = sorted({row.dims for row in rows})\n"
     "        day, last = min(row.period for row in rows), max(row.period for row in rows)\n"
     "        while day <= last:\n"
     "            for dims in cells:\n"
     "                if (day, dims) not in have:\n"
     "                    rows.append(Row(period=day, dims=dims, value=Fraction(0), numerator=None,\n"
     "                                    denominator=None, step=None, line=0))\n"
     '            day = date.fromordinal(day.toordinal() + 1)\n'),
    # ---- reader: what is reported
    (B, "refusal: the cap is one problem too many", "_MAX_PROBLEMS = 20", "_MAX_PROBLEMS = 21"),
    (B, "refusal: the cap is one problem too few", "if found <= _MAX_PROBLEMS:", "if found < _MAX_PROBLEMS:"),
    (B, "refusal: several problems are not counted",
     'message = first if found == 1 else f"{file}: {found} cell(s) cannot be read; first: {first}"',
     "message = first"),
    (B, "refusal: one problem is also told as a count",
     'message = first if found == 1 else f"{file}: {found} cell(s) cannot be read; first: {first}"',
     'message = f"{file}: {found} cell(s) cannot be read; first: {first}"'),
    (B, "refusal: the count is of rows, not of cells", "for column, reason in failures:",
     "for column, reason in failures[:1]:"),
    (B, "refusal: the count message is worded another way", "cell(s) cannot be read; first:",
     "cell(s) are wrong; first:"),
    (B, "refusal: the problems are not kept on the error", "raise InputError(message, problems=problems)",
     "raise InputError(message)"),
    # ---- reader: the methods of the table
    (B, "periods(): the periods come in the order of the file",
     "return tuple(sorted({row.period for row in self.rows}))",
     "return tuple(dict.fromkeys(row.period for row in self.rows))"),
    (B, "periods(): a period comes once for each row",
     "return tuple(sorted({row.period for row in self.rows}))",
     "return tuple(sorted(row.period for row in self.rows))"),
    (B, "has_total_row: one column with (total) is enough", "all(value == TOTAL for value in row.dims)",
     "any(value == TOTAL for value in row.dims)"),
    (B, "has_total_row: every row must be a total row", "return bool(self.dimensions) and any(",
     "return bool(self.dimensions) and all("),
    (B, "has_total_row: a table with no dimension column has a total row",
     "return bool(self.dimensions) and any(", "return any("),
    (B, "has_total_row: the total is spelled with a capital", 'TOTAL: Final[str] = "(total)"',
     'TOTAL: Final[str] = "(Total)"'),
    # ---- checks: the table of what a failure withholds
    (Q, "table: a failed partial_window withholds every window pair",
     'windows="W1", families=_ENTRY_FAMILIES, action="rerun_when_complete"',
     'windows="every", families=_ENTRY_FAMILIES, action="rerun_when_complete"'),
    (Q, "table: a failed partial_window allows fix_tracking",
     'windows="W1", families=_ENTRY_FAMILIES, action="rerun_when_complete"',
     'windows="W1", families=_ENTRY_FAMILIES, action="fix_tracking"'),
    (Q, "table: a failed rows_complete withholds the W1 entries only",
     '"rows_complete": Withhold(windows="every",', '"rows_complete": Withhold(windows="W1",'),
    (Q, "table: a failed rows_complete allows investigate",
     '"rows_complete": Withhold(windows="every", families=_ENTRY_FAMILIES, action="fix_tracking")',
     '"rows_complete": Withhold(windows="every", families=_ENTRY_FAMILIES, action="investigate")'),
    (Q, "table: a failed parts_sum_to_total allows provide_data",
     '"parts_sum_to_total": Withhold(\n        windows="every", families=_ENTRY_FAMILIES, action="fix_tracking"',
     '"parts_sum_to_total": Withhold(\n        windows="every", families=_ENTRY_FAMILIES, action="provide_data"'),
    (Q, "table: a failed parts_sum_to_total withholds the movement family only",
     '"parts_sum_to_total": Withhold(\n        windows="every", families=_ENTRY_FAMILIES,',
     '"parts_sum_to_total": Withhold(\n        windows="every", families=("movement",),'),
    (Q, "table: the funnel is not one of the families", '    "funnel",\n', ""),
    (Q, "table: a failed late_arriving_data allows fix_tracking",
     '"late_arriving_data": Withhold(windows="none", families=(), action="provide_data")',
     '"late_arriving_data": Withhold(windows="none", families=(), action="fix_tracking")'),
    (Q, "table: a failed definition_or_tracking_change withholds every family",
     '"definition_or_tracking_change": Withhold(windows="none", families=(), action="fix_tracking")',
     '"definition_or_tracking_change": Withhold(\n        windows="none", families=_ENTRY_FAMILIES, action="fix_tracking"\n    )'),
    (Q, "table: a failed players_tie_out withholds nothing",
     '"players_tie_out": Withhold(windows="every", families=("lifecycle",), action="fix_tracking")',
     '"players_tie_out": Withhold(windows="every", families=(), action="fix_tracking")'),
    (Q, "table: window_shape allows an action",
     '"window_shape": Withhold(windows="none", families=(), action=None)',
     '"window_shape": Withhold(windows="none", families=(), action="fix_tracking")'),
    (Q, "table: rows_complete is called incomplete rows",
     '"rows_complete": "missing or duplicate rows",', '"rows_complete": "incomplete rows",'),
    (Q, "table: players_tie_out is called players tie out",
     '"players_tie_out": "players tie-out",', '"players_tie_out": "players tie out",'),
    # ---- checks: what a check needs
    (Q, "needs: partial_window", '"partial_window": "data_through in the header",',
     '"partial_window": "the export time",'),
    (Q, "needs: rows_complete", '"rows_complete": "the tables",', '"rows_complete": "the table",'),
    (Q, "needs: parts_sum_to_total", '"parts_sum_to_total": "a (total) row in the breakdown",',
     '"parts_sum_to_total": "a total row in the breakdown",'),
    (Q, "needs: late_arriving_data", '"late_arriving_data": "ingestion times or an earlier export",',
     '"late_arriving_data": "ingestion times",'),
    (Q, "needs: definition_or_tracking_change",
     '"definition_or_tracking_change": "a definition_change or tracking_change row in the change log",',
     '"definition_or_tracking_change": "a change log",'),
    (Q, "needs: players_tie_out", '"players_tie_out": "a players file and a matching breakdown",',
     '"players_tie_out": "a players file",'),
    # ---- checks: how a Check is built
    (Q, "check: a passed check keeps its needs", 'needs="" if state == "passed" else _NEEDS[name],',
     'needs=_NEEDS.get(name, ""),'),
    (Q, "check: a failed check has no needs",
     'needs="" if state == "passed" else _NEEDS[name],',
     'needs="" if state != "not_checkable" else _NEEDS[name],'),
    (Q, "check: a check that cannot be run withholds",
     "withholds=WITHHOLDS[name].families if failed else (),",
     'withholds=WITHHOLDS[name].families if state != "passed" else (),'),
    (Q, "check: a check that cannot be run allows an action",
     "action=WITHHOLDS[name].action if failed else None,",
     'action=WITHHOLDS[name].action if state != "passed" else None,'),
    (Q, "check: every check withholds", 'failed = state == "failed"', "failed = True"),
    (Q, "check: the action is typed in the check, not read from the table",
     "action=WITHHOLDS[name].action if failed else None,",
     'action="fix_tracking" if failed else None,'),
    (Q, "check: the families are the nine, not the row of the table",
     "withholds=WITHHOLDS[name].families if failed else (),",
     "withholds=_ENTRY_FAMILIES if failed else (),"),
    # ---- checks: run_checks and the three that cannot run
    (Q, "run: window_shape has not passed", '_check("window_shape", "passed"),',
     '_check("window_shape", "not_checkable"),'),
    (Q, "run: rows_complete and parts_sum_to_total change places",
     "        _rows_complete(breakdown),\n        _parts_sum_to_total(breakdown),\n",
     "        _parts_sum_to_total(breakdown),\n        _rows_complete(breakdown),\n"),
    (Q, "run: late_arriving_data passes", '"late_arriving_data",\n            "not_checkable",',
     '"late_arriving_data",\n            "passed",'),
    (Q, "run: late_arriving_data gives another reason", '"no input of version 1 carries ingestion times"',
     '"no ingestion times"'),
    (Q, "run: players_tie_out fails", '_check("players_tie_out", "not_checkable", "no players file was given")',
     '_check("players_tie_out", "failed", "no players file was given")'),
    (Q, "run: players_tie_out gives another reason", '"no players file was given"', '"no players file"'),
    (Q, "run: the change log that was given is not looked at", "_definition_or_tracking_change(changelog),",
     "_definition_or_tracking_change(None),"),
    (Q, "run: an empty change log is no change log", "if changelog is None\n", "if not changelog\n"),
    (Q, "run: no change log gives another reason", '"no change log was given"', '"no log"'),
    (Q, "run: a log with no such row gives another reason",
     '"the change log holds no such row that meets the windows; the log may be incomplete"',
     '"the change log has no such row"'),
    (Q, "run: an absent breakdown is not looked for in rows_complete",
     'return _check("rows_complete", "not_checkable", "no breakdown was given")',
     'return _check("rows_complete", "passed")'),
    (Q, "run: an absent breakdown gives another reason in parts_sum_to_total",
     'return _check("parts_sum_to_total", "not_checkable", "no breakdown was given")',
     'return _check("parts_sum_to_total", "not_checkable", "no table")'),
    # ---- checks: partial_window
    (Q, "partial_window: as_of on the last day is enough", "if header.as_of <= last:", "if header.as_of < last:"),
    (Q, "partial_window: only an as_of that is the last day is too early",
     "if header.as_of <= last:", "if header.as_of == last:"),
    (Q, "partial_window: data_through must be exactly midnight",
     "parse_instant(header.data_through) < (last + timedelta(days=1), 0)",
     "parse_instant(header.data_through) != (last + timedelta(days=1), 0)"),
    (Q, "partial_window: as_of the day after the last day is too early",
     "if header.as_of <= last:", "if header.as_of <= last + timedelta(days=1):"),
    (Q, "partial_window: as_of is judged only when data_through is not given",
     "if header.as_of <= last:", "if header.as_of <= last and header.data_through is None:"),
    (Q, "partial_window: the last day is the last day of the base window",
     "last = windows.current.last", "last = windows.base.last"),
    (Q, "partial_window: midnight is too early",
     "parse_instant(header.data_through) < (last + timedelta(days=1), 0)",
     "parse_instant(header.data_through) <= (last + timedelta(days=1), 0)"),
    (Q, "partial_window: the end of the last day is its last minute",
     "parse_instant(header.data_through) < (last + timedelta(days=1), 0)",
     "parse_instant(header.data_through) < (last, 0)"),
    (Q, "partial_window: data_through is not compared",
     "if parse_instant(header.data_through) < (last + timedelta(days=1), 0):", "if False:"),
    (Q, "partial_window: no data_through passes",
     'return _check("partial_window", "not_checkable", reason)',
     'return _check("partial_window", "passed")'),
    (Q, "partial_window: no data_through fails",
     'return _check("partial_window", "not_checkable", reason)',
     'return _check("partial_window", "failed", reason)'),
    (Q, "partial_window: as_of gives another reason",
     'reason = f"as_of {header.as_of} is not after the last day {last}"',
     'reason = f"as_of {header.as_of} is too early"'),
    (Q, "partial_window: no data_through gives another reason", '"data_through is not given:"',
     '"data_through is missing:"'),
    (Q, "partial_window: data_through gives another reason",
     'f"data_through {header.data_through} is before the end of the last day {last}"',
     'f"data_through {header.data_through} is too early"'),
    # ---- checks: rows_complete
    (Q, "rows_complete: a table with holes passes", "if not holes:", "if holes < 0:"),
    (Q, "rows_complete: several holes are named by the first only",
     'reason = first if holes == 1 else f"{holes} missing or duplicate rows; first: {first}"',
     "reason = first"),
    (Q, "rows_complete: the count is worded another way", "missing or duplicate rows; first:",
     "holes; first:"),
    (Q, "rows_complete: weeks are counted as days", 'step = timedelta(days=1 if data.grain == "day" else _WEEK)',
     "step = timedelta(days=1)"),
    (Q, "rows_complete: days are counted as weeks",
     'step = timedelta(days=1 if data.grain == "day" else _WEEK)',
     'step = timedelta(days=_WEEK if data.grain == "day" else 1)'),
    (Q, "rows_complete: the range has one period too many",
     "gaps = (last - first) // step + 1 - len(days)", "gaps = (last - first) // step + 2 - len(days)"),
    (Q, "rows_complete: the range has one period too few",
     "gaps = (last - first) // step + 1 - len(days)", "gaps = (last - first) // step - len(days)"),
    (Q, "rows_complete: the gap names the first period twice", "and the last {periods[-1]}",
     "and the last {periods[0]}"),
    (Q, "rows_complete: the gap is worded another way", "no rows for {_label(day, data.grain)}",
     "no row for {_label(day, data.grain)}"),
    (Q, "rows_complete: a repeated row is not counted", "repeats += 1", "repeats += 0"),
    (Q, "rows_complete: an absent cell is not counted",
     "absent = sum(len(periods) - len(where) for where in present.values())", "absent = 0"),
    (Q, "rows_complete: a cell that is absent in two periods counts once",
     "absent = sum(len(periods) - len(where) for where in present.values())",
     "absent = sum(1 for where in present.values() if len(where) < len(periods))"),
    (Q, "rows_complete: a repeat is named before a gap",
     "gap or repeat or lacking", "repeat or gap or lacking"),
    (Q, "rows_complete: an absent cell is named before a repeat",
     "gap or repeat or lacking", "gap or lacking or repeat"),
    (Q, "rows_complete: the first absent cell is the first cell, not the first period",
     "            for period in periods\n            for dims, where in present.items()\n",
     "            for dims, where in present.items()\n            for period in periods\n"),
    (Q, "rows_complete: the last repeat is named, not the first",
     'repeat = repeat or f"{named} is repeated', 'repeat = f"{named} is repeated'),
    (Q, "rows_complete: the repeat names its own row as the first",
     "(first at row {seen[key]})", "(first at row {row.line})"),
    (Q, "rows_complete: the repeat names the two rows the wrong way round",
     "is repeated at row {row.line} (first at row {seen[key]})",
     "is repeated at row {seen[key]} (first at row {row.line})"),
    (Q, "rows_complete: the week label has the calendar year, not the ISO year",
     "year, week, _ = day.isocalendar()", "year, week = day.year, day.isocalendar()[1]"),
    (Q, "rows_complete: the week number is not padded", 'return f"{year:04d}-W{week:02d}"',
     'return f"{year:04d}-W{week}"'),
    (Q, "rows_complete: a week is labelled as a day", 'if grain == "day":', 'if grain == "week":'),
    (Q, "rows_complete: a cell is written with a comma", 'return ";".join(', 'return ",".join('),
    (Q, "rows_complete: a cell is written without its dimension", 'f"{name}={value}"', 'f"{value}"'),
    # ---- checks: parts_sum_to_total
    (Q, "parts_sum_to_total: a table with no total row passes",
     "if not data.has_total_row():", "if False:"),
    (Q, "parts_sum_to_total: a table with no total row gives another reason",
     '"the breakdown has no (total) row"', '"no total row"'),
    (Q, "parts_sum_to_total: no row is a total row", "total_dims = (TOTAL,) * len(data.dimensions)",
     "total_dims = ()"),
    (Q, "parts_sum_to_total: only the last cell of a period counts",
     "parts[row.period] = parts.get(row.period, Fraction(0)) + row.value",
     "parts[row.period] = row.value"),
    (Q, "parts_sum_to_total: the cells are added as floats",
     "parts[row.period] = parts.get(row.period, Fraction(0)) + row.value",
     "parts[row.period] = parts.get(row.period, 0.0) + float(row.value)"),
    (Q, "parts_sum_to_total: a difference under one half is let through",
     "if totals[period] != parts.get(period, 0)]",
     "if abs(totals[period] - parts.get(period, 0)) >= Fraction(1, 2)]"),
    (Q, "parts_sum_to_total: a difference under a hundredth is let through",
     "if totals[period] != parts.get(period, 0)]",
     "if abs(totals[period] - parts.get(period, 0)) >= Fraction(1, 100)]"),
    (Q, "parts_sum_to_total: a period with no total row is judged against nothing",
     "differing = [period for period in sorted(totals) if totals[period] != parts.get(period, 0)]",
     "differing = [\n        period\n        for period in sorted(set(totals) | set(parts))\n"
     "        if totals.get(period, 0) != parts.get(period, 0)\n    ]"),
    (Q, "parts_sum_to_total: the latest period is named first", "for period in sorted(totals)",
     "for period in sorted(totals, reverse=True)"),
    (Q, "parts_sum_to_total: the first of two total rows counts, not the last",
     "totals.setdefault(row.period, row.value)", "totals[row.period] = row.value"),
    (Q, "parts_sum_to_total: one period is worded another way",
     'f"the parts of {first} do not sum to the (total) row"', 'f"the parts of {first} differ"'),
    (Q, "parts_sum_to_total: several periods are worded another way",
     "periods do not sum to the (total) row; first:", "periods differ; first:"),
    (Q, "parts_sum_to_total: one period is worded as several", "if len(differing) == 1:",
     "if len(differing) == 0:"),
    # ---- window_shape_questions
    (Q, "window_shape: a window of five days is allowed", "_WINDOW_LENGTHS: Final = (1, 7)",
     "_WINDOW_LENGTHS: Final = (1, 5, 7)"),
    (Q, "window_shape: a window of six days is allowed", "_WINDOW_LENGTHS: Final = (1, 7)",
     "_WINDOW_LENGTHS: Final = (1, 6, 7)"),
    (Q, "window_shape: a window of a day is not allowed", "_WINDOW_LENGTHS: Final = (1, 7)",
     "_WINDOW_LENGTHS: Final = (7,)"),
    (Q, "window_shape: a window of a week is not allowed", "_WINDOW_LENGTHS: Final = (1, 7)",
     "_WINDOW_LENGTHS: Final = (1,)"),
    (Q, "window_shape: the length of the base is not looked at",
     '(("current", current), ("base", base))', '(("current", current),)'),
    (Q, "window_shape: the length of the current window is not looked at",
     '(("current", current), ("base", base))', '(("base", base),)'),
    (Q, "window_shape: the base is named before the current window",
     '(("current", current), ("base", base))', '(("base", base), ("current", current))'),
    (Q, "window_shape: a window of the wrong length does not stop the questions",
     "    if long:\n        return tuple(long)\n", "    if False:\n        return tuple(long)\n"),
    (Q, "window_shape: a base that is a week before is a question", "if base != _a_week_before(current):",
     "if base == _a_week_before(current):"),
    (Q, "window_shape: a base is a week after", "window.shifted(-_WEEK)", "window.shifted(_WEEK)"),
    (Q, "window_shape: a week off the calendar is no question",
     "    except PeriodError:\n        return None\n", "    except PeriodError:\n        return window\n"),
    (Q, "window_shape: the two bases are for the other lengths",
     '_BASIS_DAYS: Final = {"week_over_week": 7, "day_vs_week_earlier": 1}',
     '_BASIS_DAYS: Final = {"week_over_week": 1, "day_vs_week_earlier": 7}'),
    (Q, "window_shape: the basis is compared with the base window", "if current.days != days:",
     "if base.days != days:"),
    (Q, "window_shape: a basis that disagrees is no question", "if current.days != days:", "if False:"),
    (Q, "window_shape: a window that is too long for its basis is the only question", "if current.days != days:",
     "if current.days > days:"),
    (Q, "window_shape: a window that is too short for its basis is the only question", "if current.days != days:",
     "if current.days < days:"),
    (Q, "window_shape: a question is of another kind", 'Question(kind="data",', 'Question(kind="missing",'),
    (Q, "window_shape: a question has another path", 'path=f"header.{key}"', 'path=f"{key}"'),
    (Q, "window_shape: a long window is worded another way",
     "a window is 7 days or 1 day", "a window is 7 days"),
    (Q, "window_shape: a base is worded another way", "shifted back 7 days", "shifted back a week"),
    (Q, "window_shape: a basis is worded another way", "is for {days}-day windows", "is for {days}-day window"),
]


def setup() -> None:
    if COPY.exists():
        shutil.rmtree(COPY)
    COPY.mkdir(parents=True)
    shutil.copy(PROJECT / "pyproject.toml", COPY)
    ignore = shutil.ignore_patterns("__pycache__", "*.egg-info")
    shutil.copytree(PROJECT / "src", COPY / "src", ignore=ignore)
    shutil.copytree(PROJECT / "tests", COPY / "tests", ignore=ignore)
    if not CASE.exists():
        code = (
            "import shutil\nfrom tests.case_data import case_files\n"
            f"shutil.copytree(case_files(), {str(CASE)!r})\n"
        )
        subprocess.run([PYTHON, "-c", code], cwd=PROJECT, check=True, capture_output=True)
    with (COPY / "tests" / "case_data.py").open("a") as handle:
        handle.write(f"\n\ndef _written(seed):\n    return Path({str(CASE)!r})\n")


def refresh_tests() -> None:
    """Take the two test files of the task again from the project (the sources are not touched)."""
    for test in TESTS:
        shutil.copy(PROJECT / test, COPY / test)


def refresh_sources() -> None:
    for file in FILES.values():
        shutil.copy(PROJECT / file, COPY / file)


def run() -> tuple[int, list[str], str]:
    env = {
        **os.environ,
        "PYTHONPATH": str(COPY / "src"),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTEST_ADDOPTS": "-p no:cacheprovider",
    }
    report = COPY / "report.xml"
    report.unlink(missing_ok=True)
    try:
        done = subprocess.run(
            [PYTHON, "-m", "pytest", *TESTS, "-q", "--tb=no", "--no-header", f"--junitxml={report}"],
            cwd=COPY, env=env, capture_output=True, text=True, timeout=180,
        )
    except subprocess.TimeoutExpired:
        return 99, ["(timeout)"], ""
    failed = []
    if report.exists():
        for case in ET.parse(report).getroot().iter("testcase"):
            if case.find("failure") is not None or case.find("error") is not None:
                module = case.get("classname", "").replace(".", "/") + ".py"
                failed.append(f"{module}::{case.get('name')}")
    elif done.returncode:
        failed.append("(collection error)")
    return done.returncode, failed, done.stdout


def name(test_id: str) -> str:
    return test_id.split("::", 1)[-1]


def main() -> int:
    args = sys.argv[1:]
    only = args[args.index("--only") + 1] if "--only" in args else None
    out = Path(args[args.index("--out") + 1]) if "--out" in args else WORK / "mutations.json"
    if "--setup" in args or not COPY.exists():
        setup()
    else:
        refresh_tests()
        refresh_sources()
    code, failed, _ = run()
    print(f"pristine copy: exit {code}, failed {failed}")
    if code != 0:
        return 1
    records, detail = [], []
    for module, change, old, new in CHANGES:
        if only and only not in change:
            continue
        path = COPY / FILES[module]
        text = path.read_text()
        if old not in text:
            print(f"NOT FOUND: {change}: {old[:60]!r}")
            records.append({"change": change, "caught_by": "TEXT NOT FOUND", "caught": False})
            continue
        if text.count(old) > 1:
            print(f"SEVERAL: {change}: {text.count(old)} places, the first is changed")
        path.write_text(text.replace(old, new, 1))
        started = time.time()
        try:
            code, failed, _ = run()
        finally:
            path.write_text(text)
        functions = sorted({name(t).split("[")[0] for t in failed})
        if code == 0:
            caught_by, caught = REASONS.get(change, "NOT CAUGHT"), False
        else:
            first = name(failed[0]) if failed else "(collection error)"
            extra = len(failed) - 1
            caught_by = first + (f" (and {extra} more)" if extra > 0 else "")
            caught = True
        records.append({"change": change, "caught_by": caught_by, "caught": caught})
        detail.append(
            {"change": change, "functions": functions, "failed": len(failed), "ids": failed}
        )
        print(f"{'caught' if caught else 'MISSED':6} {time.time() - started:4.1f}s {change}  -> {functions}", flush=True)
    out.write_text(json.dumps(records, indent=1) + "\n")
    (WORK / "mutate.detail.json").write_text(json.dumps(detail, indent=1) + "\n")
    missed = [r["change"] for r in records if not r["caught"]]
    print(f"{len(records)} changes, {len(missed)} not caught")
    for change in missed:
        print("  MISSED:", change)
    return 0


if __name__ == "__main__":
    sys.exit(main())
