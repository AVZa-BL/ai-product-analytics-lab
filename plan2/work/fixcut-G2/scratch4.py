import io, zipfile, struct, sys
sys.dont_write_bytecode = True
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from analyst_iv_diagnose.readers.docx import read_docx
saved = io.BytesIO()
with zipfile.ZipFile(saved, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("word/document.xml", "<w:document>" + "DAU fell 8%. " * 50 + "</w:document>")
raw = bytearray(saved.getvalue())
name = b"word/document.xml"
# 1. garbage block type
a = bytearray(raw); s = 30 + len(name); a[s:s+8] = b"\xff"*8
try: read_docx("b.docx", bytes(a))
except BaseException as e: print("1", type(e).__mro__[:2], e)
# 2. central directory compress_size reduced (stream ends early)
b = bytearray(raw)
cd = b.rindex(b"PK\x01\x02")
csize = struct.unpack_from("<I", b, cd + 20)[0]
struct.pack_into("<I", b, cd + 20, csize - 5)
try: read_docx("b.docx", bytes(b))
except BaseException as e: print("2", type(e).__mro__[:2], e)
