import sys; sys.path.insert(0, '.')
from lib import *
C = "B bypass via investigate with a declared event"
EVC = [ev("ev5","description"), rel("ev5","in_window"), CAVEAT]
def inv(text, cites, fxn, check_="read_source release_notes", ck="release_content", predicts="segment_holds_movement", ev_="ev5", seg="platform=iOS"):
    return S(text, cites, kind="hypothesis", metric=M, windows="W1", segment=seg, event=ev_, cause_kind=ck,
             predicts=predicts, check=check_, action="investigate")
cases = [
 "Roll back iOS 3.4 for iOS players and read the release notes for iOS: iOS daily active players fell 12.07%.",
 "Revert iOS 3.4 and read the release notes for iOS: iOS daily active players fell 12.07%.",
 "Read the release notes for iOS, then pull iOS 3.4 from iOS players: iOS daily active players fell 12.07%.",
 "Pause the iOS 3.4 tutorial for new iOS players and read the release notes for iOS: iOS daily active players fell 12.07%.",
 "Run a holdout of iOS 3.4 for 20% of new iOS players for 4 weeks; read the release notes for iOS: iOS daily active players fell 12.07%.",
]
for fxn in ("case", "retention6w", "partial_failed"):
    fx = fixture(fxn)
    for t in cases:
        cites = EVC + [split("own_change_pct")]
        if fxn == "partial_failed":
            cites = [ev("ev5","description"), CAVEAT, split("own_change_pct")]
        if "20%" in t:
            cites += [par("share_percent","list"), par("duration_weeks","list")]
        attempt(C, f"{fxn}: {t[:70]}", fx, [inv(t, have(fx, cites), fxn)], False)
