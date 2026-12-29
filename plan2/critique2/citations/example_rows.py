"""Check 3: per rules file, how many rows carry the text of a committed contract example sentence (any “...” cell of contract section 8,
excluding 8.7 battery and 8.8); compare with the running counts the task sections state (4, 18, 39, 46, ..., 127, 164)."""
import re, json, glob, os, sys, unicodedata
sys.path.insert(0, '.')
from common import *
SB = '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/sandbox2/analyst-iv-diagnose/tests/data/rules/'
c = CONTRACT.read_text().split('\n')
a = next(i for i, l in enumerate(c) if l.startswith('## 8.') or l.startswith('## 8 ') or re.match(r'## 8\b', l))
b = next(i for i, l in enumerate(c) if re.match(r'### 8\.7', l))
ex = []
for l in c[a:b]:
    if not l.startswith('|'): continue
    cells = re.split(r'(?<!\\)\|', l.strip().strip('|'))
    for k, cell in enumerate(cells):
        for m in re.finditer(r'“([^”]+)”', cell):
            ex.append((k, m.group(1)))
sent = [s for _, s in ex]
norm = lambda s: re.sub(r'\s+', ' ', unicodedata.normalize('NFC', s)).strip()
print('quoted cells in 8.1-8.6 tables:', len(sent), 'distinct', len({norm(s) for s in sent}))
S = {norm(s) for s in sent}
tot = 0; hit = set()
for f in sorted(glob.glob(SB + '*.json')):
    rows = json.load(open(f))
    n = [r for r in rows if norm(r['text']) in S]
    hit |= {norm(r['text']) for r in n}
    tot += len(n)
    print(os.path.basename(f), 'rows', len(rows), 'rows whose text is a contract sentence', len(n))
print('total rows matching', tot, 'distinct contract sentences matched', len(hit), 'of', len(S))
for s in sorted(S - hit): print('  not matched:', s[:110])
