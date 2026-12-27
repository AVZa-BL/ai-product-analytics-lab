"""verify step 7 (independent): the day-pair lifecycle numbers of contract 8.4 (D19) from the regenerated players.csv and breakdown.csv."""
import csv, datetime as dt
from collections import defaultdict
D = "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/work-verify/casedata/"
d = dt.date.fromisoformat
act = defaultdict(set); first = {}
for r in csv.DictReader(open(D + "players.csv")):
    act[d(r["date"])].add(r["player_id"]); first[r["player_id"]] = d(r["first_seen"])
days = sorted(act); print("player days", days[0], "to", days[-1], len(days), "days;", sum(len(v) for v in act.values()), "rows")
P, B, C = act[d("2026-11-15")], act[d("2026-11-22")], act[d("2026-11-29")]
def flows(A, A2, f):
    new = {p for p in A2 if first[p] >= f}; ret = A & A2; res = {p for p in A2 if p not in A and first[p] < f}; ch = A - A2
    assert len(A2) == len(new) + len(ret) + len(res) and len(A) == len(ret) + len(ch)
    return dict(new=len(new), retained=len(ret), resurrected=len(res), churned=len(ch), active_before=len(A), active_after=len(A2), quick=(len(new) + len(res)) / len(ch))
w1 = flows(B, C, d("2026-11-29")); w0 = flows(P, B, d("2026-11-22"))
print("W1 (11-22 -> 11-29):", w1); print("W0 (11-15 -> 11-22):", w0)
# tie-out with the breakdown's daily totals
tot = {}
for r in csv.DictReader(open(D + "breakdown.csv")):
    if r["platform"] == "(total)": tot[d(r["period"])] = int(r["value"])
print("players_tie_out: every day's distinct players equals the table's total:", all(len(act[x]) == tot[x] for x in days), "(%d days)" % len(days))
print("contract: new 601 (W1) vs 965 (previous); churned 5,589 of 5,997; ->", "OK" if (w1["new"], w0["new"], w1["churned"], w1["active_before"]) == (601, 965, 5589, 5997) else "DIFFERENT")
