"""Tests of the CSV reader: what it refuses, how it cleans and numbers cells, how it classifies.

Every file is built here as bytes, except one: an export that the sibling project Referee commits
and reviews, read in place.
"""

import csv
import io
import string
from pathlib import Path

import pytest

from analyst_iv.errors import InputError
from analyst_iv.ledger import Fact
from analyst_iv.readers.csv import read_csv

NAME = "results.csv"
# A header of 64 characters, one more than is kept whole, and what a label shows of it.
LONG = "L" * 30 + "-mid" + "R" * 30
CUT = "L" * 30 + "..." + "R" * 30
REFEREE_EXPORT = (
    Path(__file__).resolve().parents[2]
    / "referee"
    / "tests"
    / "data"
    / "hybrid_offer_page_5000"
    / "experiment_assignments.csv"
)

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
    pytest.param(
        b"arm;visitors;orders\ncontrol;24310;1021\n",
        "looks semicolon-separated; export it comma-separated and try again",
        id="semicolon",
    ),
    pytest.param(b"arm\tvisitors\torders\ncontrol\t24310\t1021\n", "looks tab-separated", id="tab"),
    pytest.param(b"arm|visitors|orders\ncontrol|24310|1021\n", "looks pipe-separated", id="pipe"),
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
        b'arm,rate\ncontrol,"4,2"\n',
        "1 cell(s) in an unsupported number format; first: results.csv: B2 (column 'rate'):"
        " '4,2' is a number in a format this tool does not read",
        id="decimal-comma",
    ),
    pytest.param(
        b'arm,note\ncontrol,"' + b"x" * 200_000 + b'"\n',
        "results.csv:2: not readable as CSV (field larger than field limit (131072))",
        id="field-over-the-csv-limit",
    ),
]


@pytest.mark.parametrize(("data", "fragment"), REFUSALS)
def test_a_file_that_cannot_be_read_exactly_is_refused(data, fragment):
    with pytest.raises(InputError) as caught:
        read_csv(NAME, data)
    assert str(caught.value).startswith(f"{NAME}:")
    assert fragment in str(caught.value)


def test_a_file_with_many_bad_rows_lists_twenty_of_them():
    short_rows = b"".join(b"p%d\n" % number for number in range(1, 25))
    with pytest.raises(InputError) as caught:
        read_csv(NAME, b"player_id,arm\np0,control,extra\n" + short_rows)
    assert str(caught.value) == (
        "results.csv: 25 row(s) do not match the header;"
        " first: results.csv: row 2 has 3 cell(s) but the header has 2"
    )
    assert len(caught.value.problems) == 20
    assert caught.value.problems[0] == "results.csv: row 2 has 3 cell(s) but the header has 2"
    assert caught.value.problems[-1] == "results.csv: row 21 has 1 cell(s) but the header has 2"


def seen(data):
    """What the reader made of a table of facts: where, labelled how, what text, what number."""
    result = read_csv(NAME, data)
    assert result.table is None
    return [(f.location, f.label, f.text, f.value, f.unit) for f in result.facts]


