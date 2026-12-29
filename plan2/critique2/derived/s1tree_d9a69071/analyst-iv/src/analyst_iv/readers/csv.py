"""Strict CSV reader: a small table becomes cell facts, a player-level file a dataset.

Classification is by COLUMNS first (an id-like column such as player_id makes a dataset), by size
second (a table over MAX_TABLE_ROWS rows or MAX_TABLE_COLUMNS columns without such a column is
refused, and the read of a table with no such column stops at the row that makes it too large).
A dataset gives one summary fact and a Table for the staging step; it never gives one fact per cell.

Strict means that nothing is guessed and nothing is read partially: a file that is not UTF-8, has
a NUL, another delimiter, a broken quote, an unnamed or repeated column, a row of another width,
or a cell that looks like a number in a format this tool does not read (1,5) is refused whole,
naming the file and the place. Rows are numbered as a spreadsheet numbers them (a blank row, above
the header too, and a quoted line break count as one row each), so C3 stays C3. The process-wide
field size limit of the csv module is left alone: a field over 131,072 characters is refused.

A cell fact is labelled with its column header and, when the first cell of its row is text, with
that cell in brackets: `visitors (control)` says which arm the number belongs to. A header or a
first cell of more than 63 characters is cut to its first 30 characters, three dots and its last
30, wherever a label or a location repeats it; the cell's own text is kept whole. A column with a
header and no cell below it, which may hold one more arm, is one more fact after the cells: its
text is the header, it has no label and its place is the header's own row.
"""

from __future__ import annotations

import csv
import io
import json
import re
from collections import Counter
from collections.abc import Mapping
from dataclasses import dataclass

from analyst_iv.errors import InputError
from analyst_iv.figures import NumberFormatError, read_figure
from analyst_iv.ledger import Fact, short_label
from analyst_iv.readers.text import clean_text, decode_text

MAX_TABLE_ROWS = 100
MAX_TABLE_COLUMNS = 30
SAMPLE_ROWS = 5  # rows of a per-player file that the model is shown beside its header
# A header is compared with capitals, underscores, hyphens and spaces left out, so playerId,
# Player ID, player-id and player_id are one name.
ID_COLUMNS = frozenset(
    {"playerid", "userid", "uid", "visitorid", "customerid", "deviceid", "accountid"}
)
_NOT_COMPARED = re.compile(r"[_\- ]")
_LISTED_COLUMNS = 100  # the summary fact of a per-player file names this many columns, no more

_MAX_PROBLEMS = 20  # a refusal keeps this many individual problems (InputError.problems)
_Rows = list[tuple[int, list[str]]]  # the data rows that are not blank, with their row numbers
# A one-column header that holds one of these is a file with another delimiter.
_DELIMITERS = ((";", "semicolon"), ("\t", "tab"), ("|", "pipe"))


@dataclass(frozen=True, kw_only=True)
class Table:
    """A per-player file kept whole for the staging step: every row, cleaned, in file order, but
    for the blank ones (so row i is spreadsheet row i + 2 unless a blank row comes before it)."""

    file: str
    header: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]  # cleaned cell text, in file order, blank rows left out


@dataclass(frozen=True, kw_only=True)
class CsvRead:
    facts: tuple[Fact, ...]  # cell facts for a small table; ONE summary fact for a dataset
    table: Table | None  # set only for a dataset


def read_csv(name: str, data: bytes) -> CsvRead:
    """Read a CSV file's bytes; raises InputError naming the file and the fix."""
    filled = _filled_rows(name, decode_text(name, data))
    if not filled:
        raise InputError(f"{name}: is empty")
    (header_row, header), rows = filled[0], filled[1:]
    _check_header(name, header)
    if not rows:
        raise InputError(f"{name}: has a header row but no data rows")
    _check_widths(name, header, rows)
    if _has_id_column(header):
        return _dataset(name, header, rows)
    _check_size(name, header, rows)
    return CsvRead(facts=_cells(name, header_row, header, rows), table=None)


def _has_id_column(header: list[str]) -> bool:
    return any(_NOT_COMPARED.sub("", column).casefold() in ID_COLUMNS for column in header)


