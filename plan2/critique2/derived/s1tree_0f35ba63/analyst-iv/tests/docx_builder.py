"""Build .docx files in memory for the tests of the Word reader and of every test that reads Word.

python-docx writes what it can: paragraphs, tables with merged cells, headers and footers, a
comment, pictures. What it cannot write (a hyperlink, a tracked change, a text box, a content
control, a field) is put in as raw XML, so a test says exactly which construct the reader meets;
footnotes are added as a part of the package. Nothing binary is committed and nothing here reads a
file. The bytes of two builds of the same document differ (the zip entries carry the time they
were written), so a test that needs a hash computes it from the bytes it holds.
"""

from __future__ import annotations

import io
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any
from xml.sax.saxutils import escape

from docx import Document
from docx.opc.constants import CONTENT_TYPE, RELATIONSHIP_TYPE
from docx.opc.packuri import PackURI
from docx.opc.part import Part
from docx.oxml import parse_xml

# The prefixes that the raw XML of a test (`Para.xml`, `Raw`) may use. It goes in as it is written,
# so a text inside it must already be escaped.
_URIS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
    "v": "urn:schemas-microsoft-com:vml",
    "o": "urn:schemas-microsoft-com:office:office",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}
_NAMESPACES = " ".join(f'xmlns:{prefix}="{uri}"' for prefix, uri in _URIS.items())

# A 1 x 1 pixel PNG.
_PICTURE = bytes.fromhex(
    "89504e470d0a1a0a0000000d4948445200000001000000010802000000907753de0000000c49444154789c63f8"
    "ffff3f0005fe02fe0def46b80000000049454e44ae426082"
)
_HEADER_PARTS = (
    "header",
    "first-page header",
    "even-page header",
    "footer",
    "first-page footer",
    "even-page footer",
)
_NOTES = {
    "footnotes": (RELATIONSHIP_TYPE.FOOTNOTES, CONTENT_TYPE.WML_FOOTNOTES, "footnote"),
    "endnotes": (RELATIONSHIP_TYPE.ENDNOTES, CONTENT_TYPE.WML_ENDNOTES, "endnote"),
}


@dataclass(frozen=True)
class Para:
    """A paragraph: `text`, then a hyperlink with the text `link`, then raw XML elements (`xml`).

    `comment` is the text of a comment on the paragraph (it needs some `text`), and `comment_xml`
    raw XML elements that follow the comment's own paragraph (a table, say).
    """

    text: str = ""
    link: str = ""
    comment: str = ""
    xml: Sequence[str] = ()
    comment_xml: Sequence[str] = ()


@dataclass(frozen=True)
class Table:
    """A table. A row holds one text for each grid column, from the left; a tuple of texts is a
    cell of several paragraphs.

    `None` is a grid position with no cell: at the start or the end of a row (a row that starts
    later or ends early, which Word allows), and a row shorter than the longest ends early. `merges`
    are ((row, column), (row, column)) pairs, 0-based, the first and the last cell of a merged
    block; the text of a merged cell is the text at its first position, the rest are ignored (a
    row that starts later or ends early cannot also be merged across). `inside` puts a table in the
    cell at (row, column).
    """

    rows: Sequence[Sequence[str | tuple[str, ...] | None]]
    merges: Sequence[tuple[tuple[int, int], tuple[int, int]]] = ()
    inside: Mapping[tuple[int, int], Table] = field(default_factory=dict)


@dataclass(frozen=True)
class Raw:
    """A raw XML element between paragraphs, at the top level of the body (a content control), or,
    as the value of a header or footer, after the paragraph that part always has (a table)."""

    xml: str


@dataclass(frozen=True)
class Break:
    """A section break. What follows is a new section; its header has the text `header`, or is
    linked to the previous section's when `header` is None."""

    header: str | None = None


def docx_bytes(
    *blocks: str | Para | Table | Raw | Break,
    headers: Mapping[str, str | Para | Raw] | None = None,
    pictures: int = 0,
    notes: Mapping[str, Sequence[str]] | None = None,
) -> bytes:
    """Return a .docx whose body is the blocks in order (a string is a paragraph).

    `headers` maps "header", "first-page header", "even-page header", "footer", "first-page
    footer" or "even-page footer" to the paragraph of that part of the first section (or, for a
    `Raw`, to raw XML that follows its paragraph); `pictures` inline pictures follow the blocks;
    `notes` maps "footnotes" or "endnotes" to the texts of the notes ([] gives the part Word
    always writes, with only its separators).
    """
    document = Document()
    for block in blocks:
        _add_block(document, block)
    for kind, content in (headers or {}).items():
        part = _header_part(document.sections[0], kind)
        if isinstance(content, Raw):
            part._element.extend(_elements(content.xml))
            continue
        spec = content if isinstance(content, Para) else Para(content)
        paragraph = part.paragraphs[0]
        paragraph.text = spec.text
        _append_xml(paragraph, spec.xml)
    for _ in range(pictures):
        document.add_picture(io.BytesIO(_PICTURE))
    for kind, texts in (notes or {}).items():
        _add_notes(document, kind, texts)
    out = io.BytesIO()
    document.save(out)
    return out.getvalue()


