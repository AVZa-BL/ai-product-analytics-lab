# Origin: slice 1's inputs.py as its plan tree wrote it (commit d9a6907; not on main): the block
# `analyst-iv/src/analyst_iv/inputs.py`, lines 17981 to 18217 of
# `analyst-iv/docs/plans/2026-11-27-analyst-iv-slice1-plan.md`.
# Kept as written there: _SPLIT, _FORGEABLE, _NOT_TEXT, _File, _cannot_read.
# Adapted here: Kind, SUFFIX_KINDS, _LIMITS, Inputs, _load, _load_one, read_inputs.
# Left out here: _MAX_CHARACTERS, _MAX_IMAGES, _SMALLER, _check_amount (slice 1's caps on the facts,
# the characters and the pictures of one run, and its advice for a picture that is too large).
# New here: every other definition.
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
