"""Reproducer: a direction word is read against the order of 'from A to B', not against which entry is the base and which the current."""
import sys; sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/gates')
from lib import *
fx = fixture("case")
cites = have(fx, [split("current"), split("base"), split("own_change_pct")])
for label, text, ok in [("true: fell from base to current", "iOS daily active players fell from 4,048.1 to 3,559.7.", True),
                        ("false: rose from current to base (it fell)", "iOS daily active players rose from 3,559.7 to 4,048.1.", False),
                        ("false: now 4,048.1, down from 3,559.7", "iOS daily active players are now 4,048.1, down from 3,559.7.", False)]:
    attempt("R role swap", label, fx, [S(text, cites, section="where", kind="describes", metric=M, windows="W1", segment="platform=iOS")], ok)
