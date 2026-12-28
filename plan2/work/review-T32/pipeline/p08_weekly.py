import sys, json, datetime as dt
sys.path.insert(0, '.')
from common import *
import recompute_life as RL
D = dt.date.fromisoformat
act, fs = RL.load('case44/players.csv')
def wk(a, b): return RL.window_set(act, D(a), D(b))
weeks = {'2026-W46': ('2026-11-09', '2026-11-15'), '2026-W47': ('2026-11-16', '2026-11-22'), '2026-W48': ('2026-11-23', '2026-11-29')}
size = {k: len(wk(*v)) for k, v in weeks.items()}
print('weekly distinct', size)
bd = 'period,value\n' + ''.join(f'{k},{v}\n' for k, v in size.items())
hdr = open('case44/header.md').read().replace('aggregation: mean', 'aggregation: as_given').replace('weekly figure is the mean of the seven daily values', 'weekly distinct players')
paths = variant('weekly', header=hdr, breakdown=bd)
code, err, md, js = run('weekly', paths, 'header', 'brief', 'breakdown', 'changelog', 'players')
print('exit', code, err.strip()[:600].replace(str(RUNS), '<runs>'))
if md:
    print([l for l in md.split('\n') if l.startswith('## ')])
    for t in ('Data checks', 'Lifecycle', 'Not shown'):
        print('##', t); print(section(md, t)[:2500])
    print(section(md, 'What coincides')[:1500])
