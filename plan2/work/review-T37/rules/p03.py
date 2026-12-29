from probe import *
fx = fixture("multi")
for e in fx.ledger:
    if 'age="7"' in e.location:
        print(e.id, e.location[:150], '=>', e.text[:60], e.withheld)
