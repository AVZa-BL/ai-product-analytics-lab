"""Tests of the door: what is refused before any file is parsed, what the reader of each role
makes of its file, and that a bad file leaves no half-read set.

Everything is built here. Files are written to a temporary folder (a file that weighs 20 million
bytes is a sparse one: the filesystem stores its length, not its bytes) and a Word file is made
with python-docx. Nothing binary is committed and nothing needs a key or the network.
"""

from __future__ import annotations

import errno
import hashlib
import io
import os
import threading
from pathlib import Path

import pytest
from docx import Document

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.inputs import read_inputs
from analyst_iv_diagnose.ledger import build_ledger
from analyst_iv_diagnose.readers.table import Table

# A 1 x 1 pixel PNG: what a Word brief shows as a picture.
PICTURE = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010802000000907753de0000000c49444154789c63f8"
    "ffff3f0005fe02fe0def46b80000000049454e44ae426082"
)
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


def word(*paragraphs: str, cells: tuple[str, ...] = (), pictures: int = 0) -> bytes:
    """A Word file: the paragraphs, then a table of one row of these cells, then the pictures."""
    document = Document()
    for text in paragraphs:
        document.add_paragraph(text)
    if cells:
        row = document.add_table(rows=1, cols=len(cells)).rows[0]
        for cell, text in zip(row.cells, cells, strict=True):
            cell.text = text
    for _ in range(pictures):
        document.add_picture(io.BytesIO(PICTURE))
    saved = io.BytesIO()
    document.save(saved)
    return saved.getvalue()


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
        # same constant, which the copy-drift test holds to slice 1's.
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
