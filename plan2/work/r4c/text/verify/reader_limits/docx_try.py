import io, zipfile
from analyst_iv_diagnose.readers.docx import read_docx
from analyst_iv_diagnose.errors import InputError
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:mc="http://schemas.openxmlformats.org/markup-compatibility/2006" '
      'xmlns:wps="http://schemas.microsoft.com/office/word/2010/wordprocessingShape" '
      'xmlns:v="urn:schemas-microsoft-com:vml"')
def doc(body):
    xml = f'<?xml version="1.0"?><w:document {NS}><w:body>{body}</w:body></w:document>'
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("word/document.xml", xml)
    return b.getvalue()
def run(label, body):
    try:
        r = read_docx("brief.docx", doc(body))
        print(label, "->", [(f.location, f.text) for f in r.facts])
    except InputError as e:
        print(label, "-> REFUSED:", e)
# TOC entry shaped as Word writes it: tab and page number runs carry webHidden (shape from memory of the format; not a Word-written file)
toc = ('<w:p><w:pPr><w:pStyle w:val="TOC1"/></w:pPr><w:r><w:t>Introduction</w:t></w:r>'
       '<w:r><w:rPr><w:webHidden/></w:rPr><w:tab/></w:r>'
       '<w:r><w:rPr><w:webHidden/></w:rPr><w:t>3</w:t></w:r></w:p>'
       '<w:p><w:r><w:t>Installs fell 8% week over week.</w:t></w:r></w:p>')
run("toc-with-webHidden", toc)
# vanish via style only (style part not in this file; run names a style): read
run("style-hidden-run", '<w:p><w:r><w:rPr><w:rStyle w:val="Hidden"/></w:rPr><w:t>secret 12%</w:t></w:r><w:r><w:t> shown</w:t></w:r></w:p>')
# white text
run("white-text", '<w:p><w:r><w:rPr><w:color w:val="FFFFFF"/></w:rPr><w:t>white 12%</w:t></w:r></w:p>')
# tiny text
run("tiny-text", '<w:p><w:r><w:rPr><w:sz w:val="2"/></w:rPr><w:t>tiny 12%</w:t></w:r></w:p>')
# text box as Word writes it: AlternateContent Choice and Fallback, text twice
tb = ('<w:p><w:r><w:t>Before. </w:t></w:r><w:r><mc:AlternateContent><mc:Choice><w:drawing><wps:txbx><w:txbxContent>'
      '<w:p><w:r><w:t>Box figure 9%</w:t></w:r></w:p></w:txbxContent></wps:txbx></w:drawing></mc:Choice>'
      '<mc:Fallback><w:pict><v:textbox><w:txbxContent><w:p><w:r><w:t>Box figure 9%</w:t></w:r></w:p></w:txbxContent></v:textbox></w:pict></mc:Fallback>'
      '</mc:AlternateContent></w:r><w:r><w:t> After.</w:t></w:r></w:p>')
run("text-box-twice", tb)
# vanish with val=1 explicit and in a text box
run("vanish-plain", '<w:p><w:r><w:rPr><w:vanish/></w:rPr><w:t>h</w:t></w:r></w:p><w:p><w:r><w:t>x</w:t></w:r></w:p>')
