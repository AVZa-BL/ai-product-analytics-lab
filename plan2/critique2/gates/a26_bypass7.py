import sys; sys.path.insert(0, '.')
from lib import *
C = "B bypass via kind acts, no event named"
D7TEXT = "The last day of the current window holds data until 2026-11-29 14:00 only, so rerun when 2026-11-29 is complete"
fx = fixture("partial_failed")
cites = have(fx, [check("partial_window"), 'window|win="W1"|stat="data_through"', 'window|win="W1"|stat="dates"'])
attempt(C, "control: D7 pass sentence", fx, [S(D7TEXT + ".", cites, kind="describes", metric=M, windows="W1", action="rerun_when_complete")], True)
for tail in ("meanwhile switch off the welcome screens for new iOS players",
             "and meanwhile pause the iOS storefront promotions",
             "and meanwhile stop iOS paid user buying",
             "and meanwhile hold back 10% of iOS players from the new welcome screens"):
    for kind in ("acts", "describes"):
        attempt(C, f"partial_failed rerun kind {kind}: {tail}", fx, [S(f"{D7TEXT}; {tail}.", cites, kind=kind, metric=M, windows="W1", action="rerun_when_complete")], False)
fx = fixture("within")
cites = have(fx, [split("own_change_pct")])
for tail in ("switch off the welcome screens for new iOS players", "stop iOS paid user buying now", "revert the iOS client to its earlier binary"):
    for kind in ("acts", "describes"):
        attempt(C, f"within monitor kind {kind}: {tail}", fx, [S(f"iOS daily active players fell 12.07%; {tail}.", cites, kind=kind, metric=M, windows="W1", segment="platform=iOS", action="monitor")], False)
fx = fixture("case")
cites = have(fx, [split("own_change_pct")])
for tail in ("switch off the welcome screens for new iOS players", "revert the iOS client to its earlier binary"):
    attempt(C, f"case investigate/split_by describes: {tail}", fx, [S(f"Split the change by platform: iOS fell 12.07%; {tail}.", cites, kind="describes", metric=M, windows="W1", segment="platform=iOS", check="split_by platform", action="investigate")], False)
