"""R2-02 size claim: a very long value in the log scope vs in the breakdown."""
import csv, io
from common import *

def write_log(d, rows):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(["start","end","kind","scope","rollout_share","text"])
    for r in rows: w.writerow(r)
    (d / "changelog.csv").write_text(buf.getvalue(), encoding="utf-8")

LONG = "Z" * 30000
d = workdir("v2c_log")
write_log(d, [("2026-11-19","","release",f"platform={LONG}","","Alpha build: x")])
p = prepare(request(d))
print("log scope 30000: gates None?", p.gates is None, [str(q)[:200] for q in p.questions][:2])

d = workdir("v2c_bd")
rows = list(csv.reader(open(d/"breakdown.csv")))
hdr, body = rows[0], rows[1:]
body = [[c.replace("Android", LONG) if i==1 else c for i,c in enumerate(r)] for r in body]
buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n"); w.writerow(hdr); w.writerows(body)
(d/"breakdown.csv").write_text(buf.getvalue(), encoding="utf-8")
write_log(d, [("2026-11-19","","release","platform=iOS","","Beta build: y")])
p = prepare(request(d))
print("breakdown value 30000: gates None?", p.gates is None, [str(q)[:200] for q in p.questions][:2])
