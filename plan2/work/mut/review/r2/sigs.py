import os, signal, subprocess, sys, time
M = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut"; R = M + "/review/r2"
SB = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"; PY = SB + "/.venv/bin/python"
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
def mine(): return subprocess.run(["pgrep", "-f", "toyK_work/workers/w1/.mut_tmp"], capture_output=True, text=True).stdout.split()
for sig in (signal.SIGINT, signal.SIGHUP):
    for f in ("results.jsonl", "summary.json", "survivors.md"):
        try: os.remove(f"{R}/toyK_work/{f}")
        except FileNotFoundError: pass
    tool = subprocess.Popen([PY, M + "/mutate_run.py", "--project", R + "/toyS", "--python", PY, "--work", R + "/toyK_work", "--workers", "1", "--timeout-factor", "2"],
                            stdout=open(f"{R}/toyK_{sig.name}.log", "w"), stderr=subprocess.STDOUT, env=env)
    t0 = time.time(); started = None
    while time.time() - t0 < 60:
        pids = mine()
        if pids:
            started = started or time.time()
            if time.time() - started > 2.5: break
        else: started = None
        time.sleep(0.1)
    t1 = time.time(); tool.send_signal(sig); rc = tool.wait(timeout=30); t2 = time.time()
    left = mine()
    same = open(R + "/toyS/src/tp/spin.py").read() == open(R + "/toyK_work/workers/w1/src/tp/spin.py").read()
    rows = sum(1 for _ in open(R + "/toyK_work/results.jsonl"))
    print(f"{sig.name}: exit {rc} {t2 - t1:.1f} s after the signal; test processes left {len(left)}; worker file restored {same}; rows recorded {rows}")
    print("   ", open(f"{R}/toyK_{sig.name}.log").read().strip().splitlines()[-1][:170])
