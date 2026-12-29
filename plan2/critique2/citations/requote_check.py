"""Check 3: front-matter statistics: quotes later re-quoted or deleted, paths quoted more than once, mutations of T00-T17, quoted lines."""
import re, sys, json, collections
sys.path.insert(0, '.')
from common import *
blocks = []   # (path, line, task)
for i, l in enumerate(plan_lines):
    m = re.match(r'<!-- (file|patch): (\S+) -->', l)
    if m: blocks.append((m.group(1), m.group(2), i+1, task[i]))
files = [b for b in blocks if b[0] == 'file']
by = collections.defaultdict(list)
for k, p, ln, t in files: by[p].append((ln, t))
multi = {p: v for p, v in by.items() if len(v) > 1}
print('file blocks', len(files), 'distinct paths', len(by), 'paths quoted more than once', len(multi))
# deletions: lines 'rm ' in commands / 'deletes' in index
dele = set()
for r in json.load(open('index.json')):
    ch = r['changes']
    if ch.startswith('deletes') or '; deletes' in ch:
        for p in re.findall(r'`([^`]+)`', ch.split('deletes', 1)[1]): dele.add('analyst-iv-diagnose/' + p)
later = 0
for p, v in by.items():
    n = len(v)
    later += n - 1 + (1 if p in dele else 0)
print('quotes of a file quoted again later:', sum(len(v) - 1 for v in by.values()), 'plus deleted files', len(dele & set(by)), 'total', later)
rows = {r['id']: r for r in json.load(open('index.json'))}
mut = {}
import glob, os
for p in glob.glob('/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/work/T*/mutations.json'):
    mut[os.path.basename(os.path.dirname(p))] = len(json.load(open(p)))
print('mutations T00-T17', sum(v for k, v in mut.items() if int(k[1:]) <= 17))
# lines inside fenced blocks of task sections, and task-section lines
inside = sum(1 for i in range(len(plan_lines)) if mask[i] and (task[i] or '').startswith('T'))
tl = sum(1 for i in range(len(plan_lines)) if (task[i] or '').startswith('T'))
fl = sum(1 for i in range(len(plan_lines)) if mask[i] and kind[i] == 'file' and (task[i] or '').startswith('T'))
print('task-section lines', tl, 'fenced lines', inside, 'file-block lines', fl)
