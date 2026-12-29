"""Check 3: the plan's own totals vs its own tables (Verification evidence), index vs evidence, the per-task bullet counts ('(k of n)')."""
import re, sys, json, collections
sys.path.insert(0, '.')
from common import *
start = next(i for i, l in enumerate(plan_lines) if l.startswith('## Verification evidence'))
end = next(i for i, l in enumerate(plan_lines) if l.startswith('## Decisions made while planning'))
tabs = collections.defaultdict(list)   # table kind -> rows
cur = None
for i in range(start, end):
    l = plan_lines[i]
    if l.startswith('| Task | Title | Changes tried'): cur = 'mut'; continue
    if l.startswith('| Task | Title |') and 'Tests' in l: cur = 'tests'; print('tests header', l); continue
    if l.startswith('| ---'): continue
    if not l.startswith('|'): 
        if cur and not l.strip(): pass
        else: cur = None if not l.startswith('|') else cur
    if cur and l.startswith('| [T'):
        c = [x.strip() for x in l.strip().strip('|').split(' | ')]
        tabs[cur].append(c)
print({k: len(v) for k, v in tabs.items()})
mut = tabs['mut']
t = sum(int(c[2].replace(',', '')) for c in mut); r = sum(int(c[3].replace(',', '')) for c in mut); n = sum(int(c[4].replace(',', '')) for c in mut)
print('mutation rows', len(mut), 'tried', t, 'refused', r, 'not refused', n, 'tasks with >=1 not refused', sum(1 for c in mut if int(c[4]) > 0))
bad = [c[0][:6] for c in mut if int(c[2].replace(',', '')) != int(c[3].replace(',', '')) + int(c[4].replace(',', ''))]
print('rows where tried != refused + not refused:', bad)
# per-task bullet lists "**Tnn** (k of n):"  -> count bullets
txt = plan_lines
sect = {}
for i in range(start, end):
    m = re.match(r'\*\*(T\d\d)\*\* \((\d+) of (\d+)\):', plan_lines[i])
    if m:
        j = i+1; nb = 0
        while j < end and (plan_lines[j].startswith('- ') or not plan_lines[j].strip()):
            if plan_lines[j].startswith('- '): nb += 1
            j += 1
        sect[m.group(1)] = (int(m.group(2)), int(m.group(3)), nb)
mm = {re.match(r'\[(T\d\d)\]', c[0]).group(1): c for c in mut}
for tid, (k, nn, nb) in sorted(sect.items()):
    c = mm.get(tid)
    flag = ''
    if c and (int(c[4]) != k or int(c[2]) != nn): flag += ' TABLE-DIFF'
    if nb != k: flag += f' bullets={nb}'
    if flag: print(tid, k, 'of', nn, flag, '(table', c[2:5] if c else None, ')')
print('tasks with a (k of n) list', len(sect), 'tasks with not refused >0 in table', sum(1 for c in mut if int(c[4])>0))
miss = [re.match(r'\[(T\d\d)\]', c[0]).group(1) for c in mut if int(c[4])>0 and re.match(r'\[(T\d\d)\]', c[0]).group(1) not in sect]
print('table says not refused but no list:', miss)
# equivalents: count bullets containing 'equivalent'
eq = sum(1 for i in range(start, end) if plan_lines[i].startswith('- ') and re.search(r': (an )?equivalent', plan_lines[i]))
print('bullets whose reason begins "equivalent"', eq)
# evidence table of tests
for c in tabs['tests'][:3]: print(c)
