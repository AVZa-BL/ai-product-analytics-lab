"""Decimal/percent figures written in the plan's prose (outside fenced blocks): do they occur in the committed files
or in the plan's own fenced blocks (code, data, quoted outputs)? Those that occur nowhere are listed for reading."""
import re, sys
sys.path.insert(0, '.')
from common import *
tok = re.compile(r'(?<![\w.])[-+]?\d[\d,]*\.\d+%?|(?<![\w.])\d+(?:\.\d+)?%')
committed = DESIGN.read_text() + CONTRACT.read_text()
fenced = "\n".join(l for i, l in enumerate(plan_lines) if mask[i])
def variants(t):
    t = t.lstrip('+-')
    return {t, t.rstrip('%'), t.replace(',', ''), t.rstrip('%').replace(',', '')}
cset = set(re.findall(r'\d[\d,]*\.\d+|\d+(?:\.\d+)?', committed))
fset = set(re.findall(r'\d[\d,]*\.\d+|\d+(?:\.\d+)?', fenced))
# numbers of the plan's own recorded outputs also appear in fenced blocks
out = {}
for i, l in enumerate(plan_lines):
    if mask[i]: continue
    for m in tok.finditer(l):
        t = m.group(0)
        v = {x.replace(',', '') for x in variants(t)}
        if any(x in cset or x in fset for x in v | variants(t)):
            continue
        out.setdefault(t, []).append(i+1)
print(len(out), 'tokens not found in committed files nor in any fenced block')
for t, ls in sorted(out.items(), key=lambda kv: kv[1][0]):
    print(t, ls[:6], task[ls[0]-1], '::', plan_lines[ls[0]-1][max(0, plan_lines[ls[0]-1].find(t)-80): plan_lines[ls[0]-1].find(t)+60].strip())
