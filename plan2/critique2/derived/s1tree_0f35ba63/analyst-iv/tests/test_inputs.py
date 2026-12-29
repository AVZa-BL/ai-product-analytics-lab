"""Tests of the inputs door: what is refused before the model is asked anything, how a mixed set of
inputs becomes one numbered ledger, and that a picture the model cannot be asked about stops the
read and leaves no half-read set.

Everything is built here. Files are written to a temporary folder (a file that weighs 20 million
bytes is a sparse one: the filesystem stores its length, not its bytes), a Word file comes from
tests/docx_builder and a picture from tests/png_builder. The model is a replay of hand-written
answers, or a stand-in that fails the test if it is asked. Nothing binary is committed and nothing
needs a key or the network.
"""

from __future__ import annotations

import errno
import hashlib
import json
import os
import threading
from pathlib import Path
from typing import Any

import pytest

from analyst_iv.errors import InputError
from analyst_iv.inputs import read_inputs
from analyst_iv.ledger import build_ledger
from analyst_iv.proposers import (
    Feedback,
    ProposerError,
    ProposerResponse,
    ReplayCall,
    ReplayProposer,
    Request,
)
from analyst_iv.readers.docx import _clean as docx_clean
from analyst_iv.readers.text import clean_text, read_text
from analyst_iv.repair import Attempt
from tests.docx_builder import docx_bytes
from tests.png_builder import png

IMAGE = png(640, 480)
FIGURES = {
    "figures": [
        {"label": "Conversion rate (control)", "text": "4.60%", "region": "top-right card"},
        {"label": "Orders (control)", "text": "1,021", "region": "second card"},
    ],
    "unreadable": [],
}
TABLE = b"arm,units,successes\ncontrol,1000,100\nvariant,1000,120\n"
FOLDER = object()  # what a row of the refusal table writes when its input is to be a directory
LINK = object()  # ... or a link to a file that holds a table


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def replay(*pictures: tuple[bytes, dict[str, Any]]) -> ReplayProposer:
    """A replay with one hand-written answer for each picture, tied to the picture's bytes."""
    calls = [
        ReplayCall(task="image", text=json.dumps(answer), image_sha256=sha256(data))
        for data, answer in pictures
    ]
    return ReplayProposer(calls)


class NotAsked:
    """A stand-in for the model on a run that cannot succeed: being asked fails the test."""

    def propose(self, request: Request, feedback: Feedback | None) -> ProposerResponse:
        raise AssertionError("the model was asked on a run that was bound to be refused")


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
        target.write_bytes(TABLE)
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
SUPPORTED = ".csv, .docx, .gif, .jpeg, .jpg, .markdown, .md, .png, .txt, .webp"
UNSUPPORTED = (
    "{path}: unsupported format %s; supported: " + SUPPORTED + "; convert it to one of these first"
)


