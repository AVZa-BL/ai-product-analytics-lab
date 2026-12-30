"""F11 reproduction against the tree on sys.path[0] (run from the project root)."""
import csv, io, sys, tempfile
from pathlib import Path
sys.path.insert(0, ".")
from tests.case_data import DAY_PAIR_FLAGS, edited, file_set
from analyst_iv_diagnose.diagnose import DiagnoseRequest, run_diagnosis
from analyst_iv_diagnose.errors import InputError
from analyst_iv_diagnose.header import read_header
from analyst_iv_diagnose.readers.players import read_players
from analyst_iv_diagnose.readers.retention import read_retention
from analyst_iv_diagnose.readers.table import read_table
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from analyst_iv_diagnose.report import render_markdown

tmp = Path(tempfile.mkdtemp(dir=sys.argv[1] if len(sys.argv) > 1 else None))
B = file_set("B")
hp = B["header"]
hdr = read_header(hp.read_text(), source=hp.name, flags={}).header

def table_text(head, body):
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n"); w.writerow(head); w.writerows(body); return out.getvalue()

def go(name, head, body):
    try:
        t = read_table("retention.csv", table_text(head, body).encode())
        r = read_retention(t, hdr)
        print(f"{name}: read ok, segments {r.segment_columns}")
    except InputError as e:
        print(f"{name}: {str(e)[:260]}")

rows = list(csv.reader(open(B["retention"], newline="")))
head, body = rows[0], rows[1:]
go("baseline", head, body)
pct = [r + [f"{int(r[5]) / max(1, int(r[4])) * 100:.1f}" if r[5] else ""] for r in body]
go("pct-column-all-rows", head + ["retention_pct"], pct)
pct0 = [r + [f"{round(int(r[5]) / max(1, int(r[4])) * 100)}" if r[5] else ""] for r in body]
go("pct-whole-percent-all-rows", head + ["retention_pct"], pct0)
go("total-rows-only-plus-pct", head + ["retention_pct"], [r for r in pct if r[6] == "all"])
go("total-rows-blank", head, [r[:6] + [("" if x == "all" else x) for x in r[6:]] for r in body])
go("total-rows-All", head, [r[:6] + [("All" if x == "all" else x) for x in r[6:]] for r in body])

# players
def players(text):
    try:
        read_players(read_table("players.csv", text.encode()))
        print("players read ok")
    except InputError as e:
        print("players:", str(e)[:260])
players("player_id,date,first_seen\n,2026-11-23,2026-11-01\n")
players("player_id,date,first_seen\n,2026-11-23,2026-11-01\n,2026-11-23,2026-11-01\n")
players("player_id,date,first_seen\n,2026-11-23,2026-11-01\n,2026-11-23,2026-11-01\n,2026-11-23,2026-11-01\n")

# case spelling
def run(label, edits, setname="B"):
    files = file_set(setname)
    for role, fn in edits.items():
        files = edited(files, role, fn, tmp)
    req = DiagnoseRequest(paths=files, current=None, base=None, no_model=True, max_repairs=DEFAULT_MAX_REPAIRS)
    try:
        d = run_diagnosis(req).diagnosis
    except InputError as e:
        print(f"[{label}] InputError: {str(e)[:420]}"); return
    md = render_markdown(d)
    Path(tmp, f"out_{label}.md").write_text(md)
    keys = ("retention table", "installs", "blocker", "new_players", "not a segment", "new players", "spelling", "case")
    print(f"[{label}] ran; {len(md.splitlines())} lines")
    for l in md.splitlines():
        if any(k in l.lower() for k in keys): print("     ", l[:230])
run("base", {})
run("ioslower", {"retention": lambda t: t.replace(",iOS", ",ios").replace(",Android", ",android")})
run("header_Platform", {"retention": lambda t: t.replace("retained,platform", "retained,Platform")})
print("tmp", tmp)
