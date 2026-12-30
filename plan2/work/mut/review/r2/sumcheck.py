"""Reviewer r2: recompute every count in summary.json from results.jsonl alone."""
import json, sys, collections
W = sys.argv[1]
rows = {}
for l in open(W + "/results.jsonl"):
    if l.strip(): r = json.loads(l); rows[r["id"]] = r          # last row of an id counts
S = json.load(open(W + "/summary.json"))
ST = ("killed", "survived", "timeout", "error", "stillborn", "uncovered")
def count(rs):
    c = {"mutants": len(rs), **{s: sum(1 for r in rs if r["status"] == s) for s in ST}}
    d = c["killed"] + c["survived"]; c["score"] = c["killed"] / d if d else None
    return c
bad = []
def chk(label, got, want):
    if got != want: bad.append((label, got, want))
chk("total", S["total"], count(list(rows.values())))
bm = collections.defaultdict(list); bo = collections.defaultdict(list)
for r in rows.values(): bm[r["module"]].append(r); bo[r["operator"]].append(r)
chk("per_module keys", sorted(S["per_module"]), sorted(bm)); chk("per_operator keys", sorted(S["per_operator"]), sorted(bo))
for k, v in bm.items(): chk("module " + k, S["per_module"][k], count(v))
for k, v in bo.items(): chk("operator " + k, S["per_operator"][k], count(v))
chk("killed_outside_the_call_phase", S["killed_outside_the_call_phase"], sum(1 for r in rows.values() if r["status"] == "killed" and r.get("kill_phase") != "call"))
chk("confirm.survivors_confirmed", S["confirm"]["survivors_confirmed_by_the_whole_suite"], sum(1 for r in rows.values() if r["status"] == "survived" and r.get("confirm")))
chk("confirm.survivors_not_confirmed", S["confirm"]["survivors_not_confirmed"], sum(1 for r in rows.values() if r["status"] == "survived" and not r.get("confirm")))
chk("confirm.killed_by_whole_suite_only", S["confirm"]["killed_by_the_whole_suite_only"], sum(1 for r in rows.values() if r["status"] == "killed" and r.get("confirm")))
chk("confirm.unjudged_not_confirmed", S["confirm"]["unjudged_not_confirmed"], sum(1 for r in rows.values() if r.get("unjudged") and not r.get("confirm")))
chk("to_run - recorded = not_run", S["to_run"] - S["recorded_by_this_run"], S["not_run_because_stopped"])
# survivors.md counts
md = open(W + "/survivors.md").read()
surv = sum(1 for r in rows.values() if r["status"] == "survived"); conf = sum(1 for r in rows.values() if r["status"] == "survived" and r.get("confirm"))
chk("survivors.md header", md.split("\n")[2].startswith(f"{surv} survivors, {conf} confirmed"), True)
print(W, "rows", len(rows), "mismatches:", len(bad)); [print("  ", b) for b in bad[:8]]