@pytest.mark.parametrize(
    ("name", "content", "message"),
    [
        pytest.param(
            "folder", FOLDER, "{path}: is a directory; pass each file on its own", id="a-directory"
        ),
        # A name is quoted in the prompts and printed in the report, so a character that can
        # forge text, hide it or not be written at all is refused; the message shows the name
        # escaped. A surrogate is what Python makes of a byte that is not UTF-8 in a name.
        pytest.param("brief\x1b[2J.md", None, FORGEABLE, id="a-control-character"),
        pytest.param("tag\U000e0069.md", None, FORGEABLE, id="an-invisible-format-character"),
        pytest.param("caf\udce9.md", None, FORGEABLE, id="a-byte-that-is-not-utf-8"),
        pytest.param('say "hi".md', None, FORGEABLE, id="a-quote"),
        pytest.param("back\\slash.md", None, FORGEABLE, id="a-backslash"),
        pytest.param("a<b.md", None, FORGEABLE, id="a-less-than-sign"),
        pytest.param("a>b.md", None, FORGEABLE, id="a-greater-than-sign"),
        # A name with no suffix. The message lists the suffixes that are read, and JSON's is not
        # among them (JSON is not read on purpose), so this row guards both.
        pytest.param("README", b"text", UNSUPPORTED % "'(no extension)'", id="no-extension"),
        pytest.param(
            "missing.csv",
            None,
            "{path}: cannot be read: "
            + os.strerror(errno.ENOENT)
            + "; check that the file exists and can be opened",
            id="not-there",
        ),
        # The Word reader would call empty bytes "not a Word file"; the door says what is true.
        pytest.param(
            "empty.docx", b"", "empty.docx: is empty; export or save it again", id="empty"
        ),
        # A link is read as the file it points to, which may be anywhere, and what that file holds
        # would be sent to the model and kept in the readout under the link's name.
        pytest.param(
            "linked.csv",
            LINK,
            "{path}: is a symbolic link; pass the file itself",
            id="a-link-to-a-file",
        ),
        pytest.param(
            "big.csv",
            20_000_001,
            "big.csv: is 20,000,001 bytes; the limit for a CSV file is 20,000,000; "
            "split it, or pass only the part that is about the test",
            id="a-csv-file-one-byte-over",
        ),
        pytest.param(
            "big.docx",
            20_000_001,
            "big.docx: is 20,000,001 bytes; the limit for a Word file is 20,000,000; "
            "split it, or pass only the part that is about the test",
            id="a-word-file-one-byte-over",
        ),
        pytest.param(
            "big.md",
            20_000_001,
            "big.md: is 20,000,001 bytes; the limit for a text file is 20,000,000; "
            "split it, or pass only the part that is about the test",
            id="a-text-file-one-byte-over",
        ),
        pytest.param(
            "big.png",
            7_500_001,
            "big.png: is 7,500,001 bytes; the limit for an image is 7,500,000; "
            "save it at a smaller size or as a JPEG and try again",
            id="an-image-one-byte-over",
        ),
        # The limit itself is read: this file is all zeros, which its reader refuses for that.
        pytest.param(
            "exact.md",
            20_000_000,
            "exact.md: contains NUL characters; it is not a text file",
            id="a-text-file-of-exactly-the-limit-is-read",
        ),
        pytest.param(
            "sub/results.csv",
            TABLE,
            "two inputs are named ['results.csv']; evidence is cited by file name, "
            "so give each input a distinct file name",
            id="two-inputs-with-one-name",
        ),
        pytest.param(
            "shot.png",
            b"<html></html>",
            "shot.png: does not look like a PNG image (its first bytes are 3c68746d6c3e3c2f); "
            "save the screenshot as an image file and try again",
            id="a-picture-that-is-not-one",
        ),
        # What a reader refuses comes before any picture is read, whichever reader it is: this
        # table, the text of the file of exactly the limit (above) and a Word file (next).
        pytest.param(
            "broken.csv",
            b"\xff\xfe",
            "broken.csv: not valid UTF-8 (at byte offset 0); re-save it as UTF-8",
            id="a-table-its-reader-refuses",
        ),
        pytest.param(
            "notes.docx",
            b"just text",
            "notes.docx: is not a Word (.docx) file: it does not start with the ZIP signature "
            "'PK'; open the original in Word and save it as .docx",
            id="a-word-file-its-reader-refuses",
        ),
    ],
)
def test_a_bad_input_refuses_the_whole_run_before_the_model_is_asked(
    tmp_path, name, content, message
) -> None:
    # The good picture comes first: a door that asked the model as it went would ask about it
    # before it met the bad input. The spreadsheet in between is read and is fine.
    inputs = [
        make(tmp_path, "good.png", IMAGE),
        make(tmp_path, "results.csv", TABLE),
        str(make(tmp_path, name, content)),
    ]

    with pytest.raises(InputError) as caught:
        read_inputs(inputs, NotAsked())

    assert str(caught.value) == message.format(path=inputs[-1])


