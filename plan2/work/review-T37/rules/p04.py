from probe import *
for name, fams in (("case", ("split",)), ("retention6w", ("contrast",))):
    fx = fixture(name)
    for e in fx.ledger:
        if e.location.split("|")[0] in fams and ('age="1"' in e.location):
            print(name, e.id, e.location.replace('|metric="D1 retention of installs"',''), '=>', e.text[:50], e.value, 'W' if e.withheld else '')
