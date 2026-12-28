import sys, os, json, subprocess; sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(__file__))
from h import case, clean_replay, PY
d = case("r12")
rp = d/"replay.json"; rp.write_text(json.dumps(clean_replay(d)))
# 1. process substitution (a pipe, not a regular file): a legitimate way to hand over a replay
cmd = f'{PY} -m analyst_iv_diagnose diagnose --header {d}/header.md --brief {d}/brief.md --breakdown {d}/breakdown.csv --replay <(cat {rp}) --out {d}/out_ps'
p = subprocess.run(["bash","-c",cmd], capture_output=True, text=True, timeout=60, cwd="/tmp")
print("process substitution: exit", p.returncode, "|", p.stderr.strip().splitlines()[-1][:80])
# 2. a FIFO that nobody writes to
fifo = d/"fifo"; os.mkfifo(fifo)
try:
    q = subprocess.run([PY,"-m","analyst_iv_diagnose","diagnose","--header",str(d/"header.md"),"--breakdown",str(d/"breakdown.csv"),"--replay",str(fifo),"--out",str(d/"out_f")], capture_output=True, text=True, timeout=5, cwd="/tmp")
    print("fifo:", q.returncode)
except subprocess.TimeoutExpired:
    print("fifo with no writer: still blocked after 5 s (like cat, python open, any reader)")
