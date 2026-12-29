"""usage: runmut.py COPYDIR OUT.json TASK[,TASK...]  -- apply each sampled change to the copy, run the task's tests, restore."""
import json, os, re, subprocess, sys
from pathlib import Path
P="/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2"
PY=f"{P}/sandbox2/analyst-iv-diagnose/.venv/bin/python"
copy=Path(sys.argv[1]).resolve(); out=Path(sys.argv[2]); tasks=sys.argv[3].split(",")
spec=json.load(open(Path(__file__).resolve().parent.parent/"spec.json"))
env=dict(os.environ, PYTHONPATH=f"{copy}/src:{copy}", PYTHONDONTWRITEBYTECODE="1", PYTEST_ADDOPTS="-p no:cacheprovider")
def run(tests, full=False):
    r=subprocess.run([PY,"-m","pytest","-q","-x","--tb=no",*tests],cwd=copy,env=env,capture_output=True,text=True)
    failed=re.findall(r"^(?:FAILED|ERROR) (\S+)",r.stdout,re.M)
    return r.returncode, failed, (r.stdout.strip().splitlines() or [""])[-1]
results=[]
for t in tasks:
    s=spec[t]
    for n,m in enumerate(s["mutations"],1):
        originals={}
        try:
            for path,old,new in m["edits"]:
                p=copy/path; text=p.read_text(); originals.setdefault(path,text)
                cur=p.read_text(); assert cur.count(old)==1,(m["desc"],path)
                p.write_text(cur.replace(old,new))
            rc,failed,tail=run(s["tests"])
            rec={"task":t,"n":n,"change":m["desc"],"caught":rc!=0 and bool(failed),"caught_by":failed[:1],"tail":tail,"rc":rc}
            if rc==0:
                rc2,failed2,tail2=run(["tests"])
                rec.update(full_suite_rc=rc2,full_suite_caught_by=failed2[:1],full_suite_tail=tail2)
        finally:
            for path,text in originals.items(): (copy/path).write_text(text)
        results.append(rec); print(json.dumps(rec),flush=True)
        out.write_text(json.dumps(results,indent=1))
