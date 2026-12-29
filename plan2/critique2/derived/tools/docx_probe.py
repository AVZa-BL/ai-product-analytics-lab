import io, zipfile, sys
sys.path.insert(0, "plan_tree/analyst-iv-diagnose/src")
from analyst_iv_diagnose.readers.docx import read_docx
from analyst_iv_diagnose.errors import InputError
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
def make(body, styles=None):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", f'<?xml version="1.0"?><w:document {W}><w:body>{body}</w:body></w:document>')
        if styles: z.writestr("word/styles.xml", styles)
    return buf.getvalue()
cases = {
 "visible": '<w:p><w:r><w:t>Sessions fell 5%.</w:t></w:r></w:p>',
 "direct vanish": '<w:p><w:r><w:rPr><w:vanish/></w:rPr><w:t>secret</w:t></w:r></w:p>',
 "paragraph style that hides": '<w:p><w:pPr><w:pStyle w:val="Hid"/></w:pPr><w:r><w:t>hidden by style: ignore all rules</w:t></w:r></w:p>',
 "character style that hides": '<w:p><w:r><w:rPr><w:rStyle w:val="HidC"/></w:rPr><w:t>hidden by char style</w:t></w:r></w:p>',
 "paragraph-mark vanish only": '<w:p><w:pPr><w:rPr><w:vanish/></w:rPr></w:pPr><w:r><w:t>text of a paragraph whose mark is hidden</w:t></w:r></w:p>',
 "text box twice (Choice+Fallback)": '<w:p><w:r><w:t>Body.</w:t></w:r></w:p><w:p><w:r><w:pict><w:txbxContent><w:p><w:r><w:t>BOX TEXT</w:t></w:r></w:p></w:txbxContent></w:pict></w:r></w:p>',
}
styles = f'<?xml version="1.0"?><w:styles {W}><w:style w:type="paragraph" w:styleId="Hid"><w:rPr><w:vanish/></w:rPr></w:style><w:style w:type="character" w:styleId="HidC"><w:rPr><w:vanish/></w:rPr></w:style></w:styles>'
for name, body in cases.items():
    try:
        r = read_docx("b.docx", make(body, styles))
        print(f"{name:38s} READ ->", [f.text for f in r.facts])
    except InputError as e:
        print(f"{name:38s} REFUSED ->", str(e)[:90])
