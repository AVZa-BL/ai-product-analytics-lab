"""Reviewer: how many mutant runs would hit the 20 s floor / 5x baseline timeout because a selected test
function pays, alone, a cost that the full-suite baseline charged to some other test."""
import sys, json, collections, importlib.util, statistics
from pathlib import Path
M = Path("/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/mut")
spec = importlib.util.spec_from_file_location("mutate_run", M / "mutate_run.py")
mr = importlib.util.module_from_spec(spec); sys.modules["mutate_run"] = mr; spec.loader.exec_module(mr)
args = mr.parse_args([])
project = mr.Project(Path(args.project).resolve(), str(Path(args.project) / ".venv/bin/python"), None, [])
texts, mutants, stillborn, dropped, generated = mr.build(project, args, lambda *_: None)
work = M / "run"; meta = json.loads((work / "baseline/meta.json").read_text())
sel = mr.Selector(work, meta, work / "workers/w1/src", True)
alone = {}
for l in open(M / "review/alone.jsonl"):
    r = json.loads(l)
    # several copies of my timing run overlapped for a while: keep the quickest passing row per function
    if r["code"] == 0 and (r["func"] not in alone or r["wall"] < alone[r["func"]]["wall"]): alone[r["func"]] = r
idx = {f: i for i, f in enumerate(sel.funcs)}
print("functions measured alone:", len(alone), "of", len(sel.funcs))
HEAVY = 10.0
heavy = {f for f, r in alone.items() if r["wall"] >= HEAVY}
light = {f for f, r in alone.items() if r["wall"] < HEAVY}
print("heavy (>= 10 s alone, quickest of the rows):", len(heavy), " light:", len(light), " median heavy wall", statistics.median(alone[f]["wall"] for f in heavy) if heavy else None)
print("baseline seconds of the heavy functions: median", statistics.median(sel.seconds[idx[f]] for f in heavy), "max", max(sel.seconds[idx[f]] for f in heavy))

# per test file share of heavy among measured
byfile = collections.defaultdict(lambda: [0, 0])
for f in alone: byfile[f.split("::")[0]][0 if f in heavy else 1] += 1
p_file = {k: v[0] / (v[0] + v[1]) for k, v in byfile.items()}
runnable = []
for m in mutants:
    funcs, kind = sel.select(m)
    if funcs is not None: runnable.append((m, funcs, kind))
print("runnable mutants:", len(runnable))
low = up = spurious_low = spurious_up = near_low = 0; hidden_s_low = 0.0
rows = []
for m, funcs, kind in runnable:
    names = [sel.funcs[i] for i in funcs]
    known_heavy = [n for n in names if n in heavy]
    unknown = [n for n in names if n not in alone]
    sigma = sum(sel.seconds[i] for i in funcs)
    timeout = max(args.timeout_min, args.timeout_factor * sigma)
    worst = max((alone[n]["wall"] for n in known_heavy), default=0.0)
    has_low = bool(known_heavy)
    has_up = has_low or bool(unknown)
    low += has_low; up += has_up
    if has_low and worst > timeout: spurious_low += 1
    if has_low and worst > 0.8 * timeout: near_low += 1
    rows.append((m.id, kind, len(funcs), round(sigma, 2), timeout, worst, has_low))
print(f"mutants whose selection contains a KNOWN heavy function: {low} ({100*low/len(runnable):.1f}%); containing a heavy OR an unmeasured function (upper bound): {up}")
print(f"  of those with a known heavy function: timeout < the heavy function's standalone wall: {spurious_low}; within 80% of the timeout: {near_low}")
# timeouts by floor
floor = sum(1 for r in rows if r[4] == args.timeout_min)
print("runnable mutants whose timeout is the 20 s floor:", floor, f"({100*floor/len(runnable):.1f}%)")
print("extra seconds if each known-heavy selection pays ~18 s once:", round(18 * low), "=", round(18*low/3600, 1), "worker-hours;", round(18*low/3600/4, 1), "h wall at 4 workers (lower bound, only measured functions)")
# estimate how the writer's estimate treats it
over = meta["overhead_seconds"]
print("writer's fixed cost per run:", over, "s; lower bound claimed 'tests cost nothing':", round(len(runnable) * over / 4 / 3600, 2), "h")
print("lower bound with the measured hidden cost:", round((len(runnable) * over + 18 * low) / 4 / 3600, 2), "h")
print("examples:", [r for r in rows if r[6] and r[5] > r[4]][:3])
json.dump(rows, open(M / "review/hidden_rows.json", "w"))

floor_heavy = sum(1 for r in rows if r[6] and r[4] == args.timeout_min)
print("known-heavy selection AND timeout at the 20 s floor:", floor_heavy, f"({100*floor_heavy/len(runnable):.1f}% of runnable)")
# same, but ignoring selections that contain a function named like the module AND are 'line' kind (they are likely killed early) - just the split by kind
byk = collections.Counter((r[1], r[6], r[4] == args.timeout_min) for r in rows)
for k, v in sorted(byk.items()): print("  kind=%s heavy=%s floor=%s: %d" % (k + (v,)))
