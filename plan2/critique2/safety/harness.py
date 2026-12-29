"""Run the CLI in-process on a folder of files; return status, stderr lines, md, json."""
import io, json, os, sys, shutil, contextlib, tempfile
from pathlib import Path
ROOT = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/safety")
COPY = ROOT/"copy/analyst-iv-diagnose"
sys.path.insert(0, str(COPY/"src")); sys.path.insert(0, str(COPY))
from analyst_iv_diagnose.cli import main
CASE = ROOT/"work/case"
ROLEFILES = dict(header="header.md", brief="brief.md", breakdown="breakdown.csv", changelog="changelog.csv", retention="retention.csv", players="players.csv")

def case_copy(name, roles=("header","brief","breakdown","changelog"), edits=None):
    d = ROOT/"work"/name
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True)
    for r in roles:
        shutil.copy(CASE/ROLEFILES[r], d/ROLEFILES[r])
    for fname, fn in (edits or {}).items():
        p = d/fname
        raw = p.read_bytes() if p.exists() else b""
        res = fn(raw)
        p.write_bytes(res if isinstance(res, bytes) else res.encode("utf-8", "surrogatepass"))
    return d

def run(d, *more, roles=("header","brief","breakdown","changelog"), replay=None, out=None):
    out = out or (d/"out")
    args = ["diagnose"]
    for r in roles:
        args += [f"--{r}", str(d/ROLEFILES[r])]
    if replay: args += ["--replay", str(replay)]
    elif "--no-model" not in more: args += ["--no-model"]
    args += list(more) + ["--out", str(out), "--force"]
    err = io.StringIO(); o = io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(o):
        status = main(args)
    md = (out/"diagnosis.md").read_text(encoding="utf-8") if (out/"diagnosis.md").exists() else None
    js = (out/"diagnosis.json").read_text(encoding="utf-8") if (out/"diagnosis.json").exists() else None
    return status, err.getvalue().splitlines(), md, js, o.getvalue()
