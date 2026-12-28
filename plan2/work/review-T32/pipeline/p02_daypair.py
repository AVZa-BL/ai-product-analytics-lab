import sys
sys.path.insert(0, '.')
from common import *
hdr = open('case44/header.md').read().replace('basis: week_over_week', 'basis: day_vs_week_earlier').replace('aggregation: mean', 'aggregation: sum')
hdr = '\n'.join(l for l in hdr.split('\n') if not l.startswith(('current:', 'base:')))
paths = variant('daypair', header=hdr)
code, err, md, js = run('daypair', paths, 'header', 'brief', 'breakdown', 'changelog', 'players', flags=['--current', '2026-11-29', '--base', '2026-11-22'])
print('exit', code, err[:500])
print([l for l in md.split('\n') if l.startswith('## ')])
for t in ('Mapping', 'Data checks', 'Lifecycle', 'Not shown'):
    print('#####', t); print(section(md, t)[:3500])
gl = section(md, 'What coincides')
print('#####', 'gates'); print('\n'.join(gl.split('\n')[:40]))
