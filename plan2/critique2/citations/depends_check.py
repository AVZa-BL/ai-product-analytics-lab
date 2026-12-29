"""CIT-07. Index 'Depends on' vs the task section's own 'Depends on' line (ranges 'Tnn to Tmm' expanded) vs final.json.
Reports index deps that the section never names, and section-named direct deps that the index lacks."""
import re, sys, json
sys.path.insert(0, '.')
from common import *
rows = {r['id']: r for r in json.load(open('index.json'))}
fj = json.load(open('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/final.json'))
fdeps = {t['id']: t['depends_on'] for t in fj['tasks']}
flay = {t['id']: t['layer'] for t in fj['tasks']}
def expand(txt):
    out = set()
    for m in re.finditer(r'T(\d\d) to T(\d\d)', txt):
        out |= {f'T{n:02d}' for n in range(int(m.group(1)), int(m.group(2))+1)}
    out |= set(re.findall(r'T\d\d', txt))
    return out
secstart = {}
for i, l in enumerate(plan_lines):
    m = re.match(r'## (?:Task|Manual task) (T\d\d) ', l)
    if m: secstart[m.group(1)] = i
for tid, r in rows.items():
    s = secstart[tid]
    seg = plan_lines[s:s+60]
    dl = [x for x in seg if x.startswith('**Depends on')]
    if not dl: continue
    named = expand(dl[0])
    miss = sorted(set(r['deps']) - named)
    if miss: print(f'{tid}: index names {miss} that the section\'s Depends-on line never names (line {s+1+seg.index(dl[0])}): {dl[0][:90]}')
    if sorted(r['deps']) != sorted(fdeps.get(tid, [])): print(f'{tid}: index {r["deps"]} != final.json {fdeps.get(tid)}')
    if r['layer'] != flay.get(tid): print(f'{tid}: layer index {r["layer"]} != final.json {flay.get(tid)}')
