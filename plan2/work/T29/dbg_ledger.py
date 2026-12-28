import sys
sys.path.insert(0, ".")
import tests.test_end_to_end as t
from analyst_iv_diagnose.diagnose import prepare
run = prepare(t.with_log())
for e in run.ledger:
    if 'seg="platform=iOS"' in e.location and "ev=" not in e.location:
        print(e.location, "=>", e.text)
