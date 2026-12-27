import io, sys
from pathlib import Path
from docx import Document
out = Path(sys.argv[1])
PICTURE = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010802000000907753de0000000c49444154789c63f8ffff3f0005fe02fe0def46b80000000049454e44ae426082")
def word(*paragraphs, cells=(), pictures=0):
    d = Document()
    for t in paragraphs: d.add_paragraph(t)
    if cells:
        row = d.add_table(rows=1, cols=len(cells)).rows[0]
        for c, t in zip(row.cells, cells, strict=True): c.text = t
    for _ in range(pictures): d.add_picture(io.BytesIO(PICTURE))
    b = io.BytesIO(); d.save(b); return b.getvalue()
(out/"old_test.docx").write_bytes(word("Installs fell on iOS after the 5.2 release.","The onboarding changed in 5.2.",cells=("iOS","1,021"),pictures=2))
(out/"one.docx").write_bytes(word("One paragraph."))
(out/"pic1.docx").write_bytes(word("DAU fell 8% week over week.", pictures=1))
(out/"notword.docx").write_bytes(b"not a word file")
# richer: empty paragraph, merged cells, a table between paragraphs, nbsp, a tab, hyperlink text
d = Document()
d.add_paragraph("first")
d.add_paragraph("")
t = d.add_table(rows=2, cols=3)
t.cell(0,0).merge(t.cell(0,1)); t.cell(0,0).text = "merged"; t.cell(0,2).text="c3"
t.cell(1,0).text="a\u00a0b"; t.cell(1,1).text="b"; t.cell(1,2).text="1,021"
p = d.add_paragraph("tab\there")
d.add_paragraph("after table")
b = io.BytesIO(); d.save(b); (out/"rich.docx").write_bytes(b.getvalue())
