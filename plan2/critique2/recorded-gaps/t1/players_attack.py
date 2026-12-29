import sys, io
from pathlib import Path
from datetime import date
sys.path.insert(0, "copy")
from tests.case_data import DAY_PAIR_FLAGS, edited, file_set
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import render_markdown
from analyst_iv_diagnose.errors import InputError
import tempfile

files = file_set("day_pair")
tmp = Path(tempfile.mkdtemp(dir="t1"))

def run(edit, label):
    f = edited(files, "players", edit, tmp)
    req = DiagnoseRequest(paths=f, current=DAY_PAIR_FLAGS["current"], base=DAY_PAIR_FLAGS["base"], no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
    try:
        d = run_diagnosis(req).diagnosis
    except InputError as e:
        print(label, "-> InputError:", str(e)[:300]); return None
    md = render_markdown(d)
    return d, md

def show(label, r, keys=("lifecycle", "identit", "players", "blocker")):
    if r is None: return
    d, md = r
    print("=== ", label)
    for line in md.splitlines():
        l = line.lower()
        if any(k in l for k in keys):
            print("   ", line[:260])

# 0 baseline
base = run(lambda t: t, "baseline")
show("baseline", base)

lines_of = lambda t: t.splitlines(keepends=True)

def first_seen_after(t):
    out = []; n = 0
    for l in lines_of(t):
        p = l.rstrip("\n").split(",")
        if len(p) == 3 and p[1] == "2026-11-29" and n < 300:
            l = f"{p[0]},{p[1]},2026-12-05\n"; n += 1
        out.append(l)
    return "".join(out)
r = run(first_seen_after, "A first_seen after active date (300 players on 11-29)")
show("A first_seen after date", r, keys=("lifecycle","identit","players tie","blocker","new players","closed","offered"))

def two_first_seen(t):
    ls = lines_of(t); p = ls[5].rstrip("\n").split(",")
    # append a later row of the same player with another first_seen
    return t + f"{p[0]},2026-11-29,2026-11-28\n"
run(two_first_seen, "B two first_seen")

def empty_ids(t):
    out=[]; n=0
    for l in lines_of(t):
        p=l.rstrip("\n").split(",")
        if len(p)==3 and p[1]=="2026-11-29" and n<5:
            l=f",{p[1]},{p[2]}\n"; n+=1
        out.append(l)
    return "".join(out)
r = run(empty_ids, "C empty player_id on 5 rows of 11-29")
show("C empty ids (5 rows on 11-29)", r, keys=("tie-out","identit","lifecycle"))

def ws_ids(t):
    out=[]; n=0
    for l in lines_of(t):
        p=l.rstrip("\n").split(",")
        if len(p)==3 and p[1]=="2026-11-29" and n<400:
            l=f"{p[0].lower()},{p[1]},{p[2]}\n"; n+=1   # case drift on one day
        out.append(l)
    return "".join(out)
r = run(ws_ids, "D lower-cased ids on 400 rows of 11-29")
show("D lower-case ids on one day", r, keys=("tie-out","identit","lifecycle"))
def ts(t):
    return t.replace("2026-11-29,", "2026-11-29 00:00:00,",5)
run(ts, "E timestamp in date")
