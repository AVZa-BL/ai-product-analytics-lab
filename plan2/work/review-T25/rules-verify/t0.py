from vlib import *
fx = h.fixture("case")
# list some ledger entries
n=0
for e in fx.ledger.entries:
    if e.location.startswith(("split","movement","range","premise","looks")):
        print(e.id, e.location, "|", e.text[:90]); n+=1
    if n>80: break
