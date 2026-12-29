import csv, io, time, datetime, sys
from h import *
from p3 import analyse
rows = list(csv.reader(open(BASE / "retention.csv", encoding="utf-8")))
def gen(nseg, ages=("1","7")):
    out = [rows[0]]
    d0 = datetime.date(2026, 11, 16)
    for k in range(14):
        day = (d0 + datetime.timedelta(days=k)).isoformat()
        for age in ages:
            out.append([day, day, age, "day", str(nseg*50), str(nseg*20), "all"])
            for s in range(nseg):
                out.append([day, day, age, "day", "50", "20", f"v{s}"])
    buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(out); return buf.getvalue()
if __name__ == "__main__":
    for n in (50, 300, 1500):
        t = time.time()
        o = analyse(f"nseg{n}", retention=gen(n))
        print("   %.1fs" % (time.time() - t), "model requests", len(o["requests"]))
