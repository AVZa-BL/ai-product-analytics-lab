import sys
sys.path.insert(0, '.')
from common import *
hdr = open('case44/header.md').read().replace('basis: week_over_week', 'basis: day_vs_week_earlier').replace('aggregation: mean', 'aggregation: sum')
hdr = '\n'.join(l for l in hdr.split('\n') if not l.startswith(('current:', 'base:'))) + '\ndata_through: 2026-11-29 14:00\n'
paths = variant('daypair_partial', header=hdr)
code, err, md, js = run('daypair_partial', paths, 'header', 'breakdown', 'changelog', 'players', flags=['--current', '2026-11-29', '--base', '2026-11-22'])
print('exit', code, err.strip()[:300].replace(str(RUNS), '<runs>'))
print([l for l in section(md, 'Data checks').split('\n') if 'partial' in l or 'players' in l])
print(section(md, 'Lifecycle')[:600])
print([l[:230] for l in section(md, 'Not shown').split('\n') if 'partial' in l or 'lifecycle' in l])
