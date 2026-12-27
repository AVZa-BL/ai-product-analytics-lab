"""A Word file built by hand, so that no Word library is needed to test the reader."""

import io
import zipfile


def word(*paragraphs: str, cells: tuple[str, ...] = (), pictures: int = 0) -> bytes:
    """A Word file: the paragraphs, then a table of one row of these cells, then the pictures."""
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    a = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
    body = "".join(f"<w:p><w:r><w:t>{text}</w:t></w:r></w:p>" for text in paragraphs)
    if cells:
        row = "".join(f"<w:tc><w:p><w:r><w:t>{text}</w:t></w:r></w:p></w:tc>" for text in cells)
        body += f"<w:tbl><w:tr>{row}</w:tr></w:tbl>"
    body += "<w:p><w:r><w:drawing><a:blip/></w:drawing></w:r></w:p>" * pictures
    saved = io.BytesIO()
    with zipfile.ZipFile(saved, "w") as archive:
        archive.writestr(
            "word/document.xml", f"<w:document {w} {a}><w:body>{body}</w:body></w:document>"
        )
    return saved.getvalue()
