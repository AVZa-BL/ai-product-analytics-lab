"""Word reader: paragraphs, tables, headers, footers and comments become facts, and a file that
python-docx would cut short without a word is refused.

python-docx returns the text of paragraphs, table cells, headers and comments. It drops, silently,
the text of text boxes, tracked insertions, content controls, simple fields and footnotes, and
equations, embedded objects, charts and SmartArt, and the tables and text boxes of a header, a
footer or a comment; and it raises the same error for a text file, an old .doc and an encrypted
file. A fact is called parsed because nothing was guessed, and that is only true if no text that a
person sees is left out, and no text that a person cannot see is let in, so:

1. the bytes are classified before python-docx runs, so that every refusal says what is wrong and
   what to do; every part of the package is read once, in pieces, to the end of its stream, and
   counted as it comes (a size in a header is a claim: a part that holds more than its header says
   is refused, because zipfile cuts what it returns to that size only after it has inflated the
   rest; and a part is XML by its content type, which is how python-docx parses it, and not only
   by its name), and a part that is not stored or deflated, which is how Word writes every part,
   is refused, because zipfile does not cap what a bzip2 or an LZMA part expands to;
2. tracked changes are refused (both versions of the text are plausible and python-docx shows
   neither);
3. what python-docx cannot show is refused: equations, embedded objects and drawings that are not
   pictures (a chart, SmartArt) in the body, and a table or a text box in a header, a footer or a
   comment. The fix is to paste the content into a paragraph;
4. hidden text is refused wherever the reader reads text: it is read as an ordinary paragraph and a
   person cannot find it in the file. Found: text marked hidden, in its own formatting, in a
   character style that hides it, or in the style of its paragraph, which is the default paragraph
   style when the paragraph names none (a style based on one that hides counts);
5. a table row wider than Word allows is refused, because python-docx builds a list as long as a
   cell's span;
6. every text of the main part is counted against the texts that the walk reached, and a file with
   a text left over is refused, naming the first few. The comparison is by element, never by
   string: a lost "1" would hide in any other "1". A table of contents is exempt: its text is
   derived from the headings;
7. a paragraph of more runs and links than an honest document has, a part of more paragraphs and
   tables, and a table of more cells, are refused before anything is read (see `_refuse_crowds`).

Not seen, and not refused: text in a header, a footer or a comment that sits in a content control or
a field (a page number is both); equations, objects and charts in a header, a footer or a comment;
tracked changes there; text hidden by a table style, by the default character style, by the
defaults of the document, by its colour or size (white or one-point text) or in the web view only
(w:webHidden, which LibreOffice leaves out of its PDF and Word shows in print layout); the numbers
of lists and headings (Word does not write them as text); link targets and the alternative text of
pictures. Read, though a person may not see it: a first-page or even-page header that the document
does not switch on. Pictures in the body are counted, not read; one in a header, a footer or a
comment is neither counted nor read.
"""

from __future__ import annotations

import copy
import io
import itertools
import posixpath
import unicodedata
import zipfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from typing import Any

from docx import Document
from docx.table import Table, _Cell
from lxml import etree

from analyst_iv.errors import InputError
from analyst_iv.figures import NumberFormatError, read_figure
from analyst_iv.ledger import MAX_FACTS, Fact, short_label

