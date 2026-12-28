from vfx import *
for fxn in ("partial_failed", "tiny", "short"):
    fx = H.fixture(fxn)
    print(fxn, fx.gates.range.position, fx.gates.range.n)
    def row(text):
        cites = [evl("ev5"), rel("lag_start","ev5","platform=iOS"), 'coverage|stat="caveat"']
        return mk(text, cites, fxn, section="coincides", kind="describes", event="ev5")
    for lbl, t in {
      "plain": "iOS 3.4 precedes the onset of iOS by 4 days.",
      "UPPER": "iOS 3.4 PRECEDES THE ONSET OF iOS by 4 days.",
      "NBSP": "iOS 3.4 precedes\u00a0the onset of iOS by 4 days.",
    }.items():
        show(f"{fxn} {lbl}", row(t))
