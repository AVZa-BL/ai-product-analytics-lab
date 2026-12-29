"""CIT-02. Check 3: the running count of contract example sentences that the task sections state, against each other and against the final 164."""
import re, sys
sys.path.insert(0, '.')
from common import *
run = []
for i, l in enumerate(plan_lines):
    if mask[i] or not (task[i] or '').startswith('T'): continue
    for m in re.finditer(r'(?:to|of) (\d+) of 165|count of (\d+) of the contract|come to (\d+) \(the (\d+) of the earlier tasks and the (\d+) of this one\)', l):
        run.append((i+1, task[i], m.group(0)))
for r in run: print(*r)
print('T35 running total 127 + T36 additions 32 =', 127 + 32, 'but T36 and Verification evidence state 164 (132 + 32)')
print('T30 states 94 (line 79384) and 95 (line 79412) in the same section')
