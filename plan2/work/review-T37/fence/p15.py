import json, sys, re, shutil, tempfile, traceback
from pathlib import Path
P = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
sys.path.insert(0, str(P))
from h import *
from tests.case_data import file_set
from tests.rules_harness import id_of
from analyst_iv_diagnose.diagnose import prepare
from analyst_iv_diagnose.premise import run_premise
from analyst_iv.proposers import ReplayProposer
from analyst_iv_diagnose.report import render_markdown, render_json

REPLAY_TEXT = (P / "tests/replays/retention.json").read_text("utf-8")

def go(label, hostile, which="B", draft=0):
    files = file_set(which)
    d = Path(tempfile.mkdtemp(prefix="r_", dir=str(Path(__file__).parent)))
    newfiles = {}
    for role, path in files.items():
        data = path.read_bytes()
        if role != "players":
            data = data.replace(b"iOS", hostile.encode("utf-8"))
        q = d / path.name; q.write_bytes(data); newfiles[role] = q
    esc = json.dumps(hostile)[1:-1]
    replay = json.loads(REPLAY_TEXT.replace("iOS", esc))
    request = DiagnoseRequest(paths=newfiles, current=None, base=None, no_model=False, max_repairs=2)
    # mapping
    asked = ReplayProposer({"mapping": replay["mapping"]})
    try:
        quotes, _ = run_premise(prepare(request).inputs.ledger, asked, metric="Daily active players", max_repairs=2)
        run = prepare(request, quotes)
        answer = {"sentences": [{**s, "cites": [id_of(run.ledger, c) for c in s["cites"]]} for s in replay["draft"][draft]["sentences"]]}
    except Exception as e:
        print(label, "SETUP", type(e).__name__, str(e)[:200]); return None
    rec = Recorder(answers=[replay["mapping"][0], answer, answer, answer])
    try:
        r = run_diagnosis(request, rec)
    except Exception as e:
        print(label, "RAISED", type(e).__name__, str(e)[:300]); traceback.print_exc(); return None
    md = render_markdown(r.diagnosis); js = render_json(r.diagnosis)
    print(label, r.status, "kept", len(r.diagnosis.kept.sentences), "dropped", [(x.sentence.id, sorted({p.code for p in x.problems})) for x in r.diagnosis.dropped], "requests", [q.stage for q in rec.requests])
    return r, md, js, rec

if __name__ == "__main__":
    go("control", "iOS")