def evidence_of(characters: int) -> bytes:
    """A text file of one paragraph whose line in the ledger is this many characters long."""
    line = len(build_ledger(read_text("big.md", b"a")).render())
    return b"a" * (characters - line + 1)


SPLIT = "split it, or pass only the part that is about the test"
EVERY_IMAGE_IS_PAID = (
    "every image is a paid read, so pass only the ones that show the test's results"
)


def paragraphs(count: int) -> bytes:
    return "\n\n".join(["a"] * count).encode()


@pytest.mark.parametrize(
    ("files", "message"),
    [
        # One reader stops at the fact that is one too many; the door adds up what all of them made.
        pytest.param(
            {"many.md": paragraphs(3_001)},
            f"many.md: holds more than 3,000 facts; the limit is 3,000; {SPLIT}",
            id="one-fact-too-many-in-a-file",
        ),
        pytest.param(
            {"first.md": paragraphs(1_500), "second.md": paragraphs(1_501)},
            f"the inputs hold 3,001 facts; the limit is 3,000; {SPLIT}",
            id="one-fact-too-many-in-all",
        ),
        pytest.param(
            {"big.md": evidence_of(400_001)},
            f"the inputs add up to 400,001 characters for the model to read; the limit is 400,000;"
            f" {SPLIT}",
            id="one-character-too-many",
        ),
    ],
)
def test_more_evidence_than_a_model_can_be_asked_about_is_refused_before_a_picture_is_read(
    tmp_path, files, message
) -> None:
    # What is sent grows with what was read: a file of a few hundred kilobytes can make a prompt
    # that no model takes, and the picture, read last, would have been paid for first.
    inputs = [
        make(tmp_path, "good.png", IMAGE),
        *(make(tmp_path, name, content) for name, content in files.items()),
    ]

    with pytest.raises(InputError) as caught:
        read_inputs(inputs, NotAsked())

    assert str(caught.value) == message


def per_player(cell: str, rows: int = 6, in_rows: range = range(5)) -> bytes:
    """A per-player file of this many rows whose last column holds `cell` in the rows given."""
    body = "".join(f"u{n},control,{cell if n in in_rows else 'x'}\n" for n in range(rows))
    return f"player_id,arm,notes\n{body}".encode()


WIDE = ",".join(["player_id", *[f"column_{n}" for n in range(1, 50_001)]])


@pytest.mark.parametrize(
    ("name", "content", "size"),
    [
        # The summary fact names no more than a hundred columns, and the model is shown every one.
        pytest.param(
            "wide.csv",
            f"{WIDE}\nu1,{','.join(['1'] * 50_000)}\n".encode(),
            1_040_117,
            id="50000-columns",
        ),
        # The first five rows go to the model beside the header. It is shown every character as a
        # JSON text writes it: an e with an acute accent takes six, so the 350,000 characters of
        # these cells are 2.1 million in the request.
        pytest.param("players.csv", per_player("\u00e9" * 70_000), 2_100_295, id="accented-cells"),
        pytest.param("players.csv", per_player("z" * 100_000), 500_295, id="plain-cells"),
    ],
)
def test_the_columns_and_first_rows_of_a_per_player_file_are_counted_as_the_model_is_shown_them(
    tmp_path, name, content, size
) -> None:
    inputs = [make(tmp_path, "good.png", IMAGE), make(tmp_path, name, content)]

    with pytest.raises(InputError) as caught:
        read_inputs(inputs, NotAsked())

    assert str(caught.value) == (
        f"the inputs add up to {size:,} characters for the model to read; the limit is 400,000;"
        f" {SPLIT}"
    )


def test_more_pictures_than_ten_are_refused_before_any_is_read(tmp_path) -> None:
    inputs = [make(tmp_path, f"shot{n}.png", IMAGE) for n in range(11)]

    with pytest.raises(InputError) as caught:
        read_inputs(inputs, NotAsked())

    assert str(caught.value) == f"11 images were given; the limit is 10; {EVERY_IMAGE_IS_PAID}"


