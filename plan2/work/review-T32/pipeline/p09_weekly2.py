import sys, json, datetime as dt
sys.path.insert(0, '.')
from common import *
import recompute_life as RL
D = dt.date.fromisoformat
act, fs = RL.load('case44/players.csv')
weeks = {'2026-W46': ('2026-11-09', '2026-11-15'), '2026-W47': ('2026-11-16', '2026-11-22'), '2026-W48': ('2026-11-23', '2026-11-29')}
size = {k: len(RL.window_set(act, D(a), D(b))) for k, (a, b) in weeks.items()}
bd = 'period,platform,value\n' + ''.join(f'{k},iOS,{v*7//10}\n{k},Android,{v-v*7//10}\n{k},(total),{v}\n' for k, v in size.items())
hdr = open('case44/header.md').read().replace('aggregation: mean', 'aggregation: as_given').replace('weekly figure is the mean of the seven daily values', 'weekly distinct players')
rows = open('case44/players.csv').read().split('\n')
head, rows = rows[0], [r for r in rows[1:] if r]
variants = {
  'wk_ok': head + '\n' + '\n'.join(rows) + '\n',
  'wk_missing_wed': head + '\n' + '\n'.join(r for r in rows if r.split(',')[1] != '2026-11-25') + '\n',
  'wk_short_file_end': head + '\n' + '\n'.join(r for r in rows if r.split(',')[1] <= '2026-11-27') + '\n',
}
for name, pl in variants.items():
    paths = variant(name, header=hdr, breakdown=bd, players=pl)
    code, err, md, js = run(name, paths, 'header', 'breakdown', 'players')
    print('=====', name, 'exit', code, err.strip()[:200].replace(str(RUNS), '<runs>'))
    dc = [l for l in section(md, 'Data checks').split('\n') if 'players tie-out' in l]
    print('   ', dc)
    lc = [l for l in section(md, 'Lifecycle').split('\n') if l.startswith(('| active after', '| new |', '| churned |', '| new change', '| quick ratio |', '| identities'))]
    print('\n'.join('    ' + l for l in lc))
