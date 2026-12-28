import sys, csv, io, json, datetime as dt
sys.path.insert(0, '.')
from common import *
D = dt.date.fromisoformat
rows = list(csv.DictReader(open('case44/breakdown.csv')))
cells = [r for r in rows if r['platform'] != '(total)']
out = io.StringIO(); w = csv.writer(out); w.writerow(['period', 'platform', 'country', 'value']); tot = {}
for r in cells:
    v = int(r['value']); d = D(r['period'])
    if d >= D('2026-11-16'):
        v = round(v * 0.8 * (0.96 ** ((d - D("2026-11-15")).days)))
    w.writerow([r['period'], r['platform'], r['country'], v]); tot[r['period']] = tot.get(r['period'], 0) + v
for p, v in tot.items(): w.writerow([p, '(total)', '(total)', v])
H = "start,end,kind,scope,rollout_share,text\n"
log = H + "2026-11-12,,release,platform=iOS,,iOS 3.3: x\n2026-11-14,2026-11-25,experiment_ramp,all,0.5,Tutorial ramp\n"
paths = variant('notloc', breakdown=out.getvalue(), changelog=log)
code, err, md, js = run('notloc', paths, 'header', 'brief', 'breakdown', 'changelog')
print('exit', code, err.strip()[:200].replace(str(RUNS), '<runs>'))
print([l[:260] for l in section(md, 'Outside the usual range?').split('\n') if 'onset' in l.lower()][:4])
print([l[:230] for l in section(md, 'Not shown').split('\n') if l.split(':')[0] in ('- onset_not_located', '- experiment_ramp_overlaps', '- overlaps', '- relations_not_computed')])
g = section(md, 'What coincides')
print([l[:170] for l in g.split('\n') if ' gate.state ' in l]); print([l[:200] for l in g.split('\n') if l.startswith(('| ev'))])
i = g.index('ev1 '); print(g[i:i+1000])