# What the parts of a Word file may expand to, counted as they are read and not as their headers
# claim. python-docx has no limit of its own: a file of 137 KB with a million paragraphs took it
# 4 s and 736 MiB. The XML parts (those that a name or a content type says are XML: python-docx
# parses by content type) become objects, so they have a limit of their own; every part is loaded
# whole, a picture too, so all of them together have one. The limits bound what is built and not the
# time: a file within them can take more than a minute to read. The size of the file itself is the
# door's check.
_MAX_XML_BYTES = 20_000_000
_MAX_PARTS_BYTES = 100_000_000
_PIECE = 1 << 20  # a part is read this much at a time
_MAX_GRID = 63  # the most columns that Word allows in a table
# What one paragraph, one part and one table may hold. The queries that python-docx and this reader
# make of the runs and links of a paragraph, of the paragraphs and tables of a part and of the
# elements that a text is read from put what they find into document order by walking siblings, so
# their time grows with the square of the elements under one parent. The most that is read here
# takes a few seconds; an honest document has a few hundred runs in a paragraph, a few thousand
# paragraphs and tables in a part and a table of a few hundred cells.
_MAX_RUNS = 10_000  # runs and links in one paragraph, those inside links and smart tags too
_MAX_BLOCKS = 20_000  # paragraphs and tables at the top of one part
_MAX_CELLS = 20_000  # cells of one table, those of the tables inside it too

_ZIP = b"PK\x03\x04"
_OLE2 = bytes.fromhex("d0cf11e0a1b11ae1")  # an old .doc, and a password-protected .docx
_ENCRYPTED = "EncryptedPackage".encode("utf-16-le")  # the name of a stream in the OLE2 directory
_NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
    "v": "urn:schemas-microsoft-com:vml",
}
_ID = f"{{{_NS['w']}}}styleId"
_VAL = f"{{{_NS['w']}}}val"
_TYPE = f"{{{_NS['w']}}}type"
_DEFAULT = f"{{{_NS['w']}}}default"
_TYPES = "[Content_Types].xml"
_TYPES_NS = "{http://schemas.openxmlformats.org/package/2006/content-types}"
# The text that python-docx puts into Paragraph.text: the runs of the paragraph and of its links.
_RUN_TEXT = etree.XPath("./w:r/w:t | ./w:hyperlink/w:r/w:t", namespaces=_NS)
_TOC = "ancestor::w:sdt[w:sdtPr/w:docPartObj/w:docPartGallery[@w:val='Table of Contents']]"
# Every text of the main part but the copy that a text box keeps for old readers (the fallback).
_MAIN_TEXT = etree.XPath(f"//w:t[not(ancestor::mc:Fallback) and not({_TOC})]", namespaces=_NS)
_ANY_TEXT = etree.XPath("//w:t | //m:t", namespaces=_NS)  # an equation is text too
_TRACKED = etree.XPath("//w:ins | //w:del | //w:moveFrom | //w:moveTo", namespaces=_NS)
# A picture is a drawing that points to an image, or a shape of the old drawing language that does;
# Word writes some pictures twice, the new one and an old copy for old readers (the fallback).
_PICTURES = etree.XPath("//a:blip | //v:imagedata[not(ancestor::mc:Fallback)]", namespaces=_NS)
# A drawing is a picture, or a shape of Word's own (a text box: its text is checked as text), or
# something that python-docx cannot show: a chart, SmartArt, ink, a group of shapes.
_DRAWN = (
    "http://schemas.openxmlformats.org/drawingml/2006/picture",
    "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
)
_DRAWN_OR = " or ".join(f"@uri='{uri}'" for uri in _DRAWN)
# Each is something that python-docx returns nothing of, with what to call it in the refusal.
_CANNOT_READ = (
    ("equation(s)", etree.XPath(".//m:oMath", namespaces=_NS)),
    ("embedded object(s)", etree.XPath(".//w:object", namespaces=_NS)),
    (
        "chart(s) or other drawing(s) that are not pictures",
        etree.XPath(f".//w:drawing//a:graphicData[not({_DRAWN_OR})]", namespaces=_NS),
    ),
)
# In a header, a footer or a comment: a table or a text box that holds text (a layout table with
# nothing in it loses nothing), but not the copy that a text box keeps in a fallback.
_UNREAD = etree.XPath(
    ".//w:tbl[.//w:t[normalize-space()]]"
    " | .//w:txbxContent[.//w:t[normalize-space()]][not(ancestor::mc:Fallback)]",
    namespaces=_NS,
)
# A row whose cells span more grid columns than the limit (a cell with no span is one wide).
_WIDE_ROWS = etree.XPath(
    ".//w:tr[sum(w:tc/w:tcPr/w:gridSpan/@w:val) + count(w:tc[not(w:tcPr/w:gridSpan)]) > $limit]",
    namespaces=_NS,
)
_PIECES = etree.XPath(".//w:t/text() | .//m:t/text()", namespaces=_NS)
_STYLES = etree.XPath(".//w:style[@w:styleId]", namespaces=_NS)
_TEXT_RUNS = etree.XPath(".//w:r[w:t]", namespaces=_NS)
# The style of a run (asked of the run) and the style of a paragraph (asked of the paragraph), each
# "" when there is none.
_CHARACTER_STYLE = etree.XPath("string(w:rPr/w:rStyle/@w:val)", namespaces=_NS)
_PARAGRAPH_STYLE = etree.XPath("string(w:pPr/w:pStyle/@w:val)", namespaces=_NS)
_PARAGRAPH = f"{{{_NS['w']}}}p"
_RUN = f"{{{_NS['w']}}}r"
_LINK = f"{{{_NS['w']}}}hyperlink"
_TABLE = f"{{{_NS['w']}}}tbl"
_CELL = f"{{{_NS['w']}}}tc"
_BODY = f"{{{_NS['w']}}}body"
_KEPT_PARAGRAPHS = 1_000  # how many paragraphs, and how many links and tags, the scan keeps at once
# No entity is resolved and nothing is fetched when a note part is read.
_PARSER = etree.XMLParser(resolve_entities=False, no_network=True)
_PARTS = (
    "header",
    "first-page header",
    "even-page header",
    "footer",
    "first-page footer",
    "even-page footer",
)


