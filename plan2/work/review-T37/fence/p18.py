import csv, io, time, datetime, sys
from h import *
from p3 import analyse
def gen(ncols, nvals=2, ages=("1",)):
    hdr = ["cohort_start","cohort_end","age","age_unit","cohort_size","retained"] + [f"c{i}" for i in range(ncols)]
    out = [hdr]
    d0 = datetime.date(2026, 11, 16)
    for k in range(14):
        day = (d0 + datetime.timedelta(days=k)).isoformat()
        for age in ages:
            out.append([day, day, age, "day", str(100*nvals), "40"] + ["all"]*ncols)
            for c in range(ncols):
                for v in range(nvals):
                    row = [day, day, age, "day", "100", "40"] + ["all"]*ncols
                    row[6+c] = f"v{v}"
                    out.append(row)
    buf = io.StringIO(); csv.writer(buf, lineterminator="\n").writerows(out); return buf.getvalue()
for n in (20, 80, 300):
    t = time.time()
    o = analyse(f"cols{n}", retention=gen(n))
    print("   %.1fs" % (time.time() - t))
