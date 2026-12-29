"""Word brief: the paragraphs and the cells of the tables of the body become facts.

Read with the standard zip reader and defusedxml (the XML of an untrusted file may not expand
entities). A file whose text depends on how it is viewed has no one text to quote, so it is
refused: tracked changes (which version?) and hidden text. Not looked for, so that it may be read
as a paragraph or not at all: a text box, a header, a footer, a comment, an equation. Pictures are
counted, not read.
"""

from __future__ import annotations

import io
import zipfile
import zlib
from dataclasses import dataclass
from xml.etree.ElementTree import Element  # a type hint only: parsing is done by defusedxml

from defusedxml import DefusedXmlException
from defusedxml import ElementTree as SafeElementTree

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.ledger import Fact
from analyst_iv_diagnose.readers.text import clean_text

MAX_PART = 20_000_000  # bytes of the unzipped text part: the door caps the zipped file, not this
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
_BLIP = "{http://schemas.openxmlformats.org/drawingml/2006/main}blip"
_TRACKED = ("ins", "del", "moveFrom", "moveTo")


@dataclass(frozen=True, kw_only=True)
class DocxRead:
    facts: tuple[Fact, ...]
    pictures: int  # pictures in the body: reported, not read


def read_docx(name: str, data: bytes) -> DocxRead:
    """Return the facts of the body in file order; raises InputError with the fix."""
    if not data.startswith(b"PK"):
        raise InputError(
            f"{name}: is not a Word (.docx) file: it does not start with the ZIP signature 'PK';"
            " open the original in Word and save it as .docx"
        )
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            with archive.open("word/document.xml") as part:
                xml = part.read(MAX_PART + 1)  # a part past the cap is not read whole
        if len(xml) > MAX_PART:
            raise InputError(f"{name}: its text part is larger than {MAX_PART:,} bytes")
        root = SafeElementTree.fromstring(xml)
    except (
        zipfile.BadZipFile,
        zlib.error,  # a damaged deflate stream: the archive is whole, the text part is not
        KeyError,
        NotImplementedError,
        RuntimeError,
        SafeElementTree.ParseError,
        DefusedXmlException,
    ) as error:
        raise InputError(f"{name}: not a readable Word file ({error})") from error
    if any(next(root.iter(_W + tag), None) is not None for tag in _TRACKED):
        raise InputError(f"{name}: has tracked changes; accept or reject them and save again")
    if any(mark.get(_W + "val") not in ("0", "false", "off") for mark in root.iter(_W + "vanish")):
        raise InputError(f"{name}: has hidden text; show or delete it and save again")
    facts: list[Fact] = []

    def add(location: str, text: str) -> None:
        if text := clean_text(text):
            facts.append(Fact(label="", text=text, file=name, location=location, trust="parsed"))

    def words(node: Element) -> str:
        return "".join(t.text or "" for t in node.iter(f"{_W}t"))

    body = root.find(f"{_W}body")
    paragraphs = tables = 0
    for child in body if body is not None else ():
        if child.tag == f"{_W}p":
            paragraphs += 1
            add(f"paragraph {paragraphs}", words(child))
        elif child.tag == f"{_W}tbl":
            tables += 1
            for number, row in enumerate(child.findall(f"{_W}tr"), start=1):
                for column, cell in enumerate(row.findall(f"{_W}tc"), start=1):
                    text = "\n".join(words(p) for p in cell.iter(f"{_W}p"))
                    add(f"table {tables}, row {number}, column {column}", text)
    if not facts:
        raise InputError(f"{name}: has no text; add the text of the brief to it")
    return DocxRead(facts=tuple(facts), pictures=sum(1 for _ in root.iter(_BLIP)))
