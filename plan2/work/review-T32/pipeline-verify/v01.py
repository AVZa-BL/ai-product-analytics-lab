from vcommon import *
hdr = (CASE/'header.md').read_text().replace('basis: week_over_week','basis: day_vs_week_earlier').replace('aggregation: mean','aggregation: sum')
hdr = '\n'.join(l for l in hdr.split('\n') if not l.startswith(('current:','base:')))
FL = ['--current','2026-11-29','--base','2026-11-22']
lines = (CASE/'players.csv').read_text().split('\n')
head, rows = lines[0], [r for r in lines[1:] if r]
def show(tag, md, code, err):
    print('=====', tag, 'exit', code, err.strip()[:200])
    dc = section(md,'Data checks')
    print('\n'.join(l for l in dc.split('\n') if 'players tie-out' in l or 'passed' in l and 'failed' in l))
    print('-- Lifecycle'); print(section(md,'Lifecycle')[:1500])
    ns = section(md,'Not shown')
    print('-- Not shown (matching):'); print('\n'.join(l for l in ns.split('\n') if any(k in l.lower() for k in ('lifecycle','players','identit','new_players'))))
# full file
paths = variant('full', header=hdr)
code, err, md, js = run('full', paths, 'header','breakdown','changelog','players', flags=FL)
show('FULL', md, code, err)
# missing current day
p = head+'\n'+'\n'.join(r for r in rows if r.split(',')[1] != '2026-11-29')+'\n'
paths = variant('miss_cur', header=hdr, players=p)
code, err, md, js = run('miss_cur', paths, 'header','breakdown','changelog','players', flags=FL)
show('MISSING CURRENT DAY 11-29', md, code, err)
# missing base day
p = head+'\n'+'\n'.join(r for r in rows if r.split(',')[1] != '2026-11-22')+'\n'
paths = variant('miss_base', header=hdr, players=p)
code, err, md, js = run('miss_base', paths, 'header','breakdown','changelog','players', flags=FL)
show('MISSING BASE DAY 11-22', md, code, err)
