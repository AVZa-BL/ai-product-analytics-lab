from cells import *
n = 0; out = []
for sec, hdr, rows in tables():
    if "Pass" not in hdr: continue
    pi = hdr.index("Pass"); fi = hdr.index("Fail")
    for ln, cells in rows:
        for kind, idx in (("P", pi), ("F", fi)):
            n += 1
            for k, e in enumerate(cells[idx].split("<br>"), 1):
                out.append(f"[cell {n} L{ln} {sec} {cells[0]} {kind}{k}] {e}")
open("slots.txt", "w").write("\n".join(out) + "\n")
print(n, len(out))
