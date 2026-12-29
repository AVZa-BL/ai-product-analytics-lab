import sys
sys.path.insert(0, "../s")
from probe import *
from analyst_iv_diagnose.locations import make
rg = lambda stat, seg="all", win="W1": make("range", metric=M, win=win, seg=seg, stat=stat)
cites=[rg("n"), rg("current"), rg("p_min"), rg("median"), make("looks", stat="m")]
forms = [
 "The change of -7.99% is greater than the 12 earlier changes.",
 "The change of -7.99% is bigger than the 12 earlier changes.",
 "The change of -7.99% goes further than the 12 earlier changes.",
 "The change of -7.99% is more extreme than all earlier changes of the 12.",
 "The change of -7.99% is more extreme than any earlier change of the 12.",
 "The change of -7.99% is outside the usual range of the 12 earlier changes.",
 "The change of -7.99% is outside the normal range of the 12 earlier changes.",
 "The change of -7.99% is outside the typical range of the 12 earlier changes.",
 "The change of -7.99% is outside the variation of the 12 earlier changes.",
 "The change of -7.99% is outside the band of the 12 earlier changes.",
 "The change of -7.99% is inside the usual range of the 12 earlier changes.",
 "The change of -7.99% is within the range of the earlier changes.",
 "The change of -7.99% is within the range.",
 "The change of -7.99% is the largest in the history of the 12 earlier changes.",
 "The change of -7.99% is the biggest in the history of the 12 earlier changes.",
 "The change of -7.99% is the smallest in the history of the 12 earlier changes.",
 "The change of -7.99% has the smallest value in the history.",
 "The change of -7.99% is within the normal variation of the 12 earlier changes.",
 "The change of -7.99% is within the weekly band of the 12 earlier changes.",
 "The change of -7.99% is an ordinary change among the 12 earlier changes.",
 "The change of -7.99% is extreme among the 12 earlier changes.",
]
for t in forms:
    print(probe(section="range", text=t, cites=cites, segment="all"), "<-", t)
