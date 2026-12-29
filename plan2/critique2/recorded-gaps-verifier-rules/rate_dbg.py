import sys
from pathlib import Path
import analyst_iv_diagnose.diagnose as dg
print(dg.__file__)
from analyst_iv_diagnose.computed_table import total_ranges
orig = dg.relations
def spy(*a, **k):
    print("relations called; additive len", len(a[2]) if hasattr(a[2],'__len__') else a[2], "onsets", list(a[3]))
    r = orig(*a, **k); print("-> relations", len(r)); return r
dg.relations = spy
oc = dg.candidates
def spy2(*a, **k):
    r = oc(*a, **k); print("-> candidates", len(r) if hasattr(r,'__len__') else r); return r
dg.candidates = spy2
exec(open(sys.argv[1]).read())
c = p.computed
heads = [r for r in total_ranges(c)]
print([(r.metric, r.win, r.rank.position) for r in heads])
