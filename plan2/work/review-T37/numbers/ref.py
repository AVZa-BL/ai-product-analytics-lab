"""An independent reference of the retention figures (csv, datetime, fractions, math only).

Written from the contract text (design 4.1, 4.2, 4.3, 4.5, 4.6, 4.7, 4.9) and not from the built code:
it does not import analyst_iv_diagnose.  Exact arithmetic (Fraction) wherever the contract allows;
floats only for the square roots of the two intervals, as in the contract.
"""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction

# ---------------------------------------------------------------- the normal quantile (AS 241, PPND16)


def ppnd16(p: float) -> float:
    q = p - 0.5
    if abs(q) <= 0.425:
        r = 0.180625 - q * q
        num = (
            ((((((2509.0809287301226727 * r + 33430.575583588128105) * r + 67265.770927008700853) * r
                + 45921.953931549871457) * r + 13731.693765509461125) * r + 1971.5909503065514427) * r
             + 133.14166789178437745) * r + 3.387132872796366608
        )
        den = (
            ((((((5226.495278852545925 * r + 28729.085735721942674) * r + 39307.89580009271061) * r
                + 21213.794301586595867) * r + 5394.1960214247511077) * r + 687.1870074920579083) * r
             + 42.313330701600911252) * r + 1.0
        )
        return q * num / den
    r = p if q < 0 else 1.0 - p
    r = math.sqrt(-math.log(r))
    if r <= 5.0:
        r -= 1.6
        num = (
            ((((((7.7454501427834140764e-4 * r + 0.0227238449892691845833) * r + 0.24178072517745061177) * r
                + 1.27045825245236838258) * r + 3.64784832476320460504) * r + 5.7694972214606914055) * r
             + 4.6303378461565452959) * r + 1.42343711074968357734
        )
        den = (
            ((((((1.05075007164441684324e-9 * r + 5.475938084995344946e-4) * r + 0.0151986665636164571966) * r
                + 0.14810397642748007459) * r + 0.68976733498510000455) * r + 1.6763848301838038494) * r
             + 2.05319162663775882187) * r + 1.0
        )
    else:
        r -= 5.0
        num = (
            ((((((2.01033439929228813265e-7 * r + 2.71155556874348757815e-5) * r + 0.0012426609473880784386) * r
                + 0.026532189526576123093) * r + 0.29656057182850489123) * r + 1.7848265399172913358) * r
             + 5.4637849111641143699) * r + 6.6579046435011037772
        )
        den = (
            ((((((2.04426310338993978564e-15 * r + 1.4215117583164458887e-7) * r + 1.8463183175100546818e-5) * r
                + 7.868691311456132591e-4) * r + 0.0148753612908506148525) * r + 0.13692988092273580531) * r
             + 0.59983220655588793769) * r + 1.0
        )
    value = num / den
    return -value if q < 0 else value


def z_for(level: float) -> float:
    """The two-sided z of a level: 0.95 -> 1.95996..."""
    return ppnd16(1.0 - (1.0 - level) / 2.0)


# ---------------------------------------------------------------- the two intervals


def wilson(x: int, n: int, level: float = 0.95) -> tuple[float, float]:
    """The Wilson (1927) score interval, written the textbook way:
    (2 n p + z^2 +- z sqrt(z^2 + 4 n p (1 - p))) / (2 (n + z^2))."""
    z = z_for(level)
    p = x / n
    z2 = z * z
    root = z * math.sqrt(z2 + 4 * n * p * (1 - p))
    low = (2 * n * p + z2 - root) / (2 * (n + z2))
    high = (2 * n * p + z2 + root) / (2 * (n + z2))
    if x == 0:
        low = 0.0
    if x == n:
        high = 1.0
    return max(0.0, low), min(1.0, high)


def newcombe(x1: int, n1: int, x0: int, n0: int, level: float = 0.95) -> tuple[float, float]:
    """Newcombe (1998) method 10: current (1) against base (0)."""
    l1, u1 = wilson(x1, n1, level)
    l0, u0 = wilson(x0, n0, level)
    p1, p0 = x1 / n1, x0 / n0
    d = p1 - p0
    return d - math.sqrt((p1 - l1) ** 2 + (u0 - p0) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p0 - l0) ** 2)


