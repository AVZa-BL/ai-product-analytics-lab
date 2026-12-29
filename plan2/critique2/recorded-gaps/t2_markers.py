import sys
sys.path.insert(0,"copy")
from analyst_iv_diagnose.verify_reasons import _MARKERS, _NAMES, UNREAD_PHRASES, SHORT_NAMES
from analyst_iv_diagnose.verify_claims import _readings
from analyst_iv_diagnose import verify_binding as vb
def hits(s):
    plains=_readings(s)
    return [m for m,p in _MARKERS if any(p.search(x) for x in plains)]
print("UNREAD_PHRASES", UNREAD_PHRASES)
print("SHORT_NAMES", dict(SHORT_NAMES))
for s in list(UNREAD_PHRASES)+list(SHORT_NAMES.values()):
    h=hits(s)
    if h: print("HIT in statement phrase:", s, h)
print("INSTALLS", vb.INSTALLS if hasattr(vb,'INSTALLS') else None)
tests = {
 "event names": ["Onboarding redesign to improve D1", "Hotfix to stop crash loop", "Fix that crash", "Make-good gem credit", "Rollout which includes SDK", "Sale who cares", "Maintenance 02:00-04:00 UTC: x",
                 "Reward event for players who return", "Summer sale - bring back lapsed players", "Bug fix to prevent logout", "iOS 3.4: new tutorial and SDK update", "Whale offer behind paywall", "Spring event makes rewards bigger"],
}
for s in tests["event names"]:
    print(f"{s!r:50} -> {hits(s)}")
