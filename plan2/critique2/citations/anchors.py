"""Check 4: every in-document link (#slug), every Tnn / Qnn / 'Step N of Tnn' reference, index vs task sections."""
import re, sys, collections
sys.path.insert(0, '.')
from common import *
def slug(h):
    s = h.strip().lower()
    s = re.sub(r'[`*_]', '', s) if False else s
    s = re.sub(r'[^\w\- ]', '', s)   # github: drop punctuation except hyphen/space/underscore
    return s.replace(' ', '-')
slugs = collections.Counter()
heads = []
for i, l in enumerate(plan_lines):
    if mask[i]: continue
    m = re.match(r'(#{1,6}) +(.*)', l)
    if m:
        h = m.group(2)
        h2 = re.sub(r'`', '', h)
        s = slug(h2)
        n = slugs[s]; slugs[s] += 1
        heads.append((i+1, s if n == 0 else f'{s}-{n}', h))
allslugs = {s for _, s, _ in heads}
print('headings', len(heads))
bad = []
cnt = 0
for i, l in enumerate(plan_lines):
    if mask[i]: continue
    for m in re.finditer(r'\]\(#([^)\s]+)\)', l):
        cnt += 1
        if m.group(1) not in allslugs:
            bad.append((i+1, m.group(1)))
print('anchor links', cnt, 'unresolved', len(bad))
for b in bad[:40]: print(' ', b)
# other link kinds
other = collections.Counter()
for i, l in enumerate(plan_lines):
    if mask[i]: continue
    for m in re.finditer(r'\]\((?!#)([^)\s]+)\)', l):
        other[m.group(1)] += 1
print('non-anchor links', other.most_common(20))
# task ids mentioned vs existing
tids = {f'T{n:02d}' for n in range(0, 39)}
ref = collections.Counter()
for i, l in enumerate(plan_lines):
    for m in re.finditer(r'(?<![\w`/.-])T(\d{2,3})(?![\w])', l):
        ref['T'+m.group(1)] += 1
print('T-ids not in T00..T38:', {k: v for k, v in ref.items() if k not in tids})
qids = {f'Q{n}' for n in range(1, 31)}
qref = collections.Counter()
for i, l in enumerate(plan_lines):
    if mask[i]: continue
    for m in re.finditer(r'(?<![\w`/.#-])Q(\d{1,3})(?![\w])', l):
        qref['Q'+m.group(1)] += 1
print('Q-ids not in Q1..Q30:', {k: v for k, v in qref.items() if k not in qids})
# Step N of Tnn
stepref = []
for i, l in enumerate(plan_lines):
    if mask[i]: continue
    for m in re.finditer(r'[Ss]tep (\d+)(?: of| in)? \[?(T\d\d)', l):
        stepref.append((i+1, m.group(1), m.group(2)))
print('Step N of Tnn refs', len(stepref))
# count "Step k" headings in each task: lines like "**Step k" or "### Step"
stepheads = collections.defaultdict(set)
for i, l in enumerate(plan_lines):
    m = re.match(r'\s*(?:#+ |\*\*)?Step (\d+)\b', l)
    if m and task[i].startswith('T'):
        stepheads[task[i]].add(int(m.group(1)))
for ln, s, t in stepref:
    if int(s) not in stepheads.get(t, set()):
        print('  step ref without step heading', ln, s, t, plan_lines[ln-1][:140])
