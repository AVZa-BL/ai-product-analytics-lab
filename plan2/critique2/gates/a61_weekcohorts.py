import sys; sys.path.insert(0,'.')
from lib import *
C = "G legit sentence wrongly stopped (weekly installs only)"
fx = fixture("case")
t = free_text(fx, "ev5", with_f3=True)
print("CASE TEXT:", t)
for name in ("weekcohorts",):
    fx = fixture(name)
    wk = free_text(fx, "ev5", with_f3=True)
    print("WK TEXT:", wk)
    cites = have(fx, PA("ev5") + [rel("ev5","lag_start")] + [inst("change_pct")])
    row = free_row(fx, wk, cites=cites)
    attempt(C, f"{name}: free text, installs statement impossible (no daily entries)", fx, [acq(fx), row], True)
    # variants that say the daily installs were not read
    base_ = wk
    for variant in ("iOS installs fell 49.40%; the daily installs of the scope were not read",
                    "the daily installs of the scope were not read",
                    "iOS installs fell 49.40% and were below the same weekday of the base week on 7 of the 7 days, first on 2026-11-23"):
        t2 = base_
        import re
        t2 = re.sub(r"[^;]*installs[^;]*;?", "", base_) if False else base_
        t2 = t2.rstrip(".") + "; " + variant + "."
        attempt(C, f"{name}: add clause '{variant[:60]}'", fx, [acq(fx), free_row(fx, t2, cites=cites)], True)

# typed form too, on weekcohorts, and the 'rise' ledger (daily entries exist there, built for a rise)
fx = fixture("weekcohorts")
tt = typed_text(fx, "ev5")
print("WK TYPED TEXT:", tt)
cites = have(fx, PA("ev5", extra_params=("share_percent","duration_weeks")) + [inst("change_pct")])
attempt(C, "weekcohorts: typed holdout (installs statement impossible)", fx, [acq(fx), typed_row(fx, tt, cites=cites)], True)
fx = fixture("rise")
tt = typed_text(fx, "ev5")
print("RISE TYPED TEXT:", tt)
