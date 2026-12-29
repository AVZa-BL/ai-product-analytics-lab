import sys, io, zipfile
sys.path.insert(0,"copy")
from analyst_iv_diagnose.readers.docx import read_docx
W='xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
def doc(body):
    b=io.BytesIO()
    with zipfile.ZipFile(b,"w") as z: z.writestr("word/document.xml", f"<w:document {W}><w:body>{body}</w:body></w:document>")
    return b.getvalue()
def r(t): return f"<w:r><w:t xml:space='preserve'>{t}</w:t></w:r>"
cases = {
 "split runs mid number": f"<w:p>{r('Daily active players fell ')}{r('8')}{r('% week ')}{r('over week')}</w:p>",
 "tab between words": "<w:p>"+r("Daily active players fell")+"<w:r><w:tab/></w:r>"+r("8% week over week")+"</w:p>",
 "soft line break (shift-enter)": "<w:p>"+r("Daily active players fell 8% week over week.")+"<w:r><w:br/></w:r>"+r("iOS looks worst.")+"</w:p>",
 "no-break hyphen": "<w:p>"+r("week")+"<w:r><w:noBreakHyphen/></w:r>"+r("over")+r("-week")+"</w:p>",
 "content control at body level": "<w:sdt><w:sdtContent><w:p>"+r("Brief: iOS looks worst")+"</w:p></w:sdtContent></w:sdt><w:p>"+r("Other paragraph")+"</w:p>",
 "table cell two paragraphs": "<w:tbl><w:tr><w:tc><w:p>"+r("iOS")+"</w:p><w:p>"+r("3.4")+"</w:p></w:tc></w:tr></w:tbl>",
 "nested table": "<w:tbl><w:tr><w:tc><w:tbl><w:tr><w:tc><w:p>"+r("inner")+"</w:p></w:tc></w:tr></w:tbl><w:p>"+r("outer")+"</w:p></w:tc></w:tr></w:tbl>",
 "nbsp in a number": "<w:p>"+r("fell 8\u00a0% week")+"</w:p>",
}
for k,body in cases.items():
    try:
        res = read_docx("brief.docx", doc(body))
        print(f"{k:34} -> {[f.text for f in res.facts]}")
    except Exception as e:
        print(f"{k:34} -> {type(e).__name__}: {e}")
