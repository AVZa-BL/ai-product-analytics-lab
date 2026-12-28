from vcommon import *
hdr = (CASE/'header.md').read_text().replace('basis: week_over_week','basis: day_vs_week_earlier').replace('aggregation: mean','aggregation: sum')
hdr = '\n'.join(l for l in hdr.split('\n') if not l.startswith(('current:','base:')))
hdr = hdr.rstrip('\n') + '\ndata_through: 2026-11-29 14:00\n'
FL = ['--current','2026-11-29','--base','2026-11-22']
paths = variant('partial', header=hdr)
code, err, md, js = run('partial', paths, 'header','breakdown','changelog','players', flags=FL)
print('exit', code, err.strip()[:150].replace(str(RUNS),'<runs>'))
print('\n'.join(l for l in section(md,'Data checks').split('\n') if 'partial window' in l))
lc = section(md,'Lifecycle').split('\n')
print('\n'.join(lc[:6]))
