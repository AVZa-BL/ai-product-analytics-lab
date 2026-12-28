import sys, os, json, zipfile, struct; sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(__file__))
from h import case, cli
# 1. header windows in year 0001
d = case("r5a")
h = (d/"header.md").read_text()
h = h.replace("current: 2026-11-23..2026-11-29","current: 0001-01-01..0001-01-07").replace("base: 2026-11-16..2026-11-22","base: 0001-01-01..0001-01-07")
(d/"header.md").write_text(h)
code,out,err = cli("diagnose","--header",d/"header.md","--breakdown",d/"breakdown.csv","--no-model","--out",d/"out")
print("1. year 0001 windows: exit", code); print("  ", err.strip().splitlines()[-1][:200])
# 1b. base only in year 0001 while current is 0001-01-08.. (a plausible valid pair at the edge)
d = case("r5b")
h = (d/"header.md").read_text()
h = h.replace("current: 2026-11-23..2026-11-29","current: 0001-01-08..0001-01-14").replace("base: 2026-11-16..2026-11-22","base: 0001-01-01..0001-01-07")
(d/"header.md").write_text(h)
code,out,err = cli("diagnose","--header",d/"header.md","--breakdown",d/"breakdown.csv","--no-model","--out",d/"out")
print("1b. 0001-01-08 vs 0001-01-01: exit", code); print("  ", err.strip().splitlines()[-1][:200])
# 2. docx with a corrupt deflate stream: take a real minimal docx and corrupt the compressed bytes
import io
d = case("r5c")
buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="xml" ContentType="application/xml"/></Types>')
    z.writestr("word/document.xml", '<?xml version="1.0"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>' + "Daily active players fell 8% week over week. "*200 + '</w:t></w:r></w:p></w:body></w:document>')
raw = bytearray(buf.getvalue())
# find the local file header of word/document.xml and corrupt a few bytes of its deflate data
i = raw.find(b"word/document.xml")
start = i + len(b"word/document.xml")
for k in range(start+8, start+24): raw[k] ^= 0xFF
(d/"brief.docx").write_bytes(bytes(raw))
code,out,err = cli("diagnose","--header",d/"header.md","--brief",d/"brief.docx","--breakdown",d/"breakdown.csv","--no-model","--out",d/"out")
print("2. corrupt deflate docx: exit", code); print("  ", err.strip().splitlines()[-1][:200])
# control: truncated zip
(d/"brief2.docx").write_bytes(bytes(raw[:200]))
code,out,err = cli("diagnose","--header",d/"header.md","--brief",d/"brief2.docx","--breakdown",d/"breakdown.csv","--no-model","--out",d/"out2")
print("2b. truncated docx: exit", code); print("  ", err.strip().splitlines()[-1][:200])
