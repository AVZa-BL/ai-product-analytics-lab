from p3 import *
rows = list(csv.reader(open(BASE / "retention.csv", encoding="utf-8")))
def colname(newname):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(rows[0][:6] + [newname]); w.writerows(r for r in rows[1:]); return buf.getvalue()
for name in ["platform", "(crossed)", "(total)"]:
    o = analyse(name, retention=colname(name))
    md = o["md"]
    i = md.index("## Where")
    print("=====", name)
    print(md[i:i+1800])
    # retention section header lines
    j = md.index("## Retention")
    print(md[j:j+900])
