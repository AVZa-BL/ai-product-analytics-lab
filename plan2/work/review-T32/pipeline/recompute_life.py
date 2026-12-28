"""Independent lifecycle flows from a players file (own code)."""
import csv, datetime as dt
D = dt.date.fromisoformat

def load(path):
    act = {}; fs = {}
    for r in csv.DictReader(open(path)):
        act.setdefault(D(r['date']), set()).add(r['player_id']); fs[r['player_id']] = D(r['first_seen'])
    return act, fs

def window_set(act, a, b):
    s = set(); d = a
    while d <= b:
        s |= act.get(d, set()); d += dt.timedelta(days=1)
    return s

def flows(act, fs, before, base, cur):
    def one(e, l, first):
        new = sum(1 for p in l if fs[p] >= first)
        ret = len(e & l); res = sum(1 for p in l - e if fs[p] < first); ch = len(e - l)
        # identity check from first principles
        return dict(before=len(e), after=len(l), new=new, retained=ret, resurrected=res, churned=ch,
                    ids=(len(l) == new + ret + res and len(e) == ret + ch),
                    qr=(round((new + res) / ch, 2) if ch else None))
    B, C, A = (window_set(act, *w) for w in (before, base, cur))
    return one(C, A, cur[0]), one(B, C, base[0])

if __name__ == '__main__':
    import sys
    act, fs = load('case44/players.csv')
    d = D
    w1, w0 = flows(act, fs, (d('2026-11-15'),) * 2, (d('2026-11-22'),) * 2, (d('2026-11-29'),) * 2)
    print(w1); print(w0)
    print('new change pct', round(100 * (w1['new'] / w0['new'] - 1), 2))
    # a week pair (for the week-based as_given probe)
    w1, w0 = flows(act, fs, (d('2026-11-09'), d('2026-11-15')), (d('2026-11-16'), d('2026-11-22')), (d('2026-11-23'), d('2026-11-29')))
    print('week', w1); print(w0)
