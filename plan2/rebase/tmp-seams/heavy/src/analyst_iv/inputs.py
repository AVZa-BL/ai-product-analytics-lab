"""The inputs door: every input is validated, read and numbered before the model is
asked anything, and the pictures are read last.

The run is all or nothing. A readout built on the inputs that happened to be readable would be
wrong in a way nothing later could notice (a spreadsheet without the brief that explains it), and
a model call is the one step that costs money. So the door works in three phases, cheapest first,
and the first problem of any phase ends the run:

1. every path is checked and its bytes are read once: the name, the type (a symbolic link is
   refused: what it points to is not what was passed), the size, the names against each other, the
   number of pictures and, for a picture, its first bytes;
2. every file that needs no model is read: CSV, Word, Markdown and text; and then the amount of
   what was read is checked, because the model is asked about all of it, more than once;
3. every picture is read, in the order given, through the proposer.

Facts come back in the order of the paths whatever the phase that read them, so an id means the
same on every run and a replay that cites E7 stays valid.
"""

from __future__ import annotations

import hashlib
import unicodedata
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from stat import S_ISREG
from typing import Literal

from analyst_iv.errors import InputError
from analyst_iv.ledger import MAX_FACTS, Fact, InputRecord, Ledger, build_ledger
from analyst_iv.proposers import Proposer
from analyst_iv.readers.csv import Table, dataset_text, read_csv
from analyst_iv.readers.docx import read_docx
from analyst_iv.readers.image import MAX_IMAGE_BYTES, read_image, sniff_image
from analyst_iv.readers.text import read_text
from analyst_iv.repair import DEFAULT_MAX_REPAIRS, Attempt, AttemptLog

Kind = Literal["csv", "docx", "text", "image"]  # what InputRecord.kind may say

SUFFIX_KINDS: dict[str, Kind] = {
    ".csv": "csv",
    ".docx": "docx",
    ".md": "text",
    ".markdown": "text",
    ".txt": "text",
    ".png": "image",
    ".jpg": "image",
    ".jpeg": "image",
    ".gif": "image",
    ".webp": "image",
}

# What the model is asked about is capped, so that no run pays for a prompt that cannot work. The
# facts: at most MAX_FACTS (the ledger holds the number). The characters: the facts as the model
# is shown them and the per-player files as the request shows them, about 100,000 tokens.
# Pictures: each is a call, and a repair makes it up to three.
_MAX_CHARACTERS = 400_000
_MAX_IMAGES = 10
_SPLIT = "split it, or pass only the part that is about the test"
_SMALLER = "save it at a smaller size or as a JPEG and try again"  # as the image reader says it
# Per kind: the most bytes a file may weigh on disk (judgements; 20 MB is also Tracewright's limit
# for a PDF, and the image limit is what the API takes), what a refusal calls it, and what it
# tells the sender to do.
_LIMITS: dict[Kind, tuple[int, str, str]] = {
    "csv": (20_000_000, "a CSV file", _SPLIT),
    "docx": (20_000_000, "a Word file", _SPLIT),
    "text": (20_000_000, "a text file", _SPLIT),
    "image": (MAX_IMAGE_BYTES, "an image", _SMALLER),
}
# A name is quoted in the prompts and printed in the report. Besides these, every control
# character, every invisible format character (the tag characters can write text that nobody
# sees) and every surrogate (what Python makes of a byte that is not UTF-8, and which the report
# cannot write) is refused.
_FORGEABLE = frozenset('"\\<>')
_NOT_TEXT = ("Cc", "Cf", "Cs")  # Unicode categories: control, format, surrogate


@dataclass(frozen=True, kw_only=True)
class Inputs:
    records: tuple[InputRecord, ...]  # one per input, in the order given
    facts: tuple[Fact, ...]  # in input order, then location order within a file
    ledger: Ledger  # built from facts only (computed entries are appended later)
    tables: dict[str, Table]  # datasets by file name
    image_logs: tuple[AttemptLog, ...]  # one per image read
    notes: tuple[str, ...]  # what was not read, e.g. "brief.docx: 2 picture(s) not read"


@dataclass(frozen=True, kw_only=True)
class _File:
    name: str
    kind: Kind
    data: bytes


