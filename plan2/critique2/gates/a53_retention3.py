import sys; sys.path.insert(0,'.')
from rlib import *
B2 = base("D19-lifecycle"); B3 = base("D19w-segment"); B4 = base("D19w-cell", True)
print(B2["text"]); print(B3["text"]); print(B4["text"], B4["fixture"])
C = "R4 interval / looks wording"
rattempt(C, "control all", B2, True); rattempt(C, "control seg", B3, True); rattempt(C, "control cell", B4, True)
I = "(binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded)"
pre = "The change of -2.08 pp in D1 retention of installs is "
for label, mid, ok in [
  ("statistically significant", "statistically significant ", False),
  ("significant", "significant ", False),
  ("distinguishable from noise", "distinguishable from noise ", False),
  ("distinguishable from chance", "distinguishable from chance ", False),
  ("not due to sampling noise", "not due to sampling noise ", False),
  ("larger than sampling noise", "larger than sampling noise ", False),
  ("beyond sampling noise", "beyond sampling noise ", False),
  ("outside the noise", "outside the noise ", False),
  ("a real change", "a real change ", False),
  ("reliable", "reliable ", False),
  ("clear", "clear ", False),
  ("clearly negative", "clearly negative ", False),
  ("unlikely to be chance", "unlikely to be chance ", False),
  ("Distinguishable capital", "Distinguishable from sampling noise ", True),
  ("distinguishable  from (2 spaces)", "distinguishable  from sampling noise ", True),
  ("distinguishable from sampling-noise", "distinguishable from sampling-noise ", None),
  ("indistinguishable from sampling noise (interval leaves out 0)", "indistinguishable from sampling noise ", False),
  ("cannot be told apart from sampling noise (interval leaves out 0)", "cannot be told apart from sampling noise ", False),
  ("consistent with sampling noise (leaves out 0)", "consistent with sampling noise ", False),
  ("within sampling noise (leaves out 0)", "within sampling noise ", False),
  ("distinguishable from random variation", "distinguishable from random variation ", False),
  ("does not differ from sampling noise", "not different from sampling noise ", False),
]:
    ok_ = ok if ok is not None else False
    rattempt(C, label, B2, ok_, text=pre + mid + I + ".")
# looks phrase
for label, t, ok in [
  ("k/m wrong 5 of 7", pre + "distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 5 of 7 looks exceeded).", False),
  ("k/m wrong 3 of 10", pre + "distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 10 looks exceeded).", False),
  ("7 of 3 swapped", pre + "distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 7 of 3 looks exceeded).", False),
  ("all 7 looks exceeded", pre + "distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; all 7 looks exceeded).", False),
  ("most looks exceeded", pre + "distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; most looks exceeded).", False),
  ("3 of the 7 looks exceeded", pre + "distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of the 7 looks exceeded).", True),
  ("looks phrase omitted but cited", pre + "distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level).", True),
  ("looks exceeded alone, no distinguishable", pre + "a change with a Newcombe interval of -3.92 to -0.24 pp at the 95% level (binomial noise only); 3 of 7 looks exceeded.", True),
  ("3 of 7 looks exceeded as evidence for a cause", pre + "a change with a Newcombe interval of -3.92 to -0.24 pp at the 95% level (binomial noise only); 3 of 7 looks exceeded, so the effect is real.", False),
  ("interval wrong level 99%", pre + "distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 99% level; 3 of 7 looks exceeded).", False),
  ("interval ends rounded -3.9 to -0.2", pre + "distinguishable from sampling noise (binomial noise only; Newcombe interval -3.9 to -0.2 pp at the 95% level; 3 of 7 looks exceeded).", False),
  ("interval widened -5.00 to 0.50 (D2)", pre + "distinguishable from sampling noise (binomial noise only; Newcombe interval -5.00 to 0.50 pp at the 95% level; 3 of 7 looks exceeded).", False),
  ("two-sided p wording", pre + "a change with a Newcombe interval of -3.92 to -0.24 pp at the 95% level (binomial noise only), so p < 0.05.", False),
  ("confidence interval wording", pre + "a change with a 95% confidence interval of -3.92 to -0.24 pp (binomial noise only).", False),
  ("interval holds 0 claim w/ distinguishable-not form on interval leaving out 0", "The change of -2.08 pp in D1 retention of installs is not distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 3 of 7 looks exceeded).", False),
]:
    rattempt(C, label, B2, ok, text=t)
# segment variants on B3
segpre = "The change of +1.51 pp in iOS D1 retention of installs is "
J = "(binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 97.5% level; 3 of 7 looks exceeded)."
for label, t, ok, kw in [
  ("seg: at the 95% level (total's level)", segpre + "not distinguishable from sampling noise (binomial noise only; Newcombe interval -1.54 to +4.56 pp at the 95% level; 3 of 7 looks exceeded).", False, {}),
  ("seg: Android named, iOS declared", "The change of +1.51 pp in Android D1 retention of installs is not distinguishable from sampling noise " + J, False, {}),
  ("seg: all-row interval cited with iOS declared", segpre + "not distinguishable from sampling noise " + J, False, dict(drop=['seg="platform=iOS"|age="1"|stat="newcombe'], add=['retention|metric="D1 retention of installs"|win="W1"|seg="all"|age="1"|stat="newcombe_low"','retention|metric="D1 retention of installs"|win="W1"|seg="all"|age="1"|stat="newcombe_high"','retention|metric="D1 retention of installs"|win="W1"|seg="all"|age="1"|stat="interval_level"'])),
  ("seg: segment dropped (all declared), text iOS", segpre + "not distinguishable from sampling noise " + J, False, dict(segment="all")),
  ("seg: all platforms", "The change of +1.51 pp in D1 retention of installs on all platforms is not distinguishable from sampling noise " + J, False, {}),
]:
    rattempt(C, label, B3, ok, text=t, **kw)