NORMALISATIONS = [
    # A byte-order mark in front of a quoted header, CRLF line endings, quoted thousands.
    pytest.param(
        b'\xef\xbb\xbf"arm",visitors,orders,rate\r\n'
        b'control,"24,310","1,021",4.20%\r\n'
        b'variant,"24,150","1,111",4.60%\r\n',
        [
            ("A2 (row 2, column 'arm')", "arm", "control", None, None),
            ("B2 (row 2, column 'visitors')", "visitors (control)", "24,310", 24310.0, None),
            ("C2 (row 2, column 'orders')", "orders (control)", "1,021", 1021.0, None),
            ("D2 (row 2, column 'rate')", "rate (control)", "4.20%", 4.2, "percent"),
            ("A3 (row 3, column 'arm')", "arm", "variant", None, None),
            ("B3 (row 3, column 'visitors')", "visitors (variant)", "24,150", 24150.0, None),
            ("C3 (row 3, column 'orders')", "orders (variant)", "1,111", 1111.0, None),
            ("D3 (row 3, column 'rate')", "rate (variant)", "4.60%", 4.6, "percent"),
        ],
        id="byte-order-mark-crlf-quoted-thousands",
    ),
    pytest.param(
        b"arm,n\rcontrol,10\rvariant,12",
        [
            ("A2 (row 2, column 'arm')", "arm", "control", None, None),
            ("B2 (row 2, column 'n')", "n (control)", "10", 10.0, None),
            ("A3 (row 3, column 'arm')", "arm", "variant", None, None),
            ("B3 (row 3, column 'n')", "n (variant)", "12", 12.0, None),
        ],
        id="lone-cr-and-no-final-newline",
    ),
    # Rows are numbered as a spreadsheet shows them: a blank row (above the header, between two
    # rows, at the end) and a quoted line break count as one row each, and a blank row gives
    # no cell.
    pytest.param(
        b"\n" + QUOTED_BREAK + b"\nvariant,ok,12\n,,\n",
        [
            ("A3 (row 3, column 'arm')", "arm", "control", None, None),
            ("B3 (row 3, column 'note')", "note (control)", "line one\nline two", None, None),
            ("C3 (row 3, column 'n')", "n (control)", "10", 10.0, None),
            ("A5 (row 5, column 'arm')", "arm", "variant", None, None),
            ("B5 (row 5, column 'note')", "note (variant)", "ok", None, None),
            ("C5 (row 5, column 'n')", "n (variant)", "12", 12.0, None),
        ],
        id="blank-rows-and-a-quoted-line-break-keep-spreadsheet-numbering",
    ),
    # A column with a cell in any row has no entry of its header.
    pytest.param(
        b"arm,n,notes\ncontrol,10,\nvariant,12,seen\n",
        [
            ("A2 (row 2, column 'arm')", "arm", "control", None, None),
            ("B2 (row 2, column 'n')", "n (control)", "10", 10.0, None),
            ("A3 (row 3, column 'arm')", "arm", "variant", None, None),
            ("B3 (row 3, column 'n')", "n (variant)", "12", 12.0, None),
            ("C3 (row 3, column 'notes')", "notes (variant)", "seen", None, None),
        ],
        id="a-column-with-a-cell-in-a-later-row-has-no-entry-of-its-header",
    ),
    # The entry of a column with no cell is at the row of the header, below blank rows too.
    pytest.param(
        b"\n\narm,n,notes\ncontrol,10,\n",
        [
            ("A4 (row 4, column 'arm')", "arm", "control", None, None),
            ("B4 (row 4, column 'n')", "n (control)", "10", 10.0, None),
            ("C3 (row 3, column 'notes')", "", "notes", None, None),
        ],
        id="a-column-with-no-cell-is-placed-at-the-row-of-its-header",
    ),
    # A pipe in a header of several columns is only a character: the file is comma-separated.
    pytest.param(
        b"arm|group,n\ncontrol,10\n",
        [
            ("A2 (row 2, column 'arm|group')", "arm|group", "control", None, None),
            ("B2 (row 2, column 'n')", "n (control)", "10", 10.0, None),
        ],
        id="a-pipe-in-a-header-of-several-columns",
    ),
    # The header text is the sender's: a quote and a line break in it stay in the label and the
    # location, and the location still starts with the cell reference.
    pytest.param(
        b'arm,"it\'s\nnew"\ncontrol,10\n',
        [
            ("A2 (row 2, column 'arm')", "arm", "control", None, None),
            ("B2 (row 2, column 'it's\nnew')", "it's\nnew (control)", "10", 10.0, None),
        ],
        id="a-header-with-a-quote-and-a-line-break",
    ),
    # A header or a first cell of more than 63 characters is repeated in the label of every cell
    # that it names, and a header in every place too, so each is cut there to its first 30
    # characters and its last 30 (the end of a long name says what a column counts); the cell's own
    # text, which is what a quote is checked against, is not. Exactly 63 characters is not cut.
    pytest.param(
        f"{'g' * 63},{LONG},n\n{'a' * 63},1,2\n{LONG},1,2\n".encode(),
        [
            (f"A2 (row 2, column '{'g' * 63}')", "g" * 63, "a" * 63, None, None),
            (f"B2 (row 2, column '{CUT}')", f"{CUT} ({'a' * 63})", "1", 1.0, None),
            ("C2 (row 2, column 'n')", f"n ({'a' * 63})", "2", 2.0, None),
            (f"A3 (row 3, column '{'g' * 63}')", "g" * 63, LONG, None, None),
            (f"B3 (row 3, column '{CUT}')", f"{CUT} ({CUT})", "1", 1.0, None),
            ("C3 (row 3, column 'n')", f"n ({CUT})", "2", 2.0, None),
        ],
        id="a-header-and-a-first-cell-of-more-than-63-characters-keep-their-head-and-tail",
    ),
    # A column with a header and no cell below it is one entry after the cells, so that a column
    # that may hold one more arm is not lost: the header is its text, and it has no label.
    pytest.param(
        f"arm,n,notes,{LONG}\ncontrol,10,,\nvariant,12,,\n".encode(),
        [
            ("A2 (row 2, column 'arm')", "arm", "control", None, None),
            ("B2 (row 2, column 'n')", "n (control)", "10", 10.0, None),
            ("A3 (row 3, column 'arm')", "arm", "variant", None, None),
            ("B3 (row 3, column 'n')", "n (variant)", "12", 12.0, None),
            ("C1 (row 1, column 'notes')", "", "notes", None, None),
            (f"D1 (row 1, column '{CUT}')", "", LONG, None, None),
        ],
        id="a-column-with-a-header-and-no-cell-is-one-entry-after-the-cells",
    ),
    # Header and cells are cleaned: a zero-width space and a bell are removed, no-break spaces
    # become ordinary spaces and the ends are trimmed.
    pytest.param(
        (
            "ar\N{ZERO WIDTH SPACE}m\N{NO-BREAK SPACE},n\n"
            "control\N{NO-BREAK SPACE},\N{NO-BREAK SPACE}10\x07\n"
        ).encode(),
        [
            ("A2 (row 2, column 'arm')", "arm", "control", None, None),
            ("B2 (row 2, column 'n')", "n (control)", "10", 10.0, None),
        ],
        id="header-and-cells-are-cleaned",
    ),
]


