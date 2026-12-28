import sys, csv, io
sys.path.insert(0, '.')
from common import *
rows = list(csv.DictReader(open('case44/breakdown.csv')))
per = {}
for r in rows:
    if r['platform'] != '(total)': per[r['period']] = per.get(r['period'], 0) + 1
out = io.StringIO(); w = csv.writer(out); w.writerow(['period', 'platform', 'country', 'numerator', 'denominator'])
for r in rows:
    den = 10000 * (per[r['period']] if r['platform'] == '(total)' else 1)
    w.writerow([r['period'], r['platform'], r['country'], r['value'], den])
paths = variant('ratio', breakdown=out.getvalue())
for roles in (('header', 'brief', 'breakdown', 'changelog'), ('header', 'brief', 'breakdown', 'changelog', 'players')):
    code, err, md, js = run('ratio_%d' % len(roles), paths, *roles)
    print('=====', len(roles), 'exit', code, err.strip()[:300].replace(str(RUNS), '<runs>'))
    if md:
        g = [l for l in section(md, 'What coincides').split('\n') if ' gate.state ' in l]
        print('   ', [x[:150] for x in g])
        ev5 = section(md, 'What coincides'); i = ev5.index('ev5 '); print(ev5[i:i+1500])
        print([l[:200] for l in section(md, 'Not shown').split('\n') if any(k in l for k in ('relations_not', 'lifecycle', 'new_players', 'no_change'))])
        print('events table row:', [l for l in section(md, 'What coincides').split('\n') if l.startswith('| ev5')][0][:250])
