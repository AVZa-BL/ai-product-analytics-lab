import sys; sys.path.insert(0, '.')
from lib import *
C = "B bypass of the product gate (2)"
PHR = [
 "Revert the newest iOS version for iOS players",
 "Switch off the new iOS tutorial for iOS players",
 "Pull the latest iOS version from the store",
 "Withdraw the newest iOS version for iOS players",
 "Stop shipping the new iOS tutorial to iOS players",
 "Turn off the new tutorial for new iOS players",
 "Hold back the new tutorial from 10% of new iOS players",
]
# Each is typed under a plain action that the run allows.
setups = [
 ("within", "monitor", dict(kind="describes", metric=M, windows="W1", segment="platform=iOS", action="monitor"), "own"),
 ("short", "provide_data", dict(kind="describes", metric=M, windows="W1", segment="platform=iOS", action="provide_data"), "own+n"),
 ("case", "investigate split_by", dict(kind="describes", metric=M, windows="W1", segment="platform=iOS", check="split_by platform", action="investigate"), "own"),
]
for fxn, label, typed, cm in setups:
    fx = fixture(fxn)
    for ph in PHR:
        cites = [split("own_change_pct")]
        if cm == "own+n":
            cites += [f'range|metric="{M}"|win="W1"|seg="all"|stat="n"', par("p_reference")]
        text = f"{ph}; iOS daily active players fell 12.07%."
        if "10%" in ph:
            cites += [par("share_percent","list")]
        attempt(C, f"{label}: {ph}", fx, [S(text, cites, **typed)], False)
