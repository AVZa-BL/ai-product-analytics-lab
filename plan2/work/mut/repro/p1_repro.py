"""P1 reproduction with the OLD tool's own selector and timeout formula: the time of the unmutated
selection of a docx.py mutant, in a fresh process, against the limit the old tool gave it."""
import json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mutate_run_before as T
M = Path(__file__).resolve().parent.parent
SB = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose")
PY = str(SB / ".venv/bin/python")
work = M / "run"
meta = json.loads((work / "baseline/meta.json").read_text())
project = T.Project(SB, PY, None, [])
sel = T.Selector(work, meta, work / "workers/w1/src", True)
module = "analyst_iv_diagnose/readers/docx.py"
text = (SB / "src" / module).read_text()
found, _ = T.generate(module, text)
want = {"29:11:int", "38:32:bool", "55:20:cmp"}
plugin = work / "plugin"
w = T.Worker("p1", M / "repro/p1/w1", project, plugin, print)
w.prepare()
for m in found:
    if not any(m.id.startswith(f"{module}:{k}") for k in want):
        continue
    funcs, kind = sel.select(m)
    limit = max(20.0, 5.0 * sum(sel.seconds[i] for i in funcs))
    ids = [sel.funcs[i] for i in funcs]
    run = w.pytest(ids, timeout=600)
    print(f"{m.id}: {len(ids)} test functions ({kind}); sum of baseline seconds {sum(sel.seconds[i] for i in funcs):.2f}; "
          f"OLD LIMIT {limit:.1f} s; UNMUTATED run: exit {run.code}, {run.seconds:.1f} s "
          f"-> {'false timeout' if run.seconds > limit else 'fits'}", flush=True)
