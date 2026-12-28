import sys, csv, io, json, datetime as dt, shutil
from pathlib import Path
sys.path.insert(0, '.')
from common import *
import recompute as R
import cmp_relations as C   # reuses the rel() parser; runs its cases at import, harmless
D = dt.date.fromisoformat
rows = list(csv.DictReader(open('case44/breakdown.csv')))
cells = [r for r in rows if r['platform'] != '(total)']
out = io.StringIO(); w = csv.writer(out); w.writerow(['period', 'platform', 'country', 'value'])
tot = {}
for r in cells:
    v = int(r['value'])
    if D(r['period']) >= D('2026-11-24'):
        v = round(v * (1.5 if r['platform'] == 'iOS' else 1.05))
    w.writerow([r['period'], r['platform'], r['country'], v]); tot[r['period']] = tot.get(r['period'], 0) + v
for p, v in tot.items(): w.writerow([p, '(total)', '(total)', v])
folder = Path('variants/rise_src'); shutil.rmtree(folder, ignore_errors=True); folder.mkdir(parents=True)
(folder / 'breakdown.csv').write_text(out.getvalue())
paths = variant('rise', breakdown=out.getvalue())
code, err, md, js = run('rise', paths, 'header', 'brief', 'breakdown', 'changelog')
print('exit', code, err.strip()[:200].replace(str(RUNS), '<runs>'))
res, ons, outp, cand = R.recompute(str(folder), chlog=paths['changelog'])
print('recomputed change', round(res['change_pct'], 2), 'onsets', {k: str(v) for k, v in ons.items()})
printed = C.rel(js)
diffs = 0
for ev, r in outp.items():
    p = printed.get(ev, {})
    exp = {'onset': str(r['onset']) if r['onset'] else 'none', 'scope_moved': r['moved']}
    if r['onset']: exp.update(lag_start=str(r['lag_start']), overlaps=str(r['overlaps']), overlaps_in_scope=str(r['overlaps_in_scope']), in_window=r['in_window'])
    for k, v in exp.items():
        if p.get(k) != v: diffs += 1; print('DIFF', ev, k, p.get(k), v)
for sc, c in cand.items():
    for k, v in c.items():
        if printed.get('cand:' + sc, {}).get(k) != str(v): diffs += 1; print('DIFF cand', sc, k, printed.get('cand:' + sc, {}).get(k), v)
print('diffs', diffs)
print([l[:150] for l in section(md, 'What coincides').split('\n') if ' gate.state ' in l])
print([l for l in section(md, 'Outside the usual range?').split('\n') if 'onset' in l.lower()][:6])