def _add_block(document: Any, block: str | Para | Table | Raw | Break) -> None:
    if isinstance(block, str):
        block = Para(block)
    if isinstance(block, Table):
        _add_table(document, block)
    elif isinstance(block, Raw):
        body = document.element.body
        for element in _elements(block.xml):
            body.insert(len(body) - 1, element)  # before the closing section properties
    elif isinstance(block, Break):
        section = document.add_section()
        if block.header is not None:
            section.header.is_linked_to_previous = False
            section.header.paragraphs[0].text = block.header
    else:
        paragraph = document.add_paragraph(block.text)
        if block.link:
            target = RELATIONSHIP_TYPE.HYPERLINK
            rid = document.part.relate_to("https://example.com/dashboard", target, is_external=True)
            run = f"<w:r><w:t>{escape(block.link)}</w:t></w:r>"
            _append_xml(paragraph, [f'<w:hyperlink r:id="{rid}">{run}</w:hyperlink>'])
        _append_xml(paragraph, block.xml)
        if block.comment:
            comment = document.add_comment(paragraph.runs, text=block.comment, author="Reviewer")
            comment._element.extend(
                element for text in block.comment_xml for element in _elements(text)
            )


def _add_table(container: Any, spec: Table) -> None:
    """Add the table to a document or a cell: merge first, then write, then nest."""
    width = max(len(row) for row in spec.rows)
    table = container.add_table(len(spec.rows), width)
    hidden: set[tuple[int, int]] = set()
    for (top, left), (bottom, right) in spec.merges:
        table.cell(top, left).merge(table.cell(bottom, right))
        hidden |= {(r, c) for r in range(top, bottom + 1) for c in range(left, right + 1)}
        hidden.discard((top, left))
    for r, row in enumerate(spec.rows):
        for c, text in enumerate(row):
            if text is not None and (r, c) not in hidden:
                first, *more = [text] if isinstance(text, str) else text
                table.cell(r, c).text = first
                for paragraph in more:
                    table.cell(r, c).add_paragraph(paragraph)
    for r, row in enumerate(spec.rows):  # a row that starts later or ends early has fewer cells
        present = [c for c, text in enumerate(row) if text is not None]
        before, after = present[0], width - 1 - present[-1]
        tr = table.rows[r]._tr
        for tc in [*tr.tc_lst[:before], *tr.tc_lst[len(tr.tc_lst) - after :]]:
            tr.remove(tc)
        if before:
            tr.get_or_add_trPr().get_or_add_gridBefore().val = before
        if after:
            tr.get_or_add_trPr().get_or_add_gridAfter().val = after
    for (r, c), inner in spec.inside.items():
        _add_table(table.cell(r, c), inner)


def _header_part(section: Any, kind: str) -> Any:
    if kind not in _HEADER_PARTS:
        raise ValueError(f"unknown header or footer {kind!r}; expected one of {_HEADER_PARTS}")
    return getattr(section, kind.replace("-", "_").replace(" ", "_"))


def _add_notes(document: Any, kind: str, texts: Sequence[str]) -> None:
    relationship, content_type, tag = _NOTES[kind]
    notes = [
        f'<w:{tag} w:type="separator" w:id="-1"><w:p><w:r><w:separator/></w:r></w:p></w:{tag}>',
        f'<w:{tag} w:type="continuationSeparator" w:id="0">'
        "<w:p><w:r><w:continuationSeparator/></w:r></w:p>"
        f"</w:{tag}>",
        *(
            f'<w:{tag} w:id="{number}"><w:p><w:r><w:t>{escape(text)}</w:t></w:r></w:p></w:{tag}>'
            for number, text in enumerate(texts, start=1)
        ),
    ]
    xml = f"<w:{kind} {_NAMESPACES}>{''.join(notes)}</w:{kind}>".encode()
    part = Part(PackURI(f"/word/{kind}.xml"), content_type, xml, document.part.package)
    document.part.relate_to(part, relationship)


def _append_xml(paragraph: Any, xml: Sequence[str]) -> None:
    for element in (element for text in xml for element in _elements(text)):
        paragraph._p.append(element)


def _elements(xml: str) -> list[Any]:
    """The elements of a raw XML string, written with the prefixes of _NAMESPACES."""
    return list(parse_xml(f"<w:holder {_NAMESPACES}>{xml}</w:holder>"))
