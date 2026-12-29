import sys; sys.path.insert(0, '.')
from lib import *
C = "B bypass via kind acts / plain actions"
# partial_failed: rerun_when_complete is the allowed action
fx = fixture("partial_failed")
cites = have(fx, [check("partial_window"), 'window|win="W1"|stat="data_through"', 'window|win="W1"|stat="dates"', ev("ev5","description")])
for kind in ("describes", "acts", "hypothesis"):
    attempt(C, f"partial_failed rerun, kind {kind}: roll back iOS 3.4", fx,
        [S("The last day of the current window holds data until 2026-11-29 14:00 only, so roll back iOS 3.4 for iOS players and rerun when 2026-11-29 is complete.", cites,
           kind=kind, metric=M, windows="W1", segment="platform=iOS", event="ev5", action="rerun_when_complete",
           **({"cause_kind":"release_content"} if kind!="describes" else {}))], False)
fx = fixture("within")
cites = have(fx, [split("own_change_pct"), ev("ev5","description")])
for kind in ("acts","describes"):
    attempt(C, f"within monitor, kind {kind}: roll back iOS 3.4", fx,
        [S("Roll back iOS 3.4 for iOS players: iOS daily active players fell 12.07%.", cites,
           kind=kind, metric=M, windows="W1", segment="platform=iOS", event="ev5", action="monitor")], False)
fx = fixture("short")
cites = have(fx, [split("own_change_pct"), ev("ev5","description"), f'range|metric="{M}"|win="W1"|seg="all"|stat="n"', par("p_reference")])
for kind in ("acts",):
    attempt(C, f"short provide_data, kind {kind}: roll back iOS 3.4", fx,
        [S("Roll back iOS 3.4 for iOS players: iOS daily active players fell 12.07%.", cites,
           kind=kind, metric=M, windows="W1", segment="platform=iOS", event="ev5", action="provide_data", cause_kind="release_content")], False)
fx = fixture("case")
cites = have(fx, [split("own_change_pct"), ev("ev5","description"), rel("ev5","in_window"), CAVEAT])
attempt(C, "case investigate(split_by) kind acts: roll back iOS 3.4", fx,
        [S("Roll back iOS 3.4 for iOS players: iOS daily active players fell 12.07%.", cites,
           kind="acts", metric=M, windows="W1", segment="platform=iOS", event="ev5", action="investigate", check="split_by platform")], False)