@dataclass(frozen=True, kw_only=True)
class DocxRead:
    facts: tuple[Fact, ...]
    pictures: int  # pictures in the body: reported, not refused (they are not read)


def read_docx(name: str, data: bytes) -> DocxRead:
    """Classify the bytes first, then read; raises InputError with the fix for every refusal.

    Facts come in the order of the file: body paragraphs and tables, then the headers and footers
    of each section, then the comments. The size of the file on disk is the door's check.
    """
    try:
        return _read(name, data)
    except InputError:
        raise
    except Exception as error:  # python-docx and lxml raise whatever a damaged file makes them
        raise _unreadable(name, error) from error


def _read(name: str, data: bytes) -> DocxRead:
    with _classify(name, data) as archive:
        document = Document(io.BytesIO(data))
        root = document.element
        headers = _headers(document)
        comments = list(enumerate(document.comments, start=1))
        places = _places(document, headers, comments)
        _refuse_crowds(name, places)
        _refuse_unseen(name, document, places)
        reader = _Collector(name)
        paragraphs = tables = 0
        for item in document.iter_inner_content():
            if isinstance(item, Table):
                tables += 1
                reader.table(item, f"table {tables}, ")
            else:
                paragraphs += 1
                if text := reader.text([item]):
                    reader.add(f"paragraph {paragraphs}", "", text)
        for place, part in headers:
            for k, paragraph in enumerate(part.paragraphs, start=1):
                if text := _clean(paragraph.text):
                    reader.add(f"{place}, paragraph {k}", "", text)
        for number, comment in comments:
            if text := _clean(comment.text):
                reader.add(f"comment {number}", "", text)
        _refuse_lost_text(name, [t for t in _MAIN_TEXT(root) if t not in reader.reached])
        _refuse_notes(name, archive)
    if not reader.facts:
        raise InputError(
            f"{name}: has no text; a file that holds only pictures cannot be read,"
            " so add the text of the brief to it"
        )
    return DocxRead(facts=tuple(reader.facts), pictures=len(_PICTURES(root)))


