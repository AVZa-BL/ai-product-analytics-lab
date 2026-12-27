import io, sys, zipfile, copy
from pathlib import Path
from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
out = Path(sys.argv[1])
def save(d, name):
    b = io.BytesIO(); d.save(b); (out/name).write_bytes(b.getvalue())
# 1 tracked insertion + deletion
d = Document(); p = d.add_paragraph("kept ")
p._p.append(parse_xml(f'<w:ins {nsdecls("w")} w:id="1" w:author="a" w:date="2026-01-01T00:00:00Z"><w:r><w:t>inserted</w:t></w:r></w:ins>'))
p._p.append(parse_xml(f'<w:del {nsdecls("w")} w:id="2" w:author="a" w:date="2026-01-01T00:00:00Z"><w:r><w:delText>deleted</w:delText></w:r></w:del>'))
save(d, "tracked.docx")
# 2 hidden run
d = Document(); p = d.add_paragraph("shown "); r = p.add_run("hidden words"); r.font.hidden = True
save(d, "hidden.docx")
# 3 header text
d = Document(); d.add_paragraph("body text"); d.sections[0].header.paragraphs[0].text = "text in the header"
save(d, "header.docx")
# 4 comment
d = Document(); p = d.add_paragraph("commented text"); d.add_comment(p.runs, text="a comment text", author="x")
save(d, "comment.docx")
# 5 equation
d = Document(); p = d.add_paragraph("before equation ")
p._p.append(parse_xml('<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"><m:r><m:t>x=1</m:t></m:r></m:oMath>'))
save(d, "equation.docx")
# 6 zip bomb: document.xml of 30,000,000 bytes of text
d = Document(); d.add_paragraph("seed"); b = io.BytesIO(); d.save(b)
zin = zipfile.ZipFile(io.BytesIO(b.getvalue())); bomb = io.BytesIO()
with zipfile.ZipFile(bomb, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == "word/document.xml":
            data = data.replace(b"<w:t>seed</w:t>", b"<w:t>" + b"a" * 30_000_000 + b"</w:t>")
        zout.writestr(item, data)
(out/"bomb.docx").write_bytes(bomb.getvalue())
# 7 entity bomb / external entity in document.xml
ent = zipfile.ZipFile(io.BytesIO(b.getvalue())); eb = io.BytesIO()
with zipfile.ZipFile(eb, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in ent.infolist():
        data = ent.read(item.filename)
        if item.filename == "word/document.xml":
            data = b'<?xml version="1.0"?><!DOCTYPE d [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;&a;&a;">]>' + data.split(b"?>",1)[1].replace(b"seed", b"&b;")
        zout.writestr(item, data)
(out/"entity.docx").write_bytes(eb.getvalue())
# 8 pictures only
d = Document(); d.add_picture(io.BytesIO(bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010802000000907753de0000000c49444154789c63f8ffff3f0005fe02fe0def46b80000000049454e44ae426082")))
save(d, "pictures_only.docx")
