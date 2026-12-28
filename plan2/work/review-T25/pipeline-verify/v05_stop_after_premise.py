import sys, json, tempfile, io, contextlib
from pathlib import Path
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
from tests.case_data import file_set
from analyst_iv.proposers import ReplayProposer
from analyst_iv_diagnose.diagnose import DiagnoseRequest, prepare, run_diagnosis, LEDGER_CHARACTERS
from analyst_iv_diagnose.cli import main

files = file_set("A")
brief0 = Path(files["brief"]).read_text()
work = Path(tempfile.mkdtemp(prefix="v05-"))
mapping = json.loads(Path("tests/replays/clean.json").read_text())["mapping"]

def pad_para(n):  # one paragraph of n characters of plain words
    word = "alpha "
    return (word * (n // len(word) + 1))[:n]

def make_brief(k, n=1500):
    p = work / "brief.md"
    p.write_text(brief0.rstrip("\n") + "\n\n" + "\n\n".join(pad_para(n) for _ in range(k)) + "\n")
    return p

def req(brief):
    return DiagnoseRequest(paths={"header": files["header"], "breakdown": files["breakdown"], "brief": brief}, current=None, base=None, no_model=False, max_repairs=2)

def size_first(k, n=1500):
    b = make_brief(k, n)
    pr = prepare(req(b))
    return b, len(pr.ledger.render()), pr.questions

# find k: first prepare under limit
lo, hi = 0, 600
while lo < hi:
    mid = (lo + hi + 1) // 2
    _, s, q = size_first(mid)
    if not q and s <= LEDGER_CHARACTERS: lo = mid
    else: hi = mid - 1
b, s, q = size_first(lo)
print("k", lo, "first-prepare size", s, "questions", len(q))
# fine tune with shorter paragraph to approach limit from below
rem = LEDGER_CHARACTERS - s
print("remaining room", rem)
# add one more paragraph that fills exactly most of the room (entry line overhead unknown) -> bisect on n
nlo, nhi = 1, 1500
extra = lo
def try_n(n):
    p = work / "brief.md"
    p.write_text(brief0.rstrip("\n") + "\n\n" + "\n\n".join(pad_para(1500) for _ in range(lo)) + "\n\n" + pad_para(n) + "\n")
    pr = prepare(req(p)); return len(pr.ledger.render()), pr.questions
while nlo < nhi:
    mid = (nlo + nhi + 1) // 2
    sz, qq = try_n(mid)
    if not qq and sz <= LEDGER_CHARACTERS: nlo = mid
    else: nhi = mid - 1
sz, qq = try_n(nlo)
print("n", nlo, "first-prepare size", sz, "questions", len(qq))
brief = work / "brief.md"
rp = ReplayProposer({"mapping": mapping})
calls = []
class Wrap:
    def propose(self, r):
        calls.append(r.stage); return rp.propose(r)
res = run_diagnosis(req(brief), Wrap())
print("status", res.status, "calls", calls, "questions", [ (q.kind, q.path, q.text[:90]) for q in res.questions])
# now through CLI to see provenance and json
rf = work / "replay.json"; rf.write_text(json.dumps({"mapping": mapping, "draft": []}))
out = work / "out"
buf = io.StringIO()
with contextlib.redirect_stderr(buf):
    code = main(["diagnose", "--header", str(files["header"]), "--breakdown", str(files["breakdown"]), "--brief", str(brief), "--replay", str(rf), "--out", str(out)])
print("exit", code, buf.getvalue().strip().splitlines()[-1][:200])
md = (out / "diagnosis.md").read_text()
i = md.index("## Provenance")
print(md[i:i+700])
js = json.loads((out / "diagnosis.json").read_text())
print("replay_origin", js.get("replay_origin"))