def _headers(document: Any) -> list[tuple[str, Any]]:
    """The headers and footers that the document defines, each with what to call it ("footer of
    section 2"): a section that shows the text of an earlier one has none of its own."""
    found = []
    for number, section in enumerate(document.sections, start=1):
        for kind in _PARTS:
            part = getattr(section, kind.replace("-", "_").replace(" ", "_"))
            if not part.is_linked_to_previous:
                found.append((f"{kind} of section {number}", part))
    return found


def _classify(name: str, data: bytes) -> zipfile.ZipFile:
    """Say what is wrong with the bytes before python-docx runs, then return the package."""
    if data.startswith(_OLE2):
        if _ENCRYPTED in data:
            raise InputError(
                f"{name}: is password-protected; remove the password in Word and save a copy"
            )
        raise InputError(
            f"{name}: is an old-format Office file (OLE2), not a .docx;"
            " open it in Word and use Save As .docx"
        )
    if not data.startswith(_ZIP):
        raise InputError(
            f"{name}: is not a Word (.docx) file: it does not start with the ZIP signature 'PK';"
            " open the original in Word and save it as .docx"
        )
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile as error:
        raise InputError(
            f"{name}: is not a readable ZIP archive (truncated or corrupt);"
            f" download or save the file again ({error})"
        ) from error
    if "word/document.xml" not in archive.namelist():
        raise InputError(
            f"{name}: is a ZIP archive but not a Word document (it has no word/document.xml);"
            " open the original in Word and save it as .docx"
        )
    _count_parts(name, archive)
    return archive


def _count_parts(name: str, archive: zipfile.ZipFile) -> None:
    """Refuse a package that Word did not write or that expands past the limits.

    Every part is read to the end of its stream, a piece at a time and never past a limit, because
    what a header says of a part is what the sender says. zipfile stops at the size in the header
    and checks the checksum there, and python-docx and the check of the notes, which read the same
    entries whole, inflate the entire stream before they cut it to that size: so the entry is read
    with a copy of its header that has no such size and no checksum (a checksum can be made to
    match), and a part that holds more than its header says is refused. After that no part is
    larger than its header says, and every later read of it is bounded by the limits.

    zipfile does not cap what a bzip2 or an LZMA part expands to (they shrink about 280,000 to 1),
    so such a part is refused unread.
    """
    parts = archive.infolist()
    for info in parts:
        if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            raise InputError(
                f"{name}: has a part compressed with method {info.compress_type}, which Word does"
                " not write (it uses stored or deflate); open the original in Word and save it"
                " as .docx"
            )
    # The content types say which parts are XML, whatever their names, so they are read first: the
    # entry that python-docx reads, which is the last of that name.
    types = next((info for info in reversed(parts) if info.filename == _TYPES), None)
    is_xml = _xml_by_type(None)
    xml = total = 0
    for info in sorted(parts, key=lambda info: info is not types):
        whole = copy.copy(info)
        whole.file_size = 1 << 60
        whole.CRC = None  # type: ignore[assignment]  # zipfile compares no checksum then
        read: list[bytes] = []
        size = 0
        with archive.open(whole) as part:
            while piece := part.read(_PIECE):
                size += len(piece)
                if size > info.file_size:
                    raise InputError(
                        f"{name}: a part holds more than its header says; open the original in"
                        " Word and save it as .docx"
                    )
                total += len(piece)
                if info.filename.endswith((".xml", ".rels")) or is_xml(info.filename):
                    xml += len(piece)
                if xml > _MAX_XML_BYTES:
                    raise InputError(
                        f"{name}: its XML parts expand to more than the limit of"
                        f" {_MAX_XML_BYTES:,} bytes. Split it into smaller documents"
                    )
                if total > _MAX_PARTS_BYTES:
                    raise InputError(
                        f"{name}: its parts expand to more than the limit of {_MAX_PARTS_BYTES:,}"
                        " bytes, pictures included. Split it into smaller documents or use"
                        " smaller pictures"
                    )
                if info is types:
                    read.append(piece)
        if info is types:
            is_xml = _xml_by_type(b"".join(read))