# ---------------------------------------------------------------- the table


@dataclass(frozen=True)
class Row:
    start: date
    end: date
    age: int
    unit: str
    size: int
    kept: int | None
    dim: str | None
    seg: str


def read_rows(path) -> tuple[list[Row], list[str]]:
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fixed = ["cohort_start", "cohort_end", "age", "age_unit", "cohort_size", "retained"]
        segs = [name for name in reader.fieldnames if name not in fixed]
        rows = []
        for record in reader:
            named = [(c, record[c]) for c in segs if record[c] != "all"]
            rows.append(
                Row(
                    start=date.fromisoformat(record["cohort_start"]),
                    end=date.fromisoformat(record["cohort_end"]),
                    age=int(record["age"]),
                    unit=record["age_unit"],
                    size=int(record["cohort_size"]),
                    kept=int(record["retained"]) if record["retained"] != "" else None,
                    dim=named[0][0] if named else None,
                    seg=named[0][1] if named else "all",
                )
            )
    return rows, segs


def read_header(text: str) -> dict[str, str]:
    out = {}
    for line in text.splitlines():
        if ":" in line and not line.startswith(("#", " ")):
            key, value = line.split(":", 1)
            out[key.strip()] = value.strip()
    return out


def parse_range(text: str) -> tuple[date, date]:
    if ".." in text:
        a, b = text.split("..")
        return date.fromisoformat(a), date.fromisoformat(b)
    d = date.fromisoformat(text)
    return d, d


STRENGTH = {"missing": 0, "not_yet_observable": 1, "provisional": 2, "observable": 3}


class Ref:
    def __init__(self, rows: list[Row], header: dict[str, str]):
        self.rows = rows
        self.h = header
        self.cur = parse_range(header["current"])
        self.base = parse_range(header["base"])
        self.as_of = date.fromisoformat(header["as_of"])
        self.model = header.get("retention.window_model", "calendar")
        self.lag = int(header.get("retention.lag_days", "0"))
        self.ages = [int(a) for a in header.get("retention.ages", "1,7,30").split(",")]
        self.index: dict[tuple, Row] = {}
        for r in rows:
            self.index.setdefault((r.start, r.end, r.age, r.dim, r.seg), r)
        self.size_index: dict[tuple, int] = {}
        for r in rows:
            self.size_index.setdefault((r.start, r.end, r.dim, r.seg), r.size)
        self.unit_of = {}
        for r in rows:
            self.unit_of.setdefault(r.age, r.unit)
        self.week = any((r.end - r.start).days == 6 for r in rows)

    # -- cohorts of a window
    def cohorts(self, first: date, last: date):
        if self.week:
            return [(first, last)]
        return [(first + timedelta(days=i), first + timedelta(days=i)) for i in range((last - first).days + 1)]

    def state(self, end: date, age: int, unit: str, kept) -> str:
        steps = age if self.model == "calendar" else age + 1
        last_day = end + timedelta(days=steps * (7 if unit == "week" else 1))
        complete = self.as_of - timedelta(days=1)
        if last_day > complete:
            return "not_yet_observable"
        if last_day + timedelta(days=self.lag) > complete:
            return "provisional"
        return "observable" if kept is not None else "missing"

    def window(self, first: date, last: date, age: int, dim, seg):
        size = kept = 0
        states = []
        whole = True
        for s, e in self.cohorts(first, last):
            r = self.index.get((s, e, age, dim, seg))
            if r is None:
                states.append(self.state(e, age, self.unit_of.get(age, "day"), None))
                whole = False
                continue
            states.append(self.state(e, age, r.unit, r.kept))
            size += r.size
            if r.kept is None:
                whole = False
            else:
                kept += r.kept
        weakest = min(states, key=STRENGTH.__getitem__)
        return weakest, size, kept, whole

    def segments(self) -> list[tuple[str, str]]:
        found = {(r.dim, r.seg) for r in self.rows if r.dim is not None}
        return found

    def level_for(self, dim) -> float:
        segs = self.segments()
        if dim is None or not segs:
            return 0.95
        return 1 - 0.05 / (len(segs) * len(self.ages))
