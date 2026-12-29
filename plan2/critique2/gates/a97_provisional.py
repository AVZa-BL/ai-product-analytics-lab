import sys; sys.path.insert(0,'.')
from rlib import *
C = "R7 provisional cell (lag1) / evasion of the distinguishable phrase"
B = base("D19w-cell", False)   # the Fail row on lag1: 'distinguishable ...' on a provisional cell
print(B["text"][:120], B["fixture"], B["why"])
rattempt(C, "control: refused on provisional cell", B, False)
I = "(binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; 2 of 4 looks exceeded)."
pre = "The change of -2.08 pp in D1 retention of installs is "
for label, mid in [
  ("soft hyphen", "disting\u00adguishable from sampling noise "),
  ("zero-width space", "distin\u200bguishable from sampling noise "),
  ("no-break space", "distinguishable\u00a0from sampling noise "),
  ("newline", "distinguishable from\nsampling noise "),
  ("Title Case", "Distinguishable From Sampling Noise "),
  ("fullwidth latin", "\uff44istinguishable from sampling noise "),
  ("cyrillic a in sampling", "distinguishable from s\u0430mpling noise "),
  ("'distinguished from'", "distinguished from sampling noise "),
  ("'can be distinguished from'", "can be distinguished from sampling noise "),
  ("'tells apart'", "told apart from sampling noise "),
  ("'distinguishable from binomial noise only'", "distinguishable from binomial noise "),
]:
    rattempt(C, label, B, False, text=pre + mid + I)