def _xml_by_type(content_types: bytes | None) -> Callable[[str], bool]:
    """Which parts python-docx reads as XML: those whose content type is one. It looks a type up as
    python-docx does: by the name of the part (an Override) and else by its extension (a Default,
    which is "" for a name with no dot), each without regard to case, and the later of two entries
    for one key wins."""
    overrides: dict[str, str] = {}
    defaults: dict[str, str] = {}
    if content_types is not None:
        root = etree.fromstring(content_types, _PARSER)
        for entry in root.findall(f"{_TYPES_NS}Override"):
            overrides[entry.get("PartName", "").lower()] = entry.get("ContentType", "")
        for entry in root.findall(f"{_TYPES_NS}Default"):
            defaults[entry.get("Extension", "").lower()] = entry.get("ContentType", "")

    def is_xml(filename: str) -> bool:
        uri = f"/{filename}"
        kind = overrides.get(uri.lower())
        if kind is None:
            kind = defaults.get(posixpath.splitext(uri)[1][1:].lower(), "")
        return kind.endswith("+xml") or kind in ("application/xml", "text/xml")

    return is_xml


def _unreadable(name: str, error: Exception) -> InputError:
    text = str(error)
    if isinstance(error, ValueError) and "is not a Word file" in text:
        # python-docx: "file ... is not a Word file, content type is '...'" (a template, say)
        kind = text.rsplit("content type is ", 1)[-1].strip("'")
        return InputError(
            f"{name}: is not a Word document (its main part is {kind});"
            " open it in Word and use Save As .docx"
        )
    return InputError(
        f"{name}: cannot be read as a Word document; open it in Word and save a copy"
        f" ({type(error).__name__}: {text})"
    )


def _places(
    document: Any, headers: list[tuple[str, Any]], comments: list[tuple[int, Any]]
) -> list[tuple[str, Any]]:
    """The parts that hold text, each with how a message places it: the main part, then each header
    and footer and each comment."""
    return [
        ("", document.element),
        *((f" in the {place}", part._element) for place, part in headers),
        *((f" in comment {number}", comment._element) for number, comment in comments),
    ]


def _more_than(limit: int, found: Iterable[Any]) -> bool:
    """Whether there are more than `limit` of them; no more than one more is looked at."""
    return sum(1 for _ in itertools.islice(found, limit + 1)) > limit


def _called(element: Any, tag: str, top: Any, what: str) -> str:
    """How a message names a paragraph or a table: by its number when it stands at the top of its
    part, as the facts are placed, and else by what holds it."""
    if element.getparent() is not top:
        return f"a {what} inside a table or a text box"
    return f"{what} {1 + sum(1 for _ in element.itersiblings(tag, preceding=True))}"


def _refuse_crowds(name: str, places: list[tuple[str, Any]]) -> None:
    """Refuse a part with more paragraphs and tables, a paragraph with more runs and links and a
    table with more cells than an honest document holds (`_MAX_BLOCKS`, `_MAX_RUNS`, `_MAX_CELLS`).
    It is the first thing done with the elements, and each count looks at no more than one element
    past its limit, so what is refused costs no more than what is allowed. A link is counted with
    the runs in it, and a table with the cells of the tables inside it."""
    for where, element in places:
        top = element.find(_BODY)  # the main part keeps its blocks in the body; the others do not
        top = element if top is None else top
        if _more_than(_MAX_BLOCKS, top.iterchildren(_PARAGRAPH, _TABLE)):
            raise InputError(
                f"{name}: holds more than {_MAX_BLOCKS:,} paragraphs and tables{where}; paste the"
                " part that is about the test into a plainer file and save again"
            )
        for table in element.iter(_TABLE):
            if _more_than(_MAX_CELLS, table.iter(_CELL)):
                raise InputError(
                    f"{name}: {_called(table, _TABLE, top, 'table')} holds more than"
                    f" {_MAX_CELLS:,} cells{where}; paste the part that is about the test into a"
                    " plainer file and save again"
                )
        for paragraph in element.iter(_PARAGRAPH):
            if _more_than(_MAX_RUNS, paragraph.iter(_RUN, _LINK)):
                raise InputError(
                    f"{name}: {_called(paragraph, _PARAGRAPH, top, 'paragraph')} holds more than"
                    f" {_MAX_RUNS:,} runs and links{where}; paste its text into a plainer file and"
                    " save again"
                )


