"""Reviewer: wall time of every test function run alone (the way a mutant run starts), unmutated copy C."""
import json, os, subprocess, sys, time, threading, queue
from pathlib import Path
M = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut")
R = M / "review"; C = R / "copies" / "C"
SB = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
meta = json.loads((M / "run/baseline/meta.json").read_text())
funcs = []
for nodeid, func_id, ctx in meta["items"]:
    if func_id not in funcs: funcs.append(func_id)
out = R / "alone.jsonl"; done = set()
if out.exists():
    done = {json.loads(l)["func"] for l in out.read_text().splitlines() if l.strip()}
import random
random.Random(7).shuffle(funcs)
q = queue.Queue()
n_sample = int(os.environ.get('SAMPLE', '150'))
for f in [x for x in funcs if x not in done][:n_sample]: q.put(f)
lock = threading.Lock(); fh = open(out, "a")
def slot(i):
    tmp = R / "tmp" / f"s{i}"; tmp.mkdir(parents=True, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "PYTEST_ADDOPTS")}
    env.update(PYTHONPATH=str(C / "src"), PYTHONDONTWRITEBYTECODE="1", PYTHONHASHSEED="0", TMPDIR=str(tmp))
    while True:
        try: f = q.get_nowait()
        except queue.Empty: return
        t = time.monotonic()
        p = subprocess.run([str(SB / ".venv/bin/python"), "-m", "pytest", "-p", "no:cacheprovider", "-x", "-q", "-o", "addopts=",
                            f"--basetemp={tmp / 'b'}", f], cwd=C, env=env, capture_output=True, text=True)
        row = {"func": f, "wall": round(time.monotonic() - t, 2), "code": p.returncode}
        with lock: fh.write(json.dumps(row) + "\n"); fh.flush()
ts = [threading.Thread(target=slot, args=(i,)) for i in range(4)]
[t.start() for t in ts]; [t.join() for t in ts]
print("done", len(funcs))
