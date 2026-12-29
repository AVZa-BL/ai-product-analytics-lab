import io, zipfile, dataclasses
import pytest
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.ledger import Fact
from analyst_iv_diagnose.readers.docx import read_docx
from analyst_iv_diagnose.readers.table import read_table

W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'

def docx(body: str) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("word/document.xml", f"<w:document {W}><w:body>{body}</w:body></w:document>")
    return out.getvalue()

def run(t):
    return f"<w:r><w:t>{t}</w:t></w:r>"

def texts(body):
    return [f.text for f in read_docx("b.docx", docx(body)).facts]

def test_runs_of_a_paragraph_join_without_a_space_and_the_paragraphs_of_a_cell_with_a_line_break():
    # Word splits a paragraph into runs wherever the format or the spell-check changes, also inside a word
    assert texts(f"<w:p>{run('iO')}{run('S fell 12.0')}{run('7%')}</w:p>") == ["iOS fell 12.07%"]
    assert texts(f"<w:tbl><w:tr><w:tc><w:p>{run('iOS')}</w:p><w:p>{run('3.4')}</w:p></w:tc></w:tr></w:tbl>") == ["iOS\n3.4"]

def test_a_paragraph_text_is_cleaned_like_a_text_file():
    assert texts(f"<w:p>{run('fell 8\u00a0% week')}{run(chr(0x200b) + 'over')}</w:p>") == ["fell 8 % weekover"]

@pytest.mark.parametrize("sep, word", [(";", "semicolon"), ("\t", "tab"), ("|", "pipe")])
def test_other_delimiters_are_named(sep, word):
    with pytest.raises(InputError, match=f"looks {word}-separated"):
        read_table("t.csv", f"a{sep}b\n1{sep}2\n".encode())

def test_a_fact_cannot_be_changed():
    fact = Fact(label="", text="x", file="f", location="l", trust="parsed")
    with pytest.raises(dataclasses.FrozenInstanceError):
        fact.text = "y"

def test_a_document_with_no_body_has_no_text():
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("word/document.xml", f"<w:document {W}/>")
    with pytest.raises(InputError, match="has no text"):
        read_docx("b.docx", out.getvalue())
