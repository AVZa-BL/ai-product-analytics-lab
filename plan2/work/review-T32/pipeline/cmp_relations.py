import sys, re, json, datetime as dt
sys.path.insert(0, '.')
from common import *
import recompute as R

HEAD = "start,end,kind,scope,rollout_share,text\n"
CASES = {
 'none_in_window': HEAD + "2026-09-17,,release,platform=Android,,Android 3.1: new character skins\n2026-10-08,,release,platform=iOS,,iOS 3.2: performance fixes\n",
 'one_event': HEAD + "2026-11-19,,release,platform=iOS,,iOS 3.4: new tutorial\n",
 'campaign_pause': HEAD + "2026-11-18,2026-11-24,campaign,platform=iOS,,Paused iOS paid acquisition push\n2026-11-19,,release,platform=iOS,,iOS 3.4: new tutorial\n",
 'campaign_plain': HEAD + "2026-11-18,2026-11-24,campaign,platform=iOS,,Spring paid install push on iOS\n",
 'holiday_only': HEAD + "2026-11-26,,holiday,all,,US Thanksgiving\n",
 'refuted_release': HEAD + "2026-11-19,,release,platform=Android,,Android 3.6: store listing refresh\n",
 'onset_day': HEAD + "2026-11-23,,release,platform=iOS,,iOS 3.4: new tutorial\n2026-11-25,,incident,all,,Login outage\n",
 'country_scope': HEAD + "2026-11-19,,release,country=US,,US pricing change\n2026-11-19,,release,country=ROW,,ROW pricing change\n",
 'a_week_long': HEAD + "2026-11-16,2026-11-29,experiment_ramp,platform=iOS,0.5,Tutorial ramp\n",
}

def rel(js):
    d = {}
    for e in json.loads(js)['ledger']:
        m = re.match(r'relation\|metric=".*?"\|win="W1"\|seg="(.*?)"\|ev="(ev\d+)"\|stat="(\w+)"$', e['location'])
        if m: d.setdefault(m.group(2), {})[m.group(3)] = e['text']
        m = re.match(r'candidates\|win="W1"\|seg="(.*?)"\|stat="(\w+)"$', e['location'])
        if m: d.setdefault('cand:' + m.group(1), {})[m.group(2)] = e['text']
    return d

def gates(js):
    d = {}
    for e in json.loads(js)['ledger']:
        m = re.match(r'gate\|ev="(ev\d+)"\|stat="(\w+)"$', e['location'])
        if m: d.setdefault(m.group(1), {})[m.group(2)] = e['text']
    return d

diffs = 0
for name, text in CASES.items():
    paths = variant(name, changelog=text)
    code, err, md, js = run(name, paths, 'header', 'brief', 'breakdown', 'changelog')
    print('=====', name, 'exit', code, err.strip()[:300])
    if code != 0: continue
    printed = rel(js); g = gates(js)
    res, ons, out, cand = R.recompute('case44', chlog=paths['changelog'])
    for ev, r in out.items():
        p = printed.get(ev, {})
        exp = {'onset': str(r['onset']) if r['onset'] else 'none', 'scope_moved': r['moved'], 'in_window': r.get('in_window', 'no')}
        if r['onset']:
            exp.update(lag_start=str(r['lag_start']), lag_end=str(r['lag_end']), overlaps=str(r['overlaps']), overlaps_in_scope=str(r['overlaps_in_scope']))
        if r['share'] is not None and r['share'] > 0.0:
            pass
        for k, v in exp.items():
            if p.get(k) != v:
                diffs += 1; print('  DIFF', ev, k, 'printed', p.get(k), 'recomputed', v)
        # share
        ps = p.get('scope_share')
        if ps not in ('', None) and abs(float(ps) - r['share']) > 0.051:
            diffs += 1; print('  DIFF share', ev, ps, r['share'])
        if r['onset'] is None and any(k in p for k in ('lag_start','overlaps')):
            diffs += 1; print('  DIFF lag printed with no onset', ev)
    for sc, c in cand.items():
        p = printed.get('cand:' + sc, {})
        for k, v in c.items():
            if p.get(k) != str(v):
                diffs += 1; print('  DIFF cand', sc, k, 'printed', p.get(k), 'recomputed', v)
    for sc in [k for k in printed if k.startswith('cand:')]:
        if sc[5:] not in cand: diffs += 1; print('  DIFF extra cand', sc)
    print('  states:', {k: v['state'][:70] for k, v in g.items()})
    print('  evidence/chance lines:', [l[:130] for l in section(md, 'What coincides').split('\n') if l.startswith('| ev')][:3])
print('total diffs', diffs)
