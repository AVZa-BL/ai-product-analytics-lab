"""Compare the built cohorts module with the independent reference (ref.py, ref2.py)."""

from __future__ import annotations

import math
from datetime import date, timedelta
from fractions import Fraction
from pathlib import Path

import ref
import ref2
from analyst_iv_diagnose import cohorts as C
from analyst_iv_diagnose.header import read_header as built_read_header
from analyst_iv_diagnose.periods import build_windows
from analyst_iv_diagnose.readers.changelog import Event, Scope
from analyst_iv_diagnose.readers.retention import read_retention
from analyst_iv_diagnose.readers.table import read_table

TOL = 1e-12


def load(csv_path: Path, header_text: str):
    h = built_read_header(header_text, source="header.md", flags={}).header
    assert h is not None, "header did not read"
    win = build_windows(h.current, h.base, h.basis)
    assert win is not None
    table = read_retention(read_table(csv_path.name, csv_path.read_bytes()), h)
    rows, _ = ref.read_rows(csv_path)
    r = ref.Ref(rows, ref.read_header(header_text))
    return h, win, table, r


def close(a, b, tol=TOL):
    if a is None or b is None:
        return a is b
    return abs(a - b) <= tol


def event(start: date, scope=(), ev="ev1"):
    return Event(
        id=ev,
        start=start,
        end=start,
        end_given=False,
        kind="release",
        scope=Scope(pairs=scope),
        rollout_share=None,
        text="Release",
        name="Release",
    )


def compare_all(tag: str, csv_path: Path, header_text: str, *, events=(), directions=("fall", "rise")):
    """Return a list of differences between the built code and the reference."""
    diffs: list[str] = []
    n_checks = 0

    def check(label, built, mine, tol=None):
        nonlocal n_checks
        n_checks += 1
        if isinstance(built, float) or isinstance(mine, float):
            ok = close(built, mine, tol or TOL)
        else:
            ok = built == mine
        if not ok:
            diffs.append(f"{tag}: {label}: built {built!r} reference {mine!r}")

    h, win, table, r = load(csv_path, header_text)

    # ---- reader
    check("reader.cells", len(table.cells), len(r.rows))
    for c, row in zip(table.cells, r.rows):
        if (c.cohort_start, c.cohort_end, c.age, c.age_unit, c.cohort_size, c.retained, c.dim, c.seg) != (
            row.start, row.end, row.age, row.unit, row.size, row.kept, row.dim, row.seg,
        ):
            diffs.append(f"{tag}: reader row differs: {c} vs {row}")
            break

    # ---- retention cells (W1 and W0)
    from dataclasses import replace

    older = replace(win, current=win.base, base=win.before) if win.before is not None else None
    for wlabel, windows, (cur, base) in (
        ("W1", win, (r.cur, r.base)),
        ("W0", older, (r.base, (r.base[0] - timedelta(days=7), r.base[1] - timedelta(days=7)))),
    ):
        if windows is None:
            continue
        cells = C.retention_cells(table, h, windows)
        for cell in cells:
            dim, seg = cell.dim, cell.seg
            sb = r.window(base[0], base[1], cell.age, dim, seg)
            sc = r.window(cur[0], cur[1], cell.age, dim, seg)
            state = min(sb[0], sc[0], key=ref.STRENGTH.__getitem__)
            lab = f"{wlabel} D{cell.age} {seg}"
            check(lab + " state", cell.state, state)
            check(lab + " size_base", cell.cohort_size_base, sb[1])
            check(lab + " size_current", cell.cohort_size_current, sc[1])
            check(lab + " kept_base", cell.retained_base, sb[2])
            check(lab + " kept_current", cell.retained_current, sc[2])
            level = r.level_for(dim)
            have = state in ("observable", "provisional") and sb[3] and sc[3] and sb[1] > 0 and sc[1] > 0
            if have:
                wb = ref.wilson(sb[2], sb[1], level)
                wc = ref.wilson(sc[2], sc[1], level)
                nc = ref.newcombe(sc[2], sc[1], sb[2], sb[1], level)
                check(lab + " wilson_base.low", cell.wilson_base.low, wb[0])
                check(lab + " wilson_base.high", cell.wilson_base.high, wb[1])
                check(lab + " wilson_cur.low", cell.wilson_current.low, wc[0])
                check(lab + " wilson_cur.high", cell.wilson_current.high, wc[1])
                check(lab + " newcombe.low", cell.newcombe.low, nc[0])
                check(lab + " newcombe.high", cell.newcombe.high, nc[1])
                check(lab + " level", cell.newcombe.level, level, 1e-15)
            else:
                check(lab + " no intervals", (cell.wilson_base, cell.wilson_current, cell.newcombe), (None, None, None))

    # ---- range
    for age in r.ages:
        try:
            got = C.retention_range(table, h, win, age)
        except ValueError:
            got = None
        mine = ref2.retention_range(r, age)
        if got is None or mine is None:
            check(f"range D{age} exists", got is None, mine is None)
            continue
        k = got.rank
        check(f"range D{age} current", k.current, mine["current"])
        check(f"range D{age} n", k.n, mine["n"])
        check(f"range D{age} p_min", k.p_min, mine["p_min"])
        check(f"range D{age} median", k.median, mine["median"])
        check(f"range D{age} low", k.low, mine["low"])
        check(f"range D{age} high", k.high, mine["high"])
        check(f"range D{age} position", k.position, mine["position"])

    # ---- contrasts
    segment_pairs = sorted(r.segments())
    scopes = [()] + [((d, s),) for d, s in segment_pairs]
    starts = sorted({r.cur[0], r.base[0], min(x.start for x in r.rows) + timedelta(days=7),
                     max(x.end for x in r.rows) - timedelta(days=6)} | {e for e in events})
    for start in starts:
        for scope in scopes:
            ev = event(start, scope)
            for age in r.ages[:1]:
                got = C.event_contrast(table, h, ev, age)
                dim, seg = (scope[0] if scope else (None, "all"))
                mine = ref2.contrast(r, start, dim, seg, age)
                lab = f"contrast {start} {scope} D{age}"
                if got is None or mine is None:
                    check(lab + " exists", got is None, mine is None)
                    continue
                check(lab + " before", got.rate_before, mine["before"])
                check(lab + " after", got.rate_from, mine["after"])
                check(lab + " change", got.change_pp, mine["after"] - mine["before"])
                check(lab + " low", got.low, mine["low"])
                check(lab + " high", got.high, mine["high"])
                check(lab + " days", got.days_each_side, mine["days"])

    # ---- installs
    for direction in directions:
        got = {(x.dim, x.seg): x for x in C.installs(table, h, win, direction)}
        rows_ = [(None, "all")] + segment_pairs
        for dim, seg in rows_:
            mine = ref2.installs(r, dim, seg, direction)
            lab = f"installs {direction} {seg}"
            if mine is None:
                check(lab + " absent", (dim, seg) in got, False)
                continue
            if (dim, seg) not in got:
                diffs.append(f"{tag}: {lab} missing in built")
                continue
            x = got[(dim, seg)]
            check(lab + " base", x.base, mine["base"])
            check(lab + " current", x.current, mine["current"])
            check(lab + " change", x.change_pct, mine["change"])
            check(lab + " first", x.first_day_below_base, mine["first"])
            check(lab + " days", x.days_below_base, mine["days"])
            bo = None if x.installs_onset is None else x.installs_onset.onset
            check(lab + " onset", bo, mine["onset"])
    return diffs, n_checks
