"""An independent implementation of the figures of T26 (events) and T31/T32 (lifecycle).

Written from CONTRACT.md 2, 3, 6, 9, 14 and the committed contract 4.3, 4.4, 4.8, 4.9.
It uses csv, datetime and fractions only; nothing of analyst_iv_diagnose.
"""
import csv
import datetime as dt
from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction as F

L = 14
K_WEEKS = 4
SHARE_FLOOR = F(1, 10)
GROSS_FLOOR = F(1, 10)
N_MIN = 4
D = dt.timedelta


def d(text):
    return dt.date.fromisoformat(text)


# ---------------------------------------------------------------- reading
def read_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def read_header(path):
    out = {}
    for line in open(path):
        if ":" in line:
            k, _, v = line.partition(":")
            out[k.strip()] = v.strip()
    return out


def rng(text):
    a, _, b = text.partition("..")
    return d(a), d(b or a)


def days(first, last):
    n = (last - first).days + 1
    return [first + D(days=i) for i in range(n)]


# ---------------------------------------------------------------- series
def series_from(rows, dims):
    """cells[(dimvalues)] -> {day: value}; total -> {day: value} (total row if any, else sum)."""
    cells = {}
    total_rows = {}
    for r in rows:
        day = d(r["period"])
        key = tuple(r[x] for x in dims)
        v = F(r["value"])
        if all(k == "(total)" for k in key):
            total_rows[day] = total_rows.get(day, F(0)) + v
            continue
        cells.setdefault(key, {})
        cells[key][day] = cells[key].get(day, F(0)) + v
    if total_rows:
        total = total_rows
    else:
        total = {}
        for c in cells.values():
            for day, v in c.items():
                total[day] = total.get(day, F(0)) + v
    return cells, total


def dim_series(cells, dims):
    """'dim=value' -> {day: value} (sum over the other dimensions)."""
    out = {}
    for key, ser in cells.items():
        for i, dim in enumerate(dims):
            name = f"{dim}={key[i]}"
            out.setdefault(name, {})
            for day, v in ser.items():
                out[name][day] = out[name].get(day, F(0)) + v
    return out


def window_sum(ser, win):
    return sum((ser.get(day, F(0)) for day in win), F(0))


# ---------------------------------------------------------------- rank / onset
def earlier_changes(ser, cur_first, cur_last):
    """changes[0] = current vs base, then the earlier like-for-like ones; windows stepping back 7 days
    while every day is present."""
    sums = []
    first, last = cur_first, cur_last
    while all(x in ser for x in days(first, last)):
        sums.append(window_sum(ser, days(first, last)))
        first -= D(days=7)
        last -= D(days=7)
    if len(sums) < 2 or sums[1] == 0:
        return None
    ch = [a / b - 1 for a, b in zip(sums, sums[1:]) if b != 0]
    return ch


def position(ch):
    cur, earlier = ch[0], ch[1:]
    n = len(earlier)
    allc = sorted(ch)
    half, odd = divmod(len(allc), 2)
    med = allc[half] if odd else (allc[half - 1] + allc[half]) / 2
    if n < N_MIN:
        return "cannot_be_judged"
    if all(abs(cur - med) > abs(x - med) for x in earlier):
        return "beyond_all"
    if min(earlier) <= cur <= max(earlier):
        return "within"
    return "edge"


def onset(ser, base_first, cur_last, direction):
    """4.3 written from the contract: first d in the pair such that every e in d..cur_last lies
    beyond the extreme of the 4 days of e's weekday in the 28 days before d."""
    pair = days(base_first, cur_last)
    need = days(base_first - D(days=7 * K_WEEKS), cur_last)
    if not all(x in ser for x in need):
        return "none"
    for cand in pair:
        ok = True
        for e in days(cand, cur_last):
            base = [x for x in days(cand - D(days=7 * K_WEEKS), cand - D(days=1)) if x.weekday() == e.weekday()]
            assert len(base) == K_WEEKS
            vals = [ser[x] for x in base]
            if direction == "fall":
                ok = ser[e] < min(vals)
            else:
                ok = ser[e] > max(vals)
            if not ok:
                break
        if ok:
            return "not_located" if cand == base_first else cand
    return "none"


# ---------------------------------------------------------------- events
class Ev:
    def __init__(self, i, row):
        self.id = f"ev{i}"
        self.start = d(row["start"])
        self.end = d(row["end"]) if row.get("end") else self.start
        self.kind = row["kind"]
        self.scope = [] if row["scope"] == "all" else [tuple(p.split("=", 1)) for p in row["scope"].split(";")]
        self.scope_text = row["scope"]
        self.text = row["text"]


def read_events(path):
    return [Ev(i, r) for i, r in enumerate(read_rows(path), 1)]


def meets(ev, a, b):
    return ev.start <= b and ev.end >= a


