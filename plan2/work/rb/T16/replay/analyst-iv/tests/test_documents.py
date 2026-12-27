import io
import zipfile
from pathlib import Path

import pytest

from analyst_iv.documents import ReadError, read_document

DOCX_BODY = (
    '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>'
    "<w:p><w:r><w:t>Control converts at 4.2%</w:t></w:r></w:p>"
    "<w:tbl><w:tr><w:tc><w:p><w:r><w:t>arm</w:t></w:r></w:p></w:tc>"
    "<w:tc><w:p><w:r><w:t>share</w:t></w:r></w:p></w:tc></w:tr></w:tbl>"
    "</w:body></w:document>"
)


def _docx(path: Path) -> Path:
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", DOCX_BODY)
    return path


def _corrupt_deflated_docx() -> bytes:
    # A deflated member whose compressed payload is overwritten with invalid deflate data.
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("word/document.xml", DOCX_BODY)
    raw = bytearray(buffer.getvalue())
    info = zipfile.ZipFile(io.BytesIO(bytes(raw))).getinfo("word/document.xml")
    start = info.header_offset + 30 + len(info.filename.encode())  # fixed local header, no extra
    raw[start : start + info.compress_size] = b"\xff" * info.compress_size
    return bytes(raw)


def test_text_docx_and_image_are_read(tmp_path):
    (tmp_path / "brief.md").write_text("Allocation is 50/50.", encoding="utf-8")
    text = read_document(tmp_path / "brief.md")
    assert (text.text, text.trust) == ("Allocation is 50/50.", "parsed")

    docx = read_document(_docx(tmp_path / "brief.docx"))
    assert "Control converts at 4.2%" in docx.text and "arm\tshare" in docx.text

    (tmp_path / "chart.png").write_bytes(b"\x89PNG\r\n")
    image = read_document(tmp_path / "chart.png")
    assert (image.trust, image.media_type, image.text) == ("read-from-image", "image/png", "")


@pytest.mark.parametrize(
    ("name", "content", "message"),
    [
        ("empty.md", b"   \n", "no text"),
        ("big.txt", b"x" * 200_001, "too large"),
        ("notes.xyz", b"data", "unsupported"),
        ("broken.docx", b"not a zip", "not a readable Word file"),
        ("corrupt.docx", _corrupt_deflated_docx(), "not a readable Word file"),
        ("latin.txt", b"\xff\xfe\x00bad", "UTF-8"),
        ("missing-file.txt", None, "cannot be read"),
    ],
)
def test_unreadable_documents_are_refused(tmp_path, name, content, message):
    path = tmp_path / name
    if content is not None:
        path.write_bytes(content)
    with pytest.raises(ReadError, match=message):
        read_document(path)


def test_a_word_file_with_an_entity_declaration_is_refused(tmp_path):
    # Security property: untrusted XML must not expand entities (XXE, billion laughs).
    hostile = (
        '<?xml version="1.0"?><!DOCTYPE d [<!ENTITY x "boom">]>'
        '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
        "<w:body><w:p><w:r><w:t>&x;</w:t></w:r></w:p></w:body></w:document>"
    )
    path = tmp_path / "hostile.docx"
    with zipfile.ZipFile(path, "w") as archive:
        archive.writestr("word/document.xml", hostile)
    with pytest.raises(ReadError, match="not a readable Word file"):
        read_document(path)
