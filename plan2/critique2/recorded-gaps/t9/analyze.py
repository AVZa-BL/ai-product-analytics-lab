import json, sys, collections
f = sys.argv[1]
d = json.load(open(f"t9/out_{f}.json"))
killed = {m: set(v["failed"]) for m, v in d.items() if v["rc"]}
surv = [m for m, v in d.items() if not v["rc"]]
print(f"{f}: mutants {len(d)}, killed {len(killed)}, survived {len(surv)}")
tests = set().union(*killed.values()) if killed else set()
sole = collections.Counter()
for m, k in killed.items():
    if len(k) == 1: sole[next(iter(k))] += 1
# a test whose every kill is shared with >=1 other test is redundant w.r.t. the sample
print(f"tests failing in at least one mutant: {len(tests)}; sole killers: {len(sole)}")
import re
# count total tests from collection of file
