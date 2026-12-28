import sys; sys.dont_write_bytecode=True
from analyst_iv_diagnose.premise import read_premise, PremiseQuotes
q = PremiseQuotes(size="fell 8%", direction="fell", segment="iOS looks worst", cause="the new tutorial that shipped in iOS 3.4 caused it",
                  other_metric="D1 retention also looks down", paragraph_of={})
kw = dict(metric="Daily active players", change_pct="-7.99", change="-453.0", segments=("platform=iOS",), events=(("ev5","iOS 3.4"),))
a = read_premise(q, retention_metric=None, retention_change_pp=None, **kw)
b = read_premise(q, retention_metric="D1 retention of installs", retention_change_pp=-2.08, **kw)
print('as diagnose._read_premise calls it today (None, None):', a.other_metric_agrees)
print('with the arguments T34 is to pass:                       ', b.other_metric_agrees)
