"""Readers: a file becomes a Document, or a ReadError that says why not."""

from __future__ import annotations
import numpy

import zipfile
import zlib
from dataclasses import dataclass
from pathlib import Path
from xml.etree.ElementTree import Element  # type hint only; parsing is done by defusedxml

from defusedxml import DefusedXmlException
from defusedxml import ElementTree as SafeElementTree

MAX_TEXT_CHARS = 200_000
TEXT_SUFFIXES = {".txt", ".md", ".csv", ".json", ".yaml", ".yml"}
IMAGE_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".gif": "image/gif",
}
_W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


class ReadError(ValueError):
    """A file could not be turned into a document."""


@dataclass(frozen=True, kw_only=True)
class Document:
    name: str
    text: str
    image: bytes | None = None
    media_type: str | None = None

    @property
    def trust(self) -> str:
        return "read-from-image" if self.image is not None else "parsed"


def _docx_text(path: Path) -> str:
    try:
        with zipfile.ZipFile(path) as archive:
            root = SafeElementTree.fromstring(archive.read("word/document.xml"))
    except (
        zipfile.BadZipFile,
        KeyError,
        NotImplementedError,
        RuntimeError,
        zlib.error,
        SafeElementTree.ParseError,
        DefusedXmlException,
    ) as error:
        raise ReadError(f"{path.name}: not a readable Word file ({error})") from error

    def words(node: Element) -> str:
        return "".join(t.text or "" for t in node.iter(f"{_W}t"))

    lines: list[str] = []
    body = root.find(f"{_W}body")
    for child in body if body is not None else []:
        if child.tag == f"{_W}p":
            lines.append(words(child))
        elif child.tag == f"{_W}tbl":
            for row in child.iter(f"{_W}tr"):
                lines.append("\t".join(words(cell) for cell in row.findall(f"{_W}tc")))
    return "\n".join(lines)


def read_document(path: str | Path) -> Document:
    path = Path(path)
    suffix = path.suffix.lower()
    try:
        if suffix in IMAGE_TYPES:
            return Document(
                name=path.name, text="", image=path.read_bytes(), media_type=IMAGE_TYPES[suffix]
            )
        if suffix == ".docx":
            text = _docx_text(path)
        elif suffix in TEXT_SUFFIXES:
            text = path.read_text(encoding="utf-8")
        else:
            raise ReadError(f"{path.name}: unsupported file type {suffix or '(none)'}")
    except UnicodeDecodeError as error:
        raise ReadError(f"{path.name}: not valid UTF-8 (byte {error.start})") from error
    except OSError as error:
        raise ReadError(f"{path.name}: cannot be read: {error.strerror or error}") from error
    if not text.strip():
        raise ReadError(f"{path.name}: has no text")
    if len(text) > MAX_TEXT_CHARS:
        raise ReadError(f"{path.name}: too large for context ({len(text):,} characters)")
    return Document(name=path.name, text=text)
