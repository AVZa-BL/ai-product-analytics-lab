import csv, io, json, sys, re, traceback
from h import *
from p3 import analyse
from p8 import analyse2
rows = list(csv.reader(open(BASE / "retention.csv", encoding="utf-8")))
def write(rs, hdr=None):
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n"); w.writerow(hdr or rows[0]); w.writerows(rs); return buf.getvalue()
def edit(fn):
    out = []
    for i, r in enumerate(rows[1:]):
        r = list(r); fn(i, r); out.append(r)
    return write(out)
cases = {}
cases["age_huge_undeclared"] = edit(lambda i, r: r.__setitem__(2, "999999999999999") if r[2] == "7" else None)
cases["age_huge_week"] = edit(lambda i, r: (r.__setitem__(2, "999999999999999"), r.__setitem__(3, "week")) if r[2] == "7" else None)
cases["size_huge"] = edit(lambda i, r: (r.__setitem__(4, "999999999999999"), r.__setitem__(5, "500000000000000")) if r[2] == "1" and r[6] != "all" else None)
cases["size_zero"] = edit(lambda i, r: (r.__setitem__(4, "0"), r.__setitem__(5, "0")) if r[0] == "2026-11-24" else None)
cases["size_zero_all"] = edit(lambda i, r: (r.__setitem__(4, "0"), r.__setitem__(5, "0")))
cases["retained_gt"] = edit(lambda i, r: r.__setitem__(5, "99999") if i == 3 else None)
cases["negative"] = edit(lambda i, r: r.__setitem__(5, "-5") if i == 3 else None)
cases["plus"] = edit(lambda i, r: r.__setitem__(5, "+5") if i == 3 else None)
cases["fullwidth"] = edit(lambda i, r: r.__setitem__(5, "\uff15\uff10") if i == 3 else None)
cases["underscore"] = edit(lambda i, r: r.__setitem__(5, "1_0") if i == 3 else None)
cases["future_date"] = edit(lambda i, r: (r.__setitem__(0, "2999-01-01"), r.__setitem__(1, "2999-01-01")) if i == 3 else None)
cases["year0"] = edit(lambda i, r: (r.__setitem__(0, "0001-01-01"), r.__setitem__(1, "0001-01-01")) if i == 3 else None)
cases["notiso"] = edit(lambda i, r: r.__setitem__(0, "11/16/2026") if i == 3 else None)
cases["age0"] = edit(lambda i, r: r.__setitem__(2, "0") if i == 3 else None)
cases["age_unit_week_mix"] = edit(lambda i, r: r.__setitem__(3, "week") if i == 3 else None)
cases["grain_change"] = edit(lambda i, r: (r.__setitem__(1, "2026-11-22")) if i == 30 else None)
cases["dup_rows"] = write(rows[1:] + rows[1:5])
cases["blank_retained_all"] = edit(lambda i, r: r.__setitem__(5, ""))
cases["empty_seg"] = edit(lambda i, r: r.__setitem__(6, "") if r[6] == "iOS" else None)
cases["two_dims"] = write([r + [("x" if i % 2 else "all")] for i, r in enumerate(rows[1:])], rows[0] + ["country"])
cases["two_dims_both"] = write([r + [("US" if r[6] != "all" else "all")] for i, r in enumerate(rows[1:])], rows[0] + ["country"])
cases["only_all"] = write([r for r in rows[1:] if r[6] == "all"])
cases["no_seg_col"] = write([r[:6] for r in rows[1:] if r[6] == "all"], rows[0][:6])
for name, txt in cases.items():
    o = analyse(name, retention=txt)
    if "tb" in o and "InputError" not in o["nomodel"]: print(o["tb"][-900:])
