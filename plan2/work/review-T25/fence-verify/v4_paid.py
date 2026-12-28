import sys, os, json, io; sys.dont_write_bytecode=True
sys.path.insert(0, os.path.dirname(__file__))
from pathlib import Path
from contextlib import redirect_stderr
from h import case, PROJECT
from analyst_iv.proposers import Response
from analyst_iv_diagnose import cli
CLEAN = json.loads((PROJECT/"tests/replays/clean.json").read_text())
d = case("r4")
from analyst_iv.proposers import ReplayProposer
from h import clean_replay
REPLAY = clean_replay(d)
class Rec:
    def __init__(self): self.stages=[]; self.inner=ReplayProposer(REPLAY)
    def propose(self, req):
        self.stages.append(req.stage)
        return self.inner.propose(req)
def run(label, out):
    rec = Rec()
    cli._proposer = lambda args: rec
    err = io.StringIO()
    with redirect_stderr(err):
        code = cli.main(["diagnose","--header",str(d/"header.md"),"--brief",str(d/"brief.md"),"--breakdown",str(d/"breakdown.csv"),"--out",str(out)])
    last = [l for l in err.getvalue().splitlines() if l.startswith("analyst-iv-diagnose")][-1:]
    print(f"{label:22} exit {code} model calls before failure: {rec.stages}  {last[0][:120] if last else ''}")
(d/"afile").write_text("x")
run("out under a file", d/"afile"/"x")
os.symlink(d/"nowhere"/"deeper", d/"dangling")
run("dangling symlink", d/"dangling")
run("/proc/diag", Path("/proc/diag"))
run("good out (control)", d/"good")
