from vcommon import *
import json
hdr = (CASE/'header.md').read_text().replace('basis: week_over_week','basis: day_vs_week_earlier').replace('aggregation: mean','aggregation: sum')
hdr = '\n'.join(l for l in hdr.split('\n') if not l.startswith(('current:','base:')))
FL = ['--current','2026-11-29','--base','2026-11-22']
lines = (CASE/'players.csv').read_text().split('\n')
head, rows = lines[0], [r for r in lines[1:] if r]
# players first seen on 2026-11-22 get first_seen 2026-11-21: tie-out untouched, no new players on the base day
new = []
n = 0
for r in rows:
    pid, d, fs = r.split(',')
    if fs == '2026-11-22':
        fs = '2026-11-21'; n += 1
    new.append(f'{pid},{d},{fs}')
print('rows re-dated', n)
p = head + '\n' + '\n'.join(new) + '\n'
paths = variant('newprev0', header=hdr, players=p)
code, err, md, js = run('newprev0', paths, 'header','breakdown','changelog','players', flags=FL)
print('exit', code, err.strip()[:120].replace(str(RUNS),'<runs>'))
print('\n'.join(l for l in section(md,'Data checks').split('\n') if 'players tie-out' in l))
print(section(md,'Lifecycle'))
d = json.loads(js)
for e in d['ledger']:
    if 'new_change_pct' in e['location']:
        print(json.dumps(e))
ns = section(md,'Not shown'); print('-- Not shown:'); print(ns[:1500])
