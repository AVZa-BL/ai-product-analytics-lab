from p3 import *
rows = list(csv.reader(open(BASE / "retention.csv", encoding="utf-8")))
def colname(newname):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(rows[0][:6] + [newname]); w.writerows(r for r in rows[1:]); return buf.getvalue()
for name in ["platform", "(crossed)", "(total)"]:
    o = analyse(name, retention=colname(name))
    md = o["md"]
    i = md.index("## Not shown")
    print("=====", name)
    print("\n".join(l[:200] for l in md[i:].split("\n") if "reversal" in l or "segment" in l.lower()))
    q = o["requests"][0]
    print("schema split_by checks:", [c for c in q.schema["properties"]["sentences"]["items"]["properties"]["check"]["enum"] if c.startswith("split_by")])
    j = md.index("D1 retention of installs, D1\n")
    print(md[j:j+400])
