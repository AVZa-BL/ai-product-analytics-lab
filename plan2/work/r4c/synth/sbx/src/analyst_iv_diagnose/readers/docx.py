"""Word brief: the paragraphs and the cells of the tables of the body become facts.

Read with the standard zip reader and defusedxml (the XML of an untrusted file may not expand
entities). A file whose text depends on how it is viewed has no one text to quote, so it is
refused: tracked changes (which version?) and text marked hidden directly on a run or on a
paragraph mark (w:vanish, w:specVanish, w:webHidden). Not looked for, so that it may be read: text
hidden through a style, white or tiny text, and the text of a text box inside a paragraph. Not
read: a header, a footer, a comment, an equation. The runs of a paragraph run together, a tab or a
line break is a space, a non-breaking hyphen is a hyphen, and a content control (w:sdt) is looked
through, in the body, in a table and in a row. Pictures are counted, not read.
"""

from __future__ import annotations

import io
import zipfile
import zlib
from collections.abc import Iterator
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
_HIDDEN = ("vanish", "specVanish", "webHidden")  # on-off marks of a run or of a paragraph mark
# What a run writes as an element and not as text: the space of a tab or a break, a hyphen.
_CHARS = {f"{_W}{tag}": " " for tag in ("tab", "ptab", "br", "cr")} | {f"{_W}noBreakHyphen": "-"}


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
    if any(
        mark.get(_W + "val") not in ("0", "false", "off")
        for tag in _HIDDEN
        for mark in root.iter(_W + tag)
    ):
        raise InputError(f"{name}: has hidden text; show or delete it and save again")
    facts: list[Fact] = []

    def add(location: str, text: str) -> None:
        if text := clean_text(text):
            facts.append(Fact(label="", text=text, file=name, location=location, trust="parsed"))

    def words(node: Element) -> str:
        # Only what a run holds: the tab stops of a paragraph's properties are no tabs.
        return "".join(
            (part.text or "") if part.tag == f"{_W}t" else _CHARS.get(part.tag, "")
            for run in node.iter(f"{_W}r")
            for part in run
        )

    body = root.find(f"{_W}body")
    paragraphs = tables = 0
    for child in _through(body, "p", "tbl") if body is not None else ():
        if child.tag == f"{_W}p":
            paragraphs += 1
            add(f"paragraph {paragraphs}", words(child))
        else:
            tables += 1
            for number, row in enumerate(_through(child, "tr"), start=1):
                for column, cell in enumerate(_through(row, "tc"), start=1):
                    text = "\n".join(words(p) for p in cell.iter(f"{_W}p"))
                    add(f"table {tables}, row {number}, column {column}", text)
    if not facts:
        raise InputError(f"{name}: has no text; add the text of the brief to it")
    return DocxRead(facts=tuple(facts), pictures=sum(1 for _ in root.iter(_BLIP)))


def _through(node: Element, *tags: str) -> Iterator[Element]:
    """The children of node that are one of these elements of Word, content controls looked
    through: a paragraph, a table, a row or a cell may sit in a w:sdt, however deep."""
    for child in node:
        if child.tag.removeprefix(_W) in tags:
            yield child
        elif child.tag == f"{_W}sdt" and (content := child.find(f"{_W}sdtContent")) is not None:
            yield from _through(content, *tags)
