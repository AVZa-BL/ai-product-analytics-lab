import sys
sys.path.insert(0, "src")
sys.path.insert(0, ".")
from dataclasses import replace
from analyst_iv_diagnose.cohorts import Interval
from analyst_iv_diagnose.computed_table import facts
from analyst_iv_diagnose.locations import family_of, parse
from tests.test_retention_pipeline import six_weeks

computed = six_weeks().computed
print("cells", [(c.win, c.dim, c.seg, c.state, c.newcombe) for c in computed.retention][:6])
print("contrasts", [(c.ev, c.low, c.high) for c in computed.contrasts])

def looks(low, high):
    cells = tuple(
        replace(c, newcombe=Interval(low=low, high=high, level=c.newcombe.level))
        if c.newcombe is not None else c
        for c in computed.retention
    )
    contrasts = tuple(replace(c, low=low, high=high) for c in computed.contrasts)
    run = replace(computed, retention=cells, contrasts=contrasts)
    return {parse(f.location).keys["stat"]: f.text for f in facts(run) if family_of(f.location) == "looks"}

for low, high in [(-0.01, 0.01), (2.48e-8, 0.05), (4.9e-7, 0.05), (5e-7, 0.05), (-0.05, -2.48e-8), (-0.05, -5e-7)]:
    print(low, high, looks(low, high))