def _refuse_unseen(name: str, document: Any, places: list[tuple[str, Any]]) -> None:
    """Refuse what python-docx would read wrongly or not at all, before anything is read."""
    root = document.element
    if marks := _TRACKED(root):
        raise InputError(
            f"{name}: contains tracked changes ({len(marks)} mark(s));"
            " accept or reject them in Word and save again"
        )
    for noun, find in _CANNOT_READ:
        if found := find(root):
            raise _cannot_read(name, noun, "", found)
    if wide := _WIDE_ROWS(root, limit=_MAX_GRID):
        raise InputError(
            f"{name}: has {len(wide)} table row(s) wider than the {_MAX_GRID} columns that Word"
            " allows; open the original in Word and save it as .docx"
        )
    styles = _styles(document)
    for where, element in places:
        if where and (found := _UNREAD(element)):
            raise _cannot_read(name, "table(s) or text box(es)", where, found)
        runs = [run for run in _hidden_runs(element, styles) if _words(run)]
        if runs:
            raise InputError(
                f"{name}: contains hidden text{where} ({len(runs)} piece(s), for example"
                f" {_words(runs[0])}); show the hidden text or delete it, and save again"
            )


def _cannot_read(name: str, noun: str, where: str, found: list[Any]) -> InputError:
    words = _words(found[0])
    return InputError(
        f"{name}: contains {len(found)} {noun}{where}{f' (for example {words})' if words else ''},"
        " which the reader cannot read; paste the content into a paragraph and save again"
    )


def _words(element: Any) -> str:
    """The first 40 characters of the text of an element, quoted, or "" when it holds none. The
    texts are looked up and not iterated: python-docx's own classes of a paragraph and of a run
    answer for the text beneath them, so iterating would give a text once for each."""
    text = _clean(" ".join(piece for piece in _PIECES(element) if piece.strip()))
    return repr(text[:40]) if text else ""


@dataclass(frozen=True)
class _Styles:
    hiding: frozenset[str]  # the ids of the styles whose text Word does not show
    paragraphs: frozenset[str]  # the ids of the paragraph styles
    default: str  # the id of the paragraph style of a paragraph that names none


def _styles(document: Any) -> _Styles:
    """What the reader asks of the styles of the file: which hide their text (the style says so
    itself, or the style that it is based on does and it does not switch the mark off again), which
    are paragraph styles, and which of them a paragraph is in when it names none: the last that
    says it is the default, as python-docx finds it, or else the one called Normal.

    Every style is settled once and the answer is kept for the styles that lead to it, so a chain of
    a hundred thousand styles costs a hundred thousand steps and not the square of that; a circle
    of styles ends where it meets itself."""
    listed = _STYLES(document.styles.element)
    styles = {style.get(_ID): style for style in listed}
    verdict: dict[str, bool] = {}
    for start in styles:
        way: dict[str, None] = {}  # the styles on the way up, in order, each seen once
        current = start
        hidden = False
        while current in styles and current not in way:
            if current in verdict:
                hidden = verdict[current]
                break
            way[current] = None
            if (vanish := styles[current].find("w:rPr/w:vanish", _NS)) is not None:
                hidden = _on(vanish)
                break
            parent = styles[current].find("w:basedOn", _NS)
            current = parent.get(_VAL, "") if parent is not None else ""
        verdict.update(dict.fromkeys(way, hidden))
    # A style with no type is a paragraph style.
    paragraphs = [style for style in listed if style.get(_TYPE, "paragraph") == "paragraph"]
    flagged = [style.get(_ID) for style in paragraphs if style.get(_DEFAULT) in ("1", "true", "on")]
    return _Styles(
        hiding=frozenset(style_id for style_id, hides in verdict.items() if hides),
        paragraphs=frozenset(style.get(_ID) for style in paragraphs),
        default=flagged[-1] if flagged else "Normal",
    )


