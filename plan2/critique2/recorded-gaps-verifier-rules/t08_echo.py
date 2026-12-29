import sys, subprocess, time, os
from pathlib import Path
sys.path.insert(0,'.')
from tests.case_data import file_set
fs = dict(file_set("A"))
lines = Path(fs["breakdown"]).read_text().splitlines()
head = lines[0].split(","); vi = head.index("value")
def run(name, edit):
    out = [lines[0]]
    for n, l in enumerate(lines[1:]):
        c = l.split(",")
        c = edit(n, c)
        out.append(",".join(c))
    p = Path("hostile/echo")/f"{name}.csv"; p.write_text("\n".join(out)+"\n")
    cmd = [sys.executable, "-m", "analyst_iv_diagnose", "diagnose", "--header", str(fs["header"]), "--brief", str(fs["brief"]), "--breakdown", str(p), "--changelog", str(fs["changelog"]), "--no-model", "--out", f"hostile/echo/{name}-out", "--force"]
    t = time.time(); r = subprocess.run(cmd, capture_output=True, text=True); dt = time.time()-t
    print(r.stderr[:300].replace(chr(10)," ")); print(f"{name}: file={os.path.getsize(p):,}B rc={r.returncode} {dt:.1f}s stderr={len(r.stderr):,}B stdout={len(r.stdout):,}B", flush=True)
    for f in Path(f"hostile/echo/{name}-out").glob("*"): print("    ", f.name, f"{f.stat().st_size:,}B")
big = "x" * 900_000
run("twenty_bad_values", lambda n, c: (c.__setitem__(vi, big) or c) if n < 20 else c)
run("one_huge_value", lambda n, c: (c.__setitem__(vi, "y" * 19_000_000) or c) if n == 0 else c)
run("huge_dimension_value", lambda n, c: (c.__setitem__(head.index("platform"), "z" * 5_000_000) or c) if n == 0 else c)
