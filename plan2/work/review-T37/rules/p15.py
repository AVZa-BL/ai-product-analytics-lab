from probe import *
for name in ("lag1","lag2","lag3"):
    try:
        fx = fixture(name)
    except Exception as e:
        print(name, "ERR", type(e).__name__, str(e)[:200]); continue
    print(name)
    for e in fx.ledger:
        if 'stat="cell_state"' in e.location and 'seg="all"' in e.location or ('stat="newcombe_low"' in e.location and 'seg="all"' in e.location) or (e.location.startswith("movement") and 'age=' in e.location):
            print("  ", e.id, e.location.replace('|metric="D1 retention of installs"',''), '=>', e.text[:30], 'W' if e.withheld else '')