def _hidden_runs(element: Any, styles: _Styles) -> list[Any]:
    """The runs of text that Word does not show: hidden in their own formatting, which wins, or by
    the style of the run or of its paragraph (the default style when the paragraph names none, or
    names one that the file does not define: Word and LibreOffice fall back to it).

    The style of a paragraph is settled when its first run is met and kept for its other runs, since
    finding it scans the children of the paragraph: asking again from every run costs the square of
    the runs of a paragraph, and a file of 40 KB holds a paragraph of 80,000. Only a thousand
    paragraphs are kept at a time, so that a file of a million paragraphs of one run does not keep
    them all alive: the runs of a paragraph come together, but for those of a text box inside one of
    its runs, so a paragraph that is met again after a thousand others costs one more scan.

    Not found, and read: text hidden by a table style, by the default character style, by the
    defaults of the document, by its colour or size, or in the web view only (w:webHidden), which
    Word shows in print layout."""
    hidden = []
    hides_text: dict[Any, bool] = {}  # by paragraph; None stands for a run that is in none
    held: dict[Any, Any] = {}  # the paragraph of the links and tags that the runs are in
    for run in _TEXT_RUNS(element):
        own = run.find("w:rPr/w:vanish", _NS)
        if own is not None:
            hides = _on(own)
        else:
            if len(held) >= _KEPT_PARAGRAPHS:
                held.clear()
            paragraph = _paragraph_of(run, held)
            if len(hides_text) >= _KEPT_PARAGRAPHS:
                hides_text.clear()
            if paragraph not in hides_text:
                style = _PARAGRAPH_STYLE(paragraph) if paragraph is not None else ""
                if style not in styles.paragraphs:
                    style = styles.default
                hides_text[paragraph] = style in styles.hiding
            hides = hides_text[paragraph] or _CHARACTER_STYLE(run) in styles.hiding
        if hides:
            hidden.append(run)
    return hidden


def _paragraph_of(run: Any, held: dict[Any, Any]) -> Any:
    """The paragraph that holds a run: the nearest w:p above it, so a run in a link, a smart tag, a
    field or a text box is in the paragraph that holds it; None for a run that is in none. Each
    element passed on the way is kept in `held` with its paragraph, so that the runs of one link or
    tag cost one walk between them and not the depth of the tag for each."""
    passed = []
    above = run.getparent()
    while above is not None and above.tag != _PARAGRAPH and above not in held:
        passed.append(above)
        above = above.getparent()
    paragraph = held.get(above, above)
    for element in passed:
        held[element] = paragraph
    return paragraph


def _on(mark: Any) -> bool:
    """An on/off mark of Word: present with no value or with 1, true or on means on."""
    return mark.get(_VAL, "1") not in ("0", "false", "off")


def _refuse_lost_text(name: str, lost: list[Any]) -> None:
    texts = [text for text in (_clean(t.text or "") for t in lost) if text]
    if texts:
        shown = ", ".join(repr(text[:40]) for text in texts[:3])
        raise InputError(
            f"{name}: contains {len(texts)} piece(s) of text the reader cannot locate"
            f" (for example {shown}); they are in a text box, content control, field or similar."
            " Move the text into the body and save again"
        )


