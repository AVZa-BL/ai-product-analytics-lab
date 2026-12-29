import sys; sys.path.insert(0, '.')
from lib import *
for name in ("case","noretention","lean","tier","weekcohorts","lag1","rise"):
    fx = fixture(name)
    t = typed_text(fx)
    print(name, "|", t)
    rows=[acq(fx), typed_row(fx, t, cites=have(fx, PA(extra_params=("share_percent","duration_weeks"))+INST()))]
    rep, pr = problems(fx, rows)
    print("  typed:", [(p.where,p.code,p.message[:100]) for p in pr])
    t2 = free_text(fx, with_f3=True)
    rows=[acq(fx), free_row(fx, t2, cites=have(fx, PA()+[rel("ev5","lag_start")]+INST()))]
    rep, pr = problems(fx, rows)
    print("  free:", t2[:80], [(p.where,p.code,p.message[:100]) for p in pr])
