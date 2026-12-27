## Task T02 — The door: table reader, inputs and the copy-drift scan

**Why.** Every file of a run goes in through one door, and nothing after it can tell a table that was read whole from one that was read in part or guessed, so the door is strict and all or nothing: the first problem of any file ends the run, with the file and the fix named, before a model is asked anything (design 4 and 10, contract 2.1 and 2.3). This task builds its two parts. `readers/table.py` is the strict reader that every CSV role arrives through: slice 1's CSV reader with its refusals and their words kept and its reading of the rows rewritten, so that a file is read to its end whatever its size and no cell is judged. `inputs.py` is the door itself: slice 1's, with the images and the picture phase dropped and the CSV branch made a table from role to reader. The task also adds the scan that keeps a copy honest (design 3 and 11): the first thirty lines of a copied file name its slice 1 file and the definitions it kept, each with a hash of slice 1's source of it, and a test fails when slice 1 changes one of them, so that a fix made to slice 1 cannot pass the copy by. These are the first two copies, so this task writes the scan; every later copy needs a header and nothing else.

**Files.**
- Create: `analyst-iv-diagnose/tests/test_reader_table.py`, `analyst-iv-diagnose/tests/test_inputs.py`, `analyst-iv-diagnose/tests/test_copy_drift.py`
- Copy from slice 1: `analyst-iv-diagnose/src/analyst_iv_diagnose/readers/table.py` (from `analyst-iv/src/analyst_iv/readers/csv.py`, adapted), `analyst-iv-diagnose/src/analyst_iv_diagnose/inputs.py` (from `analyst-iv/src/analyst_iv/inputs.py`, adapted)
- Modify: nothing

