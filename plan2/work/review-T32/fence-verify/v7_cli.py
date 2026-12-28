import subprocess, sys, csv, io
from common import *
PY = sys.executable
d = workdir("v7")
def run(label, change_file, change_text, flag="--changelog"):
    p = d / change_file; p.write_text(change_text)
    args = [PY, "-m", "analyst_iv_diagnose", "diagnose", "--header", str(d/"header.md"), "--brief", str(d/"brief.md"),
            "--breakdown", str(d/"breakdown.csv"), "--no-model", "--out", str(d/"out"), "--force", flag, str(p)]
    r = subprocess.run(args, capture_output=True, text=True)
    print(f"[{label}] exit={r.returncode} stderr_chars={len(r.stderr)} lines={r.stderr.count(chr(10))}")
big = "K"*100000
run("changelog: 100,000-char kind", "cl.csv", f"start,end,kind,scope,rollout_share,text\n2026-11-19,,{big},all,,x: y\n")
# same for the breakdown reader (an earlier layer): a 100,000-char value in the count column
rows = (d/"breakdown.csv").read_text().splitlines()
rows[1] = rows[1].rsplit(",",1)[0] + "," + "9"*100000
bd = d/"bd_bad.csv"; bd.write_text("\n".join(rows)+"\n")
args = [PY, "-m", "analyst_iv_diagnose", "diagnose", "--header", str(d/"header.md"), "--brief", str(d/"brief.md"),
        "--breakdown", str(bd), "--no-model", "--out", str(d/"out2"), "--force"]
r = subprocess.run(args, capture_output=True, text=True)
print(f"[breakdown (earlier layer): 100,000-digit count] exit={r.returncode} stderr_chars={len(r.stderr)}")
print("   ", r.stderr[:160].replace("\n"," "))
