from cells import *
tot_ex = 0; tcell = 0
for sec, hdr, rows in tables():
    if "Pass" not in hdr: continue
    pi = hdr.index("Pass"); fi = hdr.index("Fail")
    for ln, cells in rows:
        label = cells[0]
        for kind, idx in (("P", pi), ("F", fi)):
            ex = cells[idx].split("<br>")
            tcell += 1; tot_ex += len(ex)
            print(f"{sec} L{ln} {label[:30]:30} {kind} n={len(ex)}  " + " || ".join(e[:50] for e in ex))
print("cells", tcell, "examples (br-split)", tot_ex)