@pytest.mark.parametrize(("data", "expected"), NORMALISATIONS)
def test_a_normal_export_is_read_whatever_its_wrapping(data, expected):
    assert seen(data) == expected


# The files above show a row named by a text in its first cell; a number or nothing does not.
@pytest.mark.parametrize(
    ("data", "labels"),
    [
        pytest.param(b"day,n\n3,10\n", ["day", "n"], id="number"),
        pytest.param(b"arm,n\n,10\n", ["n", ""], id="empty"),
    ],
)
def test_a_number_or_nothing_in_the_first_cell_does_not_name_the_row(data, labels):
    assert [f.label for f in read_csv(NAME, data).facts] == labels


def test_a_small_file_with_a_player_id_column_is_a_dataset_that_is_kept_whole():
    # The id column is found whatever its case, and a dataset is not read cell by cell: "1,5" is
    # Referee's to judge, the no-break spaces are cleaned, the blank rows are left out.
    data = b'Player_ID,note\r\np1,"1,5"\r\n\r\np2,\xc2\xa0ok\xc2\xa0\r\n,\r\n'
    header, rows = ("Player_ID", "note"), (("p1", "1,5"), ("p2", "ok"))
    result = read_csv(NAME, data)
    assert (result.table.file, result.table.header, result.table.rows) == (NAME, header, rows)
    assert result.facts == (
        Fact(
            label=NAME,
            text=f"{len(rows)} rows; columns: {', '.join(header)}",
            file=NAME,
            location="header",
            trust="parsed",
        ),
    )


@pytest.mark.parametrize(
    "column",
    [
        "player_id",
        "user_id",
        "userid",
        "uid",
        "visitor_id",
        "customer_id",
        "device_id",
        "account_id",
        "Player ID",  # capitals and a space
        "player-id",  # a hyphen
    ],
)
def test_each_id_like_column_name_makes_a_dataset(column):
    assert read_csv(NAME, f"{column},n\nx,1\n".encode()).table is not None


@pytest.mark.parametrize(
    ("columns", "more"),
    [pytest.param(100, "", id="a-hundred-columns"), pytest.param(101, ", and 1 more", id="101")],
)
def test_the_summary_of_a_per_player_file_names_at_most_a_hundred_columns(columns, more):
    header = ["player_id", *[f"c{number}" for number in range(2, columns + 1)]]
    data = (",".join(header) + "\n" + ",".join(["p1", *["1"] * (columns - 1)]) + "\n").encode()
    result = read_csv(NAME, data)
    assert result.facts[0].text == f"1 rows; columns: {', '.join(header[:100])}{more}"
    assert result.table.header == tuple(header)  # the staging step still sees every column


def test_referees_committed_export_is_a_dataset_with_every_row_kept():
    data = REFEREE_EXPORT.read_bytes()
    oracle = list(csv.reader(io.StringIO(data.decode(), newline="")))
    result = read_csv(REFEREE_EXPORT.name, data)
    assert len(result.table.rows) == 2824
    assert result.table.header == tuple(oracle[0])
    assert result.table.rows == tuple(tuple(row) for row in oracle[1:])
    assert [f.text for f in result.facts] == [
        "2824 rows; columns: assignment_id, experiment_id, player_id, arm, assigned_at_utc,"
        " arm_config_version, first_seen_at_utc, scenario_run_id"
    ]


def grid(rows, columns):
    header = ",".join(f"c{n}" for n in range(1, columns + 1))
    return "\n".join([header, *[",".join(["1"] * columns)] * rows, ""]).encode()


def test_a_table_of_facts_has_at_most_a_hundred_rows_and_thirty_columns():
    assert len(seen(grid(100, 2))) == 200
    result = read_csv(NAME, grid(1, 30))
    assert [f.location.split()[0] for f in result.facts] == [
        f"{letter}2" for letter in [*string.ascii_uppercase, "AA", "AB", "AC", "AD"]
    ]
    never_read = b'"an unterminated quote\n'  # reading stops at row 101: this is never met
    for data, size in [
        (grid(101, 2), "more than 100 rows"),
        (grid(1, 31), "31 columns"),
        (grid(101, 2) + never_read, "more than 100 rows"),
    ]:
        with pytest.raises(InputError) as caught:
            read_csv(NAME, data)
        assert str(caught.value) == (
            f"{NAME}: {size} and no player id column; it is too large to read as facts and not a"
            " per-player export; pass a smaller table, or name the player id column player_id"
        )
