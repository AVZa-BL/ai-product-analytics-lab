"""The rest of the independent reference: range, contrast, installs, splits, looks.  No analyst_iv_diagnose."""

from __future__ import annotations

from datetime import date, timedelta
from fractions import Fraction

from ref import Ref, newcombe, wilson

N_MIN = 4
K_WEEKS = 4


def rank(current: Fraction, earlier: list[Fraction]):
    n = len(earlier)
    allv = sorted([current, *earlier])
    h, odd = divmod(len(allv), 2)
    median = allv[h] if odd else (allv[h - 1] + allv[h]) / 2
    if n < N_MIN:
        pos = "cannot_be_judged"
    elif all(abs(current - median) > abs(c - median) for c in earlier):
        pos = "beyond_all"
    elif min(earlier) <= current <= max(earlier):
        pos = "within"
    else:
        pos = "edge"
    return dict(
        current=current,
        n=n,
        p_min=Fraction(1, n + 1),
        median=median,
        low=min(earlier, default=None),
        high=max(earlier, default=None),
        position=pos,
    )


def retention_range(ref: Ref, age: int):
    """Tiles of 7 cohort days stepping back from the current window's last day; None when < 2 usable."""
    values = []
    last = ref.cur[1]
    while True:
        first = last - timedelta(days=6)
        state, size, kept, whole = ref.window(first, last, age, None, "all")
        if state != "observable" or size == 0:
            break
        values.append(Fraction(kept, size))
        last = last - timedelta(days=7)
    if len(values) < 2:
        return None
    changes = [a - b for a, b in zip(values, values[1:])]
    return rank(changes[0], changes[1:])


def contrast(ref: Ref, start: date, dim, seg, age: int):
    """The event contrast over the whole weeks each side; None when no whole week or not observable."""
    starts = [r.start for r in ref.rows]
    ends = [r.end for r in ref.rows]
    first, last = min(starts), max(ends)
    w = min((start - first).days // 7, ((last - start).days + 1) // 7)
    if w < 1:
        return None
    days = 7 * w
    before = ref.window(start - timedelta(days=days), start - timedelta(days=1), age, dim, seg)
    after = ref.window(start, start + timedelta(days=days - 1), age, dim, seg)
    if before[0] != "observable" or after[0] != "observable":
        return None
    if before[1] == 0 or after[1] == 0:
        return None
    lo, hi = newcombe(after[2], after[1], before[2], before[1], 0.95)
    return dict(
        before=Fraction(before[2], before[1]),
        after=Fraction(after[2], after[1]),
        low=lo,
        high=hi,
        days=days,
    )


def daily_sizes(ref: Ref, dim, seg) -> dict[date, int]:
    out = {}
    for (s, e, d, g), size in ref.size_index.items():
        if (d, g) == (dim, seg):
            out[s] = size
    return out


def installs_onset(daily: dict[date, int], base_first: date, cur_last: date, direction: str):
    """4.3: the first day d (not before the base window's first day) such that every later day e up to the
    window's end lies strictly beyond the extreme of the 4 nearest earlier same weekdays before d."""
    need_first = base_first - timedelta(weeks=K_WEEKS)
    day = need_first
    while day <= cur_last:
        if day not in daily:
            return None  # not enough days: no onset search (days_checked 0)
        day += timedelta(days=1)
    d = base_first
    while d <= cur_last:
        ok = True
        e = d
        while e <= cur_last:
            # the 4 latest dates before d with e's weekday
            cand = []
            x = d - timedelta(days=1)
            while len(cand) < K_WEEKS:
                if x.weekday() == e.weekday():
                    cand.append(x)
                x -= timedelta(days=1)
            vals = [daily[c] for c in cand]
            beyond = daily[e] < min(vals) if direction == "fall" else daily[e] > max(vals)
            if not beyond:
                ok = False
                break
            e += timedelta(days=1)
        if ok:
            return "not_located" if d == base_first else d
        d += timedelta(days=1)
    return "none"


def installs(ref: Ref, dim, seg, direction: str):
    daily = daily_sizes(ref, dim, seg)
    cur_days = [ref.cur[0] + timedelta(days=i) for i in range((ref.cur[1] - ref.cur[0]).days + 1)]
    base_days = [ref.base[0] + timedelta(days=i) for i in range((ref.base[1] - ref.base[0]).days + 1)]
    if ref.week:
        base_total = daily.get(ref.base[0], 0) if ref.base in [(a, b) for (a, b, d, g) in ref.size_index] else 0
        cur_total = daily.get(ref.cur[0], 0)
        base_total = ref.size_index.get((ref.base[0], ref.base[1], dim, seg), 0)
        cur_total = ref.size_index.get((ref.cur[0], ref.cur[1], dim, seg), 0)
        if base_total == 0:
            return None
        return dict(base=base_total, current=cur_total, change=Fraction(cur_total, base_total) - 1, first=None, days=None, onset=None)
    base_total = sum(daily.get(d, 0) for d in base_days)
    cur_total = sum(daily.get(d, 0) for d in cur_days)
    if base_total == 0:
        return None
    beyond = []
    for d in cur_days:
        a, b = daily.get(d), daily.get(d - timedelta(days=7))
        if a is None or b is None:
            continue
        if (a < b) if direction == "fall" else (a > b):
            beyond.append(d)
    onset = installs_onset(daily, ref.base[0], ref.cur[1], direction)
    return dict(
        base=base_total,
        current=cur_total,
        change=Fraction(cur_total, base_total) - 1,
        first=beyond[0] if beyond else "none",
        days=len(beyond),
        onset=onset,
    )


def split_effects(parts: list[tuple[int, int, int, int]]):
    """Parts: (num0, den0, num1, den1) per segment; the midpoint rate and mix effects (design 4.5)."""
    A0 = sum(p[0] for p in parts)
    B0 = sum(p[1] for p in parts)
    A1 = sum(p[2] for p in parts)
    B1 = sum(p[3] for p in parts)
    rate = mix = Fraction(0)
    terms = []
    for n0, d0, n1, d1 in parts:
        if d0 == 0 and d1 == 0:
            terms.append(Fraction(0))
            continue
        w0, w1 = Fraction(d0, B0), Fraction(d1, B1)
        # 4.5 entry and exit: a segment with no denominator in one window takes the other window's rate
        r0 = Fraction(n0, d0) if d0 else Fraction(n1, d1)
        r1 = Fraction(n1, d1) if d1 else Fraction(n0, d0)
        rate += (w0 + w1) / 2 * (r1 - r0)
        mix += (r0 + r1) / 2 * (w1 - w0)
        terms.append((w0 + w1) / 2 * (r1 - r0))
    return rate, mix, terms, Fraction(A1, B1) - Fraction(A0, B0)
