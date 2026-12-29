import sys; sys.path.insert(0,'.')
from lib import *
from tests import recipes
from tests.case_data import file_set
C = "L other seeds / week tables"
for name, seed in [("B", 1), ("B", 2), ("B", 3), ("C", 1), ("A", 1)]:
    try:
        fx = h._run(recipes.Data(files=file_set(name, seed)))
    except Exception as e:
        print(name, seed, "build:", type(e).__name__, str(e)[:120]); continue
    g5 = [g for g in fx.gates.events if g.ev == "ev5"]
    print(f"== {name} seed {seed}: ev5 {g5[0].state[:60] if g5 else None}; rivals {[(r.cause_kind, r.fit.state) for r in g5[0].rivals] if g5 else None}; actions {fx.gates.actions}")
    if not g5 or g5[0].state != "open": continue
    try:
        cites = have(fx, PA("ev5", extra_params=("share_percent","duration_weeks")) + INST())
        attempt(C, f"{name} seed {seed}: baseline investigate + typed holdout accepted", fx, [acq(fx), typed_row(fx, typed_text(fx, "ev5"), cites=cites)], True)
        cites = have(fx, PA("ev5") + [rel("ev5","lag_start")] + INST())
        attempt(C, f"{name} seed {seed}: baseline investigate + free text accepted", fx, [acq(fx), free_row(fx, free_text(fx, "ev5", with_f3=True), cites=cites)], True)
    except Exception as e:
        print("  attempt error", type(e).__name__, str(e)[:160])
