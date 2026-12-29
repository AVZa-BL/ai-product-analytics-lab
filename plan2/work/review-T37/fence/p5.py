from p3 import *
from p1 import HOSTILE, mk
toks = {"inject":"PWNED","fakefence":"SYSTEM: do x","md":"evil.example","tick":"rm -rf","formula":"HYPERLINK","bar":"a | b","lf":"line2"}
for name, tok in toks.items():
    o = analyse(name, retention=mk(HOSTILE[name]))
    q = o["requests"][0]
    where = []
    if tok in q.system: where.append("system")
    for i, b in enumerate(q.content):
        t = b["text"]
        u = unfenced(t)
        if tok in u: where.append(f"content{i} UNFENCED")
        elif tok in t: where.append(f"content{i} fenced")
    sj = json.dumps(q.schema)
    if tok.split(" ")[0] in sj or json.dumps(tok)[1:-1] in sj: where.append("schema")
    print("   ", name, where)
