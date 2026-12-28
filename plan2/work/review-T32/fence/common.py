"""Shared probe helpers for the fence lens."""
import json, re, shutil, sys
from pathlib import Path
from analyst_iv.proposers import Request, Response, ProposerError
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS

HERE = Path(__file__).parent
BASE = HERE / "base"

def workdir(name):
    d = HERE / "w" / name
    if d.exists():
        shutil.rmtree(d)
    d.mkdir(parents=True)
    for f in BASE.iterdir():
        shutil.copy(f, d / f.name)
    return d

def r_file(role):
    return {"header": "header.md", "brief": "brief.md", "breakdown": "breakdown.csv",
            "changelog": "changelog.csv", "players": "players.csv", "retention": "retention.csv"}[role]

def request(d, roles=("header", "brief", "breakdown", "changelog"), no_model=True, **kw):
    return DiagnoseRequest(paths={r: d / r_file(r) for r in roles}, current=kw.get("current"),
                           base=kw.get("base"), no_model=no_model, max_repairs=DEFAULT_MAX_REPAIRS)

FENCE_RE = re.compile(r"<<<DATA name=(\".*?\") sha256=([0-9a-f]{64})>>>\n(.*?)\n<<<END DATA sha256=\2>>>", re.S)

def outside_fences(text):
    return FENCE_RE.sub("[FENCE]", text)

class Spy:
    """A proposer that records requests and answers from a list."""
    def __init__(self, answers):
        self.requests = []
        self.answers = list(answers)
    def propose(self, request):
        self.requests.append(request)
        if not self.answers:
            raise ProposerError("spy: no more answers")
        a = self.answers.pop(0)
        return Response(text=a if isinstance(a, str) else json.dumps(a), model="spy")
