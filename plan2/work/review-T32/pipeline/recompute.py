"""Independent recomputation of the event relations from the files (own code, no analyst_iv_diagnose)."""
import csv, datetime as dt, statistics
from fractions import Fraction
from pathlib import Path

D = dt.date.fromisoformat
L = 14

def read_breakdown(path):
    rows = list(csv.DictReader(open(path)))
    cells = {}   # (date, platform, country) -> value (not total)
    tot = {}
    for r in rows:
        d = D(r['period']); v = int(r['value'])
        if r['platform'] == '(total)':
            tot[d] = v
        else:
            cells[(d, r['platform'], r['country'])] = v
    return cells, tot

def series(cells, tot, dim=None, val=None):
    s = {}
    if dim is None:
        for d, v in tot.items(): s[d] = v
    else:
        for (d, p, c), v in cells.items():
            if {'platform': p, 'country': c}[dim] == val: s[d] = s.get(d, 0) + v
    return s

def onset(s, cur_end, base_start, fall=True, k=4):
    """first d >= base_start with every e in d..cur_end beyond min/max of same weekday over 4 weeks before d"""
    d = base_start
    out = None
    while d <= cur_end:
        ok = True
        e = d
        while e <= cur_end:
            ref = [s[x] for x in (e - dt.timedelta(days=7 * m) for m in range(1, 60)) if d - dt.timedelta(days=28) <= x < d]
            ref = [s[x] for x in [y for y in (d - dt.timedelta(days=j) for j in range(1, 29)) if y.weekday() == e.weekday()]]
            if fall and not (s[e] < min(ref)): ok = False; break
            if not fall and not (s[e] > max(ref)): ok = False; break
            e += dt.timedelta(days=1)
        if ok:
            out = d; break
        d += dt.timedelta(days=1)
    return out

def events(path):
    out = []
    for i, r in enumerate(csv.DictReader(open(path)), 1):
        s = D(r['start']); e = D(r['end']) if r['end'] else s
        out.append(dict(id=f'ev{i}', start=s, end=e, kind=r['kind'], scope=r['scope'], text=r['text']))
    return out

def meets(ev, a, b):
    return ev['start'] <= b and ev['end'] >= a

def pairs(sc):
    return {} if sc == 'all' else dict(p.split('=') for p in sc.split(';'))

def scope_intersects(a, b):
    pa, pb = pairs(a), pairs(b)
    return not any(k in pb and pb[k] != v for k, v in pa.items())

def recompute(case_dir, cur=(D('2026-11-23'), D('2026-11-29')), base=(D('2026-11-16'), D('2026-11-22')), chlog=None):
    cells, tot = read_breakdown(Path(case_dir) / 'breakdown.csv')
    evs = events(chlog or Path(case_dir) / 'changelog.csv')
    cur_s, cur_e = cur; b_s, b_e = base
    # window values (mean): use cells for crossed deltas
    def wsum(pred, a, b):
        return sum(v for (d, p, c), v in cells.items() if a <= d <= b and pred(p, c))
    T1 = wsum(lambda p, c: True, cur_s, cur_e); T0 = wsum(lambda p, c: True, b_s, b_e)
    delta = T1 - T0
    fall = delta < 0
    res = {'T0': T0, 'T1': T1, 'change_pct': 100 * (T1 / T0 - 1)}
    total = series(cells, tot)
    ons = {}
    ons['all'] = onset(total, cur_e, b_s, fall)
    segs = sorted({e['scope'] for e in evs if e['scope'] != 'all'})
    for sc in segs:
        if ';' in sc:
            ons[sc] = ons['all']; continue
        dim, val = sc.split('=')
        ons[sc] = onset(series(cells, tot, dim, val), cur_e, b_s, fall)
    out = {}
    for ev in evs:
        sc = ev['scope']
        if sc == 'all':
            din = delta; base_in = T0
        else:
            pr = pairs(sc)
            f = lambda p, c: all({'platform': p, 'country': c}[k] == v for k, v in pr.items())
            din = wsum(f, cur_s, cur_e) - wsum(f, b_s, b_e)
            base_in = wsum(f, b_s, b_e)
        share = 100 * din / delta if delta else None
        o = ons[sc]
        r = dict(onset=o, share=share, share_base=100 * base_in / T0, moved=('yes' if share is not None and share >= 10.0 else 'no'))
        if o is not None:
            r['lag_start'] = (o - ev['start']).days; r['lag_end'] = (o - ev['end']).days
            r['in_window'] = 'yes' if meets(ev, o - dt.timedelta(days=L), o) else 'no'
            others = [x for x in evs if x is not ev and meets(x, o - dt.timedelta(days=L), o + dt.timedelta(days=L))]
            r['overlaps'] = len(others)
            r['overlaps_in_scope'] = sum(1 for x in others if scope_intersects(x['scope'], sc))
        out[ev['id']] = r
    cand = {}
    days = [cur_s - dt.timedelta(days=7) + dt.timedelta(days=i) for i in range(14)]
    for sc, o in ons.items():
        if o is None: continue
        inL = [x for x in evs if meets(x, o - dt.timedelta(days=L), o)]
        # own scope moved: relation scope_moved of that event
        n_in_L = len(inL)
        n_win_scope = sum(1 for x in inL if out[x['id']]['moved'] == 'yes')
        n_on = sum(1 for x in evs if x['start'] <= o <= x['end'])
        n_days = sum(1 for d in days if sum(1 for x in evs if meets(x, d - dt.timedelta(days=L), d)) >= n_in_L)
        cand[sc] = dict(n_in_L=n_in_L, n_window_scope=n_win_scope, n_on_onset_day=n_on, n_days_at_least=n_days, n_days_checked=14)
    return res, ons, out, cand

if __name__ == '__main__':
    import sys, pprint
    r, o, out, c = recompute(sys.argv[1])
    pprint.pprint(r); pprint.pprint(o)
    for k, v in out.items(): print(k, v)
    pprint.pprint(c)
