import sys; sys.path.insert(0, '.')
from lib import *
fx = fixture("case")
rows = [acq_investigate(), holdout()]
rep, probs = problems(fx, rows)
for p in probs: print(p.where, p.code, p.message)
print("n probs", len(probs))
fx2 = fixture("noretention")
print(fx2.gates.events[4].unread)
