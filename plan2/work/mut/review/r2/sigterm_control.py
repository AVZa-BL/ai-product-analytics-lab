"""Reviewer r2: send SIGTERM while the CONTROL run of a timed-out mutant is in progress (P6)."""
import os, subprocess, sys, time, signal
M = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut"
R = M + "/review/r2"
SB = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
PY = SB + "/.venv/bin/python"
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
log = open(R + "/sigterm_control.log", "w")
tool = subprocess.Popen([PY, M + "/mutate_run.py", "--project", R + "/toyS", "--python", PY, "--work", R + "/toyS_work",
                         "--workers", "1", "--fresh", "--timeout-factor", "2"], stdout=log, stderr=subprocess.STDOUT, env=env)
def pytest_pids():
    out = subprocess.run(["pgrep", "-f", "-a", "pytest -p no:cacheprovider"], capture_output=True, text=True).stdout
    return {int(l.split()[0]) for l in out.splitlines() if "pgrep" not in l}
t0 = time.time(); born = {}; died = {}; sent = None
while tool.poll() is None and time.time() - t0 < 150 and sent is None:
    now = pytest_pids(); t = time.time()
    for p in now: born.setdefault(p, t)
    for p in born:
        if p not in now: died.setdefault(p, t)
    longlived = [p for p in died if died[p] - born[p] > 8]
    if longlived:
        ctl = [p for p in now if born[p] >= died[longlived[0]] - 0.5]
        if ctl:
            time.sleep(1.5)
            sent = time.time(); tool.send_signal(signal.SIGTERM)
            print("loop run lived %.1f s; SIGTERM sent at %.1f s into the control (pid %s)" % (died[longlived[0]] - born[longlived[0]], sent - born[ctl[0]], ctl), flush=True)
    time.sleep(0.05)
if sent is None: print("never found the control window"); tool.kill(); sys.exit(1)
last_alive = sent
while tool.poll() is None and time.time() - sent < 60:
    if pytest_pids(): last_alive = time.time()
    time.sleep(0.05)
print("tool exit code", tool.returncode, "; seconds SIGTERM -> tool exit: %.1f" % (time.time() - sent),
      "; seconds SIGTERM -> last live pytest: %.1f" % (last_alive - sent))
print("pytest processes alive now:", pytest_pids())
