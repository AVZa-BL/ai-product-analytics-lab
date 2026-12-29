import sys
sys.path.insert(0, "../s")
from tests.rules_harness import fixture
for name in ("case", "within", "tiny", "short"):
    try:
        fx = fixture(name)
    except Exception as e:
        print(name, "ERR", repr(e)[:100]); continue
    led = fx.ledger
    rows = [(e.location, e.text) for e in led if e.location.startswith("range|") and ('stat="position"' in e.location or 'stat="onset"' in e.location or 'stat="onset_days"' in e.location) and 'win="W1"' in e.location]
    print("==", name)
    for r in rows: print("  ", r[0][:120], "=>", r[1][:40])
