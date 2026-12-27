"""Prototype: a light Word reader (stdlib + defusedxml). Experiment only."""

from __future__ import annotations

import io
import unicodedata
import zipfile
from dataclasses import dataclass

from defusedxml import DefusedXmlException
from defusedxml import ElementTree as SafeET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
V = "{urn:schemas-microsoft-com:vml}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
MAX_PART = 20_000_000
OLE2 = bytes.fromhex("d0cf11e0a1b11ae1")


class WordError(ValueError):
    """A Word file cannot be read; the message names the file and the fix."""


@dataclass(frozen=True)
class Piece:
    location: str
    text: str


@dataclass(frozen=True)
class Read:
    pieces: tuple[Piece, ...]
    pictures: int


def _clean(text: str) -> str:
    text = text.replace("\u00a0", " ").replace("\u202f", " ")
    kept = (c for c in text if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Cf"))
    return "".join(kept).strip()


def _words(node) -> str:
    out = []
    for e in node.iter():
        if e.tag == f"{W}t":
            out.append(e.text or "")
        elif e.tag == f"{W}tab":
            out.append("\t")
        elif e.tag in (f"{W}br", f"{W}cr"):
            out.append("\n")
    return "".join(out)


def read_word(name: str, data: bytes) -> Read:
    if data.startswith(OLE2):
        raise WordError(f"{name}: is an old-format or password-protected file; save it as .docx")
    if not data.startswith(b"PK\x03\x04"):
        raise WordError(
            f"{name}: is not a Word (.docx) file: it does not start with the ZIP signature 'PK';"
            " open the original in Word and save it as .docx"
        )
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            if "word/document.xml" not in archive.namelist():
                raise WordError(f"{name}: has no word/document.xml; save it as .docx")
            with archive.open("word/document.xml") as part:
                xml = part.read(MAX_PART + 1)
        if len(xml) > MAX_PART:
            raise WordError(f"{name}: its text part is larger than {MAX_PART:,} bytes")
        root = SafeET.fromstring(xml)
    except (zipfile.BadZipFile, NotImplementedError, RuntimeError, SafeET.ParseError,
            DefusedXmlException) as error:
        raise WordError(f"{name}: cannot be read as a Word document ({error})") from error
    if any(True for tag in ("ins", "del", "moveFrom", "moveTo") for _ in root.iter(f"{W}{tag}")):
        raise WordError(f"{name}: has tracked changes; accept or reject them and save again")
    if any(True for _ in root.iter(f"{W}vanish")):
        raise WordError(f"{name}: has hidden text; show or delete it and save again")
    pieces: list[Piece] = []
    body = root.find(f"{W}body")
    paragraphs = tables = 0
    for child in body if body is not None else ():
        if child.tag == f"{W}p":
            paragraphs += 1
            if text := _clean(_words(child)):
                pieces.append(Piece(f"paragraph {paragraphs}", text))
        elif child.tag == f"{W}tbl":
            tables += 1
            for r, row in enumerate(child.findall(f"{W}tr"), start=1):
                column = 0
                for cell in row.findall(f"{W}tc"):
                    span = cell.find(f"{W}tcPr/{W}gridSpan")
                    start = column + 1
                    column += max(1, int(span.get(f"{W}val", "1"))) if span is not None else 1
                    if text := _clean("\n".join(_words(p) for p in cell.findall(f"{W}p"))):
                        pieces.append(Piece(f"table {tables}, row {r}, column {start}", text))
    fallback = {id(e) for f in root.iter(f"{MC}Fallback") for e in f.iter()}
    pictures = sum(1 for e in root.iter(f"{A}blip")) + sum(
        1 for e in root.iter(f"{V}imagedata") if id(e) not in fallback)
    if not pieces:
        raise WordError(f"{name}: has no text; add the text of the brief to it")
    return Read(tuple(pieces), pictures)
