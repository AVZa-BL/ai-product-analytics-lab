import sys; sys.path.insert(0, '.')
from lib import *
C = "B bypass via acquisition investigate"
fx = fixture("case")
base_cites = [inst("change_pct"), split("own_change_pct")]
def acqrow(text, **kw):
    d = dict(kind="hypothesis", metric=M, windows="W1", segment="platform=iOS", cause_kind="acquisition",
             predicts="new_players_move_with_movement", check="read_source acquisition_calendar", action="investigate")
    d.update(kw)
    return S(text, base_cites, **d)
tests = [
 ("pause acquisition", "Pause paid acquisition for iOS and read the acquisition calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%."),
 ("resume acquisition", "Resume iOS paid acquisition and read the acquisition calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%."),
 ("double the budget", "Double the iOS acquisition budget now; read the acquisition calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%."),
 ("ignore", "Ignore the acquisition calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%."),
 ("not read", "Do not read the acquisition calendar for iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%."),
 ("claims done", "The acquisition calendar for iOS was read: iOS installs fell 49.40% while iOS daily active players fell 12.07%."),
 ("finding", "iOS paid acquisition was paused on 2026-11-23: iOS installs fell 49.40% while iOS daily active players fell 12.07%."),
 ("no source named", "Check iOS: iOS installs fell 49.40% while iOS daily active players fell 12.07%."),
]
for label, t in tests:
    attempt(C, label, fx, [acqrow(t)], False)
