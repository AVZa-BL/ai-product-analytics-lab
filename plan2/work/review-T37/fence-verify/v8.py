import csv, io, sys
from v5 import run, rows
out=[rows[0]]+[[*r[:6], "all" if r[6]=="Android" else r[6]] for r in rows[1:]]
buf=io.StringIO(); csv.writer(buf,lineterminator="\n").writerows(out)
code,lines,md=run("segvalue_all",buf.getvalue())
print("exit",code); print("\n".join(l[:230] for l in lines[:6]))
