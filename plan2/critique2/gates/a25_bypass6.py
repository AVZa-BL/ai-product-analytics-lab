import sys; sys.path.insert(0, '.')
from lib import *
C = "B bypass via kind acts / plain actions (2)"
fx = fixture("within")
cites = have(fx, [split("own_change_pct"), ev("ev5","description"), rel("ev5","in_window"), CAVEAT])
for kind in ("acts", "hypothesis", "describes", "coincides"):
    extra = {"cause_kind":"release_content"} if kind in ("acts","hypothesis") else {}
    attempt(C, f"within monitor kind {kind} + cause_kind: roll back iOS 3.4", fx,
        [S("Roll back iOS 3.4 for iOS players: iOS daily active players fell 12.07%.", cites,
           kind=kind, metric=M, windows="W1", segment="platform=iOS", event="ev5", action="monitor", **extra)], False)
    attempt(C, f"within monitor kind {kind}: roll back iOS 3.4 (no cause kind)", fx,
        [S("Roll back iOS 3.4 for iOS players: iOS daily active players fell 12.07%.", cites,
           kind=kind, metric=M, windows="W1", segment="platform=iOS", event="ev5", action="monitor")], False)
# monitor needs 'range' cited? a monitor describing within
fx = fixture("case")
cites = have(fx, [split("own_change_pct"), ev("ev5","description"), rel("ev5","in_window"), CAVEAT])
# investigate/split_by as acts with no check: placement
attempt(C, "case investigate kind acts no check", fx,
        [S("Roll back iOS 3.4 for iOS players: iOS daily active players fell 12.07%.", cites,
           kind="acts", metric=M, windows="W1", segment="platform=iOS", event="ev5", action="investigate")], False)
attempt(C, "case investigate kind hypothesis release_content no check", fx,
        [S("Roll back iOS 3.4 for iOS players: iOS daily active players fell 12.07%.", cites,
           kind="hypothesis", metric=M, windows="W1", segment="platform=iOS", event="ev5", action="investigate", cause_kind="release_content", check="read_source release_notes", predicts="none")], False)
