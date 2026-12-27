"""The Word reader: what a brief gives, and what it refuses. Files are built in `tests/word.py`."""

import io
import zipfile

import pytest

from analyst_iv_diagnose.errors import InputError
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
        (word(""), "has no text"),
    ],
    ids=["not-a-zip", "cut-off", "no-document", "broken-xml", "entity-expansion", "empty"],
)
def test_a_file_that_is_not_a_word_brief_is_refused_with_the_fix(data, fragment):
    with pytest.raises(InputError, match=fragment):
        read_docx("brief.docx", data)