@pytest.mark.parametrize(
    ("name", "content", "facts", "pictures"),
    [
        pytest.param("many.md", "\n\n".join(["a"] * 3_000).encode(), 3_000, 0, id="3000-facts"),
        pytest.param("big.md", evidence_of(400_000), 1, 0, id="400000-characters"),
        pytest.param("shot.png", IMAGE, 20, 10, id="ten-pictures"),
        # Only the first five rows of a per-player file are shown to the model: a cell in the
        # eighth is not in the request, and no reason to refuse the run.
        pytest.param(
            "players.csv",
            per_player("z" * 130_000, rows=8, in_rows=range(7, 8)),
            1,
            0,
            id="a-big-cell-after-the-first-five-rows",
        ),
    ],
)
def test_the_caps_on_the_evidence_are_inclusive(tmp_path, name, content, facts, pictures) -> None:
    inputs = [make(tmp_path, name, content)]
    if pictures:  # the same picture under ten names: ten reads, each a paid call
        inputs = [make(tmp_path, f"shot{n}.png", IMAGE) for n in range(pictures)]

    done = read_inputs(inputs, replay(*[(IMAGE, FIGURES)] * pictures))

    assert len(done.facts) == facts


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="this system has no named pipes")
def test_a_pipe_is_refused_and_not_waited_for(tmp_path) -> None:
    # Reading a pipe waits for a writer, and a device such as /dev/zero never ends. The read runs
    # in a thread that is given ten seconds: without the check the test fails and does not hang.
    pipe = tmp_path / "pipe.csv"
    os.mkfifo(pipe)
    refused: list[str] = []

    def read() -> None:
        with pytest.raises(InputError) as caught:
            read_inputs([pipe], NotAsked())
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

    with pytest.raises(InputError, match="the limit for an image is 7,500,000"):
        read_inputs([make(tmp_path, "big.png", 7_500_001)], NotAsked())


def test_mixed_inputs_become_one_ledger_in_the_order_given(tmp_path) -> None:
    # macOS writes a narrow no-break space before AM in the name of a screenshot, and some tools
    # write the extension in capitals: neither is a reason to refuse a picture.
    shot = "Screen 10.15\N{NARROW NO-BREAK SPACE}AM.PNG"
    brief = docx_bytes("Offer page test.", "We randomly assign visitors 50/50.", pictures=2)
    players = b"player_id,variant\nu1,control\nu2,variant\nu3,control\n"
    notes = b"Control is the current page.\n\nThe metric is orders within 7 days.\n"
    given = [  # the picture is first in the order given and last to be read
        (shot, IMAGE, "image"),
        ("brief.docx", brief, "docx"),
        ("summary.csv", TABLE, "csv"),
        ("players.csv", players, "csv"),
        ("notes.md", notes, "text"),
        ("plain.docx", docx_bytes("Two arms, control and variant."), "docx"),
    ]
    # A folder may have any name, a backslash too (a separator on Windows, a letter elsewhere):
    # only the name of the file is quoted anywhere, so only that is checked.
    paths = [make(tmp_path / "back\\slash", name, data) for name, data, _ in given]

    inputs = read_inputs(paths, replay((IMAGE, FIGURES)))

    assert [(r.file, r.kind, r.bytes, r.sha256) for r in inputs.records] == [
        (name, kind, len(data), sha256(data)) for name, data, kind in given
    ]
    # The ids follow the order given, the picture's first although it was read last, and the
    # ledger is nothing but the numbering of the facts.
    assert inputs.ledger.render() == "\n".join(
        [
            f"E1 [read-from-image] Conversion rate (control): 4.60% ({shot}, top-right card)",
            f"E2 [read-from-image] Orders (control): 1,021 ({shot}, second card)",
            "E3 [parsed] Offer page test. (brief.docx, paragraph 1)",
            "E4 [parsed] We randomly assign visitors 50/50. (brief.docx, paragraph 2)",
            "E5 [parsed] arm: control (summary.csv, A2 (row 2, column 'arm'))",
            "E6 [parsed] units (control): 1000 (summary.csv, B2 (row 2, column 'units'))",
            "E7 [parsed] successes (control): 100 (summary.csv, C2 (row 2, column 'successes'))",
            "E8 [parsed] arm: variant (summary.csv, A3 (row 3, column 'arm'))",
            "E9 [parsed] units (variant): 1000 (summary.csv, B3 (row 3, column 'units'))",
            "E10 [parsed] successes (variant): 120 (summary.csv, C3 (row 3, column 'successes'))",
            "E11 [parsed] players.csv: 3 rows; columns: player_id, variant (players.csv, header)",
            "E12 [parsed] Control is the current page. (notes.md, paragraph 1)",
            "E13 [parsed] The metric is orders within 7 days. (notes.md, paragraph 2)",
            "E14 [parsed] Two arms, control and variant. (plain.docx, paragraph 1)",
        ]
    )
    assert build_ledger(inputs.facts).entries == inputs.ledger.entries
    # A per-player file is kept whole for the staging step, apart from its one summary fact.
    assert list(inputs.tables) == ["players.csv"]
    rows = inputs.tables["players.csv"].rows
    assert rows == (("u1", "control"), ("u2", "variant"), ("u3", "control"))
    assert inputs.notes == ("brief.docx: 2 picture(s) not read",)  # and none for plain.docx
    assert [(log.task, log.subject, len(log.attempts)) for log in inputs.image_logs] == [
        ("image", shot, 1)
    ]


