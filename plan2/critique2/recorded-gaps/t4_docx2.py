import sys
sys.path.insert(0,"copy")
exec(open("t4_docx.py").read().split("cases = {")[0])
body = "<w:sdt><w:sdtContent><w:p>"+r("Daily active players fell 8% week over week. iOS looks worst.")+"</w:p></w:sdtContent></w:sdt>"
try: print(read_docx("brief.docx", doc(body)))
except Exception as e: print(type(e).__name__, e)
from analyst_iv_diagnose.quotes import quote_in
t = read_docx("b.docx", doc("<w:p>"+r("Daily active players fell")+"<w:r><w:tab/></w:r>"+r("8% week over week")+"</w:p>")).facts[0].text
print(repr(t), quote_in(t, "Daily active players fell 8% week over week"))
