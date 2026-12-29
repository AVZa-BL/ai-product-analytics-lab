"""Check 2: battery row ids (8.7) and known-pass tags (8.8) named in the plan's prose exist in the committed contract."""
import re, sys, collections
sys.path.insert(0, '.')
from common import *
c = CONTRACT.read_text().split('\n')
def sect(a, b):
    i = next(k for k, l in enumerate(c) if re.match(a, l)); j = next(k for k, l in enumerate(c) if re.match(b, l) and k > i)
    return c[i:j]
s87 = sect(r'### 8\.7', r'### 8\.8'); s88 = sect(r'### 8\.8', r'## 9')
bat = set()
for l in s87:
    m = re.match(r'\| (\*\*)?([A-Z][A-Za-z0-9]*)(\*\*)? \|', l)
    if m and m.group(2) not in ('Row', 'Battery'): bat.add(m.group(2))
print('battery ids committed', sorted(bat))
known = set(re.findall(r'\b([A-Z]{2}\d{1,2})\b', '\n'.join(s88)))
print('8.8 tags committed', sorted(known))
tagre = re.compile(r'(?<![\w`.-])((?:PT|CN|RG|EQ|AB|FT|SP|OR|NS)\d{1,2})(?![\w])')
bre = re.compile(r'battery rows? (?:of [^`]{0,30})?`?([A-Z][A-Za-z0-9]*)`?')
used = collections.defaultdict(list)
for i, l in enumerate(plan_lines):
    if mask[i]: continue
    for m in tagre.finditer(l): used[m.group(1)].append(i+1)
print('tags used in prose not in 8.8:', {t: v[:3] for t, v in used.items() if t not in known})
bu = collections.defaultdict(list)
for i, l in enumerate(plan_lines):
    if mask[i]: continue
    for m in re.finditer(r'(?:battery row|battery rows|row) `?(T1|T3|X1|F1w|S7|O3|FT2|C14|A1)`?', l): bu[m.group(1)].append(i+1)
print({k: len(v) for k, v in bu.items()})
# any capitalised short id that the plan calls a battery row but is not committed
for i, l in enumerate(plan_lines):
    if mask[i]: continue
    for m in re.finditer(r'battery rows? `?([A-Z][A-Za-z0-9]{0,3})`?(?![A-Za-z])', l):
        if m.group(1) not in bat: print('battery id not committed', m.group(1), i+1, l[max(0,m.start()-40):m.end()+40])