def test_an_exhausted_replay_stops_the_read(tmp_path) -> None:
    other = png(320, 240)
    paths = [
        make(tmp_path, "summary.csv", TABLE),
        make(tmp_path, "a.png", IMAGE),
        make(tmp_path, "b.png", other),
    ]
    # One answer, made for the first picture: the second has none, and nothing is returned, not
    # even what was read before it.
    one_answer = replay((IMAGE, FIGURES))

    with pytest.raises(ProposerError, match=r"the replay has only 1 image call\(s\), but another"):
        read_inputs(paths, one_answer)


def test_the_image_read_gets_the_repair_limit_and_the_progress_callback(tmp_path) -> None:
    decimal_comma = {
        "figures": [{"label": "Rate", "text": "4,60%", "region": "card"}],
        "unreadable": [],
    }
    seen: list[Attempt] = []

    # With the default two repairs the door would ask again, and the replay has no second answer:
    # it is the limit passed on that ends this read after one attempt, as an InputError.
    with pytest.raises(InputError, match=r"1 problem\(s\) left after 1 attempt\(s\)"):
        read_inputs(
            [make(tmp_path, "shot.png", IMAGE)],
            replay((IMAGE, decimal_comma)),
            max_repairs=0,
            on_attempt=seen.append,
        )

    # Progress is reported as the attempt happens, under the picture's own name.
    assert [(attempt.task, attempt.subject, attempt.number) for attempt in seen] == [
        ("image", "shot.png", 1)
    ]


# The Word reader and the text reader each hold the rule that says what a reader keeps of a
# string, so that a number reads alike in a table of either; neither module may import the other.
# Every kind of character the rule treats, once, between letters.
CLEANED = [
    "\N{NO-BREAK SPACE}",
    "\N{NARROW NO-BREAK SPACE}",
    "\N{ZERO WIDTH SPACE}",  # format
    "\U000e0069",  # a tag character, format, outside the basic plane
    "\x1b",  # control
    "\x9b",  # control, of the C1 block
    "\t",
    "\n",
    "\N{LINE SEPARATOR}",  # kept by both
]


@pytest.mark.parametrize("char", [pytest.param(c, id=f"U+{ord(c):04X}") for c in CLEANED])
def test_the_word_reader_and_the_text_reader_keep_the_same_of_a_string(char) -> None:
    text = f"\N{NO-BREAK SPACE} a{char}b{char}\n{char}"

    assert docx_clean(text) == clean_text(text)
