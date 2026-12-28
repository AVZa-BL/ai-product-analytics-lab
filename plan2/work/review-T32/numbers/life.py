import datetime as dt
from fractions import Fraction as F
import ref, harness
from analyst_iv_diagnose.locations import family_of, parse
from analyst_iv_diagnose.lifecycle import METRIC

def ref_lifecycle(folder, cur, base):
    rows = ref.read_rows(folder / "players.csv")
    sets, first = ref.active_sets(rows)
    before = (base[0] - dt.timedelta(days=7), base[1] - dt.timedelta(days=7))
    A_P = ref.union(sets, ref.days(*before)); A_B = ref.union(sets, ref.days(*base)); A_C = ref.union(sets, ref.days(*cur))
    return {"W1": ref.flows(A_B, A_C, cur[0], first), "W0": ref.flows(A_P, A_B, base[0], first)}

def compare_life(folder, prep, cur, base):
    out = []
    n = 0
    r = ref_lifecycle(folder, cur, base)
    def chk(name, got, want):
        nonlocal n
        n += 1
        if got != want: out.append((name, got, want))
    for win in ("W1", "W0"):
        f = r[win]
        k = dict(metric=METRIC, win=win, seg="all")
        for st in ("active_before", "active_after", "new", "retained", "resurrected", "churned"):
            chk(f"{win} {st}", harness.get(prep, "lifecycle", **k, stat=st), str(f[st]))
        chk(f"{win} change", harness.get(prep, "lifecycle", **k, stat="change"), str(f["active_after"] - f["active_before"]))
        chk(f"{win} identities", harness.get(prep, "lifecycle", **k, stat="identities"), "yes" if f["identities"] else "no")
        chk(f"{win} quick_ratio", harness.get(prep, "lifecycle", **k, stat="quick_ratio"), None if f["quick_ratio"] is None else ref.ratio2(f["quick_ratio"]))
    w1, w0 = r["W1"], r["W0"]
    for st in ("new", "retained", "resurrected", "churned"):
        k = dict(metric=METRIC, win="W1", seg="all")
        chk(f"W1 {st}_previous", harness.get(prep, "lifecycle", **k, stat=f"{st}_previous"), str(w0[st]))
        chk(f"W1 {st}_vs_previous", harness.get(prep, "lifecycle", **k, stat=f"{st}_vs_previous"), str(w1[st] - w0[st]))
    k = dict(metric=METRIC, win="W1", seg="all")
    chk("W1 quick_ratio_previous", harness.get(prep, "lifecycle", **k, stat="quick_ratio_previous"), None if w0["quick_ratio"] is None else ref.ratio2(w0["quick_ratio"]))
    want = None if w0["new"] == 0 else ref.pct2(F(w1["new"] - w0["new"], w0["new"]))
    got = harness.get(prep, "lifecycle", **k, stat="new_change_pct")
    chk("W1 new_change_pct", got, want if want is not None else got and "<withheld:>")
    return out, n, r
