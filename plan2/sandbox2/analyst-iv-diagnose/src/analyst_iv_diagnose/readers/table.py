# Origin: slice 1's readers/csv.py as its plan tree wrote it (commit d9a6907; not on main): the
# block `analyst-iv/src/analyst_iv/readers/csv.py`, lines 7474 to 7730 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: _MAX_PROBLEMS, _Rows, _DELIMITERS, _check_header, _check_widths, _refusal,
# _column_letters.
# Adapted here: Table, _filled_rows.
# Left out here: MAX_TABLE_ROWS, MAX_TABLE_COLUMNS, SAMPLE_ROWS, ID_COLUMNS, _NOT_COMPARED,
# _LISTED_COLUMNS, CsvRead, read_csv, _has_id_column, _check_size, _dataset, dataset_text, _cells
# (the caps on rows and columns, the per-player file and the facts that slice 1 made of a table).
# New here: every other definition.
"""Strict rows of a CSV: the typed table every CSV role arrives as.

Strict means that nothing is guessed and nothing is read partially: a file that is not UTF-8, has
a NUL, another delimiter, a broken quote, an unnamed or repeated column or a row of another width
is refused whole, naming the file and the place. A file is read to its end, whatever its size (the
door limits its bytes), and no cell is judged: a decimal comma stays text, for the typed reader of
a table that has numbers to refuse. Rows are numbered as a spreadsheet numbers them (a blank row,
above the header too, and a quoted line break count as one row each). The process-wide field size
limit of the csv module is left alone: a field over 131,072 characters is refused.
"""

from __future__ import annotations

import csv
import io
from collections import Counter
from dataclasses import dataclass

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.readers.text import clean_text, decode_text

_MAX_PROBLEMS = 20  # a refusal keeps this many individual problems (InputError.problems)
_Rows = list[tuple[int, list[str]]]  # the data rows that are not blank, with their row numbers
# A one-column header that holds one of these is a file with another delimiter.
_DELIMITERS = ((";", "semicolon"), ("\t", "tab"), ("|", "pipe"))


@dataclass(frozen=True, kw_only=True)
class Table:
    """Every row of a CSV file, cleaned, in file order but for the blank ones (so row i is
    spreadsheet row i + 2 unless a blank row comes before it)."""

    file: str
    header: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]


def read_table(name: str, data: bytes) -> Table:
    """Read a CSV file's bytes; raises InputError naming the file and the fix."""
    filled = _filled_rows(name, decode_text(name, data))
    if not filled:
        raise InputError(f"{name}: is empty")
    (_, header), rows = filled[0], filled[1:]
    _check_header(name, header)
    if not rows:
        raise InputError(f"{name}: has a header row but no data rows")
    _check_widths(name, header, rows)
    return Table(file=name, header=tuple(header), rows=tuple(tuple(row) for _, row in rows))


def _filled_rows(name: str, text: str) -> _Rows:
    """The rows that are not blank, each cleaned and with its row number as a spreadsheet numbers
    it: a blank row (one that is empty after cleaning), above the header too, and a quoted line
    break count as one row each. The first is the header.
    """
    rows: _Rows = []
    number = 0
    # strict: an unterminated quote is an error, not a cell that swallows the rest of the file.
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        for number, record in enumerate(reader, start=1):
            cells = [clean_text(cell) for cell in record]
            if any(cells):
                rows.append((number, cells))
    except csv.Error as error:
        raise InputError(
            f"{name}:{number + 1}: not readable as CSV ({error}); reading of this file stops here"
        ) from error
    return rows


def _check_header(name: str, header: list[str]) -> None:
    if len(header) == 1:
        for char, word in _DELIMITERS:
            if char in header[0]:
                raise InputError(
                    f"{name}: looks {word}-separated; export it comma-separated and try again"
                )
    unnamed = [_column_letters(index) for index, column in enumerate(header) if not column]
    if unnamed:
        raise InputError(f"{name}: the header row has no name in column {', '.join(unnamed)}")
    repeated = sorted(column for column, count in Counter(header).items() if count > 1)
    if repeated:
        raise InputError(f"{name}: repeated column names {repeated}")


def _check_widths(name: str, header: list[str], rows: _Rows) -> None:
    problems: list[str] = []
    total = 0
    for number, row in rows:
        if len(row) != len(header):
            total += 1
            if len(problems) < _MAX_PROBLEMS:
                problems.append(
                    f"{name}: row {number} has {len(row)} cell(s) but the header has {len(header)}"
                )
    if total:
        raise _refusal(name, total, "row(s) do not match the header", problems)


def _refusal(name: str, total: int, what: str, problems: list[str]) -> InputError:
    return InputError(f"{name}: {total} {what}; first: {problems[0]}", problems=problems)


def _column_letters(index: int) -> str:
    """Return the spreadsheet letters of a column: 0 gives A, 25 gives Z, 26 gives AA."""
    letters = ""
    index += 1
    while index:
        index, rest = divmod(index - 1, 26)
        letters = chr(65 + rest) + letters
    return letters
