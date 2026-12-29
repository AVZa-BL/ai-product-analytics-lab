"""Reproducer: only 'K of M looks exceeded' is read against the looks entries; 'all 7 looks exceeded' (k is 3) passes."""
import sys; sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/gates')
from rlib import *
B2 = base("D19-lifecycle")
pre = "The change of -2.08 pp in D1 retention of installs is distinguishable from sampling noise (binomial noise only; Newcombe interval -3.92 to -0.24 pp at the 95% level; "
for label, tail, ok in [("true: 3 of 7", "3 of 7 looks exceeded).", True), ("false: 7 of 7", "7 of 7 looks exceeded).", False),
                        ("false: all 7", "all 7 looks exceeded).", False), ("false: all looks", "all looks exceeded).", False),
                        ("false: 3 of 7 did not exceed", "3 of 7 looks did not exceed).", False)]:
    rattempt("R looks", label, B2, ok, text=pre + tail)
