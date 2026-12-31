"""The Word reader at its edges: the size of the text part, text that a tracked change moved, and a
zip whose text part is encrypted. Files are built with the helpers of tests/test_reader_docx.py."""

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


def encrypted(data: bytes) -> bytes:
    """The zip with the 'encrypted' flag set in the central directory entry of its one member."""
    at = data.index(b"PK\x01\x02") + 8  # the signature, two versions, then the flag bits
    return data[:at] + bytes([data[at] | 1]) + data[at + 1 :]


@pytest.mark.parametrize("size", [20_000_000, 20_000_001], ids=["at-the-cap", "one-past-the-cap"])
def test_the_text_part_may_be_the_20_mb_of_the_door_and_not_one_byte_more(size):
    data = padded(size)

    if size == 20_000_000:
        assert [f.text for f in read_docx("brief.docx", data).facts] == ["DAU fell 8%."]
    else:
        with pytest.raises(InputError, match="its text part is larger than 20,000,000 bytes"):
            read_docx("brief.docx", data)


@pytest.mark.parametrize("tag", ["moveFrom", "moveTo"])
def test_text_that_a_tracked_move_left_or_arrived_in_is_a_tracked_change(tag):
    with pytest.raises(InputError, match="has tracked changes"):
        read_docx("brief.docx", body(f"<w:{tag}>{RUN}</w:{tag}>"))


def test_a_zip_whose_text_part_is_encrypted_is_refused_with_the_fix():
    with pytest.raises(InputError, match="not a readable Word file"):
        read_docx("brief.docx", encrypted(archive("word/document.xml", TEXT_PART)))
