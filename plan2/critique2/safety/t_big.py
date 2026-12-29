import resource, subprocess, sys, time, os
args = sys.argv[1:]
t=time.time()
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONPATH="copy/analyst-iv-diagnose/src")
p = subprocess.run(["../../sandbox2/analyst-iv-diagnose/.venv/bin/python","-m","analyst_iv_diagnose","diagnose",*args], env=env, capture_output=True, text=True, timeout=900)
ru = resource.getrusage(resource.RUSAGE_CHILDREN)
print("exit", p.returncode, "secs", round(time.time()-t,1), "maxrss MB", ru.ru_maxrss//1024)
print(p.stderr[-600:])
