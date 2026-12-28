from vcommon import *
import csv, datetime as dt
rows = list(csv.DictReader(open(CASE/'players.csv')))
act = {}
for r in rows:
    act.setdefault(r['date'], set()).add(r['player_id'])
def week(a, b):
    d = dt.date.fromisoformat(a); s = set()
    while d <= dt.date.fromisoformat(b):
        s |= act.get(d.isoformat(), set()); d += dt.timedelta(days=1)
    return len(s)
weeks = {'2026-W46': ('2026-11-09','2026-11-15'), '2026-W47': ('2026-11-16','2026-11-22'), '2026-W48': ('2026-11-23','2026-11-29')}
size = {k: week(*v) for k, v in weeks.items()}
print('weekly distinct', size)
hdr = (CASE/'header.md').read_text().replace('aggregation: mean','aggregation: as_given').replace('weekly figure is the mean of the seven daily values','weekly distinct players')
bd_tot = 'period,platform,value\n' + ''.join(f'{k},iOS,{v*7//10}\n{k},Android,{v-v*7//10}\n{k},(total),{v}\n' for k,v in size.items())
bd_nat = 'period,value\n' + ''.join(f'{k},{v}\n' for k,v in size.items())
txt = (CASE/'players.csv').read_text().split('\n')
head, prow = txt[0], [r for r in txt[1:] if r]
def pl(pred): return head+'\n'+'\n'.join(r for r in prow if pred(r.split(',')[1]))+'\n'
def show(tag, md, code, err):
    print('=====', tag, 'exit', code, err.strip()[:160].replace(str(RUNS),'<runs>'))
    dc = section(md,'Data checks').split('\n')
    print('\n'.join(l for l in dc if 'players tie-out' in l or 'parts sum' in l or 'passed,' in l or ' passed, ' in l))
    lc = section(md,'Lifecycle').split('\n')
    print('\n'.join(l for l in lc if l.startswith(('| active after','| new |','| churned |','| new change','| quick ratio |','| identities'))))
for tag, bd, f in [('wk_ok', bd_tot, lambda d: True), ('wk_missing_wed', bd_tot, lambda d: d != '2026-11-25'), ('wk_file_ends_1127', bd_tot, lambda d: d <= '2026-11-27'),
                   ('wk_natural_shape_full', bd_nat, lambda d: True)]:
    paths = variant(tag, header=hdr, breakdown=bd, players=pl(f))
    code, err, md, js = run(tag, paths, 'header','breakdown','players')
    show(tag, md, code, err)
