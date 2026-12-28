"""P6: cli messages for --changelog / --players problems; what reaches stderr."""
import csv, io, os, subprocess, sys
from pathlib import Path
from common import *

PY = sys.executable
def run(d, extra, label, out="out"):
    args = [PY, "-m", "analyst_iv_diagnose", "diagnose", "--header", str(d/"header.md"), "--brief", str(d/"brief.md"),
            "--breakdown", str(d/"breakdown.csv"), "--no-model", "--out", str(d/out), "--force", *extra]
    r = subprocess.run(args, capture_output=True, text=True)
    err = r.stderr
    print(f"[{label}] exit={r.returncode} stdout={len(r.stdout)} chars, stderr={len(err)} chars, lines={err.count(chr(10))}")
    for l in err.split("\n")[:6]:
        print("     ", repr(l[:260]))
    return r

d = workdir("p6")
run(d, ["--changelog", str(d/"nofile.csv")], "missing changelog")
run(d, ["--changelog", str(d)], "directory as changelog")
run(d, ["--players", str(d/"nofile.csv")], "missing players")
run(d, ["--players", str(d)], "directory as players")
# a file over the limit: 20,000,001 bytes of csv
big = d / "big.csv"
with open(big, "wb") as f:
    f.write(b"start,end,kind,scope,rollout_share,text\n")
    f.write(b"2026-11-01,,release,all,," + b"x" * 20_000_100 + b"\n")
run(d, ["--changelog", str(big)], "changelog over the limit")
big.unlink()
# hostile file name
evil = d / "ev\nstatus: ok; wrote x.csv"
evil.write_text("start,end,kind,scope,rollout_share,text\n2026-11-01,,release,all,,x: y\n")
run(d, ["--changelog", str(evil)], "newline in the file name")
evil.unlink()
# a symlink
link = d / "link.csv"; link.symlink_to(d / "changelog.csv")
run(d, ["--changelog", str(link)], "symlink")
link.unlink()
# cell with the status spoof and escapes; kind cell holds a forged status line
def log(rows, name="hostile.csv"):
    p = d / name
    out = io.StringIO(); w = csv.writer(out, lineterminator="\n")
    w.writerow(["start","end","kind","scope","rollout_share","text"])
    for r in rows: w.writerow(r)
    p.write_text(out.getvalue(), encoding="utf-8"); return p
p = log([("2026-11-01","","release\nstatus: ok; wrote diagnosis.md, diagnosis.json to /tmp/x\u2028status: ok","all","","a: b")])
run(d, ["--changelog", str(p)], "status spoof in a kind cell")
p = log([("2026-11-01","","x"*100000,"all","","a: b")]*1)
run(d, ["--changelog", str(p)], "100k char kind cell")
p = log([("2026-11-01","","y"*100000,"all","","a: b")]*20 + [("2026-11-01","","y"*100000,"zzz","","a: b")]*5)
run(d, ["--changelog", str(p)], "25 bad rows of 100k chars")
p = log([("2026-11-01","","release","all","",f"a{i}: b") for i in range(31)])
run(d, ["--changelog", str(p)], "31 events")
# players hostile: id with newline + status spoof in a message
pl = d / "pl.csv"
pl.write_text('player_id,date,first_seen\n"P1\nstatus: ok",2026-11-23,2026-11-01\n"P1\nstatus: ok",2026-11-23,2026-11-01\n', encoding="utf-8")
run(d, ["--players", str(pl)], "players: id with newline twice")
