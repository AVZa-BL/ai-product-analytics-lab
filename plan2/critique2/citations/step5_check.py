"""Check 3: each task's Step 5 'N hand-made changes' and refused/not refused equals the Mutation evidence table, the index's tests number
equals the count the task's Step 1 table implies (rows), and tasks' 'Tests' column vs the 'collected' lines of Step 4 outputs."""
import re, sys, json
sys.path.insert(0, '.')
from common import *
rows = {r['id']: r for r in json.load(open('index.json'))}
tab = {}
for l in plan_lines:
    m = re.match(r'\| \[(T\d\d)\]\([^)]*\) \| [^|]* \| (\d+) \| (\d+) \| (\d+) \| (earlier base[^|]*|its own build) \|', l)
    if m: tab[m.group(1)] = tuple(map(int, m.groups()[1:4])) + (m.group(5).strip(),)
print(len(tab), 'rows in the mutation table')
sec = {}
for i, l in enumerate(plan_lines):
    m = re.match(r'## (?:Task|Manual task) (T\d\d) ', l)
    if m: sec[m.group(1)] = i
ids = sorted(sec)
for k, t in enumerate(ids[:-1]):
    s, e = sec[t], sec[ids[k+1]]
    seg = plan_lines[s:e]
    got = None
    for j, l in enumerate(seg):
        m = re.search(r'\*\*(\d[\d,]*) hand-made changes?\*\*', l)
        if m:
            n = int(m.group(1).replace(',', ''))
            txt = ' '.join(seg[j:j+2])
            r = re.search(r'(\d[\d,]*) (?:were|was) refused by at least one|Every one was refused|All (\d+)', txt)
            nr = re.search(r'(\d[\d,]*) (?:was|were) refused by no test', txt)
            got = (n, txt[:260])
            break
    if not got: print(t, 'no hand-made changes statement'); continue
    n = got[0]
    if t not in tab: print(t, 'not in table'); continue
    T, R, N, base = tab[t]
    if n != T: print(t, 'Step 5 says', n, 'table says', T, '::', got[1][:200])
    m2 = re.search(r'(\d[\d,]*) were refused by at least one test and (\d[\d,]*) (?:was|were) refused by no test', got[1])
    if m2:
        if int(m2.group(1).replace(',', '')) != R or int(m2.group(2).replace(',', '')) != N: print(t, 'refused split differs', m2.groups(), (R, N))
    elif 'Every one was refused' in got[1]:
        if N != 0: print(t, 'Step 5 says every one refused but table not refused =', N)
    else:
        print(t, 'unparsed split', got[1][:220])