def _filled_rows(name: str, text: str) -> _Rows:
    """The rows that are not blank, each cleaned and with its row number as a spreadsheet numbers
    it: a blank row (one that is empty after cleaning), above the header too, and a quoted line
    break count as one row each. The first is the header.

    A table with no id column that has more than MAX_TABLE_ROWS rows is too large, so reading
    stops at the row that makes it more: the rest of a file of millions of rows is not parsed.
    """
    rows: _Rows = []
    per_player = False
    number = 0
    # strict: an unterminated quote is an error, not a cell that swallows the rest of the file.
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        for number, record in enumerate(reader, start=1):
            cells = [clean_text(cell) for cell in record]
            if not any(cells):
                continue
            rows.append((number, cells))
            if len(rows) == 1:
                per_player = _has_id_column(cells)
            elif len(rows) > MAX_TABLE_ROWS + 1 and not per_player:
                break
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


def _check_size(name: str, header: list[str], rows: _Rows) -> None:
    too_big = [
        words
        for words, over in (
            (f"more than {MAX_TABLE_ROWS} rows", len(rows) > MAX_TABLE_ROWS),
            (f"{len(header)} columns", len(header) > MAX_TABLE_COLUMNS),
        )
        if over
    ]
    if too_big:
        raise InputError(
            f"{name}: {' and '.join(too_big)} and no player id column; it is too large to read"
            " as facts and not a per-player export; pass a smaller table, or name the player id"
            " column player_id"
        )


def _dataset(name: str, header: list[str], rows: _Rows) -> CsvRead:
    listed = ", ".join(header[:_LISTED_COLUMNS])
    more = len(header) - _LISTED_COLUMNS
    summary = Fact(
        label=name,
        text=f"{len(rows)} rows; columns: {listed}{f', and {more} more' if more > 0 else ''}",
        file=name,
        location="header",
        trust="parsed",
    )
    table = Table(file=name, header=tuple(header), rows=tuple(tuple(row) for _, row in rows))
    return CsvRead(facts=(summary,), table=table)


def dataset_text(tables: Mapping[str, Table]) -> str:
    """The per-player files as the mapping request shows them to the model: for each, its name and
    number of rows, its column names and its first SAMPLE_ROWS rows, each as a JSON list. The door
    counts the characters of this very text, so that a run whose request would be too long is
    refused before a picture is paid for, and the count is the text and not a guess at it."""
    parts = []
    for name, table in tables.items():
        sample = [
            f"row {n}: {json.dumps(list(row))}" for n, row in enumerate(table.rows[:SAMPLE_ROWS], 1)
        ]
        parts.append(
            "\n".join(
                [
                    f"file {json.dumps(name)}: {len(table.rows)} rows",
                    f"columns: {json.dumps(list(table.header))}",
                    *sample,
                ]
            )
        )
    return "\n\n".join(parts)


def _cells(name: str, header_row: int, header: list[str], rows: _Rows) -> tuple[Fact, ...]:
    facts: list[Fact] = []
    problems: list[str] = []
    total = 0
    shown = [short_label(column) for column in header]  # as a label and a location repeat them
    for number, row in rows:
        lead = ""  # the first cell of the row when it is text: it says which row a cell is on
        for index, cell in enumerate(row):
            if not cell:
                continue
            where = f"{_column_letters(index)}{number}"
            try:
                value, unit = read_figure(cell)
            except NumberFormatError as error:
                total += 1
                if len(problems) < _MAX_PROBLEMS:
                    problems.append(f"{name}: {where} (column {header[index]!r}): {error}")
                continue
            if index == 0 and value is None:
                lead = short_label(cell)
            facts.append(
                Fact(
                    label=f"{shown[index]} ({lead})" if lead and index else shown[index],
                    text=cell,
                    file=name,
                    location=f"{where} (row {number}, column '{shown[index]}')",
                    trust="parsed",
                    value=value,
                    unit=unit,
                )
            )
    if total:
        raise _refusal(name, total, "cell(s) in an unsupported number format", problems)
    written = {index for _, row in rows for index, cell in enumerate(row) if cell}
    for index in sorted(set(range(len(header))) - written):  # a column that no cell is in
        where = f"{_column_letters(index)}{header_row}"
        location = f"{where} (row {header_row}, column '{shown[index]}')"
        facts.append(
            Fact(label="", text=header[index], file=name, location=location, trust="parsed")
        )
    return tuple(facts)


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
