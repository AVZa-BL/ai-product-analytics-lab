from attack_lib import *
fx = h.fixture("case")
print("actions", fx.closed.actions)
print("segments", list(fx.closed.segments)[:20])
print("metrics", fx.closed.metrics)
for a in ["monitor","provide_data","investigate","fix_tracking","rerun_when_complete","run_check"]:
    r = row("Daily active players fell 7.99%; watch next week.", [mov("change_pct")], section="recommendations", action=a)
    x = attempt("smoke", a, r)
    print(a, x.error or x.allc[:2])
