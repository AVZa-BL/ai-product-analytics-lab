import sys, os
sys.path.insert(0, os.getcwd())
from tests.rules_harness import fixture
from tests import recipes
from tests.recipes import LedgerRecipe, Put, apply
from analyst_iv_diagnose.locations import make, family_of, parse
from analyst_iv_diagnose import verify_binding as vb

case = fixture("case")
counts = set()
for e in case.ledger:
    if family_of(e.location) == "event" and parse(e.location).keys["stat"] == "description":
        counts.add(len(e.text.split(" | ")))
print("field counts of the case's event descriptions:", counts)

base = ["ev5", "2026-11-19", "release", "platform=iOS", "iOS 3.4: new tutorial"]
loc = make("event", ev="ev5", stat="description")
for n in (5, 4, 3, 2, 1):
    text = " | ".join(base[:n]) if n == 5 else " | ".join(base[: n - 1] + [base[-1]])
    led = apply(case.ledger, LedgerRecipe(put=(Put(location=loc, text=text),)), windows=case.windows)
    try:
        ev = [e for e in vb._events(led) if e.id == "ev5"][0]
        print(n, repr(text), "->", ev.kind, ev.scope, ev.dates)
    except Exception as exc:
        print(n, repr(text), "-> raises", type(exc).__name__, exc)
