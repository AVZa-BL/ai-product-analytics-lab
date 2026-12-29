import sys; sys.path.insert(0,'.')
from lib import *
from tests import recipes
from tests.case_data import file_set
for seed in (0, 1):
    fx = h._run(recipes.Data(files=file_set("A", seed)))
    cites = have(fx, PA("ev5", extra_params=("share_percent","duration_weeks")) + INST())
    rows = [acq(fx), typed_row(fx, typed_text(fx, "ev5"), cites=cites)]
    rep, probs = problems(fx, rows)
    print("seed", seed, [(p.where, p.code, p.message[:160]) for p in probs])
    print(rows[0]["text"]); print(rows[1]["text"][:200])
    g = gate_of(fx, "ev5"); print(g.state, g.rival, g.unread)
