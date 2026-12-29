import sys, re, csv, io
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/review-T37/pipeline")
from probe_lib import *

def rows(path):
    return list(csv.reader(open(path)))
def write_rows(rs, name="retention.csv"):
    p = tmp() / name
    with open(p, "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(rs)
    return p
def info(label, res, parts=("## Retention",), grep=()):
    code, err, out, md, js, o = res
    print("=== ", label, "| exit", code, "|", err.strip().replace(str(BASE), "<B>")[-330:])
    if md:
        nb = [l.split(":")[0] for l in section(md, "## Not shown")]
        print("   checks:", [l for l in section(md, "## Data checks") if l.startswith("| ") and "passed" not in l and "not_checkable" not in l and "check |" not in l and "---" not in l])
        print("   blockers:", [b[2:] for b in nb if b.startswith("- ")])
        for t in parts:
            for l in section(md, t):
                print("     ", l[:260])
        for g in grep:
            for l in md.splitlines():
                if g in l: print("     >", l[:300])
    return res

B = files("B"); C = files("C")
hdr = RET = None

# a) a segment with no installs at all: 'Web' rows with cohort 0, retained 0, for every cohort/age of set C
rs = rows(CASE / "retention6w.csv")
head, body = rs[0], rs[1:]
extra = []
for r in body:
    if r[6] == "iOS":
        extra.append(r[:4] + ["0", "0", "Web"])
fa = {**C, "retention": write_rows([head, *body, *extra])}
info("a) segment Web with no installs, set C", run(fa), ("## Retention", "## Installs"))
# a2) a segment that has installs only in the current window (none in base)
extra2 = [r[:4] + [r[4], r[5], "Web"] for r in body if r[6] == "iOS" and r[0] >= "2026-11-23"]
extra2 += [r[:4] + ["0","0","Web"] for r in body if r[6] == "iOS" and r[0] < "2026-11-23"]
fa2 = {**C, "retention": write_rows([head, *body, *extra2])}
info("a2) segment Web with installs only in current window, set C", run(fa2), ("## Retention", "## Installs"))
