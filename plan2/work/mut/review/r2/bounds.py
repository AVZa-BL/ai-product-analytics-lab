"""Reviewer r2: test the claims 'lower bound holds always' (seconds >= first(S)) and 'upper bound'
(seconds <= full(S)) against the finished rows of the writer's run/results.jsonl. Read only."""
import sys, importlib.util, json, collections, statistics
from pathlib import Path
M = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut")
spec = importlib.util.spec_from_file_location("mutate_run", M / "mutate_run.py")
mr = importlib.util.module_from_spec(spec); sys.modules["mutate_run"] = mr; spec.loader.exec_module(mr)
args = mr.parse_args([])
project = mr.Project(Path(args.project).resolve(), str(Path(args.project) / ".venv/bin/python"), None, [])
work = M / "run"
meta, sel = mr.load_selector(work, project, args)
texts, mutants, stillborn, dropped, generated = mr.build(project, args, print)
byid = {m.id: m for m in mutants}
rows = mr.load_results(work / "results.jsonl")
stat = collections.Counter(); low_viol = []; up_viol = []; per_status = collections.defaultdict(list)
for r in rows.values():
    if r["status"] not in ("killed", "survived", "timeout", "error") or r["id"] not in byid: continue
    m = byid[r["id"]]; funcs, kind = sel.select(m)
    if funcs is None: continue
    keep = [i for i in funcs if i not in sel.fails_alone]
    if not keep: continue
    sec = r.get("seconds_before_confirm", r["seconds"])
    first, full = sel.first_seconds(keep), sel.full_seconds(keep)
    stat["finished"] += 1
    per_status[r["status"]].append((sec, first, full))
    if sec < first: stat["below_first"] += 1; low_viol.append((r["id"], r["status"], round(sec,1), round(first,1), round(full,1)))
    if sec > full: stat["above_full"] += 1; up_viol.append((r["id"], r["status"], round(sec,1), round(first,1), round(full,1)))
print(dict(stat))
for s, v in per_status.items():
    print(s, len(v), "mean sec %.1f mean first %.1f mean full %.1f" % tuple(statistics.mean(x[i] for x in v) for i in range(3)))
print("rows whose seconds are BELOW first(S) (lower bound violated):", len(low_viol))
for x in sorted(low_viol, key=lambda x: x[3]-x[2], reverse=True)[:12]: print("  ", x)
print("rows whose seconds are ABOVE full(S) (upper bound violated):", len(up_viol))
for x in sorted(up_viol, key=lambda x: x[2]-x[4], reverse=True)[:12]: print("  ", x)
# sum of first(S) over finished vs sum seconds
tot_sec = sum(v[0] for l in per_status.values() for v in l); tot_first = sum(v[1] for l in per_status.values() for v in l); tot_full = sum(v[2] for l in per_status.values() for v in l)
print("finished rows: sum seconds %.0f, sum first %.0f, sum full %.0f" % (tot_sec, tot_first, tot_full))
print("---- extra")
short = sum(max(0, v[1]-v[0]) for l in per_status.values() for v in l); over = sum(max(0, v[0]-v[2]) for l in per_status.values() for v in l)
print("total shortfall below first(S): %.0f s of sum first %.0f; total overshoot above full(S): %.0f s of sum full %.0f" % (short, tot_first, over, tot_full))
# rows with confirm and seconds_before_confirm missing
miss = [r["id"] for r in rows.values() if r.get("confirm") and "seconds_before_confirm" not in r]
print("confirm rows without seconds_before_confirm:", len(miss), miss[:6])