def read_inputs(
    paths: Sequence[str | Path],
    proposer: Proposer,
    *,
    max_repairs: int = DEFAULT_MAX_REPAIRS,
    on_attempt: Callable[[Attempt], None] | None = None,
) -> Inputs:
    """Validate all paths, read all files, read images through the proposer; raises InputError.

    InputError (exit 2) is raised for the first input that cannot be used, ProposerError (exit 4)
    when the model or its replay fails on a picture. Nothing is returned in either case.
    """
    files = _load(paths)  # phase 1: every path checked, every file's bytes read once
    facts: dict[str, tuple[Fact, ...]] = {}
    tables: dict[str, Table] = {}
    notes: list[str] = []
    for file in files:  # phase 2: everything that needs no model
        if file.kind == "csv":
            sheet = read_csv(file.name, file.data)
            facts[file.name] = sheet.facts
            if sheet.table is not None:  # a per-player file, kept whole for the staging step
                tables[file.name] = sheet.table
        elif file.kind == "docx":
            document = read_docx(file.name, file.data)
            facts[file.name] = document.facts
            if document.pictures:
                notes.append(f"{file.name}: {document.pictures} picture(s) not read")
        elif file.kind == "text":
            facts[file.name] = read_text(file.name, file.data)
    read = [fact for file in files if file.name in facts for fact in facts[file.name]]
    _check_amount(read, tables)
    logs: list[AttemptLog] = []
    for file in files:  # phase 3: the pictures, the only step that is paid for
        if file.kind == "image":
            picture = read_image(
                file.name, file.data, proposer, max_repairs=max_repairs, on_attempt=on_attempt
            )
            facts[file.name] = picture.facts
            logs.append(picture.log)
    ordered = tuple(fact for file in files for fact in facts[file.name])
    return Inputs(
        records=tuple(
            InputRecord(
                file=file.name,
                sha256=hashlib.sha256(file.data).hexdigest(),
                bytes=len(file.data),
                kind=file.kind,
            )
            for file in files
        ),
        facts=ordered,
        ledger=build_ledger(ordered),
        tables=tables,
        image_logs=tuple(logs),
        notes=tuple(notes),
    )


def _check_amount(facts: list[Fact], tables: dict[str, Table]) -> None:
    """Refuse more facts, or more characters for the model to read, than it can be asked about.
    The characters are the facts as it is shown them and the per-player files as the mapping
    request shows them, in the very text that the request is made of: every column name and the
    first rows, each character as JSON writes it. The pictures are not in it: what a model reads
    from one is not known before it is paid for."""
    if len(facts) > MAX_FACTS:
        raise InputError(
            f"the inputs hold {len(facts):,} facts; the limit is {MAX_FACTS:,}; {_SPLIT}"
        )
    size = len(build_ledger(facts).render()) + len(dataset_text(tables))
    if size > _MAX_CHARACTERS:
        raise InputError(
            f"the inputs add up to {size:,} characters for the model to read;"
            f" the limit is {_MAX_CHARACTERS:,}; {_SPLIT}"
        )


def _load(paths: Sequence[str | Path]) -> tuple[_File, ...]:
    """Phase 1: check every path and read its bytes once; the names are compared first, because
    that costs nothing."""
    names = [Path(path).name for path in paths]
    repeated = sorted({name for name in names if names.count(name) > 1})
    if repeated:
        raise InputError(
            f"two inputs are named {repeated}; evidence is cited by file name, "
            "so give each input a distinct file name"
        )
    kinds = [SUFFIX_KINDS.get(Path(path).suffix.lower()) for path in paths]
    if (pictures := kinds.count("image")) > _MAX_IMAGES:
        raise InputError(
            f"{pictures} images were given; the limit is {_MAX_IMAGES}; every image is a paid read,"
            " so pass only the ones that show the test's results"
        )
    return tuple(_load_one(Path(path)) for path in paths)


def _load_one(path: Path) -> _File:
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
    kind = SUFFIX_KINDS.get(path.suffix.lower())
    if kind is None:
        supported = ", ".join(sorted(SUFFIX_KINDS))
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
    if kind == "image":
        sniff_image(name, data)  # so that a bad picture is found before another is paid for
    return _File(name=name, kind=kind, data=data)


def _cannot_read(path: Path, error: OSError) -> InputError:
    return InputError(
        f"{path}: cannot be read: {error.strerror or error}; "
        "check that the file exists and can be opened"
    )
