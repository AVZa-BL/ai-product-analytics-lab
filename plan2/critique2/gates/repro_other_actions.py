"""Reproducer: the text of a `monitor` or split_by `investigate` recommendation is not read for an act, so a product
change is recommended with no gate, on a headline that is `within` its usual range (monitor) or at no event at all."""
import sys; sys.path.insert(0, '/tmp/claude-0/-home-user-ai-product-analytics-lab/0ab66a9e-9311-5230-8c4a-44bb110e8763/scratchpad/plan2/critique2/gates')
from lib import *
fx = fixture("within")
print("within: actions", fx.gates.actions)
cites = have(fx, [split("own_change_pct")])
for tail in ("switch off the welcome screens for new iOS players", "revert the iOS client to its earlier binary"):
    attempt("N text of other actions", f"within, monitor: {tail}", fx,
            [S(f"iOS daily active players fell 12.07%; {tail}.", cites, kind="describes", metric=M, windows="W1", segment="platform=iOS", action="monitor")], False)
fx = fixture("case")
cites = have(fx, [split("own_change_pct")])
attempt("N text of other actions", "case, split_by investigate: revert the iOS client", fx,
        [S("Split the change by platform: iOS fell 12.07%; revert the iOS client to its earlier binary.", cites, kind="describes", metric=M, windows="W1", segment="platform=iOS", check="split_by platform", action="investigate")], False)
