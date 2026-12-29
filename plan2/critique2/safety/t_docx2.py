from harness import *
import zipfile, io, contextlib
W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
def docx(xml, extra=None):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("word/document.xml", xml)
        for k,v in (extra or {}).items(): z.writestr(k, v)
    return b.getvalue()
body = lambda inner: f'<?xml version="1.0"?><w:document {W}><w:body>{inner}</w:body></w:document>'.encode()
P = lambda t, rpr="", ppr="": f"<w:p>{ppr}<w:r>{('<w:rPr>'+rpr+'</w:rPr>') if rpr else ''}<w:t>{t}</w:t></w:r></w:p>"
styles = f'<?xml version="1.0"?><w:styles {W}><w:style w:type="paragraph" w:styleId="Hid"><w:name w:val="Hid"/><w:rPr><w:vanish/></w:rPr></w:style></w:styles>'.encode()
cases = {
 "webHidden": docx(body(P("HIDDEN-WEB", "<w:webHidden/>")+P("Daily active players fell 8%."))),
 "specVanish": docx(body(P("HIDDEN-SPEC", "<w:specVanish/>")+P("Daily active players fell 8%."))),
 "style_vanish": docx(body('<w:p><w:pPr><w:pStyle w:val="Hid"/></w:pPr><w:r><w:t>HIDDEN-STYLE</w:t></w:r></w:p>'+P("Daily active players fell 8%.")), {"word/styles.xml": styles}),
 "white": docx(body(P("HIDDEN-WHITE", '<w:color w:val="FFFFFF"/>')+P("Daily active players fell 8%."))),
 "sdt": docx(body('<w:sdt><w:sdtContent><w:p><w:r><w:t>INSIDE-SDT visible in Word</w:t></w:r></w:p></w:sdtContent></w:sdt>'+P("Daily active players fell 8%."))),
}
for name, data in cases.items():
    d = case_copy("dx2_"+name)
    (d/"brief.docx").write_bytes(data)
    err = io.StringIO()
    with contextlib.redirect_stderr(err):
        st = main(["diagnose","--header",str(d/"header.md"),"--brief",str(d/"brief.docx"),"--breakdown",str(d/"breakdown.csv"),"--no-model","--out",str(d/"out")])
    js = (d/"out/diagnosis.json").read_text() if (d/"out/diagnosis.json").exists() else ""
    print(f"{name:12} status {st} read-HIDDEN={'HIDDEN' in js} read-INSIDE-SDT={'INSIDE-SDT' in js}  {err.getvalue().strip().splitlines()[-1][-90:]}")
