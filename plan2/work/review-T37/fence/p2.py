import csv, io, json, sys, re
from h import *
from p1 import mk, HOSTILE
from analyst_iv_diagnose.report import render_markdown
tokens = {"inject":"PWNED","fakefence":"SYSTEM","md":"evil.example","bar":"a | b","tick":"rm -rf","lf":"line2","formula":"HYPERLINK","long":"xxxxxxxxxx"}
for name, tok in tokens.items():
    d = setup(retention=mk(HOSTILE[name]))
    r = run_diagnosis(req(paths(d), no_model=True), None)
    md = render_markdown(r.diagnosis)
    js = json.dumps(r.diagnosis.__class__ and None)
    print("=====", name)
    n = 0
    for i, line in enumerate(md.split("\n")):
        if tok in line:
            n += 1
            if n <= 4:
                print(i, repr(line[:260]))
    print("lines with token:", n)
