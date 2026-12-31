import os, sys; sys.path.insert(0, os.getcwd())
import re
from analyst_iv_diagnose import inputs as I
from tests.case_data import file_set
files = file_set("A")
inp = I.read_inputs({r: p for r, p in files.items() if r in ("header", "brief", "breakdown")})
s = repr(inp)
print(len(s)); print(re.findall(r"0x[0-9a-f]+", s)[:5]); print(s[:200])
print(re.findall(r"/tmp[^'\" ,)]*", s)[:3])
