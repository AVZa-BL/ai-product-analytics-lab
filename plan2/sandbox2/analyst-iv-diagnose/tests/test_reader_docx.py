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


W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


def document(inner: str) -> bytes:
    """A Word file whose body is the given XML."""
    return archive(
        "word/document.xml", f"<w:document xmlns:w='{W}'><w:body>{inner}</w:body></w:document>"
    )


def body(*paragraphs: str) -> bytes:
    """A Word file whose paragraphs are given as the XML of their runs."""
    return document("".join(f"<w:p>{runs}</w:p>" for runs in paragraphs))


def run(text: str) -> str:
    return f"<w:r><w:t xml:space='preserve'>{text}</w:t></w:r>"


def element(tag: str) -> str:
    """A run that holds only the element a tab, a break or a hyphen is written as."""
    return f"<w:r><w:{tag}/></w:r>"


def para(*runs: str) -> str:
    return f"<w:p>{''.join(runs)}</w:p>"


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
        (archive("word/document.xml", f"<w:document xmlns:w='{W}'/>"), "has no text"),
        (body(f"<w:ins>{RUN}</w:ins>"), "has tracked changes"),
        (body(f"<w:del>{RUN}</w:del>"), "has tracked changes"),
        (body(f"{RUN}<w:r><w:rPr><w:vanish/></w:rPr><w:t>aside</w:t></w:r>"), "has hidden text"),
        (body(f"{RUN}<w:r><w:rPr><w:vanish w:val='1'/></w:rPr><w:t>aside</w:t></w:r>"), "hidden"),
        (body(f"{RUN}<w:r><w:rPr><w:specVanish/></w:rPr><w:t>aside</w:t></w:r>"), "hidden text"),
        (body(f"{RUN}<w:r><w:rPr><w:webHidden/></w:rPr><w:t>aside</w:t></w:r>"), "hidden text"),
        (body(f"<w:pPr><w:rPr><w:vanish/></w:rPr></w:pPr>{RUN}"), "has hidden text"),
    ],
    ids=[
        "not-a-zip",
        "cut-off",
        "no-document",
        "broken-xml",
        "entity-expansion",
        "damaged-stream",
        "empty",
        "no-body",
        "tracked-insertion",
        "tracked-deletion",
        "hidden-text",
        "hidden-text-switched-on",
        "hidden-spec-vanish",
        "hidden-web-hidden",
        "hidden-paragraph-mark",
    ],
)
def test_a_file_that_is_not_a_word_brief_is_refused_with_the_fix(data, fragment):
    with pytest.raises(InputError, match=fragment):
        read_docx("brief.docx", data)


@pytest.mark.parametrize("value", ["0", "false", "off"])
@pytest.mark.parametrize("mark", ["vanish", "specVanish", "webHidden"])
def test_a_hidden_text_mark_that_is_switched_off_is_not_hidden_text(mark, value):
    off = f"<w:r><w:rPr><w:{mark} w:val='{value}'/></w:rPr><w:t>DAU fell 8%.</w:t></w:r>"

    assert [f.text for f in read_docx("brief.docx", body(off)).facts] == ["DAU fell 8%."]


@pytest.mark.parametrize(
    ("runs", "text"),
    [
        # Word starts a new run at every change of format or of spelling, also inside a word.
        pytest.param(
            run("iO") + run("S fell 12.0") + run("7%"),
            "iOS fell 12.07%",
            id="runs-of-one-word-are-joined-without-a-space",
        ),
        pytest.param(
            run("fell 8\u00a0% week") + run("\u200bover"),
            "fell 8 % weekover",
            id="the-text-is-cleaned-like-a-text-file",
        ),
        pytest.param(
            run("Daily active players fell") + element("tab") + run("8% week over week"),
            "Daily active players fell 8% week over week",
            id="tab",
        ),
        pytest.param(run("fell") + element("ptab") + run("8%"), "fell 8%", id="positional-tab"),
        pytest.param(
            run("Daily active players fell 8% week over week.")
            + element("br")
            + run("iOS looks worst."),
            "Daily active players fell 8% week over week. iOS looks worst.",
            id="line-break",
        ),
        pytest.param(run("fell") + element("cr") + run("8%"), "fell 8%", id="carriage-return"),
        pytest.param(
            run("week") + element("noBreakHyphen") + run("over") + run("-week"),
            "week-over-week",
            id="non-breaking-hyphen",
        ),
    ],
)
def test_what_a_paragraph_reads_as_is_what_a_person_sees(runs, text):
    assert [f.text for f in read_docx("brief.docx", document(para(runs))).facts] == [text]


@pytest.mark.parametrize(
    ("xml", "facts"),
    [
        pytest.param(
            "<w:tbl><w:tr><w:tc>" + para(run("iOS")) + para(run("3.4")) + "</w:tc></w:tr></w:tbl>",
            [("table 1, row 1, column 1", "iOS\n3.4")],
            id="the-paragraphs-of-a-cell-are-told-apart",
        ),
        pytest.param(
            "<w:tbl><w:tr><w:tc>"
            + para(run("iOS"))
            + "<w:p><w:pPr><w:tabs><w:tab w:val='decimal' w:pos='720'/></w:tabs></w:pPr>"
            + run("3.4")
            + "</w:p></w:tc></w:tr></w:tbl>",
            [("table 1, row 1, column 1", "iOS\n3.4")],
            id="the-tab-stops-of-a-paragraph-are-no-tabs",
        ),
        # A brief or a part of it can sit in a content control, and one in another.
        pytest.param(
            para(run("Before."))
            + "<w:sdt><w:sdtPr/><w:sdtContent>"
            + para(run("In one."))
            + para(run("In two."))
            + "</w:sdtContent></w:sdt>"
            + para(run("After.")),
            [
                ("paragraph 1", "Before."),
                ("paragraph 2", "In one."),
                ("paragraph 3", "In two."),
                ("paragraph 4", "After."),
            ],
            id="a-content-control-of-the-body",
        ),
        pytest.param(
            "<w:sdt><w:sdtContent><w:sdt><w:sdtContent><w:tbl><w:tr><w:tc>"
            + para(run("iOS"))
            + "</w:tc></w:tr></w:tbl>"
            + para(run("Next."))
            + "</w:sdtContent></w:sdt></w:sdtContent></w:sdt>",
            [("table 1, row 1, column 1", "iOS"), ("paragraph 1", "Next.")],
            id="content-controls-inside-each-other-hold-a-table-and-a-paragraph",
        ),
        pytest.param(
            "<w:tbl><w:sdt><w:sdtContent><w:tr><w:sdt><w:sdtContent><w:tc>"
            + para(run("iOS"))
            + "</w:tc></w:sdtContent></w:sdt><w:tc>"
            + para(run("-12%"))
            + "</w:tc></w:tr></w:sdtContent></w:sdt></w:tbl>",
            [("table 1, row 1, column 1", "iOS"), ("table 1, row 1, column 2", "-12%")],
            id="a-row-and-a-cell-in-a-content-control",
        ),
    ],
)
def test_the_body_is_read_through_content_controls_and_a_cell_keeps_its_paragraphs(xml, facts):
    read = read_docx("brief.docx", document(xml))

    assert [(f.location, f.text) for f in read.facts] == facts


def test_a_text_part_that_unzips_past_the_cap_is_refused_unread(monkeypatch):
    monkeypatch.setattr(docx, "MAX_PART", 100)

    with pytest.raises(InputError, match="text part is larger than 100 bytes"):
        read_docx("brief.docx", word("DAU fell 8%. " * 20))
