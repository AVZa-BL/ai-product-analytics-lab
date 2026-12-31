"""Differential fuzz: prints one digest line per scenario; run on the original and on a mutant."""
import csv
import dataclasses
import hashlib
import io
import os
import random
import sys
from datetime import date, timedelta

sys.path.insert(0, os.getcwd())

from analyst_iv_diagnose.cohorts import (  # noqa: E402
    event_contrast,
    installs,
    older_cells,
    retention_cells,
    retention_range,
)
from analyst_iv_diagnose.periods import DateRange, build_windows  # noqa: E402
from analyst_iv_diagnose.readers.changelog import Event, Scope  # noqa: E402
from tests.case_data import file_set  # noqa: E402
from tests.test_cohorts import (  # noqa: E402
    HEAD,
    WEEK_HEAD,
    case_events,
    case_header,
    event,
    grid,
    header_with,
    read,
    windows_of,
)


def digest(obj) -> str:
    return hashlib.sha256(repr(obj).encode()).hexdigest()[:12]


def attempt(fn):
    try:
        return fn()
    except Exception as exc:  # noqa: BLE001
        return ("raised", type(exc).__name__, str(exc))


def table_of(role_set: str, rng: random.Random, p: float):
    reader = csv.DictReader(io.StringIO(file_set(role_set)["retention"].read_text()))
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=reader.fieldnames, lineterminator="\n")
    writer.writeheader()
    for row in reader:
        r = rng.random()
        if r < p:
            continue  # absent row
        if r < p * 1.5:
            row = {**row, "retained": ""}  # blank cell
        writer.writerow(row)
    return out.getvalue()


def run_all(table, header, windows, events, label):
    res = []
    res.append(("cells", attempt(lambda: retention_cells(table, header, windows))))
    res.append(("older", attempt(lambda: older_cells(table, header, windows))))
    for way in ("fall", "rise"):
        res.append(("installs", way, attempt(lambda: installs(table, header, windows, way))))
    for age in header.retention.ages:
        res.append(("range", age, attempt(lambda: retention_range(table, header, windows, age))))
        for ev in events:
            res.append(("contrast", age, ev.id, attempt(lambda: event_contrast(table, header, ev, age))))
    return res


def main():
    rng = random.Random(1234)
    events = list(case_events("C").values())
    extra = [event(date(2026, 11, 2) + timedelta(days=n)) for n in range(0, 28, 3)]
    extra += [event(date(2026, 11, 16), (("platform", "iOS"),)), event(date(2026, 11, 20), (("platform", "Android"),))]
    n = 0
    for role_set in ("B", "C"):
        for p in (0.0, 0.05, 0.2, 0.5, 0.8):
            for changes in ({}, {"ages": (1, 7)}, {"lag_days": 2}, {"window_model": "24h"}, {"ages": (1, 7), "lag_days": 1}, {"ages": (7,)}, {"ages": (30, 1), "window_model": "24h", "lag_days": 3}):
                for as_of in (date(2026, 12, 1), date(2026, 11, 30), date(2026, 12, 10)):
                    for _ in range(3):
                        text = table_of(role_set, rng, p)
                        table = read(text)
                        header = dataclasses.replace(header_with(**changes), as_of=as_of)
                        windows = windows_of(header)
                        res = run_all(table, header, windows, events + extra, role_set)
                        n += 1
                        print(role_set, p, changes, as_of, digest(res))
    # a day pair over day-grain tables
    for role_set in ("B", "C"):
        for p in (0.0, 0.1, 0.5):
            text = table_of(role_set, rng, p)
            table = read(text)
            for cur in (date(2026, 11, 29), date(2026, 11, 25)):
                header = dataclasses.replace(
                    case_header(),
                    current=DateRange(first=cur, last=cur),
                    base=DateRange(first=cur - timedelta(days=7), last=cur - timedelta(days=7)),
                    basis="day_vs_week_earlier",
                )
                windows = windows_of(header)
                res = run_all(table, header, windows, events, "day pair")
                print("daypair", role_set, p, cur, digest(res))
    # seven-day cohorts: week windows, a day pair, holes
    firsts = [date(2026, 10, 19) + timedelta(days=7 * n) for n in range(6)]
    for hole in (None, 1, 3):
        rows = [
            f"{d},{d + timedelta(days=6)},1,week,{1000 - 37 * k},{100 * (k + 1)}\n"
            for k, d in enumerate(firsts)
            if k != hole
        ]
        table = read(WEEK_HEAD + "".join(rows))
        for as_of in (date(2026, 12, 10), date(2026, 12, 31)):
            for basis in ("week", "day"):
                if basis == "week":
                    header = dataclasses.replace(case_header(), as_of=as_of)
                else:
                    header = dataclasses.replace(
                        case_header(),
                        as_of=as_of,
                        current=DateRange(first=date(2026, 11, 29), last=date(2026, 11, 29)),
                        base=DateRange(first=date(2026, 11, 22), last=date(2026, 11, 22)),
                        basis="day_vs_week_earlier",
                    )
                windows = windows_of(header)
                evs = [event(d) for d in (date(2026, 11, 2), date(2026, 11, 9), date(2026, 11, 11), date(2026, 11, 16))]
                res = run_all(table, header, windows, evs, "week")
                print("week", hole, as_of, basis, digest(res))
    # grid tables with holes (two segments)
    for hole_p in (0.0, 0.05, 0.2, 0.5):
        text = grid()
        lines = text.splitlines(keepends=True)
        kept = [lines[0]] + [ln for ln in lines[1:] if rng.random() >= hole_p]
        table = read("".join(kept))
        header = case_header()
        windows = windows_of(header)
        evs = [event(date(2026, 11, 2) + timedelta(days=k)) for k in range(0, 28, 2)]
        evs += [event(date(2026, 11, 16), (("platform", "iOS"),))]
        res = run_all(table, header, windows, evs, "grid")
        print("grid", hole_p, digest(res))


main()
