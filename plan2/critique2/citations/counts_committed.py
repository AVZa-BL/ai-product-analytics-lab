"""Check 3: counts the plan quotes from the committed contract: 3.4 statistics, section 5 parameters, 7.1 fields, 7.2 sections and caps,
section 8 example rows, cells and sentences; 6 data checks; 9.2 fits."""
import re, sys
sys.path.insert(0, '.')
from common import *
t = CONTRACT.read_text().split('\n')
def sect(a, b):
    i = next(k for k, l in enumerate(t) if re.match(a, l)); j = next(k for k, l in enumerate(t) if re.match(b, l) and k > i)
    return t[i:j]
s34 = sect(r'### 3\.4', r'### 3\.5')
rows = [l for l in s34 if l.startswith('| ') and not l.startswith('| ---') and not l.startswith('| Family')]
print('3.4 families', len(rows))
print(s34[2][:200])
tot = 0
for r in rows:
    c = [x.strip() for x in r.strip().strip('|').split(' | ')]
    print(c[0], '|', [len(x.split(',')) for x in c[1:] if x][:4], c[1:][-2][:100] if len(c) > 3 else '')
    break
s5 = sect(r'## 5', r'## 6')
print('5 rows', len([l for l in s5 if l.startswith('| ') and not l.startswith('| ---')]) - 1)
s71 = sect(r'### 7\.1', r'### 7\.2')
print('7.1 rows', len([l for l in s71 if l.startswith('| ') and not l.startswith('| ---')]) - 1)
s72 = sect(r'### 7\.2', r'### 7\.3')
for l in s72:
    if l.startswith('| ') and not l.startswith('| ---'): print(l[:150])
