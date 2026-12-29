import sys, json, copy, tempfile, io, contextlib
from pathlib import Path
PROJ = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose"
sys.path.insert(0, PROJ)
from analyst_iv.proposers import ReplayProposer
from analyst_iv_diagnose.cli import main
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare
from analyst_iv_diagnose.premise import run_premise
from analyst_iv_diagnose.repair import DEFAULT_MAX_REPAIRS
from tests.case_data import file_set
from tests.rules_harness import id_of
REPLAY = json.loads(Path(PROJ, "tests/replays/retention.json").read_text())

def prepared(files):
    request = DiagnoseRequest(paths=files, current=None, base=None, no_model=False, max_repairs=DEFAULT_MAX_REPAIRS)
    asked = ReplayProposer({"mapping": REPLAY["mapping"]})
    quotes, _ = run_premise(prepare(request).inputs.ledger, asked, metric="Daily active players", max_repairs=DEFAULT_MAX_REPAIRS)
    return prepare(request, quotes)

def run(setname, sentences, times=1):
    files = file_set(setname)
    run_ = prepared(files)
    tmp = Path(tempfile.mkdtemp(dir=str(Path(PROJ).parent.parent / "work/review-T37/pipeline")))
    ans = {"sentences": [{**s, "cites": [id_of(run_.ledger, c) if "|" in c or c.startswith("paragraph") else c for c in s["cites"]]} for s in sentences]}
    rp = tmp / "replay.json"
    rp.write_text(json.dumps({"mapping": REPLAY["mapping"], "draft": [ans] * times}))
    flags = [a for role, p in files.items() for a in (f"--{role}", str(p))]
    e, o = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(e), contextlib.redirect_stdout(o):
        code = main(["diagnose", *flags, "--replay", str(rp), "--out", str(tmp / "out")])
    md = (tmp / "out" / "diagnosis.md").read_text() if (tmp / "out" / "diagnosis.md").exists() else ""
    return code, e.getvalue(), o.getvalue(), md

if __name__ == "__main__":
    for setname, i in (("B", 0), ("C", 1)):
        code, err, out, md = run(setname, REPLAY["draft"][i]["sentences"])
        print("SET", setname, "exit", code, "stdout", repr(out)[:50]); print(err[:600])
        lines = md.splitlines()
        heads = [l for l in lines if l.startswith("## ")]
        print(heads)
        i0 = lines.index("## What coincides") if "## What coincides" in lines else 0
        print("\n".join(l[:260] for l in lines[i0:i0+60]))
        j = lines.index("## Not shown"); print("\n".join(l[:300] for l in lines[j:j+14]))