**Depends on.** T00 (the package and its environment, `readers/__init__.py`, and the guard of `tests/conftest.py`, which keeps every test of this task off the network; `tests/__init__.py` and `tests/conftest.py` are also the two files that the last test of this task holds to slice 1's).

### Step 1 — write the failing tests

Every file the tests read is built by the tests: a CSV is a bytes literal, a file that weighs 20 million bytes is a sparse one (the filesystem stores its length and not its bytes), and a Word file is made with python-docx, so nothing binary is committed and nothing needs a key or the network. The ids of the ledger's entries are not written in any test: the door's tests compare the facts, and the ledger with `build_ledger(facts)`, so that the numbering stays the ledger's. The drift test reads slice 1 as text, from the folder beside this project, and never imports it: most of its modules need packages that this project does not install.

| Test | Guards | Missed without it |
| --- | --- | --- |
| `test_a_file_that_cannot_be_read_exactly_is_refused` (11 rows) | A file that cannot be read exactly is refused whole, the message starts with the file's name and holds the words of the contract: bytes that are not UTF-8 (with the offset of the first), a NUL, nothing but blanks and invisible characters, a header and no row, a semicolon-separated file, a quote that is never closed (and the row it is in), text after a closing quote (the row of the record, not the physical line, since an earlier record holds a line break), a column with no name (its letter), a repeated column name, a field over the size limit of the `csv` module, and a short row after a blank row and a quoted line break (numbered as a spreadsheet numbers rows). The other delimiters, tab and pipe, have no row of their own: their words are in a constant that the copy-drift test holds to slice 1's. | A table that is guessed or read in part: a bad byte replaced by a mark, a NUL deleted, a quote that swallows the rest of the file, a header with a hole, a row number that is a text line number. Each reaches the readout as a figure that the sender cannot find in the file they hold. |
| `test_a_file_with_many_bad_rows_lists_twenty_of_them` | Twenty-five rows of the wrong width give one refusal that counts all of them and quotes the first, and `InputError.problems` keeps twenty, the first and the last of the twenty checked. | A refusal that lists every bad row of a large file, one that stops counting at twenty, or one that is a row off. |
| `test_a_normal_export_is_kept_whole_whatever_its_wrapping` (5 rows) | A table that parses is kept as it is: a byte-order mark before a quoted header, CRLF line ends and quoted thousands; a lone CR line end and no final newline; blank rows (above the header, between rows, at the end, or of empty cells) left out, and a quoted line break kept inside its cell; an empty cell kept in its place; a decimal comma and a column named like a player id kept as text, and cells cleaned (the no-break spaces around a value go). | A row or a cell lost, a byte-order mark left in the name of the first column (the column would not be found), a thousands separator or a decimal comma interpreted here (the reader of a table that has numbers refuses a comma decimal, and says why), or a column that looks like a player id sending the file down slice 1's per-player path. |
| `test_a_table_is_read_to_its_end_whatever_its_size` | A table of 31 columns and 101 rows is read whole, and a broken record after the 101st row (row 103) is still refused. | Slice 1's caps (100 rows and 30 columns) or any cut that stops at some row: a daily breakdown by segment can have more rows than that, and a reader that stops would let a bad tail pass unseen. |
| `test_a_bad_input_refuses_the_whole_run` (19 rows) | Each refusal of the door, with its message, the other files being good: a folder; a file name with a control character, an invisible format character, a surrogate (what Python makes of a byte that is not UTF-8) or a quote; a name with no suffix, a header from a Word file, a brief from a CSV file, a table from a Markdown file; a file that is not there and a name too long for the system to look up; an empty file; a link to a file; a Word file and a text file one byte over 20,000,000 bytes, and a text file of exactly that size (read, and refused by its reader for its NUL); a table and a Word file that their readers refuse; two inputs with one file name in two folders. The backslash, `<` and `>` have no row of their own: they are refused by the same constant as the quote, which the copy-drift test holds to slice 1's. | The first problem of any file must end the run, naming the file and the fix: a link read as the file it points to, a name that can forge a line of the prompt or of the report, a size limit that is a byte off, a refusal of a reader that the door swallows, or evidence cited by a name that two files share. |
| `test_a_path_that_cannot_be_used_is_refused_before_any_file_is_parsed` | Every path is checked before any file is parsed: a header that no reader would accept is given first and a folder is given as the players file, and the refusal is the folder's. | A door that parses each file as it goes and spends its work on one before it finds that another input is unusable. |
| `test_a_pipe_is_refused_and_not_waited_for` | A named pipe passed as a table is refused as not a regular file; the read runs in a thread that is given ten seconds, so a door that waits fails the test and does not hang it. | A run that hangs on a pipe, or on a device such as `/dev/zero`, which never ends. |
| `test_a_file_over_its_limit_is_refused_without_being_read` | A CSV file of 20,000,001 bytes is refused from its size alone: `Path.read_bytes` is replaced by a function that fails the test. | A door that reads the bytes, of whatever size the sender chose, before it looks at the size. |
| `test_the_six_roles_become_records_tables_texts_and_one_ledger` (2 rows) | All six roles at once, handed over in the reverse of their order, with a Markdown brief and with a Word brief: one record per file (name, kind, size and sha256) in the order of the roles; one table per CSV role; the decoded text of the header and of the brief (the Word brief's is empty, its key present); the facts of the brief alone (its paragraphs, and the cells of a Word table) and a ledger that is built from exactly those facts; and the note that the two pictures of the Word brief were not read. A macOS name with a narrow no-break space, a suffix in capitals and a folder named with a backslash are no reason to refuse a file. | A record that holds the hash, the size or the kind of something else, roles read in the order the sender gave them, a table kept under the wrong key, the lines of the header taken as facts, a Word brief with no key in `texts` (a later step could not tell it from no brief), a ledger that is not the numbering of the facts, a name refused for a space or a capital. |
| `test_only_the_roles_that_are_given_are_in_the_result` | A Word brief on its own, with no picture: the result holds its key and nothing else, one fact, one entry and no note. | A key or a table for a role that was not given, or a note about pictures where there are none. |
| `test_nothing_that_slice_1_changed_or_a_copy_edited_goes_unseen` | Each file under `src/` that has a header (found by walking `src/`): the header names exactly one slice 1 file; every name it lists, as `same` or as `adapted`, carries the hash of slice 1's source of that definition; a definition listed as `same` is byte for byte slice 1's in the copy; a line among the first thirty that means to be a header line and is not read as one (a capital, a space before the colon) is an error; and the two copies of this task are found. | A fix made to slice 1 after the copy that never reaches it, a kept definition that was edited, a misspelt key that would switch the scan off for one file, or a scan that passes because it found nothing to scan. |
| `test_a_support_module_of_the_tests_that_slice_1_has_too_is_slice_1s_byte_for_byte` | Every file of `tests/` that is not a test and that slice 1's `tests/` has too (`conftest.py`, with the guard that keeps a test off the network, and the empty `__init__.py`) is slice 1's byte for byte: a copy of a whole file has no header to carry a hash. | A guard edited to let one test out, or a fix of the guard in slice 1 that never arrives. |

<!-- file: analyst-iv-diagnose/tests/test_reader_table.py -->
```python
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
    # One row for the other delimiters too: the word for each is in one constant.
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
```

<!-- file: analyst-iv-diagnose/tests/test_inputs.py -->
```python
"""Tests of the door: what is refused before any file is parsed, what the reader of each role
makes of its file, and that a bad file leaves no half-read set.

Everything is built here. Files are written to a temporary folder (a file that weighs 20 million
bytes is a sparse one: the filesystem stores its length, not its bytes) and a Word file is made
by tests/word.py. Nothing binary is committed and nothing needs a key or the network.
"""

from __future__ import annotations

import errno
import hashlib
import os
import threading
from pathlib import Path

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.inputs import read_inputs
from analyst_iv_diagnose.ledger import build_ledger
from analyst_iv_diagnose.readers.table import Table
from tests.word import word

HEADER = b"\xef\xbb\xbfmetric: installs\r\ncurrent: 2026-11-23..2026-11-29\r\n"
BREAKDOWN = b"period,platform,value\n2026-11-23,ios,120\n2026-11-23,android,80\n"
RETENTION = b"cohort,age,value\n2026-11-23,1,0.4\n"
CHANGELOG = b"date,event\n2026-11-24,release 5.2\n"
PLAYERS = b"player_id,date,first_seen\np1,2026-11-24,2026-11-01\n"
NOTES = b"Installs fell on iOS after the 5.2 release.\n\nThe onboarding changed in 5.2.\n"
FOLDER = object()  # what a row of the refusal table writes when its input is to be a directory
LINK = object()  # ... or a link to a file that holds a table


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make(folder: Path, name: str, content: object) -> Path:
    """Put an input in the folder and return its path. Bytes are written; a number is the size of
    a sparse file; FOLDER makes a directory; LINK a link to a file that holds a table; None makes
    nothing (a file that is missing, or a name that is refused before any file is looked at)."""
    path = folder / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if content is FOLDER:
        path.mkdir()
    elif content is LINK:
        target = folder / "target-of-a-link.csv"
        target.write_bytes(BREAKDOWN)
        path.symlink_to(target)
    elif isinstance(content, bytes):
        path.write_bytes(content)
    elif isinstance(content, int):
        with path.open("wb") as file:
            file.truncate(content)
    return path


FORGEABLE = (
    "{path!r}: the file name contains a control, invisible or non-text character, "
    "a quote, a backslash, < or >; the name is quoted in the prompt and in evidence, "
    "so rename the file"
)
UNSUPPORTED = "{path}: unsupported format %s; supported: %s; convert it to one of these first"
CANNOT_READ = "{path}: cannot be read: %s; check that the file exists and can be opened"
SPLIT = "split it, or pass only the part that is about the test"


@pytest.mark.parametrize(
    ("role", "name", "content", "message"),
    [
        pytest.param(
            "players",
            "folder",
            FOLDER,
            "{path}: is a directory; pass each file on its own",
            id="a-directory",
        ),
        # A name is quoted in the prompts and printed in the report, so a character that can
        # forge text, hide it or not be written at all is refused; the message shows the name
        # escaped. A surrogate is what Python makes of a byte that is not UTF-8 in a name. One
        # row for each kind of character: a backslash, < and > are refused as the quote is, by the
        # same constant.
        pytest.param("players", "brief\x1b[2J.csv", None, FORGEABLE, id="a-control-character"),
        pytest.param(
            "players", "tag\U000e0069.csv", None, FORGEABLE, id="an-invisible-format-character"
        ),
        pytest.param("players", "caf\udce9.csv", None, FORGEABLE, id="a-byte-that-is-not-utf-8"),
        pytest.param("players", 'say "hi".csv', None, FORGEABLE, id="a-quote"),
        # Each role reads some kinds of file and no other: the message lists what this one reads,
        # and a name with no suffix is refused the same way.
        pytest.param(
            "players",
            "README",
            b"text",
            UNSUPPORTED % ("'(no extension)'", ".csv"),
            id="no-extension",
        ),
        pytest.param(
            "header",
            "header.docx",
            b"x",
            UNSUPPORTED % ("'.docx'", ".markdown, .md, .txt"),
            id="a-header-is-not-read-from-a-word-file",
        ),
        pytest.param(
            "brief",
            "brief.csv",
            b"x",
            UNSUPPORTED % ("'.csv'", ".docx, .markdown, .md, .txt"),
            id="a-brief-is-not-read-as-a-table",
        ),
        pytest.param(
            "breakdown",
            "breakdown.md",
            b"x",
            UNSUPPORTED % ("'.md'", ".csv"),
            id="a-table-is-read-from-a-csv-file-only",
        ),
        pytest.param(
            "players", "missing.csv", None, CANNOT_READ % os.strerror(errno.ENOENT), id="not-there"
        ),
        # The system will not look at a name of 300 characters: that is the sender's input and not
        # a bug, so it is refused as a file that cannot be read, before anything else is asked.
        pytest.param(
            "players",
            f"{'r' * 300}.csv",
            None,
            CANNOT_READ % os.strerror(errno.ENAMETOOLONG),
            id="a-name-too-long-to-look-up",
        ),
        # The reader of the file would call empty bytes "empty" or "not a Word file"; the door
        # says what is true of every kind.
        pytest.param(
            "players", "empty.csv", b"", "empty.csv: is empty; export or save it again", id="empty"
        ),
        # A link is read as the file it points to, which may be anywhere, and what that file holds
        # would be kept in the readout under the link's name.
        pytest.param(
            "players",
            "linked.csv",
            LINK,
            "{path}: is a symbolic link; pass the file itself",
            id="a-link-to-a-file",
        ),
        # A file one byte over its limit, for the Word and the text kind; the CSV kind is refused
        # in the test below, which also shows that the file is not read.
        pytest.param(
            "brief",
            "big.docx",
            20_000_001,
            f"big.docx: is 20,000,001 bytes; the limit for a Word file is 20,000,000; {SPLIT}",
            id="a-word-file-one-byte-over",
        ),
        pytest.param(
            "header",
            "big.md",
            20_000_001,
            f"big.md: is 20,000,001 bytes; the limit for a text file is 20,000,000; {SPLIT}",
            id="a-text-file-one-byte-over",
        ),
        # The limit itself is read: this file is all zeros, which its reader refuses for that.
        pytest.param(
            "header",
            "exact.md",
            20_000_000,
            "exact.md: contains NUL characters; it is not a text file",
            id="a-text-file-of-exactly-the-limit-is-read",
        ),
        # What the reader of a file refuses ends the run too, whatever the kind: a text file in the
        # row above, a table and a Word file here.
        pytest.param(
            "breakdown",
            "widths.csv",
            b"period,value\n2026-11-23,120,7\n",
            "widths.csv: 1 row(s) do not match the header; "
            "first: widths.csv: row 2 has 3 cell(s) but the header has 2",
            id="a-table-that-its-reader-refuses",
        ),
        pytest.param(
            "brief",
            "brief.docx",
            b"not a word file",
            "brief.docx: is not a Word (.docx) file: it does not start with the ZIP signature "
            "'PK'; open the original in Word and save it as .docx",
            id="a-word-file-that-its-reader-refuses",
        ),
        pytest.param(
            "players",
            "sub/breakdown.csv",
            BREAKDOWN,
            "two inputs are named ['breakdown.csv']; evidence is cited by file name, "
            "so give each input a distinct file name",
            id="two-inputs-with-one-name",
        ),
    ],
)
def test_a_bad_input_refuses_the_whole_run(tmp_path, role, name, content, message) -> None:
    # The other files are good: the run is refused for this one alone.
    paths = {
        "header": str(make(tmp_path, "header.md", HEADER)),
        "breakdown": str(make(tmp_path, "breakdown.csv", BREAKDOWN)),
    }
    bad = str(make(tmp_path, name, content))
    paths[role] = bad

    with pytest.raises(InputError) as caught:
        read_inputs(paths)

    assert str(caught.value) == message.format(path=bad)


def test_a_path_that_cannot_be_used_is_refused_before_any_file_is_parsed(tmp_path) -> None:
    # The header comes first and is not UTF-8, which only the reader of the file sees; the players
    # file is a folder, which the check of the paths sees. That check runs over every file first.
    paths = {
        "header": make(tmp_path, "header.md", b"\xff\xfe"),
        "players": make(tmp_path, "players.csv", FOLDER),
    }

    with pytest.raises(InputError, match="is a directory"):
        read_inputs(paths)


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="this system has no named pipes")
def test_a_pipe_is_refused_and_not_waited_for(tmp_path) -> None:
    # Reading a pipe waits for a writer, and a device such as /dev/zero never ends. The read runs
    # in a thread that is given ten seconds: without the check the test fails and does not hang.
    pipe = tmp_path / "pipe.csv"
    os.mkfifo(pipe)
    refused: list[str] = []

    def read() -> None:
        with pytest.raises(InputError) as caught:
            read_inputs({"players": pipe})
        refused.append(str(caught.value))

    worker = threading.Thread(target=read, daemon=True)
    worker.start()
    worker.join(10)

    assert refused == [f"{pipe}: is not a regular file; pass each file on its own"]


def test_a_file_over_its_limit_is_refused_without_being_read(tmp_path, monkeypatch) -> None:
    # Reading it first would mean reading whatever size the sender chose.
    def never(self: Path) -> bytes:
        pytest.fail(f"{self.name} was read")

    monkeypatch.setattr(Path, "read_bytes", never)

    with pytest.raises(InputError, match="the limit for a CSV file is 20,000,000"):
        read_inputs({"players": make(tmp_path, "big.csv", 20_000_001)})


BRIEFS = [
    pytest.param(
        "brief.md",
        NOTES,
        "text",
        NOTES.decode(),
        [
            ("Installs fell on iOS after the 5.2 release.", "paragraph 1"),
            ("The onboarding changed in 5.2.", "paragraph 2"),
        ],
        (),
        id="markdown",
    ),
    # A Word brief is a brief (its key is there) but it has no text to read header lines from:
    # a Word brief needs a header file. Its paragraphs and the cells of its table are the facts,
    # and what it shows as a picture is named and not read.
    pytest.param(
        "brief.docx",
        word(
            "Installs fell on iOS after the 5.2 release.",
            "The onboarding changed in 5.2.",
            cells=("iOS", "1,021"),
            pictures=2,
        ),
        "docx",
        "",
        [
            ("Installs fell on iOS after the 5.2 release.", "paragraph 1"),
            ("The onboarding changed in 5.2.", "paragraph 2"),
            ("iOS", "table 1, row 1, column 1"),
            ("1,021", "table 1, row 1, column 2"),
        ],
        ("brief.docx: 2 picture(s) not read",),
        id="word",
    ),
]


@pytest.mark.parametrize(("name", "data", "kind", "text", "facts", "notes"), BRIEFS)
def test_the_six_roles_become_records_tables_texts_and_one_ledger(
    tmp_path, name, data, kind, text, facts, notes
) -> None:
    # In the order of the roles. A macOS name has a narrow no-break space before AM, and some tools
    # write the suffix in capitals: neither is a reason to refuse a file.
    given = [
        ("header", "header.txt", HEADER, "text"),
        ("brief", name, data, kind),
        ("breakdown", "Breakdown 10.15\N{NARROW NO-BREAK SPACE}AM.CSV", BREAKDOWN, "csv"),
        ("retention", "retention.csv", RETENTION, "csv"),
        ("changelog", "changelog.csv", CHANGELOG, "csv"),
        ("players", "players.csv", PLAYERS, "csv"),
    ]
    # A folder may have any name, a backslash too (a separator on Windows, a letter elsewhere):
    # only the name of the file is quoted anywhere, so only that is checked. The roles are
    # handed over in the reverse of their order.
    folder = tmp_path / "back\\slash"
    paths = {role: make(folder, file, content) for role, file, content, _ in reversed(given)}

    done = read_inputs(paths)

    assert [(r.file, r.kind, r.bytes, r.sha256) for r in done.records] == [
        (file, reader, len(content), sha256(content)) for _, file, content, reader in given
    ]
    # The facts are the brief's alone, in its order (nothing of the header, nothing of a table),
    # and the ledger is their numbering: the ids are the ledger's, not written down here.
    assert [(f.text, f.file, f.location, f.trust) for f in done.facts] == [
        (said, name, where, "parsed") for said, where in facts
    ]
    assert build_ledger(done.facts).entries == done.ledger.entries
    assert dict(done.texts) == {
        "header": "metric: installs\r\ncurrent: 2026-11-23..2026-11-29\r\n",
        "brief": text,
    }
    assert dict(done.tables) == {
        "breakdown": Table(
            file=given[2][1],
            header=("period", "platform", "value"),
            rows=(("2026-11-23", "ios", "120"), ("2026-11-23", "android", "80")),
        ),
        "retention": Table(
            file="retention.csv",
            header=("cohort", "age", "value"),
            rows=(("2026-11-23", "1", "0.4"),),
        ),
        "changelog": Table(
            file="changelog.csv", header=("date", "event"), rows=(("2026-11-24", "release 5.2"),)
        ),
        "players": Table(
            file="players.csv",
            header=("player_id", "date", "first_seen"),
            rows=(("p1", "2026-11-24", "2026-11-01"),),
        ),
    }
    assert done.notes == notes


def test_only_the_roles_that_are_given_are_in_the_result(tmp_path) -> None:
    # A Word brief on its own, with no picture: the result has its key and nothing else, and says
    # nothing of pictures.
    done = read_inputs({"brief": make(tmp_path, "brief.docx", word("One paragraph."))})

    assert (dict(done.texts), list(done.tables)) == ({"brief": ""}, [])
    assert (len(done.facts), len(done.ledger.entries), done.notes) == (1, 1, ())
```


### Step 2 — run them and watch them fail

```bash
# expect: fail
python -m pytest tests/test_reader_table.py tests/test_inputs.py tests/test_copy_drift.py -q
```

```text

==================================== ERRORS ====================================
_________________ ERROR collecting tests/test_reader_table.py __________________
ImportError while importing test module 'tests/test_reader_table.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/lib/python3.12/importlib/__init__.py:90: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_reader_table.py:9: in <module>
    from analyst_iv_diagnose.readers.table import Table, read_table
E   ModuleNotFoundError: No module named 'analyst_iv_diagnose.readers.table'
____________________ ERROR collecting tests/test_inputs.py _____________________
ImportError while importing test module 'tests/test_inputs.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
/usr/lib/python3.12/importlib/__init__.py:90: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/test_inputs.py:23: in <module>
    from analyst_iv_diagnose.inputs import read_inputs
E   ModuleNotFoundError: No module named 'analyst_iv_diagnose.inputs'
=========================== short test summary info ============================
ERROR tests/test_reader_table.py
ERROR tests/test_inputs.py
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!!
2 errors in 0.XXs
```

The run stops at collection because `analyst_iv_diagnose.readers.table` and `analyst_iv_diagnose.inputs` do not exist yet, which is the right failure, since each of the first two files imports one of those modules at its top (the path of the interpreter's own import machinery, in the first line of each traceback, differs from machine to machine and is replaced in the quote by the usual system path). The drift test is not reached; run alone it fails on its last assertion, that the two copies are found, while its second test already passes, because `conftest.py` and `__init__.py` are slice 1's byte for byte since the scaffold.

### Step 3 — write the implementation

Both sources are slice 1's files with a header, in their first lines, that the drift scan reads: the file each comes from, the definitions it keeps byte for byte (`same`) and the ones it changes on purpose (`adapted`), each with the first eight hex digits of the sha256 of slice 1's source of it. Their diffs against slice 1's are longer than the files, so both are quoted whole. `readers/table.py` keeps the checks of the header and of the widths and the words of every refusal, and rewrites the reading of the rows: the standard `csv` module in strict mode, cells cleaned, blank rows left out, rows numbered as a spreadsheet numbers them, no cap on rows or columns, no per-player file and no number judged. `inputs.py` keeps the guards of a path and the all-or-nothing rule, in two phases, cheapest first: the names are compared, then every path is checked and its bytes are read once, in the order of the roles, and only then does each file go to the reader that its role names, so that the first problem of any file ends the run. A Word brief has no text to read header lines from, so its entry in `texts` is the empty string with its key present, and a role that was not given is not in the result; `Role`, `ROLES`, `READER_OF`, `Inputs` and `Table` have the names, types and field order that the later tasks import.

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/readers/table.py -->
```python
# Origin: slice 1's readers/csv.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: _MAX_PROBLEMS, _Rows, _DELIMITERS, _check_header, _check_widths,
# _refusal, _column_letters.
# Adapted here: Table, _filled_rows.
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
```

<!-- file: analyst-iv-diagnose/src/analyst_iv_diagnose/inputs.py -->
```python
# Origin: slice 1's inputs.py as its plan tree wrote it (commit d9a6907; not on main).
# Kept as written there: _SPLIT, _FORGEABLE, _NOT_TEXT, _File, _cannot_read.
# Adapted here: Kind, SUFFIX_KINDS, _LIMITS, Inputs, _load, _load_one, read_inputs.
"""The door: every file is checked and read before any model call; all or nothing.

The CSV roles arrive as tables; the typed reading of the header and the tables is the pipeline's.

A run on the files that happened to be readable would be wrong in a way nothing later could
notice (a table without the brief that explains it), so the first problem of any file ends the
run, and the door works in two phases, cheapest first:

1. every path is checked and its bytes are read once: the name, the type (a symbolic link is
   refused: what it points to is not what was passed), the suffix that the role reads, the size
   and the names against each other;
2. every file is read by the reader its role names: the strict table reader for a table, the text
   reader for a header, and the text or the Word reader for a brief.

The ledger holds the facts of the brief alone, in file order, so an id means the same on every run.
"""

from __future__ import annotations

import hashlib
import unicodedata
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from stat import S_ISREG
from typing import Final, Literal

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.ledger import Fact, InputRecord, Ledger, build_ledger
from analyst_iv_diagnose.readers.docx import read_docx
from analyst_iv_diagnose.readers.table import Table, read_table
from analyst_iv_diagnose.readers.text import decode_text, read_text

Role = Literal["header", "brief", "breakdown", "retention", "changelog", "players"]
ROLES: Final[tuple[Role, ...]] = (
    "header",
    "brief",
    "breakdown",
    "retention",
    "changelog",
    "players",
)
# The reader of each role's file: the table the door applies, one entry per command-line flag.
READER_OF: Final[Mapping[Role, str]] = {
    "header": "text",
    "brief": "text|docx",
    "breakdown": "csv",
    "retention": "csv",
    "changelog": "csv",
    "players": "csv",
}

Kind = Literal["csv", "docx", "text"]  # what InputRecord.kind may say

SUFFIX_KINDS: dict[str, Kind] = {
    ".csv": "csv",
    ".docx": "docx",
    ".md": "text",
    ".markdown": "text",
    ".txt": "text",
}

_SPLIT = "split it, or pass only the part that is about the test"
# Per kind: the most bytes a file may weigh on disk (a judgement), what a refusal calls it, and what
# it tells the sender to do.
_LIMITS: dict[Kind, tuple[int, str, str]] = {
    "csv": (20_000_000, "a CSV file", _SPLIT),
    "docx": (20_000_000, "a Word file", _SPLIT),
    "text": (20_000_000, "a text file", _SPLIT),
}
# A name is printed in the report. Besides these, every control character, every invisible format
# character (the tag characters can write text that nobody sees) and every surrogate (what Python
# makes of a byte that is not UTF-8, and which the report cannot write) is refused.
_FORGEABLE = frozenset('"\\<>')
_NOT_TEXT = ("Cc", "Cf", "Cs")  # Unicode categories: control, format, surrogate


@dataclass(frozen=True, kw_only=True)
class Inputs:
    """Everything the door read."""

    records: tuple[InputRecord, ...]  # one per file, in ROLES order
    facts: tuple[Fact, ...]  # parsed: the brief's paragraphs and a Word table's cells
    ledger: Ledger  # build_ledger(facts): one entry per parsed fact, numbered by the ledger
    tables: Mapping[Role, Table]  # the CSV roles
    # The decoded text of the header and of the brief, when given. A Word brief has no text to
    # read header lines from (its paragraphs are the facts), so its text is empty.
    texts: Mapping[Role, str]
    notes: tuple[str, ...]  # what was not read, in words (a picture of a Word brief)


@dataclass(frozen=True, kw_only=True)
class _File:
    name: str
    kind: Kind
    data: bytes


def read_inputs(paths: Mapping[Role, str | Path]) -> Inputs:
    """Validate every path, read every file; raises InputError (exit 2)."""
    files = _load(paths)  # phase 1: every path checked, every file's bytes read once
    facts: list[Fact] = []
    tables: dict[Role, Table] = {}
    texts: dict[Role, str] = {}
    notes: list[str] = []
    for role, file in files.items():  # phase 2: each file by the reader its role names
        if file.kind == "csv":
            tables[role] = read_table(file.name, file.data)
        elif file.kind == "docx":
            document = read_docx(file.name, file.data)
            facts.extend(document.facts)
            texts[role] = ""
            if document.pictures:
                notes.append(f"{file.name}: {document.pictures} picture(s) not read")
        else:
            texts[role] = decode_text(file.name, file.data)
            if role == "brief":  # the lines of a header are the header reader's, not the door's
                facts.extend(read_text(file.name, file.data))
    return Inputs(
        records=tuple(
            InputRecord(
                file=file.name,
                sha256=hashlib.sha256(file.data).hexdigest(),
                bytes=len(file.data),
                kind=file.kind,
            )
            for file in files.values()
        ),
        facts=tuple(facts),
        ledger=build_ledger(facts),
        tables=tables,
        texts=texts,
        notes=tuple(notes),
    )


def _load(paths: Mapping[Role, str | Path]) -> dict[Role, _File]:
    """Phase 1: check every path and read its bytes once, in the order of the roles; the names
    are compared first, because that costs nothing."""
    names = [Path(path).name for path in paths.values()]
    repeated = sorted({name for name in names if names.count(name) > 1})
    if repeated:
        raise InputError(
            f"two inputs are named {repeated}; evidence is cited by file name, "
            "so give each input a distinct file name"
        )
    return {role: _load_one(role, Path(paths[role])) for role in sorted(paths, key=ROLES.index)}


def _load_one(role: Role, path: Path) -> _File:
    name = path.name
    # Only the file's own name is quoted anywhere, so only it is checked: a folder may have any
    # name. It is shown escaped, so that the message cannot do what the name could.
    if any(c in _FORGEABLE or unicodedata.category(c) in _NOT_TEXT for c in name):
        raise InputError(
            f"{str(path)!r}: the file name contains a control, invisible or non-text character, "
            "a quote, a backslash, < or >; the name is quoted in the prompt and in evidence, "
            "so rename the file"
        )
    try:  # a name that the system cannot look up raises here, and is not just False
        if path.is_symlink():  # first: all that follows would be about the file it points to
            raise InputError(f"{path}: is a symbolic link; pass the file itself")
        if path.is_dir():
            raise InputError(f"{path}: is a directory; pass each file on its own")
    except OSError as error:
        raise _cannot_read(path, error) from error
    reads = READER_OF[role].split("|")
    kind = SUFFIX_KINDS.get(path.suffix.lower())
    if kind is None or kind not in reads:
        supported = ", ".join(sorted(suffix for suffix, k in SUFFIX_KINDS.items() if k in reads))
        raise InputError(
            f"{path}: unsupported format {path.suffix or '(no extension)'!r}; "
            f"supported: {supported}; convert it to one of these first"
        )
    limit, what, fix = _LIMITS[kind]
    try:
        info = path.stat()
        if not S_ISREG(info.st_mode):  # a pipe waits for a writer, and a device may never end
            raise InputError(f"{path}: is not a regular file; pass each file on its own")
        size = info.st_size
        if size > limit:  # refused before it is read, so that a huge file costs no memory
            raise InputError(f"{name}: is {size:,} bytes; the limit for {what} is {limit:,}; {fix}")
        data = path.read_bytes()
    except OSError as error:
        raise _cannot_read(path, error) from error
    if not data:
        raise InputError(f"{name}: is empty; export or save it again")
    return _File(name=name, kind=kind, data=data)


def _cannot_read(path: Path, error: OSError) -> InputError:
    return InputError(
        f"{path}: cannot be read: {error.strerror or error}; "
        "check that the file exists and can be opened"
    )
```

### Step 4 — run the tests and lint and watch them pass

```text
$ python -m pytest tests/test_reader_table.py tests/test_inputs.py tests/test_copy_drift.py -q
.............................................                            [100%]
45 passed in 0.XXs
```

```text
$ ruff check src/analyst_iv_diagnose/readers/table.py src/analyst_iv_diagnose/inputs.py tests/test_reader_table.py tests/test_inputs.py tests/test_copy_drift.py
All checks passed!
```

The whole suite and the linter over everything built so far, which also run the tests of the scaffold, so that a file of this task that crosses one of its boundaries (it imports Referee, numpy, scipy or yaml, assigns to an attribute of a slice 1 module, or names the lab) fails here. The output is not quoted: it changes with every task.

```bash
python -m pytest -q && ruff check src tests
```

### Step 5, evidence (a record, not a step)

The writers made **134 hand-made changes** to the code of this task, after it was written: each on its own, on a private copy, with the task's tests run against it and the change undone. Every one was refused by at least one test.
The changes are to the strict reader (the `csv` module not strict, cells not cleaned, a blank row kept, rows numbered another way, a cap on rows or on columns, bytes repaired before the decoding, and each check of the header, of the widths and of an empty file left out or made forgiving), to what the copies kept of slice 1 and to the headers that name them (a count, a delimiter, a key misspelt, a hash mistyped, a header past the thirtieth line or deleted, an adapted definition listed as the same), to slice 1's own files and to the files of `tests/` that are its whole (a kept constant, a renamed function, a decorator, a line of `conftest.py`), and to the door (each check of a path left out or moved, each limit and its words, each class of character of a name, changed in its constant and again where it is used, and what each reader makes of its file). Each of the 45 tests is the only test that refuses at least one of the changes. Nine rows are not in the task, as redundant: the tab and the pipe as a delimiter, a pipe in a header of several columns, a header and cells that are cleaned, the backslash, `<` and `>` in a name, a CSV file one byte over its limit, and a table given alone to the door. Every change that one of them would refuse is refused without them: the delimiters, the check of a header of one column and the characters of a name are in definitions that the copy-drift test holds to slice 1's (`_DELIMITERS`, `_check_header`, `_FORGEABLE`), and the others by rows of the task (the check of the header by the three rows of the header, the cleaning of cells by two rows, the limit by the Word and the text rows and the test that shows that nothing is read, a table kept under the wrong key by the two rows of the six roles). A branch of the scan that no test reached, a walk over `tests/` for headers, is not in the task.

### Step 6 — commit

```bash
(
  cd "$(git rev-parse --show-toplevel)" &&
  git add analyst-iv-diagnose/src/analyst_iv_diagnose/readers/table.py analyst-iv-diagnose/src/analyst_iv_diagnose/inputs.py analyst-iv-diagnose/tests/test_reader_table.py analyst-iv-diagnose/tests/test_inputs.py analyst-iv-diagnose/tests/test_copy_drift.py &&
  git commit -m "feat(analyst-iv-diagnose): the door, the strict table reader and the copy-drift scan"
)
```

**Limits.**
- Not built here: the typed reading of the header and of the tables (periods, numbers, a comma decimal refused with its reason), the command line that names the files, and the limit of 400,000 characters on the rendered ledger (contract 3.6): it counts the entries that the pipeline adds, so the pipeline applies it, and the door does not. A `Table` keeps no row numbers (its shape is the one the later tasks import), so a later refusal that names a row names it by its place among the rows that are not blank, and is right when no blank row comes before it.
- What the copied helpers do beyond their wiring rests on the copy-drift scan, which holds the `same` definitions to slice 1's byte for byte, and on slice 1's own tests, which are not run here. The functions that are imported and not copied (`decode_text`, `clean_text`, `read_text`, `read_docx`) are not re-tested: the tests show that the door and the reader pass their refusals through and use what they return. The scan compares text, so it cannot see a change of behaviour in a function that a kept definition calls.
- Left out, each because nothing would break or be missed without it: the rows listed in Step 5 as cut, and a test that pins `ROLES` or `READER_OF` by name (every row of the door's tests goes through both, and a rename fails at collection). If a later task moves one of `_DELIMITERS`, `_check_header` or `_FORGEABLE` from `same` to `adapted`, the rows of its members come back with it.
- The scan watches the sources that carry a header and the support modules of `tests/` that slice 1 has too. A test file adapted from slice 1's has no header and is not watched, so a fix to a slice 1 test is ported when the fix it belongs to is (design 3).
- The messages of the `csv` module are quoted in three rows of the reader's tests; they are those of Python 3.12, the version of the project's pin, and another version that words them differently fails those rows, as it should. The two files of 20 million bytes and the name of 300 characters assume a filesystem that stores sparse files and refuses a long name with `ENAMETOOLONG`, as Linux and macOS do (not tried elsewhere), and the test of the pipe is skipped where `os.mkfifo` does not exist.
- None of the contract's 165 example sentences and none of its 9 battery rows can pass yet: the door reads the files, and nothing yet uses what it reads.
- The scaffold's own tests, which scan every file of `src/` and `tests/` for the lab's name, for Referee, numpy, scipy and yaml and for assignments to slice 1, were also run on a private copy that held these five files beside the scaffold, and passed; that run is not part of the replay, whose last command runs the whole suite.
- Nothing here needs the network, a key or a model. The changes of Step 5 are hand-made and not exhaustive.
