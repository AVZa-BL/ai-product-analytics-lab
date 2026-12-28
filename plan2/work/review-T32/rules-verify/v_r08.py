from vfx import *
from dataclasses import replace as rep
fx = H.fixture("case")
g = fx.gates
print("range position:", g.range.position, "n", g.range.n)
within = rep(g, range=rep(g.range, position="within"))
def row(text, section="coincides", kind="describes"):
    cites = [evl("ev5"), rel("lag_start","ev5","platform=iOS"), 'coverage|stat="caveat"']
    return mk(text, cites, "case", section=section, kind=kind, event="ev5")
def rel_in(stat, ev, seg): return rel(stat, ev, seg)
base = "iOS 3.4 precedes the onset of iOS by 4 days."
show("G0 beyond_all real gates plain F3", row(base), True)
show("G1 within, plain F3", row(base), None, gates=within)
for lbl, t in {
  "G2 UPPER F3": "iOS 3.4 PRECEDES THE ONSET OF iOS by 4 days.",
  "G3 Capital 'Precedes'": "iOS 3.4 Precedes the onset of iOS by 4 days.",
  "G4 double space": "iOS 3.4 precedes  the onset of iOS by 4 days.",
  "G5 NBSP": "iOS 3.4 precedes\u00a0the onset of iOS by 4 days.",
  "G6 newline": "iOS 3.4 precedes\nthe onset of iOS by 4 days.",
}.items():
    show(lbl+" within", row(t), None, gates=within)
    show(lbl+" beyond_all", row(t), None)