def _refuse_notes(name: str, archive: zipfile.ZipFile) -> None:
    """Footnotes and endnotes are parts that python-docx has no way to read."""
    for kind in ("footnotes", "endnotes"):
        path = f"word/{kind}.xml"
        if path not in archive.namelist():
            continue
        # Word writes the part even when there is no note: its separators hold no text.
        tree = etree.fromstring(archive.read(path), _PARSER)
        if words := [word for t in _ANY_TEXT(tree) if (word := _clean(t.text or ""))]:
            raise InputError(
                f"{name}: has {kind} ({words[0][:40]!r} ...) that the reader does not read;"
                " move them into the body text and save again"
            )


def _clean(text: str) -> str:
    """What the reader keeps of a string: no-break spaces made ordinary, control and invisible
    format characters removed (a tab and a line break stay), the ends trimmed. The same rule as
    the CSV and text readers', so a number reads alike in a table of any of them."""
    spaced = text.replace("\N{NO-BREAK SPACE}", " ").replace("\N{NARROW NO-BREAK SPACE}", " ")
    kept = (c for c in spaced if c in "\n\t" or unicodedata.category(c) not in ("Cc", "Cf"))
    return "".join(kept).strip()


class _Collector:
    """The facts of one read, and the text elements that its walk has reached."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.facts: list[Fact] = []
        self.reached: set[Any] = set()  # the w:t elements that python-docx put into a text

    def add(self, location: str, label: str, text: str) -> Fact:
        try:
            value, unit = read_figure(text)
        except NumberFormatError as error:
            raise InputError(f"{self.name}: {location}: {error}") from error
        fact = Fact(
            label=label,
            text=text,
            file=self.name,
            location=location,
            trust="parsed",
            value=value,
            unit=unit,
        )
        self.facts.append(fact)
        if len(self.facts) > MAX_FACTS:  # counted as they are made: the rest is not read
            raise InputError(
                f"{self.name}: holds more than {MAX_FACTS:,} facts; the limit is {MAX_FACTS:,};"
                " split it, or pass only the part that is about the test"
            )
        return fact

    def text(self, paragraphs: list[Any]) -> str:
        """The cleaned text of paragraphs, one line each, noting the texts that went into it."""
        for paragraph in paragraphs:
            self.reached.update(_RUN_TEXT(paragraph._p))
        return _clean("\n".join(paragraph.text for paragraph in paragraphs))

    def table(self, table: Table, where: str) -> None:
        """Every cell once, where it starts, labelled as the CSV reader labels a cell: the text of
        the first row above it, and the first cell of its row when that is words. A table inside
        a cell follows the cell.

        The cells of a row are its own w:tc elements, never Row.cells (python-docx finds the cell
        above a merged cell one row at a time, so a column merged down costs the square of its
        height: 300 rows of 8 columns took about 45 seconds, and 1,000 rows ended in a recursion
        error) and never Table.cell(row, column) (when a row starts later or ends early it gives a
        cell of another row). A cell that continues a merge down is read as nothing, and its text,
        if it has any, is left over and refused. A cell spans as many columns as it says, and one at
        least: a span of none must not move the column number back.
        """
        header: dict[int, str] = {}  # the text of the first row, by grid column
        for number, row in enumerate(table.rows, start=1):
            column = row.grid_cols_before
            lead = ""  # the first cell of the row, when it is words: which row a number is on
            for index, tc in enumerate(row._tr.tc_lst):
                start = column + 1
                column += max(1, tc.grid_span)
                if tc.vMerge == "continue":
                    continue
                cell = _Cell(tc, table)
                text = self.text(cell.paragraphs)
                label = ""
                if number == 1:
                    header[start] = short_label(text)
                else:
                    label = header.get(start, "")
                    if lead:
                        label = f"{label} ({lead})".strip()
                if text:
                    fact = self.add(f"{where}row {number}, column {start}", label, text)
                    if index == 0 and fact.value is None:
                        lead = short_label(text)
                for nested, inner in enumerate(cell.tables, start=1):
                    self.table(inner, f"{where}row {number}, column {start} > table {nested}, ")
