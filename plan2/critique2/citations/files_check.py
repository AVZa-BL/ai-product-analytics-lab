"""Check 4: each index row's Creates/Changes list vs the 'Files.' list of its section vs the file/patch blocks of the section;
every 'Changes' path must be created by an earlier task (or be a repository file)."""
import re, sys, json, collections
sys.path.insert(0, '.')
from common import *
rows = {r['id']: r for r in json.load(open('index.json'))}
order = sorted(rows)
sec = {}
for i, l in enumerate(plan_lines):
    m = re.match(r'## (?:Task|Manual task) (T\d\d) ', l)
    if m: sec[m.group(1)] = i
ids = sorted(sec)
created_by = {}
blocks = collections.defaultdict(list)
for k, t in enumerate(ids):
    s = sec[t]; e = sec[ids[k+1]] if k+1 < len(ids) else s+5000
    for l in plan_lines[s:e]:
        m = re.match(r'<!-- (file|patch): (\S+) -->', l)
        if m: blocks[t].append((m.group(1), m.group(2)))
alle = collections.defaultdict(list)
for t, b in blocks.items():
    for kind, p in b: alle[p].append((t, kind))
def norm(p): return p.replace('analyst-iv-diagnose/', '', 1) if p.startswith('analyst-iv-diagnose/') else p
idx_cr = {t: set(r['creates']) for t, r in rows.items()}
idx_ch = {}
for t, r in rows.items():
    ch = r['changes']
    idx_ch[t] = set(re.findall(r'`([^`]+)`', ch)) if not ch.startswith('deletes') else set()
for t in ids:
    if t == 'T38': continue
    files = {norm(p) for kind, p in blocks[t] if kind == 'file'}
    patches = {norm(p) for kind, p in blocks[t] if kind == 'patch'}
    exp_files = idx_cr[t] | idx_ch[t]   # a changed file may be re-quoted whole
    extra = files - exp_files
    missing = idx_cr[t] - files
    if extra: print(t, 'file blocks not in the index row:', sorted(extra))
    if missing: print(t, 'index Creates lacking a file block:', sorted(missing))
# every Changes path created earlier
seen = set()
for t in ids:
    if t == 'T38': continue
    for p in sorted(idx_ch[t]):
        if p.startswith('..'): continue
        if p not in seen and not any(p in idx_cr[u] for u in ids if u < t):
            print(t, 'changes', p, 'which no earlier task creates')
    seen |= idx_cr[t]
print('files blocks total', sum(1 for t in blocks for k, p in blocks[t] if k == 'file'), 'patches', sum(1 for t in blocks for k, p in blocks[t] if k == 'patch'))
