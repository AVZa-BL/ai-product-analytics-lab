"""Probe: which natural 'tier' assignment gives the contract's tier 2 change of -3.10% (D2, digit-only names)?"""
import sys, datetime as dt
from collections import defaultdict
sys.path.insert(0, "/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/ground/ref/analyst-iv-diagnose/tests/case")
import sim
s = sim.simulate(44, 0.50)
players, act = s["players"], s["activity"]
WS = sim.WARM_START
off = (sim.H0 - WS).days
b0 = (dt.date(2026, 11, 16) - WS).days
c0 = (dt.date(2026, 11, 23) - WS).days
def weekly(keyf):
    base = defaultdict(int); cur = defaultdict(int)
    for (pid, inst, p, c, ci), a in zip(players, act):
        k = keyf(pid, inst, p, c, ci)
        for d in a:
            if b0 <= d < b0 + 7: base[k] += 1
            elif c0 <= d < c0 + 7: cur[k] += 1
    return {k: (base[k], cur[k], (cur[k] / base[k] - 1) * 100) for k in sorted(base)}
print("by class idx:", weekly(lambda pid, inst, p, c, ci: ci))
print("by player id mod 2:", weekly(lambda pid, inst, p, c, ci: pid % 2))
print("by player id mod 3:", weekly(lambda pid, inst, p, c, ci: pid % 3))
print("by install cohort age bucket (new/old):", weekly(lambda pid, inst, p, c, ci: int(inst >= c0 - 7)))
