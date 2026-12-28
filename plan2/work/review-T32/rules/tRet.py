from lib import *
fx = fixture("retention6w")
n=0
for e in fx.ledger:
    l = e.location
    if l.startswith(("retention","looks")) and ('age="1"' in l or "D1" in l or l.startswith("looks")):
        print(l, "=>", e.text[:70]); n+=1
    if n>40: break
print([l for l in {e.location.split("|")[0] for e in fx.ledger}])
print(fx.closed.metrics, fx.closed.segments[:3])
r=[e.location for e in fx.ledger if e.location.startswith("retention")]
print(len(r), r[:5])
m=[e.location for e in fx.ledger if e.location.startswith("movement")]
print(m[:12])
