"""The Word reader: what a brief gives, and what it refuses. Files are built in `tests/word.py`."""

import io
import zipfile

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.readers import docx
from analyst_iv_diagnose.readers.docx import read_docx
from tests.word import word


def test_paragraphs_and_table_cells_are_facts_with_their_place_and_pictures_are_counted():
    read = read_docx(
        "brief.docx", word("DAU fell 8%.", "", "Next.", cells=("iOS", "-12%"), pictures=2)
    )

    assert [(f.location, f.text) for f in read.facts] == [
        ("paragraph 1", "DAU fell 8%."),
        ("paragraph 3", "Next."),
        ("table 1, row 1, column 1", "iOS"),
        ("table 1, row 1, column 2", "-12%"),
    ]
    assert {(f.file, f.trust, f.value) for f in read.facts} == {("brief.docx", "parsed", None)}
    assert read.pictures == 2


def archive(member: str, text: str) -> bytes:
    saved = io.BytesIO()
    with zipfile.ZipFile(saved, "w") as zipped:
        zipped.writestr(member, text)
    return saved.getvalue()


def body(*paragraphs: str) -> bytes:
    """A Word file whose paragraphs are given as the XML of their runs."""
    w = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    text = "".join(f"<w:p>{runs}</w:p>" for runs in paragraphs)
    xml = f"<w:document xmlns:w='{w}'><w:body>{text}</w:body></w:document>"
    return archive("word/document.xml", xml)


RUN = "<w:r><w:t>DAU fell 8%.</w:t></w:r>"


def damaged_stream() -> bytes:
    """A Word file whose text part is deflated and whose first compressed bytes are overwritten
    with a block type that deflate does not have, so that unzipping it raises zlib.error."""
    saved = io.BytesIO()
    with zipfile.ZipFile(saved, "w", zipfile.ZIP_DEFLATED) as zipped:
        zipped.writestr("word/document.xml", f"<w:document>{'DAU fell 8%. ' * 50}</w:document>")
    data = bytearray(saved.getvalue())
    start = 30 + len("word/document.xml")  # the local header, then the compressed stream
    data[start : start + 8] = b"\xff" * 8
    return bytes(data)


BOMB = (
    '<?xml version="1.0"?><!DOCTYPE d [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;&a;&a;">]>'
    "<w:document xmlns:w='http://schemas.openxmlformats.org/wordprocessingml/2006/main'>"
    "<w:body><w:p><w:r><w:t>&b;</w:t></w:r></w:p></w:body></w:document>"
)


@pytest.mark.parametrize(
    ("data", "fragment"),
    [
        (b"%PDF-1.7 not a zip", "does not start with the ZIP signature 'PK'"),
        (b"PK\x03\x04 cut off", "not a readable Word file"),
        (archive("word/other.xml", "x"), "not a readable Word file"),
        (archive("word/document.xml", "<w:document"), "not a readable Word file"),
        (archive("word/document.xml", BOMB), "not a readable Word file"),
        (damaged_stream(), "not a readable Word file"),
        (word(""), "has no text"),
        (body(f"<w:ins>{RUN}</w:ins>"), "has tracked changes"),
        (body(f"<w:del>{RUN}</w:del>"), "has tracked changes"),
        (body(f"{RUN}<w:r><w:rPr><w:vanish/></w:rPr><w:t>aside</w:t></w:r>"), "has hidden text"),
        (body(f"{RUN}<w:r><w:rPr><w:vanish w:val='1'/></w:rPr><w:t>aside</w:t></w:r>"), "hidden"),
    ],
    ids=[
        "not-a-zip",
        "cut-off",
        "no-document",
        "broken-xml",
        "entity-expansion",
        "damaged-stream",
        "empty",
        "tracked-insertion",
        "tracked-deletion",
        "hidden-text",
        "hidden-text-switched-on",
    ],
)
def test_a_file_that_is_not_a_word_brief_is_refused_with_the_fix(data, fragment):
    with pytest.raises(InputError, match=fragment):
        read_docx("brief.docx", data)


@pytest.mark.parametrize("value", ["0", "false", "off"])
def test_a_vanish_mark_that_is_switched_off_is_not_hidden_text(value):
    off = f"<w:r><w:rPr><w:vanish w:val='{value}'/></w:rPr><w:t>DAU fell 8%.</w:t></w:r>"

    assert [f.text for f in read_docx("brief.docx", body(off)).facts] == ["DAU fell 8%."]


def test_a_text_part_that_unzips_past_the_cap_is_refused_unread(monkeypatch):
    monkeypatch.setattr(docx, "MAX_PART", 100)

    with pytest.raises(InputError, match="text part is larger than 100 bytes"):
        read_docx("brief.docx", word("DAU fell 8%. " * 20))
