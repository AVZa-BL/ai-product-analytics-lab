import dataclasses, sys
from fractions import Fraction
from analyst_iv_diagnose.decompose import FunnelStep, TotalEffects
r = {}
fs = FunnelStep(step="a", rate_base=Fraction(1), rate_current=Fraction(2), contribution_pp=Fraction(3))
for label, f in (("hash", lambda: hash(fs)), ("setattr", lambda: setattr(fs, "step", "b")),
                 ("positional", lambda: FunnelStep("a", Fraction(1), Fraction(2), Fraction(3))),
                 ("replace", lambda: dataclasses.replace(fs, step="z").step),
                 ("eq", lambda: fs == dataclasses.replace(fs)), ("repr", lambda: repr(fs)[:30])):
    try: r[label] = repr(f())
    except Exception as e: r[label] = type(e).__name__
print(r)
