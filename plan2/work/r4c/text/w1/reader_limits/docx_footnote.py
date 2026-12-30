# A footnote and an endnote in their own parts (word/footnotes.xml, word/endnotes.xml): is their text read?
import io, zipfile
from analyst_iv_diagnose.readers.docx import read_docx
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
doc = (f'<?xml version="1.0"?><w:document {W}><w:body><w:p><w:r><w:t>DAU fell 8%.</w:t></w:r>'
       '<w:r><w:footnoteReference w:id="2"/></w:r><w:r><w:endnoteReference w:id="2"/></w:r></w:p></w:body></w:document>')
notes = lambda tag: (f'<?xml version="1.0"?><w:{tag}s {W}><w:{tag} w:id="2"><w:p><w:r><w:t>Footnote figure 31%.</w:t></w:r></w:p></w:{tag}></w:{tag}s>')
b = io.BytesIO()
with zipfile.ZipFile(b, "w") as z:
    z.writestr("word/document.xml", doc)
    z.writestr("word/footnotes.xml", notes("footnote"))
    z.writestr("word/endnotes.xml", notes("endnote"))
r = read_docx("brief.docx", b.getvalue())
print("footnote and endnote ->", [(f.location, f.text) for f in r.facts])
