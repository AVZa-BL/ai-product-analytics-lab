import os, signal, subprocess, sys, time
M = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut"; R = M + "/review/r2"
SB = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"; PY = SB + "/.venv/bin/python"
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
def mine(): return subprocess.run(["pgrep", "-f", "toyK_work/workers/w1/.mut_tmp"], capture_output=True, text=True).stdout.split()
hung = 0
for attempt in range(12):
    for f in ("results.jsonl", "summary.json", "survivors.md"):
        try: os.remove(f"{R}/toyK_work/{f}")
        except FileNotFoundError: pass
    tool = subprocess.Popen([PY, M + "/mutate_run.py", "--project", R + "/toyS", "--python", PY, "--work", R + "/toyK_work", "--workers", "1", "--timeout-factor", "2"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)
    t0 = time.time()
    while time.time() - t0 < 60 and not mine(): time.sleep(0.02)
    time.sleep(0.3 * (attempt % 4))
    os.kill(tool.pid, signal.SIGTERM); os.kill(tool.pid, signal.SIGINT); os.kill(tool.pid, signal.SIGTERM)
    try: rc = tool.wait(timeout=15)
    except subprocess.TimeoutExpired:
        hung += 1; print("attempt", attempt, "HUNG after 3 signals; killing"); tool.kill(); tool.wait(); rc = None
    left = mine()
    for p in left: os.kill(int(p), signal.SIGKILL)
    print(attempt, "exit", rc, "left", len(left))
print("hung:", hung)
