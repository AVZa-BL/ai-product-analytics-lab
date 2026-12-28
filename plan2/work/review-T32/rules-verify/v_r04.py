from vlib import *
R = rows("reasons")
FREE = next(r for r in R if r["id"]=="D16-free" and r["ok"])
T = FREE["text"]
F3="iOS 3.4 precedes the onset of iOS by 4 days"
def t2(new, cites=None):
    row = dict(FREE, text=T.replace(F3, new, 1))
    if cites is not None: row["cites"] = cites
    return row
show("base", FREE, True)
print("cites:", FREE["cites"])
show("A1 by 2 days", t2("iOS 3.4 precedes the onset of iOS by 2 days"), False)
show("A2 by 14 days", t2("iOS 3.4 precedes the onset of iOS by 14 days"), False)
show("A3 by 4 day", t2("iOS 3.4 precedes the onset of iOS by 4 day"), False)
show("A4 by 1 days", t2("iOS 3.4 precedes the onset of iOS by 1 days"), False)
show("A5 by 9 days", t2("iOS 3.4 precedes the onset of iOS by 9 days"), False)
show("A6 series total", t2("iOS 3.4 precedes the onset of the total by 4 days"), False)
show("A7 series Android", t2("iOS 3.4 precedes the onset of Android by 4 days"), False)
show("A8 right F3 but lag_start not cited (cite list without relation.lag_start)", dict(FREE), True)
print("-- same slips as a describes sentence (control: should be refused)")
D = next((r for r in rows("binding") if r["ok"] and "precedes the onset of" in r["text"]), None)
print(D and D["text"][:200], D and D["cites"])
