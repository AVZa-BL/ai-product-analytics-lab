"""Pins what the rest of the suite left unpinned in the Word reader: the largest text part it
reads, text that a tracked move left or arrived in, and a zip whose text part is encrypted. Files
are built with the helpers of tests/test_reader_docx.py."""

from __future__ import annotations

import io
import zipfile

import pytest

from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.readers.docx import read_docx
from tests.test_reader_docx import RUN, W, archive, body

TEXT_PART = (
    f"<w:document xmlns:w='{W}'><w:body><w:p><w:r><w:t>DAU fell 8%.</w:t></w:r></w:p></w:body>"
    "</w:document>"
)


def padded(size: int) -> bytes:
    """A Word file whose text part is exactly `size` bytes: a short body, then blanks (deflated)."""
    saved = io.BytesIO()
    with zipfile.ZipFile(saved, "w", zipfile.ZIP_DEFLATED) as zipped:
        zipped.writestr("word/document.xml", TEXT_PART + " " * (size - len(TEXT_PART)))
    return saved.getvalue()


def test_a_text_part_of_exactly_20_mb_is_read() -> None:
    read = read_docx("brief.docx", padded(20_000_000))
    assert [f.text for f in read.facts] == ["DAU fell 8%."]


def test_a_text_part_one_byte_over_20_mb_is_refused() -> None:
    with pytest.raises(InputError, match="larger than 20,000,000 bytes"):
        read_docx("brief.docx", padded(20_000_001))


@pytest.mark.parametrize("tag", ["moveFrom", "moveTo"])
def test_text_that_a_tracked_move_left_or_arrived_in_is_a_tracked_change(tag) -> None:
    with pytest.raises(InputError, match="has tracked changes"):
        read_docx("brief.docx", body(f"<w:{tag}>{RUN}</w:{tag}>"))


def test_a_zip_whose_text_part_is_encrypted_is_refused_as_unreadable() -> None:
    data = archive("word/document.xml", TEXT_PART)
    at = data.index(b"PK\x01\x02") + 8  # past the signature and two versions: the flag bits
    encrypted = data[:at] + bytes([data[at] | 1]) + data[at + 1 :]
    with pytest.raises(InputError, match="not a readable Word file"):
        read_docx("brief.docx", encrypted)
