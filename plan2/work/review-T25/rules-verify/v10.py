from vlib import *
fx=h.fixture("case")
fams={}
for e in fx.ledger.entries:
    f=e.location.split("|")[0]; fams[f]=fams.get(f,0)+1
print(fams)
print([e.location for e in fx.ledger.entries if e.location.startswith("range") and "age" in e.location][:5])
print([e.location for e in fx.ledger.entries if e.location.startswith("retention")][:5])
