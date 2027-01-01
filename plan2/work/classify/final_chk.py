#!/usr/bin/env python3
"""Independent final proof: run chk_merged.py for each file of OUT/tests, WORKERS at a time, each worker on its own prep copy.

  python3 -I final_chk.py OUT WORKERS RESULTS.jsonl [file ...]

Writes OUT/chk/<file>.txt (the full chk_merged output) and prints one summary line per file when it ends.
Copies of the sandbox live in OUT/w<i> (removed at the end).
"""
import queue, shutil, subprocess, sys, threading
from pathlib import Path

out = Path(sys.argv[1]).resolve()
workers = int(sys.argv[2])
res = Path(sys.argv[3]).resolve()
HERE = Path(__file__).resolve().parent
names = sys.argv[4:] or sorted(p.name for p in (out / "tests").glob("test_pins_*.py"))
(out / "chk").mkdir(exist_ok=True)
free = queue.Queue()
for i in range(workers):
    d = out / f"w{i}"
    if d.exists():
        shutil.rmtree(d)
    subprocess.run([sys.executable, "-I", str(HERE / "cls.py"), "prep", str(d)], check=True, capture_output=True)
    for p in (out / "tests").glob("test_pins_*.py"):
        shutil.copy(p, d / "tests" / p.name)
    free.put(d)
jobs = queue.Queue()
for n in names:
    jobs.put(n)
lock = threading.Lock()


def work():
    while True:
        try:
            n = jobs.get_nowait()
        except queue.Empty:
            return
        d = free.get()
        try:
            with open(out / "chk" / f"{n}.txt", "w", encoding="utf-8") as fh:
                subprocess.run([sys.executable, "-I", str(HERE / "chk_merged.py"), str(d), str(res), str(out / "designation.json"), "--only-file", n],
                               stdout=fh, stderr=subprocess.STDOUT)
            last = (out / "chk" / f"{n}.txt").read_text(encoding="utf-8").strip().splitlines()[-1:]
            with lock:
                print(n, "|", last[0] if last else "(no output)", flush=True)
        finally:
            free.put(d)


ts = [threading.Thread(target=work) for _ in range(workers)]
[t.start() for t in ts]
[t.join() for t in ts]
for i in range(workers):
    shutil.rmtree(out / f"w{i}", ignore_errors=True)
print("final_chk done")
