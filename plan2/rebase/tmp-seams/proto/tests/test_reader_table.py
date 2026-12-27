"""Tests of the strict table reader: what it refuses, and what it keeps of a file that parses.

Every file is built here as bytes.
"""

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.readers.table import Table, read_table

NAME = "results.csv"

# A quoted line break: the second record of this file spans two physical lines.
QUOTED_BREAK = b'arm,note,n\ncontrol,"line one\nline two",10\n'

REFUSALS = [
    pytest.param(
        b"arm,n\ncaf\xe9,1\n",
        "not valid UTF-8 (at byte offset 9); re-save it as UTF-8",
        id="not-utf-8",
    ),
    pytest.param(b"arm,n\ncon\x00trol,1\n", "contains NUL characters", id="nul"),
    pytest.param(b" \n\xe2\x80\x8b,\n\x07\n", "is empty", id="nothing-but-blanks-and-invisible"),
    pytest.param(b"arm,n\n", "has a header row but no data rows", id="header-only"),
    # One row for the other delimiters too: the word for each is in a constant that the copy-drift
    # test holds to slice 1's.
    pytest.param(
        b"arm;visitors;orders\ncontrol;24310;1021\n",
        "looks semicolon-separated; export it comma-separated and try again",
        id="semicolon",
    ),
    pytest.param(
        b'arm,n\ncontrol,10\n"variant,12\n',
        "results.csv:3: not readable as CSV (unexpected end of data);"
        " reading of this file stops here",
        id="unterminated-quote",
    ),
    # The error is in record 3; it is on physical line 4 because record 2 holds a line break.
    pytest.param(
        QUOTED_BREAK + b'variant,"ab"c,12\n',
        "results.csv:3: not readable as CSV (',' expected after '\"')",
        id="text-after-a-closing-quote-is-reported-by-record",
    ),
    pytest.param(
        b"arm,,orders\ncontrol,1,2\n", "the header row has no name in column B", id="unnamed-column"
    ),
    pytest.param(
        b"arm,n,n\ncontrol,1,2\n", "repeated column names ['n']", id="repeated-column-name"
    ),
    pytest.param(
        b'arm,note\ncontrol,"' + b"x" * 200_000 + b'"\n',
        "results.csv:2: not readable as CSV (field larger than field limit (131072))",
        id="field-over-the-csv-limit",
    ),
    # Rows are numbered as a spreadsheet numbers them: a blank row above the header, a quoted line
    # break and a blank row between two rows count as one row each, so this short row is row 5.
    pytest.param(
        b"\n" + QUOTED_BREAK + b"\nvariant,ok\n",
        "first: results.csv: row 5 has 2 cell(s) but the header has 3",
        id="blank-rows-and-a-quoted-line-break-are-rows-of-the-sheet",
    ),
]


@pytest.mark.parametrize(("data", "fragment"), REFUSALS)
def test_a_file_that_cannot_be_read_exactly_is_refused(data, fragment):
    with pytest.raises(InputError) as caught:
        read_table(NAME, data)
    assert str(caught.value).startswith(f"{NAME}:")
    assert fragment in str(caught.value)


def test_a_file_with_many_bad_rows_lists_twenty_of_them():
    short_rows = b"".join(b"p%d\n" % number for number in range(1, 25))
    with pytest.raises(InputError) as caught:
        read_table(NAME, b"player_id,arm\np0,control,extra\n" + short_rows)
    assert str(caught.value) == (
        "results.csv: 25 row(s) do not match the header;"
        " first: results.csv: row 2 has 3 cell(s) but the header has 2"
    )
    assert len(caught.value.problems) == 20
    assert caught.value.problems[0] == "results.csv: row 2 has 3 cell(s) but the header has 2"
    assert caught.value.problems[-1] == "results.csv: row 21 has 1 cell(s) but the header has 2"


NORMALISATIONS = [
    # A byte-order mark in front of a quoted header, CRLF line endings, quoted thousands.
    pytest.param(
        b'\xef\xbb\xbf"arm",visitors,orders,rate\r\n'
        b'control,"24,310","1,021",4.20%\r\n'
        b'variant,"24,150","1,111",4.60%\r\n',
        ("arm", "visitors", "orders", "rate"),
        (("control", "24,310", "1,021", "4.20%"), ("variant", "24,150", "1,111", "4.60%")),
        id="byte-order-mark-crlf-quoted-thousands",
    ),
    pytest.param(
        b"arm,n\rcontrol,10\rvariant,12",
        ("arm", "n"),
        (("control", "10"), ("variant", "12")),
        id="lone-cr-and-no-final-newline",
    ),
    # A blank row (above the header, between two rows, at the end, or of empty cells) is no row,
    # and the line break inside quotes stays in its cell.
    pytest.param(
        b"\n" + QUOTED_BREAK + b"\nvariant,ok,12\n,,\n",
        ("arm", "note", "n"),
        (("control", "line one\nline two", "10"), ("variant", "ok", "12")),
        id="blank-rows-are-left-out-and-a-quoted-line-break-is-kept",
    ),
    # An empty cell is an empty text, in its place: the row keeps the width of the header.
    pytest.param(
        b"arm,n,notes\ncontrol,10,\nvariant,12,seen\n",
        ("arm", "n", "notes"),
        (("control", "10", ""), ("variant", "12", "seen")),
        id="an-empty-cell-stays-in-its-place",
    ),
    # Nothing is judged here: a decimal comma stays text (the typed reader of the table that has
    # numbers refuses it), and a column that looks like a player id is a column like any other.
    # Cells are cleaned (the no-break spaces around ok go) and a row of empty cells is no row.
    pytest.param(
        b'Player_ID,note\r\np1,"1,5"\r\n\r\np2,\xc2\xa0ok\xc2\xa0\r\n,\r\n',
        ("Player_ID", "note"),
        (("p1", "1,5"), ("p2", "ok")),
        id="a-decimal-comma-and-an-id-column-are-kept-as-text",
    ),
]


@pytest.mark.parametrize(("data", "header", "rows"), NORMALISATIONS)
def test_a_normal_export_is_kept_whole_whatever_its_wrapping(data, header, rows):
    assert read_table(NAME, data) == Table(file=NAME, header=header, rows=rows)


def test_a_table_is_read_to_its_end_whatever_its_size():
    columns = 31
    header = ",".join(f"c{number}" for number in range(columns))
    body = "\n".join([",".join(["1"] * columns)] * 101)
    data = f"{header}\n{body}\n".encode()

    table = read_table(NAME, data)

    assert (len(table.header), len(table.rows)) == (columns, 101)
    # Nothing is read in part: a broken record after the hundred-and-first row is met.
    with pytest.raises(InputError, match=r"results.csv:103: not readable as CSV"):
        read_table(NAME, data + b'"an unterminated quote\n')
