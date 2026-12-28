from lib import *
fx = fixture("daypair")
for e in fx.ledger:
    if e.location.startswith(("movement","window","check")) :
        print(e.location, "=>", e.text[:90])
print(fx.closed.metrics)