def intersects(s1, s2):
    m = dict(s1)
    return all(m.get(k, v) == v for k, v in s2)


def relations(events, cells, dims, onsets):
    """cells: {key tuple: (base, current)}; onsets: {series: onset}. Returns {ev id: dict of figures}."""
    delta = sum((c - b for b, c in cells.values()), F(0))
    t0 = sum((b for b, c in cells.values()), F(0))
    out = {}
    for ev in events:
        if any(dim not in dims for dim, _ in ev.scope):
            continue
        ins = [(b, c) for key, (b, c) in cells.items() if all(key[dims.index(dim)] == v for dim, v in ev.scope)]
        outs = [(b, c) for key, (b, c) in cells.items() if not all(key[dims.index(dim)] == v for dim, v in ev.scope)]
        din = sum((c - b for b, c in ins), F(0))
        dout = sum((c - b for b, c in outs), F(0))
        assert din + dout == delta
        if delta == 0 or abs(delta) < GROSS_FLOOR * (abs(din) + abs(dout)):
            moved = "cannot_say"
        else:
            moved = "yes" if din / delta >= SHARE_FLOOR else "no"
        withheld = delta == 0 or abs(din) < SHARE_FLOOR * abs(delta)
        if len(ev.scope) == 0:
            series = "all"
        elif len(ev.scope) == 1:
            series = f"{ev.scope[0][0]}={ev.scope[0][1]}"
        else:
            series = "all"
        on = onsets.get(series, "none")
        rel = dict(series=series, scope_moved=moved, scope_share=None if withheld else din / delta,
                   scope_share_base=sum((b for b, c in ins), F(0)) / t0, onset=on)
        if isinstance(on, dt.date):
            others = [o for o in events if o.id != ev.id and meets(o, on - D(days=L), on + D(days=L))]
            rel.update(
                in_window="yes" if meets(ev, on - D(days=L), on) else "no",
                lag_start=(on - ev.start).days,
                lag_end=(on - ev.end).days,
                overlaps=len(others),
                overlaps_in_scope=sum(intersects(o.scope, ev.scope) for o in others),
            )
        else:
            rel.update(in_window="no")
        out[ev.id] = rel
    return out


def candidates(events, onsets, rels, pair_first, pair_last):
    moved = {i for i, r in rels.items() if r["scope_moved"] == "yes"}
    out = {}
    for series, on in onsets.items():
        if not isinstance(on, dt.date):
            continue
        listed = [e for e in events if meets(e, on - D(days=L), on)]
        n = len(listed)
        n_days = days(pair_first, pair_last)
        out[series] = dict(
            n_in_L=n,
            n_window_scope=sum(e.id in moved for e in listed),
            n_on_onset_day=sum(meets(e, on, on) for e in events),
            n_days_at_least=sum(1 for x in n_days if sum(meets(e, x - D(days=L), x) for e in events) >= n),
            n_days_checked=len(n_days),
        )
    return out


def coverage(events):
    first = min(e.start for e in events)
    last = max(e.end for e in events)
    return dict(events_listed=len(events), first_date=first, last_date=last)


# ---------------------------------------------------------------- lifecycle
def active_sets(rows):
    sets = {}
    first = {}
    for r in rows:
        sets.setdefault(d(r["date"]), set()).add(r["player_id"])
        first.setdefault(r["player_id"], d(r["first_seen"]))
    return sets, first


def union(sets, win):
    out = set()
    for x in win:
        out |= sets.get(x, set())
    return out


def flows(earlier, later, f, first_seen):
    new = {p for p in later if first_seen[p] >= f}
    retained = earlier & later
    resurrected = {p for p in later - earlier if first_seen[p] < f}
    churned = earlier - later
    return dict(
        active_before=len(earlier), active_after=len(later), new=len(new), retained=len(retained),
        resurrected=len(resurrected), churned=len(churned),
        identities=(len(later) == len(new) + len(retained) + len(resurrected))
        and (len(earlier) == len(retained) + len(churned)),
        quick_ratio=F(len(new) + len(resurrected), len(churned)) if churned else None,
    )


# ---------------------------------------------------------------- formats
def half_up(x, places):
    q = Decimal(x.numerator) / Decimal(x.denominator) if isinstance(x, F) else Decimal(x)
    # exact: use Fraction arithmetic to avoid Decimal context rounding
    scaled = x * (10 ** places)
    sign = -1 if scaled < 0 else 1
    a = abs(scaled)
    whole = a.numerator // a.denominator
    rem = a - whole
    if rem >= F(1, 2):
        whole += 1
    val = sign * whole
    text = f"{abs(val) // 10**places}"
    if places:
        text += "." + f"{abs(val) % 10**places:0{places}d}"
    if val < 0:
        text = "-" + text
    return text


def pct1(x):
    return half_up(x * 100, 1)


def pct2(x):
    return half_up(x * 100, 2)


def ratio2(x):
    return half_up(x, 2)
