"""Check 3/4: the index table: Tests sum, layer rule, Depends-on vs each task section, Creates/Changes vs file blocks."""
import re, sys, json, collections
sys.path.insert(0, '.')
from common import *
rows = []
for i, l in enumerate(plan_lines[:460]):
    if l.startswith('| [T'):
        c = [x.strip() for x in l.strip().strip('|').split(' | ')]
        m = re.match(r'\[(T\d\d)\]', c[0])
        rows.append(dict(id=m.group(1), title=c[1], step=int(c[2]), layer=int(c[3]),
                         deps=[] if c[4] == 'none' else [x.strip() for x in c[4].split(',')],
                         part=c[5], creates=re.findall(r'`([^`]+)`', c[6]), changes=c[7], tests=(int(c[8].replace(',', '')) if c[8].replace(',','').isdigit() else 0), risk=c[9], line=i+1))
print('index rows', len(rows), 'sum tests', sum(r['tests'] for r in rows))
byid = {r['id']: r for r in rows}
bad = 0
for r in rows:
    for d in r['deps']:
        if d not in byid: print('unknown dep', r['id'], d); bad += 1
        elif byid[d]['layer'] >= r['layer']: print('LAYER', r['id'], r['layer'], 'depends on', d, byid[d]['layer']); bad += 1
print('layer violations', bad)
# layers: is each layer the longest-path depth? (not claimed; informative only)
# the section 'Depends on' lines are compared in depends_check.py (ranges expanded, transitive mentions allowed)
json.dump(rows, open('index.json', 'w'), indent=1)
