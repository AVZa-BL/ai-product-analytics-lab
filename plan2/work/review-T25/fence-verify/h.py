import shutil, subprocess, sys, os
from pathlib import Path
PROJECT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
PY = str(PROJECT/".venv/bin/python")
HERE = Path(__file__).parent
def case(name, files=("header.md","brief.md","breakdown.csv","changelog.csv")):
    d = HERE/"w"/name
    shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    for f in files: shutil.copy(HERE/"case"/f, d/f)
    return d
def cli(*args, timeout=60, cwd="/tmp"):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    try:
        p = subprocess.run([PY,"-m","analyst_iv_diagnose",*map(str,args)], capture_output=True, text=True, timeout=timeout, cwd=cwd, env=env)
        return p.returncode, p.stdout, p.stderr
    except subprocess.TimeoutExpired:
        return "TIMEOUT", "", ""

def clean_replay(d):
    """The clean replay with ids for locations, for the files in folder d (header, brief, breakdown)."""
    import json
    from analyst_iv.proposers import ReplayProposer
    from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
    from analyst_iv_diagnose.premise import run_premise
    CLEAN = json.loads((PROJECT/"tests/replays/clean.json").read_text())
    paths = {"header": d/"header.md","brief": d/"brief.md","breakdown": d/"breakdown.csv"}
    req = DiagnoseRequest(paths=paths, current=None, base=None, no_model=False, max_repairs=2)
    quotes,_ = run_premise(prepare(req).inputs.ledger, ReplayProposer({"mapping": CLEAN["mapping"]}), metric="Daily active players", max_repairs=2)
    ledger = prepare(req, quotes).ledger
    def id_of(loc):
        f=[e.id for e in ledger if e.location==loc]; assert len(f)==1,(loc,f); return f[0]
    draft = {"sentences":[{**s,"cites":[id_of(c) for c in s["cites"]]} for s in CLEAN["draft"][0]["sentences"]]}
    return {"mapping": CLEAN["mapping"], "draft":[draft]}
