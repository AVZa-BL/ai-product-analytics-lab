"""Check 3: index 'Tests' vs the '<n> passed' lines recorded in each task's Step 4 (own tests) and prose claims '(n tests)'."""
import re, sys, json
sys.path.insert(0, '.')
from common import *
rows = {r['id']: r for r in json.load(open('index.json'))}
sec = {}
for i, l in enumerate(plan_lines):
    m = re.match(r'## (?:Task|Manual task) (T\d\d) ', l)
    if m: sec[m.group(1)] = i
ids = sorted(sec)
for k, t in enumerate(ids[:-1]):
    s, e = sec[t], sec[ids[k+1]]
    seg = plan_lines[s:e]
    # find Step 4 heading
    j4 = next((j for j, l in enumerate(seg) if l.startswith('### Step 4')), None)
    j5 = next((j for j, l in enumerate(seg) if l.startswith('### Step 5')), None)
    if j4 is None: print(t, 'no step 4'); continue
    passed = []
    for l in seg[j4:j5]:
        for m in re.finditer(r'(\d[\d,]*) passed', l):
            passed.append(int(m.group(1).replace(',', '')))
    exp = rows[t]['tests']
    flag = '' if (passed and passed[-1] == exp) else '  <-- differs'
    print(t, 'index', exp, 'step4 passed lines', passed, flag)
