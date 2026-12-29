import sys, random
from pathlib import Path
sys.path.insert(0,'.')
from tests.case_data import file_set
def build(C, V, tag, ages=(1,), days=14):
    random.seed(7)
    fs = dict(file_set("B"))
    cols = [f"seg{j:02d}" for j in range(C)]
    d = Path("hostile")/tag; d.mkdir(parents=True, exist_ok=True)
    out = [",".join(["cohort_start","cohort_end","age","age_unit","cohort_size","retained", *cols])]
    import datetime as dt
    start = dt.date(2026,11,16)
    for n in range(days):
        day = (start + dt.timedelta(days=n)).isoformat()
        for age in ages:
            total = 6000 + 17*n
            ret_total = 0
            rows = []
            for j, c in enumerate(cols):
                rem = total
                for k in range(V):
                    size = total // V if k < V-1 else rem
                    rem -= size
                    ret = int(size * (0.33 + 0.01*((j+k) % 7)))
                    vals = ["all"]*C; vals[j] = f"v{k:02d}"
                    rows.append((size, ret, vals))
            # all row: retained = sum of the first column's parts
            first = [r for r in rows if r[2][0] != "all"]
            allret = sum(r[1] for r in first)
            out.append(",".join([day, day, str(age), "day", str(total), str(allret), *(["all"]*C)]))
            # make other columns consistent: retained of each column's parts must add to allret
            for j in range(C):
                part = [r for r in rows if r[2][j] != "all"]
                diff = allret - sum(r[1] for r in part)
                part[-1] = (part[-1][0], part[-1][1] + diff, part[-1][2])
                for size, ret, vals in part:
                    out.append(",".join([day, day, str(age), "day", str(size), str(ret), *vals]))
    (d/"retention.csv").write_text("\n".join(out)+"\n")
    fs["retention"] = d/"retention.csv"
    return fs
