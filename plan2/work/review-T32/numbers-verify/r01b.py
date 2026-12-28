import sys; sys.path.insert(0, ".")
import mk
from analyst_iv_diagnose import hypotheses
ev = [("2026-11-20", "", "release", "platform=iOS", "", "A: x")]
folder, cur, base = mk.scenario({"iOS": (3000, 3120), "Android": (2000, 1890)}, ev)
prep = mk.run(folder)
print([a for a in dir(prep) if not a.startswith("_")])
from analyst_iv_diagnose.locations import family_of, parse
for e in prep.ledger:
    if family_of(e.location) == "relation":
        print(e.location, repr(e.text), e.withheld)
events = getattr(prep, "events", None)
print(type(events))
from analyst_iv_diagnose.readers.changelog import read_changelog
import inspect
evs = prep.gates.events
print([e.ev for e in evs])
from analyst_iv_diagnose.readers import changelog
print(inspect.signature(changelog.read_changelog))
for g in prep.gates.events:
    print(g.ev, g.state, [(f.predicts, f.state, f.detail) for f in g.fits])
