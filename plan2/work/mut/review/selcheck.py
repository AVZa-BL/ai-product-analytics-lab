import sys, json, collections, importlib.util, argparse
from pathlib import Path
M = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut")
spec = importlib.util.spec_from_file_location("mutate_run", M / "mutate_run.py")
mr = importlib.util.module_from_spec(spec); sys.modules["mutate_run"] = mr; spec.loader.exec_module(mr)
args = mr.parse_args([])
project = mr.Project(Path(args.project).resolve(), str(Path(args.project) / ".venv/bin/python"), None, [])
texts, mutants, stillborn, dropped, generated = mr.build(project, args, print)
work = M / "run"; meta = json.loads((work / "baseline/meta.json").read_text())
print("fingerprint ok:", meta["fingerprint"] == project.fingerprint())
for wide in (True, False):
    sel = mr.Selector(work, meta, work / "workers/w1/src", wide)
    kinds = collections.Counter(); unc = collections.Counter(); ucl = set(); tot = 0; ntests = []
    for m in mutants:
        funcs, kind = sel.select(m)
        if funcs is None: unc[m.module] += 1; ucl.add((m.module, m.line)); continue
        kinds[kind] += 1; ntests.append(len(funcs))
    print("wide" if wide else "strict", dict(kinds), "uncovered mutants", sum(unc.values()), "on lines", len(ucl), dict(unc))
print("unmapped contexts", len(sel.unmapped), "funcs", len(sel.funcs), "items", len(meta["items"]))
# test functions with no coverage at all inside src (cannot be selected by line coverage)
covered = set().union(*sel.file_funcs.values())
print("test functions that never executed any src line:", len(sel.funcs) - len(covered))
print("----- test functions with no src line executed (in-process):")
byfile = collections.Counter()
for f in sel.funcs:
    if sorted(i for i, g in enumerate(sel.funcs) if g == f)[0] not in covered:
        byfile[f.split("::")[0]] += 1
for k, v in sorted(byfile.items()): print(" ", k, v)
